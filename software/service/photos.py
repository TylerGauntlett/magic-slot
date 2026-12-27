"""The machine's own photo of each card (ICD-04 section 2f, ICD-05 3.14; T-0454).

One JPEG per card, from its newest picture at the photo station, in `photos/` of the service's data folder. `service_photo` says which file
is which card's. A file has a name of its own that is never used again, so an address with that name in it (`url`) always means one picture.

**What a power cut leaves.** A file is on the disk before any row names it, the row is written in the transaction that places the card, and
files go only after a commit. So a cut leaves files that no row names, never a row whose picture is not there; `sweep` removes those files.

Only the machine's thread writes pictures and sweeps. A request reads one, or deletes the one of the card it has just written off.
A photo is a help to a person and never worth stopping the machine for: whatever goes wrong with one is logged, and the card has none.
"""
from __future__ import annotations

import logging
import os
import secrets
import shutil
from pathlib import Path

FOLDER = "photos"                                # beside the catalog, the index and the guide (ICD-06 section 5)
LONG_SIDE, QUALITY = 1000, 85                    # px and JPEG quality [assumed] ICD-04 2f: enough to read the collector line
FREE_MIN = 2 * 10 ** 9                           # [assumed] ICD-04 2f: bytes free on the card, under which only unsure readings keep a photo
PATH = "/api/v1/photos/{card}?v={version}"       # ICD-04 `photo_url`

log = logging.getLogger("card-catalog")


def url(card: int, file: str | None) -> dict:
    """`{"photo_url": …}` for an answer that lists the card, or nothing when it has no photo."""
    return {} if file is None else {"photo_url": PATH.format(card=card, version=file.removesuffix(".jpg"))}


def file_of(db, card: int | None) -> str | None:
    row = card and db.execute("SELECT file FROM service_photo WHERE card_id = ?", (card,)).fetchone()
    return row[0] if row else None


# ---- the picture -------------------------------------------------------------------------------------------------------

def _outline(recog, index, window, empty, place, record: dict):
    """The card's outline in the station's window, its own top first; None when nothing in it differs from the `empty` station. Recognition
    names two such outlines (ICD-06 section 1a, (b)) and the calibrated `place`: here the one that looks most like the printing it read. A
    card it could not name is taken as it hangs."""
    found = recog.locate_on_difference(window, empty)
    rows = [row for row in index.by_name.get(record["name"], ()) if index.records[row]["id"] == record["id"]]
    if not rows:
        return found[-1] if found else None                      # the larger of the two, so that a dark border is not cut off
    either_way = [turned for quad in (*found, place) for turned in (quad, quad[[2, 3, 0, 1]])]
    return min(either_way, key=lambda quad: recog.hamming(recog.hash_card(recog.warp(window, quad)), index.hashes[rows]).min())


def _long(quad) -> float:
    return float(max(((quad[3] - quad[0]) ** 2).sum(), ((quad[2] - quad[1]) ** 2).sum()) ** 0.5)


def _shrunk(picture, f: float):
    import cv2  # noqa: PLC0415
    return picture if f >= 1.0 else cv2.resize(picture, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)


def cut(recog, index, picture, calibration, record: dict) -> bytes:
    """The JPEG: the card upright and straight, or the whole picture when no card is found in it. `record`: ICD-06 section 2's."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    f = min(1.0, LONG_SIDE / _long(calibration.place))           # smaller first: quicker, and a warp does not average
    window = _shrunk(calibration.crop(picture), f)
    quad = _outline(recog, index, window, _shrunk(calibration.empty, f), calibration.place * f, record)
    if quad is None:
        out = _shrunk(picture, LONG_SIDE / max(picture.shape[:2]))
    else:
        h, w = min(LONG_SIDE, round(_long(quad))), round(float(((quad[1] - quad[0]) ** 2).sum() ** 0.5))
        to = np.array([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]], np.float32)
        out = cv2.warpPerspective(window, cv2.getPerspectiveTransform(quad.astype(np.float32), to), (w, h), flags=cv2.INTER_LINEAR)
    good, jpeg = cv2.imencode(".jpg", out, [cv2.IMWRITE_JPEG_QUALITY, QUALITY])
    if not good:
        raise ValueError("the picture could not be written as a JPEG")
    return jpeg.tobytes()


# ---- the files ---------------------------------------------------------------------------------------------------------

class Photos:
    """The folder of the files."""

    def __init__(self, folder: Path):
        self.folder = Path(folder) / FOLDER

    def write(self, jpeg: bytes, sure: bool) -> str | None:
        """The new file's name, once it is on the disk. `sure`: the printing is certain, so with little space left it is not kept."""
        self.folder.mkdir(parents=True, exist_ok=True)
        if sure and shutil.disk_usage(self.folder).free < FREE_MIN:
            return None
        name = secrets.token_hex(8) + ".jpg"
        with open(self.folder / name, "xb") as f:
            f.write(jpeg)
            f.flush()
            os.fsync(f.fileno())
        folder = os.open(self.folder, os.O_RDONLY)
        try:
            os.fsync(folder)
        finally:
            os.close(folder)
        return name

    def read(self, file: str) -> bytes:
        return (self.folder / file).read_bytes()

    def delete(self, file: str | None) -> None:
        if file is not None:
            try:
                (self.folder / file).unlink(missing_ok=True)
            except OSError as err:                               # the next sweep tries again
                log.warning("a photo could not be deleted: %s", err)

    def sweep(self, db, whole: bool = True) -> None:
        """On the machine's thread, between two transactions: every file goes that no card, no card in flight and no reading of an open
        re-verify has. `whole`: first the rows of cards that left the catalog and of files that are gone, which one card's move cannot make."""
        try:
            there = set(os.listdir(self.folder)) if self.folder.is_dir() else set()
        except OSError as err:
            log.warning("the photos could not be listed: %s", err)
            return
        rows = () if not whole else db.execute("SELECT card_id, file, EXISTS (SELECT 1 FROM move_log m WHERE m.card_id = p.card_id AND m.kind = 'remove') "
                          "FROM service_photo p").fetchall()     # a card that left is not used again (ICD-05 3.7)
        gone = [(card,) for card, file, left in rows if left or file not in there]
        if gone:
            with db:
                db.executemany("DELETE FROM service_photo WHERE card_id = ?", gone)
        used = {file for file, in db.execute("SELECT file FROM service_photo UNION SELECT photo FROM service_inflight "
                                             "UNION SELECT photo FROM service_reverify_read")}
        for file in there - used:
            self.delete(file)
