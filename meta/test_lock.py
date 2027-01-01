#!/usr/bin/env python3
"""Tests for lock.py: stale locks (T-0078, T-0107, T-0211), orphans and resuming (ADR-0028), the review cap, run ids, model tiers, and
bookkeep.py's pointer rows (T-0401), the previous synthesizer's merge (T-0250), red scheduled runs (T-0457) and the
card data's pin (T-0582). No network: GitHub is faked.

Run: python3 meta/test_lock.py
"""
import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bookkeep  # noqa: E402
import lock  # noqa: E402

sys.path.insert(0, str(lock.board.ROOT / "lanes" / "fw"))
import index_pin  # noqa: E402

REAL_SCHEDULED = lock.scheduled_workflows  # setUpModule replaces both
REAL_CARD_DATA = lock.card_data_pin


def setUpModule():
    """No review notes unless a test says so, and a fixed limit: the checkout's own notes and tuning must not matter."""
    for p in (mock.patch.object(lock, "pending_reviews", lambda: 0),
              mock.patch.object(lock, "try_api", lambda path: None),       # no test may reach GitHub
              mock.patch.object(lock, "scheduled_workflows", lambda root=None: []),
              mock.patch.object(lock, "card_data_pin", lambda tasks: []),
              mock.patch.dict(lock.LIMITS, {"synth_first_at_reviews": 12})):
        p.start()
        unittest.addModuleCleanup(p.stop)


def pr(number, label, title="Synthesizer run"):
    return {"number": number, "title": title, "labels": [{"name": label}], "pull_request": {}}


def run(argv, prs, commits):
    """commits: {pr number: (hours since last commit, commit count)}. Returns (exit code, output)."""
    out = io.StringIO()
    with mock.patch.object(lock, "open_prs", lambda: prs), \
         mock.patch.object(lock, "last_commit", lambda n: commits[n]), \
         mock.patch.object(lock.time, "sleep", lambda s: None), \
         mock.patch.object(sys, "argv", ["lock.py"] + argv), \
         contextlib.redirect_stdout(out):
        code = lock.main()
    return code, out.getvalue()


class StaleSynthesizer(unittest.TestCase):
    def test_free_when_no_lock(self):
        code, out = run(["check", "synthesizer"], [], {})
        self.assertEqual(code, 0)
        self.assertIn("free", out)

    def test_working_run_holds(self):
        code, out = run(["check", "synthesizer"], [pr(72, "synthesizer")], {72: (2.9, 4)})
        self.assertEqual(code, 1)
        self.assertIn("held by #72", out)

    def test_three_hours_without_a_commit_is_free(self):
        code, out = run(["check", "synthesizer"], [pr(72, "synthesizer")], {72: (3.1, 4)})
        self.assertEqual(code, 0)
        self.assertIn("STALE", out)
        self.assertIn("adopt #72", out)  # ADR-0028: the next synthesizer resumes it instead of closing it

    def test_lock_commit_only_is_stale_after_one_hour(self):
        # The case of #72 on 2026-12-04: one commit, then silence.
        self.assertEqual(run(["check", "synthesizer"], [pr(72, "synthesizer")], {72: (0.9, 1)})[0], 1)
        self.assertEqual(run(["check", "synthesizer"], [pr(72, "synthesizer")], {72: (1.1, 1)})[0], 0)

    def test_live_lock_behind_a_stale_one_still_holds(self):
        prs = [pr(72, "synthesizer"), pr(74, "synthesizer")]
        code, out = run(["check", "synthesizer"], prs, {72: (5.0, 1), 74: (0.1, 1)})
        self.assertEqual(code, 1)
        self.assertIn("held by #74", out)

    def test_mine_ignores_a_stale_older_lock(self):
        prs = [pr(72, "synthesizer"), pr(74, "synthesizer")]
        self.assertEqual(run(["mine", "74", "synthesizer"], prs, {72: (5.0, 1), 74: (0.0, 1)})[0], 0)

    def test_mine_yields_to_a_live_older_lock(self):
        prs = [pr(72, "synthesizer"), pr(74, "synthesizer")]
        self.assertEqual(run(["mine", "74", "synthesizer"], prs, {72: (0.5, 1), 74: (0.0, 1)})[0], 1)

    def test_worker_lock_with_work_keeps_six_hours(self):
        self.assertEqual(lock.stale_after("in-progress", 2), 6)
        self.assertEqual(lock.stale_after("in-progress", 9), 6)

    def test_capacity_fires_reviewer_past_a_stale_lock(self):
        prs = [pr(72, "synthesizer")] + [pr(60 + i, "review", f"T-00{60 + i}: x") for i in range(lock.LIMITS["review_cap"])]
        code, out = run(["capacity"], prs, {72: (2.0, 1)})
        self.assertIn("lock: STALE", out)
        if lock.LIMITS["chain"]:
            self.assertIn("NEXT: fire reviewer", out)


