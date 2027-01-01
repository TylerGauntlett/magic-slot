"""Card recognition prototype (T-0017): photo -> card outline -> perceptual hash -> OCR cross-check.

Pure functions plus an Index class. Needs numpy, OpenCV and the `tesseract` program.
Nothing here has seen a real photograph; see README.md for what the numbers do and do not show.
"""
import json
import re
import subprocess
from dataclasses import dataclass, field

import cv2
import numpy as np

# ---------------------------------------------------------------- the failure rule (ICD-06 section 2, T-0181)

class CaptureError(Exception):
    """The picture could not be taken, or what came back is not a picture (ICD-06 section 2, "When it fails").

    This is never an identification. The service stops in FAULT with cause `sensor_failed` (sensor `camera`) and the
    card still held, as it does for any of the Pi's own sensors (T-0156); it never sends the card to the reject tray.
    `Vision.identify` raises it for anything the camera raises; `Index.identify` raises it for an input that is not
    a picture, so a broken frame cannot turn into `outcome: "none"` unseen."""


MIN_PICTURE_SIDE = 64               # px; a frame smaller than this is not a photograph of the station [assumed]
RECOGNITION_FAILED = "recognition failed"   # `reason` prefix when the pipeline raised on a good picture


def check_picture(img):
    """Raise CaptureError unless `img` is a picture recognition can read: an H x W x 3 uint8 (BGR) array, each side
    at least MIN_PICTURE_SIDE. A dark or empty picture IS a picture (lights off, no card): it identifies as "none"."""
    if img is None:
        raise CaptureError("no picture (None)")
    if not isinstance(img, np.ndarray):
        raise CaptureError(f"not a picture: {type(img).__name__}")
    if img.dtype != np.uint8:
        raise CaptureError(f"not an 8-bit picture: dtype {img.dtype}")
    if img.ndim != 3 or img.shape[2] != 3:
        raise CaptureError(f"not a 3-channel colour picture: shape {img.shape}")
    if min(img.shape[:2]) < MIN_PICTURE_SIDE:
        raise CaptureError(f"picture too small: {img.shape[1]} x {img.shape[0]} px")
    return img


# Canonical card image: the size of Scryfall's "normal" JPG (488 x 680), so a reference image needs no resampling.
CANON_W, CANON_H = 488, 680
HASH_SIDE = 16                      # 16 x 16 low-frequency DCT terms -> 256-bit hash
HASH_BITS = HASH_SIDE * HASH_SIDE
_POPCOUNT = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint16)

# Tuning values. All [assumed]: set on synthetic cards, to be re-set on real photographs (B-001).
MAX_NAME_DISTANCE = 70              # best match further than this (of 256 bits) -> no identification
AMBIGUOUS_MARGIN = 24               # other names within this of the best -> name not trusted
BORDER_FRACTION = 0.045             # black border as a share of card width, for the "found the inner frame" guess
# Where the collector line sits on a canonical card, as fractions (x0, y0, x1, y1). [assumed] modern frame.
COLLECTOR_BOX = (0.035, 0.925, 0.50, 0.985)

# The printing decision (T-0073). None of these was set by looking at test photos.
REQUIRE_SET_CODE = True             # a printing is confirmed only by its whole line: collector number AND set code
# Frames that print "number, set code" at the bottom left. Older frames print no set code there. Checked by T-0101's
# reads of Scryfall scans: 2015 frame, set code read beside 492 of 659 numbers read; 2003, 0 of 71; 1997, 0 of 3;
# 1993, no number read in 90 cards [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47607450391,
# 2026-12-06]. "future" had no card read: still [assumed].
SET_CODE_FRAMES = ("2015", "future")
# Sets whose cards are reprints numbered afresh by Scryfall while the card itself prints some other set's line
# (Mystery Booster, The List of Un-cards). Their printed line cannot be derived from the data, so they rival every
# printing. A set that belongs here and is missing is the way this rule can still report a wrong printing as certain.
# Checked in CI by `renumber_audit.py` (T-0101), which fails the build if a set it finds is missing:
#   - `ulst`: shown renumbered, 6 reads of the source's line, 0 of its own (`ulst 42` prints `072/096 UND`);
#   - `prw2`, `prwk`, `pwor`: copies of earlier cards under new numbers whose line could not be read: listed to fail safe;
#   - `cmb1`, `cmb2`: playtest cards, line not readable; kept, failing safe;
#   - `mb2`: read as numbered (7 own reads, 0 of a source) yet kept, failing safe (judgment call in T-0101);
#   - `mb1`, `fmb1`: not in the eligible population of the Default Cards file read; kept, harmless.
#   [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47607450391, 2026-12-06]
RENUMBERED_SETS = ("mb1", "fmb1", "mb2", "cmb1", "cmb2", "ulst", "prw2", "prwk", "pwor")
# Set types whose cards are not taken at their word even when the number looks ordinary. [assumed]
PROMO_SET_TYPES = ("promo", "memorabilia")


def phash(gray):
    """256-bit perceptual hash of a greyscale image, as 32 bytes."""
    small = cv2.resize(gray, (64, 64), interpolation=cv2.INTER_AREA).astype(np.float32)
    low = cv2.dct(small)[:HASH_SIDE, :HASH_SIDE].flatten()
    bits = low > np.median(low[1:])          # skip the DC term when taking the median
    return np.packbits(bits)


