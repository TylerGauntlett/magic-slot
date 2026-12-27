"""Cards that a cancelled or cut job left in a scratch pocket go home by themselves (ICD-04 2d; T-0384): `jobs._tidy`, begun by the service
once it has been idle for `jobs.QUIET_S`. As in `test_attention.py`: over a socket, on the twin, and the catalog is held to what the twin
really has (`agrees`)."""
import sqlite3
import time

import pytest

import catalog_file
import jobs
import pickplace
from test_attention import agrees, closes, listed
from test_jobs import Held, ask, ended, job, refused, start, waiting
from test_retrieve_job import idle, in_scratch, restarted, shelve, want
from test_reverify_job import about, cards, check, doubted, doubts, on_card, piled, scratch
from test_serve import running, storage  # noqa: F401  (`running` is a fixture)

SOON = 0.3


@pytest.fixture
def quiet(monkeypatch):
    """Call it when the tidy-up may come: until then the minute of quiet is not over in any test."""
    return lambda seconds=SOON: monkeypatch.setattr(jobs, "QUIET_S", seconds)


def tidied(r, seconds=60):
    """The tidy-up, once it has ended."""
    s = r.until(lambda s: s["job"] is None and s["last_job"]["kind"] == "tidy", seconds)
    return job(r, s["last_job"]["job_id"])


def count(r):
    return r.do(lambda m: m.db.execute("SELECT COUNT(*) FROM service_job WHERE kind = 'tidy'").fetchone()[0])


def none_comes(r, seconds=4 * SOON):
    """Longer than the quiet it needs, and than two readings of the switches."""
    before = count(r)
    time.sleep(max(seconds, 1.5))
    assert count(r) == before and r.status()["job"] is None


def unhook(r):
    r.do(lambda m: setattr(m, "hook", lambda name: None))


def cancel_now(r):
    return lambda: r.thread.cancel(r.thread.jobs.job_id)


def left_in_the_hold(running):
    """A re-verify cancelled with one of three cards back in its pocket: two on scratch, trusted."""
    r, pocket, item = piled(running)
    on_card(r, 4, "carrying", cancel_now(r))
    assert ended(r, check(r, item))["state"] == "cancelled"
    unhook(r)
    assert cards(r, pocket, *scratch(r)) == [1, 2, 0] and doubts(r) == {}
    return r, pocket


# ---- the three ways cards are left there ---------------------------------------------------------------------------------------

def test_a_check_cancelled_in_the_putting_back_is_tidied_up(running, quiet):
    r, pocket = left_in_the_hold(running)
    none_comes(r)                                                 # not at once: the person who cancelled is still there
    quiet()
    got = tidied(r)
    assert (got["state"], got["done"], got["total"]) == ("finished", 2, 2) and not {"message", "stopped_because"} & set(got)
    assert [(x["placed"], x["pocket_id"]) for x in got["results"]] == [("pocket", pocket)] * 2
    assert cards(r, pocket, *scratch(r)) == [3, 0, 0] and listed(r) == []
    agrees(r)
    none_comes(r)                                                 # nothing left to do


def test_a_check_cut_by_a_restart_in_the_putting_back_is_tidied_up(running, tmp_path, quiet):
    r, pocket, item = piled(running)
    n = []
    on_card(r, 4, "carrying", lambda: (n.append(1), r.thread._calls.put(None)))      # the thread ends after the card in hand
    going = check(r, item)
    r.thread.join(20)
    assert n and not r.thread.is_alive()
    r.close()
    quiet()
    again = restarted(r, running, tmp_path)
    got = tidied(again)
    assert job(again, going)["stopped_because"] == "restarted" and got["state"] == "finished"
    assert cards(again, pocket, *scratch(again)) == [3, 0, 0] and listed(again) == []
    agrees(again)