class ClaimOnlyWorker(unittest.TestCase):
    """T-0107: a worker that dies after its claim commit frees its lane after 2 h, not 6 h."""

    def test_claim_only_worker_is_stale_after_two_hours(self):
        self.assertEqual(lock.stale_after("in-progress", 1), 2)
        self.assertEqual(run(["stale", "211", "worker"], [], {211: (1.9, 1)})[0], 1)
        code, out = run(["stale", "211", "worker"], [], {211: (2.1, 1)})
        self.assertEqual(code, 0)
        self.assertIn("STALE", out)

    def test_worker_that_pushed_a_heartbeat_keeps_six_hours(self):
        self.assertEqual(run(["stale", "211", "worker"], [], {211: (2.1, 2)})[0], 1)
        self.assertEqual(run(["stale", "211", "worker"], [], {211: (6.1, 2)})[0], 0)

    def test_capacity_marks_the_claim_only_worker_stale(self):
        prs = [pr(211, "in-progress", "T-0102: x")]
        code, out = run(["capacity"], prs, {211: (2.5, 1)})
        self.assertIn("#211", out)
        self.assertIn("STALE", out)

    def test_stale_synthesizer_via_the_workflow_command(self):
        # The run-lock workflow asks `lock.py stale <pr> synthesizer` about each older synthesizer claim.
        self.assertEqual(run(["stale", "72", "synthesizer"], [], {72: (1.1, 1)})[0], 0)
        self.assertEqual(run(["stale", "72", "synthesizer"], [], {72: (0.5, 1)})[0], 1)
        self.assertEqual(run(["stale", "72", "synthesizer"], [], {72: (2.9, 5)})[0], 1)


class ReviewCapAndRunId(unittest.TestCase):
    def test_pick_refuses_at_the_review_cap(self):
        # T-0079's run log: pick offered a task while review stood at 7 of a cap of 6.
        prs = [pr(100 + i, "review", f"T-09{i:02d}: x") for i in range(lock.LIMITS["review_cap"])]
        code, out = run(["pick"], prs, {})
        self.assertEqual(code, 1)
        self.assertIn("review", out)

    def test_pick_below_the_review_cap_names_a_run_id(self):
        prs = [pr(100 + i, "review", f"T-09{i:02d}: x") for i in range(lock.LIMITS["review_cap"] - 1)]
        task = {"id": "T-0901", "lane": "qa", "_path": "tasks/T-0901-x.md"}
        with mock.patch.object(lock, "candidates", lambda *a, **k: [task]):
            code, out = run(["pick"], prs, {})
        self.assertEqual(code, 0)
        self.assertRegex(out, r"run id: R-\d{8}-\d{4}-worker-T-0901")

    def test_run_ids_of_two_tasks_in_the_same_minute_differ(self):
        from datetime import datetime, timezone
        now = datetime(2026, 12, 5, 1, 26, tzinfo=timezone.utc)
        self.assertEqual(lock.run_id("T-0081", now), "R-20261205-0126-worker-T-0081")
        self.assertNotEqual(lock.run_id("T-0081", now), lock.run_id("T-0091", now))


class ModelTiers(unittest.TestCase):
    """ADR-0024: a worker of one tier never takes the other tier's task."""
    TASKS = {
        "T-0901": {"id": "T-0901", "lane": "cad", "model": "fable"},
        "T-0902": {"id": "T-0902", "lane": "cad"},
        "T-0903": {"id": "T-0903", "lane": "bom", "model": "opus"},
    }

    def cands(self, model):
        with mock.patch.object(lock.board, "ready", lambda tasks: list(tasks.values())):
            return [t["id"] for t in lock.candidates(self.TASKS, [], set(), model)]

    def test_no_model_keeps_one_per_lane(self):
        self.assertEqual(self.cands(None), ["T-0901", "T-0903"])

    def test_opus_skips_fable_and_finds_the_lanes_opus_task(self):
        self.assertEqual(self.cands("opus"), ["T-0902", "T-0903"])

    def test_fable_takes_only_fable(self):
        self.assertEqual(self.cands("fable"), ["T-0901"])


TASKS = {
    "T-0901": {"id": "T-0901", "lane": "cad", "status": "todo", "priority": 2, "_path": "tasks/T-0901.md"},
    "T-0902": {"id": "T-0902", "lane": "cad", "status": "todo", "priority": 1, "_path": "tasks/T-0902.md"},
    "T-0903": {"id": "T-0903", "lane": "bom", "status": "todo", "priority": 2, "_path": "tasks/T-0903.md"},
    "T-0904": {"id": "T-0904", "lane": "fw", "status": "done", "priority": 2, "_path": "tasks/T-0904.md"},
    "T-0905": {"id": "T-0905", "lane": "sim", "status": "todo", "priority": 2, "model": "fable", "_path": "tasks/T-0905.md"},
}


