"""T-0548: `real_eval.py calibration`, the CI job's command, on stand-ins on disk, and what turns it red."""
import os
import subprocess
import sys

import real_eval
from test_real_eval_camera import HERE, fake_data  # noqa: F401  (a fixture)


def test_calibration_command_end_to_end(fake_data):  # noqa: F811
    env = {k: v for k, v in os.environ.items() if k != "GITHUB_RUN_ID"}
    code = "import real_eval; real_eval.BOWED_LEVELS = ('expected',); real_eval.main()"
    out = subprocess.run([sys.executable, "-c", code, "calibration", "--check", "--data", str(fake_data), "--sets", "2", "--workers", "2"],
                         capture_output=True, text=True, env=env, cwd=HERE, timeout=600)
    assert out.returncode == 0, out.stderr
    assert "| expected | all in place | now | 2 | 0.0 % |" in out.stdout
    assert "| expected | the fourth 6 mm out of place | now | 2 | 100.0 % |" in out.stdout
    assert "Computed, not measured" in out.stdout


def results(refused=0, taken=0, off=0.3):
    """100 sets a row: `refused` sound ones refused, `taken` with a card out of place taken, at both levels."""
    yes, no = (off, None), (None, "card in picture 1 found 9.0 mm from the others")
    return [(level, moved, k, {"until T-0548": yes, "now": no if (k >= taken if moved else k < refused) else yes})
            for level in real_eval.BOWED_LEVELS for moved in (False, True) for k in range(100)]


def test_what_reddens_the_run():
    assert real_eval.calibration_faults(results()) == [] and real_eval.calibration_faults(results(3, 10)) == []
    assert "4 of 100 sound sets refused" in real_eval.calibration_faults(results(refused=4))[0]
    assert "11 of 100 sets with a card out of place taken" in real_eval.calibration_faults(results(taken=11))[0]
    assert "100 of 100 places over 1.45 mm off, no card out of place" in real_eval.calibration_faults(results(off=1.5))[0]
    assert real_eval.calibration_faults([r for r in results(taken=4, off=1.5) if r[1]])[1].startswith("expected: 4 of 100 places over 1.45 mm off, a card out")
    assert len(real_eval.calibration_faults([])) == 4


def test_the_report_names_the_card_that_was_refused():
    rows = [{"name": "Dark Card", "set": "abc", "collector_number": "7"}]
    text = real_eval.calibration_report(results(refused=1, taken=1), rows, [[0] * 5] * 100)
    assert "- set 0, now: card in picture 1 found 9.0 mm from the others — Dark Card [abc 7]" in text
    assert "- expected, set 0, now: the place is 0.30 mm off — Dark Card [abc 7]" in text
