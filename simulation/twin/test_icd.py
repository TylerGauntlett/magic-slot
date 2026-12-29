"""The twin against the interface documents, read from their own text so neither side can drift (T-0063).

ICD-01 section 2 to 4 (grid, numbering, reserved positions, travel) and ICD-03 sections 1 and 3 (command and
error names), and ICD-03 section 6 (b)'s calibration figures (T-0293; those also against the service's job), and ICD-06 section 1's card position (T-0335). When one of these fails, either the twin or the ICD changed without the other: fix the one that is
wrong, in its owner's lane (`mech` owns ICD-01, `fw` owns ICD-03, `vision` owns ICD-06, `sim` owns the twin).
"""
import inspect
import math
import re
import sys
from pathlib import Path

import pytest

import as_built
import calibrate as C
import movetime as M
import params as P
import twin as T

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "software" / "service"), str(ROOT / "lanes" / "fw")]
import calibration as S  # noqa: E402  software/service/calibration.py: the job the machine runs
import calibration_sim  # noqa: E402  lanes/fw/calibration_sim.py: runs either job on built walls

DOCS = ROOT / "docs" / "interfaces"
ICD01 = (DOCS / "ICD-01-mechanical.md").read_text()
ICD03 = (DOCS / "ICD-03-motion.md").read_text()
ICD06 = (DOCS / "ICD-06-vision.md").read_text()
NUM = r"(\d+(?:\.\d+)?)"


def section(text: str, heading: str) -> str:
    """The text of one `### n. Title` section."""
    match = re.search(rf"^### {re.escape(heading)}.*?\n(.*?)(?=^### |^## |\Z)", text, re.S | re.M)
    assert match, f"no section {heading!r}"
    return match.group(1)


def row(text: str, label: str) -> list[str]:
    """Cells of the table row whose first cell starts with `label`."""
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0].startswith(label):
            return cells
    raise AssertionError(f"no table row {label!r}")


def first_number(cell: str) -> float:
    return float(re.search(NUM, cell.replace("**", "")).group(1))


GRID, RESERVED, TRAVEL = section(ICD01, "2. Pocket grid"), section(ICD01, "3. Reserved positions"), section(ICD01, "4. Axis travel")
ENCLOSED = T.default_pockets(layout=P.ENCLOSED_LAYOUT)


# ---- ICD-01 -------------------------------------------------------------------------------------------

@pytest.mark.parametrize("label, value", [
    ("Column pitch (X)", P.PITCH_X_MM),
    ("Row pitch (Y)", P.PITCH_Y_MM),
    ("Level pitch (Z)", P.PITCH_Z_MM),
    ("Pocket floor above the bin's underside", P.POCKET_FLOOR_MM),
    ("Pocket wall top above the bin's underside", P.POCKET_WALL_TOP_MM),
    ("Pocket capacity", P.POCKET_CAPACITY),
])
def test_grid_values_equal_icd01_section_2(label, value):
    assert first_number(row(GRID, label)[1]) == value


def test_card_thickness_is_icd01s_to_three_places():
    assert round(first_number(row(GRID, "Card thickness")[1]), 3) == P.CARD_THICKNESS_MM    # 0.3048 in the ICD, 0.305 here


def test_tray_floor_equals_icd01_section_2():
    tray = next(p for p in ENCLOSED if p.tray)
    assert first_number(row(GRID, "Tray pocket floor")[1]) == tray.floor_mm


def test_numbering_is_icd01s_formula():
    assert "pocket_id = 12 × column + 6 × level + 3 × row + k + 1" in GRID
    assert GRID.count("pocket_id =") == 1                # one formula: the along-the-wall one went with T-0177
    every = T.default_pockets(layout=P.ENCLOSED_LAYOUT, with_station=True)
    assert len(every) == 36
    for p in every:
        column, k = divmod(p.col, P.POCKET_COLS_PER_BLOCK)
        assert p.pocket_id == 12 * column + 6 * p.level + 3 * p.row + k + 1


def linear(cell: str) -> tuple[float, float]:
    """`36 + 72 × col` -> (36, 72); `145.5 − 97 × row` -> (145.5, -97); `100 × level + 3` -> (3, 100)."""
    cell = cell.replace("−", "-")
    slope = re.search(rf"([+-]?)\s*{NUM} × (?:col|row|level)", cell)
    rest = cell.replace(slope.group(0), "")
    offset = re.search(rf"([+-]?)\s*{NUM}", rest)
    sign = lambda g: -1.0 if g == "-" else 1.0
    return sign(offset.group(1)) * float(offset.group(2)), sign(slope.group(1)) * float(slope.group(2))


