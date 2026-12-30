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
    assert n == {"lintel": 2, "strut": 2, "post": 2, "end": 2, "base": 2}, n
    assert {CR.CHANNELS[k][2] for k in ("Base's rear wall", "Base's floor groove")} == {"base"}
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


# --- the channels in the bases and the plug's pocket in the post's foot (T-0309) ----------------------------------
@pytest.fixture(scope="module")
def bases():
    return {"bin_base": B.build_base(), "bin_base_pi": B.build_base_fit("pi"), "bin_base_board": B.build_base_fit("board"),
            "bin_tower_base": B.build_base_fit("tower"), "bin_cap_base": B._mirror(B.build_base(B.CAP, end="cap"), B.CAP)}


def test_every_bin_base_has_the_way_from_the_contact_to_the_post(bases):
    """Two wires side by side fit all along: the groove, its tunnels under the rack and the saddle, the wall. Material outside it."""
    w, x, d = B.CH_W["base"] / 2, B.BASE_CH_X, B.CH_DEEP
    e = 0.02
    for name in ("bin_base", "bin_base_pi", "bin_base_board"):
        b = bases[name]
        assert b.is_valid and len(b.solids()) == 1, name
        groove = B.box(x - w + e, x + w - e, B.BASE_CH_Y0 + e, B.Y_BACK + d - e, B.SHELL - d + e, B.SHELL)
        wall = B.box(x - w + e, x + w - e, B.Y_BACK, B.Y_BACK + d - e, B.SHELL - d + e, B.BASE_H)
        assert _vol(b & groove) < 1e-6 and _vol(b & wall) < 1e-6, name
        for y in (90.0, 140.0, B.TRACK_Y, 187.0, 220.0):
            floor = B.box(x - w, x + w, y - 0.5, y + 0.5, 0.0, B.SHELL)
            assert math.isclose(_vol(b & floor), 2 * w * (B.SHELL - d), abs_tol=1e-3), (name, y)      # ICD-02: 1.5 of 3 mm is left
            for side in (x - w - 0.3, x + w):
                assert _vol(b & B.box(side, side + 0.3, y - 0.5, y + 0.5, B.SHELL - d, B.SHELL)) > 0.4, (name, y)
        behind = B.box(x - w, x + w, B.Y_BACK, B.Y_BACK + B.SHELL, 30.0, 31.0)
        assert math.isclose(_vol(b & behind), 2 * w * (B.SHELL - d), abs_tol=1e-3), name
        assert _vol(b & B.box(x - w, x + w, B.CONTACT_YZ[0], B.BASE_CH_Y0, 0.0, B.SHELL)) > 2 * w * 3.0 * 14.9, name   # whole in front
        assert _vol(b & B.box(x - w, x + w, B.CONTACT_YZ[0], B.BASE_CH_Y0, B.SHELL, B.SHELL + 3.0)) < 1e-6, name      # and clear, for the joints


def test_an_end_bases_corner_carries_the_end_segments_groove_on(bases):
    w, d = B.CH_W["end"] / 2, B.CH_DEEP
    for name, width in (("bin_tower_base", None), ("bin_cap_base", B.CAP)):
        b = bases[name]
        at = (lambda x: x) if width is None else (lambda x: width - x)           # the cap's outer wall is on the right
        def slab(x0, x1, y0, y1, z0, z1):
            return b & B.box(min(at(x0), at(x1)), max(at(x0), at(x1)), y0, y1, z0, z1)
        assert b.is_valid and len(b.solids()) == 1, name
        assert _vol(slab(B.SHELL - d + 0.02, B.SHELL + 1.5, B.END_REED_Y - w + 0.02, B.END_REED_Y + w - 0.02, B.SHELL + 0.01, B.BASE_H)) < 1e-6, name
        assert _vol(slab(0.0, B.SHELL, B.END_REED_Y - 1, B.END_REED_Y + 1, 30.0, 31.0)) == pytest.approx(2 * (B.SHELL - d), abs=1e-3), name
        assert _vol(slab(0.0, B.SHELL, B.END_REED_Y - 1, B.END_REED_Y + 1, 0.0, B.SHELL)) == pytest.approx(2 * 9.0, abs=1e-3), name


def test_the_scripts_way_in_the_base_is_the_drawn_one():
    assert CR.FLOOR_X == B.BASE_CH_X and CR.PLUG_ROOM == B.PLUG_POCKET
    assert -B.BASE_H + B.SHELL - B.CH_DEEP < CR.FLOOR_Z < -B.BASE_H + B.SHELL
    assert math.isclose(CR.PLUG_TOP, B.PLUG_SOLE + B.PLUG_POCKET[2])
    assert CR.CONTACT[0] + CR.lead_joint() > 0 and CR.CONTACT[0] < B.BASE_CH_Y0 < B.LOOP_LANES_Y[0]


PLUG = (4.25, 3.3, 12.0)      # mm the joined housings: wide, deep, long [assumed: ICD-02 section 6; B-006 step 3.12 measures them]


