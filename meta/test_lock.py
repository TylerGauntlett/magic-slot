#!/usr/bin/env python3
"""Tests for the stale-synthesizer rules in lock.py (T-0078). No network: GitHub is faked.

Run: python3 meta/test_lock.py
"""
import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lock  # noqa: E402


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
        self.assertIn("close first", out)
        self.assertIn("#72", out)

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

    def test_worker_lock_keeps_six_hours_even_with_one_commit(self):
        self.assertEqual(lock.stale_after("in-progress", 1), 6)
        self.assertEqual(lock.stale_after("in-progress", 9), 6)

    def test_capacity_fires_synthesizer_past_a_stale_lock(self):
        prs = [pr(72, "synthesizer")] + [pr(60 + i, "review", f"T-00{60 + i}: x") for i in range(lock.LIMITS["review_cap"])]
        code, out = run(["capacity"], prs, {72: (2.0, 1)})
        self.assertIn("synthesizer lock: STALE", out)
        if lock.LIMITS["chain"]:
            self.assertIn("NEXT: fire synthesizer", out)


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


if __name__ == "__main__":
    unittest.main()
