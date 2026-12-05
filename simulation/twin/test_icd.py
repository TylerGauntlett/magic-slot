"""The twin against the interface documents, read from their own text so neither side can drift (T-0063).

ICD-01 section 2 to 4 (grid, numbering, reserved positions, travel) and ICD-03 sections 1 and 3 (command and
error names). When one of these fails, either the twin or the ICD changed without the other: fix the one that is
wrong, in its owner's lane (`mech` owns ICD-01, `fw` owns ICD-03, `sim` owns the twin).
"""
import re
from pathlib import Path

import pytest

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


@pytest.mark.xfail(strict=True, reason="ICD-01 says a tray floor is 9.0 mm above the underside (ADR-0016: 3 + 4 + 2); the drawn tray of "
                                       "finding T-0065 puts the pile 1.8 mm above a storage floor, 4.8 mm. Open: finding T-0063. "
                                       "When mech settles it this test passes and the mark must go")
def test_tray_floor_equals_icd01_section_2():
    tray = next(p for p in ENCLOSED if p.tray)
    assert first_number(row(GRID, "Tray pocket floor")[1]) == tray.floor_mm


def test_numbering_is_icd01s_formula():
    assert "pocket_id = level × (2 × C) + row × C + col + 1" in GRID
    cols = P.BLOCKS_WIDE * P.POCKET_COLS_PER_BLOCK
    every = T.default_pockets(layout=P.ENCLOSED_LAYOUT, with_station=True)
    assert len(every) == 36
    for p in every:
        assert p.pocket_id == p.level * (2 * cols) + p.row * cols + p.col + 1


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


@pytest.mark.xfail(strict=True, reason="the twin is behind ICD-03 as amended by T-0072: T-0104 brings it up and removes this mark")
def test_the_twin_has_every_icd03_command_and_names_its_extras():
    icd = {n.lower() for n in names(section(ICD03, "1. Commands"))}
    assert len(icd) >= 9
    assert icd <= set(T.COMMANDS), f"ICD-03 commands the twin lacks: {sorted(icd - set(T.COMMANDS))}"
    assert set(T.COMMANDS) - icd <= set(T.PROPOSED_COMMANDS), "a twin command is neither in ICD-03 nor listed as proposed"
    for name in T.COMMANDS:
        assert callable(getattr(T.Twin, name))


@pytest.mark.xfail(strict=True, reason="the twin is behind ICD-03 as amended by T-0072: T-0104 brings it up and removes this mark")
def test_the_twin_raises_only_icd03_error_strings():
    icd = set(names(section(ICD03, "3. Errors")))
    raised = set(re.findall(r'MotionError\("(E_[A-Z_]+)"', Path(T.__file__).read_text()))
    assert raised and raised <= icd, f"not in ICD-03 section 3: {sorted(raised - icd)}"
