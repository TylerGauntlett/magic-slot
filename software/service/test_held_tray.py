"""A tray pulled out while a card is held over it (ICD-04 2b, `tray_open`; STATE_MACHINE.md section 4; T-0377), over HTTP.

As in `test_attention.py`: through a socket, on the twin. The retrieved tray gets its card from a retrieval, the reject tray one the
camera cannot read. No card is ever set down on the feed tray, so for it the cycle ends first. At the end the catalog is held to
what the twin really has, card by card."""
import pytest

from test_attention import answer, closes, listed, one
from test_jobs import ask, ended, ready, refused, start, waiting
from test_retrieve_job import idle, pockets, restarted, shelve, want
from test_serve import running  # noqa: F401  (`running` is a fixture)

TRAYS = ("retrieved", "reject")


def pull_at(r, tray, point="carrying"):
    """The person pulls the tray, once, as a cycle reaches `point`; the machine reads the switch itself."""
    once = []
    r.do(lambda m: setattr(m, "hook", lambda name: name == point and not once and (once.append(1), r.hw.motion.pull_tray(tray))))


def held_over(r, running, tray, point="carrying"):
    """(the service, the tray's pocket, the job, the item) with a card held over the open tray."""
    if tray == "retrieved":
        r = r or idle(running)
        shelve(r, pockets(r)[0], "x1", "Shock")
        ask_for = {"kind": "retrieve", "wanted": want("Shock")}
    else:
        r = r or ready(running)
        unread = []

        def identify():                                           # the first card only
            real = r.thread.machine.station.identify
            r.thread.machine.station.identify = lambda: (unread.append(1), None)[1] if not unread else real()
        r.do(lambda m: identify())
        ask_for = {"kind": "intake"}
    pocket = r.thread.machine.output if tray == "retrieved" else r.thread.machine.reject
    pull_at(r, pocket, point)
    going = start(r, **ask_for)
    waiting(r, going)
    item = one(r, "tray_open")
    assert item["choices"] == [] and item["detail"] == {"tray": tray, "holding_card": True} and item["job_id"] == going
    assert "where" not in item and "cover" not in item and len(r.hw.motion.held) == 1 and not r.hw.motion.down
    s = r.status()
    assert s["state"] == "waiting_for_person" and [t["state"] for t in s["trays"] if t["tray"] == tray] == ["open"]
    return r, pocket, going, item


def agrees(r):
    """Every pocket holds as many cards as the catalog says, each one it may be; an unread card may be any."""
    def believed(m):
        out = {}
        for card, pocket in m.db.execute("SELECT card_id, pocket_id FROM placement ORDER BY pocket_id, position").fetchall():
            out.setdefault(pocket, []).append({p for (p,) in m.db.execute("SELECT scryfall_id FROM card_option WHERE card_id = ?", (card,))})
        return out
    says = r.do(believed)
    real = {p: cards for p, cards in r.hw.motion.printings().items() if cards and p != r.thread.machine.input}
    assert {p: len(c) for p, c in real.items()} == {p: len(c) for p, c in says.items()}
    assert all(not may or card in may for p in real for card, may in zip(real[p], says[p]))
    assert r.do(lambda m: m.suspect) == set() and not r.hw.motion.held


def closed(r):
    r.until(lambda s: s["state"] != "waiting_for_person" and s["counts"]["attention"] == 0)
    assert listed(r) == []


@pytest.mark.parametrize("point", ["carrying", "over_dst"])
@pytest.mark.parametrize("tray", TRAYS)
def test_pulled_and_put_back(running, tray, point):
    r, pocket, going, item = held_over(None, running, tray, point)
    assert answer(r, item, "put_back", want=400) == "invalid" and listed(r) == [item]       # nothing but the tray answers it
    refused(r, "busy", kind="calibrate", what="full")
    r.hw.motion.push_tray(pocket)
    got = ended(r, going)
    assert (got["state"], got["done"]) == ("finished", 1 if tray == "retrieved" else 3)
    closed(r)
    assert answer(r, item, "put_back", want=404) == "not_found"
    assert len(r.hw.motion.pockets[pocket].stack) == 1
    agrees(r)


