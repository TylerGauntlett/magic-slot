import os
import re
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import harness  # noqa: E402
from harness import supported_columns  # noqa: E402

# Where each scenario's command stream goes (T-0175): one G-code file per World the test built, named after the test.
# simulation/klipper/replay.py replays them through Klipper. Not committed (.gitignore).
STREAM_DIR = Path(os.environ.get("E2E_STREAM_DIR", HERE / ".streams"))

TIMES: list[dict] = []          # retrieval rows the scenarios record; printed at the end of the run


@pytest.fixture(params=supported_columns(), ids=lambda n: f"{n}col")
def columns(request):
    """The wall width every scenario runs at. ADR-0027: G2 wants each of 2, 3 and 4 columns; the twin builds only
    today's width until T-0163, and `harness.supported_columns()` grows with it."""
    return request.param


@pytest.fixture
def record_time():
    def record(**row):
        TIMES.append(row)
    return record


def pytest_terminal_summary(terminalreporter):
    if not TIMES:
        return
    from report import table  # noqa: PLC0415
    terminalreporter.write_sep("-", "simulated retrieval times beside T-0019 / T-0062 (computed from [assumed])")
    terminalreporter.write_line(table(TIMES))


@pytest.fixture(autouse=True)
def command_streams(request):
    """Write the command stream of every World this test built, passed or not (T-0175)."""
    harness.STREAMS.clear()
    yield
    name = re.sub(r"[^A-Za-z0-9_.-]+", "-", request.node.name).strip("-")
    for i, rec in enumerate(harness.STREAMS):
        rec.write(STREAM_DIR / f"{name}{'' if i == 0 else f'.{i}'}.gcode")
    harness.STREAMS.clear()
