"""A doubted pocket checked by the machine, over HTTP (ICD-04 2b and 2d; T-0366): `jobs._reverify`, begun by the answer
`reverify` to a `suspect_pocket` item. As in `test_attention.py`: through a socket, on the twin and the simulated camera, and the
catalog is held to what the twin really has (`agrees`)."""
import time

import pytest

import jobs
import wall
from test_attention import agrees, answer, closes, listed
from test_jobs import Held, ask, ended, job, ready, waiting
from test_serve import running, storage  # noqa: F401  (`running` is a fixture)

RUNS = {"kind": "reverify", "state": "finished"}


def piled(running, **kw):
    """Idle, the three cards of the feed tray in one storage pocket, and that pocket in doubt. Returns also its item."""
    r = ready(running, **kw)
    ended(r, ask(r, "POST", "/jobs", {"kind": "intake"}, "JobCreated", 201)["job_id"])

    def pile(m):
        first, *others = [p for p in storage(m.db) if m._count(p)]
        for p in others:
            m.transfer(p, first)
        return first
    pocket = r.do(pile)
    return r, pocket, doubted(r, pocket)


def doubted(r, pocket):
    ask(r, "POST", f"/pockets/{pocket}/suspect", schema="PocketRow")
    return about(r, pocket)


def about(r, pocket):
    return next(i for i in listed(r) if i["kind"] == "suspect_pocket" and i["where"]["pocket_id"] == pocket)


def check(r, item):
    """Answer `reverify`: the id of the job it started. The item is not closed by the answer."""
    before = r.do(lambda m: m.db.execute("SELECT COUNT(*) FROM service_job").fetchone()[0])
    assert "closed_at" not in answer(r, item, "reverify")
    new = ask(r, "GET", "/jobs", schema="JobList")["jobs"][0]
    assert new["job_id"] == f"job-{before + 1}" and new["kind"] == "reverify"
    return new["job_id"]


def on_card(r, n, name, do):
    """Run `do()` on the machine's thread when the n-th cycle from now reaches `name`."""
    seen = []
    r.do(lambda m: setattr(m, "hook", lambda at: at == name and (seen.append(1), len(seen) == n and do())))


def cards(r, *pockets):
    return r.do(lambda m: [m._count(p) for p in pockets])


def doubts(r):
    return {i["where"]["pocket_id"]: i["detail"]["cause"] for i in listed(r) if i["kind"] == "suspect_pocket"}


def scratch(r):
    return r.thread.machine.scratch


def test_a_doubted_pocket_is_checked_and_its_cards_are_put_back(running):
    r, pocket, item = piled(running)
    assert item["choices"] == ["pocket_is_right", "reverify"] and item["detail"]["reverify_seconds"] == 93
    with Held(r, "carrying") as held:
        going = check(r, item)
        assert held.there.wait(20)
        assert about(r, pocket) == item and answer(r, item, "reverify", want=409) == "busy"     # open, and one job at a time
        now = job(r, going)
        assert (now["state"], now["done"], now["total"]) == ("running", 0, 6)
        assert r.status()["job"]["job_id"] == going
    got = ended(r, going)
    assert got.items() >= {**RUNS, "done": 6, "total": 6}.items() and not {"message", "stopped_because"} & set(got)
    assert len(got["results"]) == 3 and all((x["placed"], x["pocket_id"]) == ("pocket", pocket) and "outcome" not in x for x in got["results"])
    assert listed(r) == [] and cards(r, pocket, *scratch(r)) == [3, 0, 0]
    assert answer(r, item, "reverify", want=404) == "not_found"
    agrees(r)


def test_a_card_that_is_not_there_is_said_to_be_missing(running):
    r, pocket, _ = piled(running)
    r.hw.motion.pockets[pocket].stack.pop(0)                      # a hand took the lowest one
    got = ended(r, check(r, about(r, pocket)))
    assert got.items() >= {**RUNS, "done": 4, "total": 4}.items() and "1 card the catalog had" in got["message"]
    assert [x.get("placed") for x in got["results"]].count(None) == 1 and r.status()["counts"]["stored"] == 2
    agrees(r)


