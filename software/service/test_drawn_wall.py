"""The pocket table (T-0386): `docs/interfaces/ICD-01-wall.json` against ICD-01's own text, and the wall `hardware.drawn_wall`
builds from it against the twin's at every width. The twin's own numbers against ICD-01: `simulation/twin/test_icd.py`.
"""
import json
import re
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path

import pytest

import hardware
import params as P
import wall
from twin import default_pockets

ROOT = Path(__file__).resolve().parents[2]
ICD01 = (ROOT / "docs" / "interfaces" / "ICD-01-mechanical.md").read_text().replace("−", "-").replace("**", "")
WIDTHS = (2, 3, 4)


def cells(section: str, label: str) -> list[str]:
    """The cells after the first of the one row of that section (`### n.`) whose first cell starts with `label`."""
    text = re.search(rf"^### {section}\..*?\n(.*?)(?=^### |^## )", ICD01, re.S | re.M).group(1)
    rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in text.splitlines() if line.startswith("|")]
    found = [r[1:] for r in rows if r[0].startswith(label)]
    assert len(found) == 1, (section, label, found)
    return found[0]


def number(pattern: str, text: str) -> float:
    found = re.search(pattern.replace("#", r"(\d+(?:\.\d+)?)"), text)
    assert found, (pattern, text)
    return float(found.group(1))


def icd_table() -> dict:
    """What ICD-01 sections 2 and 3 say, in the data file's shape."""
    grid = lambda label: cells("2", label)[0]
    ids = lambda label: [int(n) for n in re.findall(r"\b\d+\b", cells("3", label)[0].split("(")[0])]
    motion = lambda axis: number(r"^#", cells("2", axis)[1])
    width = re.search(r"bin columns wide \((\d) = the starter, (\d) = the MVP, at most\s+(\d)\)", ICD01).groups()
    levels = {re.match(r"\d × (\d)", w).group(1) for w in re.findall(r"^\| (\d × \d, (?:the starter|the MVP|starter \+ 2))", ICD01, re.M)}
    assert len(levels) == 1                      # the budget table of section 3: every wall in scope is as high as the others
    feed, retrieved, reject = ids("Feed, retrieved, reject trays")
    floor = number(r"^#", grid("Pocket floor above"))
    rise = number(r"sits # mm above a storage floor", grid("Tray pocket floor"))
    assert round(floor + rise, 3) == number(r"^#", grid("Tray pocket floor"))
    return {
        "columns": dict(zip(("starter", "mvp", "most"), map(int, width))),
        "levels": int(levels.pop()),
        "pockets_per_bin": {"across": number(r"^# across", grid("Pockets per bin")), "deep": number(r"× # deep", grid("Pockets per bin"))},
        "pitch": {"x": number("^#", grid("Column pitch")), "y": number("^#", grid("Row pitch")), "z": number("^#", grid("Level pitch"))},
        "first_pocket": {"bin_frame": {"y": number("^#", cells("2", "Y")[0])}, "motion_frame": {"x": motion("X"), "y": motion("Y")}},
        "pocket": {"floor": floor, "wall_top": number("^#", grid("Pocket wall top")), "tray_floor_rise": rise,
                   "lead_in_width": number("# mm lead-in", grid("Pocket opening")),
                   "lead_in_angle_deg": number("lead-in at #°", grid("Pocket opening")), "capacity": number("^#", grid("Pocket capacity"))},
        "roles": {"input": [feed], "output": [retrieved], "reject": [reject], "scratch": ids("Scratch")},
        "trays": [feed, retrieved, reject],
        "station": dict(zip(("photo", "camera_bay"), ids("Photo station"))),
    }


def without_notes(node):
    return {k: without_notes(v) for k, v in node.items() if k != "about"} if isinstance(node, dict) else node


def test_the_data_file_says_what_icd01_sections_2_and_3_say():
    """The whole file, so a value added to it must be found in the document too."""
    assert without_notes(json.loads(hardware.WALL_FILE.read_text())) == icd_table()
    assert hardware.WALL_FILE.name in ICD01


# Column 0 as both drew it before the table was a file (main at 753e0318), with the scratch pockets moved by T-0196: id, label, role, tray. 1 and 7 are the station's.
COLUMN_0 = [(2, "L0-R0-C1", "scratch", False), (3, "L0-R0-C2", "storage", False), (4, "L0-R1-C0", "storage", False),
            (5, "L0-R1-C1", "storage", False), (6, "L0-R1-C2", "storage", False), (8, "L1-R0-C1", "scratch", False),
            (9, "L1-R0-C2", "storage", False), (10, "L1-R1-C0", "input", True), (11, "L1-R1-C1", "output", True),
            (12, "L1-R1-C2", "reject", True)]


