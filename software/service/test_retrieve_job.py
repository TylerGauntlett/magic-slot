"""Bringing cards out over HTTP (ICD-04 2.1, 2d and 2e; T-0360): `retrieval.py`, `jobs._retrieve`, `POST /jobs/estimate`.

As in `test_jobs.py`: through a socket, on the twin. The cards are put into its pockets and into the catalog as filing would have
(`shelve`), so most tests need no card data, as a retrieval does not (T-0324). At the end the catalog is held to what the twin
really has (`agrees`)."""
import random
import threading
import time
from collections import Counter

import pytest

import api
import catalog
import catalog_file
import jobs
import movetime
import params as P
import pickplace
import retrieval
import wall
from test_attention import agrees, answer, at, closes, one
from test_jobs import Held, ask, ended, job, refused, start, waiting
from test_serve import running, storage  # noqa: F401  (`running` is a fixture)
from twin import Twin

SET = {"Lightning Bolt": ("bolt", "M10", "146"), "Shock": ("shock", "M19", "156"), "Lim-Dûl's Vault": ("vault", "ALL", "107"),
       "Fire // Ice": ("fire", "APC", "128"), "Forest": ("forest", "UNF", "239")}


def idle(running, *args, **kw):
    r = running(*args, **kw)
    r.until(lambda s: s["state"] == "idle")
    return r


def shelve(r, pocket, *names):
    """Cards on a pocket, bottom first: names of `SET`, or anything else for a card nobody will ask for. A second printing of a
    name is `name/2`. Returns their ids."""
    def put(m):
        ids = []
        for name in names:
            name, _, other = name.partition("/2")
            printing, code, number = SET.get(name, (name, "x", "1"))
            printing += "-2" if _ else ""
            m.db.execute("INSERT OR IGNORE INTO printing VALUES (?, ?, ?, ?, '', ?, '', '', '')", (printing, f"name:{name}", name, code, number))
            card = m.db.execute("INSERT INTO card (created_at) VALUES ('t')").lastrowid
            m.db.execute("INSERT INTO ident_log (ts, card_id, scryfall_id, source, confidence) VALUES ('t', ?, ?, 'vision', 1)", (card, printing))
            m.db.execute("INSERT INTO move_log (ts, card_id, kind, to_pocket, reason) VALUES ('t', ?, 'intake', ?, 'file')", (card, pocket))
            r.hw.motion.load(pocket, [printing])
            ids.append(card)
        m.db.commit()
        m._set_height(pocket, None)
        catalog.rebuild_placement(m.db)
        return ids
    return r.do(put)


def estimate(r, **request):
    return ask(r, "POST", "/jobs/estimate", {"kind": "retrieve", **request}, "Estimate")


def want(*names, count=1):
    return [{"name": n, "count": count} for n in names]


def tray(r):
    return r.do(lambda m: m._cards(m.output))


def outcomes(got):
    return Counter(x["outcome"] for x in got["results"])


def pockets(r):
    return r.do(lambda m: storage(m.db))


def moves(r, job_id):
    return r.do(lambda m: m.db.execute("SELECT reason, from_pocket, to_pocket FROM move_log WHERE job_id = ? AND kind = 'transfer' "
                                       "ORDER BY seq", (job_id,)).fetchall())


def scratch(r):
    return r.do(lambda m: [m._count(p) for p in m.scratch])


def take(r, n=None):
    """The person pulls the retrieved tray, takes `n` cards (all) off the top and pushes it in."""
    pile = r.hw.motion.pockets[r.thread.machine.output].stack

    def pull(m):
        m.tray_opened(m.output)
        del pile[0 if n is None else -n:]
        m.tray_closed(m.output)
    r.do(pull)


# ---- the estimate and the job ----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("every", (100, 3))
def test_a_pasted_list_is_estimated_then_brought_out_as_estimated(running, monkeypatch, every):
    """`every`: cards between two `HOME`s (T-0489). At 3 the job of 8 moves sends three, and the estimate has them all."""
    monkeypatch.setattr(pickplace, "HOME_EVERY", every)
    r = idle(running)
    a, b, c = pockets(r)[:3]
    vault, _, bolt, _, _ = shelve(r, a, "Lim-Dûl's Vault", "x1", "Lightning Bolt", "x2", "x3")
    _, bolt2, fire, _ = shelve(r, b, "x4", "Lightning Bolt/2", "Fire // Ice", "x5")
    shelve(r, c, "x6")
    text = "About\nName Burn\n\nDeck\n2 Lightning Bolt (M10) 146\n1 lim-dul's vault\n1 Fire\nMaybeboard\n4 Shock\n"
    twin = r.hw.motion
    before = (twin.printings(), twin.clock_s)
    told = estimate(r, decklist=text)
    assert told.items() >= {"cards": 4, "moves": 8, "unavailable": [], "not_owned": [], "already_on_tray": []}.items()
    assert (twin.printings(), twin.clock_s) == before and r.status()["last_job"] is None        # nothing moved, no job
    homes, real, left = [], twin.home, []
    r.do(lambda m: (setattr(twin, "home", lambda: (homes.append(m.moved), real())), setattr(m, "hook", lambda at: at == "carrying" and left.append(
        (r.status()["job"]["seconds_left"], twin.clock_s)))))
    going = start(r, kind="retrieve", decklist=text)
    got = ended(r, going)
    assert (got["state"], got["stopped_because"], got["done"], got["total"]) == ("finished", "delivered", 4, 4) and "message" not in got
    assert homes[1:] == ([] if every == 100 else [3, 3]) and len(left) == 8
    late = [seconds - (twin.clock_s - at) for seconds, at in left]     # what is left was said as the card was fetched, a few seconds before `at`
    assert all(0 < x < 30 for x in late), late
    assert {x["card_id"] for x in got["results"]} == {vault, bolt, bolt2, fire} == set(tray(r)) and outcomes(got) == {"delivered": 4}
    assert len(moves(r, going)) == told["moves"] and "seconds_left" not in got
    assert twin.clock_s - before[1] == pytest.approx(told["seconds"], rel=0.05)
    assert [w for _, w, _ in moves(r, going)].count(c) == 0 and scratch(r) == [0, 0]            # what lay on top stays where it went
    assert r.status()["trays"][1]["state"] == "ready_to_empty"
    agrees(r)
    take(r)                                                       # and the cards go out to the deck the list names
    assert [(d["name"], d["cards"]) for d in ask(r, "GET", "/decks", schema="DeckList")["decks"]] == [("Burn", 4)]


