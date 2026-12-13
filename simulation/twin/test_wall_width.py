"""The wall at two, three and four columns (ADR-0027, T-0163): numbering, the kept positions, MEASURE_WALL and the count,
a column joining or leaving between runs, and a reduced end-to-end run at each width.

The rest of this folder runs at the default wall (`Wall()`: three columns, numbered by column as ICD-01 section 2 does
since T-0177). This file is the reduced set at 2 and 4 columns, and the comparison with the row-by-row numbering the
MVP had before: the `"row"` option exists only for these tests, to show what numbering by column buys.
"""
from pathlib import Path

import pytest

import catalog
import movetime as M
import params as P
import twin as T
from controller import Controller

P_ROOT = Path(__file__).resolve().parents[2]
WIDTHS = (2, 3, 4)
KEPT_BY_COLUMN = (1, 7, 8, 9, 10, 11, 12)      # station bay, station, two scratch, three trays: ICD-01 section 3, all in column 0
KEPT_ALONG_THE_WALL = (1, 19, 20, 21, 28, 29, 30)   # the same positions as the MVP numbered them row by row before T-0177
STORAGE = {2: 17, 3: 29, 4: 41}                # ADR-0027 section 7


def by_column(n: int) -> P.Wall:
    return P.Wall(n, "column")


def homed(n: int, numbering: str = "column", **kw) -> T.Twin:
    twin = T.Twin(layout=P.ENCLOSED_LAYOUT, wall=P.Wall(n, numbering), **kw)
    twin.home()
    return twin


def counted(n: int, numbering: str = "column", **kw) -> T.Twin:
    """Homed and counted, as the service leaves it (ADR-0027 section 6): until MEASURE_WALL the firmware holds every move
    to the starter's two columns (T-0223, T-0245)."""
    twin = homed(n, numbering, **kw)
    twin.measure_wall()
    return twin


# ---- numbering ---------------------------------------------------------------------------------------------------------

def test_the_default_wall_is_the_mvp_numbered_as_icd01_says():
    assert P.Wall() == P.MVP_WALL == P.Wall(3, "column") and T.Twin().wall == P.MVP_WALL
    for n in WIDTHS:
        assert by_column(n).layout(P.ENCLOSED_LAYOUT) is P.ENCLOSED_LAYOUT    # nothing renumbered, at any width


@pytest.mark.parametrize("n", WIDTHS)
def test_numbering_by_column_is_adr0027s_formula(n):
    wall = by_column(n)
    every = T.default_pockets(layout=P.ENCLOSED_LAYOUT, with_station=True, wall=wall)
    assert [p.pocket_id for p in every] == list(range(1, 12 * n + 1))
    for p in every:
        k = p.col % 3
        assert p.pocket_id == 12 * p.column + 6 * p.level + 3 * p.row + k + 1
        assert wall.position(p.pocket_id) == (p.col, p.row, p.level)


@pytest.mark.parametrize("n", WIDTHS)
def test_numbering_by_row_is_the_old_along_the_wall_formula_at_any_width(n):
    wall, cols = P.Wall(n, "row"), 3 * n
    for p in T.default_pockets(layout=P.ENCLOSED_LAYOUT, with_station=True, wall=wall):
        assert p.pocket_id == p.level * (2 * cols) + p.row * cols + p.col + 1


def test_by_column_a_new_column_keeps_every_id_by_row_it_does_not():
    for small, big in ((2, 3), (3, 4)):
        for numbering, stable in (("column", True), ("row", False)):
            a, b = P.Wall(small, numbering), P.Wall(big, numbering)
            same = all(a.pocket_id(*a.position(i)) == b.pocket_id(*a.position(i)) for i in range(1, a.positions + 1))
            assert same is stable
    assert [by_column(4).pocket_id(*by_column(4).position(i)) for i in range(37, 49)] == list(range(37, 49))   # the new 12 at the end


