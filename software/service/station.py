"""The photo station's camera and its calibration, as the service owns them (ICD-06 sections 1a and 2; T-0295).

`recog` finds a card at the station only through a **station calibration**: a picture of the empty station and where a
card hangs in it (`recog.StationCalibration`). Without one it falls back to `recog.locate`, which the gap round the card
defeats: 0 of 40 confident [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/49081468768, 2026-12-13].
So this module keeps the calibration, says whether it may be used, and is the only way the service reads a card there:

- `why_not()`: None when the calibration may be used, else one of `WHY` with the settings that changed. Asked before every
  cycle that needs the camera (`Machine._one_cycle`) and again with a card on the cup (`Machine._deliver`).
- `capture()` and `identify()`: a picture, and ICD-06 section 2's record through `recog.Vision(..., station=)`. A failed
  capture is `motion.SensorError` ("camera"), which ends in `FAULT` (`sensor_failed`); a cancelled one `motion.Cancelled`.
- `photo()`: the card just read, as ICD-04 section 2f keeps it (`photos.py`, T-0454).
- `tuning()`, `look()`, `settle_focus()`: during a calibration, the scale for the station's height and the sharpest lens position over the
  five cards (T-0547), on a camera that can be set (`tunable`: `pi_camera.py`'s; the twin's has one scale and no lens).
- `keep()`: makes a calibration from the pictures `Machine.calibrate_camera` took, and stores it. Its row is also where the scale and
  the lens position are kept: `attach()` gives them back to the camera when the service starts.

**What is stored** (ICD-05 3.12): the record's file `station-<time>.npz` in the service's data folder, beside the catalog,
and one row in `service_station_cal` naming it with its checksum and settings. The file is on disk under its final name
before the row names it, and the old file goes only after that, so a power cut leaves the old calibration or the new one.

`recog` needs numpy and OpenCV, so it is imported when a `Station` is made: a `Machine` without one (the twin's oracle
answers for the camera, as in most tests) needs neither.
"""
from __future__ import annotations

import asyncio
import contextlib
import hashlib
import json
import os
import sys
from pathlib import Path

import motion
import photos
from decklist import Names, plain

RETAKE = "retake the calibration"      # ICD-06 section 1a, `frame`: what a CaptureError says when the picture's size changed
CAMERA_KEYS = ("px_per_mm", "exposure_us", "gain", "lens_position")     # what the service sets the camera to
TUNED_KEYS = ("px_per_mm", "lens_position")   # of those, what a calibration finds and a restart gives back; exposure and gain are the program's
LEVEL_KEY = "level_offset_mm"          # the station's level's travel height offset, from ICD-05 3.11: moves the card in the picture
LEVEL_SAME_MM = 0.15                   # [assumed: TH-H1, what a touch may scatter] T-0390: a level's height that moved less is the same height
                                       # measured again, 0.14 % of the 110 mm to the lens; without this every calibration of the wall ended the camera's
OFFSET_KEYS = ("station_dx_mm", "station_dy_mm")    # the station's own stored offset, from ICD-05 3.11, position 7: moves the card too (T-0325)
OFFSET_SAME_MM = 1.0                   # [assumed: lanes/vision/OFFSET-SWEEP.md] more than a second calibration of the same wall scatters, less than
                                       # what loses cards when the bin itself has moved
SAME_MM = {LEVEL_KEY: LEVEL_SAME_MM, **dict.fromkeys(OFFSET_KEYS, OFFSET_SAME_MM)}      # every other key: any change
POSITION = 7                           # ICD-01 section 3: the photo station's grid position, on the top level
WHY = ("not_taken", "unreadable", "picture_size", "settings")           # ICD-04 `CameraCalibration.why`


def _recog():
    folder = str(Path(__file__).resolve().parents[1] / "recognition")
    if folder not in sys.path:
        sys.path.insert(0, folder)
    import recog  # noqa: PLC0415
    return recog