def labelled(number, *names, title="Synthesizer run"):
    return {"number": number, "title": title, "labels": [{"name": n} for n in names], "pull_request": {}}


def run_board(argv, prs, commits, holder=None, orphan_count=0):
    """run() with a fake board, a fake holder comment, and write calls recorded instead of sent."""
    calls = []
    ready = lambda tasks: sorted([t for t in tasks.values() if t["status"] == "todo" and t["id"] != "T-0901"],
                                 key=lambda t: (t["priority"], t["id"]))
    with mock.patch.object(lock.board, "load", lambda: (dict(TASKS), [])), \
         mock.patch.object(lock.board, "ready", ready), \
         mock.patch.object(lock, "holder", lambda n: holder), \
         mock.patch.object(lock, "orphan_count", lambda n: orphan_count), \
         mock.patch.object(lock, "api_write", lambda m, p, f=(): calls.append((m, p, dict(f))) or True):
        code, out = run(argv, prs, commits)
    return code, out, calls


class StaleWorkerPassedOver(unittest.TestCase):
    """T-0211 / ADR-0028: a STALE worker claim holds no lane, no task slot and no worker place."""

    def test_pick_offers_the_stale_claim_as_a_resume(self):
        prs = [labelled(300, "in-progress", title="T-0902: x")]
        code, out, _ = run_board(["pick"], prs, {300: (6.5, 4)})
        self.assertEqual(code, 0)
        self.assertIn("T-0902 cad", out)
        self.assertIn("resume=#300", out)

    def test_live_claim_still_holds_its_lane(self):
        prs = [labelled(300, "in-progress", title="T-0902: x")]
        code, out, _ = run_board(["pick", "--lane", "cad"], prs, {300: (5.5, 4)})
        self.assertNotIn(" cad ", out.splitlines()[0])
        self.assertNotIn("resume", out)

    def test_stale_claims_take_no_worker_place(self):
        prs = [labelled(300 + i, "in-progress", title=f"T-090{i + 1}: x") for i in range(lock.LIMITS["max_workers"])]
        commits = {300 + i: (7.0, 3) for i in range(lock.LIMITS["max_workers"])}
        code, out, _ = run_board(["pick"], prs, commits)
        self.assertEqual(code, 0, out)
        self.assertNotIn("no capacity", out)

    def test_mine_is_not_blocked_by_a_stale_older_claim_in_the_lane(self):
        prs = [labelled(300, "in-progress", title="T-0901: x"), labelled(301, "in-progress", title="T-0903: y")]
        TASKS_SAME_LANE = {300: (7.0, 3), 301: (0.0, 1)}
        with mock.patch.dict(TASKS, {"T-0903": dict(TASKS["T-0903"], lane="cad")}):
            code, out, _ = run_board(["mine", "301", "worker"], prs, TASKS_SAME_LANE)
        self.assertEqual(code, 0, out)

    def test_capacity_lists_the_orphan_and_fires_a_resume(self):
        prs = [labelled(300, "in-progress", title="T-0902: x")]
        code, out, _ = run_board(["capacity"], prs, {300: (2.5, 1)})
        self.assertIn("STALE", out)
        if lock.LIMITS["chain"]:
            self.assertIn("cad (opus) resume", out)


class Orphans(unittest.TestCase):
    def test_orphan_blocks_fresh_work_in_its_lane(self):
        prs = [labelled(300, "orphaned", title="T-0901: x")]
        code, out, _ = run_board(["pick", "--lane", "cad"], prs, {300: (9.0, 3)})
        self.assertIn("T-0901 cad", out)  # not T-0902, the cad lane's best fresh task
        self.assertIn("resume=#300", out)
        self.assertIn("lock.py adopt 300 worker", out)

    def test_other_tier_gets_nothing_in_the_orphans_lane(self):
        # A fable orphan in cad keeps an opus worker off cad's fresh T-0902, so the two can never collide.
        prs = [labelled(300, "orphaned", title="T-0901: x")]
        with mock.patch.dict(TASKS, {"T-0901": dict(TASKS["T-0901"], model="fable")}):
            code, out, _ = run_board(["pick", "--model", "opus", "--lane", "cad"], prs, {300: (9.0, 3)})
        self.assertNotIn("T-0902", out)
        self.assertNotIn(" cad ", out.splitlines()[0])

    def test_orphan_of_a_finished_task_is_not_resumed(self):
        prs = [labelled(300, "orphaned", title="T-0904: x")]
        code, out, _ = run_board(["pick", "--lane", "fw"], prs, {300: (9.0, 3)})
        self.assertNotIn("resume", out)

    def test_second_death_asks_for_a_split(self):
        prs = [labelled(300, "orphaned", title="T-0901: x")]
        self.assertNotIn("split", run_board(["pick"], prs, {300: (9.0, 3)}, orphan_count=1)[1])
        self.assertIn("split=yes", run_board(["pick"], prs, {300: (9.0, 3)}, orphan_count=lock.SPLIT_AFTER)[1])

    def test_fresh_claim_of_an_orphaned_task_yields_to_the_orphan(self):
        prs = [labelled(300, "orphaned", title="T-0901: x"), labelled(305, "in-progress", title="T-0901: x")]
        code, out, _ = run_board(["mine", "305", "worker"], prs, {300: (9.0, 3), 305: (0.0, 1)})
        self.assertEqual(code, 1)
        self.assertIn("#300", out)


