"""Writing off a card that is gone, and the machine screen's setting, over HTTP (ICD-04 `POST /cards/{card_id}/write_off`, `/settings`;
ICD-05 3.7, 3.15; T-0454). As in `test_corrections.py`; the catalog is held to what the twin really has."""
import threading

import pytest

import catalog
import catalog_file
import corrections
import jobs
from test_attention import agrees
from test_catalog_read import mixed, write
from test_corrections import filed, rows
from test_events import page
from test_jobs import Held, ask, empty, ended, ready, start
from test_photos import on_disk, urls
from test_serve import running  # noqa: F401  (a fixture)

LAST = "SELECT kind, from_pocket, to_pocket, reason FROM move_log WHERE card_id = ? ORDER BY seq DESC LIMIT 1"


def everything(r):
    return {name: rows(r, f"SELECT * FROM {name} ORDER BY 1") for name in ("placement", "checkout", "missing", "card", "ident_log", "service_pocket_height")}


def test_only_a_card_that_is_missing_or_out_is_written_off_and_no_other_changes(running):
    r = running(cards=True)
    c, *_ = write(r, mixed)
    before = everything(r)
    for card in ("stored", "doubted", "guess", "unread", "obstructed", "delivered", "returned", "named"):
        assert ask(r, "POST", f"/cards/{c[card]}/write_off", want=400)["error"] == "invalid", card
    for card in ("999", "0", "-1", "x", "9" * 40, c["written_off"]):
        assert ask(r, "POST", f"/cards/{card}/write_off", want=404)["error"] == "not_found", card
    assert everything(r) == before
    gone = [c[x] for x in ("in_deck", "in_deck_unread", "in_no_deck", "lost", "lost_unread")]
    counts = r.status()["counts"]
    for card in gone:
        said = ask(r, "POST", f"/cards/{card}/write_off", schema="WriteOff")
        assert said["card_id"] == card and rows(r, LAST, card) == [("remove", None, None, "written_off")]
        assert ask(r, "POST", f"/cards/{card}/write_off", want=404)["error"] == "not_found"                 # a second tap
    after = everything(r)
    assert after == {**before, "checkout": [], "missing": []}
    assert r.status()["counts"] == {**counts, "checked_out": 0, "missing": 0}
    assert ask(r, "GET", "/decks", schema="DeckList") == {"decks": [], "missing_cards": [], "printing_list": []}


def test_a_written_off_card_takes_its_photo_along_and_comes_back_as_a_new_one(running):
    r, items = filed(running)
    before = urls(r)
    card = items[0]["card_id"]
    printing = r.do(lambda m: next(p.stack[-1] for p in r.hw.motion.pockets.values() if p.stack and m._top(p.pocket_id) == card))
    assert ended(r, start(r, kind="retrieve", wanted=[{"scryfall_id": items[0]["guess"], "count": 1}]))["state"] == "finished"
    out, = [x for x, in rows(r, "SELECT card_id FROM placement WHERE pocket_id = ?", r.thread.machine.output)]
    assert ask(r, "POST", f"/cards/{out}/write_off", want=400)["error"] == "invalid"        # on the tray it is still in the machine
    empty(r)
    r.until(lambda s: s["counts"]["checked_out"] == 1 and s["state"] == "idle")
    assert r.get(before[out])[0] == 200                           # out in somebody's hand, it is still in the catalog
    ask(r, "POST", f"/cards/{out}/write_off", schema="WriteOff")
    assert r.get(before[out])[0] == 404 and len(on_disk(r)) == 2 and set(urls(r)) == set(before) - {out}
    agrees(r)
    feed = r.hw.motion.pockets[r.thread.machine.input]
    r.do(lambda m: (m.tray_opened(m.input), feed.stack.append(printing), m.tray_closed(m.input)))
    assert ended(r, start(r, kind="intake"))["done"] == 1
    new = max(x for x, in rows(r, "SELECT card_id FROM card"))
    assert new not in before and out not in {x for x, in rows(r, "SELECT card_id FROM placement")} and new in urls(r)
    agrees(r)


