"""The two cable chains and what holds their ends (T-0406): cad/parts/_loops.py, loop_arm.py, mast_loop_foot.py."""
import math
import sys
from pathlib import Path

import pytest

CAD = Path(__file__).resolve().parents[1]
for p in (CAD, CAD / "parts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import _loops as L  # noqa: E402
import loop_arm  # noqa: E402
import mast_loop_foot  # noqa: E402
import retriever_envelope as R  # noqa: E402
from bought import drag_chain as DC  # noqa: E402

B, P = R.B, R.P


@pytest.fixture(scope="module")
def wall():
    return B.wall_assembly()


def wall_of(wall, n):
    """The drawn three-column wall at n columns: the add-on column's pieces repeated or left out, the cap moved."""
    cap = {t for t, piece, _ in wall if piece in ("cap", "cap_top", "cap_lid", "cap_base")}
    out = []
    for tag, piece, s in wall:
        if tag in cap:
            out.append((tag, B.Pos((n - R.NX_BINS) * B.W, 0, 0) * s))
        elif B._bb(s)[0] >= 2 * B.W - 1e-6:
            out += [(f"{tag}+{k}", B.Pos(k * B.W, 0, 0) * s) for k in range(n - 2)]
        else:
            out.append((tag, s))
    return out


@pytest.mark.parametrize("n", [2, 3, 4])
def test_the_track_loop_meets_nothing_that_stands_at_any_width(wall, n):
    stop = R.X_STOP + (n - R.NX_BINS) * B.W
    pieces = [(t, s, B._bb(s)) for t, s in wall_of(wall, n)]
    bodies = [B.box(*bx) for bx in L.track_room(n)] + [L.solid(L.track(x)) for x in (R.X_HOME, stop)]
    for body in bodies:
        bb = B._bb(body)
        for tag, s, sb in pieces:
            if all(bb[i] < sb[i + 3] and sb[i] < bb[i + 3] for i in range(3)):
                assert B._common(body, s) < 1e-3, f"the track loop meets {tag} at {n} columns"


def test_every_link_keeps_its_length_and_the_ends_stay_where_they_are_tied():
    for lp in (L.track(R.X_HOME), L.track(R.X_STOP), L.mast(0.0, R.B_MIN), L.mast(0.0, R.B_MAX + R.ML_OVER)):
        p = DC.CHAINS[lp["size"]]["pitch"]
        assert L.point(lp, 0.0) == (0.0, 0.0)
        a, c = L.point(lp, lp["flex"] * p)
        end = [f + a * u + c * v for f, u, v in zip(lp["fixed"], lp["along"], lp["across"])]
        assert end == pytest.approx(lp["moving"], abs=1e-6)
        for k in range(-1, lp["flex"] + 1):
            chord = math.dist(L.point(lp, k * p), L.point(lp, (k + 1) * p))
            assert 0.94 * p < chord <= p + 1e-9                 # across the bend a link is the chord of its arc


def test_the_links_do_not_overlap():
    for lp in (L.track(R.X_WELL), L.mast(0.0, R.b_travel(0))):
        assert len(L.solid(lp).solids()) == lp["flex"] + 2
        links = L.solid(lp).solids()
        assert all(B._common(a, b) < 1e-3 for a, b in zip(links, links[1:]))


def test_the_chain_as_registered_does_not_fit_the_place_icd02_gave_the_mast_loop():
    """Why the mast loop moved: ADR-0016's room behind the lift screw is y 230 to 240."""
    assert min(DC.CHAINS[s]["w"] for s in DC.CHAINS) > 240.0 - 230.0
    # nor does the 10 x 10 chain fit the new one, between the reach motor's mount and the cap's wall at the hard stop
    c = DC.CHAINS["10x10"]
    assert 2 * c["r"] + c["h"] > R.S.TM_X1 - R.S.MOUNT_X1


def test_the_drawn_deck_lets_the_ties_round_the_chain():
    h, y = DC.CHAINS["10x10"]["h"], B.LOOP_FIX_Y
    (a0, a1), (b0, b1) = B.LOOP_TIE_Y
    # in front the whole slot is clear of the chain; the rear one starts under it (T-0445: 15 mm high, was 13.5) and must leave a tie's thickness behind it
    assert a1 <= y - h / 2 and a1 - a0 >= R.TIE and b1 - (y + h / 2) >= R.TIE + 0.5
    deck, under = B.build_deck("board"), B.DECK_TOP - B.DECK_T
    for x0, x1 in B.LOOP_TIES:
        assert B.LOOP_FIX_X - DC.CHAINS["10x10"]["pitch"] <= x0 and x1 <= B.LOOP_FIX_X, "a tie is not on the end link"
        for ya, yb in B.LOOP_TIE_Y:
            assert B._vol(deck & B.box(x0 - B.W, x1 - B.W, ya, yb, under, B.DECK_TOP + 2)) < 1e-6
        assert B._vol(deck & B.box(x0 - B.W, x1 - B.W, a0, b1, B.DECK_TOP + 0.01, B.DECK_TOP + 3)) < 1e-6, "something stands in a tie's way"


def test_the_loops_keep_their_air_where_the_bought_chains_took_it():
    """T-0445: 1.5 mm more height and links 16.7 mm long; what the two loops' ends were moved for."""
    import _xhome
    bend = L.track_room(R.NX_BINS)[0][0]                                # the bend's outside at homing's farthest
    assert bend - _xhome.POST_STEP[0] >= 0.95, "the track loop's bend comes to the X home stop post's foot"
    tie = R.LOOP_LANE_Y + DC.CHAINS["10x10"]["h"] / 2 + R.TIE
    assert R.B.TRACK_Y - tie > 0 and R.CART["loop arm, sole"][3] == pytest.approx(tie), "the sole's envelope is not the tie round the chain"
    assert R.LA_SOLE_Z[0] - (L.FLOOR + DC.CHAINS["10x10"]["w"]) == pytest.approx(0.2)
    left = L.check()["mast_loop_run_left_mm"]["lift on its home switch"]
    assert left >= 1.5, "the mast loop is short with the lift on its home switch"      # and test_reach / verify() hold the bend off the end cap


def test_what_holds_the_ends_passes_its_checks():
    assert loop_arm.check()["sway_at_the_sole_mm"] < 1.0
    assert mast_loop_foot.check()["to_the_motor_mm"] >= R.GAP - 1e-6
    assert L.check()["length_mm"] == {"track": 600.0, "mast": 217.1}


def test_the_cables_that_ride_the_lift_meet_no_wall(wall):
    """T-0443: the riser in front of the mast loop's chain and the stretch over the tab, a bundle 7 mm along the wall, at every height from homing's
    farthest to the hard stop. Past the reach motor mount nothing of the lift had gone this near the end cap before."""
    import reach_motor_mount as RM
    x, y = R.ML_X[0] + 17.5, sum(R.CT_Y) / 2                                 # as lanes/elec/scripts/cable_runs.py RISER_X, IN_FRONT_Y
    b0, b1 = R.B_MIN, R.B_MAX + R.ML_OVER
    riser = B.box(R.X_HOME + x - 3.5, R.X_STOP + x + 3.5, y - 3.0, y + 3.0, b0 - 44.0, b1 - 1.0)
    over = B.box(R.X_HOME + R.S.MOUNT_X1, R.X_STOP + x, y - 3.0, y + 3.0, b0 + R.S.mount_top, b1 + 2.0)
    near = {}
    for tag, _, s in wall:
        for body in (riser, over):
            assert B._common(body, s) < 1e-3, f"the lift's cables meet {tag}"
            near[tag] = min(near.get(tag, 1e9), body.distance_to(s))
    assert min(near.values()) >= 1.0, sorted(near.items(), key=lambda kv: kv[1])[:3]
    chain = [R.solid(bx) for n, bx in R.CART.items() if n.startswith("mast umbilical")]
    assert min(B.box(x - 3.5, x + 3.5, y - 3.0, y + 3.0, b0 - 44.0, b1).distance_to(c) for c in chain) >= 0.5
    # the tab carries them: the tie goes round it, flush in front, where the bins' backs pass
    tab = RM.mount() & B.box(RM.TAB_TIE_X[0], RM.TAB_TIE_X[1], 190, 202, -20, 0)
    bb = tab.bounding_box()
    assert bb.min.Y - R.TIE >= R.CT_Y[0] and bb.max.Y + R.TIE <= R.CT_Y[1]


def test_something_in_the_cables_way_on_the_root_block_is_found():
    import beam_root as BR
    assert BR.cable_check()["cables_over_belt"] >= 1.5
    with pytest.raises(AssertionError, match="a screw stands in the way"):
        BR.cable_check(more={"a screw": BR.box(26.0, 28.0, 209.0, 211.0, 9.0, 12.0)})
