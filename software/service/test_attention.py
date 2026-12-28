"""What the machine asks and what a person answers, over HTTP (ICD-04 2b; T-0359): `attention.py` and its routes.

As in `test_jobs.py` every test asks a running service through a socket, on the twin and the simulated camera, and every answer
is held to `openapi.yaml`, a field it does not list failing too. The catalog is held to what the twin really has (`agrees`).
"""
import json
import threading
import time

import pytest

import api
import attention
import catalog
import catalog_file
import motion
import params as P
import pickplace
import wall
from test_jobs import JSON, Held, ask, ended, job, ready, refused, start, waiting
from test_pickplace import A, B, INPUT, OUTPUT, PowerCut, cut_at, filed
from test_serve import running, storage  # noqa: F401  (`running` is a fixture)


def listed(r):
    got = ask(r, "GET", "/attention", schema="AttentionList")["items"]
    assert len({i["id"] for i in got}) == len(got)
    return got


def one(r, kind, seconds=20):
    """The open item of this kind, once there is one; the only one, counted by `/status`, and the same when asked again."""
    end = time.monotonic() + seconds
    while not (got := listed(r)):
        assert time.monotonic() < end, r.thread.machine.trace[-5:]
        time.sleep(0.02)
    assert [i["kind"] for i in got] == [kind], got
    assert listed(r) == got and r.status()["counts"]["attention"] == 1
    return got[0]


def answer(r, item, choice, want=202, **more):
    got = ask(r, "POST", f"/attention/{item['id']}", {"choice": choice, **more}, "AttentionItem", want)
    return got["error"] if want >= 400 else got


def closes(r, item, choice, **more):
    got = answer(r, item, choice, **more)
    assert got.pop("closed_at") >= item["opened_at"] and got == item
    assert answer(r, item, choice, want=404) == "not_found"          # and no later item has its id
    return got


def agrees(r):
    """Every pocket holds the cards the catalog says, in that order. There is no OCR here, so a card is filed as the best guess
    among the printings of its name (`name_only`): the real one must be one of them (`card_option`)."""
    def options(m):
        out = {}
        for card, pocket in m.db.execute("SELECT card_id, pocket_id FROM placement ORDER BY pocket_id, position").fetchall():
            out.setdefault(pocket, []).append({p for (p,) in m.db.execute("SELECT scryfall_id FROM card_option WHERE card_id = ?", (card,))})
        return out
    believed = r.do(options)
    real = {p: cards for p, cards in r.hw.motion.printings().items() if cards and p != r.thread.machine.input}
    assert {p: len(c) for p, c in real.items()} == {p: len(c) for p, c in believed.items()}
    assert all(card in may for p in real for card, may in zip(real[p], believed[p]))


def at(r, name, do):
    """Run `do()` once, on the machine's thread, when a cycle reaches `name`."""
    once = []
    r.do(lambda m: setattr(m, "hook", lambda n: n == name and not once and (once.append(1), do())))


# ---- each prompt, in an intake that then goes on ----------------------------------------------------------------------------------

@pytest.mark.parametrize("choice, to", [("pushed_in", "top"), ("taken_out", "out")])
def test_a_jam_is_answered_and_the_intake_goes_on(running, choice, to):
    r = ready(running)
    r.hw.motion.force_next("jam")
    going = start(r, kind="intake")
    waiting(r, going)
    item = one(r, "jam")                                          # its pocket is suspect too, and is not a second item
    where = item["where"]
    pocket = r.hw.motion.pockets[where["pocket_id"]]
    assert pocket.lodged and (where["column"], where["level"], where["row"]) == (pocket.column, pocket.level, pocket.row)
    assert where["k"] == pocket.col % P.POCKET_COLS_PER_BLOCK and r.status()["pockets"]["suspect"] == 1
    assert item["cover"] == {"kind": "lid" if pocket.level == 1 else "back", "column": pocket.column}
    assert item["choices"] == ["pushed_in", "taken_out"] and item["job_id"] == going and item["detail"] == {}      # no card_id: not filed yet
    r.hw.motion.open_cover()
    r.until(lambda s: "opened_at" in s["covers"])
    assert answer(r, item, choice, want=409) == "cover_open" and listed(r) == [item]
    r.hw.motion.clear_jam(where["pocket_id"], to)
    r.hw.motion.close_cover()
    r.until(lambda s: s["covers"]["closed"])
    closes(r, item, choice)
    got = ended(r, going)
    assert (got["state"], got["stopped_because"]) == ("finished", "input_empty")
    assert got["done"] == (3 if to == "top" else 2) == r.status()["counts"]["stored"] and listed(r) == []
    agrees(r)


def test_a_wrong_answer_to_a_jam_leaves_the_pocket_to_be_settled(running):
    r = ready(running)
    r.hw.motion.force_next("jam")
    going = start(r, kind="intake")
    waiting(r, going)
    jam = one(r, "jam")
    r.hw.motion.clear_jam(jam["where"]["pocket_id"], "out")
    closes(r, jam, "pushed_in")
    ended(r, going)
    item = one(r, "suspect_pocket")
    assert item["where"] == jam["where"] and item["detail"] == {"cause": "jam", "cards": 1, "reverify_seconds": 31}
    assert item["choices"] == ["pocket_is_right", "reverify"] and answer(r, item, "pushed_in", want=400) == "invalid"
    closes(r, item, "pocket_is_right")
    assert listed(r) == [] and r.status()["pockets"]["suspect"] == 0