@pytest.mark.parametrize("level, every, looks", [("both", 100, 3), ("both", 7, 2), ("both", 4, 0), ("top", 100, 0)])
def test_the_estimate_has_the_looks_the_firmware_makes_on_the_way(running, monkeypatch, level, every, looks):
    """T-0569: on every fifth level change with an empty cup the firmware homes the track (T-0494). "both": 16 wanted cards on the bottom
    level, each a way down with an empty cup; a `HOME` in between starts the five again. "top": none of the ways changes level."""
    monkeypatch.setattr(pickplace, "HOME_EVERY", every)
    r = idle(running)
    at_level = [p for p in pockets(r) if wall.level_of(p) == (0 if level == "both" else wall.LEVELS - 1)]
    for p in at_level[:4]:
        shelve(r, p, *["Shock"] * 4)
    twin, asked = r.hw.motion, want("Shock", count=16)
    told = estimate(r, wanted=asked)
    with monkeypatch.context() as without:
        without.setattr(movetime, "look_s", lambda: 0.0)
        assert told["seconds"] - estimate(r, wanted=asked)["seconds"] == pytest.approx(looks * 1.24, abs=1)      # both are whole seconds
    before, left = (twin.clock_s, twin.track_looks), []
    r.do(lambda m: setattr(m, "hook", lambda at: at == "carrying" and left.append((r.status()["job"]["seconds_left"], twin.clock_s))))
    got = ended(r, start(r, kind="retrieve", wanted=asked), 100)
    assert (got["done"], told["moves"], len(left)) == (16, 16, 16) and twin.track_looks - before[1] == looks
    assert twin.clock_s - before[0] == pytest.approx(told["seconds"], abs=1)
    last, at = left[-1]                                           # said before the way to the last card; that way is 6 to 9 s
    assert 5 < last - (twin.clock_s - at) < 10                    # the job took each look off what is left, as it made it


def test_the_job_says_how_far_it_is(running):
    r = idle(running)
    a = pockets(r)[0]
    shelve(r, a, "Shock", "x1", "Lightning Bolt", "x2")
    told = estimate(r, wanted=want("Shock", "Lightning Bolt"))
    held = Held(r, "carrying")
    going = start(r, kind="retrieve", wanted=want("Shock", "Lightning Bolt"))
    assert held.there.wait(20)
    now = job(r, going)
    assert (now["state"], now["done"], now["total"], now["results"], now["seconds_left"]) == ("running", 0, 2, [], told["seconds"])
    held.go()
    assert ended(r, going)["done"] == 2


def test_the_easiest_copy_is_taken_and_a_printing_only_when_asked_for(running):
    r = idle(running)
    a, b, c = pockets(r)[:3]
    deep, *_ = shelve(r, a, "Lightning Bolt", "x1", "x2")
    shallow, _ = shelve(r, b, "Lightning Bolt/2", "x3")
    shock, *_ = shelve(r, c, "Shock", "x4", "x5")
    assert estimate(r, wanted=want("Lightning Bolt"))["moves"] == 2
    assert estimate(r, wanted=[{"scryfall_id": "bolt", "count": 1}])["moves"] == 3
    got = ended(r, start(r, kind="retrieve", wanted=[*want("Lightning Bolt"), {"scryfall_id": "bolt-2", "count": 1}]))
    assert {x["card_id"] for x in got["results"]} == {deep, shallow}                            # the printing first, the name takes the other
    agrees(r)


def test_two_wanted_cards_in_one_pocket_share_a_dig(running):
    r = idle(running)
    a, b = pockets(r)[:2]
    beside, shock, *_ = shelve(r, a, "Lightning Bolt", "Shock", "x1", "x2", "x3")
    shelve(r, b, "Lightning Bolt", "x4", "x5")                    # the shallower Bolt; alone it would be the one
    got = ended(r, start(r, kind="retrieve", wanted=want("Lightning Bolt", "Shock")))
    assert {x["card_id"] for x in got["results"]} == {beside, shock} and len(moves(r, got["job_id"])) == 5