# ---- the two pockets it needs --------------------------------------------------------------------------------------------------

def test_the_hold_and_the_spare_are_empty_and_trusted_whatever_the_scratch_pockets_hold(running):
    r, pocket, item = piled(running)
    a, b = scratch(r)
    free = [p for p in r.do(lambda m: storage(m.db)) if p != pocket]
    near = lambda p: next(q for q in free if wall.level_of(q) == wall.level_of(p))      # its own level first (T-0447)
    holds = lambda p=pocket: r.do(lambda m: jobs.holds(m.db, p))
    assert wall.level_of(pocket) == wall.level_of(a) != wall.level_of(b)
    free.sort(key=lambda q: (wall.level_of(q) != wall.level_of(pocket), q))
    assert holds() == (a, b) and holds(a) == (b, near(a))
    r.do(lambda m: m._mark(b, "user"))
    assert holds() == (a, free[0]) and holds(b) == (a, near(b))
    r.do(lambda m: m.transfer(pocket, a, force=True))             # `a` holds a card now, and is doubted with it (`spread`)
    assert holds() == tuple(free[:2]) and holds(free[-1]) == tuple(sorted(q for q in free[:-1] if wall.level_of(q) == wall.level_of(free[-1]))[:2])
    r.do(lambda m: m._verify(a, "user"))
    assert holds() == tuple(free[:2])                             # trusted again, but not empty
    got = ended(r, check(r, item))
    assert got.items() >= {**RUNS, "done": 4}.items() and cards(r, pocket, a, b, *free[:2]) == [2, 1, 0, 0, 0]
    agrees(r)


def test_the_cards_of_a_doubted_scratch_pocket_go_home(running):
    r, pocket, item = piled(running)
    a = scratch(r)[0]
    r.do(lambda m: [m.transfer(pocket, a, force=True) for _ in range(2)])
    closes(r, about(r, pocket), "pocket_is_right")
    got = ended(r, check(r, about(r, a)))
    assert got.items() >= {**RUNS, "done": 4}.items() and {x["pocket_id"] for x in got["results"]} == {pocket}
    assert cards(r, pocket, *scratch(r)) == [3, 0, 0] and listed(r) == []
    r.do(lambda m: m.transfer(pocket, a))                         # home is doubted now: where a new card would go
    r.do(lambda m: [m._mark(p, "user") for p in (pocket, a)])
    [card] = ended(r, check(r, about(r, a)))["results"]
    assert card["pocket_id"] not in (pocket, *scratch(r)) and doubts(r) == {pocket: "user"}
    agrees(r)


def test_with_no_two_free_pockets_it_is_refused_and_the_item_stays(running):
    r, pocket, item = piled(running)
    others = [p for p in r.do(lambda m: storage(m.db)) if p != pocket]
    r.do(lambda m: [m._mark(p, "user") for p in others + scratch(r)[:1]])
    before = listed(r)
    assert answer(r, item, "reverify", want=409) == "wall_full" and listed(r) == before
    assert r.status()["last_job"]["kind"] == "intake" and r.do(lambda m: m.db.execute("SELECT COUNT(*) FROM service_reverify").fetchone()[0]) == 0