class Station:
    """`camera` has `capture()` (ADR-0008); `index` is `card_data.CardData.load()`'s answer, a `recog.Index` or None (no card
    data: pictures and calibration work, nothing is read, `Machine` refuses with `no_card_data`); `camera_settings()` returns what the camera is set to
    now, keys CAMERA_KEYS; a camera that can be set has `set(**changes)` and `for_height(offset_mm)` too (`pi_camera.py`); `folder` is the service's data folder. `Machine` attaches its database and the station's level and X/Y offsets."""

    def __init__(self, camera, index, camera_settings, folder, use_ocr: bool = True):
        self.recog = _recog()
        self.camera, self.index, self.camera_settings, self.use_ocr = camera, index, camera_settings, use_ocr
        self.folder = Path(folder)
        self.cards = self.recog.CALIBRATION_CARDS                # five (T-0282): `calibrate` takes fewer, the service does not
        self.db, self.level_offset, self.xy_offset = None, lambda db: 0.0, lambda db: (0.0, 0.0)      # `db`: the connection to read from
        self._names: Names | None = None
        self._spelled: list | None = None
        self.photos = photos.Photos(self.folder)
        self._shot: tuple | None = None                          # `identify`'s last picture and calibration, until `photo` has it
        self._loaded: tuple | None = None                        # (file, calibration or None): read from the card once
        self.tunable = hasattr(camera, "for_height")
        self._before: dict = {}                                  # TUNED_KEYS as they were, while a calibration moves them (`tuning`)
        self._peaks: list = []                                   # each card's sharpest lens position, or None (`look`)

    def attach(self, db, level_offset, xy_offset) -> None:
        self.db, self.level_offset, self.xy_offset = db, level_offset, xy_offset
        row = self._row()
        if self.tunable and row is not None:                     # also of one that may not be used: still nearer than the drawing's
            kept = json.loads(row["settings"])
            self.camera.set(**{k: kept[k] for k in TUNED_KEYS if k in kept})

    def printing(self, scryfall_id: str) -> tuple[str, str, str] | None:
        """(name, set code, collector number) in the card data; None without it, or for an id it does not have."""
        row = None if self.index is None else self.index.row_of.get(scryfall_id)
        return None if row is None else tuple(str(self.index.records[row][k]) for k in ("name", "set", "collector_number"))

    def names(self) -> Names | None:
        """Every card's name in the card data (`decklist.Names`), made once; None without it."""
        if self._names is None and self.index is not None:
            self._names = Names(self.index.by_name)
        return self._names

    def spelled(self) -> list[tuple[str, str]]:
        """[(name as `decklist.plain` spells it, name)] of every card in the card data, made once; [] without it."""
        if self._spelled is None and self.index is not None:
            self._spelled = [(plain(name), name) for name in self.index.by_name]
        return self._spelled or []

    # ---- may it be used ----------------------------------------------------------------------------------------------

    # `status` and what it calls take a `db`: a request's own connection, on its own thread (`api.py`); None: the machine's.

    def settings(self, db=None) -> dict:
        """Everything a calibration depends on that can change without the picture showing it, as it stands now."""
        now, db = self.camera_settings(), db or self.db
        return {**{k: float(now[k]) for k in CAMERA_KEYS}, LEVEL_KEY: float(self.level_offset(db)),
                **dict(zip(OFFSET_KEYS, map(float, self.xy_offset(db))))}

    def _row(self, db=None) -> dict | None:
        cur = (db or self.db).execute("SELECT file, sha256, settings, stale, ts FROM service_station_cal")
        row = cur.fetchone()
        return row and dict(zip([d[0] for d in cur.description], row))

    def _calibration(self, row: dict):
        """The row's file, or None when it is missing, damaged, or of a format this `recog` does not read."""
        loaded = self._loaded                                    # read once: another thread may put a newer one there
        if loaded is None or loaded[0] != row["file"]:
            try:
                path = self.folder / row["file"]
                good = hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"]
                cal = self.recog.StationCalibration.load(path) if good else None
            except (OSError, ValueError, KeyError):
                cal = None
            self._loaded = loaded = (row["file"], cal)
        return loaded[1]

    def status(self, db=None) -> dict:
        """ICD-04 `CameraCalibration`: `calibrated`; `taken_at` when there is one; `why` and `changed` when not usable."""
        row = self._row(db)
        if row is None:
            return {"calibrated": False, "why": "not_taken"}
        out = {"calibrated": False, "taken_at": row["ts"]}
        if self._calibration(row) is None:
            return {**out, "why": "unreadable"}
        if row["stale"]:
            return {**out, "why": row["stale"]}
        then, now = json.loads(row["settings"]), {**self.settings(db), **self._before}      # what a calibration under way has moved is not a change
        changed = [k for k in now if then.get(k) is None or abs(then[k] - now[k]) > SAME_MM.get(k, 1e-6)]
        if changed:
            return {**out, "why": "settings", "changed": changed}
        return {**out, "calibrated": True}

    def why_not(self) -> str | None:
        return self.status().get("why")

    # ---- pictures ----------------------------------------------------------------------------------------------------

    def _vision(self, calibration=None):
        return self.recog.Vision(self.camera, self.index, self.use_ocr, station=calibration)

    def _asked(self, call):
        try:
            return call()
        except self.recog.CaptureError as err:
            if RETAKE in str(err):                               # kept, so a restart still knows: nothing is filed with it again
                with self.db:
                    self.db.execute("UPDATE service_station_cal SET stale = 'picture_size'")
            raise motion.SensorError("camera", err) from err
        except asyncio.CancelledError as err:
            raise motion.Cancelled("camera", err) from err

    def capture(self):
        return self._asked(self._vision().capture)

    def identify(self) -> dict:
        """ICD-06 section 2's record of the card in front of the camera. Only with card data and a usable calibration
        (`why_not`)."""
        if self.index is None:
            raise motion.SensorError("camera", ValueError("no card data to read a card with"))
        why = self.why_not()
        if why:
            raise motion.SensorError("camera", ValueError(f"no usable station calibration ({why})"))
        calibration, self._shot = self._calibration(self._row()), None
        vision = self._vision(calibration)
        take = vision.capture

        def capture():
            picture = take()
            self._shot = (picture, calibration)
            return picture
        vision.capture = capture                                 # `Vision.identify` reads what this returns
        return self._asked(vision.identify)

    def photo(self, record) -> str | None:
        """Keep the picture `identify` has just answered `record` for: its file's name (`photos.py`), or None. Never raises, and never
        gives one picture twice."""
        shot, self._shot = self._shot, None
        if shot is None:
            return None
        try:
            return self.photos.write(photos.cut(self.recog, self.index, *shot, record), record["outcome"] == "exact")
        except Exception:  # noqa: BLE001  a full card, a picture nothing can be made of: the card is filed without a photo
            photos.log.exception("a photo was not kept")
            return None

    # ---- a new one ---------------------------------------------------------------------------------------------------

    @contextlib.contextmanager
    def tuning(self):
        """Around a whole calibration. The camera is given the scale and the expected focus of a held card at the station's height as
        it is now; unless `keep` ends it, both go back to what they were, for the earlier calibration was taken with those."""
        self._peaks = []
        if not self.tunable:
            yield
            return
        now = self.camera_settings()
        self._before = {k: now[k] for k in TUNED_KEYS}
        try:
            self.camera.set(**self.camera.for_height(self.level_offset(self.db)))
            yield
        finally:
            if self._before:
                self.camera.set(**self._before)
                self._before = {}

    def look(self):
        """A picture of the card held for a calibration, at the expected focus; then the lens is moved to find where this card is
        sharpest (`focus.py`), and moved back. A card without a sharpest place is `settle_focus`'s to refuse: this one is still on the cup."""
        picture = self.capture()
        if self.tunable:
            import focus  # noqa: PLC0415  it needs OpenCV too
            at = self.camera_settings()
            measure = lambda p: focus.sharpness(p, at["px_per_mm"], self.recog.CARD_MM)      # noqa: E731
            sweep = focus.Sweep(at["lens_position"], measure(picture))
            try:
                while (position := sweep.next()) is not None:
                    self.camera.set(lens_position=position)
                    sweep.add(position, measure(self.capture()))
            finally:
                self.camera.set(lens_position=at["lens_position"])
            self._peaks.append(sweep.peak())
        return picture

    def settle_focus(self) -> None:
        """Set the lens to the mean of where the cards were sharpest. ValueError, in words a person can read, when one was not."""
        blind = [str(i + 1) for i, p in enumerate(self._peaks) if p is None]
        if blind:
            raise ValueError(f"the camera found no sharpest focus on card {' and '.join(blind)} of {len(self._peaks)}: "
                             "use cards with plenty of print on them and start again")
        self.camera.set(lens_position=sum(self._peaks) / len(self._peaks))

    def keep(self, empty, with_card: list, settings: dict, ts: str, job_id=None, focused=None) -> None:
        """Make the calibration and store it. `empty` and `with_card` are taken at one lens position and say where the card hangs;
        `focused` is the empty station once more after `settle_focus()`, and is the picture kept, since every card is read at that focus.
        (Moving the lens as far as a sweep does changes the picture's size by under 0.2 %, 0.1 mm at a card's end.) ValueError, in words a person can read, when `recog` refuses the pictures,
        there are fewer than `cards`, or the settings changed while they were taken; the old one then stays as it was."""
        if len(with_card) < self.cards:
            raise ValueError(f"{len(with_card)} pictures with a card, {self.cards} needed")
        if self.settings() != settings:
            raise ValueError("the camera's settings changed while the pictures were taken: take them again")
        cal = self.recog.calibrate(empty, with_card, settings["px_per_mm"], settings={"taken_at": ts, **settings})
        if focused is not None:
            x, y, w, h = cal.window
            cal.empty = focused[y:y + h, x:x + w].copy()
        self.folder.mkdir(parents=True, exist_ok=True)
        name = "station-" + "".join(c for c in ts if c.isdigit()) + ".npz"
        part = self.folder / ("part-" + name)
        cal.save(part)
        with open(part, "rb+") as f:
            digest = hashlib.sha256(f.read()).hexdigest()
            os.fsync(f.fileno())
        os.replace(part, self.folder / name)
        folder = os.open(self.folder, os.O_RDONLY)
        try:
            os.fsync(folder)                                     # the name too, before the row relies on it
        finally:
            os.close(folder)
        self._before = {}                                        # what the camera is set to stays
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO service_station_cal (one, file, sha256, settings, stale, ts, job_id) "
                            "VALUES (1, ?, ?, ?, NULL, ?, ?)", (name, digest, json.dumps(settings), ts, job_id))
        self._loaded = (name, cal)
        for old in [*self.folder.glob("station-*.npz"), *self.folder.glob("part-station-*.npz")]:
            if old.name != name:
                old.unlink(missing_ok=True)
