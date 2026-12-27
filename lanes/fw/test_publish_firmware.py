"""The publish job of .github/workflows/fw-board.yml (T-0356): its own steps, word for word, run by bash as Actions runs
them, with a stand-in `gh` that keeps releases in a folder. No network. And the release's name where the builder reads it.
"""
import hashlib
import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
JOBS = yaml.safe_load((ROOT / ".github/workflows/fw-board.yml").read_text())["jobs"]
PINS = dict(re.findall(r"^(FIRMWARE_\w+)=(.*)$", (ROOT / "release/firmware/versions.env").read_text(), re.M))
GOOD, BAD = b"the firmware", b"the firmware, one byte more"
TAG = "firmware-20990101"

GH = r'''#!/usr/bin/env bash
# release create TAG FILES... | release download TAG ... -D DIR | api repos/.../releases/tags/TAG
echo "$1 $2" >> "$RELEASES/calls"
case "$1 $2" in
  "api "*) [ -d "$RELEASES/${2##*/}" ];;
  "release download") while [ "$1" != -D ]; do [ "$1" != download ] || tag="$2"; shift; done; cp "$RELEASES/$tag/firmware.bin" "$2/";;
  "release create") mkdir "$RELEASES/$3" && cp firmware.bin firmware.bin.sha256 notes.md "$RELEASES/$3/"; [ -z "${SPOIL:-}" ] || echo x >> "$RELEASES/$3/firmware.bin";;
  *) exit 9;;
esac
'''


@pytest.fixture
def publish(tmp_path):
    for d in ("bin", "releases", "temp", "pub"):
        (tmp_path / d).mkdir()
    (tmp_path / "bin/gh").write_text(GH)
    (tmp_path / "bin/gh").chmod(0o755)

    def run(built, tag=TAG, **more):
        """The job with `built` as the artifact. Stops at the first step that fails, as Actions does."""
        (tmp_path / "pub/firmware.bin").write_bytes(built)
        env = {"PATH": f"{tmp_path}/bin:{os.environ['PATH']}", "RELEASES": str(tmp_path / "releases"), "RUNNER_TEMP": str(tmp_path / "temp"),
               "GITHUB_REPOSITORY": "o/r", "GITHUB_SERVER_URL": "https://example.test", "GITHUB_RUN_ID": "1", "GITHUB_SHA": "c0ffee",
               "GITHUB_STEP_SUMMARY": str(tmp_path / "summary"), "TAG": tag, "SHA": hashlib.sha256(GOOD).hexdigest(), "KLIPPER": "v0", **more}
        out = ""
        for step in (s for s in JOBS["publish"]["steps"] if "run" in s):
            r = subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", step["run"]], cwd=tmp_path / step["working-directory"],
                               env=env, text=True, capture_output=True, timeout=30)
            out += r.stdout + r.stderr
            if r.returncode:
                return r.returncode, out
        return 0, out
    run.releases = tmp_path / "releases"
    return run


def test_the_pinned_file_is_published_under_its_name(publish):
    rc, out = publish(GOOD)
    assert rc == 0, out
    got = publish.releases / TAG
    assert (got / "firmware.bin").read_bytes() == GOOD
    assert (got / "firmware.bin.sha256").read_text() == f"{hashlib.sha256(GOOD).hexdigest()}  firmware.bin\n"
    assert "`firmware.bin`" in (got / "notes.md").read_text()


def test_a_planted_mismatch_publishes_nothing(publish):
    rc, out = publish(BAD)
    assert rc == 1 and "nothing was published" in out
    assert list(publish.releases.iterdir()) == []       # no release, and GitHub was never called


@pytest.mark.parametrize("tag", ["", "v1.0", "firmware-2099"])
def test_a_tag_that_is_not_a_firmware_tag_publishes_nothing(publish, tag):
    assert publish(GOOD, tag)[0] == 1 and list(publish.releases.iterdir()) == []


@pytest.mark.parametrize("there, rc, says", [(GOOD, 0, "nothing to do"), (BAD, 1, "never replaced")])
def test_a_release_that_exists_is_left_alone(publish, there, rc, says):
    (publish.releases / TAG).mkdir()
    (publish.releases / TAG / "firmware.bin").write_bytes(there)
    got, out = publish(GOOD)
    assert got == rc and says in out, out
    assert (publish.releases / TAG / "firmware.bin").read_bytes() == there
    assert "release create" not in (publish.releases / "calls").read_text()


def test_a_file_spoiled_on_its_way_to_the_release_fails_the_run(publish):
    rc, out = publish(GOOD, SPOIL="1")
    assert rc == 1 and "the uploaded file reads" in out


def test_the_job_checks_against_versions_env_and_holds_the_token_in_one_step():
    build, job = JOBS["build"], JOBS["publish"]
    pins = next(s for s in build["steps"] if s.get("id") == "pins")["run"]
    assert "release/firmware/versions.env" in pins and "sha=$FIRMWARE_SHA256" in pins and "tag=$FIRMWARE_TAG" in pins
    runs = [s for s in job["steps"] if "run" in s]
    assert all(s["env"]["SHA"] == "${{ needs.build.outputs.sha }}" for s in runs)
    assert ["GH_TOKEN" in s["env"] for s in runs] == [False, True]
    assert job["needs"] == "build" and "inputs.publish" in job["if"]
    assert not any("checkout" in s.get("uses", "") for s in job["steps"])


def test_versions_env_names_a_firmware_release():
    assert re.fullmatch(r"firmware-\d{8}", PINS["FIRMWARE_TAG"]) and re.fullmatch(r"[0-9a-f]{64}", PINS["FIRMWARE_SHA256"])