def test_what_else_refuses_it(running, monkeypatch):
    r, pocket, item = piled(running)
    m, twin = r.thread.machine, r.hw.motion
    with monkeypatch.context() as full:
        full.setattr(jobs, "_full", lambda db, pocket: pocket == m.reject)
        assert answer(r, item, "reverify", want=409) == "reject_tray_full"
    why, m.station.why_not = m.station.why_not, lambda *a: "settings_changed"
    status, m.station.status = m.station.status, lambda *a: {"calibrated": False, "why": "settings_changed"}
    assert answer(r, item, "reverify", want=409) == "camera_uncalibrated"
    index, m.station.index = m.station.index, None
    assert answer(r, item, "reverify", want=409) == "no_card_data"
    m.station.index, m.station.why_not, m.station.status = index, why, status
    twin.open_cover()
    r.until(lambda s: "opened_at" in s["covers"])
    assert answer(r, item, "reverify", want=409) == "cover_open" and listed(r) == [item]
    twin.close_cover()
    r.until(lambda s: s["covers"]["closed"] and s["state"] == "idle")
    ask(r, "POST", "/stop", want=202)
    r.until(lambda s: s["state"] == "fault")
    assert answer(r, item, "reverify", want=409) == "machine_fault" and about(r, pocket) == item


def test_a_doubted_tray_is_a_persons_to_look_at(running):
    r = ready(running)
    r.do(lambda m: [m._mark(p, "height_mismatch") for p in (m.output, m.reject)])
    assert [i["detail"].get("tray") for i in listed(r)] == ["retrieved", "reject"]                # T-0431
    for item in listed(r):
        assert item["choices"] == ["pocket_is_right"] and set(item["detail"]) == {"cause", "cards", "tray"}
        assert answer(r, item, "reverify", want=400) == "invalid"
        closes(r, item, "pocket_is_right")
    assert listed(r) == []


# ---- stopped in the emptying: the job goes on from the readings it has, on the same hold (T-0306) ------------------------------------

def prompted(r, going, kind):
    """The item the job waits for. Just after an answer the job still shows the wait that was answered, with no item: look again."""
    end = time.monotonic() + 30
    while waiting(r, going) and not (got := [i for i in listed(r) if i["kind"] == kind]):
        assert time.monotonic() < end, r.thread.machine.trace[-5:]
        time.sleep(0.02)
    [item] = got
    assert item.get("job_id") == going
    return item


def broken(r, going, kind, clear="top", said="nothing_moved"):
    """Answer what the job waits for, as a person would."""
    item = prompted(r, going, kind)
    if kind == "jam":
        r.hw.motion.clear_jam(item["where"]["pocket_id"], clear)
        closes(r, item, {"top": "pushed_in", "out": "taken_out"}[clear])
    elif kind == "cover_open":
        r.hw.motion.close_cover()
        r.until(lambda s: s["covers"]["closed"])
        closes(r, item, said)
    else:
        closes(r, item, "fault_cleared")
        closes(r, prompted(r, going, "loose_card"), "looked")


def trouble(r, n, kind):
    """In the n-th cycle from now."""
    twin = r.hw.motion
    on_card(r, n, "carrying", {"jam": lambda: twin.force_next("jam"), "cover_open": twin.open_cover,
                               "fault": lambda: twin.fail_next("goto_station" if n < 4 else "goto_pocket", "Lost communication with MCU 'mcu'")}[kind])


@pytest.mark.parametrize("kind, back", [("jam", 3), ("cover_open", 3), ("fault", 2)])
def test_stopped_in_the_emptying_it_goes_on_and_nothing_is_left_in_doubt(running, kind, back):
    """The one card fewer after a fault is the one that fell; the person has it."""
    r, pocket, item = piled(running)
    trouble(r, 2, kind)
    going = check(r, item)
    broken(r, going, kind)
    got = ended(r, going)
    assert got.items() >= RUNS.items() and got["done"] == got["total"] == 2 * back
    assert listed(r) == [] and cards(r, pocket, *scratch(r)) == [back, 0, 0]
    agrees(r)


