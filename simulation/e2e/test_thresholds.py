"""The fault rates the suite runs at are the qa thresholds as `lanes/qa/thresholds.md` states them today (T-0176).

`harness.THRESHOLD_RATES` and `harness.TOUCH_NOISE_MM` are written by hand; this test reads the same numbers from
the thresholds' own text, so a change there fails here until the harness follows. Every value is `[assumed]` in
thresholds.md: a bench limit, not a measured rate.
"""
import re
from pathlib import Path

import pytest

from harness import THRESHOLD_RATES, TOUCH_NOISE_MM

TEXT = (Path(__file__).resolve().parents[2] / "lanes" / "qa" / "thresholds.md").read_text()


def row(th_id: str) -> str:
    m = re.search(rf"^\| {th_id} \|(.*)$", TEXT, re.M)
    assert m, f"{th_id} is not a row of thresholds.md"
    return m.group(1)


def in_500(th_id: str) -> float:
    """The bench pass of a 'Picks …' row: '≤ N in 500' as a rate."""
    cells = [c.strip() for c in row(th_id).split("|")]
    m = re.search(r"≤ (\d+) in 500", cells[1])                    # the "Bench pass" column
    assert m, f"{th_id}: no '≤ N in 500' in {cells[1]!r}"
    return int(m.group(1)) / 500


def test_double_rate_is_th_p2():
    assert THRESHOLD_RATES.double == pytest.approx(in_500("TH-P2"))


def test_first_try_miss_rate_is_th_p3():
    assert THRESHOLD_RATES.missed == pytest.approx(in_500("TH-P3"))


def test_jam_rate_is_the_stop_target():
    m = re.search(r"^### Stops that need a person: target 1 in ([\d,]+) moves", TEXT, re.M)
    assert m, "the stop target heading has changed"
    assert THRESHOLD_RATES.jam == pytest.approx(1 / int(m.group(1).replace(",", "")))


def test_touch_noise_is_th_h2_plain_pass():
    m = re.search(r"\*\*≤ (0\.\d+) mm\*\* pass", row("TH-H2"))
    assert m, "TH-H2's plain pass is not written as '**≤ x mm** pass'"
    assert TOUCH_NOISE_MM == pytest.approx(float(m.group(1)))
