"""The photo station's soldered strip leads, the camera's screws and the lever connectors' cells (T-0478), on the bin as built."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT / "cad", ROOT / "cad" / "parts"):
    if str(p) not in sys.path:
        sys.path.append(str(p))

import _camera_cable as CC  # noqa: E402
import bin_shell as B  # noqa: E402
import lens_film_cap as LF  # noqa: E402
import photo_station as PH  # noqa: E402

CX, CY = B.bay_1()
FRONT = CY - PH.OPEN_Y
D = PH.LEAD_D


@pytest.fixture(scope="module")
def shell():
    return B.build_shell_cam()


def test_both_leads_leave_each_channel_and_reach_the_slot(shell):
    """A flat pair of wires, side by side, all the way from the strip's front end to the slot: in the channel, through the lip's gap,
    down the rail's face, over the floor in front of the cable, down beside the cable."""
    cable = CC.solid(CX, CY, B.CAM_SLOT)
    x0, _, y0, y1 = B.CAM_SLOT
    lane = CX + PH.CABLE_LANE_X - PH.CABLE_W / 2                       # the cable's left edge
    ya, yb = FRONT + 3.0, FRONT + 3.0 + 2 * D                          # the pair turned to run across the bay
    assert yb < FRONT + PH.LEAD_GAP
    fl, ch = PH.FLOOR_T + 0.01, PH.SEAT_FLOOR_Z + 0.01
    for s, (x, y, _) in zip((-1, 1), PH.strips_at(CX, CY)):
        face = CX + s * PH.BAY_RAIL_IN                                 # the rail's inner face
        inner = face - s * (D + 0.5)
        way = [B.box(x + 0.5, x + 0.5 + 2 * D, ya, y, ch, ch + D),                           # off the strip's end
               B.box(*sorted((x + PH.STRIP_W / 2, inner)), ya, yb, ch, ch + D),              # through the gap
               B.box(*sorted((face - s * 0.01, inner)), ya, yb, fl, ch + D),                 # down the rail
               B.box(*sorted((inner, x0 + 1.0)), ya, yb, fl, fl + D),                        # over the floor
               B.box(x0 + 0.2, x0 + 0.2 + 4 * D, ya, y1, fl, fl + D),                        # back to the slot
               B.box(x0 + 0.2, x0 + 0.2 + 4 * D, y0 + 0.5, y0 + 0.5 + D, -1.0, fl + D)]      # all four down through it
        for i, w in enumerate(way):
            assert B._common(shell, w) < 1e-6, (s, i)
            assert B._common(cable, w) < 1e-6, (s, i)
    assert x0 + 0.2 + 4 * D < lane


def test_the_lip_still_stands_beside_the_whole_strip(shell):
    for s, (_, y, _) in zip((-1, 1), PH.strips_at(CX, CY)):
        a, b = sorted((CX + s * PH.BAY_RAIL_IN, CX + s * PH.BAY_SEAT_IN))
        lip = B.box(a, b, y, y + PH.BAY_STRIP_L, PH.SEAT_FLOOR_Z, PH.SEAT_FLOOR_Z + PH.SEAT_DEPTH)
        assert B._common(shell, lip) == pytest.approx(lip.volume, rel=1e-6)


def test_the_cameras_screws_go_in_and_grip(shell):
    from build123d import Align, Cylinder, Pos
    low = (Align.CENTER, Align.CENTER, Align.MIN)
    face = LF.BOARD_FACE_Z
    d, pitch, length = PH.CAM_SCREW
    camera = Pos(*PH.camera_at(CX, CY)) * PH._CM.build()
    for x, y in PH.cam_holes():
        at = Pos(CX + x, CY + y, face - length)
        core = at * Cylinder(d / 2 - 0.61 * pitch, length, align=low)
        assert B._common(shell, core) < 1e-6                                              # an open hole down to the tip
        thread = at * (Cylinder(d / 2, length - PH._CM.BOARD_T, align=low) - Cylinder(PH.PILOT_D / 2, length, align=low))
        assert B._common(shell, thread) == pytest.approx(thread.volume, rel=1e-4)         # plastic all the way round and along
        head = Pos(CX + x, CY + y, face + 0.01) * Cylinder(PH.CAM_SCREW_HEAD[0] / 2, PH.CAM_SCREW_HEAD[1], align=low)
        assert B._common(camera, head) < 1e-6 and B._common(shell, head) < 1e-6


@pytest.mark.parametrize("name, value", [("LEAD_GAP", 7.6), ("LEAD_JOINT", 2.0), ("PILOT_D", 1.8), ("CAM_SCREW", (2.0, 0.4, 5.0))])
def test_wrong_figures_fail_the_build(monkeypatch, name, value):
    monkeypatch.setattr(PH, name, value)
    with pytest.raises(AssertionError):
        PH.bay_checks()


def test_the_lever_connectors_stand_in_their_cells(monkeypatch):
    assert len(B.lever_checks()) == 18
    monkeypatch.setitem(B.LEVER_BODY, "221-413", (22.0, 8.3, 18.6))
    with pytest.raises(AssertionError, match="along its cell"):
        B.lever_checks()