class NoComingBack(unittest.TestCase):
    """A lock that was passed over cannot become live again by pushing (T-0211, both roles)."""

    def test_relabelled_worker_fails_mine(self):
        prs = [labelled(300, "orphaned", title="T-0901: x")]
        self.assertEqual(run_board(["mine", "300", "worker"], prs, {300: (0.0, 5)})[0], 1)

    def test_relabelled_synthesizer_fails_mine(self):
        prs = [labelled(72, "orphaned")]
        self.assertEqual(run_board(["mine", "72", "synthesizer"], prs, {72: (0.0, 5)})[0], 1)

    def test_old_holder_fails_mine_after_adoption(self):
        prs = [labelled(300, "in-progress", title="T-0901: x")]
        code, out, _ = run_board(["mine", "300", "worker", "--run", "R-old"], prs, {300: (0.0, 5)}, holder="R-new")
        self.assertEqual(code, 1)
        self.assertIn("taken over by R-new", out)
        self.assertEqual(run_board(["mine", "300", "worker", "--run", "R-new"], prs, {300: (0.0, 5)}, holder="R-new")[0], 0)

    def test_old_synthesizer_fails_mine_after_adoption(self):
        prs = [labelled(72, "synthesizer")]
        self.assertEqual(run_board(["mine", "72", "synthesizer", "--run", "R-a"], prs, {72: (0.0, 5)}, holder="R-b")[0], 1)

    def test_claims_from_before_adr_0028_have_no_holder_and_pass(self):
        prs = [labelled(300, "in-progress", title="T-0901: x")]
        self.assertEqual(run_board(["mine", "300", "worker", "--run", "R-x"], prs, {300: (0.0, 5)}, holder=None)[0], 0)


class AdoptParkSweep(unittest.TestCase):
    def test_adopt_refuses_a_live_lock(self):
        prs = [labelled(300, "in-progress", title="T-0901: x")]
        code, out, calls = run_board(["adopt", "300", "worker", "R-new"], prs, {300: (1.0, 4)})
        self.assertEqual(code, 1)
        self.assertEqual(calls, [])

    def test_adopt_relabels_and_records_the_holder(self):
        prs = [labelled(300, "orphaned", title="T-0901: x")]
        code, out, calls = run_board(["adopt", "300", "worker", "R-new"], prs, {300: (9.0, 4)})
        self.assertEqual(code, 0)
        self.assertIn(("DELETE", "issues/300/labels/orphaned", {}), calls)
        self.assertIn(("POST", "issues/300/labels", {"labels[]": "in-progress"}), calls)
        self.assertTrue(any(c[1] == "issues/300/comments" and c[2]["body"].startswith("lock-holder: R-new") for c in calls))

    def test_adopt_of_a_stale_lock_counts_the_death(self):
        prs = [labelled(300, "in-progress", title="T-0901: x")]
        code, out, calls = run_board(["adopt", "300", "worker", "R-new"], prs, {300: (6.5, 4)})
        self.assertEqual(code, 0)
        self.assertIn(("POST", "issues/300/labels", {"labels[]": "orphaned"}), calls)

    def test_park_gives_up_the_lock(self):
        code, out, calls = run_board(["park", "300", "worker", "R-a", "budget"], [], {})
        self.assertIn(("DELETE", "issues/300/labels/in-progress", {}), calls)
        self.assertIn(("POST", "issues/300/labels", {"labels[]": "orphaned"}), calls)

    def test_sweep_orphans_stale_locks_and_closes_finished_orphans(self):
        prs = [labelled(300, "in-progress", title="T-0901: x"),       # stale → orphaned
               labelled(301, "in-progress", title="T-0903: y"),       # live → untouched
               labelled(302, "orphaned", title="T-0904: z"),          # task done → closed
               labelled(70, "orphaned"), labelled(72, "synthesizer")]  # older synth orphan → closed
        code, out, calls = run_board(["sweep"], prs, {300: (7.0, 3), 301: (0.5, 3), 72: (0.2, 2)})
        self.assertIn(("POST", "issues/300/labels", {"labels[]": "orphaned"}), calls)
        self.assertFalse(any("issues/301/labels" in c[1] for c in calls))
        self.assertIn(("PATCH", "pulls/302", {"state": "closed"}), calls)
        self.assertIn(("PATCH", "pulls/70", {"state": "closed"}), calls)
        self.assertNotIn(("PATCH", "pulls/300", {"state": "closed"}), calls)

    def test_synthesizer_check_adopts_the_newest_orphan(self):
        prs = [labelled(70, "orphaned"), labelled(72, "synthesizer")]
        code, out, _ = run_board(["check", "synthesizer"], prs, {70: (9.0, 3), 72: (4.0, 3)})
        self.assertEqual(code, 0)
        self.assertIn("adopt #72", out)
        self.assertIn("close, with a comment: #70", out)