def test_a_loose_card_is_answered_and_the_intake_goes_on(running):
    """The firmware shuts down in mid-carry (the twin's own shutdown): a fault, then the card it dropped."""
    r = ready(running)
    going = start_and_fail(r)
    fault = one(r, "fault")
    assert fault["detail"] == {"cause": "shutdown", "card_held": False, "message": r.status()["fault_message"]}     # T-0349
    assert fault["choices"] == ["fault_cleared"]
    assert fault["job_id"] == going and "where" not in fault
    closes(r, fault, "fault_cleared")
    item = one(r, "loose_card")
    assert item["where"] == {"column": item["where"]["column"], "near": True}
    assert item["cover"] == {"kind": "back", "column": item["where"]["column"]}     # the trough is in reach from behind only (T-0497)
    assert "tray" not in item["detail"]                           # it was not on its way to a tray (T-0364)
    assert item["choices"] == ["looked"] and item["job_id"] == going == r.status()["job"]["job_id"]
    assert answer(r, item, "fault_cleared", want=400) == "invalid"
    closes(r, item, "looked")
    got = ended(r, going)
    assert (got["state"], got["done"], len(r.hw.motion.lost)) == ("finished", 2, 1)
    agrees(r)


def start_and_fail(r):
    at(r, "carrying", lambda: r.hw.motion.fail_next("goto_station", "Lost communication with MCU 'mcu'"))
    going = start(r, kind="intake")
    waiting(r, going)
    return going


def test_a_cover_is_answered_only_when_it_is_shut_and_the_intake_goes_on(running):
    r = ready(running)
    at(r, "carrying", r.hw.motion.open_cover)
    going = start(r, kind="intake")
    waiting(r, going)
    item = one(r, "cover_open")
    assert item["choices"] == ["nothing_moved", "cards_touched"] and set(item["detail"]) == {"opened_at"} and item["job_id"] == going
    assert answer(r, item, "nothing_moved", want=409) == "cover_open" and r.hw.motion.held       # the card is still on the cup
    r.hw.motion.close_cover()
    r.until(lambda s: s["covers"]["closed"])
    closes(r, item, "cards_touched")
    got = ended(r, going)
    assert (got["state"], got["done"]) == ("finished", 3)
    agrees(r)


def test_a_fault_with_a_card_held_is_answered_twice_and_the_intake_goes_on(running):
    r = ready(running)
    real, broken = r.hw.motion.vacuum_ok, threading.Event()

    def read():
        if broken.is_set():
            raise OSError("no such device on the bus")
        return real()
    r.hw.motion.vacuum_ok = read
    at(r, "carrying", broken.set)
    going = start(r, kind="intake")
    waiting(r, going)
    first = one(r, "fault")
    assert first["detail"] == {"cause": "sensor_failed", "card_held": True, "sensor": "vacuum"}      # by the journal: it cannot be read
    closes(r, first, "fault_cleared")                             # not repaired: the same fault, another item
    second = one(r, "fault")
    assert second["id"] != first["id"] and second["detail"] == first["detail"] and r.hw.motion.held
    broken.clear()
    closes(r, second, "fault_cleared")
    got = ended(r, going)
    assert (got["state"], got["done"]) == ("finished", 3) and listed(r) == []
    agrees(r)


def test_a_jam_keeps_its_id_across_a_restart(running, tmp_path):
    r = ready(running)
    r.hw.motion.force_next("jam")
    waiting(r, start(r, kind="intake"))
    item = one(r, "jam")
    r.close()
    again = running(tmp_path, before=lambda hw: (setattr(hw, "motion", r.hw.motion), setattr(hw, "camera_settings", r.hw.camera_settings)))
    again.until(lambda s: s["state"] == "waiting_for_person")
    assert {**one(again, "jam"), "opened_at": item["opened_at"]} == item
    r.hw.motion.clear_jam(item["where"]["pocket_id"], "top")
    closes(again, item | {"opened_at": one(again, "jam")["opened_at"]}, "pushed_in")
    agrees(again)


# ---- the retrieved tray (T-0342), "Add a column", a column gone ---------------------------------------------------------------------

def test_the_retrieved_tray_is_asked_about_until_it_is_empty_or_as_it_was(running):
    r = ready(running)
    assert ended(r, start(r, kind="intake"))["done"] == 3
    out = r.hw.motion.pockets[r.thread.machine.output]
    r.do(lambda m: [m.retrieve(c) for (c,) in m.db.execute("SELECT card_id FROM placement").fetchall()])
    assert len(out.stack) == 3
    taken = out.stack.pop
    r.do(lambda m: (m.tray_opened(m.output), taken(), m.tray_closed(m.output)))
    item = one(r, "retrieved_tray_not_empty")
    assert item["choices"] == ["took_all", "put_back"] and item["detail"] == {"cards_estimate": 2} and "where" not in item
    asked = []
    r.do(lambda m: setattr(m, "hook", lambda n: n == "felt" and asked.append(listed(r))))
    taken()
    left = answer(r, item, "took_all")                            # there is one left: the same question stays open
    assert "closed_at" not in left and left == {**item, "detail": {"cards_estimate": 1}} == one(r, "retrieved_tray_not_empty")
    assert asked and all(i == [item] for i in asked)              # and was open while the machine looked
    assert r.status()["counts"]["checked_out"] == 0
    r.hw.motion.open_cover()
    r.until(lambda s: "opened_at" in s["covers"])
    assert answer(r, left, "took_all", want=409) == "cover_open"
    r.hw.motion.close_cover()
    r.until(lambda s: s["covers"]["closed"] and s["wall"]["counted"])
    taken()
    closes(r, left, "took_all")
    s = r.status()
    assert s["counts"]["checked_out"] == 3 and s["state"] == "idle" and listed(r) == []
    agrees(r)