def test_pocket_centres_equal_icd01_in_both_frames():
    centres = GRID[GRID.index("Pocket centre, nominal"):]
    x, y, z = row(centres, "X"), row(centres, "Y"), row(centres, "Z of the pocket floor")
    for p in ENCLOSED:
        if p.tray:
            continue                                   # tray floor: test_tray_floor_equals_icd01_section_2
        for cells, i, n in ((x, 0, p.col), (y, 1, p.row)):
            (b0, b1), (m0, m1) = linear(cells[1]), linear(cells[2])
            assert p.bin_xyz[i] == pytest.approx(b0 + b1 * n)
            assert p.xyz[i] == pytest.approx(m0 + m1 * n)
        z0, z1 = linear(z[1])
        assert p.bin_xyz[2] == pytest.approx(z0 + z1 * p.level)


def test_row_0_is_the_rear_row():
    rear, front = (next(p for p in ENCLOSED if p.row == r) for r in (0, 1))
    assert rear.bin_xyz[1] == P.REAR_ROW_Y_BIN_MM > front.bin_xyz[1] == P.FRONT_ROW_Y_BIN_MM    # bin Y grows to the back
    assert rear.xyz[1] < front.xyz[1]                                                          # reach grows to the front


def test_reserved_positions_equal_icd01_section_3():
    ids = lambda label: [int(n) for n in re.findall(r"\b(\d+)\b", row(RESERVED, label)[1].split("(")[0])]
    layout = P.ENCLOSED_LAYOUT
    by_role = lambda r: sorted(k for k, v in layout.roles.items() if v == r)
    assert ids("Feed, retrieved, reject trays") == by_role("input") + by_role("output") + by_role("reject") == list(layout.trays)
    assert ids("Scratch") == by_role("scratch")
    assert ids("Photo station") == list(layout.station)
    assert ids("Storage")[0] == sum(p.role == "storage" for p in ENCLOSED) == 29
    assert not set(layout.station) & {p.pocket_id for p in ENCLOSED}          # station positions are not pockets


def test_axis_travel_equals_icd01_section_4():
    assert first_number(row(TRAVEL, "X track")[1]) == P.TRAVEL_X_MM
    assert first_number(row(TRAVEL, "Y reach")[1]) == P.TRAVEL_Y_MM
    assert first_number(row(TRAVEL, "Z lift")[1]) == P.TRAVEL_Z_MM
    assert max(p.xyz[0] for p in ENCLOSED) == P.TRAVEL_X_MM                   # the last column is the end of the track
    assert -P.WELL_X_MM == P.WELL_TO_FIRST_COLUMN_MM                          # the demo's well and the motion frame agree


# ---- ICD-06 -------------------------------------------------------------------------------------------

def test_how_far_off_a_card_is_still_in_view_is_icd06s():
    """T-0335: the twin's camera reads nothing past the limits of ICD-06 section 1's row "Card position"."""
    where = row(section(ICD06, "1. Capture geometry"), "Card position")[1]
    found = re.search(rf"in view up to {NUM} mm off centre across and {NUM} mm along", where)
    assert found, "ICD-06 section 1 no longer says how far off centre the whole card is in view"
    assert tuple(map(float, found.groups())) == P.STATION_CARD_IN_VIEW_MM


# ---- ICD-03 -------------------------------------------------------------------------------------------

def names(text: str) -> list[str]:
    return re.findall(r"^\| `([A-Z_0-9]+)` \|", text, re.M)


ERRORS, STARTING = section(ICD03, "3. Errors"), section(ICD03, "5. Starting values")


# CAL_TOUCH and SET_LEVEL_OFFSET came into ICD-03 section 1 with T-0128 and into the twin with T-0131. Nothing awaits
# the twin now; a command ICD-03 gains before the twin does goes in here, with the task that adds it.
AWAITING_TWIN: set[str] = set()


