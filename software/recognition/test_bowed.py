"""T-0508: a card bowed by the pick head, as `synth.StationBow` draws it, and `real_eval.py bowed` on stand-ins on disk."""
import os
import subprocess
import sys

import numpy as np
import pytest

import real_eval
import synth
from test_real_eval_camera import HERE, fake_data  # noqa: F401  (a fixture)

PX = synth.PX_PER_MM


def test_the_bow_is_the_heads():
    """The figures of ADR-0006 Amendment 1: middle +4.0, long edges -0.3, flat under the lip, straight outside the posts."""
    b = synth.StationBow(4.3)
    assert b.height(0) == pytest.approx(4.0, abs=0.05) and b.height(31.5) == pytest.approx(-0.3, abs=0.05)
    assert b.height(5.0) == b.height(0) and b.height(-20) == b.height(20) and b.height(17) == pytest.approx(b.held_mm)
    assert np.diff(b.height([18, 22, 26, 30]), 2) == pytest.approx(0, abs=1e-9)
    assert synth.StationBow(0.0).height([0, 31.5]) == pytest.approx([2.5, 2.5])


def test_defocus_is_nothing_at_the_focus_and_grows_with_the_distance_from_it():
    b = synth.StationBow(4.3, focus_mm=2.0)
    assert b.sigma_mm(np.array([2.0]))[0] == 0
    # 2 mm off, 114.8 mm away: a disc of 2.633 x 2 / 114.8 = 0.046 mm
    assert 4 * b.sigma_mm(np.array([0.0, 4.0])) == pytest.approx([0.0459, 0.0459], abs=2e-4)


def outline(card, bow):
    """How wide a white card looks at its middle, and how long at its middle and 29 mm across, mm."""
    m = np.float32([[1, 0, 300], [0, 1, 300]])
    out = bow(card, m, (synth.MW + 600, synth.MH + 600))
    seen = out[..., 0] > 127
    mid = out.shape[0] // 2
    wide = seen[mid].sum() / PX
    column = lambda x: seen[:, int(out.shape[1] / 2 + x * PX)].sum() / PX              # noqa: E731
    return wide, column(0), column(29.0)


def test_a_bowed_card_is_smaller_in_its_middle_and_as_wide_as_the_geometry_says():
    white = np.full((synth.MH, synth.MW, 3), 255, np.uint8)
    D, L = synth.StationBow.DISTANCE_MM, synth.MH / PX                                  # 88.5: the stand-in's own long side
    wide, long_mid, long_edge = outline(white, synth.StationBow(0, 0, None))
    assert (wide, long_mid, long_edge) == pytest.approx((63.5, L, L), abs=0.2)
    wide, long_mid, long_edge = outline(white, synth.StationBow(0, 2.5, None))
    assert (wide, long_mid) == pytest.approx((63.5 * D / (D + 2.5), L * D / (D + 2.5)), abs=0.2)
    wide, long_mid, long_edge = outline(white, synth.StationBow(4.3, 2.5, None))
    assert long_mid == pytest.approx(L * D / (D + 4.0), abs=0.2)                    # 3 mm shorter in the middle...
    assert long_edge == pytest.approx(L * D / (D + synth.StationBow(4.3).height(29.0)), abs=0.25)      # ...than near the edges
    assert 62.0 < wide < 63.3                                                           # foreshortened, not farther away


@pytest.mark.parametrize("focus, at", [(2.0, 0.0), (0.0, 0.0), (0.0, 25.0), (-10.0, 0.0), (-30.0, 0.0)])
def test_the_defocus_drawn_is_the_defocus_computed(focus, at):
    """A thin line's spread in the picture grows by the variance asked for, a fifth of a pixel as well as two (OpenCV's own
    Gaussian draws nothing under about 0.3 px: the first runs of T-0508 showed sharp cards)."""
    line = np.zeros((synth.MH, synth.MW, 3), np.uint8)
    line[synth.MH // 2 - 2:synth.MH // 2 + 3] = 250
    m = np.float32([[1, 0, 300], [0, 1, 300]])

    def spread(bow):
        out = bow(line, m, (synth.MW + 600, synth.MH + 600)).astype(float)[..., 0]
        c = out[:, int(out.shape[1] / 2 + at * PX)]
        y = np.arange(len(c)) - (c * np.arange(len(c))).sum() / c.sum()
        return (c * y ** 2).sum() / c.sum()
    bow = synth.StationBow(4.3, 2.5, focus)
    want = (bow.sigma_mm(np.array([float(bow.height(at * (1 + 3 / 112.8)))]))[0] * PX) ** 2
    assert want > 0.02 or at == 25.0
    assert spread(bow) - spread(synth.StationBow(4.3, 2.5, None)) == pytest.approx(want, rel=0.06, abs=0.004)


def test_a_bow_draws_nothing_from_the_generator():
    """So that a seed gives the same card, place, light and noise bowed and flat."""
    recs, specs = synth.make_collection(1, seed=3)
    card = synth.render(**specs[recs[0]["id"]])
    flat, empty, _ = synth.station_photo(card, np.random.default_rng(5), margin=1.36)
    same, e0, _ = synth.station_photo(card, np.random.default_rng(5), margin=1.36, bow=synth.StationBow(0, 0, None))
    bent, e1, _ = synth.station_photo(card, np.random.default_rng(5), margin=1.36, bow=synth.StationBow(4.3))
    assert np.array_equal(empty, e0) and np.array_equal(empty, e1)
    assert np.abs(flat.astype(int) - same).mean() < 0.1 < np.abs(flat.astype(int) - bent).mean()


def test_bowed_command_end_to_end(fake_data):  # noqa: F811
    env = {k: v for k, v in os.environ.items() if k != "GITHUB_RUN_ID"}
    code = "import real_eval; real_eval.BOWED_CALIBRATIONS = 1; real_eval.BOWED_LEVELS = ('expected',); real_eval.main()"
    out = subprocess.run([sys.executable, "-c", code, "bowed", "--data", str(fake_data), "--n", "3", "--workers", "2"],
                         capture_output=True, text=True, env=env, cwd=HERE, timeout=600)
    assert out.returncode == 0, out.stderr
    for name, bow, _, px in synth.BOWED_ROWS:
        assert f"| expected | {name} | {bow.focus_mm:g} mm | a {'flat' if px == PX else 'held'} card | 100.0 % |" in out.stdout
    assert "computed, not measured" in out.stdout


def tallies(**bad):
    t = {}
    for level in real_eval.BOWED_LEVELS:
        for row in range(len(synth.BOWED_ROWS)):
            t[row, level] = x = real_eval.Tally()
            x.n, x.name, x.conf = 100, 99, 50
            for k, v in (bad if row == 3 else {}).items():
                setattr(x, k, v)
    return t


def test_what_reddens_the_run():
    assert real_eval.bowed_faults(tallies()) == [] and real_eval.bowed_faults(tallies(name=96)) == []
    assert "name right 95.0 %" in real_eval.bowed_faults(tallies(name=95))[0]
    assert "TH-R1b" in real_eval.bowed_faults(tallies(conf_wrong=1))[0]
    assert "TH-R1a" in real_eval.bowed_faults(tallies(named_wrong=1))[0]
    assert len(real_eval.bowed_faults({})) == 12
    none = tallies()
    for x in none.values():
        x.conf = 0
    assert "no photo was reported confident" in real_eval.bowed_faults(none)[0]