class Paused:
    """The machine's thread, busy with nothing."""

    def __init__(self, r):
        self.r, self.free = r, threading.Event()

    def __enter__(self):
        there = threading.Event()
        self.r.thread.call(lambda m: (there.set(), self.free.wait(60)))
        assert there.wait(30)
        return self

    def __exit__(self, *exc):
        self.free.set()


def test_put_back_changes_nothing_and_an_open_tray_refuses_took_all(running):
    r = ready(running)
    assert ended(r, start(r, kind="intake"))["done"] == 3
    out = r.hw.motion.pockets[r.thread.machine.output]
    r.do(lambda m: [m.retrieve(c) for (c,) in m.db.execute("SELECT card_id FROM placement LIMIT 2").fetchall()])
    card = out.stack.pop()
    r.do(lambda m: (m.tray_opened(m.output), m.tray_closed(m.output)))
    item = one(r, "retrieved_tray_not_empty")
    with Paused(r):
        r.hw.motion.trays[out.pocket_id] = P.TRAY_SEAT_TOLERANCE_MM + 5
        got = ask(r, "POST", f"/attention/{item['id']}", {"choice": "took_all"}, want=409)
        assert (got["error"], got["detail"]) == ("tray_open", {"tray": "retrieved"})
        out.stack.append(card)
        r.hw.motion.trays[out.pocket_id] = 0.0
    closes(r, item, "put_back")
    s = r.status()
    assert s["counts"]["checked_out"] == 0 and s["trays"][1]["state"] == "ready_to_empty" and s["state"] == "idle"
    agrees(r)


# ---- the reject tray (T-0382) -----------------------------------------------------------------------------------------------------

def rejects(r):
    """Three cards filed, and two of them set down on the reject tray, as when their pocket is blocked. The tray's pile."""
    pocket = r.do(lambda m: storage(m.db))[0]
    r.do(lambda m: [m.intake(pocket) for _ in range(3)] + [m.transfer(pocket, m.reject, "reject") for _ in range(2)])
    return r.hw.motion.pockets[r.thread.machine.reject].stack


def feed(r, cards):
    r.do(lambda m: (m.tray_opened(m.input), r.hw.motion.pockets[m.input].stack.extend(cards), m.tray_closed(m.input)))


def test_a_full_reject_tray_that_was_emptied_no_longer_stops_intake_and_its_cards_come_back_as_themselves(running):
    r = ready(running)
    pile = rejects(r)
    r.do(lambda m: (m.db.execute("UPDATE pocket SET capacity = 2 WHERE role = 'reject'"), m.db.commit()))
    ids = {c for (c,) in r.do(lambda m: m.db.execute("SELECT card_id FROM card").fetchall())}
    refused(r, "reject_tray_full", kind="intake")
    taken = pile[:]
    r.do(lambda m: (m.tray_opened(m.reject), pile.clear(), m.tray_closed(m.reject)))
    s = r.status()
    assert s["trays"][2]["state"] == "empty" and not s["trays"][2]["full"] and s["state"] == "idle"
    assert (s["counts"]["stored"], s["counts"]["checked_out"], s["counts"]["missing"], s["counts"]["review"]) == (1, 2, 0, 1)
    feed(r, taken)
    got = ended(r, start(r, kind="intake"))
    assert got["done"] == 2 and {i["card_id"] for i in got["results"]} < ids
    s = r.status()
    assert (s["counts"]["stored"], s["counts"]["checked_out"]) == (3, 0)
    assert r.do(lambda m: m.db.execute("SELECT COUNT(*) FROM card").fetchone()[0]) == 3
    agrees(r)


def test_the_reject_tray_is_asked_about_and_only_an_intake_is_refused_meanwhile(running):
    r = ready(running)
    pile = rejects(r)
    r.do(lambda m: (m.tray_opened(m.reject), pile.pop(), m.tray_closed(m.reject)))
    item = one(r, "reject_tray_not_empty")
    assert item["choices"] == ["took_all", "put_back"] and item["detail"] == {"cards_estimate": 1} and r.status()["state"] == "waiting_for_person"
    refused(r, "needs_attention", kind="intake")
    ended(r, start(r, kind="check_columns"))
    with Paused(r):
        r.hw.motion.trays[r.thread.machine.reject] = P.TRAY_SEAT_TOLERANCE_MM + 5
        got = ask(r, "POST", f"/attention/{item['id']}", {"choice": "took_all"}, want=409)
        assert (got["error"], got["detail"]) == ("tray_open", {"tray": "reject"})
        r.hw.motion.trays[r.thread.machine.reject] = 0.0
    left = answer(r, item, "took_all")                            # there is one left: the same question stays open
    assert "closed_at" not in left and left["id"] == item["id"]
    pile.clear()
    closes(r, left, "took_all")
    s = r.status()
    assert s["state"] == "idle" and s["counts"]["checked_out"] == 2 and listed(r) == []
    agrees(r)