def test_the_twin_has_every_icd03_command_and_names_its_extras():
    icd = {n.lower() for n in names(section(ICD03, "1. Commands"))}
    assert len(icd) >= 13
    assert AWAITING_TWIN <= icd, "a command awaiting the twin left ICD-03: take it off AWAITING_TWIN"
    lacks = icd - set(T.COMMANDS) - AWAITING_TWIN
    assert not lacks, f"ICD-03 commands the twin lacks: {sorted(lacks)}"
    assert not AWAITING_TWIN & set(T.COMMANDS), "the twin has a command listed as awaiting it: take it off AWAITING_TWIN"
    assert set(T.COMMANDS) - icd <= set(T.PROPOSED_COMMANDS), "a twin command is neither in ICD-03 nor listed as proposed"
    assert not set(T.PROPOSED_COMMANDS) & icd, "a proposed command is in ICD-03 now: take it off PROPOSED_COMMANDS"
    for name in T.COMMANDS:
        assert callable(getattr(T.Twin, name))


def test_the_twin_has_the_calibration_commands():
    assert {"cal_touch", "set_level_offset"} <= set(T.COMMANDS)


# ICD-03 writes a parameter as `NAME=<...>`; the twin's argument for it. `POCKET` is a pocket_id (section 1's preamble).
ARGUMENT = {"POCKET": "pocket_id", "SAMPLES": "samples", "EXPECT": "expect", "ON": "on", "DX": "dx", "DY": "dy",
            "LEVEL": "level", "DZ": "dz"}


def icd03_parameters() -> dict[str, set[str]]:
    """Section 1's table: command (lower case) -> the parameter names its Parameters cell gives, read from the text."""
    out = {}
    for line in section(ICD03, "1. Commands").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) > 2 and (m := re.fullmatch(r"`([A-Z_0-9]+)`", cells[0])):
            out[m.group(1).lower()] = set(re.findall(r"\b([A-Z]+)=<", cells[1]))
    return out


def test_the_twin_takes_every_parameter_icd03_section_1_gives_each_command():
    """T-0140: the names alone let `TOUCH EXPECT=` (T-0109) go missing from the twin with CI green."""
    params = icd03_parameters()
    assert params["touch"] == {"SAMPLES", "EXPECT"} and params["set_pocket_offset"] == {"POCKET", "DX", "DY"}
    missing = []
    for command, names_ in params.items():
        if command not in T.COMMANDS:
            continue                                      # a missing command is the test above
        takes = set(inspect.signature(getattr(T.Twin, command)).parameters) - {"self"}
        unknown = names_ - set(ARGUMENT)
        assert not unknown, f"ICD-03 gives {command.upper()} a parameter this test cannot map: {sorted(unknown)}; add it to ARGUMENT"
        missing += [f"{command.upper()} {n}=" for n in sorted(names_) if ARGUMENT[n] not in takes]
        extra = takes - {ARGUMENT[n] for n in names_}
        assert not extra, f"the twin's {command} takes {sorted(extra)}, which ICD-03 section 1 does not give it"
    assert not missing, f"ICD-03 section 1 parameters the twin lacks: {missing}"


def test_the_touch_bounds_are_icd03s_and_machine_cfgs():
    """The three TOUCH bounds the twin uses are read from machine.cfg (movetime.LIMITS); held equal to section 5."""
    over = row(STARTING, "`TOUCH` bound below a level's empty floor")[1]
    assert first_number(over) == M.LIMITS.touch_over
    fast, back = (float(v) for v in re.findall(NUM, row(STARTING, "`TOUCH` from travel height")[1])[:2])
    assert (fast, back) == (M.LIMITS.touch_fast, M.LIMITS.touch_back)
    below = first_number(row(STARTING, "`TOUCH EXPECT=`")[1])
    assert below == M.LIMITS.touch_below
    commands = section(ICD03, "1. Commands")
    assert f"more than {M.LIMITS.touch_over:.1f} mm `[assumed]` below this level's empty storage floor" in commands
    assert f"at {M.LIMITS.touch_fast:g} mm/s `[assumed]` with the switch live" in commands
    assert f"at most {M.LIMITS.touch_below:.1f} mm `[assumed]` below `EXPECT`" in commands


def test_the_trip_height_is_read_where_icd03_section_2_says():
    reads = section(ICD03, "2. What the service reads")
    assert "variable `touch_z` after `TOUCH`" in reads
    assert T.Twin.touch_z.__doc__ and "`touch_z`" in T.Twin.touch_z.__doc__