@pytest.mark.parametrize("columns", WIDTHS)
def test_every_width_has_the_pockets_it_had(columns):
    """Every further column is twelve storage pockets, ids going on from the one before (ADR-0027 section 6)."""
    expected = COLUMN_0 + [(12 * c + 6 * level + 3 * row + k + 1, f"L{level}-R{row}-C{3 * c + k}", "storage", False)
                           for c in range(1, columns) for level in (0, 1) for row in (0, 1) for k in (0, 1, 2)]
    for pockets in (hardware.drawn_wall(columns).pockets.values(), default_pockets(wall=P.Wall(columns))):
        assert [(p.pocket_id, p.label, p.role, p.tray) for p in pockets] == expected
        assert {p.capacity for p in pockets} == {100}
    assert {p.pocket_id: p.xy for p in hardware.drawn_wall(columns).pockets.values()} == {
        12 * (col // 3) + 6 * level + 3 * row + col % 3 + 1: (73.0 + 72 * col, 10.0 + 97 * row)
        for col in range(3 * columns) for row in (0, 1) for level in (0, 1) if (col, row) != (0, 0)}


@pytest.mark.parametrize("columns", WIDTHS)
def test_the_drawn_wall_is_the_twin_s(columns):
    drawn, grid = hardware.drawn_wall(columns), P.Wall(columns)
    assert list(drawn.pockets) == [p.pocket_id for p in drawn.pockets.values()]
    same = [name for name in hardware.DrawnPocket.__dataclass_fields__ if name != "xy"]
    assert [asdict(p) for p in drawn.pockets.values()] == [
        {**{name: getattr(p, name) for name in same}, "xy": p.xyz[:2]} for p in default_pockets(wall=grid)]
    assert (drawn.wall.columns, drawn.wall.pocket_cols, drawn.wall.positions) == (columns, grid.pocket_cols, grid.positions)
    ids = range(1, grid.positions + 1)
    assert [drawn.wall.position(i) for i in ids] == [grid.position(i) for i in ids]
    twins = grid.layout(P.ENCLOSED_LAYOUT)
    assert (drawn.layout.roles, drawn.layout.station, drawn.layout.trays) == (twins.roles, twins.station, twins.trays)


def test_no_width_is_assumed_and_no_other_wall_can_be_built():
    with pytest.raises(TypeError):
        hardware.drawn_wall()
    for columns in (None, 0):
        with pytest.raises(ValueError, match="has not been counted"):
            hardware.drawn_wall(columns)
    for columns in (1, 5):
        with pytest.raises(ValueError, match="2 to 4 columns"):
            hardware.drawn_wall(columns)
    for pocket in (0, 37):
        with pytest.raises(ValueError):
            hardware.drawn_wall(3).wall.position(pocket)


def test_the_service_s_own_column_arithmetic_is_the_table_s():
    """`wall.py` writes a new column's pocket rows in the catalog from constants of its own (T-0170)."""
    for columns in WIDTHS:
        for p in hardware.drawn_wall(columns).pockets.values():
            assert wall.pocket_id(p.column, p.col - 3 * p.column, p.row, p.level) == p.pocket_id
    assert (wall.COLUMNS_MIN, wall.COLUMNS_MAX, wall.POCKET_CAPACITY) == (P.COLUMNS_MIN, P.COLUMNS_MAX, P.POCKET_CAPACITY)
    assert wall.COLUMN_MM == P.COLUMN_WIDTH_MM


def test_nothing_of_the_simulation_is_loaded_for_the_drawn_wall():
    """In a process of its own: no module from that folder, and the folder not put on the path."""
    code = ("import sys, hardware; hardware.drawn_wall(4); "
            "print([m for m, v in sys.modules.items() if 'simulation' in (getattr(v, '__file__', None) or '')], "
            "[p for p in sys.path if 'simulation' in p])")
    p = subprocess.run([sys.executable, "-c", code], cwd=Path(hardware.__file__).parent, capture_output=True, text=True, timeout=60)
    assert p.stdout.split("\n")[0] == "[] []", p.stdout + p.stderr