# ---- what cannot come out --------------------------------------------------------------------------------------------------------------

def test_what_cannot_come_out_is_said_before_and_after(running):
    r = idle(running)
    a, b, c, d = pockets(r)[:4]
    shelve(r, a, "Lightning Bolt")
    there = ended(r, start(r, kind="retrieve", wanted=want("Lightning Bolt")))["results"][0]["card_id"]
    out, = shelve(r, a, "Shock")
    lost, = shelve(r, b, "Shock")
    doubted, _ = shelve(r, c, "Shock", "x1")
    away, = shelve(r, 36, "Shock")                                # column 2
    fine, = shelve(r, d, "Shock")

    def scatter(m):
        for card, kind, pocket in ((out, "checkout", a), (lost, "correction", b)):
            m.db.execute("INSERT INTO move_log (ts, card_id, kind, from_pocket, reason) VALUES ('t', ?, ?, ?, 'x')", (card, kind, pocket))
            r.hw.motion.pockets[pocket].stack.clear()
        m.db.execute("INSERT INTO column_log (ts, column_no, event) VALUES ('t', 2, 'absent')")
        m.db.commit()
        catalog.rebuild_placement(m.db)
    r.do(scatter)
    ask(r, "POST", f"/pockets/{c}/suspect", schema="PocketRow")
    wanted = [*want("Lightning Bolt", "Black Lotus"), *want("Shock", count=7)]
    told = estimate(r, wanted=wanted)
    row = lambda why, **more: {"scryfall_id": "shock", "name": "Shock", "count": 1, "reason": why, **more}
    assert told["unavailable"] == [row("not_retrievable", check_seconds=62), row("not_connected"), row("checked_out"), row("missing")]
    assert told["not_owned"] == [{"name": "Black Lotus", "count": 1}, {"name": "Shock", "count": 2}]
    assert told["already_on_tray"] == [{"card_id": there, "scryfall_id": "bolt"}] and (told["cards"], told["moves"]) == (1, 1)
    got = ended(r, start(r, kind="retrieve", wanted=wanted))
    assert (got["state"], got["stopped_because"], got["done"], got["total"]) == ("finished", "unavailable", 1, 1)
    assert [(x["card_id"], x["outcome"]) for x in got["results"]] == [(fine, "delivered"), (there, "already_on_tray"), *(
        (x, "unavailable") for x in (doubted, away, out, lost))]
    assert got["message"] == "4 cards could not be brought out. 3 of the list are not in the catalog."
    assert tray(r) == [there, fine]


def test_a_card_on_the_reject_tray_is_the_persons_to_take(running):
    r = idle(running)
    shelve(r, r.thread.machine.reject, "Shock")
    told = estimate(r, wanted=want("Shock"))
    assert told["unavailable"] == [{"scryfall_id": "shock", "name": "Shock", "count": 1, "reason": "not_retrievable"}] and told["moves"] == 0


def test_a_pocket_that_comes_into_doubt_is_worked_round(running):
    """Marked by a person in the middle of the job: the other copy is taken instead."""
    r = idle(running)
    a, b = pockets(r)[:2]
    shelve(r, a, "Shock", "x1", "x2")
    other, *_ = shelve(r, b, "Shock", "x3", "x4", "x5")
    with Held(r, "carrying") as held:
        going = start(r, kind="retrieve", wanted=want("Shock"))
        assert held.there.wait(20)
        ask(r, "POST", f"/pockets/{a}/suspect", schema="PocketRow")
    got = ended(r, going)
    assert got["stopped_because"] == "delivered" and tray(r) == [other]


def test_a_card_that_cannot_be_picked_up_costs_a_pocket_not_the_job(running):
    r = idle(running)
    a, b = pockets(r)[:2]
    stuck, = shelve(r, a, "Shock")
    bolt, = shelve(r, b, "Lightning Bolt")
    for _ in range(3):
        r.hw.motion.force_next("missed")
    got = ended(r, start(r, kind="retrieve", wanted=want("Shock", "Lightning Bolt")))
    assert (got["stopped_because"], got["message"]) == ("unavailable", "1 card could not be brought out.")
    assert [(x["card_id"], x["outcome"]) for x in got["results"]] == [(bolt, "delivered"), (stuck, "unavailable")]