def test_the_twin_raises_exactly_the_icd03_error_names():
    """Both directions (T-0104): every `E_` name the twin raises is in section 3 (a), and every name there is raised."""
    icd = set(names(ERRORS))
    raised = set(re.findall(r'MotionError\("(E_[A-Z_]+)"', Path(T.__file__).read_text()))
    assert raised - icd == set(), f"raised by the twin, not in ICD-03 section 3: {sorted(raised - icd)}"
    assert icd - raised == set(T.FIRMWARE_ONLY_ERRORS), f"in ICD-03 section 3, never raised by the twin: {sorted(icd - raised)}"
    assert not raised & set(T.FIRMWARE_ONLY_ERRORS), "the twin raises a name listed as firmware-only: take it off the list"
    assert all(len(why) > 40 for why in T.FIRMWARE_ONLY_ERRORS.values()), "each firmware-only name needs its reason"


def test_the_twins_klipper_messages_are_in_icd03_section_3b():
    """Klipper's own errors carry no `E_` name; the service searches their text, so the twin's must be the ICD's."""
    first_cells = re.findall(r"^\| (`[^|]+)\|", ERRORS, re.M)          # T-0100: every message a row names, not only its first
    quoted = [q for cell in first_cells for q in re.findall(r"`([^`]+)`", cell) if q not in ("HOME", "TOUCH")]
    for message in T.KLIPPER_MESSAGES:
        assert any(all(part.strip() in message for part in q.split("…")) for q in quoted), f"not in ICD-03 section 3 b: {message!r}"
        assert not message.startswith("E_")


def test_the_z_frame_is_icd03s():
    """Sign convention and limits of section 5: zero at the lift's home switch, every working height negative."""
    limits = row(STARTING, "Z `position_max`")[1]                            # "0, −144.3 = −(1.0 trip + 141.3 + 2.0 overtravel)"
    assert first_number(limits) == 0
    assert -float(re.findall(r"−(\d+(?:\.\d+)?)", limits)[0]) == P.Z_MIN_MM
    assert f"({P.Z_TRIP_MM} trip + {P.TRAVEL_Z_MM} + {P.Z_OVERTRAVEL_MM} overtravel)" in limits
    tops = [float(v) for v in re.findall(r"−(\d+(?:\.\d+)?)", row(STARTING, "Travel heights")[1])]
    assert [-v for v in tops] == [P.travel_z(P.BLOCKS_HIGH - 1), P.travel_z(0)] == [-1.0, -101.0]
    lowest = -first_number(row(STARTING, "Lowest touch")[1])
    bottom = next(p for p in ENCLOSED if p.level == 0 and not p.tray)
    assert bottom.xyz[2] == pytest.approx(lowest) == P.Z_MIN_MM + P.Z_OVERTRAVEL_MM
    assert "heights are **negative**" in section(ICD03, "2. What the service reads")


def test_the_command_numbers_are_icd03s():
    commands = section(ICD03, "1. Commands")
    assert f"SAMPLES=<1..{P.TOUCH_SAMPLES_MAX}>" in commands
    assert f"rises {P.TOUCH_BACKOFF_MM:g} mm" in commands
    assert f"more than {P.SAMPLES_TOLERANCE_MM:g} mm after one retry" in commands and P.SAMPLES_RETRIES == 1
    assert f"At most ±{P.MAX_POCKET_OFFSET_MM:.1f} mm" in commands
    assert f"`DZ` within {P.LEVEL_DZ_MIN_MM:.1f} to +{P.LEVEL_DZ_MAX_MM:.1f} mm".replace("-", "−") in commands      # T-0131
    assert f"`DX` within ±{P.PITCH_X_MM / 2:g}, `DY` within ±{P.PITCH_Y_MM / 2:g} (half a pitch)" in commands
    assert f"After {P.IDLE_TIMEOUT_S:g} s with no command" in section(ICD03, "4. Rules the firmware keeps")


# ---- ICD-03 section 6 (b): the calibration's figures (T-0293) ----------------------------------------------------
# Review of T-0260 changed six figures in the section's prose, and two constants in the code, with CI green. Each test
# below finds the sentence by its words, reads the number out of it, and holds it to the constant or, where the code
# has no name for it (the eight touches, the walls never sent, the refusal), to what the job does.

CAL = " ".join(section(ICD03, "6. Calibration").replace("−", "-").replace("**", "").split())     # one line: no wraps, no bold
CAL_B = CAL[CAL.index("#### (b)"):CAL.index("#### (c)")]
COUNT = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "eight": 8, "twice": 2}
JOBS = pytest.mark.parametrize("job", [C.Job, S.Job], ids=["twin", "service"])