def test_the_plug_goes_into_the_posts_foot_and_nothing_stands_before_the_mast(wall):
    """In the wall: from the front, between two bars, to the pocket's back; two wires behind every bar; the notch over the channel."""
    foot = -B.NZ * B.H
    for c in range(B.P.BLOCKS_WIDE):
        f = Pos(-(c + 1) * B.W, 0, -B.NZ * B.H) * wall[f"frame{c}"]
        assert f.is_valid and len(f.solids()) == 1
        assert B._bb(f & B.box(-20, 20, 200, 300, foot - 1, foot + 150))[1] >= B.Y_BACK - 1e-6              # nothing in front of y 241
        x0, back = -B.FRAME_HALF + B.PLUG_LIP[0] + 0.2, B.Y_BACK + B.PLUG_POCKET[1] - 0.05
        z = foot + sum((B.PLUG_BARS[0][1], B.PLUG_BARS[1][0])) / 2
        way = B.box(x0, x0 + PLUG[0], B.Y_BACK - 10, back, z - PLUG[2] / 2, z + PLUG[2] / 2)
        assert _vol(way & f) < 1e-6 and back - PLUG[1] > B.Y_BACK                                          # in from the front, and behind y 241
        two = (B.Y_BACK + B.PLUG_BAR_T + 0.02, B.Y_BACK + B.PLUG_POCKET[1] - 0.02)
        assert two[1] - two[0] >= 2 * B.WIRE_D
        across = (-B.FRAME_HALF + B.PLUG_LIP[0] + 0.02, -B.FRAME_HALF + B.PLUG_POCKET[0] - 0.02)
        assert across[1] - across[0] >= PLUG[0] + 2 * B.WIRE_D                                             # the plug and two wires beside it
        run = B.box(*across, *two, foot + B.PLUG_SOLE + 0.02, foot + B.PLUG_SOLE + B.PLUG_POCKET[2] - 0.02)
        assert _vol(run & f) < 1e-6                                                                        # the pocket's whole height, behind the bars
        for a, b in B.PLUG_BARS:
            gap = B.box(-B.FRAME_HALF - 1, x0, B.Y_BACK + B.PLUG_BAR_T + 0.02, B.Y_BACK + B.PLUG_LIP[1] - 0.02, foot + a, foot + b)
            assert _vol(gap & f) < 1e-6 and B.PLUG_LIP[1] - B.PLUG_BAR_T >= B.WIRE_D + 0.5                 # a wire goes in at the bar's free end
            assert _vol(f & B.box(-B.FRAME_HALF, 2.0, B.Y_BACK, B.Y_BACK + B.PLUG_BAR_T, foot + a, foot + b)) == pytest.approx(12.0 * B.PLUG_BAR_T * (b - a), rel=1e-3)
        # the post's channel opens onto the pocket's top, and the notch in the sole lies over the base's channel
        top = foot + B.PLUG_SOLE + B.PLUG_POCKET[2]
        assert _vol(f & B.box(-B.CH_W["post"] / 2 + 0.02, 0.45, B.Y_BACK, B.Y_BACK + B.CH_DEEP - 0.02, top - 2.0, top + 2.0)) < 1e-6
        w = B.CH_W["base"] / 2
        up = B.box(B.BASE_CH_X - B.W - w, B.BASE_CH_X - B.W + w, B.Y_BACK, B.Y_BACK + B.CH_DEEP, foot - 60.0, foot + B.PLUG_SOLE + 1.0)
        up_wall = Pos((c + 1) * B.W, 0, B.NZ * B.H) * up
        assert all(_vol(up_wall & wall[t]) < 1e-3 for t in (f"frame{c}", f"base{c}"))


def test_the_post_still_stands_with_the_pocket_in_its_foot(wall):
    """On both bases, and it carries section_check.py's 5 kg twice over: its weaker foot in Euler's column by Timoshenko's energy
    method (the sine for the shape), pinned ends, E over CREEP as there; the channel's groove taken off all the way up, too."""
    foot, f = -B.NZ * B.H, B.build_frame()
    def slice_at(z):
        s = f & B.box(-50, 50, B.Y_BACK - 1, 300, foot + z, foot + z + 0.01)
        return s.matrix_of_inertia[0][0] / 0.01
    at = Pos(B.W, 0, B.NZ * B.H) * f
    left, right = (_vol(Pos(0, 0, -0.01) * at & wall[b]) / 0.01 for b in ("base0", "base1"))
    assert left > 20.0 and right > 25.0, (left, right)                          # ICD-02's pocket, open at the foot, left 6 on the left
    S = B.section()
    n, weak = 100, 0.0
    in_pocket, in_bar, above = slice_at(40.0), slice_at(30.0), slice_at(100.0)
    for k in range(n):
        z = (k + 0.5) * S.POST_H / n
        i = above if not B.PLUG_SOLE < z < B.PLUG_SOLE + B.PLUG_POCKET[2] else in_pocket
        weak += 2.0 / n * math.sin(math.pi * z / S.POST_H) ** 2 / i
    carries = math.pi ** 2 * (S.E_PLA / S.CREEP) / weak / S.POST_H ** 2
    assert in_bar >= in_pocket and carries / S.post_n >= 2.0, (in_pocket, above, carries / S.post_n)


def test_the_pocket_opens_no_line_of_sight_and_a_hole_in_its_skin_would_be_seen(wall):
    """`verify()` looks through the back as far as the posts' backs. Here the same look at one post, whole and with a 4 mm hole."""
    x, y1 = B.W, B.FRAME_Y1
    lo, hi = (x - 14.0, B.Y_BACK - 0.1, -B.BASE_H), (x + 14.0, y1, B.COVER_TOP - 1.0)
    depths = tuple(0.1 + d for d in B.WALL_DEPTHS) + (y1 - lo[1] - B.POST_SKIN / 2,)
    near = {t: s for t, s in wall.items() if B._touch(B._bb(B.box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])), B._bb(s))}
    assert B.see_through(lo, hi, 1, list(near.values()), depths) < 0.1
    holed = dict(near, frame0=near["frame0"] - B._cyl_y(x - 5.0, 40.0, B.Y_BACK, y1 + 1, 2.0))
    assert B.see_through(lo, hi, 1, list(holed.values()), depths) > 5.0