@pytest.mark.parametrize("wanted, code", [(None, 400), ("tray", 409)])
def test_what_is_refused(running, wanted, code):
    r = idle(running)
    if code == 409:
        shelve(r, pockets(r)[0], *["Shock"] * 60)
        shelve(r, pockets(r)[1], *["Shock"] * 60)
        refused(r, "retrieved_tray_full", kind="retrieve", wanted=want("Shock", count=101))
        assert estimate(r, wanted=want("Shock", count=101))["cards"] == 101
        assert r.status()["last_job"] is None
        return
    for bad in ({}, {"wanted": []}, {"wanted": "Shock"}, {"wanted": [{"count": 1}]}, {"wanted": [{"name": "Shock"}]}, {"wanted": [{"name": "Shock", "count": 0}]},
                {"wanted": [{"name": "Shock", "count": True}]}, {"wanted": ["Shock"]}, {"decklist": 4}, {"decklist": "\n// none\n"},
                {"decklist": "1 Shock", "wanted": want("Shock")}, {"decklist": "1 Shock", "deck_name": 4}):
        for path in ("/jobs", "/jobs/estimate"):
            assert ask(r, "POST", path, {"kind": "retrieve", **bad}, want=400)["error"] == "invalid", bad
    assert ask(r, "POST", "/jobs/estimate", {"kind": "intake"}, want=400)["error"] == "invalid"
    got = ask(r, "POST", "/jobs/estimate", {"kind": "retrieve", "decklist": "1 Shock\n0 Shock"}, want=400)
    assert got["detail"]["lines"] == [{"line": 2, "text": "0 Shock", "why": "The number of copies must be from 1 to 9999."}]


def test_with_card_data_a_misspelt_line_is_refused_and_a_card_nobody_owns_is_not_owned(running):
    r = idle(running, cards=True)
    got = ask(r, "POST", "/jobs", {"kind": "retrieve", "decklist": "1 Orka Talgon\n1 Orka Talgin"}, want=400)
    assert (got["error"], [x["line"] for x in got["detail"]["lines"]]) == ("invalid", [2])
    assert estimate(r, decklist="2 orka talgon")["not_owned"] == [{"name": "Orka Talgon", "count": 2}]
    printing = "d25636da-0000-4000-8000-346f9765dd06"
    assert estimate(r, wanted=[{"scryfall_id": printing, "count": 1}])["not_owned"] == [{"name": "Orka Talgon", "count": 1}]
    shelve(r, pockets(r)[0], "Shock")                             # in the catalog, not in this card data: still a card
    assert estimate(r, decklist="1 Shock")["cards"] == 1


def test_a_list_waits_for_what_was_taken_from_the_tray(running):
    """What lies on the tray counts towards a list, so a retrieval is not planned while that is being asked, or not looked at yet."""
    r = idle(running)
    shelve(r, pockets(r)[0], "Shock", "Lightning Bolt", "Shock")
    ended(r, start(r, kind="retrieve", wanted=want("Shock", count=2)))
    pile = r.hw.motion.pockets[r.thread.machine.output].stack
    top = pile[-1]
    take(r, 1)
    item = one(r, "retrieved_tray_not_empty")
    refused(r, "needs_attention", kind="retrieve", wanted=want("Shock"))
    ended(r, start(r, kind="check_columns"))                      # another job goes on beside the question
    pile.append(top)
    closes(r, item, "put_back")
    r.do(lambda m: (m._owe_look(m.output), refused_in_place(m)))

    def owed():                                                   # not through the machine's thread: it looks when nobody calls
        with catalog_file.reading(r.service.catalog_path) as db:
            return db.execute("SELECT COUNT(*) FROM service_tray_look").fetchone()[0]
    r.until(lambda s: s["state"] == "idle" and not owed())
    assert ended(r, start(r, kind="retrieve", wanted=want("Lightning Bolt")))["done"] == 1


def refused_in_place(m):
    why = jobs.refusal(m, m.db, {"kind": "retrieve", "wanted": want("Shock")}, True)
    assert why.code == "busy" and why.detail == {"job": None}


def test_a_doubted_retrieved_tray_ends_the_job_with_nothing_dug(running):
    r = idle(running)
    shelve(r, pockets(r)[0], "Shock", "x1")
    r.do(lambda m: m._mark(m.output, "height_mismatch"))
    assert estimate(r, wanted=want("Shock")).items() >= {"cards": 1, "moves": 0}.items()
    got = ended(r, start(r, kind="retrieve", wanted=want("Shock")))
    assert (got["stopped_because"], outcomes(got)) == ("unavailable", {"unavailable": 1}) and moves(r, got["job_id"]) == []
    assert "The retrieved tray may not hold what the catalog says" in got["message"]


# ---- a full wall, doubles ----------------------------------------------------------------------------------------------------------

def test_with_a_wanted_card_in_every_pocket_the_first_dig_waits_in_scratch(running):
    r = idle(running)
    every = pockets(r)
    ids = [shelve(r, p, "Shock", f"x{p}", f"y{p}")[0] for p in every]
    told = estimate(r, wanted=want("Shock", count=len(every)))
    got = ended(r, start(r, kind="retrieve", wanted=want("Shock", count=len(every))), 100)
    assert got["done"] == len(every) and set(tray(r)) == set(ids) and scratch(r) == [0, 0]
    made = moves(r, got["job_id"])
    assert len(made) == told["moves"] == 3 * len(every) + 2       # two cards moved twice
    assert not {to for _, _, to in made} & set(every[-jobs.KEEP_FOR_RETURNS:])                  # kept for decks that come back
    agrees(r)