def test_an_intake_waits_for_the_answer_about_the_reject_tray_and_goes_on(running):
    """The tray comes out while a card is carried; the feed tray is not touched again before the answer."""
    r = ready(running)
    pocket, reject = r.do(lambda m: storage(m.db))[0], r.thread.machine.reject
    for _ in range(2):
        r.do(lambda m: (m.intake(pocket), m.transfer(pocket, reject, "reject")))
    pile, top = r.hw.motion.pockets[reject].stack, []

    def out():
        r.hw.motion.trays[reject] = P.TRAY_SEAT_TOLERANCE_MM + 5
        top.append(pile.pop())
    at(r, "carrying", out)
    going = start(r, kind="intake")
    r.until(lambda s: s["state"] == "tray_open")
    r.hw.motion.trays[reject] = 0.0
    item = one(r, "reject_tray_not_empty")
    waiting(r, going)
    assert r.status()["state"] == "waiting_for_person" and "ended_at" not in job(r, going)
    pile.append(top[0])
    closes(r, item, "put_back")
    got = ended(r, going)
    assert (got["state"], got["stopped_because"], got["done"]) == ("finished", "input_empty", 1)
    agrees(r)


def test_a_full_reject_tray_pulled_out_during_an_intake_does_not_end_it(running):
    """It may come back empty, and does: nobody is asked, and the intake goes on to the end of the feed tray."""
    r = ready(running)
    pocket, reject = r.do(lambda m: storage(m.db))[0], r.thread.machine.reject
    for _ in range(2):
        r.do(lambda m: (m.intake(pocket), m.transfer(pocket, reject, "reject")))

    def out():
        r.thread.machine.db.execute("UPDATE pocket SET capacity = 2 WHERE role = 'reject'")
        r.thread.machine.db.commit()
        r.hw.motion.trays[reject] = P.TRAY_SEAT_TOLERANCE_MM + 5
        r.hw.motion.pockets[reject].stack.clear()
    at(r, "carrying", out)
    going = start(r, kind="intake")
    r.until(lambda s: s["state"] == "tray_open")
    r.hw.motion.trays[reject] = 0.0
    got = ended(r, going)
    assert (got["state"], got["stopped_because"], got["done"]) == ("finished", "input_empty", 1) and listed(r) == []
    assert r.status()["counts"]["checked_out"] == 2
    agrees(r)


def test_a_column_added_and_the_check_of_it_have_their_item_and_their_job(running):
    r = ready(running)
    columns = r.status()["wall"]["columns"]
    adding = start(r, kind="add_column")
    waiting(r, adding)
    item = one(r, "add_column")
    assert item["choices"] == [] and item["detail"] == {"steps": ["cap", "base", "bins", "frame", "lid", "cap"]} and item["job_id"] == adding
    assert answer(r, item, "put_back", want=400) == "invalid"
    r.hw.motion.open_cover()
    r.until(lambda s: "opened_at" in s["covers"])
    r.hw.motion.close_cover()
    r.hw.motion.add_column()
    assert ended(r, adding)["results"] == [{"column": columns, "state": "ready"}] and listed(r) == []


def test_a_check_the_service_starts_by_itself_is_a_job(running):
    """A column put on between jobs, with nobody asking for a check: the count finds it, and the check has an id, refuses a second
    job as `busy`, can be cancelled, and is made again after the next count."""
    r = ready(running)
    columns, before = r.status()["wall"]["columns"], len(ask(r, "GET", "/jobs?limit=100")["jobs"])
    there, go = threading.Event(), threading.Event()
    real = r.hw.motion.cal_touch
    r.hw.motion.cal_touch = lambda *a, **k: (there.set(), go.wait(30), real(*a, **k))[2]
    on_between_jobs(r, r.hw.motion.add_column)
    assert there.wait(30)
    s = r.status()
    own = s["job"]
    assert (s["state"], own["kind"], own["state"], own["results"]) == ("running", "check_columns", "running", [])
    assert refused(r, "busy", kind="intake")["job"]["job_id"] == own["job_id"] and job(r, own["job_id"])["kind"] == "check_columns"
    ask(r, "POST", f"/jobs/{own['job_id']}/cancel", want=202, headers={})
    go.set()
    assert ended(r, own["job_id"])["state"] == "cancelled" and r.status()["wall"]["column_states"][columns]["state"] == "uncalibrated"
    on_between_jobs(r, lambda: None)                              # a cover off and on: another count
    s = r.until(lambda s: s["wall"]["column_states"][columns]["state"] == "ready" and s["job"] is None)
    got = job(r, s["last_job"]["job_id"])
    assert (got["kind"], got["state"], got["results"]) == ("check_columns", "finished", [{"column": columns, "state": "ready"}])
    assert len(ask(r, "GET", "/jobs?limit=100")["jobs"]) == before + 2


def on_between_jobs(r, change):
    """A person opens the wall with no job running, changes it and shuts it, as the service's watch sees it."""
    r.do(lambda m: r.hw.motion.park())
    r.hw.motion.open_cover()
    r.until(lambda s: "opened_at" in s["covers"])
    with Paused(r):
        change()
        r.hw.motion.close_cover()