class ReviewerAndSynthesizer(unittest.TestCase):
    """ADR-0029: a reviewer merges a few pull requests a run; the synthesizer folds their notes in."""

    def capacity(self, prs, commits, notes):
        with mock.patch.object(lock, "pending_reviews", lambda: notes), \
             mock.patch.object(lock, "candidates", lambda *a, **k: []):
            return run(["capacity"], prs, commits)[1]

    def setUp(self):
        if not lock.LIMITS["chain"]:
            self.skipTest("chaining is off")

    def test_review_waiting_fires_reviewer(self):
        out = self.capacity([pr(60, "review", "T-0060: x")], {}, 0)
        self.assertIn("NEXT: fire reviewer", out)
        self.assertNotIn("fire synthesizer", out)

    def test_live_reviewer_is_not_fired_twice(self):
        prs = [pr(70, "synthesizer", "Reviewer run R-1"), pr(60, "review", "T-0060: x")]
        out = self.capacity(prs, {70: (0.2, 2)}, 0)
        self.assertNotIn("fire reviewer", out)
        self.assertIn("NEXT: nothing", out)

    def test_notes_with_nothing_else_to_do_fire_synthesizer(self):
        self.assertIn("NEXT: fire synthesizer", self.capacity([], {}, 1))

    def test_no_notes_no_review_fires_nothing(self):
        self.assertIn("NEXT: nothing", self.capacity([], {}, 0))

    def test_review_comes_before_the_synthesizer(self):
        for notes in (9, 11):
            out = self.capacity([pr(60, "review", "T-0060: x")], {}, notes)
            self.assertIn("NEXT: fire reviewer", out)
            self.assertNotIn("fire synthesizer", out)

    def test_synthesizer_goes_first_once_enough_notes_wait(self):
        for notes in (12, 30):
            out = self.capacity([pr(n, "review", f"T-00{n}: x") for n in (60, 61, 62, 63)], {}, notes)
            self.assertIn("NEXT: fire synthesizer", out)
            self.assertNotIn("fire reviewer", out)

    def test_nobody_is_fired_for_the_shared_lock_while_it_is_held(self):
        prs = [pr(70, "synthesizer"), pr(60, "review", "T-0060: x")]
        out = self.capacity(prs, {70: (0.2, 2)}, 30)
        self.assertNotIn("fire synthesizer", out)
        self.assertNotIn("fire reviewer", out)

    def test_reviewer_leaves_the_free_lock_to_the_synthesizer(self):
        with mock.patch.object(lock, "pending_reviews", lambda: 12):
            code, out = run(["check", "reviewer"], [], {})
            self.assertEqual(code, 1)
            self.assertIn("left to the synthesizer", out)
            self.assertEqual(run(["check", "synthesizer"], [], {})[0], 0)
        with mock.patch.object(lock, "pending_reviews", lambda: 11):
            self.assertEqual(run(["check", "reviewer"], [], {})[0], 0)

    def test_reviewer_title_takes_the_shared_lock(self):
        self.assertEqual(lock.role_label_of(pr(70, "orphaned", "Reviewer run R-1")), "synthesizer")

    def test_reviewer_mine_yields_to_a_live_older_synthesizer(self):
        prs = [pr(72, "synthesizer"), pr(74, "synthesizer", "Reviewer run R-2")]
        self.assertEqual(run(["mine", "74", "reviewer"], prs, {72: (0.5, 2), 74: (0.0, 1)})[0], 1)

    def test_reviewer_mine_holds_alone(self):
        prs = [pr(74, "synthesizer", "Reviewer run R-2")]
        self.assertEqual(run(["mine", "74", "reviewer"], prs, {74: (0.0, 1)})[0], 0)

    def test_check_reviewer_is_the_shared_lock(self):
        prs = [pr(72, "synthesizer")]
        self.assertEqual(run(["check", "reviewer"], prs, {72: (0.5, 2)})[0], 1)