@pytest.mark.parametrize("n", range(1, 5))
def test_a_double_on_any_move_still_ends_with_what_was_asked_for(running, n):
    """The job's n-th pick takes two cards: the pair is found where it is set down, and the plan goes on from there."""
    r = idle(running)
    a = pockets(r)[0]
    shelve(r, a, "x0", "x1", "Shock", "x2", "Lightning Bolt", "x3")
    seen = []
    real = r.thread.machine.transfer

    def transfer(*args, **kw):
        seen.append(1)
        if len(seen) == n:
            r.hw.motion.force_next("double")
        return real(*args, **kw)
    r.do(lambda m: setattr(m, "transfer", transfer))
    got = ended(r, start(r, kind="retrieve", wanted=want("Shock", "Lightning Bolt")))
    assert got["stopped_because"] == "delivered" and got["done"] == 2 and scratch(r) == [0, 0]
    assert sorted(r.hw.motion.printings()[r.thread.machine.output]) == ["bolt", "shock"] and outcomes(got) == {"delivered": 2}
    agrees(r)


# ---- a card nobody asked for, left by a job that ended first (T-0402) ----------------------------------------------------------------

def left_with_an_extra_card(running, *names, asked, **request):
    """`names` lie on a pocket. The first delivery from it takes two cards, and the retrieved tray comes into doubt at once, so the job
    ends before the second is taken back. The person counts the tray and says it is right."""
    r = idle(running)
    ids = shelve(r, pockets(r)[0], *names)
    m, seen = r.thread.machine, []
    real = m.transfer

    def transfer(src, dst, *args, **kw):
        if dst != m.output or seen:
            return real(src, dst, *args, **kw)
        seen.append(1)
        r.hw.motion.force_next("double")
        try:
            return real(src, dst, *args, **kw)
        finally:
            m._mark(m.output, "height_mismatch")
    r.do(lambda m: setattr(m, "transfer", transfer))
    ended(r, start(r, kind="retrieve", wanted=asked, **request))
    assert len(tray(r)) == 2 and len(seen) == 1
    closes(r, one(r, "suspect_pocket"), "pocket_is_right")
    agrees(r)
    return r, ids


def as_estimated(r, wanted, **request):
    told = estimate(r, wanted=wanted)
    got = ended(r, start(r, kind="retrieve", wanted=wanted, **request))
    assert (len(moves(r, got["job_id"])), got["total"]) == (told["moves"], told["cards"]) and scratch(r) == [0, 0]
    assert [x["card_id"] for x in told["already_on_tray"]] == [x["card_id"] for x in got["results"] if x["outcome"] == "already_on_tray"]
    agrees(r)
    return got


def test_an_extra_card_of_a_job_that_ended_is_taken_back_by_the_next(running):
    """The wanted card lies on it: that one steps aside and comes back, and still goes out to the deck that asked for it."""
    r, (_, extra, bolt) = left_with_an_extra_card(running, "x0", "x1", "Lightning Bolt", asked=want("Lightning Bolt"), deck_name="Burn")
    assert tray(r) == [extra, bolt]
    shock, = shelve(r, pockets(r)[1], "Shock")
    got = as_estimated(r, want("Shock"), deck_name="Other")
    assert [why for why, _, _ in moves(r, got["job_id"])] == ["dig", "restore", "deliver", "deliver"]
    assert (got["stopped_because"], got["done"], outcomes(got)) == ("delivered", 1, {"delivered": 1}) and "message" not in got
    assert sorted(tray(r)) == sorted([bolt, shock]) and got["results"][0]["card_id"] == shock
    take(r)
    assert {d["name"]: d["cards"] for d in ask(r, "GET", "/decks", schema="DeckList")["decks"]} == {"Burn": 1, "Other": 1}


def out(r):
    """`GET /decks` by name, and the deck each card went out to, by card."""
    decks = ask(r, "GET", "/decks", schema="DeckList")["decks"]
    return ({d["name"]: d["cards"] for d in decks},
            {c["card_id"]: d["name"] for d in decks for c in ask(r, "GET", f"/decks/{d['deck_id'] or 'none'}", schema="Deck")["copies"]})


@pytest.mark.parametrize("other", ["x1", "Lightning Bolt/2"])     # the double is another card, or a second copy of the wanted one
def test_an_extra_card_taken_off_the_tray_goes_out_to_no_deck(running, other):
    """The person empties the tray before a next retrieval could take it back (T-0425)."""
    r, (_, extra, bolt) = left_with_an_extra_card(running, "x0", other, "Lightning Bolt", asked=want("Lightning Bolt"), deck_name="Burn")
    take(r)
    assert out(r) == ({"Burn": 1, "No deck": 1}, {bolt: "Burn", extra: "No deck"})
    agrees(r)


@pytest.mark.parametrize("deck", ["Other", None])
def test_an_extra_card_a_later_list_wanted_goes_out_to_that_lists_deck(running, deck):
    """And to none when that list has no deck: the job that brought it still never asked for it."""
    r, (shock, bolt) = left_with_an_extra_card(running, "Shock", "Lightning Bolt", asked=want("Lightning Bolt"), deck_name="Burn")
    as_estimated(r, want("Shock"), **({"deck_name": deck} if deck else {}))
    as_estimated(r, want("Fire // Ice"), deck_name="Third")       # one that wanted neither changes nothing
    take(r)
    assert out(r)[1] == {bolt: "Burn", shock: deck or "No deck"}