@pytest.mark.parametrize("n", WIDTHS)
def test_the_kept_positions_are_in_column_0_where_the_adr_puts_them(n):
    wall = by_column(n)
    layout = wall.layout(P.ENCLOSED_LAYOUT)
    kept = sorted(set(layout.roles) | set(layout.station))
    assert kept == list(KEPT_BY_COLUMN)
    assert [wall.from_icd01(i) for i in KEPT_BY_COLUMN] == list(KEPT_BY_COLUMN)   # ICD-01's ids are this wall's own
    old = P.Wall(3, "row")
    old_layout = old.layout(P.ENCLOSED_LAYOUT)
    assert [old.from_icd01(i) for i in KEPT_BY_COLUMN] == list(KEPT_ALONG_THE_WALL)
    for before, here in zip(KEPT_ALONG_THE_WALL, KEPT_BY_COLUMN):
        assert wall.position(here) == old.position(before)                        # the same physical place as on the MVP before T-0177
        assert wall.position(here)[0] < 3                                         # column 0
        assert old_layout.roles.get(before) == layout.roles.get(here)             # and the same role
    assert layout.trays == (10, 11, 12) and layout.station == (7, 1)
    pockets = T.default_pockets(layout=P.ENCLOSED_LAYOUT, wall=wall)
    assert sum(p.role == "storage" for p in pockets) == STORAGE[n]
    assert all(p.column == 0 for p in pockets if p.role != "storage")


@pytest.mark.parametrize("n", WIDTHS)
def test_every_pocket_is_inside_the_axis_travel_and_the_last_ends_it(n):
    wall = by_column(n)
    twin = counted(n)
    assert max(p.xyz[0] for p in twin.pockets.values()) == wall.travel_x_mm == 1 + 216 * n     # 433, 649, 865
    assert wall.travel_x_mm == P.TRAVEL_X_MM + 216 * (n - 3)
    for pocket_id in twin.pockets:
        twin.goto_pocket(pocket_id)
        assert twin.at == pocket_id


def test_a_wall_outside_two_to_four_columns_is_refused():
    for bad in (1, 5):
        with pytest.raises(ValueError):
            P.Wall(bad)
    with pytest.raises(ValueError):
        P.Wall(3, "diagonal")
    with pytest.raises(ValueError):
        T.Twin(pockets=T.default_pockets(), columns=2)       # bare pockets carry their own numbering


@pytest.mark.parametrize("n", WIDTHS)
def test_set_pocket_offset_takes_every_position_of_this_wall_and_no_more(n):
    """Once counted, SET_POCKET_OFFSET takes this wall's ids and no more (machine.cfg's `wall_columns`). Before a count
    it takes every id of the largest wall a starter serves, 1 to 48, as machine.cfg does since T-0224 (T-0264)."""
    twin = homed(n)
    twin.set_pocket_offset(P.COLUMNS_MAX * 12, 0.1, 0.1)                 # uncounted: the largest wall's last id
    with pytest.raises(T.MotionError) as e:
        twin.set_pocket_offset(P.COLUMNS_MAX * 12 + 1, 0.1, 0.1)
    assert (e.value.code, e.value.detail) == ("E_UNKNOWN_POCKET", "")
    twin = counted(n)
    twin.set_pocket_offset(12 * n, 0.1, 0.1)
    with pytest.raises(T.MotionError) as e:
        twin.set_pocket_offset(12 * n + 1, 0.1, 0.1)
    assert (e.value.code, e.value.detail) == ("E_UNKNOWN_POCKET", "")
    with pytest.raises(T.MotionError) as e:
        twin.goto_pocket(12 * n + 1)
    assert e.value.code == "E_UNKNOWN_POCKET"
    assert e.value.detail == ("" if n == P.COLUMNS_MAX else "beyond the measured wall")   # machine.cfg's own texts


@pytest.mark.parametrize("n", WIDTHS)
def test_the_station_is_the_same_place_at_every_width(n):
    assert homed(n).station_position == T.Twin(layout=P.ENCLOSED_LAYOUT).station_position == (0, 0, 1)


def test_the_open_wall_layout_is_the_same_five_places_at_two_columns():
    pockets = T.default_pockets(layout=P.OPEN_WALL_LAYOUT, wall=by_column(2))
    roles = {p.pocket_id: p.role for p in pockets if p.role != "storage"}
    assert roles == {1: "input", 2: "output", 3: "reject", 13: "scratch", 14: "scratch"}    # cols 3 and 4 are in column 1


# ---- counting the columns (ADR-0027 section 6) -------------------------------------------------------------------------