@pytest.mark.parametrize("cut", ["cancel", "restart"])
def test_what_a_retrieval_left_there_goes_home(running, tmp_path, quiet, cut):
    """A cancel empties scratch itself unless a person is needed (`jobs.TIDY`); a restart never does."""
    r, going, go = in_scratch(running)
    twin = r.hw.motion
    if cut == "cancel":
        twin.pull_tray(r.thread.machine.input)
        go.set()
        waiting(r, going)
        ask(r, "POST", f"/jobs/{going}/cancel", schema="Job", want=202, headers={})
        assert ended(r, going)["state"] == "cancelled"
        quiet()
        none_comes(r)                                             # a tray is out
        twin.push_tray(r.thread.machine.input)
    else:
        r.thread._calls.put(None)
        go.set()
        r.thread.join(20)
        r.close()
        quiet()
        r = restarted(r, running, tmp_path)
        assert job(r, going)["stopped_because"] == "restarted"
    got = tidied(r)
    assert (got["state"], got["done"]) == ("finished", 2) and cards(r, *scratch(r)) == [0, 0]
    came = r.do(lambda m: [m.db.execute("SELECT from_pocket FROM move_log WHERE card_id = ? AND reason = 'dig'", (x["card_id"],)).fetchone()[0]
                           for x in got["results"]])
    assert [x["pocket_id"] for x in got["results"]] == came       # each into the pocket it was dug from
    agrees(r)


# ---- when it does not come -------------------------------------------------------------------------------------------------------

def test_it_waits_for_covers_trays_and_answers(running, quiet):
    r, pocket = left_in_the_hold(running)
    m, twin = r.thread.machine, r.hw.motion
    twin.open_cover()
    quiet()
    none_comes(r)
    r.do(lambda m: m.tray_items.update({m.reject: {"opened_at": pickplace.now(), "cards_estimate": 1, "job_id": None}}))
    twin.close_cover()
    r.until(lambda s: s["covers"]["closed"])
    none_comes(r)                                                 # a person is asked what they took from the reject tray
    twin.pull_tray(m.input)
    r.do(lambda m: m.tray_items.clear())
    none_comes(r)
    twin.push_tray(m.input)
    assert tidied(r)["state"] == "finished" and cards(r, pocket, *scratch(r)) == [3, 0, 0]
    agrees(r)


def test_the_quiet_starts_again_after_every_job(running, quiet):
    r, pocket = left_in_the_hold(running)
    quiet(3)
    time.sleep(1.5)
    ended(r, start(r, kind="check_columns"))
    end = time.monotonic()
    tidied(r)
    [began] = r.do(lambda m: m.db.execute("SELECT julianday(t.started_at) - julianday(c.ended_at) FROM service_job t, service_job c "
                                          "WHERE t.kind = 'tidy' AND c.kind = 'check_columns'").fetchone())
    assert began * 86400 > 2.5 and time.monotonic() - end > 2.5


def test_a_cancelled_one_is_not_begun_again_until_another_job_has_ended(running, quiet):
    r, pocket = left_in_the_hold(running)
    on_card(r, 1, "carrying", cancel_now(r))
    quiet()
    got = tidied(r)
    assert (got["state"], got["stopped_because"], got["done"], got["total"]) == ("cancelled", "cancelled", 1, 2)
    unhook(r)
    assert cards(r, pocket, *scratch(r)) == [2, 1, 0]
    none_comes(r)
    ended(r, start(r, kind="check_columns"))
    assert tidied(r)["state"] == "finished" and cards(r, pocket, *scratch(r)) == [3, 0, 0]
    agrees(r)


def test_while_it_runs_it_is_the_one_job_and_a_jam_in_it_is_answered_like_any(running, quiet):
    r, pocket = left_in_the_hold(running)
    refused(r, "invalid", want=400, kind="tidy")                  # no person starts it
    with Held(r, "carrying") as held:
        quiet()
        assert held.there.wait(20)
        now = r.status()["job"]
        assert now["kind"] == "tidy" and refused(r, "busy", kind="intake")["job"]["job_id"] == now["job_id"]
        r.hw.motion.force_next("jam")
    waiting(r, now["job_id"])
    jam = next(i for i in listed(r) if i["kind"] == "jam")
    r.hw.motion.clear_jam(jam["where"]["pocket_id"], "top")
    closes(r, jam, "pushed_in")
    assert tidied(r)["state"] == "finished" and cards(r, pocket, *scratch(r)) == [3, 0, 0]
    agrees(r)