def test_a_column_taken_off_is_asked_about_and_the_catalog_follows(running):
    r = ready(running)
    for _ in range(4 - r.status()["wall"]["columns"]):
        n = r.status()["wall"]["columns"]
        on_between_jobs(r, r.hw.motion.add_column)
        r.until(lambda s: s["wall"]["columns"] == n + 1 and s["wall"]["column_states"][n]["state"] == "ready" and s["job"] is None)
    r.do(lambda m: [m.intake(wall.column_pockets(c)[0]) for c in (2, 3, 3)])
    agrees(r)
    on_between_jobs(r, lambda: r.hw.motion.remove_column(2))
    r.until(lambda s: s["wall"]["columns"] == 3 and s["wall"]["counted"] and s["state"] == "idle")
    everything = listed(r)
    item = everything[0]
    assert item["kind"] == "column_missing" and item["choices"] == ["put_back", "gone", "taken"] and "job_id" not in item
    assert item["detail"] == {"absent": [3], "cards": 2, "ask_which": [2, 3]}
    assert {i["kind"] for i in everything[1:]} == {"suspect_pocket"} and len(everything) == 13 == r.status()["counts"]["attention"]
    for bad in ({}, {"column": 1}, {"column": True}, {"column": "2"}, {"column": 2.0}):
        assert answer(r, item, "taken", want=400, **bad) == "invalid"
    assert answer(r, item, "put_back") == item and listed(r)[0] == item           # nothing until the count rises
    r.hw.motion.trays[r.thread.machine.reject] = P.TRAY_SEAT_TOLERANCE_MM + 5    # no check could follow: nothing is written
    assert answer(r, item, "taken", want=409, column=2) == "tray_open" and listed(r)[0] == item
    r.hw.motion.trays[r.thread.machine.reject] = 0.0
    r.until(lambda s: s["state"] == "idle")
    got = answer(r, item, "taken", column=2)
    assert got["id"] == item["id"] and got["detail"] == {"absent": [3], "cards": 1, "ask_which": []} and got["choices"] == ["put_back", "gone"]
    s = r.until(lambda s: s["job"] is None and s["last_job"]["kind"] == "check_columns" and s["pockets"]["suspect"] == 0)
    assert job(r, s["last_job"]["job_id"])["state"] == "finished"
    closes(r, item | {k: got[k] for k in ("detail", "choices")}, "gone")
    s = r.status()
    assert listed(r) == [] and s["counts"]["missing"] == 1 and s["counts"]["stored"] == 2
    agrees(r)


def widened(r, columns):
    """A wall of so many columns, all checked, with two cards in the last and one in every other that can come off."""
    while (n := r.status()["wall"]["columns"]) < columns:
        on_between_jobs(r, r.hw.motion.add_column)
        r.until(lambda s: s["wall"]["columns"] == n + 1 and s["wall"]["column_states"][n]["state"] == "ready" and s["job"] is None)
    assert n == columns
    r.do(lambda m: [m.intake(wall.column_pockets(c)[0]) for c in [*range(2, columns), columns - 1]])
    agrees(r)


def take_off(r, item, column):
    """A person follows the item: cap off, this column off, cap on."""
    r.hw.motion.open_cover()
    r.until(lambda s: "opened_at" in s["covers"])
    with Paused(r):
        r.hw.motion.remove_column(column)
    assert all(i["id"] != item["id"] for i in r.until(lambda s: s["wall"]["counted"]) and listed(r))


def emptied(r, column):
    """"Empty a column" up to where the machine waits: parked, the column bare, its item the only one."""
    job_id = start(r, kind="empty_column", column=column)
    waiting(r, job_id)
    item = one(r, "take_column_off")
    assert item["choices"] == [] and item["job_id"] == job_id
    assert item["detail"] == {"column": column, "steps": ["cap", "lid", "frame", "bins", "base", "cap"]}
    assert answer(r, item, "gone", want=400) == "invalid"
    assert r.hw.motion.x_mm == 0.0 and r.do(lambda m: m._cards(wall.column_pockets(column)[0])) == []
    assert r.status()["state"] == "waiting_for_person"
    return job_id, item


@pytest.mark.parametrize("columns, column", [(3, 2), (4, 3), (4, 2)])
def test_an_emptied_column_comes_off_in_one_job_and_one_answer(running, columns, column):
    """T-0361: no second job, and one answer, also from four columns and for a middle one: the emptied column says which it was."""
    r = ready(running)
    widened(r, columns)
    stored = r.status()["counts"]["stored"]
    job_id, item = emptied(r, column)
    never = []                                                    # while the job finds out which one went, nobody is asked
    r.do(lambda m: setattr(m, "checkpoint", spied(m, never)))
    take_off(r, item, column)
    got = ended(r, job_id)
    assert (got["state"], got["message"]) == ("finished", f"The column is off. The wall has {columns - 1} columns now."), got
    assert not any(kind == "column_missing" and ask for kind, ask in never) and bool(never) == (columns == 4)
    left = one(r, "column_missing")
    assert left["choices"] == ["put_back", "gone"] and left["detail"] == {"absent": [columns - 1], "cards": 0, "ask_which": []}
    closes(r, left, "gone")
    s = r.status()
    assert listed(r) == [] and s["wall"]["columns"] == columns - 1 and s["pockets"]["suspect"] == 0
    assert s["counts"]["missing"] == 0 and s["counts"]["stored"] == stored and s["last_job"]["job_id"] == job_id
    agrees(r)


def spied(m, seen):
    """`Machine.checkpoint`, noting what a person would be asked between two touches."""
    real = m.checkpoint

    def checkpoint(done, total):
        seen.extend((i["kind"], i["detail"].get("ask_which")) for i in attention.items(m, m.db))
        real(done, total)
    return checkpoint