def said(pattern: str, times: int = 1) -> list[float]:
    """The numbers in section 6 (b)'s sentence `pattern` (`#`: a number; `@`: a count in words). It must stand there
    exactly `times` times and say the same each time: a reworded sentence fails here, so the test is moved with it."""
    regex = re.escape(pattern).replace(r"\ ", " ").replace(r"\#", r"(-?\d+(?:\.\d+)?)").replace("@", r"(\w+)")
    found = [m if isinstance(m, tuple) else (m,) for m in re.findall(regex, CAL_B)]
    assert len(found) == times, f"section 6 (b) says {pattern!r} {len(found)} times, not {times}"
    assert len(set(found)) == 1, f"section 6 (b) says {pattern!r} with different figures: {found}"
    return [float(COUNT[v]) if v in COUNT else float(v) for v in found[0]]


@pytest.mark.parametrize("pattern, times, values", [
    ("`DX=∓#` or `DY=∓#`", 1, [C.start("x") + C.OUT, C.start("y") + C.OUT]),
    ("# mm further out than where the drawn cup's lip (radius #) would sit at mid-slope", 1, [C.OUT, C.CUP_R_DRAWN]),
    ("A lip of # mm radius still meets the wall there with the pocket # mm off its drawing", 1, [C.LIP_LEAST, P.MAX_POCKET_OFFSET_MM]),
    ("read against its own floor's touch + # mm", 1, [C.TRAY_DEPTH_MM]),
    ("30° slope, # mm wide and # mm tall", 1, [P.LEAD_IN_WIDTH_MM, round(C.LEAD_H, 2)]),
    ("land: step # mm toward the pocket's middle, until the first touch on the slope", 1, [C.STEP]),
    ("no touch has met the land yet (a pocket further off than that): # mm outward", 1, [C.STEP]),
    ("followed by a second # mm away: outward, up the slope, if the first is more than # mm below the wall top", 1, [C.PAIR, round(C.PAIR_OUT_MM, 1)]),
    ("not on the slope, # mm the other way", 1, [C.PAIR]),
    ("the line through the two reaches # mm below the measured wall top", 1, [C.REF_BELOW_TOP]),
    ("the reference height (# mm under the wall top)", 1, [C.REF_BELOW_TOP]),
    ("*h*ₓ = 32.45 + 2.5 - 0.29 = # mm, *h*ᵧ = 45.15 + 2.5 - 0.29 = # mm", 1, [round(C.h_ref("x"), 2), round(C.h_ref("y"), 2)]),
    ("differs from the others' by more than # mm", 1, [C.STEP_TAKEN_MM / 2]),
    ("A pocket with no centre, or past ±# mm, is measured again", 1, [P.MAX_POCKET_OFFSET_MM]),
    ("Any offset, read or fitted, past ±# mm stops the job", 1, [P.MAX_POCKET_OFFSET_MM]),
    ("so is any more than # mm from where the bin's other pockets put it. Up to @ times.", 1, [C.CHECK_MM, C.RETRIES + 1]),
    ("more than # mm from there after the third reading", 1, [C.STILL_OFF_MM]),
    ("One between # and # mm goes into the fit as it is", 1, [C.CHECK_MM, C.STILL_OFF_MM]),
    ("there are @ or more X readings", 1, [C.STEP_MIN]),
    ("kept only when it comes out at # mm or more", 1, [C.STEP_TAKEN_MM]),
    ("until two readings agree within # mm, up to @ readings", 1, [S.CHECK_MM, S.TRAY_READS]),
    ("`CAL_TOUCH POCKET=<id> DX=# DY=0`", 1, [P.PITCH_X_MM / 2]),
    ("for a bin's third pocket column, `DX=#`", 1, [-P.PITCH_X_MM / 2]),
    ("held to `SET_LEVEL_OFFSET`'s # to +#;", 1, [P.LEVEL_DZ_MIN_MM, P.LEVEL_DZ_MAX_MM]),
    ("the drawn top (travel height - # + #)", 1, [P.LIFT_REACH_ABOVE_LEVEL_MM, round(C.LAND_ABOVE_FLOOR, 1)]),
    ("the touch's bound (# mm under the level's floor)", 1, [M.LIMITS.touch_over]),
    ("give 0 to # unequal by ±#", 1, [as_built.ASSUMED.give_mm[1], as_built.ASSUMED.give_diff_mm]),
])
def test_section_6b_says_the_calibrations_constants(pattern, times, values):
    assert said(pattern, times) == pytest.approx(values)