# ---- doubted pockets, and a check that can still go on --------------------------------------------------------------------------------

def test_a_doubted_hold_is_left_to_its_check_which_can_still_go_on(running, quiet):
    """Also once a person has said that the hold is right: a card taken off it would make the check begin afresh."""
    r, pocket, item = piled(running)
    on_card(r, 2, "carrying", cancel_now(r))
    ended(r, check(r, item))
    unhook(r)
    hold = scratch(r)[0]
    assert doubts(r) == {pocket: "user", hold: "reverify_stopped"}
    quiet()
    none_comes(r)
    closes(r, about(r, hold), "pocket_is_right")
    none_comes(r)
    assert r.do(lambda m: pickplace.resumable(m.db))[:2] == (pocket, hold)
    got = ended(r, check(r, about(r, pocket)))
    assert (got["state"], got["total"]) == ("finished", 4) and cards(r, pocket, *scratch(r)) == [3, 0, 0]
    agrees(r)


def test_once_both_are_said_to_be_right_the_cards_go_home(running, quiet):
    r, pocket, item = piled(running)
    on_card(r, 2, "carrying", cancel_now(r))
    ended(r, check(r, item))
    unhook(r)
    closes(r, about(r, scratch(r)[0]), "pocket_is_right")
    closes(r, about(r, pocket), "pocket_is_right")                # no job has ended since: the answer is enough
    quiet()
    assert tidied(r)["done"] == 2 and cards(r, pocket, *scratch(r)) == [3, 0, 0]
    agrees(r)


def test_with_its_pocket_doubted_a_card_goes_where_a_new_one_would_and_with_no_room_it_stays(running, quiet):
    r, pocket = left_in_the_hold(running)
    item = doubted(r, pocket)
    others = [p for p in r.do(lambda m: storage(m.db)) if p != pocket]
    r.do(lambda m: [m._mark(p, "user") for p in others])
    quiet()
    none_comes(r)
    free = others[3]
    r.do(lambda m: m._verify(free, "user"))
    got = tidied(r)
    assert got["state"] == "finished" and cards(r, pocket, free, *scratch(r)) == [1, 2, 0, 0]
    assert about(r, pocket) == item
    agrees(r)


# ---- a catalog made before this task ------------------------------------------------------------------------------------------------

def test_an_older_catalog_takes_the_new_kind_with_every_job_kept(running, tmp_path, quiet):
    r = idle(running)
    p = r.do(lambda m: storage(m.db))[0]
    shelve(r, p, "Shock")
    ended(r, start(r, kind="retrieve", wanted=want("Shock")))
    before = r.do(lambda m: m.db.execute("SELECT * FROM service_job").fetchall())
    r.close()
    db = catalog_file.open_catalog(tmp_path / catalog_file.NAME, [])
    [new] = db.execute("SELECT sql FROM sqlite_master WHERE name = 'service_job'").fetchone()
    db.executescript("ALTER TABLE service_job RENAME TO x;" + new.replace(",'tidy'", "") + ";INSERT INTO service_job SELECT * FROM x; DROP TABLE x;")
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO service_job (job_id, kind, request, state, started_at) VALUES ('t', 'tidy', '{}', 'running', 't')")
    db.close()
    r = restarted(r, running, tmp_path)
    assert r.do(lambda m: m.db.execute("SELECT * FROM service_job").fetchall()) == before
    assert r.do(lambda m: m.db.execute("SELECT COUNT(*) FROM sqlite_master WHERE name = 'service_job_open'").fetchone()[0]) == 1
    a = scratch(r)[0]
    shelve(r, p, "Forest")
    r.do(lambda m: m.transfer(p, a))
    quiet()
    assert tidied(r)["job_id"] == "job-2" and cards(r, p, a) == [1, 0]
