"""T-0221: a green `vision real` must mean the cards were scored. These tests run the shell text of the workflow's
scoring steps under the shell GitHub uses, with a stand-in for `python3`, and check that each fails when it should."""
import os
import pathlib
import subprocess

import pytest
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "vision-real.yml"
STEPS = {"real-images": ("Score degraded copies of real cards", "results-real.md"),
         "station-camera": ("Score real cards through the station camera", "results-camera.md"),
         "bowed-cards": ("Score real cards bowed by the pick head", "results-bowed.md"),
         "calibration-sets": ("Calibrate on sets of five real cards", "results-calibration.md")}


def run_step(tmp_path, job, python_exit, sample="true", lines="true"):
    """Run the step with a `python3` that prints one line and exits `python_exit`.
    Returns (exit code, output, the arguments python3 was given, the step summary)."""
    name, _ = STEPS[job]
    steps = yaml.safe_load(WORKFLOW.read_text())["jobs"][job]["steps"]
    step, = [s for s in steps if s.get("name") == name]
    assert "${{" not in step["run"], "keep expressions in the step's env, so this test runs what CI runs"
    assert "shell" not in step and not step.get("continue-on-error")
    bin_, data, extra = tmp_path / "bin", tmp_path / "data", tmp_path / "lines"
    for d in (bin_, data, extra):
        d.mkdir()
    (data / "stats.json").write_text("{}")
    (extra / "census.json").write_text("{}")
    fake = bin_ / "python3"
    fake.write_text(f'#!/bin/sh\necho "$@" > "{tmp_path}/args"\necho "the report"\nexit {python_exit}\n')
    fake.chmod(0o755)
    summary = tmp_path / "summary"
    env = dict(os.environ, PATH=f"{bin_}:{os.environ['PATH']}", DATA=str(data), LINES=str(extra),
               GITHUB_STEP_SUMMARY=str(summary), SAMPLE_HIT=sample, LINES_HIT=lines)
    script = tmp_path / "step.sh"
    script.write_text(step["run"])
    # GitHub's default shell on Linux is `bash -e {0}`: no pipefail unless the step sets it
    p = subprocess.run(["bash", "-e", str(script)], cwd=tmp_path, env=env, capture_output=True, text=True, timeout=30)
    args = (tmp_path / "args").read_text() if (tmp_path / "args").exists() else None
    return p.returncode, p.stdout + p.stderr, args, summary.read_text() if summary.exists() else ""


@pytest.mark.parametrize("job", STEPS)
def test_a_scoring_step_is_green_only_when_real_eval_is(tmp_path, job):
    code, out, args, summary = run_step(tmp_path, job, 0)
    assert code == 0, out
    assert "real_eval.py" in args and "the report" in summary


@pytest.mark.parametrize("job", STEPS)
def test_a_crash_or_a_failed_check_reddens_the_step_and_keeps_the_report(tmp_path, job):
    code, _, _, summary = run_step(tmp_path, job, 3)
    assert code == 3
    assert "the report" in summary


@pytest.mark.parametrize("job, command", [("real-images", "eval"), ("station-camera", "camera"), ("bowed-cards", "bowed"),
                                          ("calibration-sets", "calibration")])
def test_a_scoring_step_asks_for_the_check(tmp_path, job, command):
    _, _, args, _ = run_step(tmp_path, job, 0)
    assert f"real_eval.py {command} " in args and "--check" in args.split()


@pytest.mark.parametrize("job", STEPS)
def test_the_report_is_uploaded_when_the_check_fails(tmp_path, job):
    _, report = STEPS[job]
    steps = yaml.safe_load(WORKFLOW.read_text())["jobs"][job]["steps"]
    upload, = [s for s in steps if s.get("uses", "").startswith("actions/upload-artifact@")]
    assert upload["if"] == "always()" and report in upload["with"]["path"].split()
    assert run_step(tmp_path, job, 1)[0] == 1
    for path in upload["with"]["path"].split():        # every file it names is there although the check failed
        assert (tmp_path / path).exists(), path


@pytest.mark.parametrize("script", ["station_geometry.py", "bowed_focus.py"])
def test_the_station_geometry_is_checked(script):
    """T-0455, T-0508: no other workflow runs them. A step of its own, so its exit code is the step's."""
    steps = yaml.safe_load(WORKFLOW.read_text())["jobs"]["real-images"]["steps"]
    step, = [s for s in steps if script in s.get("run", "")]
    assert step["run"].strip() == f"python3 lanes/vision/{script}"
    assert not step.get("continue-on-error") and "if" not in step


@pytest.mark.parametrize("job", ["station-camera", "bowed-cards", "calibration-sets"])
@pytest.mark.parametrize("sample, lines", [("", "true"), ("true", ""), ("false", "false")])
def test_a_cache_miss_fails_the_camera_step_and_says_why(tmp_path, sample, lines, job):
    code, out, args, summary = run_step(tmp_path, job, 0, sample, lines)
    assert code != 0 and args is None
    assert "::error::Nothing was scored" in out and "re-run" in out
    assert "Nothing was scored" in summary


def test_the_workflow_can_still_be_dispatched():
    """The `order point` workflow dispatches it. YAML reads the key `on` as True."""
    assert "workflow_dispatch" in yaml.safe_load(WORKFLOW.read_text())[True]