def test_the_give_is_the_same_in_section_6d():
    """Section 6 (d) said +-0.05 where (b) and `as_built.ASSUMED` say +-0.1 (review of T-0260)."""
    m = re.search(rf"on a slope than on the flat, each side \| 0 to {NUM} mm, unequal by up to ±{NUM} between opposite walls", CAL)
    assert m and tuple(map(float, m.groups())) == (as_built.ASSUMED.give_mm[1], as_built.ASSUMED.give_diff_mm)


class Script:
    """Stands in for the twin in `Job.edge`: `CAL_TOUCH` answers from `answer(n)`, the n-th touch (from 0)."""

    def __init__(self, answer):
        self.answer, self.at = answer, []
        self.wall, self.layout = P.Wall(3), P.ENCLOSED_LAYOUT
        self.pockets = T.Twin(layout=P.ENCLOSED_LAYOUT).pockets

    def cal_touch(self, pid, dx, dy):
        self.at.append(dx or dy)
        z = self.answer(len(self.at) - 1)
        if isinstance(z, Exception):
            raise z
        return z


MIDDLE = 14        # column 1, second pocket column of the bin: both X walls are touched
P_AS_DRAWN = as_built.BuildErrors()    # every built error zero
TOP, FLOOR = 0.0, -C.LAND_ABOVE_FLOOR


@JOBS
def test_a_walls_search_is_section_6bs(job):
    """The touches on one wall as step 4 states them: how many, how far apart, and what counts as floor, land and slope."""
    most, = said("At most @ touches; none on the slope, or a floor after the land, ends the search with nothing found")
    step, = said("land: step # mm toward the pocket's middle")
    pair, deep = said("followed by a second # mm away: outward, up the slope, if the first is more than # mm below the wall top")
    begin, _ = said("`DX=∓#` or `DY=∓#`")
    low, high, bottom = TOP - deep - 0.1, TOP - deep + 0.1, FLOOR
    def search(*answers, last=TOP):                                       # what each touch answers, then `last` for ever; where they went
        link = Script(lambda n: answers[n] if n < len(answers) else last)
        return job(link).edge(MIDDLE, "x", 1, TOP, FLOOR), link.at
    for z, way in ((TOP, -1), (bottom, 1)):                              # the land: inward; never the land: outward
        found, at = search(last=z)
        assert found is None and at == pytest.approx([begin + way * step * n for n in range(int(most))])
    assert search(TOP, bottom) == (None, pytest.approx([begin, begin - step]))          # the land, then a floor: no further down there
    for z, way in ((low, 1), (high, -1)):                                # the second touch, and the other way when that one is not on the slope
        found, at = search(TOP, z)
        assert found is None and at == pytest.approx([begin, begin - step, begin - step + way * pair, begin - step - way * pair])
    found, at = search(bottom, high, TOP, high - 1.0)                    # from beside the wall: out to the land, and the slope met on the way counts
    assert found is not None and at == pytest.approx([begin, begin + step, begin + 2 * step, begin + step - pair])
    link = Script(lambda n: T.KlipperError(T.NO_TRIGGER))
    link.home = lambda: None
    with pytest.raises(C.CalibrationStopped, match="nothing pressed the cup's switch"):
        job(link).edge(MIDDLE, "y", 1, TOP, FLOOR)
    assert len(link.at) == 1, "it is not tried again"
    over_floor, no_floor = said("under the pocket's touched floor + # (or, with no floor, # under the drawn slope's foot")
    under_top, = said("land if above the measured top - #;")
    kind, e = job.kind, 1e-3
    assert [kind(FLOOR + over_floor + d, TOP, FLOOR) for d in (-e, e)] == ["floor", "slope"]
    assert [kind(TOP - C.LEAD_H - no_floor + d, TOP) for d in (-e, e)] == ["floor", "slope"]
    assert [kind(TOP - under_top + d, TOP, FLOOR) for d in (-e, e)] == ["slope", "land"]


@JOBS
def test_the_refusal_that_ends_a_walls_search_is_section_6bs(job):
    """The refusal step 4 names, and no other, ends a wall's search with nothing found; and it is the twin's answer."""
    codes = re.findall(r"`(E_[A-Z_]+)(?: outside the reach`\)|` \(outside the reach\))", CAL_B)
    assert len(codes) == 2 and len(set(codes)) == 1, codes
    link = Script(lambda n: T.MotionError(codes[0], "outside the reach"))
    assert job(link).edge(MIDDLE, "y", 1, TOP, FLOOR) is None and len(link.at) == 1
    for other in set(names(ERRORS)) - {codes[0]}:
        with pytest.raises(T.MotionError):
            job(Script(lambda n: T.MotionError(other, "x"))).edge(MIDDLE, "y", 1, TOP, FLOOR)
    twin = calibration_sim.build(P_AS_DRAWN, 0.0, 0)
    twin.home()
    twin.measure_wall()
    with pytest.raises(T.MotionError) as refused:
        twin.cal_touch(1 + 12, 0.0, -C.start("y") - C.OUT)                       # a rear-row pocket's back wall
    assert refused.value.code == codes[0] and "outside the reach" in str(refused.value)