BACKLASH = (P.RACK_BACKLASH_RANGE_MM[0], P.RACK_BACKLASH_MM, P.RACK_BACKLASH_RANGE_MM[1])   # 0.20, the drawn 0.45, 0.70


def test_the_backlash_is_adr0027_amendment_1s():
    adr = next((P_ROOT / "docs" / "decisions").glob("ADR-0027-*.md")).read_text()
    assert "backlash 0.20 to 0.70 mm around a drawn 0.45" in adr
    assert BACKLASH == (0.20, 0.45, 0.70)
    assert T.Twin(layout=P.ENCLOSED_LAYOUT).backlash_mm == P.RACK_BACKLASH_MM


@pytest.mark.parametrize("backlash", BACKLASH)
@pytest.mark.parametrize("n", WIDTHS)
def test_measure_wall_reads_the_striker_and_the_formula_counts_it(n, backlash):
    twin = homed(n)
    twin.backlash_mm = backlash
    t = twin.measure_wall()
    trip = 216 * n + 6 + backlash                                               # 438, 654, 870 plus the backlash
    assert trip - 1e-6 <= t < trip + 0.5 and (t * 2) == round(t * 2)                   # on the 0.5 mm step grid, at most one step past (T-0229)
    assert P.columns_from_travel(t) == n
    assert (twin.x_mm, twin.y_mm, twin.at) == (0.0, 0.0, None)                  # back in the well
    assert twin.time_by["track"] > 0


@pytest.mark.parametrize("backlash", BACKLASH)
@pytest.mark.parametrize("n", WIDTHS)
@pytest.mark.parametrize("sign", (-1, 1))
def test_the_count_holds_with_every_joint_at_the_seam_tolerance(n, sign, backlash):
    twin = homed(n)
    twin.backlash_mm = backlash
    twin.seams_mm = [sign * P.SEAM_TOLERANCE_MM] * n
    assert P.columns_from_travel(twin.measure_wall()) == n


@pytest.mark.parametrize("backlash, breaks_at", ((0.20, 2.45), (0.45, 2.3875), (0.70, 2.325)))
def test_what_per_joint_error_breaks_the_count_at_four_columns(backlash, breaks_at):
    """The value that would break it: every joint off the same way by (10 - backlash) / 4. At the drawn 0.45 mm that
    is 2.39 mm a joint (2.44 at the 0.25 assumed before T-0177), 2.45 at the least backlash and 2.33 at the most:
    five times the seam tolerance at every backlash in range; the count is not what B-006 has to protect. Joints off
    the other way break it later, at (10 + backlash) / 4."""
    breaks = (P.WALL_REMAINDER_FAULT_MM - backlash) / 4
    assert breaks == pytest.approx(breaks_at)
    twin = homed(4)
    twin.backlash_mm = backlash
    twin.seams_mm = [breaks - 0.01] * 4
    assert P.columns_from_travel(twin.measure_wall()) == 4
    twin.seams_mm = [breaks + 0.01] * 4
    with pytest.raises(T.MotionError, match="no trip") as e:      # past the last window: the firmware's words (T-0169, T-0229)
        twin.measure_wall()
    assert e.value.code == "E_WALL_COUNT" and twin.wall_travel_mm is None and twin.x_mm == 0.0
    assert breaks > 5 * P.SEAM_TOLERANCE_MM
    twin.seams_mm = [-(P.WALL_REMAINDER_FAULT_MM + backlash) / 4 + 0.01] * 4
    assert P.columns_from_travel(twin.measure_wall()) == 4


def test_the_formula_at_its_edges():
    t2 = 438.0
    assert [P.columns_from_travel(t2 + 216 * k) for k in range(3)] == [2, 3, 4]
    for k in range(3):
        assert P.columns_from_travel(t2 + 216 * k + 9.99) == P.columns_from_travel(t2 + 216 * k - 9.99) == k + 2
        for off in (10.01, -10.01):
            with pytest.raises(ValueError):
                P.columns_from_travel(t2 + 216 * k + off)
    for t in (t2 - 216, t2 + 216 * 3, None):                       # one column, five columns, no trip
        with pytest.raises(ValueError):
            P.columns_from_travel(t)


