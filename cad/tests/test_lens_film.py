"""What holds the film over the station's lens (P-036, T-0472): it turns, it stays, it leaves the barrel and the picture free. Built from
the two pieces alone; test_assembly.py's interference check has them in the machine."""
import math
import sys
from pathlib import Path

import pytest

CAD = Path(__file__).resolve().parents[1]
for p in (str(CAD), str(CAD / "parts")):
    if p not in sys.path:
        sys.path.insert(0, p)

import lens_film_cap as L  # noqa: E402
import photo_station as PH  # noqa: E402
from bought import camera_module3 as CM, polarising_film as PF  # noqa: E402
from build123d import Pos, Rot  # noqa: E402


def _common(a, b):
    both = a & b
    return sum(s.volume for s in both.solids()) if both else 0.0


@pytest.fixture(scope="module")
def cap():
    return L.cap()


def _film(turned=0.0):
    half = PH.LENS_FILM / 2
    return Rot(0, 0, turned) * Pos(-half, -half, L.FILM_Z) * PF.build(PH.LENS_FILM, PH.LENS_FILM)


def test_the_barrel_is_free_over_its_whole_focus_travel(cap):
    """4.74 mm lens, 10 cm to infinity [verified: product brief, 2026-12-01]: 0.236 mm of travel by the thin lens; twice that is kept free."""
    assert L.FOCUS_TRAVEL == pytest.approx(0.236, abs=0.001)
    assert L.barrel().bounding_box().max.Z == pytest.approx(PH.LENS_Z + 2 * L.FOCUS_TRAVEL)
    for piece in (cap, L.ring(sprung=False), _film()):
        assert _common(L.barrel(), piece) == 0
    assert _common(Pos(0, 0, 0.6) * L.barrel(), _film()) > 0.1            # the test can fail: a barrel out by 1.07 mm meets the film


def test_nothing_but_the_film_is_in_the_picture_with_the_holder_off_centre_by_its_play(cap):
    """The view is drawn wider than it is (from the whole barrel's face, the picture's corner angle all round), so the card is seen whole."""
    play, ring = L.HOLDER_FIT + L.RING_FIT, L.ring(sprung=False)
    assert L.VIEW_SLOPE > math.hypot(*PH.CARD) / 2 / PH.LENS_TO_CARD      # wider than the card's own corner
    for a in range(0, 360, 45):
        dx, dy = math.cos(math.radians(a)), math.sin(math.radians(a))
        assert _common(L.view(), Pos(L.HOLDER_FIT * dx, L.HOLDER_FIT * dy, 0) * cap) < 1e-6
        assert _common(L.view(), Pos(play * dx, play * dy, 0) * ring) < 1e-6
    assert _common(L.view(), Pos(1.5, 0, 0) * ring) > 0.1                  # the test can fail
    # and all of the picture passes through the film, wherever it is turned
    slab = L.view() & (Pos(0, 0, L.FILM_Z + 0.1) * L.Box(40, 40, 0.1))
    for turned in (0, 30, 45):
        assert _common(slab, _film(turned)) == pytest.approx(slab.volume, rel=1e-6)


def test_the_ring_turns_with_its_film_and_its_arms_press_on_the_cup(cap):
    for turned in (0, 20, 45, 90):
        ring = L.ring(turned, sprung=False)
        assert _common(ring, cap) < 1e-6 and _common(ring, _film(turned)) < 1e-6
    ring = L.ring(sprung=False)
    assert _common(ring, _film(20)) > 0.5                                  # the pocket is square: the film cannot stay behind
    assert _common(Pos(0, 0, 0.5) * _film(), ring) > 1.0                   # the ring is over the film: it cannot lift out
    free = L.ring()
    assert 0.1 < _common(free, cap) < 3.0                                  # unsprung, the two bumps stand in the cup's wall: that is the grip
    for r in (cap, free):
        assert r.is_valid and len(r.solids()) == 1


def test_the_cap_rests_on_the_holder_and_cannot_turn(cap):
    camera = Pos(*PH.camera_at(0, 0)) * (CM.board() + CM.lens())
    assert _common(cap, camera) == 0
    assert _common(Pos(0, 0, -0.1) * cap, camera) > 1.0                    # it stands on the holder's top
    assert _common(Rot(0, 0, 5) * cap, camera) > 0.1                       # 5 degrees is more than the socket allows
    screws = [Pos(x, y, L.BOARD_FACE_Z) * L.Cylinder(L.SCREW_HEAD[0] / 2, L.SCREW_HEAD[1], align=L._CMIN) for x, y in PH.cam_holes()]
    assert all(_common(cap, s) == 0 for s in screws)


def test_the_figures_hold_and_a_film_too_near_fails(monkeypatch):
    assert len(L.checks()) >= 10
    monkeypatch.setattr(PH, "LENS_FILM_GAP", 0.4)
    with pytest.raises(AssertionError, match="barrel's tip to the film"):
        L.checks()
