"""What the service runs on, built in one place (ADR-0008, "Four ports, one composition point"; T-0341).

`build(kind, folder)` returns the `Hardware` that `serve.py` gives the machine:

- **`twin`**: the machine twin and the simulated station camera, for a laptop, CI and an agent session. No hardware.
- **`pi`**: the real machine. **Refused today**, naming what is missing (`MISSING_ON_A_PI`): nothing in this repository
  talks to Moonraker, the Pi's inputs or its camera yet. The rest of the service is the same code on both.

Everything a request thread may read here while a card moves is a *read*: `homed`, `state`, `cover_open`, `wall_columns`,
`tray_seated` and `camera_settings()` (`api.py`). The real client must answer those from any thread while a command is
running on the machine's own (Moonraker answers status queries beside a running script), and `camera_settings()` must
return what the camera was set to, not ask the camera.
"""
from __future__ import annotations

import hashlib
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parents[2]
KINDS = ("twin", "pi")
MISSING_ON_A_PI = (
    "the motion client (ADR-0008 `MoonrakerMotion`): ICD-03's commands and status reads over Moonraker's socket",
    "the pocket table (ICD-01) from a file: today it is read from the twin",
    "the Pi's own inputs (ADR-0008 `PiInputs`): the tray switches and the vacuum sensor",
    "the camera (ADR-0008 `Picamera2Camera`)",
)
SCALE = 0.3                                      # of the sensor's 4608 x 2592 px: 9.5 px/mm, as `test_pickplace.py` reads with
STAND_INS = 8                                    # five calibrate the camera, three are left to file
# The stand-in index's `bulk_file`: a date no release of the real index can have, so `version.index` cannot be mistaken for one.
STAND_IN_BULK = "stand-in-cards-20000101000000.json"


class NotBuilt(RuntimeError):
    """This hardware cannot be driven yet; the text says what is missing."""


@dataclass
class Hardware:
    motion: object                               # what `pickplace.Machine` drives: the twin
    camera: object                               # `capture()`
    camera_settings: Callable[[], dict]          # `station.CAMERA_KEYS`, as last set
    use_ocr: bool = True


def build(kind: str, folder: Path, stand_in_cards: bool = False) -> Hardware:
    """`folder` is the service's data folder. `stand_in_cards` (twin only) puts `STAND_INS` drawn cards on the feed tray
    and, if the folder has no index, the index that reads them."""
    if kind == "pi":
        raise NotBuilt("The service cannot run a real machine yet. Missing:\n- " + "\n- ".join(MISSING_ON_A_PI))
    if kind != "twin":
        raise ValueError(f"no hardware {kind!r}: one of {', '.join(KINDS)}")
    return _twin(Path(folder), stand_in_cards)


def _twin(folder: Path, stand_in_cards: bool) -> Hardware:
    for part in ("simulation/twin", "simulation/camera", "software/recognition"):
        if str(ROOT / part) not in sys.path:
            sys.path.insert(0, str(ROOT / part))
    import camera  # noqa: PLC0415
    import params as P  # noqa: PLC0415
    from twin import Twin  # noqa: PLC0415

    twin = Twin(params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0), layout=P.ENCLOSED_LAYOUT)
    images: dict = {}
    if stand_in_cards:
        images = _stand_ins(folder)
        twin.load(next(p.pocket_id for p in twin.pockets.values() if p.role == "input"), list(images))
    level = camera.LEVELS["expected"].replace(shift_mm=1.45, height_mm=0.5, tilt_deg=0.3)     # ICD-06's placement tolerance
    settings = {"px_per_mm": camera.F_PX * SCALE / camera.DISTANCE_MM, "exposure_us": 20000, "gain": 1.0, "lens_position": 9.0}
    return Hardware(twin, camera.TwinCamera(twin, images.get, level, seed=5, scale=SCALE), lambda: dict(settings), use_ocr=False)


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