def hash_card(canon_bgr):
    """Hash of a canonical card image. The border is cropped off so border colour and glare at the edge matter less."""
    g = cv2.cvtColor(canon_bgr, cv2.COLOR_BGR2GRAY)
    m = int(CANON_W * 0.06)
    return phash(g[m:-m, m:-m])


def hamming(h, table):
    """Hamming distance from one hash (32 bytes) to every row of a table (N x 32 bytes). numpy 2 counts bits in
    64-bit words (T-0237); older numpy uses a byte table. Same values."""
    if _BITWISE_COUNT and table.flags.c_contiguous and table.shape[1] % 8 == 0:
        h = np.ascontiguousarray(h, np.uint8)
        return np.bitwise_count(table.view(np.uint64) ^ h.view(np.uint64)).sum(axis=1, dtype=np.uint16)
    return _POPCOUNT[np.bitwise_xor(table, h)].sum(axis=1)


_BITWISE_COUNT = hasattr(np, "bitwise_count")


def locate(photo_bgr, card_px=None):
    """Find the card in a photo. Returns a list of candidate quads (4 x 2 float32, portrait, clockwise from top-left).

    The card is assumed to be the largest region that differs from the background, where the background is
    whatever colour the image corners have. Two candidates come back: the region itself, and the region grown
    by the border width, for the case where a black border vanished into a black background.

    The closing and opening kernel is a fortieth of the picture's short side, at least 9 px and always odd: an even
    one puts the outline 2 px right and down of the card (T-0282, T-0315).

    `card_px` (short, long): the card's size when it is known. A dark band across a card, the line between its picture and its text,
    can part it in two; the parts are then taken together, as long as they do not make more than a card (T-0548).
    """
    g = cv2.cvtColor(photo_bgr, cv2.COLOR_BGR2GRAY)
    g = cv2.GaussianBlur(g, (0, 0), 3)
    h, w = g.shape
    k = max(8, min(h, w) // 40) | 1
    corners = np.concatenate([g[:k, :k].ravel(), g[:k, -k:].ravel(), g[-k:, :k].ravel(), g[-k:, -k:].ravel()])
    bg = float(np.median(corners))
    mask = (np.abs(g.astype(np.float32) - bg) > 18).astype(np.uint8) * 255
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (k, k))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return []
    c = max(contours, key=cv2.contourArea)
    if cv2.contourArea(c) < 0.05 * h * w:
        return []
    rect = cv2.minAreaRect(c)
    if card_px is not None:
        parts = [p for p in contours if cv2.contourArea(p) >= 0.05 * h * w]
        both = cv2.minAreaRect(np.concatenate(parts))
        if min(both[1]) <= 1.05 * card_px[0] and max(both[1]) <= 1.05 * card_px[1]:
            rect = both
    (cx, cy), (rw, rh), ang = rect
    out = []
    for grow in (0.0, BORDER_FRACTION):
        short = min(rw, rh)
        add = 2 * grow * short / (1 - 2 * grow)
        box = cv2.boxPoints(((cx, cy), (rw + add, rh + add), ang))
        out.append(_portrait(box))
    return out