@pytest.mark.parametrize("ask_for", ["pocket", "hold"])
def test_a_check_ended_half_way_goes_on_whichever_of_its_pockets_is_asked_for(running, ask_for):
    """Cancelled with two of three cards on the hold: two pockets in doubt, each an item. A check of either is the rest of the first one,
    so its total is the card still to come out and three to go back."""
    r, pocket, item = piled(running)
    on_card(r, 2, "carrying", lambda: r.thread.cancel(r.thread.jobs.job_id))
    assert ended(r, check(r, item))["state"] == "cancelled"
    hold = scratch(r)[0]
    assert doubts(r) == {pocket: "user", hold: "reverify_stopped"}
    r.do(lambda m: setattr(m, "hook", lambda name: None))
    got = ended(r, check(r, about(r, {"pocket": pocket, "hold": hold}[ask_for])))
    assert got.items() >= {**RUNS, "done": 4, "total": 4}.items() and len(got["results"]) == 3
    assert listed(r) == [] and cards(r, pocket, *scratch(r)) == [3, 0, 0]
    agrees(r)


def test_a_hold_a_hand_was_in_is_doubted_and_the_job_goes_on_with_the_rest(running):
    """The cover comes off between two cards and the card on the hold is taken: the hold's touch says so, and the job begins again with
    what is left in the pocket, onto two other pockets."""
    r, pocket, item = piled(running)
    hold = scratch(r)[0]
    with Held(r, "released") as held:
        going = check(r, item)
        assert held.there.wait(20)
        r.thread.call(lambda m: r.hw.motion.open_cover())
    prompted(r, going, "cover_open")
    r.hw.motion.pockets[hold].stack.pop()
    broken(r, going, "cover_open")
    got = ended(r, going)
    assert got["state"] == "finished" and doubts(r) == {hold: "reverify_stopped"} and cards(r, pocket, *scratch(r)) == [2, 1, 0]
    got = ended(r, check(r, about(r, hold)))                      # and the hold's own check finds it empty
    assert got["state"] == "finished" and "1 card" in got["message"] and listed(r) == [] and cards(r, pocket, *scratch(r)) == [2, 0, 0]
    agrees(r)


def test_a_card_taken_out_of_a_jam_is_not_put_back(running):
    r, pocket, item = piled(running)
    trouble(r, 2, "jam")
    going = check(r, item)
    broken(r, going, "jam", "out")
    got = ended(r, going)
    assert got["state"] == "finished" and "1 card" in got["message"] and cards(r, pocket, *scratch(r)) == [2, 0, 0] and listed(r) == []
    agrees(r)


def test_a_cover_opened_between_two_cards_stops_the_emptying_and_it_goes_on(running):
    r, pocket, item = piled(running)
    with Held(r, "released") as held:
        going = check(r, item)
        assert held.there.wait(20)
        r.thread.call(lambda m: r.hw.motion.open_cover())       # taken between the first card and the second
    broken(r, going, "cover_open")
    assert ended(r, going)["state"] == "finished" and listed(r) == [] and cards(r, pocket) == [3]
    agrees(r)


def test_a_tray_pulled_out_in_the_emptying_is_waited_for_and_nothing_is_doubted(running):
    r, pocket, item = piled(running)
    out = r.thread.machine.output
    on_card(r, 1, "released", lambda: r.hw.motion.pull_tray(out))
    going = check(r, item)
    waiting(r, going)
    assert r.status()["state"] == "tray_open" and [i["id"] for i in listed(r)] == [item["id"]]
    r.hw.motion.push_tray(out)
    got = ended(r, going)
    assert got.items() >= {**RUNS, "done": 6}.items() and listed(r) == [] and cards(r, pocket) == [3]
    agrees(r)


def test_it_does_not_begin_a_fourth_time(running):
    """A person says each time that cards were touched, so no reading is kept and each begins afresh on two other pockets."""
    r, pocket, item = piled(running)
    twin = r.hw.motion
    r.do(lambda m: setattr(m, "hook", lambda at: at == "carrying" and twin.open_cover()))
    going = check(r, item)
    for _ in range(jobs.CHECK_STARTS):
        broken(r, going, "cover_open", said="cards_touched")
    got = ended(r, going)
    assert (got["state"], got["stopped_because"], got["done"]) == ("failed", "unavailable", 3) and "too often" in got["message"]
    assert sorted(doubts(r).values()) == ["reverify_stopped"] * 3 + ["user"]
    agrees(r)