@JOBS
@pytest.mark.parametrize("columns", [2, 3, 4])
def test_the_walls_never_sent_are_section_6bs(job, columns):
    """Step 4: every pocket's four walls in the order -X, +X, -Y, +Y, except the two walls never sent."""
    assert "in the order -X, +X, -Y, +Y, except the two never sent: the first column's -X and the last column's +X" in CAL_B
    twin = calibration_sim.build(P_AS_DRAWN, 0.0, 0, columns)
    sent, plain = {}, twin.cal_touch

    def cal_touch(pid, dx, dy):
        if abs(dx) != P.PITCH_X_MM / 2 and (dx or dy):                    # not the land beside it, not the floor
            wall = ("x", int(math.copysign(1, dx))) if dx else ("y", int(math.copysign(1, dy)))
            if wall not in sent.setdefault(pid, []):
                sent[pid].append(wall)
        return plain(pid, dx, dy)
    twin.cal_touch = cal_touch
    calibration_sim.run_job(twin, "service" if job is S.Job else "twin")
    assert set(sent) == set(twin.pockets)
    for pid, walls in sent.items():
        col = twin.wall.position(pid)[0]
        never = {("x", -1)} if col == 0 else {("x", 1)} if col == twin.wall.pocket_cols - 1 else set()
        assert walls == [w for w in (("x", -1), ("x", 1), ("y", -1), ("y", 1)) if w not in never], pid


def test_a_trays_readings_are_section_6bs():
    """The service reads a tray until two readings agree within the section's distance, and no more often than it says."""
    near, most = said("until two readings agree within # mm, up to @ readings")
    job = S.Job(T.Twin(layout=P.ENCLOSED_LAYOUT))
    tray, reads = P.ENCLOSED_LAYOUT.trays[0], []
    job.walls = lambda pid: None
    job.centre = lambda pid: reads.append(pid) or (2.0 * near * len(reads), 0.0)      # never two that agree
    with pytest.raises(S.CalibrationStopped):
        job.tray(tray, (0.0, 0.0))
    assert len(reads) + 1 == most
    job.centre = lambda pid: (0.98 * near, 0.0)
    assert job.tray(tray, (0.0, 0.0)) == pytest.approx((0.49 * near, 0.0))


@JOBS
def test_a_pocket_off_its_bins_fit_is_measured_again_as_section_6b_says(job):
    """The 0.5 mm at which a pocket is read again, how often, and the 0.8 mm past which its last reading stops the job (T-0483)."""
    far, most = said("so is any more than # mm from where the bin's other pockets put it. Up to @ times.")
    stop, = said("more than # mm from there after the third reading")
    ids = [p for p, q in T.Twin(layout=P.ENCLOSED_LAYOUT).pockets.items() if (q.column, q.level) == (1, 0)]
    for off, times in ((far * 0.98, 0), (far * 1.02, most), (stop * 0.98, most), (stop * 1.02, most)):
        j = job(T.Twin(layout=P.ENCLOSED_LAYOUT))
        again = []
        j.walls = again.append
        odd = ids[0]
        # Only `odd` can be flagged: every other pocket's reading is the fit's own, so hold the fit still at zero.
        j.centre = lambda pid: (0.0, off) if pid == odd else (0.0, 0.0)
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(C, "fit_bin", lambda t, meas, far=None: lambda p: (0.0, 0.0))
            read = {p: j.centre(p) for p in ids}
            if off > stop:
                with pytest.raises(C.CalibrationStopped) as stopped:
                    j.check((1, 0), read)
                assert stopped.value.pocket_id == odd and stopped.value.still_off == pytest.approx(off)
            else:
                assert j.check((1, 0), read)[odd] == (0.0, off)          # "goes into the fit as it is": no stop
            assert again == [odd] * int(times)