def locate_on_difference(photo_bgr, empty_bgr, max_side=1000, card_px=None):
    """`locate`'s rule run on |photo - empty station|, the empty picture scaled to the photo's brightness (ICD-06
    section 1a, "How the card is found", (b)). Both pictures are the same size. The difference is found on a copy at
    most `max_side` px on its long side and the outlines scaled back, so a 30 px/mm photograph costs what a small one
    does. Returns `locate`'s two candidates, or [] when nothing in the window differs from the empty station. `card_px` as for
    `locate`, in the photo's pixels."""
    g = cv2.cvtColor(photo_bgr, cv2.COLOR_BGR2GRAY)
    e = cv2.cvtColor(empty_bgr, cv2.COLOR_BGR2GRAY)
    f = min(1.0, max_side / max(g.shape))
    if f < 1.0:
        g = cv2.resize(g, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
        e = cv2.resize(e, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    g, e = g.astype(np.float32), e.astype(np.float32)
    h, w = g.shape
    k = max(8, min(h, w) // 40)
    corners = ((slice(0, k), slice(0, k)), (slice(0, k), slice(-k, None)), (slice(-k, None), slice(0, k)),
               (slice(-k, None), slice(-k, None)))
    gain = float(np.median([g[c].mean() / max(1.0, e[c].mean()) for c in corners]))
    d = np.clip(np.abs(g - gain * e), 0, 255).astype(np.uint8)
    return [q / f for q in locate(cv2.cvtColor(d, cv2.COLOR_GRAY2BGR), None if card_px is None else np.array(card_px) * f)]


# ---------------------------------------------------------------- the station calibration (ICD-06 section 1a, T-0237)

CARD_MM = (63.5, 88.9)              # the larger design card, short x long (ICD-06 section 1) [assumed] until B-004
STATION_TOLERANCE_MM = 1.45         # the card sits within this of its calibrated place, each way (ICD-06 section 1)
STATION_MARGIN_MM = (5.13, 5.88)    # window round the calibrated place: gap + 2.5 mm of wall, across x along
CALIBRATION_CARDS = 5               # pictures with a card a calibration is made from, at least (T-0282)
STATION_GRID = 5                    # 5 x 5 card outlines, out to the tolerance each way, offered to the hash search
CALIBRATION_CUT_MM = 1.5            # a card seen with more than this of doubt where its middle lies is not counted (T-0548) [assumed]
CALIBRATION_FORMAT = 1
# What a calibration record holds, in the order ICD-06 section 1a's "The station calibration record" table lists
# them; `test_icd06.py` holds the two equal. `settings` keys the service fills at calibration and compares before use.
CALIBRATION_FIELDS = ("format", "frame", "window", "place", "tolerance_px", "grid", "empty", "settings")
CALIBRATION_SETTINGS = ("taken_at", "px_per_mm", "exposure_us", "gain", "lens_position", "level_offset_mm",
                        "station_dx_mm", "station_dy_mm")


def _quad_from_rect(cx, cy, w, h, ang):
    return _portrait(cv2.boxPoints(((cx, cy), (w, h), ang)))


@dataclass
class StationCalibration:
    """Where the card sits in the station's picture and what the station looks like without it (ICD-06 section 1a).

    frame         (height, width) of the camera picture the calibration was taken from
    window        (x, y, width, height) px in that picture: the card's place plus STATION_MARGIN_MM (gap + wall)
    place         the card's calibrated outline, 4 x 2 px in window coordinates, `_portrait` order
    tolerance_px  how far the card may sit off `place`, each way (STATION_TOLERANCE_MM at the station's px/mm)
    grid          outlines per side of the grid offered to the hash search (5: 25 places)
    empty         the window of a picture of the station with the head parked there and no card (uint8 BGR)
    settings      what the picture was taken with (CALIBRATION_SETTINGS); the service retakes the calibration when
                  any of them changes, recog only reads `px_per_mm`
    """
    frame: tuple
    window: tuple
    place: np.ndarray
    tolerance_px: float
    empty: np.ndarray
    grid: int = STATION_GRID
    settings: dict = field(default_factory=dict)
    format: int = CALIBRATION_FORMAT

    def __post_init__(self):
        self.frame = tuple(int(v) for v in self.frame)
        self.window = tuple(int(v) for v in self.window)
        self.place = np.asarray(self.place, np.float32).reshape(4, 2)
        x, y, w, h = self.window
        if self.empty.shape[:2] != (h, w):
            raise ValueError(f"empty picture is {self.empty.shape[1]} x {self.empty.shape[0]}, window {w} x {h}")

    # ---- use
    def crop(self, picture):
        """The window of a picture as captured. A picture already cut to the window passes as it is. Any other size
        means the camera's mode changed since calibration: CaptureError (the service stops; retake the calibration),
        never an identification of the wrong part of the picture."""
        x, y, w, h = self.window
        if picture.shape[:2] == self.frame:
            return picture[y:y + h, x:x + w]
        if picture.shape[:2] == (h, w):
            return picture
        raise CaptureError(f"picture is {picture.shape[1]} x {picture.shape[0]} px; the station calibration was taken "
                           f"at {self.frame[1]} x {self.frame[0]}: retake the calibration")

    def places(self):
        """(a): the calibrated place and the places round it, a grid out to the tolerance each way."""
        steps = np.linspace(-self.tolerance_px, self.tolerance_px, self.grid) if self.grid > 1 else [0.0]
        return [self.place + np.array([dx, dy], np.float32) for dx in steps for dy in steps]

    def candidates(self, window_bgr):
        """Every outline the hash search tries: (a) the grid of places, then (b) what differs from the empty station."""
        return self.places() + locate_on_difference(window_bgr, self.empty)

    # ---- storage
    def save(self, path):
        np.savez_compressed(path, format=self.format, frame=np.array(self.frame), window=np.array(self.window),
                            place=self.place, tolerance_px=self.tolerance_px, grid=self.grid, empty=self.empty,
                            settings=json.dumps(self.settings))

    @classmethod
    def load(cls, path):
        z = np.load(path, allow_pickle=False)
        if int(z["format"]) != CALIBRATION_FORMAT:
            raise ValueError(f"station calibration format {int(z['format'])}; this code reads {CALIBRATION_FORMAT}")
        return cls(tuple(z["frame"]), tuple(z["window"]), z["place"], float(z["tolerance_px"]), z["empty"],
                   int(z["grid"]), json.loads(str(z["settings"])))


def calibrate(empty, with_card, px_per_mm, tolerance_mm=STATION_TOLERANCE_MM, margin_mm=STATION_MARGIN_MM,
              grid=STATION_GRID, settings=None):
    """Make a StationCalibration from pictures as captured: `empty`, the station with the head parked and no card,
    and `with_card`, pictures of a card held there (any cards, picked up afresh each time; the service takes
    CALIBRATION_CARDS or more, fewer are accepted for tests). The place is the card's size at `px_per_mm`, centred and
    turned as the mean of where the difference from `empty` puts each card: cards hang anywhere in the tolerance, and
    the mean of five misses the grid's span about one time in 50, the median of three four times in ten
    (`lanes/vision/BACKGROUND-SWEEP.md` section 11).

    A card's black parts do not differ from the dark station, so a card that is dark at one end is found short, and its middle
    up to 8 mm off (T-0548). The card's size tells: a picture that shows too little of its card is left out of the mean, provided
    what it shows lies where the card belongs. More than half of the pictures must show a whole card.

    Raises ValueError, in words for the person at the machine, if a card is not found, if too many are too dark, or if one is found
    further from the others than two cards inside the tolerance can be: a mean would carry that mistake into the place."""
    check_picture(empty)
    H, W = empty.shape[:2]
    cw, ch = CARD_MM[0] * px_per_mm, CARD_MM[1] * px_per_mm
    rects = []
    for pic in with_card:
        check_picture(pic)
        if pic.shape != empty.shape:
            raise ValueError("pictures with a card must be the size of the empty one")
        quads = locate_on_difference(pic, empty, card_px=(cw, ch))
        if not quads:
            raise ValueError("no card found against the empty station")
        rects.append(cv2.minAreaRect(quads[0]))
    # Which way the cards lie comes from the one seen largest: half a card is wider than it is long.
    _, (rw, rh), lie = max(rects, key=lambda r: r[1][0] * r[1][1])
    lie -= 90 if rw > rh else 0                       # the turn of a rectangle with its long side as height
    found, short = [], []
    for (x, y), (rw, rh), ang in rects:
        quarters = round((ang - lie) / 90)
        across, along = (rh, rw) if quarters % 2 else (rw, rh)
        found.append((x, y, ang - 90 * quarters))
        # How far the middle of what is seen may lie from the card's: half of what is missing. A black border always is.
        border = 2 * BORDER_FRACTION * cw
        short.append((max(0.0, cw - border - across) / 2, max(0.0, ch - border - along) / 2, across, along))
    whole = [i for i, s in enumerate(short) if max(s[:2]) <= CALIBRATION_CUT_MM * px_per_mm]
    if 2 * len(whole) <= len(found):
        raise ValueError(f"{len(found) - len(whole)} of {len(found)} cards are too dark at one end to show where they lie: "
                         "use cards with a light text box")
    mid = np.median([found[i][:2] for i in whole], axis=0)
    turn = np.radians(lie)
    axes = np.array([[np.cos(turn), np.sin(turn)], [-np.sin(turn), np.cos(turn)]])        # across the card, along it
    for i, f in enumerate(found):
        d = np.abs(axes @ (np.array(f[:2]) - mid)) / px_per_mm
        off, wrong = float(d.max()), False
        for k, card in enumerate((cw, ch)):
            if short[i][k] <= CALIBRATION_CUT_MM * px_per_mm:
                wrong |= bool(d[k] > 2 * tolerance_mm + 0.5)      # 0.5 mm: how finely the difference places a card
            else:                                     # seen short this way: what is seen must lie where a card can
                wrong |= bool(d[k] + (short[i][k + 2] - card) / 2 / px_per_mm > tolerance_mm + 0.5)
        if wrong:
            raise ValueError(f"card in picture {i + 1} found {off:.1f} mm from the others: take the pictures again")
    found = [found[i] for i in whole]
    cx, cy = (float(np.mean([f[i] for f in found])) for i in range(2))
    # A turn and the same turn plus 180 degrees are one outline. At the station the card's long side runs along the
    # sensor's, so turns fall either side of the +-90 seam and a plain mean of +89 and -89 would lay the card across.
    ang = found[0][2] + float(np.mean([(f[2] - found[0][2] + 90) % 180 - 90 for f in found]))
    place = _quad_from_rect(cx, cy, cw, ch, ang)
    outer = _quad_from_rect(cx, cy, cw + 2 * margin_mm[0] * px_per_mm, ch + 2 * margin_mm[1] * px_per_mm, ang)
    x0, y0 = np.floor(outer.min(axis=0)).astype(int)
    x1, y1 = np.ceil(outer.max(axis=0)).astype(int)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    s = dict(settings or {})
    s["px_per_mm"] = float(px_per_mm)
    return StationCalibration((H, W), (x0, y0, x1 - x0, y1 - y0), place - np.array([x0, y0], np.float32),
                              tolerance_mm * px_per_mm, empty[y0:y1, x0:x1].copy(), grid, s)


def _portrait(box):
    """Order 4 corner points clockwise starting top-left, with the long side vertical."""
    box = np.array(box, dtype=np.float32)
    s = box.sum(axis=1)
    d = box[:, 0] - box[:, 1]
    tl, br = box[np.argmin(s)], box[np.argmax(s)]
    tr, bl = box[np.argmax(d)], box[np.argmin(d)]
    q = np.array([tl, tr, br, bl], dtype=np.float32)
    if np.linalg.norm(q[1] - q[0]) > np.linalg.norm(q[3] - q[0]):      # landscape: rotate the labelling
        q = np.roll(q, -1, axis=0)
    return q


def warp(photo_bgr, quad, flip=False, scale=1):
    """Cut the card out of the photo as a canonical image (scale > 1 keeps more detail, for OCR)."""
    w, h = CANON_W * scale, CANON_H * scale
    dst = np.array([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]], dtype=np.float32)
    if flip:
        quad = np.roll(quad, 2, axis=0)
    m = cv2.getPerspectiveTransform(quad, dst)
    return cv2.warpPerspective(photo_bgr, m, (w, h), flags=cv2.INTER_AREA if scale == 1 else cv2.INTER_LINEAR)


def ocr_collector_line(card_bgr):
    """Read the collector line of an upright card image. Returns upper-case text, or '' if tesseract fails."""
    h, w = card_bgr.shape[:2]
    x0, y0, x1, y1 = COLLECTOR_BOX
    crop = cv2.cvtColor(card_bgr[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)], cv2.COLOR_BGR2GRAY)
    target_h = 150                                   # two text lines of about 30 px each
    f = target_h / crop.shape[0]
    crop = cv2.resize(crop, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)
    crop = cv2.normalize(crop, None, 0, 255, cv2.NORM_MINMAX)
    _, bw = cv2.threshold(crop, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)   # white text on black -> black on white
    bw = cv2.copyMakeBorder(bw, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
    ok, png = cv2.imencode(".png", bw)
    try:
        r = subprocess.run(
            ["tesseract", "stdin", "stdout", "--psm", "6", "-l", "eng",
             "-c", "tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/ "],
            input=png.tobytes(), capture_output=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return r.stdout.decode("utf-8", "ignore").upper()


# Characters tesseract swaps in small print. Both the OCR text and the set code are folded through this table
# before comparing, so "SBO" still matches set "sb0". Two set codes that differ only by such a swap become
# indistinguishable here; identify() then finds two winners and sends the card to review.
_FOLD = str.maketrans("OQDILSBZG", "000115826")


def collector_score(text, set_code, number):
    """How well OCR text supports one printing.

    2 = collector number and set code both read, 1 = number only, 0 = number not read (the set code alone is
    never enough: three characters turn up by chance in misread text far more often than a whole number does).
    """
    tokens = re.findall(r"[A-Z0-9]+", text)
    num = number.upper().lstrip("0") or "0"
    if not any((t.lstrip("0") or "0") == num for t in tokens):
        return 0
    code = set_code.upper().translate(_FOLD)
    has_set = any(code in t.translate(_FOLD) for t in tokens)
    return 1 + int(has_set)


@dataclass(frozen=True)
class PrintedLine:
    """What a printing prints in its collector line, as far as Scryfall's data can tell.

    number  the printed collector number without leading zeros, or None when it cannot be derived
    sets    set codes the card may print (lower case); empty when this frame prints no set code
    plain   True when the data gives no reason to doubt that the card prints exactly its own number and set
    """
    number: str = None
    sets: tuple = ()
    plain: bool = False


def printed_line(rec):
    """Derive the printed collector line of one printing from Scryfall's fields. The rule (T-0073):

    1. Number. Scryfall's `collector_number` is its own label, not always what is printed: a prerelease card is
       `243s` and prints 243; a card from The List is `MM3-75` and prints 075 with set code MM3. So: take the text
       after the last "-", then its first run of digits, without leading zeros. No digits, or a set in
       RENUMBERED_SETS, means the printed number is unknown.
    2. Set codes that may be printed: Scryfall's `set`; the same without a leading "p" when the code has four or
       more characters (promo sets are named after their parent: `pxln` prints XLN); and the text before the "-"
       in the number (`MM3-75`). Frames outside SET_CODE_FRAMES print no set code at the bottom left: none.
    3. Plain. A printing is taken at its word only if `promo` is false, `promo_types` is empty, `variation` is
       false, `set_type` is not promo or memorabilia, and the number is digits only.

    A record without these fields (stand-in cards) is treated as an ordinary modern printing.
    """
    cn = str(rec.get("collector_number", ""))
    code = str(rec.get("set", "")).lower()
    m = re.search(r"\d+", cn.rsplit("-", 1)[-1])
    number = (m.group().lstrip("0") or "0") if m and code not in RENUMBERED_SETS else None
    sets = [code]
    if len(code) >= 4 and code.startswith("p"):
        sets.append(code[1:])
    if "-" in cn:
        prefix = cn.rsplit("-", 1)[0].lower()
        if prefix.isalnum() and len(prefix) >= 3:
            sets.append(prefix)
    if str(rec.get("frame") or "2015") not in SET_CODE_FRAMES:
        sets = []
    plain = (not rec.get("promo") and not rec.get("promo_types") and not rec.get("variation")
             and rec.get("set_type") not in PROMO_SET_TYPES and cn.isdigit() and code not in RENUMBERED_SETS)
    return PrintedLine(number, tuple(dict.fromkeys(sets)), plain)


def lines_differ(a, b, set_read=True):
    """True only when two printings provably print different collector lines.

    Different known numbers differ. The same number differs only between two plain printings: when their set
    codes differ (after folding the characters OCR swaps), or when one prints a set code and the other's frame
    prints none. `set_read=False` (only a number was read) leaves numbers as the only difference. Anything
    unknown is not a difference.
    """
    if a.number is None or b.number is None:
        return False
    if a.number != b.number:
        return True
    if not (set_read and a.plain and b.plain):
        return False
    if not a.sets or not b.sets:
        return bool(a.sets) != bool(b.sets)
    return a.sets[0].upper().translate(_FOLD) != b.sets[0].upper().translate(_FOLD)


def line_score(text, line):
    """How well OCR text supports a printed line: 2 = number and a set code, 1 = number only, 0 = number not read."""
    if line.number is None:
        return 0
    best = 0
    for code in line.sets or ("",):
        if code:
            best = max(best, collector_score(text, code, line.number))
        else:
            best = max(best, min(1, collector_score(text, "\x00", line.number)))
    return best


@dataclass
class Evidence:
    """What was measured from one photo, before any decision. `Index.decide` turns it into a Result."""
    found: bool = False
    distance: int = None         # hash distance of the nearest reference image
    row: int = None              # its row in the index
    distances: object = None     # hash distance to every row
    ocr_text: str = None         # None: OCR was not run
    timings: dict = field(default_factory=dict)


# ICD-06 section 2's record, field for field, in its order. `Result.record()` returns exactly these keys; the CLI
# prints them with `photo` in front; `test_icd06.py` holds this tuple equal to the document's table.
RECORD_FIELDS = ("outcome", "id", "name", "set", "collector_number", "confident", "name_confident", "confidence",
                 "reason", "candidates", "hash_distance", "seconds")


@dataclass
class Result:
    card_id: str = None          # Scryfall card id of the printing (best guess), or None. Record field `id`
    name: str = None
    set: str = None              # set code of card_id's printing (filled by Index.decide)
    collector_number: str = None  # its collector number
    confident: bool = False      # the printing is certain. False -> send to the review queue
    name_confident: bool = False  # the card name is certain, whether or not the printing is
    candidates: list = field(default_factory=list)   # ids the printing may be, best first; [card_id] when confident
    confidence: float = 0.0      # 0..1; only a ranking aid, not a probability
    reason: str = ""             # why it was or was not trusted
    distance: int = None         # hash distance of the chosen printing. Record field `hash_distance`
    ocr_text: str = ""
    timings: dict = field(default_factory=dict)   # seconds per step. Record field `seconds` is their sum

    @property
    def outcome(self):
        """ICD-06's word for the result: "exact", "name_only" or "none"."""
        return "exact" if self.confident else "name_only" if self.name_confident else "none"

    def record(self):
        """ICD-06 section 2's record: plain JSON-ready values under the document's field names (RECORD_FIELDS)."""
        return {"outcome": self.outcome, "id": self.card_id, "name": self.name, "set": self.set,
                "collector_number": self.collector_number, "confident": bool(self.confident),
                "name_confident": bool(self.name_confident), "confidence": float(self.confidence),
                "reason": self.reason, "candidates": list(self.candidates),
                "hash_distance": None if self.distance is None else int(self.distance),
                "seconds": round(float(sum(self.timings.values())), 3)}


class Index:
    """Reference hashes for every printing, with the fields needed to tell printings apart."""

    def __init__(self, records, hashes):
        self.records = records                       # list of dicts: id, name, set, collector_number (+ LINE_FIELDS)
        self.hashes = np.asarray(hashes, dtype=np.uint8).reshape(-1, HASH_BITS // 8)
        self.by_name = {}
        self.row_of = {}                             # Scryfall id -> its first row (a double-faced card has two)
        self._lines = None                           # row -> PrintedLine, filled on demand
        for i, r in enumerate(records):
            self.by_name.setdefault(r["name"], []).append(i)
            self.row_of.setdefault(r["id"], i)

    def save(self, path):
        np.savez_compressed(path, hashes=self.hashes, records=json.dumps(self.records))

    @classmethod
    def load(cls, path):
        z = np.load(path, allow_pickle=False)
        return cls(json.loads(str(z["records"])), z["hashes"])

    def measure(self, photo_bgr, use_ocr=True, station=None):
        """Find the card, hash it, search the index and (optionally) read the collector line. No decision.

        With a `station` (StationCalibration) the picture is cut to its window and the card is looked for at the
        calibrated places and against the empty station (ICD-06 section 1a); without one, `locate` on the whole
        picture, as for a scan or a picture with plain background round the card."""
        import time
        t0 = time.perf_counter()
        ev = Evidence()
        small, f = None, 1.0
        if station is not None:
            photo_bgr = station.crop(photo_bgr)
            quads = station.candidates(photo_bgr)
            # Hash from a copy shrunk once to about the canonical card's size: 54 outlines warped from a 30 px/mm
            # picture cost 9 ms each, from the copy under 1 ms (T-0237). OCR still reads the full picture.
            short = min(np.linalg.norm(station.place[1] - station.place[0]), np.linalg.norm(station.place[3] - station.place[0]))
            f = min(1.0, 1.5 * CANON_W / max(1.0, short))
            if f < 1.0:
                small = cv2.resize(photo_bgr, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
        else:
            quads = locate(photo_bgr)
        t1 = time.perf_counter()
        ev.timings["locate"] = t1 - t0
        if not quads:
            return ev
        best = None                                   # (distance, row, quad, flip, all distances)
        for q in quads:
            for flip in (False, True):
                src = photo_bgr if small is None else small
                d = hamming(hash_card(warp(src, q * f, flip)), self.hashes)
                i = int(np.argmin(d))
                if best is None or d[i] < best[0]:
                    best = (int(d[i]), i, q, flip, d)
        ev.distance, ev.row, quad, flip, ev.distances = best
        ev.found = True
        t2 = time.perf_counter()
        ev.timings["hash"] = t2 - t1
        if use_ocr and ev.distance <= MAX_NAME_DISTANCE:
            ev.ocr_text = ocr_collector_line(warp(photo_bgr, quad, flip, scale=3))
        ev.timings["ocr"] = time.perf_counter() - t2
        return ev

    def identify(self, photo_bgr, use_ocr=True, rule="honest", station=None):
        """ICD-06 section 2. Picture in, Result out; `Result.record()` is the document's record. On the machine,
        `station` is the stored StationCalibration (ICD-06 section 1a); a picture of another size than the one it was
        taken at raises CaptureError, as a failed capture does.

        Raises CaptureError, and only that, when `photo_bgr` is not a picture (check_picture). For every picture it
        returns: when unsure, `outcome` "name_only" or "none" with a `reason`; and if the pipeline itself raises on a
        good picture (a bug, a broken OCR install), "none" with `reason` starting RECOGNITION_FAILED, so the card goes
        to the reject tray and a person sees why."""
        check_picture(photo_bgr)
        if station is not None:
            station.crop(photo_bgr)                   # a size mismatch is a CaptureError, not "recognition failed"
        try:
            return self.decide(self.measure(photo_bgr, use_ocr, station), rule)
        except Exception as e:                       # not BaseException: a cancellation still reaches the caller
            return Result(reason=f"{RECOGNITION_FAILED}: {type(e).__name__}: {e}")

    def _line(self, j):
        if self._lines is None:
            self._lines = {}
        if j not in self._lines:
            self._lines[j] = printed_line(self.records[j])
        return self._lines[j]

    def decide(self, ev, rule="honest"):
        """Turn evidence into a Result (see _decide), with the chosen printing's set and collector number filled in."""
        res = self._decide(ev, rule)
        if res.card_id is not None and res.card_id in self.row_of:
            rec = self.records[self.row_of[res.card_id]]
            res.set, res.collector_number = rec.get("set"), rec.get("collector_number")
        return res

    def _decide(self, ev, rule="honest"):
        """Turn evidence into a Result.

        rule "honest" (T-0073, the default): the hash gives the name; the printing is certain only when the whole
        collector line was read, it belongs to a printing that also looks like the photo, and no other printing
        that looks like the photo could print the same line. Otherwise the result says which printings remain.
        rule "number": the same, but a collector number without its set code is enough.
        rule "legacy": the T-0017 rule measured in T-0058, kept so both can be scored on the same photos.
        """
        if rule == "legacy":
            return self._decide_legacy(ev)
        res = Result(timings=dict(ev.timings), ocr_text=ev.ocr_text or "")
        if not ev.found:
            res.reason = "no card found"
            return res
        d, dist, row = ev.distances, ev.distance, ev.row
        name = self.records[row]["name"]
        res.name, res.distance, res.card_id = name, dist, self.records[row]["id"]
        if dist > MAX_NAME_DISTANCE:
            res.reason = f"nearest hash is {dist} bits away"
            return res
        if any(self.records[j]["name"] != name for j in np.flatnonzero(d <= dist + AMBIGUOUS_MARGIN)):
            res.confidence = round(max(0.0, 1 - dist / MAX_NAME_DISTANCE) * 0.5, 3)
            res.reason = "another card is almost as close"
            return res
        res.name_confident = True
        # One entry per printing (a double-faced card has a row per face): its nearest row.
        rows = {}
        for j in self.by_name[name]:
            cid = self.records[j]["id"]
            if cid not in rows or d[j] < d[rows[cid]]:
                rows[cid] = j
        close = sorted((j for j in rows.values() if d[j] <= dist + AMBIGUOUS_MARGIN), key=lambda j: (d[j], j))
        pick, cand, sure = close[0], close, False
        if len(rows) == 1:
            sure, why = True, "only printing"
        elif ev.ocr_text is None:
            sure = len(close) == 1
            why = "printing chosen by hash alone" if sure else f"{len(close)} printings look alike (no OCR)"
        else:
            need = 2 if rule == "honest" and REQUIRE_SET_CODE else 1
            score = {j: line_score(ev.ocr_text, self._line(j)) for j in close}
            top = max(score.values())
            read = [j for j in close if score[j] == top] if top >= 1 else []
            if not read:
                elsewhere = any(line_score(ev.ocr_text, self._line(j)) for j in rows.values() if j not in score)
                why = ("the collector line read matches only a printing that looks different" if elsewhere
                       else "several printings and the collector line was not read")
            else:
                same = set(read)
                for w in read:
                    same.update(j for j in close if not lines_differ(self._line(w), self._line(j), top == 2))
                same = sorted(same, key=lambda j: (d[j], j))
                pick = min(read, key=lambda j: (d[j], j))
                if len(same) > 1:
                    cand = [pick] + [j for j in same if j != pick]
                    why = f"{len(same)} printings print this collector line"
                elif top < need:
                    cand = [pick] + [j for j in close if j != pick]
                    why = "collector number read, set code not"
                else:
                    sure, cand = True, [pick]
                    why = "collector line read" if top == 2 else "collector number read, set code not"
        res.card_id = self.records[pick]["id"]
        res.distance = int(d[pick])
        res.confident = sure
        res.candidates = [self.records[j]["id"] for j in ([pick] if sure else cand)]
        res.confidence = round(max(0.0, 1 - dist / MAX_NAME_DISTANCE) * (1.0 if sure else 0.5), 3)
        res.reason = why
        return res

    def _decide_legacy(self, ev):
        res = Result(timings=dict(ev.timings))
        if not ev.found:
            res.reason = "no card found"
            return res
        dist, row, d = ev.distance, ev.row, ev.distances
        use_ocr = ev.ocr_text is not None
        name = self.records[row]["name"]
        res.name, res.distance = name, dist
        if dist > MAX_NAME_DISTANCE:
            res.card_id = self.records[row]["id"]
            res.reason = f"nearest hash is {dist} bits away"
            return res
        others = [j for j in np.flatnonzero(d <= dist + AMBIGUOUS_MARGIN) if self.records[j]["name"] != name]
        printings = self.by_name[name]
        n_printings = len({self.records[j]["id"] for j in printings})
        pick, why, sure = row, "", not others
        if others:
            why = "another card is almost as close"
        if use_ocr:
            res.ocr_text = ev.ocr_text
            scores = [collector_score(res.ocr_text, self.records[j]["set"], self.records[j]["collector_number"])
                      for j in printings]
            top = max(scores)
            winners = [j for j, s in zip(printings, scores) if s == top]
            winner_ids = {self.records[j]["id"] for j in winners}
            if top >= 1 and len(winner_ids) == 1:
                pick = min(winners, key=lambda j: d[j])
                why = why or ("collector line read" if top == 2 else "collector number read, set code not")
            elif n_printings == 1 and top >= 1:
                why = why or "only printing; collector line partly read"
            elif n_printings == 1:
                why = why or "only printing; collector line not read"
            else:
                sure = False
                pick = min(winners, key=lambda j: d[j]) if top > 0 else row
                why = "several printings and the collector line did not settle it"
        elif n_printings > 1:
            close = {self.records[j]["id"] for j in printings if d[j] <= dist + AMBIGUOUS_MARGIN}
            if len(close) > 1:
                sure, why = False, "several printings look alike (no OCR)"
            else:
                why = "printing chosen by hash alone"
        res.card_id = self.records[pick]["id"]
        res.distance = int(d[pick])
        res.confident = sure
        res.name_confident = not others
        res.candidates = [res.card_id]
        res.confidence = round(max(0.0, 1 - dist / MAX_NAME_DISTANCE) * (1.0 if sure else 0.5), 3)
        res.reason = why
        return res


class Vision:
    """ADR-0008's `Vision` port, the same on every host: `identify(camera.capture())` with this module's code.

    `camera` is anything with `capture()` returning a frame with an `.image` (simulation/camera's `Frame`) or the
    picture itself. `identify()` returns ICD-06 section 2's record (a dict). It raises CaptureError when the capture
    fails: whatever the camera raises (chained as `__cause__`) and whatever it returns that is not a picture. A
    cancellation (`asyncio.CancelledError`, a BaseException) passes through untouched. Nothing else raises."""

    def __init__(self, camera, index, use_ocr=True, rule="honest", station=None):
        self.camera, self.index, self.use_ocr, self.rule = camera, index, use_ocr, rule
        self.station = station                       # StationCalibration, or None (no calibration: `locate`)

    def capture(self):
        try:
            frame = self.camera.capture()
        except Exception as e:
            raise CaptureError(f"camera raised {type(e).__name__}: {e}") from e
        return check_picture(getattr(frame, "image", frame))

    def identify(self):
        return self.index.identify(self.capture(), self.use_ocr, self.rule, self.station).record()


def _open_text(path):
    import gzip
    with open(path, "rb") as f:
        gz = f.read(2) == b"\x1f\x8b"
    return gzip.open(path, "rt", encoding="utf-8") if gz else open(path, "r", encoding="utf-8")


def read_bulk(path):
    """Yield card objects one at a time from a Scryfall bulk file without loading it whole.

    Reads both shapes Scryfall has served: one JSON array (documented, and what T-0017 assumed) and one object
    per line, gzip-compressed (`jsonl_download_uri`, what the live API listed on 2026-12-04, T-0058).
    """
    dec = json.JSONDecoder()
    buf = ""
    with _open_text(path) as f:
        first = f.read(1)
        while first and first.isspace():
            first = f.read(1)
        if first == "{":                               # JSON Lines
            line = first + f.readline()
            while line:
                if line.strip():
                    yield json.loads(line)
                line = f.readline()
            return
        buf = first
        started = False
        while True:
            chunk = f.read(1 << 20)
            buf += chunk
            while True:
                buf = buf.lstrip(" \r\n\t,")
                if not started:
                    if not buf:
                        break
                    if buf[0] != "[":
                        raise ValueError("bulk file is not a JSON array")
                    buf, started = buf[1:], True
                    continue
                if buf.startswith("]"):
                    return
                try:
                    obj, end = dec.raw_decode(buf)
                except json.JSONDecodeError:
                    break                              # object not complete yet: read more
                yield obj
                buf = buf[end:]
            if not chunk:
                return


def record_from_scryfall(card):
    """The fields the index keeps from one Scryfall card object."""
    rec = {"id": card["id"], "name": card["name"], "set": card["set"],
           "collector_number": card["collector_number"]}
    for k in LINE_FIELDS:                              # what printed_line() reads; absent on stand-in cards
        if card.get(k) not in (None, [], False):
            rec[k] = card[k]
    return rec


LINE_FIELDS = ("frame", "promo", "promo_types", "variation", "set_type")
