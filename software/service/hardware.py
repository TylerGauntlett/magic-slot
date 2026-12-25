"""What the service runs on, built in one place (ADR-0008, "Four ports, one composition point"; T-0341).

`build(kind, folder)` returns the `Hardware` that `serve.py` gives the machine:

- **`twin`**: the machine twin and the simulated station camera, for a laptop, CI and an agent session. No hardware.
- **`pi`**: the real machine: the motion client, tried on the real Moonraker and Klipper (`moonraker.py`, T-0353), whose wall is as wide
  as the machine last counted (T-0407); the Pi's own inputs (`pi_inputs.py`, T-0395) and the camera (`pi_camera.py`, T-0396), each tried
  on stand-ins only. Building it touches nothing that moves and never fails for a part that is not there: the service starts, and the first
  read of that part says what is wrong. The rest of the service is the same code on both.

Everything a request thread may read here while a card moves is a *read*: `homed`, `state`, `cover_open`, `wall_columns`,
`tray_seated`, `vacuum_ok` (a fault's `card_held`, `attention.py`) and `camera_settings()` (`api.py`). They are answered from any
thread while a command runs on the machine's own: Moonraker's by `moonraker.py` (`moonraker_live/live.py` holds the time), the Pi's own
wires without going near Moonraker, and `camera_settings()` must return what the camera was set to, not ask the camera.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parents[2]
WALL_FILE = ROOT / "docs" / "interfaces" / "ICD-01-wall.json"      # ICD-01 sections 2 and 3; the twin reads it too (T-0386)
KINDS = ("twin", "pi")
# What the program still lacks to run a real machine, one plain text each. While it names anything, `release/software/install.sh` leaves the
# service switched off and OP-10 is not met (`lanes/qa/release_checks.py` reads it from this source; T-0387).
MISSING_ON_A_PI = ()
SCALE = 0.3                                      # of the sensor's 4608 x 2592 px: 9.5 px/mm, as `test_pickplace.py` reads with
STAND_INS = 8                                    # five calibrate the camera, three are left to file
# The stand-in index's `bulk_file`: a date no release of the real index can have, so `version.index` cannot be mistaken for one.
STAND_IN_BULK = "stand-in-cards-20000101000000.json"


class NotBuilt(RuntimeError):
    """The service cannot run here as asked; the text says why."""


@dataclass
class Hardware:
    motion: object                               # what `pickplace.Machine` drives: the twin; on a Pi `moonraker.MoonrakerMotion`
    camera: object                               # `capture()`
    camera_settings: Callable[[], dict]          # `station.CAMERA_KEYS`, as last set
    use_ocr: bool = True
    # What the machine does between two reads of a firmware that is starting (`pickplace.Machine(pause=)`). The twin's restart charges
    # its own time, so it waits for nothing; a real one needs real seconds, or start-up would give up at once (T-0349).
    pause: Callable[[float], None] = time.sleep
    close: Callable[[], None] = lambda: None     # lets go of all of it; called once nothing drives the machine any more


@dataclass(frozen=True)
class DrawnPocket:
    """One pocket as drawn, under the names the service reads of the twin's `Pocket`. No stack: only a touch or the catalog knows."""
    pocket_id: int
    label: str
    role: str                                    # ICD-05: storage | input | output | reject | scratch
    capacity: int
    col: int                                     # pocket column along the whole wall
    row: int                                     # 0 is the rear row
    level: int                                   # 0 is the bottom
    tray: bool
    column: int                                  # bin column (ADR-0027), 0 at the tower
    xy: tuple                                    # its centre as drawn, mm, motion frame: X from the well, Y from the corridor end


@dataclass(frozen=True)
class Grid:
    """How wide the wall is and ICD-01 section 2's numbering, by column (the twin's `params.Wall`)."""
    columns: int
    across: int                                  # pockets in a bin along the wall, and from back to front
    deep: int
    levels: int

    @property
    def pocket_cols(self) -> int:
        return self.columns * self.across

    @property
    def positions(self) -> int:
        """Pockets and the station's two positions together."""
        return self.pocket_cols * self.deep * self.levels

    def position(self, pocket_id: int) -> tuple[int, int, int]:
        """(col, row, level): the inverse of `pocket_id = 12 x column + 6 x level + 3 x row + k + 1`."""
        if not 1 <= pocket_id <= self.positions:
            raise ValueError(f"no position {pocket_id} in a {self.columns}-column wall")
        column, n = divmod(pocket_id - 1, self.across * self.deep * self.levels)
        level, n = divmod(n, self.across * self.deep)
        row, k = divmod(n, self.across)
        return column * self.across + k, row, level


@dataclass(frozen=True)
class Reserved:
    """ICD-01 section 3 (the twin's `params.Layout`)."""
    roles: dict                                  # pocket_id -> role, for the pockets that are not storage
    station: tuple                               # (the photo station, the camera bay under it): not pockets
    trays: tuple                                 # pockets whose pile sits on a pull-out tray


@dataclass(frozen=True)
class DrawnWall:
    """Where the pockets are and what they are for, as drawn (ICD-01 sections 2 and 3)."""
    pockets: dict
    wall: Grid
    layout: Reserved