def test_no_cap_no_trip():
    twin = homed(3)
    twin.wall_closed = False
    with pytest.raises(T.MotionError, match="no trip") as e:
        twin.measure_wall()
    assert e.value.code == "E_WALL_COUNT" and twin.wall_travel_mm is None
    assert twin.time_by["track"] > T.M.move_s(dx=870, feed=T.M.LIMITS.homing_speed_x)    # it ran the whole search


def test_measure_wall_is_refused_as_travel_is():
    twin = T.Twin(layout=P.ENCLOSED_LAYOUT, wall=by_column(2))
    with pytest.raises(T.MotionError) as e:
        twin.measure_wall()
    assert e.value.code == "E_NOT_HOMED"
    twin.home()
    twin.grip()
    with pytest.raises(T.MotionError) as e:
        twin.measure_wall()
    assert e.value.code == "E_CARD_HELD"


# ---- which rack a pocket is placed from, and what a joint's error does to it (ADR-0027 Amendment 1; T-0177) -------------

def exact(n: int) -> T.Twin:
    """A homed wall of `n` columns that puts the cup exactly where it is told, so `xy_error_mm` is the joints' doing."""
    return counted(n, params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0, place_error_mm=0.0))


@pytest.mark.parametrize("n", WIDTHS)
def test_each_columns_third_pocket_is_placed_from_the_next_rack(n):
    """The pinion is 85.85 mm to the right of the cup (ICD-01 section 6), so with the cup over a column's third pocket
    it is already on the next base's rack, and over the last column's third pocket on the cap's stub."""
    adr = " ".join(next((P_ROOT / "docs" / "decisions").glob("ADR-0027-*.md")).read_text().split())
    assert "The third pocket of every bin column is therefore placed from the **next** base's rack" in adr
    icd = (P_ROOT / "docs" / "interfaces" / "ICD-01-mechanical.md").read_text()
    assert f"Axis X +{P.PINION_AHEAD_MM}" in icd
    wall = by_column(n)
    assert P.rack_under_pinion(0.0) == 0                                        # at the well: the first base's rack
    for p in T.default_pockets(layout=P.ENCLOSED_LAYOUT, with_station=True, wall=wall):
        assert P.rack_under_pinion(p.xyz[0]) == p.column + (p.col % 3 == 2), p.pocket_id
        for off in (-P.MAX_POCKET_OFFSET_MM, P.MAX_POCKET_OFFSET_MM):           # no stored offset changes the rack
            assert P.rack_under_pinion(p.xyz[0] + off) == P.rack_under_pinion(p.xyz[0])
    assert P.rack_under_pinion(wall.striker_travel_mm) == n                     # at the striker: the cap's stub


@pytest.mark.parametrize("n", WIDTHS)
def test_a_joints_error_moves_the_x_of_the_pockets_placed_from_the_racks_beyond_it(n):
    """Acceptance criterion 3. Joint j (column j's right-hand one; the last is the cap's) 0.3 mm long: the cup stops
    0.3 mm short in X over every pocket reached with the pinion past it, which starts at column j's own third pocket,
    and nowhere before. Y is untouched."""
    for j in range(n):
        twin = exact(n)
        twin.seams_mm[j] = 0.3
        moved = set()
        for pid, p in twin.pockets.items():
            twin.goto_pocket(pid)
            beyond = p.column + (p.col % 3 == 2) > j
            assert twin.xy_error_mm == pytest.approx((-0.3 if beyond else 0.0, 0.0)), (j, pid)
            if beyond:
                moved.add(p.col)
        assert moved == set(range(3 * j + 2, 3 * n))                            # from that column's third pocket column on
    twin = exact(n)
    twin.seams_mm = [0.1 * (j + 1) for j in range(n)]                           # joints add up along the wall
    last = twin.wall.pocket_id(3 * n - 1, 0, 0)
    twin.goto_pocket(last)
    assert twin.xy_error_mm[0] == pytest.approx(-sum(twin.seams_mm)) and twin.seam_shift_mm(twin.x_mm) == pytest.approx(sum(twin.seams_mm))
    twin.goto_pocket(2)                                                         # column 0's second pocket: before every joint
    assert twin.xy_error_mm == pytest.approx((0.0, 0.0))
    assert P.columns_from_travel(twin.measure_wall()) == n                      # and the same sum is what MEASURE_WALL reads
    trip = twin.wall.striker_travel_mm + sum(twin.seams_mm) + twin.backlash_mm
    assert trip - 1e-6 <= twin.wall_travel_mm < trip + M.WALL_SEARCH.step                  # the first step at or past the trip (T-0229)