class RedSchedules(unittest.TestCase):
    """T-0457: `capacity` names a red scheduled run, and says nothing when all is well."""

    def capacity(self, answers, named=()):
        """answers: {file name: (state, conclusion or None for "never ran")}, or None for no answer from GitHub."""
        self.asked = []

        def github(path):
            self.asked.append(path)
            name = path.split("/")[2]
            if answers[name] is None:
                return None
            state, conclusion = answers[name]
            if "/runs?" not in path:
                return {"state": state}
            return {"workflow_runs": [] if conclusion is None else
                    [{"id": 777, "created_at": "2027-01-05T04:31:00Z", "conclusion": conclusion}]}

        with mock.patch.object(lock, "scheduled_workflows", lambda root=None: list(answers)), \
             mock.patch.object(lock, "try_api", github), \
             mock.patch.object(lock, "tasks_naming", lambda run: list(named)):
            code, out = run(["capacity"], [], {})
        self.assertEqual(code, 0)
        self.assertIn("NEXT:", out)  # whatever the schedules say, the run still learns what to fire
        return [line for line in out.splitlines() if "RED SCHEDULE" in line]

    def test_green_and_absent_runs_print_nothing(self):
        self.assertEqual(self.capacity({"a.yml": ("active", "success"), "b.yml": ("active", None),
                                        "c.yml": ("active", "skipped")}), [])

    def test_a_failed_or_cancelled_run_is_named(self):
        for conclusion in ("failure", "cancelled", "timed_out", "startup_failure"):
            line, = self.capacity({"a.yml": ("active", "success"), "vision-index.yml": ("active", conclusion)})
            for part in ("vision-index.yml", "777", "2027-01-05", conclusion, "no task names it yet"):
                self.assertIn(part, line)

    def test_a_run_a_task_already_names_says_so(self):
        line, = self.capacity({"a.yml": ("active", "failure")}, named=["T-0999 (todo)"])
        self.assertIn("named in T-0999 (todo)", line)

    def test_a_switched_off_schedule_is_named_though_its_last_run_was_green(self):
        line, = self.capacity({"a.yml": ("disabled_inactivity", "success")})
        self.assertIn("disabled_inactivity", line)

    def test_no_answer_from_github_is_said_and_stops_nothing(self):
        line, = self.capacity({"a.yml": None})
        self.assertIn("no answer", line)

    def test_only_finished_scheduled_runs_on_main_are_asked_for(self):
        self.capacity({"a.yml": ("active", "success")})
        query = next(p for p in self.asked if "/runs?" in p)
        for part in ("workflows/a.yml/", "event=schedule", "branch=main", "status=completed"):
            self.assertIn(part, query)

    def test_tasks_are_matched_by_the_whole_run_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "tasks").mkdir()
            (Path(tmp) / "tasks" / "T-0999-x.md").write_text("---\nstatus: todo\n---\nRun 777 was red.\n")
            with mock.patch.object(lock.board, "ROOT", Path(tmp)):
                self.assertEqual(lock.tasks_naming(777), ["T-0999 (todo)"])
                self.assertEqual(lock.tasks_naming(77), [])


