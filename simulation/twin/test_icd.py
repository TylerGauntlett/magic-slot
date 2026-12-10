"""The twin against the interface documents, read from their own text so neither side can drift (T-0063).

ICD-01 section 2 to 4 (grid, numbering, reserved positions, travel) and ICD-03 sections 1 and 3 (command and
error names). When one of these fails, either the twin or the ICD changed without the other: fix the one that is
wrong, in its owner's lane (`mech` owns ICD-01, `fw` owns ICD-03, `sim` owns the twin).
"""
import inspect
import re
from pathlib import Path

import pytest

import movetime as M
import params as P
import twin as T

DOCS = Path(__file__).resolve().parents[2] / "docs" / "interfaces"
ICD01 = (DOCS / "ICD-01-mechanical.md").read_text()
ICD03 = (DOCS / "ICD-03-motion.md").read_text()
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
            continue                                   # tray floor: see the xfail above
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
