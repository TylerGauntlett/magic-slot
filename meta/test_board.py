#!/usr/bin/env python3
"""Tests for board.py's search for left-over merge conflict markers (T-0584). Needs git, no network.

Run: python3 meta/test_board.py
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
import board  # noqa: E402

OPEN, MIDDLE, CLOSE = "<" * 7, "=" * 7, ">" * 7  # built here, so that this file holds no marker line itself


class ConflictMarkers(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.git("init", "-q", "-b", "main")

    def git(self, *args, ok=True):
        return subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                              check=ok, capture_output=True, text=True)

    def write(self, name, text, add=True):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text if isinstance(text, bytes) else text.encode())
        if add:
            self.git("add", "-f", name)

    def places(self):
        return [e.split(": ")[0] for e in board.marker_errors(self.repo)]

    def test_each_marker_is_named_by_file_and_line(self):
        self.write("human/REVIEW.md", f"# Review\n{OPEN} HEAD\nours\n{MIDDLE}\ntheirs\n{CLOSE} origin/main\n")
        self.assertEqual(self.places(), ["human/REVIEW.md:2", "human/REVIEW.md:6"])

    def test_one_marker_alone_is_enough(self):
        self.write("a.md", f"{OPEN} HEAD\n")
        self.write("b.py", f"x = 1\n{CLOSE} origin/main")  # no newline at the end
        self.assertEqual(self.places(), ["a.md:1", "b.py:2"])

    def test_any_name_and_windows_line_ends(self):
        self.write("a dir/é: 1.txt", f"one\r\n{OPEN} HEAD\r\n")
        self.assertEqual([e.split(": left-over")[0] for e in board.marker_errors(self.repo)], ["a dir/é: 1.txt:2"])

    def test_what_is_no_marker_passes(self):
        self.write("a.md", f"Heading\n{MIDDLE}\n\n    {OPEN} HEAD\n`{CLOSE} main`\n{OPEN}< eight\n{CLOSE}\n>>> quoted\n")
        self.write("part.stl", b"\0\1\n" + f"{OPEN} HEAD\n".encode())
        self.write("untracked.md", f"{OPEN} HEAD\n", add=False)
        self.assertEqual(self.places(), [])

    def test_a_real_conflict_is_found_once_per_marker(self):
        self.write("calls.md", "base\n")
        self.git("commit", "-qm", "base")
        self.git("checkout", "-qb", "side")
        self.write("calls.md", "side\n")
        self.git("commit", "-qm", "side")
        self.git("checkout", "-q", "main")
        self.write("calls.md", "main\n")
        self.git("commit", "-qm", "main")
        self.assertNotEqual(self.git("merge", "side", ok=False).returncode, 0)
        self.assertEqual(self.places(), ["calls.md:1", "calls.md:5"])      # still unmerged
        self.git("add", "calls.md")
        self.git("commit", "-qm", "merged without looking")
        self.assertEqual(self.places(), ["calls.md:1", "calls.md:5"])      # what #821 pushed

    def test_a_search_that_cannot_run_is_an_error(self):
        self.assertIn("failed", board.marker_errors(self.repo / "gone")[0])
        with mock.patch.object(board.subprocess, "run", side_effect=FileNotFoundError("git")):
            self.assertIn("could not be started", board.marker_errors(self.repo)[0])

    def test_validate_exits_1_on_one_and_render_does_not_look(self):
        found = mock.patch.object(board, "marker_errors", lambda: ["a.md:1: planted"])
        for cmd, code in (("validate", 1), ("render", None)):
            out = io.StringIO()
            with found, mock.patch.object(board, "render", lambda tasks: None), \
                    mock.patch.object(sys, "argv", ["board.py", cmd]), contextlib.redirect_stdout(out):
                if code is None:
                    board.main()
                else:
                    with self.assertRaises(SystemExit) as stop:
                        board.main()
                    self.assertEqual(stop.exception.code, code)
            self.assertEqual("planted" in out.getvalue(), code == 1)

    def test_the_repository_as_it_is_passes(self):
        self.assertEqual(board.marker_errors(), [])


if __name__ == "__main__":
    unittest.main()