@pytest.mark.parametrize("count, decks", [(2, {"Burn": 2}), (1, {"Burn": 1, "No deck": 1})])
def test_a_second_card_that_came_with_the_last_move_is_held_against_the_list(running, count, decks):
    """The power went before the job could write down its choice again. The log and the list decide, for every card of the pile alike."""
    r, ids = left_with_an_extra_card(running, "Lightning Bolt/2", "Lightning Bolt", asked=want("Lightning Bolt", count=count), deck_name="Burn")

    def as_a_power_cut_leaves_it(m):
        m.db.execute("UPDATE service_job SET detail = json_set(detail, '$.chosen', json_array(?))", (ids[1],))
        m.db.commit()
    r.do(as_a_power_cut_leaves_it)
    take(r)
    assert out(r)[0] == decks and out(r)[1][ids[1]] == "Burn"


def test_the_same_request_takes_the_extra_card_back_and_brings_nothing(running):
    r, (_, extra, bolt) = left_with_an_extra_card(running, "x0", "x1", "Lightning Bolt", asked=want("Lightning Bolt"))
    got = as_estimated(r, want("Lightning Bolt"))
    assert (got["stopped_because"], got["total"], outcomes(got)) == ("delivered", 0, {"already_on_tray": 1}) and tray(r) == [bolt]


def test_an_extra_card_the_next_list_wants_stays_and_counts(running):
    r, (shock, bolt) = left_with_an_extra_card(running, "Shock", "Lightning Bolt", asked=want("Lightning Bolt"))
    got = as_estimated(r, want("Shock"))
    assert moves(r, got["job_id"]) == [] and outcomes(got) == {"already_on_tray": 1} and tray(r) == [shock, bolt]
    got = as_estimated(r, want("Fire // Ice"))                    # and from then on it is a card an earlier list wanted
    assert moves(r, got["job_id"]) == [] and tray(r) == [shock, bolt]


@pytest.mark.parametrize("then", ["Shock", "Lightning Bolt"])
def test_of_two_copies_the_one_the_list_chose_stays(running, then):
    """Also when the next list wants a copy: the one that has stepped aside is the one that counts."""
    r, (extra, bolt) = left_with_an_extra_card(running, "Lightning Bolt/2", "Lightning Bolt", asked=want("Lightning Bolt"))
    as_estimated(r, want(then))
    assert tray(r) == [bolt]


def test_a_second_card_the_list_was_still_short_of_is_no_extra_card(running):
    """The job ended before it could plan again, so only the log and its list say so."""
    r, ids = left_with_an_extra_card(running, "Lightning Bolt/2", "Lightning Bolt", asked=want("Lightning Bolt", count=2))

    def as_a_power_cut_leaves_it(m):
        m.db.execute("UPDATE service_job SET detail = json_set(detail, '$.chosen', json_array(?))", (ids[1],))
        m.db.commit()
    r.do(as_a_power_cut_leaves_it)
    as_estimated(r, want("Shock"))
    assert tray(r) == ids


def test_a_card_an_earlier_list_wanted_stays_when_its_name_is_corrected(running):
    r = idle(running)
    bolt, = shelve(r, pockets(r)[0], "Lightning Bolt")
    shelve(r, pockets(r)[1], "Shock")
    ended(r, start(r, kind="retrieve", wanted=want("Lightning Bolt")))

    def corrected(m):
        m.db.execute("INSERT INTO ident_log (ts, card_id, scryfall_id, source, confidence) VALUES ('t', ?, 'shock', 'user', 1)", (bolt,))
        m.db.commit()
    r.do(corrected)
    assert retrieval_now(r, "Fire // Ice")["extra"] == [] and retrieval_now(r, "Fire // Ice")["before"] == [bolt]


def retrieval_now(r, name):
    return r.do(lambda m: retrieval.begin(m.db, want(name))[0])


# ---- interruptions --------------------------------------------------------------------------------------------------------------------

def in_scratch(running, where="carrying"):
    """A job held with a card of its dig on scratch: no pocket is free of wanted cards. Returns also its id and the hold."""
    r = idle(running)
    for p in pockets(r):
        shelve(r, p, "Shock", f"x{p}", f"y{p}")
    n = []
    there, go = threading.Event(), threading.Event()

    def hook(at):
        if at == where:
            n.append(1)
            if len(n) == 2:
                there.set()
                assert go.wait(60)
    r.do(lambda m: setattr(m, "hook", hook))
    going = start(r, kind="retrieve", wanted=want("Shock", count=len(pockets(r))))
    assert there.wait(20)
    return r, going, go


def test_a_cancel_undoes_a_dig(running):
    r, going, go = in_scratch(running)
    assert ask(r, "POST", f"/jobs/{going}/cancel", schema="Job", want=202, headers={})["state"] == "running"
    go.set()
    got = ended(r, going)
    assert (got["state"], got["stopped_because"], got["results"]) == ("cancelled", "cancelled", [])
    assert scratch(r) == [0, 0] and [why for why, _, _ in moves(r, going)] == ["dig", "dig", "restore", "restore"]
    agrees(r)
    assert r.status()["state"] == "idle"


