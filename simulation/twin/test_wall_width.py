"""The wall at two, three and four columns (ADR-0027, T-0163): numbering, the kept positions, MEASURE_WALL and the count,
a column joining or leaving between runs, and a reduced end-to-end run at each width.

The rest of this folder runs at the default wall (`Wall()`: three columns, numbered by column as ICD-01 section 2 does
since T-0177). This file is the reduced set at 2 and 4 columns, and the comparison with the row-by-row numbering the
MVP had before: the `"row"` option exists only for these tests, to show what numbering by column buys.
"""
import pytest

import catalog
import params as P
import twin as T
from controller import Controller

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
    twin = homed(n)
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
    twin = homed(n)
    twin.set_pocket_offset(12 * n, 0.1, 0.1)
    with pytest.raises(T.MotionError) as e:
        twin.set_pocket_offset(12 * n + 1, 0.1, 0.1)
    assert e.value.code == "E_UNKNOWN_POCKET"
    with pytest.raises(T.MotionError) as e:
        twin.goto_pocket(12 * n + 1)
    assert e.value.code == "E_UNKNOWN_POCKET"


@pytest.mark.parametrize("n", WIDTHS)
def test_the_station_is_the_same_place_at_every_width(n):
    assert homed(n).station_position == T.Twin(layout=P.ENCLOSED_LAYOUT).station_position == (0, 0, 1)


def test_the_open_wall_layout_is_the_same_five_places_at_two_columns():
    pockets = T.default_pockets(layout=P.OPEN_WALL_LAYOUT, wall=by_column(2))
    roles = {p.pocket_id: p.role for p in pockets if p.role != "storage"}
    assert roles == {1: "input", 2: "output", 3: "reject", 13: "scratch", 14: "scratch"}    # cols 3 and 4 are in column 1


# ---- counting the columns (ADR-0027 section 6) -------------------------------------------------------------------------

@pytest.mark.parametrize("n", WIDTHS)
def test_measure_wall_reads_the_striker_and_the_formula_counts_it(n):
    twin = homed(n)
    t = twin.measure_wall()
    assert t == pytest.approx(216 * n + 6 + P.RACK_BACKLASH_MM)                 # 438, 654, 870 plus the backlash
    assert P.columns_from_travel(t) == n
    assert (twin.x_mm, twin.y_mm, twin.at) == (0.0, 0.0, None)                  # back in the well
    assert twin.time_by["track"] > 0


@pytest.mark.parametrize("n", WIDTHS)
@pytest.mark.parametrize("sign", (-1, 1))
def test_the_count_holds_with_every_joint_at_the_seam_tolerance(n, sign):
    twin = homed(n)
    twin.seams_mm = [sign * P.SEAM_TOLERANCE_MM] * n
    assert P.columns_from_travel(twin.measure_wall()) == n


def test_what_per_joint_error_breaks_the_count_at_four_columns():
    """The value that would break it: every joint off the same way by (10 - backlash) / 4 = 2.44 mm. Five times the
    tolerance; the count is not what B-006 has to protect."""
    breaks = (P.WALL_REMAINDER_FAULT_MM - P.RACK_BACKLASH_MM) / 4
    twin = homed(4)
    twin.seams_mm = [breaks - 0.01] * 4
    assert P.columns_from_travel(twin.measure_wall()) == 4
    twin.seams_mm = [breaks + 0.01] * 4
    with pytest.raises(ValueError, match="whole number of columns"):
        P.columns_from_travel(twin.measure_wall())
    assert breaks > 5 * P.SEAM_TOLERANCE_MM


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
    assert twin.measure_wall() is None and twin.wall_travel_mm is None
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


# ---- a column joins or leaves between runs (ADR-0027 sections 3 and 6) ---------------------------------------------------

def filled(n: int, numbering: str = "column") -> T.Twin:
    twin = homed(n, numbering)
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
