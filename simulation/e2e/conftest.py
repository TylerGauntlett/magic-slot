import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from harness import supported_columns  # noqa: E402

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