def test_a_stored_offset_takes_a_joints_error_out_and_a_cal_touch_sees_it():
    """What recalibrating "that pocket column too" (ADR-0027 Amendment 1) does: the joint's error is one more thing in
    the pocket's stored offset. CAL_TOUCH, which ignores the stored offset, finds the lead-in 0.3 mm further on."""
    twin = exact(3)
    twin.seams_mm[0] = 0.3
    third, second = 3, 2                                                        # column 0, bottom rear: k = 2 and k = 1
    twin.set_pocket_offset(third, 0.3, 0.0)
    twin.goto_pocket(third)
    assert twin.xy_error_mm == pytest.approx((0.0, 0.0))
    slope = 27.2 + 0.5                                                          # on the right-hand lead-in of a drawn pocket
    clean = exact(3)
    assert twin.cal_touch(third, slope + 0.3, 0.0) == pytest.approx(clean.cal_touch(third, slope, 0.0))
    assert twin.cal_touch(third, slope, 0.0) < clean.cal_touch(third, slope, 0.0)   # 0.3 mm short: lower on the slope
    # The joint is crossed inside the second pocket: the pinion reaches the next rack 22.15 mm right of that pocket's
    # centre (216 - 108 - 85.85), so its left-hand wall is touched from its own rack and its right-hand wall from the
    # next. A centre taken as the midpoint of the two walls is out by half the joint's error
    x2 = twin.pockets[second].xyz[0]
    assert (P.rack_under_pinion(x2 + 22.1), P.rack_under_pinion(x2 + 22.2)) == (0, 1)
    assert twin.cal_touch(second, -slope, 0.0) == pytest.approx(clean.cal_touch(second, -slope, 0.0))
    assert twin.cal_touch(second, slope + 0.3, 0.0) == pytest.approx(clean.cal_touch(second, slope, 0.0))


def test_a_joint_error_past_the_lead_in_jams_the_third_pocket_and_not_the_second():
    """What breaks: a joint out by more than the lead-in (2.5 mm) with nothing recalibrated. Five times the tolerance."""
    twin = exact(3)
    twin.seams_mm[0] = P.LEAD_IN_WIDTH_MM + 0.1
    twin.load(14, ["a", "b"])
    for dst, jams in ((2, False), (3, True)):
        twin.goto_pocket(14); twin.touch(); twin.grip(); twin.lift()
        twin.goto_pocket(dst); twin.touch(); twin.release(); twin.lift()
        assert bool(twin.pockets[dst].lodged) is jams and (twin.events[-1][0] == "jam") is jams
    assert P.LEAD_IN_WIDTH_MM > 5 * P.SEAM_TOLERANCE_MM


def test_adding_a_column_leaves_the_old_cap_joint_under_the_old_last_columns_third_pocket():
    """Why the ADR recalibrates from the old last column's third pocket column on: that pocket was placed from the cap's
    stub and is now placed from the new base's rack, across a joint that was just re-made."""
    twin = exact(2)
    twin.park()
    twin.add_column()
    twin.home(); twin.measure_wall()
    twin.seams_mm[1] = 0.3                                                      # the re-made joint: old last column to the new base
    for pid, p in twin.pockets.items():
        twin.goto_pocket(pid)
        assert (twin.xy_error_mm[0] != 0.0) is (p.col >= 5), pid                # pocket column 5 (column 1's third) and the new column


# ---- a column joins or leaves between runs (ADR-0027 sections 3 and 6) ---------------------------------------------------

def filled(n: int, numbering: str = "column") -> T.Twin:
    twin = counted(n, numbering)
    for p in twin.pockets.values():
        if p.role == "storage":
            twin.load(p.pocket_id, [f"{p.col}-{p.row}-{p.level}-{i}" for i in range(2)])
    return twin


def physical(twin) -> dict:
    """Printings by physical place (pocket column, row, level): what a person sees in the bins."""
    return {(p.col, p.row, p.level): [c.printing for c in p.stack] for p in twin.pockets.values() if p.stack}