class CardDataPin(unittest.TestCase):
    """T-0582: `capacity` says when newer card data is published than the Pi installs, and which task moves the pin."""
    PIN, NEW = "index-20990101", "index-20990205"

    def capacity(self, published, pin=PIN, tasks=(), **broken):
        """published: the release tags GitHub lists, or None for no answer. tasks: (id, status, outputs, text)."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "versions.env").write_text(f"GUIDE_TAG=guide-20991231\nINDEX_TAG={pin}\n")
            board_tasks = {}
            for tid, status, outputs, text in tasks:
                (root / f"{tid}.md").write_text(text)
                board_tasks[tid] = {"id": tid, "status": status, "outputs": outputs, "_path": f"{tid}.md", "lane": "fw"}
            self.asked = []

            def github(path):
                self.asked.append(path)
                return None if published is None else [{"tag_name": t, "draft": False} for t in published]

            patches = [mock.patch.object(lock, "card_data_pin", REAL_CARD_DATA), mock.patch.object(lock, "try_api", github),
                       mock.patch.object(index_pin, "VERSIONS", root / broken.get("versions", "versions.env")),
                       mock.patch.object(index_pin, "download", lambda url: self.fail("a second way to GitHub")),
                       mock.patch.object(lock.board, "ROOT", root), mock.patch.object(lock.board, "load", lambda: (board_tasks, [])),
                       mock.patch.object(lock, "candidates", lambda *a, **k: [])]
            if "check" in broken:
                patches.append(mock.patch.object(index_pin, "check", broken["check"]))
            with contextlib.ExitStack() as stack:
                for p in patches:
                    stack.enter_context(p)
                code, out = run(["capacity"], [], {})
        self.assertEqual(code, 0)
        self.assertIn("NEXT:", out)  # whatever the look at the pin says, the run still learns what to fire
        return [line for line in out.splitlines() if "CARD DATA" in line]

    def test_the_newest_pin_prints_nothing(self):
        self.assertEqual(self.capacity([self.PIN, "index-20981201", "guide-20991231"]), [])
        self.assertEqual(self.asked, ["releases?per_page=100&page=1"])

    def test_a_pin_behind_names_both_tags(self):
        line, = self.capacity([self.NEW, self.PIN])
        for part in (self.PIN, self.NEW, "no open task moves the pin yet"):
            self.assertIn(part, line)

    def test_a_pin_behind_names_the_open_task_that_moves_it(self):
        env = ["release/firmware/versions.env"]
        line, = self.capacity([self.NEW, self.PIN], tasks=[
            ("T-0901", "todo", env, "Look at INDEX_TAG."),
            ("T-0902", "blocked", env, f"Move the pin to {self.NEW}."),
            ("T-0903", "done", env, "Moved INDEX_TAG."),
            ("T-0904", "dropped", env, "Move INDEX_TAG."),
            ("T-0905", "todo", env, "Pin a newer Moonraker."),
            ("T-0906", "todo", ["meta/lock.py"], "Say when INDEX_TAG is behind.")])
        self.assertTrue(line.endswith("the pin is for T-0901 (todo), T-0902 (blocked)"), line)

    def test_what_could_not_be_checked_is_said_and_stops_nothing(self):
        def crash(*a):
            raise KeyError("index_pin.py changed\nunder us")

        for why, line in (("no answer", self.capacity(None)),
                          ("not among the published", self.capacity([self.NEW])),
                          ("pins no index", self.capacity([self.NEW], pin="")),
                          ("FileNotFoundError", self.capacity([self.PIN], versions="gone.env")),
                          ("KeyError", self.capacity([self.PIN], check=crash))):
            with self.subTest(why):
                self.assertEqual(len(line), 1)
                self.assertIn("not checked", line[0])
                self.assertIn(why, line[0])


class ScheduledWorkflows(unittest.TestCase):
    def test_a_workflow_with_a_schedule_is_found_and_a_comment_is_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / ".github" / "workflows"
            folder.mkdir(parents=True)
            (folder / "a.yml").write_text("on:\n  schedule:   # monthly\n    - cron: '1 1 5 * *'\n")
            (folder / "b.yml").write_text("# schedule:\non:\n  push:\njobs:\n  x:\n    if: github.event_name != 'schedule'\n")
            self.assertEqual(REAL_SCHEDULED(Path(tmp)), ["a.yml"])

    def test_every_cron_line_in_this_repository_is_found(self):
        folder = lock.board.ROOT / ".github" / "workflows"
        cron = [p.name for p in sorted(folder.glob("*.y*ml")) if "- cron:" in p.read_text()]
        self.assertEqual(REAL_SCHEDULED(), cron)
        self.assertIn("vision-index.yml", cron)


class PointerRows(unittest.TestCase):
    """T-0401: section 5 of human/REVIEW.md, with rows shortened to a pointer to CALLS.md."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.review, self.calls = Path(tmp.name) / "REVIEW.md", Path(tmp.name) / "CALLS.md"
        for name, path in (("REVIEW", self.review), ("CALLS", self.calls)):
            p = mock.patch.object(bookkeep, name, path)
            p.start()
            self.addCleanup(p.stop)

    def write(self, *rows, recorded=range(1, 21)):
        self.review.write_text("top\n" + bookkeep.NEW_BLOCK + "\n".join(rows) + "\n\n" + bookkeep.PREV
                               + "\nThe run before: C-1 to C-2.\n\n" + bookkeep.END + "\nbottom\n")
        self.calls.write_text("".join(f"| **C-{n}** | x (T-0001) | a | b | c |\n" for n in recorded))

    def do(self, fn, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            fn(*args)
        return self.review.read_text()

    def test_roll_reads_every_form_of_pointer_row(self):
        for last in ("**C-6 to C-9**", "**C-6** to **C-9**", "**C-6, C-9**", "**C-6 to C-7, C-9**"):
            self.write("| **C-5** | x, unlike **C-99** (T-0001) | a | b | c |", f"| {last} | y (T-0002) | a | b | c |")
            self.assertIn("The run before: C-5 to C-9, in", self.do(bookkeep.roll), last)

    def test_fold_makes_one_row_and_roll_still_counts_it(self):
        self.write("| **C-5** | x (T-0001) | a | b | c |", "| **C-6** | y (T-0002) | a | b | c |",
                   "| **C-7 to C-8** | z (T-0001) | a | b | c |")
        text = self.do(bookkeep.fold, "T-0001", "What x and z do")
        self.assertIn("| **C-5, C-7 to C-8** | What x and z do (T-0001) | See [`CALLS.md`](calls/CALLS.md) |", text)
        self.assertIn("| **C-6** | y (T-0002) | a | b | c |", text)
        self.assertEqual(text.count("(T-0001)"), 1)
        self.assertEqual(self.do(bookkeep.fold, "T-0001", "What x and z do"), text)  # twice changes nothing
        self.assertIn("The run before: C-5 to C-8, in", self.do(bookkeep.roll))

    def test_fold_refuses_to_drop_a_call_that_calls_md_lacks(self):
        self.write("| **C-5** | x (T-0001) | a | b | c |", recorded=[4])
        before = self.review.read_text()
        for args in (("T-0001", "x"), ("T-0003", "no such rows"), ("T-0001", "a | b")):
            with self.assertRaises(SystemExit):
                bookkeep.fold(*args)
        self.assertEqual(self.review.read_text(), before)


class PreviousSynthesizer(unittest.TestCase):
    """T-0250: `since` and `human-input` on a run's own branch and in the shallow clone a session starts from."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp, self.origin = Path(tmp.name), Path(tmp.name) / "origin"
        self.git(self.tmp, "init", "-q", "-b", "main", str(self.origin))

    def git(self, where, *args):
        me = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"]
        return subprocess.run(["git", *me, "-C", str(where), *args], check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, where, subject, file="notes.md"):
        path = where / file
        path.parent.mkdir(exist_ok=True)
        with path.open("a") as f:
            f.write(subject + "\n")
        self.git(where, "add", "-A")
        self.git(where, "commit", "-q", "-m", subject)
        return self.git(where, "rev-parse", "HEAD")

    def history(self, after=5):
        self.commit(self.origin, "Synthesizer run R-1 (#1)")
        self.merge = self.commit(self.origin, "Synthesizer run R-2 (#2)")
        self.tyler = self.commit(self.origin, "Update REVIEW.md", "human/REVIEW.md")
        for n in range(after):
            self.commit(self.origin, f"T-000{n}: work (#{n + 3})", "human/REVIEW.md")

    def clone(self, *how):
        there = self.tmp / "clone"
        self.git(self.tmp, "clone", "-q", *how, self.origin.as_uri(), str(there))
        self.git(there, "checkout", "-q", "-b", "synth/R-3")
        self.commit(there, "Synthesizer run R-3")                      # the run's own claim commit
        p = mock.patch.object(bookkeep, "ROOT", there)
        p.start()
        self.addCleanup(p.stop)
        return there

    def human_input(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            bookkeep.human_input(False)
        return out.getvalue()

    def check(self):
        self.assertTrue(self.merge.startswith(bookkeep.since()) and bookkeep.since())
        self.assertIn("Update REVIEW.md", self.human_input())
        self.assertNotIn("T-000", self.human_input())

    def test_a_runs_own_claim_commit_is_not_the_previous_run(self):
        self.history()
        self.clone()
        self.check()

    def test_a_shallow_clone_is_deepened(self):
        self.history()
        for depth in ("1", "3", "6"):                                  # 6: Tyler's commit is the last one held
            with self.subTest(depth):
                there = self.clone("--depth", depth)
                self.check()
                subprocess.run(["rm", "-rf", str(there)], check=True)

    def test_a_shallow_clone_that_reaches_the_merge_fetches_nothing(self):
        self.history()
        there = self.clone("--depth", "7")
        self.git(there, "remote", "remove", "origin")
        self.check()

    def test_a_pull_request_that_is_no_agents_is_human_input(self):
        self.history()
        self.commit(self.origin, "ADR-0030: the playground (human-assist) (#99)", "human/REVIEW.md")
        self.clone()
        self.assertIn("(human-assist) (#99)", self.human_input())

    def test_no_history_and_no_way_to_fetch_it_stops(self):
        self.history()
        there = self.clone("--depth", "2")
        self.git(there, "remote", "set-url", "origin", (self.tmp / "gone").as_uri())
        for ask in (bookkeep.since, self.human_input):
            with self.assertRaisesRegex(SystemExit, "fetch"):
                ask()

    def test_a_whole_history_without_one_says_so(self):
        self.commit(self.origin, "Update REVIEW.md", "human/REVIEW.md")
        self.clone()
        self.assertEqual(bookkeep.since(), "")
        self.assertIn("Update REVIEW.md", self.human_input())


if __name__ == "__main__":
    unittest.main()