@pytest.mark.parametrize("emptied_one, taken, asks", [(3, 2, True), (2, 3, False)])
def test_the_wrong_column_taken_off_is_noticed_and_no_card_is_lost(running, emptied_one, taken, asks):
    """The cards of the column that went stay "not connected": the touches show that the wall is not as it was asked for."""
    r = ready(running)
    widened(r, 4)
    job_id, item = emptied(r, emptied_one)
    went = r.do(lambda m: len(m._cards(wall.column_pockets(taken)[0])))
    assert went
    take_off(r, item, taken)
    got = ended(r, job_id)
    assert got["state"] == "finished" and ("which one you took" if asks else f"{went} cards went with it") in got["message"], got
    item = listed(r)[0]
    assert item["kind"] == "column_missing" and item["detail"]["ask_which"] == ([2, 3] if asks else [])
    if asks:
        answer(r, item, "taken", column=taken)
        r.until(lambda s: s["job"] is None and s["last_job"]["kind"] == "check_columns" and s["pockets"]["suspect"] == 0)
    s = r.status()
    assert s["wall"]["not_connected"] == went and s["counts"]["missing"] == 0 and listed(r)[0]["detail"]["cards"] == went


def test_an_emptied_column_left_on_is_counted_and_said(running):
    r = ready(running)
    widened(r, 3)
    job_id, _ = emptied(r, 2)
    r.hw.motion.open_cover()
    r.until(lambda s: "opened_at" in s["covers"])
    r.hw.motion.close_cover()
    got = ended(r, job_id)
    assert got["state"] == "finished" and got["message"] == "The wall has 3 columns: none was taken off. Column 3 is empty."
    assert listed(r) == [] and r.status()["wall"]["columns"] == 3
    job_id, item = emptied(r, 2)                                  # empty already: it parks at once
    r.hw.motion.open_cover()
    r.until(lambda s: "opened_at" in s["covers"])
    ask(r, "POST", f"/jobs/{job_id}/cancel", want=202, headers={})          # given up with the cap off: the loop closing counts
    assert ended(r, job_id)["state"] == "cancelled" and listed(r) == []
    r.hw.motion.close_cover()
    s = r.until(lambda s: s["wall"]["counted"] and s["state"] == "idle")
    assert s["wall"]["columns"] == 3 and listed(r) == []


def test_a_move_refused_while_the_job_finds_out_which_column_went_is_made_again(running):
    """A check cut short proves nothing: here the last column went, not the emptied middle one, and the job must not conclude the
    opposite from doubts that a refusal left standing."""
    r = ready(running)
    widened(r, 4)
    job_id, item = emptied(r, 2)
    went = r.do(lambda m: len(m._cards(wall.column_pockets(3)[0])))
    refused_once = []
    r.do(lambda m: setattr(m, "_probe", refusing(m, refused_once)))
    take_off(r, item, 3)
    got = ended(r, job_id)
    assert refused_once and got["state"] == "finished" and f"{went} cards went with it" in got["message"], got
    assert one(r, "column_missing")["detail"] == {"absent": [3], "cards": went, "ask_which": []}


def refusing(m, once):
    real = m._probe

    def probe(pocket):
        if not once:
            once.append(pocket)
            raise motion.MotionError("E_HEAD_DOWN")
        return real(pocket)
    return probe


# ---- a person marks a pocket ----------------------------------------------------------------------------------------------------------

def test_a_pocket_is_marked_and_cleared_while_a_card_is_in_mid_air(running):
    """Neither waits for the machine's thread, and the next cycle goes by it."""
    r = ready(running)
    pocket = r.do(lambda m: storage(m.db))[1]                     # where the second card would go
    with Held(r, "carrying") as held:
        going = start(r, kind="intake")
        assert held.there.wait(30)
        began = time.monotonic()
        row = ask(r, "POST", f"/pockets/{pocket}/suspect", schema="PocketRow", headers={})
        where = {k: row.pop(k) for k in ("column", "k", "level", "row")}
        assert row == {"pocket_id": pocket, "role": "storage", "count": 0, "state": "suspect", "cause": "user"}
        item = one(r, "suspect_pocket")
        assert item["where"] == {"pocket_id": pocket, **where} and item["detail"] == {"cause": "user", "cards": 0, "reverify_seconds": 0}
        assert ask(r, "POST", f"/pockets/{pocket}/suspect", schema="PocketRow", headers={})["cause"] == "user"
        assert one(r, "suspect_pocket") == item                   # already doubted: not a second time
        third = pocket + 1
        ask(r, "POST", f"/pockets/{third}/suspect", headers={})
        other = next(i for i in listed(r) if i["where"]["pocket_id"] == third)
        closes(r, other, "pocket_is_right")
        assert time.monotonic() - began < 5 and not held.free.is_set()
    got = ended(r, going)
    assert got["done"] == 3 and pocket not in {x["pocket_id"] for x in got["results"]} and third in {x["pocket_id"] for x in got["results"]}
    agrees(r)


def test_what_cannot_be_marked(running):
    r = running()
    r.until(lambda s: s["state"] == "idle")
    m = r.thread.machine
    for pocket in (m.input, m.output, m.reject, *m.scratch):
        assert ask(r, "POST", f"/pockets/{pocket}/suspect", want=400, headers={})["error"] == "invalid"
    for pocket in (0, 7, 999, "x", "-1", "1.5", "%C2%B2", "99999999999999999999"):         # 7 is the photo station
        assert ask(r, "POST", f"/pockets/{pocket}/suspect", want=404, headers={})["error"] == "not_found"
    r.do(lambda m: (wall._log(m.db, 2, "gone"), m.db.commit()))
    gone = wall.column_pockets(2)[0]
    if r.do(lambda m: m.db.execute("SELECT 1 FROM pocket WHERE pocket_id = ?", (gone,)).fetchone()):
        assert ask(r, "POST", f"/pockets/{gone}/suspect", want=404, headers={})["error"] == "not_found"
    assert listed(r) == [] and r.do(lambda m: m.db.execute("SELECT COUNT(*) FROM pocket_check_log").fetchone()[0]) == 0


