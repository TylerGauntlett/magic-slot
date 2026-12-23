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
        host = wall[holder]                                # a back reed's is its clip in the rail's rear slot (T-0308)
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


def test_every_channel_takes_the_wires_routed_along_it():
    """n from cable_runs.py's own polylines, at the most crowded cross-section of each run (T-0289)."""
    n = {CR.CHANNELS[name][2]: wires for name, (wires, _, _) in CR.channels().items() if CR.CHANNELS[name][2]}
    assert n == {"lintel": 2, "strut": 2, "post": 2, "end": 2}, n
    for k, wires in n.items():
        assert B.CH_W[k] >= wires * B.WIRE_D + B.WIRE_CLEAR - 1e-9, k
        assert B.CH_WIRES[k] >= wires, k


def test_the_wires_are_routed_where_the_channels_are_drawn():
    """cable_runs.py's lines lie in the middle of the frame's drawn channels, and in the way past the back keeper."""
    strut, post = (c.bounding_box() for c in B.frame_channels())
    top = B.NZ * B.H
    assert strut.min.X < CR.POST_X - B.W < strut.max.X and strut.min.Z + top < CR.STRUT_Z < strut.max.Z + top
    assert post.min.X < CR.POST_X - B.W < post.max.X and post.min.Y < CR.REAR_Y < post.max.Y
    way = B.back_reed_wire_room(0)[0].bounding_box()
    assert way.min.Y < CR.SLOT_Y < way.max.Y and way.min.Z < CR.BACK_REED[2] < way.max.Z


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
    shell, frame, strut = B.build_shell(), B.build_frame(), B.build_strut()
    assert open_across(shell, B.LID_REED_Y, 1, B.CH_W["lintel"], (B.W - 20, 0, B.H - B.CH_DEEP / 2))
    assert open_across(strut, 0.0, 0, B.CH_W["strut"], (0, 100.0, B.CH_DEEP / 2))
    assert open_across(frame, 0.0, 0, B.CH_W["strut"], (0, B.JOINT_GROOVE[0] + 1.0, B.CH_DEEP / 2))   # on under the joint (T-0332)
    assert open_across(frame, 0.0, 0, B.CH_W["post"], (0, B.Y_BACK + B.CH_DEEP / 2, -100.0))
    end = B.build_end(B.TOWER)
    assert open_across(end, B.END_REED_Y, 1, B.CH_W["end"], (B.SHELL - B.CH_DEEP / 2, 0, 50.0))
    for solid in (shell, frame, strut, end):
        assert solid.is_valid and len(solid.solids()) == 1


def test_the_sensing_seats_are_as_deep_as_ICD_02_says():
    lid = B.build_lid()
    x, y = B.sense_xy()
    r = B.SEAT_D / 2 - 0.1
    assert (lid & B.box(x - r, x + r, y - 0.5, y + 0.5, 0.0, B.LID_SENSE_DEEP - 0.05)).volume < 1e-9
    assert (lid & B.box(x - 0.5, x + 0.5, y - 0.5, y + 0.5, B.LID_SENSE_DEEP + 0.05, B.LID_T)).volume > 0.0
    assert math.isclose(B.LID_T - B.LID_SENSE_DEEP, 1.1, abs_tol=1e-9)


# --- the back reeds' clip in the top rail's rear slot (T-0308) ---------------------------------------------------
@pytest.fixture(scope="module")
def bar():
    """The top rail as the blueprint draws it (cad/bought/vslot2020.py), over the first column."""
    from bought import vslot2020
    return Pos(0, B.GUIDE_Y - B.RAIL / 2, B.RAIL_ZC - B.RAIL / 2) * vslot2020.build(B.W)


def _vol(shape):
    return shape.volume if shape is not None else 0.0