def test_a_cancel_while_a_person_is_needed_ends_at_once_and_the_next_retrieval_empties_scratch(running):
    r, going, go = in_scratch(running)
    twin = r.hw.motion
    twin.pull_tray(r.thread.machine.input)
    go.set()
    waiting(r, going)
    ask(r, "POST", f"/jobs/{going}/cancel", schema="Job", want=202, headers={})
    assert ended(r, going)["state"] == "cancelled" and sum(scratch(r)) == 2
    twin.push_tray(r.thread.machine.input)
    r.until(lambda s: s["state"] == "idle")
    told = estimate(r, wanted=want("Shock"))
    got = ended(r, start(r, kind="retrieve", wanted=want("Shock")))
    assert got["done"] == 1 and scratch(r) == [0, 0] and len(moves(r, got["job_id"])) == told["moves"]
    agrees(r)


def restarted(r, running, folder, state="idle"):
    twin = r.hw.motion
    again = running(folder, before=lambda hw: (setattr(hw, "motion", twin), setattr(hw, "camera_settings", r.hw.camera_settings)))
    again.until(lambda s: s["state"] == state)
    return again


@pytest.mark.parametrize("where", ["at_dst_down", "carrying"])
def test_a_power_cut_in_a_dig_ends_the_job_and_the_same_request_brings_the_rest(running, tmp_path, where):
    """The decision of finding T-0360: nothing starts to move cards by itself when the power comes back."""
    r, going, go = in_scratch(running, where)
    copy = tmp_path / "after"                                     # the disk as the power cut left it: that thread never goes on
    copy.mkdir()
    for file in tmp_path.iterdir():
        if file.is_file() and file.name != "service.lock":
            (copy / file.name).write_bytes(file.read_bytes())
    r.hw.motion.power_loss()
    again = restarted(r, running, copy, "waiting_for_person" if where == "carrying" else "idle")
    got = job(again, going)
    assert (got["state"], got["stopped_because"], got["done"]) == ("failed", "restarted", 0) and "seconds_left" not in got
    if where == "carrying":                                       # with the pump off the card fell back into the pocket's mouth
        jam = one(again, "jam")
        r.hw.motion.clear_jam(jam["where"]["pocket_id"], "out")
        closes(again, jam, "taken_out")
    assert sum(scratch(again)) == (1 if where == "carrying" else 2)        # what a cut dig leaves there is where the catalog has it
    agrees(again)
    n = len(pockets(again))
    got = ended(again, start(again, kind="retrieve", wanted=want("Shock", count=n)), 100)
    assert (got["stopped_because"], got["done"]) == ("delivered", n) and scratch(again) == [0, 0]
    agrees(again)
    go.set()


def test_after_a_restart_what_was_delivered_counts_and_goes_out_to_its_deck(running, tmp_path):
    r = idle(running)
    a, b = pockets(r)[:2]
    shock, = shelve(r, a, "Shock")
    bolt, *_ = shelve(r, b, "Lightning Bolt", "x1")
    ended(r, start(r, kind="retrieve", wanted=want("Shock")))
    ended(r, start(r, kind="retrieve", wanted=want("Shock", "Lightning Bolt"), deck_name="  Burn "))        # one of them lies there already
    r.close()
    r.hw.motion.pockets[r.thread.machine.output].stack.clear()    # emptied while the service was off
    again = restarted(r, running, tmp_path)
    again.until(lambda s: s["counts"]["checked_out"] == 2)
    decks = ask(again, "GET", "/decks", schema="DeckList")["decks"]
    assert [(d["name"], d["cards"]) for d in decks] == [("Burn", 2)]
    shelve(again, a, "Shock")
    ended(again, start(again, kind="retrieve", wanted=want("Shock"), deck_name="burn"))         # the same deck, capitals aside
    take(again)
    assert [(d["name"], d["cards"]) for d in ask(again, "GET", "/decks", schema="DeckList")["decks"]] == [("Burn", 3)]


def test_a_tray_partly_emptied_in_the_job_pauses_it_until_a_person_says(running):
    r = idle(running)
    a = pockets(r)[0]
    ids = shelve(r, a, "Shock", "x1", *["Lightning Bolt"] * 4)
    wanted = [*want("Lightning Bolt", count=4), *want("Shock")]
    out, twin, n = r.thread.machine.output, r.hw.motion, []

    def hook(at):                                                 # with four on the tray, in the dig for the last one
        if at == "carrying":
            n.append(1)
            if len(n) == 5:
                twin.pull_tray(out)
    r.do(lambda m: setattr(m, "hook", hook))
    going = start(r, kind="retrieve", wanted=wanted)
    waiting(r, going)
    assert r.status()["state"] == "tray_open"
    pile = twin.pockets[out].stack
    del pile[-2:]
    twin.push_tray(out)
    item = one(r, "retrieved_tray_not_empty")
    now = waiting(r, going)
    assert now["done"] == 4 and r.status()["state"] == "waiting_for_person" and now["results"][0]["outcome"] == "delivered"
    del pile[:]
    assert "closed_at" in answer(r, item, "took_all")
    got = ended(r, going)
    assert (got["stopped_because"], got["done"]) == ("delivered", 5) and tray(r) == [ids[0]]    # those taken were delivered
    assert r.status()["counts"]["checked_out"] == 4
    agrees(r)