# ---- cards in a person's hand while a pocket is in doubt (T-0431) -------------------------------------------------------------------------

def cut_with_a_pair(point, where):
    """Two cards came up for the retrieved tray, the service knew of one, and the power went. After the restart, and "looked"."""
    twin, m = filed(["a", "b", "c", "d"])
    twin.force_next("double")
    cut_at(m, twin, point, where)
    with pytest.raises(PowerCut):
        m.transfer(A, OUTPUT)
    return twin, pickplace.Machine(twin, m.db)


def doubted(m):
    return {i["where"]["pocket_id"]: i for i in attention.items(m, m.db) if i["kind"] == "suspect_pocket"}


@pytest.mark.parametrize("first", ["fed in", "checked"])
@pytest.mark.parametrize("fell", ["on the tray", "in the corridor"])
def test_cards_fed_in_before_the_doubted_pocket_is_checked_cost_a_false_missing_and_the_items_say_to_wait(fell, first):
    """In the wrong order one card is new and its old row missing; nothing is lost in either. The items name the right order."""
    if fell == "on the tray":
        twin, m = cut_with_a_pair("at_dst_down", "here")
        tray, wall_ = doubted(m)[OUTPUT], doubted(m)[A]
        assert tray["detail"] == {"cause": "fault", "cards": 1, "tray": "retrieved", "check_first": 1}
        assert tray["choices"] == ["pocket_is_right"] and not {"tray", "check_first"} & set(wall_["detail"])
        stack = twin.pockets[OUTPUT].stack
        m.tray_opened(OUTPUT)
        cards = [c.printing for c in stack]
        stack.clear()
        m.tray_closed(OUTPUT)
        assert doubted(m)[OUTPUT]["detail"] == {**tray["detail"], "cards": 0}            # still said with the cards in hand
        with m.db:
            attention.pocket_is_right(m.db, tray)
    else:
        twin, m = cut_with_a_pair("carrying", "corridor")
        loose = next(i for i in attention.items(m, m.db) if i["kind"] == "loose_card")
        assert loose["detail"]["check_first"] == 1
        m.loose_resolved()
        cards = [c.printing for c in twin.lost]
        twin.lost.clear()
    assert sorted(cards) == ["c", "d"] and set(doubted(m)) == {A}
    if first == "checked":
        m.reverify(A)
    twin.load(INPUT, cards)
    for _ in cards:
        m.intake(B)
    if first == "fed in":
        m.reverify(A)
    made, = m.db.execute("SELECT COUNT(*) FROM card").fetchone()
    missing, = m.db.execute("SELECT COUNT(*) FROM missing").fetchone()
    assert (made, missing) == ((5, 1) if first == "fed in" else (4, 0))
    assert catalog.diff(twin, m.db) == {} and doubted(m) == {}


def test_a_doubt_with_no_card_to_wait_for_adds_nothing():
    twin, m = filed(["a"])
    m._mark(OUTPUT, "fault")
    assert "check_first" not in doubted(m)[OUTPUT]["detail"]      # no pocket of the wall is in doubt
    m._mark(B, "fault")
    assert "check_first" not in doubted(m)[OUTPUT]["detail"]      # one is, and lists no card
    m._mark(A, "fault")
    assert doubted(m)[OUTPUT]["detail"]["check_first"] == 1


# ---- Stop now against an answer ----------------------------------------------------------------------------------------------------------

def later(r, item, choice):
    """The answer sent from a thread of its own: [status, body] once it is there."""
    got = []
    t = threading.Thread(target=lambda: got.extend(r.get(f"{api.BASE}/attention/{item['id']}", method="POST",
                                                         body=json.dumps({"choice": choice}), headers=JSON)[::2]))
    t.start()
    return t, got


@pytest.mark.parametrize("kind", ["fault", "stopped", "jam", "cover_open"])
def test_stop_now_after_an_answer_and_before_it_ran_wins(running, kind):
    r = ready(running)
    twin = r.hw.motion
    if kind == "jam":
        twin.force_next("jam")
    elif kind == "cover_open":
        at(r, "at_station", twin.open_cover)
    elif kind == "fault":
        at(r, "carrying", lambda: twin.fail_next("goto_station", "Lost communication with MCU 'mcu'"))
    if kind == "stopped":
        ask(r, "POST", "/stop", want=202, headers={})
        r.until(lambda s: s["state"] == "fault")
    else:
        waiting(r, start(r, kind="intake"))
    item = one(r, "fault" if kind == "stopped" else kind)
    twin.close_cover()
    if kind == "jam":
        twin.clear_jam(item["where"]["pocket_id"], "top")
    calls = []
    for name in ("home", "firmware_restart"):
        real = getattr(twin, name)
        setattr(twin, name, lambda real=real, name=name: (calls.append(name), real())[1])
    with Paused(r):
        t, got = later(r, item, item["choices"][0])
        end = time.monotonic() + 10
        while r.thread._calls.empty():                            # the answer waits for the machine's thread
            assert time.monotonic() < end
            time.sleep(0.01)
        ask(r, "POST", "/stop", want=202, headers={})
    t.join()
    assert got[0] == 409 and json.loads(got[1])["error"] == "machine_fault" and json.loads(got[1])["detail"] == {"cause": "stopped"}
    s = r.until(lambda s: s["state"] == "fault" and s["fault_cause"] == "stopped" and s["job"] is None)
    assert twin.state == "shutdown" and calls == [] and s["counts"]["attention"] == len(listed(r))
    stopped = listed(r)[0]
    assert stopped["kind"] == "fault" and stopped["detail"] == {"cause": "stopped", "card_held": False}
    answer(r, stopped, "fault_cleared")                           # the person says when: now it goes on
    if kind == "jam":                                             # the jam was not answered, and is asked again by the same id
        assert one(r, "jam")["id"] == item["id"]
        closes(r, one(r, "jam"), "pushed_in")
    for loose in listed(r):
        closes(r, loose, "looked")
    assert r.until(lambda s: s["state"] == "idle") and listed(r) == []
    agrees(r)