def test_the_clip_presses_each_back_reed_up_under_the_lips(wall, bar):
    held = {n: (h, s) for n, k, _, h, s in B.cover_sensors() if k == "reed" and n.startswith("reed_back")}
    assert {n: h for n, (h, _) in held.items()} == {f"reed_back{c}": f"reed_holder{c}" for c in range(B.P.BLOCKS_WIDE)}
    clip, reed = wall["reed_holder0"], held["reed_back0"][1]
    assert _vol(clip & bar) < 1e-6 and _vol(reed & bar) < 1e-6                         # in the slot of the section as bought
    assert _vol(Pos(0, 0.2, 0) * reed & clip) > 0.1 and _vol(Pos(0, -0.2, 0) * reed & clip) > 0.1   # roof and floor
    assert _vol(Pos(-0.3, 0, 0) * reed & clip) > 0.1                                   # its closed end, on the left
    for dx in (1.0, 5.0, 10.0, 20.0):                                                  # in and out at the right, between the arms
        assert _vol(Pos(dx, 0, 0) * reed & clip) < 1e-6, dx
    assert _vol(Pos(0, 0.5, 0) * clip & bar) > 0.5                                     # the barbs hold under the lips
    assert _vol(Pos(0, -0.2, 0) * clip & bar) > 0.1                                    # and the slot's floor stops it going in


def test_the_clip_goes_in_and_out_from_behind(bar):
    """Pinched, it passes the slot's mouth; the arms bend that far without closing on the leads or passing 1 % strain."""
    thin = B.reed_holder_pinched()
    for back in (0.0, 0.5, 1.0, 2.0, 3.5, 5.0, 8.0):
        assert _vol(Pos(0, back, 0) * thin & bar) < 1e-6, back
    clip = B.build_reed_holder().bounding_box()
    assert math.isclose(clip.max.Y - B.RAIL_SLOT / 2, B.RH_BARB, abs_tol=1e-6)
    assert B.RH_PROUD <= B.BOSS_PROUD - 0.4                                            # the ears clear the back cover's inner face
    arm = B.RH_ENDS[1] - B.RH_BARB_L / 2 - B.RH_X[1]
    assert 1.5 * B.RH_ARM_T * B.RH_BARB / arm ** 2 < 0.01


def test_the_reed_still_closes_wherever_the_cover_leaves_the_clip():
    """The cover's boss keeps the clip within RH_BOSS_GAP along the slot; 0.25 across and 0.1 in depth are its own play.
    The magnet 0.5 mm high as cover_sensor.py's worst case: over the extreme threshold at every blade span swept."""
    name, reed, m = next(s for s in CS.layout(ncols=B.P.BLOCKS_WIDE)[0] if s[0] == "back1")
    for span in (5.0, 7.0, 8.0):
        need = CS.thresholds(span)[0]
        for dx in (-B.RH_BOSS_GAP, B.RH_BOSS_GAP):
            at = (reed[0] + dx, reed[1] - 0.1, reed[2] + B.RAIL_SLOT / 2 - B.RH_HALF)
            assert CS._own(at, m, CS.GAP_TOL, span=span) > need, (span, dx)


def test_the_back_reeds_two_wires_have_a_way_past_the_keeper(wall, bar):
    """ICD-02: two 1.2 mm wires side by side want 3.0 x 1.5 mm. The mouth of the slot in front of the keeper gives it, with
    the back cover on; then across to the post's channel at the seam."""
    fixed = {n: s for n, _, _, s in B.cover_magnets()}
    fixed.update({n: s for n, _, _, _, s in B.cover_sensors()})
    for c in range(B.P.BLOCKS_WIDE):
        ways = B.back_reed_wire_room(c)
        assert ways[0].bounding_box().min.X <= wall[f"keeper_back{c}1"].bounding_box().min.X < ways[0].bounding_box().max.X
        for way in ways:
            size = way.bounding_box().size
            assert size.Z >= 2 * B.WIRE_D + B.WIRE_CLEAR - 1e-6 and size.Y >= B.CH_DEEP - 1e-6
            for n, s in list(wall.items()) + list(fixed.items()):
                assert _vol(way & s) < 1e-6, (c, n)
    assert _vol(B.back_reed_wire_room(0)[0] & bar) < 1e-6
    post = B.back_reed_wire_room(0)[1].bounding_box()                                  # it ends in the post's channel, at its depth
    assert math.isclose(post.max.Y, B.Y_BACK + B.CH_DEEP, abs_tol=1e-6) and post.size.X <= B.CH_W["post"]