@pytest.mark.parametrize("columns", [2, 3, 4])
def test_the_times_are_section_6bs(columns):
    """The first calibration's minutes and touches at each width, on 20 built walls, against the table's round figures."""
    minutes, touches, twins, twin_touches = said("about # minutes, about # touches, unattended, pockets empty (twin's job: # min, #)")
    two, four = said("Two columns about # min, four about #")
    r = calibration_sim.case(calibration_sim.sweeps.BASE, 0.030, 20, "service", columns)
    assert r["minutes"] == pytest.approx({2: two, 3: minutes, 4: four}[columns], abs=0.5)
    if columns == 3:
        t = calibration_sim.case(calibration_sim.sweeps.BASE, 0.030, 20, "twin")
        assert (r["touches"], t["touches"]) == (pytest.approx(touches, abs=10), pytest.approx(twin_touches, abs=10))
        assert t["minutes"] == pytest.approx(twins, abs=0.5)


@JOBS
def test_cards_in_the_pockets_change_no_offset_as_section_6b_says(job):
    """T-0405: the section said "pockets empty" while the service calibrates with cards stored. The same built walls with
    empty pockets and with every storage and scratch pocket full: the same offsets and touches; what they land on, the
    minutes and the height that stops the job are the section's."""
    full, = said("hold any pile up to its # cards")
    assert full == P.POCKET_CAPACITY
    inside, slope, land = said("about # touches land on what lies in it (the bare floor, or the top card), # on its slopes and # on the land")
    searches, = said("about # of step 4's wall searches come down on the pile")
    foot, count, height = said("whose foot is # mm above the floor. # cards are # mm")
    assert (foot, count, height) == (round(C.LAND_ABOVE_FLOOR - C.LEAD_H, 1), full, round(full * P.CARD_THICKNESS_MM, 1))
    stops, stop_mm = said("one as high as # (# mm) stops the job on every wall")
    assert stop_mm == round(stops * P.CARD_THICKNESS_MM, 1)
    service_min, twin_min = said("the same touches, about # minutes (twin's job #)")

    which = "service" if job is S.Job else "twin"
    r = calibration_sim.stored(12, which, counts=(0, 1, int(full), int(stops)))
    for n in (1, full):
        assert (r[n]["moved"], r[n]["stops"], r[n]["over"]) == (0, 0, 0), n
        assert (r[n]["touches"], r[n]["on"]) == (r[0]["touches"], r[0]["on"]), n
    on = {k: sum(v for (_, what), v in r[full]["on"].items() if what == k) for k in ("inside", "slope", "land")}
    assert on == pytest.approx({"inside": inside, "slope": slope, "land": land}, abs=0.15)
    assert r[full]["on"].get(("wall", "inside"), 0.0) == searches == 0.0
    assert r[full]["minutes"] == pytest.approx(service_min if which == "service" else twin_min, abs=0.3)
    assert r[full]["minutes"] < r[0]["minutes"] - 0.8                    # so the two times are told apart
    assert r[stops]["stops"] == 12


def test_every_cc_variable_section_2_names_is_in_machine_cfg():
    """T-0405: section 2 tells the service which `_CC` variables to read (`grip` since T-0395). A rename in machine.cfg, or
    a row lost here, fails."""
    status = section(ICD03, "2. What the service reads")
    rows = [line.split("|")[2] for line in status.splitlines() if line.startswith("|") and "`gcode_macro _CC` variable" in line]
    named = {v for cell in rows for v in re.findall(r"`([a-z_]+)`", re.split(r"`gcode_macro _CC` variables?", cell)[1].split("(")[0])}
    assert named == {"touch_z", "wall_columns", "wall_travel", "grip"}
    macro = re.search(r"^\[gcode_macro _CC\]\n(.*?)(?=^\[)", (ROOT / "simulation/klipper/config/machine.cfg").read_text(), re.M | re.S).group(1)
    assert named <= set(re.findall(r"^variable_(\w+):", macro, re.M))
    assert re.search(r"^variable_grip: 0$", macro, re.M) and "0 after every firmware start or restart" in status.replace("**", "")


def test_the_two_jobs_agree_as_section_6b_says(capsys):
    """`calibration_sim.py --compare`, in CI (T-0293): the service's job and the reference this lane sweeps give the same
    answer within the section's bands, on 200 built walls at the assumed unknowns, touch sd 0.070 and unequal give +-0.6."""
    band, = said("The two agree within # mm on every statistic below")
    station, = said("--compare`; the station within #)")
    assert (band, station) == (calibration_sim.BAND_MM, calibration_sim.STATION_BAND_MM)
    assert calibration_sim.main(["--compare"]) == 0, capsys.readouterr().out