def drawn_wall(columns: int) -> DrawnWall:
    """The wall of `columns` columns for a machine that is not the twin, from ICD-01's own data file. There is no width to fall back on:
    none counted (None, or the firmware's 0) is a `ValueError`, as is one no machine has (T-0407).
    `test_drawn_wall.py` holds it to the twin's wall at every width, and shows that nothing of `simulation/` is loaded."""
    t = json.loads(WALL_FILE.read_text())
    least, most = t["columns"]["starter"], t["columns"]["most"]
    if not columns:
        raise ValueError("the wall has not been counted: its width is not known")
    if not least <= columns <= most:
        raise ValueError(f"a wall has {least} to {most} columns (ADR-0027), not {columns}")
    grid = Grid(columns, t["pockets_per_bin"]["across"], t["pockets_per_bin"]["deep"], t["levels"])
    kept = Reserved({i: role for role, ids in t["roles"].items() for i in ids},
                    (t["station"]["photo"], t["station"]["camera_bay"]), tuple(t["trays"]))
    first, pitch = t["first_pocket"]["motion_frame"], t["pitch"]
    pockets = {}
    for i in range(1, grid.positions + 1):
        if i not in kept.station:
            col, row, level = grid.position(i)
            pockets[i] = DrawnPocket(i, f"L{level}-R{row}-C{col}", kept.roles.get(i, "storage"), t["pocket"]["capacity"],
                                     col, row, level, i in kept.trays, col // grid.across,
                                     (first["x"] + col * pitch["x"], first["y"] + row * pitch["y"]))
    return DrawnWall(pockets, grid, kept)


def build(kind: str, folder: Path, stand_in_cards: bool = False) -> Hardware:
    """`folder` is the service's data folder. `stand_in_cards` (twin only) puts `STAND_INS` drawn cards on the feed tray
    and, if the folder has no index, the index that reads them."""
    if kind == "pi":
        return _pi(Path(folder))
    if kind != "twin":
        raise ValueError(f"no hardware {kind!r}: one of {', '.join(KINDS)}")
    return _twin(Path(folder), stand_in_cards)


def _pi(folder: Path) -> Hardware:
    import moonraker  # noqa: PLC0415  it imports this module
    import pi_camera  # noqa: PLC0415
    import pi_inputs  # noqa: PLC0415
    camera = pi_camera.Picamera2Camera()

    def close() -> None:
        link.close()                                             # and the pins and the bus
        camera.close()
    link = moonraker.MoonrakerMotion(inputs=pi_inputs.PiInputs(folder / "air.json"))
    return Hardware(link, camera, camera.settings, close=close)


def _twin(folder: Path, stand_in_cards: bool) -> Hardware:
    for part in ("simulation/twin", "simulation/camera", "software/recognition"):
        if str(ROOT / part) not in sys.path:
            sys.path.insert(0, str(ROOT / part))
    import camera  # noqa: PLC0415
    import params as P  # noqa: PLC0415
    from twin import Twin  # noqa: PLC0415

    twin = Twin(params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0), layout=P.ENCLOSED_LAYOUT)
    # Its firmware's saved file is that of a machine calibrated at set-up: this wall stands as drawn, so every offset is 0. The service
    # takes them into its record at the first count, as from a real machine whose catalog was lost, and cards may move (T-0426).
    twin.offsets.update(dict.fromkeys([*twin.pockets, twin.layout.station[0]], (0.0, 0.0)))
    images: dict = {}
    if stand_in_cards:
        images = _stand_ins(folder)
        twin.load(next(p.pocket_id for p in twin.pockets.values() if p.role == "input"), list(images))
    level = camera.LEVELS["expected"].replace(shift_mm=1.45, height_mm=0.5, tilt_deg=0.3)     # ICD-06's placement tolerance
    settings = {"px_per_mm": camera.F_PX * SCALE / camera.DISTANCE_MM, "exposure_us": 20000, "gain": 1.0, "lens_position": 9.0}
    return Hardware(twin, camera.TwinCamera(twin, images.get, level, seed=5, scale=SCALE), lambda: dict(settings), use_ocr=False,
                    pause=lambda seconds: None)


def _stand_ins(folder: Path) -> dict:
    """{printing id: picture} of the drawn cards, and their index in `folder/index/` unless something is there."""
    import recog  # noqa: PLC0415
    import synth  # noqa: PLC0415
    records, specs = synth.make_collection(STAND_INS, seed=23)
    images = {r["id"]: synth.render(**specs[r["id"]]) for r in records}
    pair = folder / "index"
    if not pair.exists():
        pair.mkdir(parents=True)
        recog.Index([recog.record_from_scryfall(r) for r in records],
                    [recog.hash_card(synth.reference_image(images[r["id"]])) for r in records]).save(pair / "index.npz")
        (pair / "index.json").write_text(json.dumps({
            "format": 1, "hash_version": 1, "bulk_file": STAND_IN_BULK, "printings": len(records),
            "sha256": hashlib.sha256((pair / "index.npz").read_bytes()).hexdigest()}))
    return images