# ---- stopped in the putting back: the pocket is checked, its hold is trusted, and it goes on ------------------------------------------

@pytest.mark.parametrize("kind, back", [("jam", 3), ("cover_open", 3), ("fault", 2)])
def test_stopped_in_the_putting_back_it_goes_on_and_nothing_is_doubted(running, kind, back):
    r, pocket, item = piled(running)
    trouble(r, 5, kind)
    going = check(r, item)
    broken(r, going, kind)
    got = ended(r, going)
    assert got.items() >= RUNS.items() and doubts(r) == {} and cards(r, pocket, *scratch(r)) == [back, 0, 0]
    assert answer(r, item, "reverify", want=404) == "not_found"
    agrees(r)


@pytest.mark.parametrize("n, doubt, where", [(2, True, [1, 2, 0]), (5, False, [2, 1, 0])])
def test_a_cancel_ends_it_after_the_card_in_hand(running, n, doubt, where):
    r, pocket, item = piled(running)
    a = scratch(r)[0]
    ids = []
    on_card(r, n, "carrying", lambda: ids.append(r.thread.cancel(r.thread.jobs.job_id)))
    got = ended(r, check(r, item))
    assert ids == [True] and (got["state"], got["stopped_because"], got["done"], got["total"]) == ("cancelled", "cancelled", n, 6)
    assert doubts(r) == ({pocket: "user", a: "reverify_stopped"} if doubt else {}) and cards(r, pocket, *scratch(r)) == where
    agrees(r)


@pytest.mark.parametrize("n, doubt", [(2, True), (5, False)])
def test_a_cancel_while_it_waits_for_a_jam(running, n, doubt):
    r, pocket, item = piled(running)
    trouble(r, n, "jam")
    going = check(r, item)
    jam = prompted(r, going, "jam")
    ask(r, "POST", f"/jobs/{going}/cancel", want=202, headers={})
    assert ended(r, going)["state"] == "cancelled"
    r.hw.motion.clear_jam(jam["where"]["pocket_id"], "top")
    closes(r, jam, "pushed_in")
    assert doubts(r) == ({pocket: "user", scratch(r)[0]: "reverify_stopped"} if doubt else {})
    agrees(r)


def test_stop_now_ends_it_and_the_hold_is_doubted_once_the_card_is_dealt_with(running):
    r, pocket, item = piled(running)
    on_card(r, 2, "over_dst", r.thread.stop_now)
    going = check(r, item)
    got = ended(r, going)
    assert (got["state"], got["stopped_because"]) == ("failed", "stopped")
    for choice in ("fault_cleared", "looked"):
        prompt = listed(r)[0]
        assert choice in prompt["choices"]
        closes(r, prompt, choice)
    assert doubts(r) == {pocket: "user", scratch(r)[0]: "reverify_stopped"} and cards(r, pocket) == [2]
    got = ended(r, check(r, about(r, pocket)))                    # which card fell is known only at the pocket's floor
    assert got["state"] == "finished" and "1 card" in got["message"] and cards(r, pocket) == [1]
    agrees(r)


def test_a_restart_ends_it_and_the_hold_is_doubted(running, tmp_path):
    r, pocket, item = piled(running)
    with Held(r, "carrying") as held:
        going = check(r, item)
        assert held.there.wait(20)
        r.thread._calls.put(None)                                 # taken between the first card and the second
    r.thread.join(20)
    r.close()
    again = running(tmp_path, before=lambda hw: (setattr(hw, "motion", r.hw.motion), setattr(hw, "camera_settings", r.hw.camera_settings)))
    again.until(lambda s: s["state"] == "idle")
    got = job(again, going)
    assert (got["state"], got["stopped_because"], got["done"]) == ("failed", "restarted", 1)
    assert doubts(again) == {pocket: "user", scratch(again)[0]: "reverify_stopped"}
    agrees(again)