def test_adding_a_column_by_column_keeps_every_id_offset_and_card():
    twin = filled(2)
    twin.set_pocket_offset(14, 0.4, -0.2)
    before, ids, count = twin.printings(), set(twin.pockets), twin.count()
    twin.park()
    twin.add_column()
    assert twin.wall == by_column(3) and set(twin.pockets) == ids | set(range(25, 37))
    assert twin.printings() == before and twin.count() == count                 # nothing moved, nothing renumbered
    assert all(twin.pockets[i].role == "storage" and not twin.pockets[i].stack for i in range(25, 37))
    assert twin.offsets == {14: (0.4, -0.2)} and twin.pockets[14].column == 1
    assert not twin.homed                                                       # the cover loop opened
    with pytest.raises(T.MotionError):
        twin.goto_pocket(30)
    twin.home()
    assert P.columns_from_travel(twin.measure_wall()) == 3
    twin.goto_pocket(36)


def test_adding_a_column_by_row_renumbers_the_wall_and_strands_the_offsets():
    """Why ADR-0027 numbers by column: the cards stay in their bins but most ids move, and the firmware's offsets,
    saved by id, now belong to other pockets."""
    twin = filled(2, "row")
    where = physical(twin)
    twin.set_pocket_offset(14, 0.4, -0.2)                   # row numbering at 2 columns: level 0, row 1, col 1
    twin.park()
    twin.add_column()
    assert physical(twin) == where                          # the same cards in the same bins
    assert twin.wall.position(14) != P.Wall(2, "row").position(14)
    assert twin.offsets == {14: (0.4, -0.2)}                # still saved under 14, which is now another pocket
    assert sorted(twin.trays) == [28, 29, 30]                # the trays renumbered with the rest: 19 to 21 at two columns


def test_a_middle_column_comes_off_and_goes_back_on_at_the_end():
    twin = filled(4)
    col2 = {k: v for k, v in physical(twin).items() if 6 <= k[0] < 9}
    col3 = {(c - 3, r, l): v for (c, r, l), v in physical(twin).items() if c >= 9}
    total = twin.count()
    twin.park()
    out = twin.remove_column(2)
    assert twin.wall == by_column(3) and len(twin.pockets) == 36 - 2
    assert {k: v for k, v in physical(twin).items() if k[0] >= 6} == col3        # column 3 pushed up into column 2's place
    assert twin.count() + sum(len(s) for s in out["stacks"].values()) == total   # the rest went with the column, not lost
    assert out in twin.detached and not twin.lost
    twin.add_column(out)                                                         # back on, at the right-hand end
    assert twin.wall == by_column(4) and not twin.detached and twin.count() == total
    assert {(c - 3, r, l): v for (c, r, l), v in physical(twin).items() if c >= 9} == col2
    twin.home()
    assert P.columns_from_travel(twin.measure_wall()) == 4


def test_the_starter_does_not_come_off_and_the_wall_stays_two_to_four():
    twin = homed(2)
    twin.park()
    for column in (0, 1, None):
        with pytest.raises(ValueError):
            twin.remove_column(column)
    twin = homed(4)
    twin.park()
    with pytest.raises(ValueError):
        twin.add_column()


def test_a_column_changes_only_with_the_retriever_parked_and_empty():
    twin = filled(3)
    twin.goto_pocket(25)
    with pytest.raises(ValueError, match="park"):
        twin.add_column()
    twin.park()
    twin.add_column()
    assert twin.wall.columns == 4


def test_a_column_with_a_card_lodged_in_a_mouth_does_not_come_off():
    twin = filled(3)
    twin.pockets[25].lodged.append(T.Card(999, "stuck"))
    twin.park()
    with pytest.raises(ValueError, match="lodged"):
        twin.remove_column(2)
    assert twin.wall.columns == 3 and not twin.detached


# ---- the reduced end-to-end run at each width -----------------------------------------------------------------------------