def test_stop_now_while_a_cleared_fault_restarts_the_firmware_wins(running):
    """Pressed when there is no firmware to stop: it comes back `ready`, and still nothing moves."""
    r = ready(running)
    ask(r, "POST", "/stop", want=202, headers={})
    item = one(r, "fault")
    twin, real, homed = r.hw.motion, r.hw.motion.firmware_restart, []

    def restart():
        ask(r, "POST", "/stop", want=202, headers={})
        real()
    twin.firmware_restart = restart
    home = twin.home
    twin.home = lambda: (homed.append(1), home())[1]
    answer(r, item, "fault_cleared")
    s = r.until(lambda s: s["state"] == "fault")
    assert s["fault_cause"] == "stopped" and twin.state == "ready" and not homed
    assert one(r, "fault")["id"] != item["id"]
    twin.firmware_restart = real
    closes(r, one(r, "fault"), "fault_cleared")
    assert r.until(lambda s: s["state"] == "idle") and homed


# ---- what an answer must be, and whose -------------------------------------------------------------------------------------------------------

def test_what_is_no_answer_and_another_page_s(running):
    r = running()
    r.until(lambda s: s["state"] == "idle")
    pocket = r.do(lambda m: storage(m.db))[0]
    assert listed(r) == [] and ask(r, "POST", "/attention/jam-1", {"choice": "pushed_in"}, want=404)["error"] == "not_found"
    ask(r, "POST", f"/pockets/{pocket}/suspect", headers={})
    item = one(r, "suspect_pocket")
    path = f"{api.BASE}/attention/{item['id']}"
    for body in ("", "{", "[]", "{}", '{"choice": 1}', '{"choice": ["pocket_is_right"]}', '{"choice": "pushed_in"}', '{"choice": "taken", "column": 2}',
                 " " * (api.BODY_MAX + 1)):
        code, _, got = r.get(path, method="POST", body=body, headers=JSON)
        assert (code, json.loads(got)["error"]) == (400, "invalid"), body[:40]
    good = '{"choice": "pocket_is_right"}'
    for method, where in (("GET", f"{api.BASE}/attention"), ("POST", path), ("POST", f"{api.BASE}/pockets/{pocket}/suspect")):
        for headers in ({"Origin": "http://evil.example"}, {"Host": "evil.example"}, {"Origin": "null"}):
            code, _, got = r.get(where, method=method, body=good if where == path else None, headers=headers | (JSON if where == path else {}))
            assert (code, json.loads(got)["error"]) == (403, "wrong_address"), (where, headers)
    assert r.get(path, method="POST", body=good, headers={"Content-Type": "text/plain"})[0] == 400
    assert r.get(path, method="POST", body=good, headers={})[0] == 400
    assert listed(r) == [item]
    closes(r, item, "pocket_is_right")


def test_an_answer_that_takes_long_does_not_hold_the_request_and_a_second_one_changes_nothing(running, monkeypatch):
    monkeypatch.setattr(attention, "ANSWER_WAIT_S", 0.2)
    r = ready(running)
    r.hw.motion.force_next("jam")
    going = start(r, kind="intake")
    waiting(r, going)
    item = one(r, "jam")
    r.hw.motion.clear_jam(item["where"]["pocket_id"], "top")
    touching, go = threading.Event(), threading.Event()
    real = r.hw.motion.touch
    r.hw.motion.touch = lambda *a, **k: (touching.set(), go.wait(30), real(*a, **k))[2]
    try:
        assert answer(r, item, "pushed_in") == item and touching.wait(30)        # still open while its check runs, by the same id
        assert answer(r, item, "taken_out") == item == one(r, "jam")
    finally:
        go.set()
    got = ended(r, going)
    assert (got["state"], got["done"]) == ("finished", 3) and listed(r) == []
    agrees(r)


def test_the_two_writers_of_the_catalog_wait_for_each_other(tmp_path):
    path = tmp_path / "catalog.db"
    db = catalog_file.open_catalog(path, [])
    with pytest.raises(RuntimeError):
        with catalog_file.writing(path) as other:
            other.execute("INSERT INTO deck (name) VALUES ('half')")
            raise RuntimeError
    assert db.execute("SELECT COUNT(*) FROM deck").fetchone()[0] == 0
    there = threading.Event()

    def hold():
        with catalog_file.writing(path) as other:
            other.execute("INSERT INTO deck (name) VALUES ('theirs')")
            there.set()
            time.sleep(0.3)
    t = threading.Thread(target=hold)
    t.start()
    there.wait(10)
    with db:
        db.execute("INSERT INTO deck (name) VALUES ('ours')")
    t.join()
    assert [n for (n,) in db.execute("SELECT name FROM deck ORDER BY name")] == ["ours", "theirs"]
    db.close()