def test_a_lost_card_is_replaced_by_another_copy(running):
    r = idle(running)
    a, b = pockets(r)[:2]
    first, = shelve(r, a, "Shock")
    second, _ = shelve(r, b, "Shock", "x1")
    at(r, "carrying", lambda: r.hw.motion.fail_next("goto_pocket", "Lost communication with MCU 'mcu'"))
    going = start(r, kind="retrieve", wanted=want("Shock"))
    closes(r, one(r, "fault"), "fault_cleared")
    closes(r, one(r, "loose_card"), "looked")
    got = ended(r, going)
    assert (got["stopped_because"], got["done"]) == ("delivered", 1) and tray(r) == [second]
    assert r.status()["counts"]["missing"] == 1
    agrees(r)


def test_a_catalog_from_before_this_task_gets_the_column(running, tmp_path):
    r = idle(running)
    r.close()
    db = catalog_file.open_catalog(tmp_path / catalog_file.NAME, [])
    db.execute("ALTER TABLE service_job DROP COLUMN detail")
    db.execute("INSERT INTO service_job (seq, job_id, kind, request, state, started_at, ended_at) VALUES (1, 'job-1', 'intake', '{}', 'finished', 't', 't')")
    db.commit()
    db.close()
    r = restarted(r, running, tmp_path)
    shelve(r, pockets(r)[0], "Shock")
    assert job(r, "job-1")["results"] == [] and ended(r, start(r, kind="retrieve", wanted=want("Shock")))["done"] == 1


# ---- the planner, without a machine ----------------------------------------------------------------------------------------------------

def test_a_pocket_is_where_the_twin_has_it():
    for columns in (2, 3, 4):
        for p in Twin(wall=P.Wall(columns)).pockets.values():
            x, y, _ = p.xyz
            assert retrieval.position(p.pocket_id) == (x, y, p.level)


def test_an_extra_card_under_more_cards_than_scratch_takes_stays_and_the_plan_ends(tmp_path):
    """Else those above it would go to scratch and come back for ever. With one card fewer it is dug out."""
    db = catalog_file.open_catalog(tmp_path / "catalog.db", Twin().pockets.values())
    room = 6                                                      # little is left, as when a cut dig's cards lie there
    for above in (room, room + 1):
        pic = retrieval.Picture(db)
        pic.capacity.update(dict.fromkeys(pic.scratch, room // 2))
        pile = pic.stacks[pic.output]
        pile += range(above + 1)
        pic.where = dict.fromkeys(pile, pic.output)
        n, _ = retrieval.play(pic, set(), {0})
        assert (n, sorted(pile)) == ((2 * room + 1, list(range(1, above + 1))) if above == room else (0, list(range(above + 1))))
        assert not any(pic.stacks[p] for p in pic.scratch)


def test_a_deck_from_a_full_wall(tmp_path, capsys):
    """100 cards out of 2,465, as finding T-0062 plans them: every wanted card out, none lost, the pockets kept for returns not
    used, and the plan is made while a person waits."""
    db = catalog_file.open_catalog(tmp_path / "catalog.db", Twin().pockets.values())
    rng = random.Random(3)
    storage = [p for (p,) in db.execute("SELECT pocket_id FROM pocket WHERE role = 'storage' ORDER BY pocket_id")]
    names = [f"n{rng.randrange(1200)}" for _ in range(2465)]
    db.executemany("INSERT INTO printing VALUES (?, ?, ?, 'x', '', '1', '', '', '')", [(n, f"name:{n}", n) for n in sorted(set(names))])
    db.executemany("INSERT INTO card VALUES (?, 't')", [(i,) for i in range(len(names))])
    db.executemany("INSERT INTO placement VALUES (?, ?, ?)", [(i, storage[i % 27], i // 27) for i in range(len(names))])
    db.executemany("INSERT INTO ident_log (ts, card_id, scryfall_id, source) VALUES ('t', ?, ?, 'vision')", list(enumerate(names)))
    db.commit()
    deck = want(*rng.sample(sorted(set(names)), 100))
    began = time.perf_counter()
    told = retrieval.estimate(db, deck, 31)
    planned = time.perf_counter() - began
    began = time.perf_counter()
    kept, bring = retrieval.begin(db, deck)
    at = retrieval.Standing(db, deck, kept)
    stood = time.perf_counter() - began
    pic, left, seen = at.pic, set(at.bring), Counter()
    while (move := retrieval.next_move(pic, left)) is not None:
        seen[move.reason] += 1
        assert move.dst not in storage[-jobs.KEEP_FOR_RETURNS:]
        pic.apply(move)
        left -= set(pic.stacks[pic.output][-1:])
    assert (told["cards"], told["moves"]) == (bring, sum(seen.values())) == (100, told["moves"]) and seen["deliver"] == 100 and not left
    assert set(pic.stacks[pic.output]) == at.bring and len(pic.where) == 2465 and not any(pic.stacks[p] for p in pic.scratch)
    assert told["moves"] < 1500 and 1 < told["seconds"] / 3600 < 6 and seen["restore"] < 120
    with capsys.disabled():
        print(f"\n[timing, this computer, not a Pi] a 100-card deck from 2465 cards: {told['moves']} moves, {told['seconds'] / 3600:.1f} h; "
              f"estimate {planned * 1000:.0f} ms, one step's plan {stood * 500:.0f} ms")
