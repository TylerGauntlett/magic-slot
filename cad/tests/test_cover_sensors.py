"""The cover loop's sensors and channels as drawn (T-0270; ICD-02 section 6, ADR-0018).

* The places cad draws are the ones `lanes/elec/scripts/cover_sensor.py` proves: the same names, the same values.
* Every one of the eight covers has its reed seated on the fixed side and its sensing magnet seated in the cover.
* Every drawn channel is at least n x WIRE_D + WIRE_CLEAR wide for the n wires `cable_runs.py` routes along it.
"""
import importlib.util
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "cad"), str(ROOT / "cad" / "parts")]
import bin_shell as B  # noqa: E402
from build123d import Pos  # noqa: E402


def _script(name):
    path = ROOT / "lanes" / "elec" / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_t0270_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CS = _script("cover_sensor")
CR = _script("cable_runs")


def test_the_drawn_places_are_the_modelled_ones():
    for name in ("LID_REED_X", "LID_REED_Y", "REED_TOP_BELOW", "MAG_OFFSET", "LID_SENSE_REC", "BACK_REED_X",
                 "BACK_REED_DEPTH", "BACK_MAG_OFFSET", "END_REED_IN", "END_REED_Y", "REED_D", "REED_L"):
        assert math.isclose(getattr(B, name), getattr(CS, name), abs_tol=1e-9), name
    assert B.LID_SENSE_X == 179.0 and B.LID_SENSE_DEEP == 3.9          # ICD-02 section 6 (T-0275), as written
    sensors = {n: r for n, r, _ in CS.layout(ncols=B.P.BLOCKS_WIDE)[0]}
    drawn = {n: s for n, k, _, _, s in B.cover_sensors() if k == "reed"}
    for name, centre in sensors.items():
        key = "reed_" + name                               # lid0, back0, tower_lid, cap_lid
        c = drawn[key].bounding_box().center()
        assert max(abs(a - b) for a, b in zip((c.X, c.Y, c.Z), centre)) < 1e-6, (name, key)


@pytest.fixture(scope="module")
def wall():
    return {tag: solid for tag, _, solid in B.wall_assembly()}


def test_every_cover_has_a_seated_reed_and_magnet(wall):
    sensors = B.cover_sensors()
    reeds = [s for s in sensors if s[1] == "reed"]
    mags = [s for s in sensors if s[1] == "magnet"]
    covers = {t for t, p, _ in B.wall_assembly() if p in B.COVER_OFF}
    assert len(reeds) == len(mags) == len(covers) == 2 * B.P.BLOCKS_WIDE + 2        # eight for the MVP
    assert {h for *_, h, _ in mags} == covers
    for name, _, _, holder, solid in sensors:
        host = wall.get(holder)
        if host is None:                                   # a back reed: in the rail's rear slot, not in a printed piece
            assert holder.startswith("top_guide_rail"), name
            continue
        assert (host & solid).volume < 1e-6, name          # in its seat, not in the plastic
        grown = B._bb(solid)
        probe = B.box(grown[0] - 0.25, grown[3] + 0.25, grown[1] - 0.25, grown[4] + 0.25, grown[2] - 0.25, grown[5] + 0.25)
        assert (host & probe).volume > 1.0, f"{name}: no seat round it in {holder}"


def test_the_sensing_magnets_sit_where_the_model_puts_them():
    sense = {n: m[0] for n, _, m in CS.layout(ncols=B.P.BLOCKS_WIDE)[0]}
    drawn = {n: s for n, k, _, _, s in B.cover_sensors() if k == "magnet"}
    for name, centre in sense.items():
        key = "magnet_sense_" + name
        c = drawn[key].bounding_box().center()
        assert max(abs(a - b) for a, b in zip((c.X, c.Y, c.Z), centre)) < 1e-6, name


def _count(runs, keep):
    return sum(1 for pts in runs if any(keep(a, b) for a, b in zip(pts, pts[1:])))