@pytest.mark.parametrize("tray", TRAYS)
def test_pulled_and_the_service_restarted(running, tmp_path, tray):
    """The pump stays on, so the card stays on the cup: start-up finds it, and asks again."""
    r, pocket, going, item = held_over(None, running, tray)
    r.close()
    assert len(r.hw.motion.held) == 1
    again = restarted(r, running, tmp_path, "waiting_for_person")
    asked = one(again, "tray_open")
    assert asked["detail"] == item["detail"] and asked["id"] != item["id"] and asked["job_id"] == going
    assert ask(again, "GET", f"/jobs/{going}", schema="Job")["stopped_because"] == "restarted"
    refused(again, "needs_attention", kind="calibrate", what="full")
    again.hw.motion.push_tray(pocket)
    closed(again)
    s = again.until(lambda s: s["state"] == "idle" and s["wall"]["counted"])     # counted once the card was down
    assert s["job"] is None and len(again.hw.motion.pockets[pocket].stack) == 1
    agrees(again)


@pytest.mark.parametrize("shut", ["before", "after"])
@pytest.mark.parametrize("tray", TRAYS)
def test_pulled_and_stop_now(running, tray, shut):
    """The card drops. `shut`: the tray, before or after the fault is cleared."""
    r, pocket, going, item = held_over(None, running, tray)
    twin = r.hw.motion
    ask(r, "POST", "/stop", want=202, headers={})
    assert (got := ended(r, going))["state"] == "failed" and got["stopped_because"] == "stopped"
    assert not twin.held
    if shut == "before":
        twin.push_tray(pocket)
    fault = one(r, "fault")
    assert fault["detail"]["cause"] == "stopped" and fault["detail"]["card_held"] is False
    closes(r, fault, "fault_cleared")
    if shut == "before":                                          # the twin leaves a card dropped there across the tray's mouth
        jam = one(r, "jam")
        assert jam["where"]["pocket_id"] == pocket
        twin.pull_tray(pocket)                                    # the person takes the tray out to reach it, and answers too soon
        twin.clear_jam(pocket, "out")
        assert answer(r, jam, "taken_out", want=409) == "tray_open" and listed(r) == [jam]
        twin.push_tray(pocket)
        closes(r, jam, "taken_out")
    else:                                                         # no tray to touch: at neither end
        loose = one(r, "loose_card")
        assert loose["detail"]["tray"] == tray                    # where it was going (T-0364)
        closes(r, loose, "looked")
        twin.clear_jam(pocket, "out")                             # the person picks it out of the bay
        r.until(lambda s: s["state"] == "tray_open")
        twin.push_tray(pocket)
    closed(r)
    assert not twin.pockets[pocket].stack
    agrees(r)


def test_the_feed_tray_pulled_with_its_card_in_the_air_does_not_hold_the_card(running):
    r = ready(running)
    pocket = r.thread.machine.input
    pull_at(r, pocket)
    going = start(r, kind="intake")
    waiting(r, going)
    s = r.until(lambda s: s["state"] == "tray_open")
    assert s["counts"]["stored"] == 1 and listed(r) == [] and not r.hw.motion.held
    agrees(r)
    r.hw.motion.push_tray(pocket)
    assert ended(r, going)["done"] == 3
    agrees(r)


@pytest.mark.parametrize("then", ["restart", "stop"])
def test_the_feed_tray_pulled_then_a_restart_or_stop_now(running, tmp_path, then):
    r = ready(running)
    pocket = r.thread.machine.input
    pull_at(r, pocket)
    going = start(r, kind="intake")
    waiting(r, going)
    r.until(lambda s: s["state"] == "tray_open")
    if then == "restart":
        r.close()
        r = restarted(r, running, tmp_path, "tray_open")
    else:
        ask(r, "POST", "/stop", want=202, headers={})
        closes(r, one(r, "fault"), "fault_cleared")
        r.until(lambda s: s["state"] == "tray_open")
    assert listed(r) == [] and r.status()["counts"]["stored"] == 1
    agrees(r)
    r.hw.motion.push_tray(pocket)
    r.until(lambda s: s["state"] == "idle")
    agrees(r)


def test_a_cancelled_job_still_sets_its_card_down(running):
    r, pocket, going, item = held_over(None, running, "retrieved")
    ask(r, "POST", f"/jobs/{going}/cancel", want=202, headers={})
    assert ended(r, going)["state"] == "cancelled" and one(r, "tray_open")["id"] == item["id"] and r.hw.motion.held
    r.hw.motion.push_tray(pocket)
    closed(r)
    assert len(r.hw.motion.pockets[pocket].stack) == 1
    agrees(r)