@pytest.mark.parametrize("numbering", ("row", "column"))
@pytest.mark.parametrize("n", WIDTHS)
def test_file_and_retrieve_at_every_width(n, numbering):
    """The reference controller files six cards through the station onto the far end of the wall and the near end, then
    digs one out from under the others: the catalog and the machine agree all the way, at every width."""
    twin = T.Twin(layout=P.ENCLOSED_LAYOUT, wall=P.Wall(n, numbering), params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0))
    c = Controller(twin)
    storage = sorted((p for p in twin.pockets.values() if p.role == "storage"), key=lambda p: (p.col, p.level, p.row))
    near, far = storage[0].pocket_id, storage[-1].pocket_id
    assert twin.pockets[far].column == n - 1
    twin.load(c.input, [f"card-{i}" for i in range(6)])
    ids = [c.intake(far if i % 2 else near) for i in range(6)]
    assert catalog.diff(twin, c.db) == {} and len(twin.pockets[far].stack) == 3
    moves = c.retrieve(ids[1])                       # the bottom card of the far pocket
    assert moves == 5 and catalog.diff(twin, c.db) == {}
    assert twin.pockets[c.output].stack[-1].printing == "card-4"   # intake takes the top of the input pile first
    assert twin.count() == 6


# ---- one-sided arrival on the rack (ADR-0027 Amendment 1; T-0224) ---------------------------------------------------

def _storage_ids(twin: T.Twin) -> list[int]:
    return sorted(p.pocket_id for p in twin.pockets.values() if p.role == "storage")


@pytest.mark.parametrize("backlash", BACKLASH)
@pytest.mark.parametrize("n", WIDTHS)
def test_backlash_acts_only_on_what_one_sided_arrival_leaves(n, backlash):
    """Every storage pocket reached from every other, at each width and across the backlash's range: with the
    firmware's one-sided arrival (`arrive_over` 1 mm) the cart's last track move into a pocket is to the right, the
    side every calibration and MEASURE_WALL meet the rack from, so the backlash leaves nothing at any pocket. With
    `arrive_over_mm` 0 (the paths of before T-0224) every pocket reached from its right is off by the whole backlash,
    to the right, and those from its left by nothing: placing along the wall would carry it (ADR-0027 Amendment 1:
    0.94 mm against the ±0.75 mm budget without one-sided arrival, 0.24 with it)."""
    for over, worst in ((None, 0.0), (0.0, backlash)):
        twin = exact(n)
        twin.backlash_mm = backlash
        if over is not None:
            twin.arrive_over_mm = over
        seen = set()
        ids = _storage_ids(twin)
        for a in ids:
            for b in ids:
                if a == b:
                    continue
                twin.goto_pocket(a)
                xa, a_level, lag = twin.x_mm, twin.level, twin.xy_error_mm[0] + twin.seam_shift_mm(twin.x_mm)
                twin.goto_pocket(b)
                err = twin.xy_error_mm[0] + twin.seam_shift_mm(twin.x_mm)      # the joints' share is not the backlash's
                moves = [(u[0], v[0]) for u, v in zip(twin.path, twin.path[1:]) if v[0] != u[0]]
                if moves:                                                      # the track moved: its last move's side
                    lag = worst if moves[-1][1] < moves[-1][0] else 0.0        # decides; otherwise the cart keeps its lag
                    assert (moves[-1][1] < moves[-1][0]) is (over == 0.0 and moves[-1][1] < xa and twin.level == a_level)
                assert err == pytest.approx(lag, abs=1e-9), (over, a, b, err)
                seen.add(round(err, 9))
        assert seen == ({0.0} if over is None else {0.0, round(backlash, 9)})


def test_the_twin_arrives_as_the_firmware_does():
    """The twin's head keeps `arrive_over` from machine.cfg (through movetime), and a pocket left of the cart is
    reached by passing it 1 mm and coming back: its last track move is to the right, on the twin's clock too."""
    twin = exact(3)
    assert twin.arrive_over_mm == T.M.LIMITS.arrive_over == 1.0
    twin.goto_pocket(15)                                 # x 433
    twin.goto_pocket(3)                                  # x 217, same level and row
    xs = [p[0] for p in twin.path]
    assert xs == [433.0, 216.0, 217.0] and twin.x_dir == 1
    assert T.M.travel_s((433.0, 10.0, 1), (217.0, 10.0, 1)) > T.M.travel_s((433.0, 10.0, 1), (217.0, 10.0, 1), over=0.0)
