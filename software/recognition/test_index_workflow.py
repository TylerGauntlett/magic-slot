"""What must stay true of `.github/workflows/vision-index.yml` (T-0238): who can write, what is pinned, when it publishes."""
import pathlib
import re

import pytest

yaml = pytest.importorskip("yaml")
FILE = pathlib.Path(__file__).resolve().parents[2] / ".github" / "workflows" / "vision-index.yml"
W = yaml.safe_load(FILE.read_text())
JOBS = W["jobs"]
ON = W.get("on", W.get(True))


def test_every_action_is_pinned_by_commit():
    uses = [s["uses"] for j in JOBS.values() for s in j["steps"] if "uses" in s]
    assert uses and all(re.fullmatch(r"actions/[a-z/-]+@[0-9a-f]{40}", u) for u in uses)


def test_only_the_one_step_release_job_can_write():
    assert W["permissions"] == {"contents": "read"}
    writers = [n for n, j in JOBS.items() if "write" in (j.get("permissions") or {}).values()]
    assert writers == ["release"]
    assert len(JOBS["release"]["steps"]) == 1
    run = JOBS["release"]["steps"][0]["run"]
    assert "gh release create" in run and "pip" not in run and "python" not in run
    assert not re.search(r"gh release (delete|upload|edit)|--clobber|-X (DELETE|PATCH|PUT)", run)


def test_a_release_needs_the_gate_main_and_the_schedule_or_an_explicit_yes():
    j = JOBS["release"]
    assert j["needs"] == "gate"
    cond = " ".join(j["if"].split())
    assert cond == ("always() && needs.gate.result == 'success' && github.ref == 'refs/heads/main' && "
                    "(github.event_name == 'schedule' || inputs.publish)")
    assert "needs.audit.result == 'success'" in JOBS["gate"]["if"]
    assert set(JOBS["gate"]["needs"]) == {"refresh-build", "report", "audit"}
    assert ON["workflow_dispatch"]["inputs"]["publish"]["default"] is False


def test_the_schedule_is_monthly_and_starts_the_refresh_only():
    (cron,) = [c["cron"] for c in ON["schedule"]]
    minute, hour, day, month, weekday = cron.split()
    assert day.isdigit() and int(day) <= 28 and (month, weekday) == ("*", "*")
    assert [n for n, j in JOBS.items() if "'schedule'" in str(j.get("if"))] == ["refresh-plan", "release"]


def test_a_token_is_never_in_a_step_that_installs():
    for j in JOBS.values():
        assert "GH_TOKEN" not in (j.get("env") or {})
        for s in j["steps"]:
            assert not ("GH_TOKEN" in (s.get("env") or {}) and re.search(r"pip install|apt-get", s.get("run", "")))