def test_every_channel_takes_the_wires_routed_along_it():
    """n from cable_runs.py's own polylines: a wire counts in a run if one of its legs lies along that run."""
    f = 1.0
    paths = []
    real = CR._path
    CR._path = lambda pts, _f: paths.append(pts) or 0.0
    try:
        CR.cover_loop_runs(f)
    finally:
        CR._path = real
    lz, sz, ry = CR.LID_REED[2], CR.STRUT_Z, CR.REAR_Y
    near = lambda u, v: abs(u - v) < 1e-6  # noqa: E731
    col0 = [p for p in paths if all(-1 <= q[0] <= B.W + 1 for q in p) and p[0][0] >= 0]
    n = {
        # along x at the lid reed's y, from the frame to the reed: the lintel's channel
        "lintel": _count(col0, lambda a, b: near(a[1], b[1]) and near(a[1], CR.LID_REED[1]) and not near(a[0], b[0])),
        # along y at the strut's height
        "strut": _count(col0, lambda a, b: near(a[2], sz) and near(b[2], sz) and not near(a[1], b[1])),
        # up or down the post behind the back cover, over its top 11 mm (where the most share it)
        "post": _count(col0, lambda a, b: near(a[1], ry) and near(b[1], ry) and min(a[2], b[2]) <= CR.BACK_REED[2] < max(a[2], b[2])),
        # across the post to the rail's rear slot at the back reed's height
        "cross": _count(col0, lambda a, b: near(a[2], CR.BACK_REED[2]) and near(b[2], CR.BACK_REED[2]) and not near(a[1], b[1])),
    }
    ends = [p for p in paths if p[0][0] < 0]
    n["end"] = _count(ends, lambda a, b: near(a[1], CR.END_REED_Y) and near(b[1], CR.END_REED_Y) and not near(a[2], b[2]))
    assert n == {"lintel": 2, "strut": 2, "post": 3, "cross": 2, "end": 2}, n
    for k, wires in n.items():
        assert B.CH_W[k] >= wires * B.WIRE_D + B.WIRE_CLEAR - 1e-9, k
        assert B.CH_WIRES[k] >= wires, k


def test_the_channels_are_drawn_at_their_widths():
    """Probe each drawn channel: open across CH_W - 0.1 at its centre line, closed 0.3 mm outside it."""
    def open_across(solid, centre, axis, width, at):
        lo, hi = list(at), list(at)
        for i in range(3):
            lo[i] -= 0.05
            hi[i] += 0.05
        inner = list(lo), list(hi)
        inner[0][axis], inner[1][axis] = centre - width / 2 + 0.05, centre + width / 2 - 0.05
        outer = list(lo), list(hi)
        outer[0][axis], outer[1][axis] = centre + width / 2 + 0.05, centre + width / 2 + 0.35
        return (solid & B.box(inner[0][0], inner[1][0], inner[0][1], inner[1][1], inner[0][2], inner[1][2])).volume < 1e-9 \
            and (solid & B.box(outer[0][0], outer[1][0], outer[0][1], outer[1][1], outer[0][2], outer[1][2])).volume > 1e-6
    shell, frame = B.build_shell(), B.build_frame()
    assert open_across(shell, B.LID_REED_Y, 1, B.CH_W["lintel"], (B.W - 20, 0, B.H - B.CH_DEEP / 2))
    assert open_across(frame, 0.0, 0, B.CH_W["strut"], (0, 100.0, B.CH_DEEP / 2))
    assert open_across(frame, 0.0, 0, B.CH_W["post"], (0, B.FRAME_Y1 - B.CH_DEEP / 2, -100.0))
    assert open_across(frame, 0.0, 0, B.CH_W["cross"], (0, B.Y_BACK + 2.0, B.CROSS_Z - B.NZ * B.H))
    end = B.build_end(B.TOWER)
    assert open_across(end, B.END_REED_Y, 1, B.CH_W["end"], (B.SHELL - B.CH_DEEP / 2, 0, 50.0))
    for solid in (shell, frame, end):
        assert solid.is_valid and len(solid.solids()) == 1


def test_the_sensing_seats_are_as_deep_as_ICD_02_says():
    lid = B.build_lid()
    x, y = B.sense_xy()
    r = B.SEAT_D / 2 - 0.1
    assert (lid & B.box(x - r, x + r, y - 0.5, y + 0.5, 0.0, B.LID_SENSE_DEEP - 0.05)).volume < 1e-9
    assert (lid & B.box(x - 0.5, x + 0.5, y - 0.5, y + 0.5, B.LID_SENSE_DEEP + 0.05, B.LID_T)).volume > 0.0
    assert math.isclose(B.LID_T - B.LID_SENSE_DEEP, 1.1, abs_tol=1e-9)