def test_a_write_off_is_taken_in_the_middle_of_another_cards_move(running):
    r, items = filed(running)
    a, b, c = (i["card_id"] for i in items)
    home, = [p for p, in rows(r, "SELECT pocket_id FROM placement WHERE card_id = ?", a)]
    assert len(r.hw.motion.pockets[home].stack) == 1
    r.hw.motion.pockets[home].stack.clear()                      # a hand took it
    r.do(lambda m: _lose(m, a))
    with Held(r, "carrying") as held:
        going = start(r, kind="retrieve", wanted=[{"scryfall_id": items[1]["guess"], "count": 1}])
        assert held.there.wait(20)
        on_the_cup, = [x for x, in rows_now(r, "SELECT card_id FROM service_inflight")]
        ask(r, "POST", f"/cards/{on_the_cup}/write_off", want=400)
        ask(r, "POST", f"/cards/{a}/write_off", schema="WriteOff")
        held.go()
        ended(r, going)
    assert rows(r, LAST, a)[0][0] == "remove" and {x for x, in rows(r, "SELECT card_id FROM placement")} == {b, c}


def _lose(m, card):
    with m.db:
        m._move(card, "correction", m.db.execute("SELECT pocket_id FROM placement WHERE card_id = ?", (card,)).fetchone()[0], None, "missing")
    catalog.rebuild_placement(m.db)


def rows_now(r, sql):
    """While the machine's thread is held: from a connection of our own."""
    with catalog_file.reading(r.service.catalog_path) as db:
        return db.execute(sql).fetchall()


def test_a_card_fed_in_and_written_off_at_the_same_moment_is_one_or_the_other(running):
    """The machine has chosen the missing card for the one it just read, and is about to move it: the write-off waits for that
    transaction and then finds the card in a pocket. Before T-0454 the card would have been written off and then moved in."""
    r, items = filed(running)
    card = items[0]["card_id"]
    said, asked = [], threading.Event()

    def meanwhile():
        try:
            with catalog_file.writing(r.service.catalog_path) as db:
                said.append(corrections.write_off(db, str(card)))
        except jobs.Refused as why:
            said.append(why.code)

    def feed_it_again(m):
        pocket, = m.db.execute("SELECT pocket_id FROM placement WHERE card_id = ?", (card,)).fetchone()
        at = m._cards(pocket).index(card)
        r.hw.motion.pockets[m.input].stack.append(r.hw.motion.pockets[pocket].stack.pop(at))
        _lose(m, card)
        m._set_height(pocket, None)
        known = m._known

        def then(*a):
            found = known(*a)
            other = threading.Thread(target=meanwhile)
            other.start()
            other.join(0.5)                                       # it has begun, and waits for this transaction
            asked.set()
            then.other = other
            return found
        m._known = then
        return then
    then = r.do(feed_it_again)
    assert ended(r, start(r, kind="intake"))["done"] == 1 and asked.is_set()
    then.other.join(20)
    assert said == ["invalid"] and card in {x for x, in rows(r, "SELECT card_id FROM placement")}
    agrees(r)


# ---- /settings ---------------------------------------------------------------------------------------------------------

def test_the_screens_setting_is_kept_told_and_survives_a_restart(running, tmp_path):
    r = running()
    r.until(lambda s: s["state"] == "idle")
    assert ask(r, "GET", "/settings", schema="Settings") == {"screen_dim_after_s": 300} and r.status()["screen_dim_after_s"] == 300
    p = page(r)
    for seconds in (30, 3600, 45):
        assert ask(r, "PUT", "/settings", {"screen_dim_after_s": seconds}, "Settings") == {"screen_dim_after_s": seconds}
        assert r.status()["screen_dim_after_s"] == ask(r, "GET", "/settings")["screen_dim_after_s"] == seconds
    p.until(lambda: p.of("status")[-1]["screen_dim_after_s"] == 45)
    p.close()
    r.close()
    again = running(tmp_path)
    assert again.status()["screen_dim_after_s"] == 45 and ask(again, "GET", "/settings") == {"screen_dim_after_s": 45}


@pytest.mark.parametrize("body", [{}, [], 7, None, {"screen_dim_after_s": 29}, {"screen_dim_after_s": 3601}, {"screen_dim_after_s": True},
                                  {"screen_dim_after_s": 60.5}, {"screen_dim_after_s": "60"}, {"screen_dim_after_s": None}])
def test_a_setting_the_service_cannot_use_changes_nothing(running, body):
    r = running()
    ask(r, "PUT", "/settings", {"screen_dim_after_s": 60})
    assert ask(r, "PUT", "/settings", body, want=400)["error"] == "invalid"
    assert ask(r, "GET", "/settings") == {"screen_dim_after_s": 60}
