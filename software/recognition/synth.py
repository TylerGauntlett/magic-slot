"""Synthetic stand-ins for card scans and camera photos (T-0017).

Real Scryfall images could not be downloaded in an agent session, so the test set is drawn here. The cards
copy the *layout* of a modern Magic card (border, title bar, art box, text box, two-line collector line at the
bottom left) but the art is random shapes. That makes different cards easier to tell apart than real ones,
so name accuracy on this set is an upper bound. The hard case is kept honest: reprints share their art exactly.
"""
import random
from dataclasses import dataclass

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from recog import CANON_W, CANON_H

MASTER_SCALE = 2                         # masters are 976 x 1360 px, about 15.4 px per mm on a 63.5 mm card
MW, MH = CANON_W * MASTER_SCALE, CANON_H * MASTER_SCALE
PX_PER_MM = MW / 63.5
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_SYL = ["ka", "ri", "mo", "ven", "tal", "or", "ush", "el", "dra", "gon", "ith", "var", "sol", "nyx", "bru", "ana"]


def _font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default(size=size)


def _word(rng):
    return "".join(rng.choice(_SYL) for _ in range(rng.randint(2, 3))).capitalize()


def _art(seed, w, h):
    rng = np.random.default_rng(seed)
    base = rng.integers(0, 255, (6, 8, 3), dtype=np.uint8)
    img = cv2.resize(base, (w, h), interpolation=cv2.INTER_CUBIC)
    for _ in range(int(rng.integers(4, 9))):
        col = tuple(int(c) for c in rng.integers(0, 255, 3))
        p = (int(rng.integers(0, w)), int(rng.integers(0, h)))
        if rng.random() < 0.5:
            cv2.ellipse(img, p, (int(rng.integers(20, w // 3)), int(rng.integers(20, h // 3))),
                        float(rng.integers(0, 180)), 0, 360, col, -1, cv2.LINE_AA)
        else:
            pts = (np.array(p) + rng.integers(-w // 4, w // 4, (4, 2))).astype(np.int32)
            cv2.fillPoly(img, [pts], col, cv2.LINE_AA)
    return cv2.GaussianBlur(img, (0, 0), 2)


def render(name, art_seed, set_code, number, total, rarity, frame_rgb, collector_line=True):
    """Draw one card at master size. Returns a BGR image."""
    im = Image.new("RGB", (MW, MH), (18, 18, 18))                       # black border
    d = ImageDraw.Draw(im)
    b = int(MW * 0.045)
    d.rounded_rectangle([b, b, MW - b, int(MH * 0.92)], radius=18, fill=frame_rgb)
    d.rounded_rectangle([b + 14, b + 12, MW - b - 14, b + 92], radius=10, fill=(235, 230, 215), outline=(40, 40, 40), width=3)
    d.text((b + 30, b + 26), name, font=_font(FONT_BOLD, 44), fill=(15, 15, 15))
    ax0, ay0, ax1, ay1 = b + 22, b + 106, MW - b - 22, int(MH * 0.555)
    im.paste(Image.fromarray(cv2.cvtColor(_art(art_seed, ax1 - ax0, ay1 - ay0), cv2.COLOR_BGR2RGB)), (ax0, ay0))
    d.rectangle([ax0, ay0, ax1, ay1], outline=(30, 30, 30), width=4)
    ty = int(MH * 0.565)
    d.rounded_rectangle([b + 14, ty, MW - b - 14, ty + 72], radius=10, fill=(235, 230, 215), outline=(40, 40, 40), width=3)
    rng = random.Random(art_seed)
    d.text((b + 30, ty + 16), "Creature — " + _word(rng), font=_font(FONT_BOLD, 34), fill=(15, 15, 15))
    # set symbol: a small shape that differs per set, right end of the type line
    sx = MW - b - 70
    srng = random.Random(set_code)
    d.regular_polygon((sx, ty + 36, 24), srng.randint(3, 7), rotation=srng.randint(0, 90),
                      fill={"C": (20, 20, 20), "U": (150, 160, 170), "R": (200, 170, 60), "M": (220, 110, 40)}[rarity])
    by = ty + 86
    d.rounded_rectangle([b + 22, by, MW - b - 22, int(MH * 0.905)], radius=6, fill=(240, 236, 224), outline=(40, 40, 40), width=3)
    f = _font(FONT, 30)
    for i in range(rng.randint(3, 7)):
        d.text((b + 40, by + 18 + i * 42), " ".join(_word(rng).lower() for _ in range(rng.randint(3, 5))), font=f, fill=(20, 20, 20))
    if collector_line:
        cf = _font(FONT, 21)                                           # about 1.4 mm tall [assumed]
        y = int(MH * 0.932)
        d.text((int(MW * 0.055), y), f"{number}/{total} {rarity}", font=cf, fill=(235, 235, 235))
        d.text((int(MW * 0.055), y + 27), f"{set_code.upper()} EN  {_word(rng)} {_word(rng)}", font=cf, fill=(235, 235, 235))
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)


def make_collection(n_printings, seed=1, reprint_share=0.4, no_line_share=0.0):
    """Invent a card pool. Returns (records in Scryfall bulk shape, {id: render kwargs}).

    reprint_share of the printings belong to cards with 2-4 printings sharing one art. Half of those reprints
    also share the frame colour, so they differ from each other only in set symbol and collector line.
    no_line_share of printings have no collector line at all (as on old cards [assumed]).
    """
    rng = random.Random(seed)
    sets = ["".join(rng.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(3)) for _ in range(40)]
    sets = sorted(set(sets))
    frames = [(190, 185, 160), (70, 110, 170), (60, 60, 70), (170, 70, 60), (70, 140, 90), (200, 175, 90), (150, 155, 160)]
    records, specs, used, names = [], {}, set(), set()
    while len(records) < n_printings:
        name = _word(rng) + " " + _word(rng)
        if name in names:
            continue
        names.add(name)
        art_seed = rng.randrange(1 << 30)
        # a reprinted card has 3 printings on average, so this share of *cards* gives reprint_share of *printings*
        multi = rng.random() < reprint_share / (reprint_share + (1 - reprint_share) * 3)
        k = rng.randint(2, 4) if multi else 1
        frame = rng.choice(frames)
        for p in range(k):
            if len(records) >= n_printings:
                break
            while True:
                s, num = rng.choice(sets), rng.randint(1, 380)
                if (s, num) not in used:
                    used.add((s, num))
                    break
            fr = frame if (p == 0 or rng.random() < 0.5) else rng.choice(frames)
            cid = "%08x-0000-4000-8000-%012x" % (rng.randrange(1 << 32), rng.randrange(1 << 48))
            number = "%03d" % num if rng.random() < 0.7 else str(num)
            records.append({"object": "card", "id": cid, "name": name, "set": s, "collector_number": number,
                            "lang": "en", "image_status": "highres_scan"})
            specs[cid] = dict(name=name, art_seed=art_seed, set_code=s, number=number, total=rng.randint(num, 400),
                              rarity=rng.choice("CURM"), frame_rgb=fr, collector_line=rng.random() >= no_line_share)
    return records, specs


def reference_image(master_bgr):
    """What the reference library holds: the card at Scryfall "normal" size, JPEG-compressed."""
    small = cv2.resize(master_bgr, (CANON_W, CANON_H), interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode(".jpg", small, [cv2.IMWRITE_JPEG_QUALITY, 85])
    return cv2.imdecode(buf, cv2.IMREAD_COLOR)


LEVELS = {
    #            rotate°, shift mm, blur σ px, noise σ, gain ±, tint ±, glare, jpeg q
    "clean":    dict(rot=1.0, shift=1.0, blur=0.0, noise=1.0, gain=0.03, tint=0.01, glare=0.0, jpeg=95),
    "expected": dict(rot=4.0, shift=5.0, blur=1.0, noise=4.0, gain=0.15, tint=0.05, glare=0.3, jpeg=85),
    "harsh":    dict(rot=8.0, shift=5.0, blur=2.2, noise=9.0, gain=0.30, tint=0.10, glare=0.8, jpeg=70),
}


def photograph(master_bgr, level, rng, background=110, upside_down=None):
    """Turn a master into a camera photo: card on a plain background, rotated, shifted, blurred, lit unevenly.

    `rng` is a numpy Generator. background is a grey level: 110 = mid grey, 20 = matte black (the card's black
    border then has nothing to stand out against). Blur and noise are in master pixels (15.4 px per mm).
    """
    p = LEVELS[level]
    H, W = int(MH * 1.25), int(MW * 1.30)
    canvas = np.full((H, W, 3), background, np.uint8)
    card = master_bgr
    # rounded corners: 2.5 mm radius
    r = int(2.5 * PX_PER_MM)
    alpha = np.zeros((MH, MW), np.uint8)
    cv2.rectangle(alpha, (r, 0), (MW - r, MH), 255, -1)
    cv2.rectangle(alpha, (0, r), (MW, MH - r), 255, -1)
    for c in ((r, r), (MW - r, r), (r, MH - r), (MW - r, MH - r)):
        cv2.circle(alpha, c, r, 255, -1)
    if upside_down is None:
        upside_down = rng.random() < 0.5
    ang = rng.uniform(-p["rot"], p["rot"]) + (180 if upside_down else 0)
    sc = rng.uniform(0.97, 1.03)
    shift = p["shift"] * PX_PER_MM
    m = cv2.getRotationMatrix2D((MW / 2, MH / 2), ang, sc)
    m[0, 2] += (W - MW) / 2 + rng.uniform(-shift, shift)
    m[1, 2] += (H - MH) / 2 + rng.uniform(-shift, shift)
    wc = cv2.warpAffine(card, m, (W, H), flags=cv2.INTER_LINEAR)
    wa = cv2.warpAffine(alpha, m, (W, H), flags=cv2.INTER_LINEAR)[..., None].astype(np.float32) / 255
    img = canvas * (1 - wa) + wc * wa
    if p["glare"] > 0 and rng.random() < 0.7:                           # a soft bright patch somewhere on the card
        gx, gy = rng.uniform(0.25, 0.75) * W, rng.uniform(0.2, 0.8) * H
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        g = np.exp(-(((xx - gx) / (W * 0.18)) ** 2 + ((yy - gy) / (H * 0.10)) ** 2))
        img = img + (255 - img) * (g[..., None] * p["glare"] * rng.uniform(0.5, 1.0))
    img = img * rng.uniform(1 - p["gain"], 1 + p["gain"])
    img = img * (1 + rng.uniform(-p["tint"], p["tint"], 3))
    if p["blur"] > 0:
        img = cv2.GaussianBlur(img, (0, 0), rng.uniform(0.3, 1.0) * p["blur"] + 0.01)
    img = img + rng.normal(0, p["noise"], img.shape)
    img = np.clip(img, 0, 255).astype(np.uint8)
    ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, p["jpeg"]])
    return cv2.imdecode(buf, cv2.IMREAD_COLOR)


# The photo station of ICD-06 section 1a (T-0237), drawn as the camera sees it at the card plane: a dark gap of fixed
# size round the card's calibrated place, position 7's wall outside it, and past the wall's outer edge whatever else
# the field holds (here a darker grey). Same picture model as `lanes/vision/background_sweep.py`'s station_photo
# (T-0208), but the whole frame is returned, uncropped, with the station's empty picture taken the same way.
STATION_GAP_MM = (2.63, 3.38)          # gap round a centred card, across x along [derived] lanes/vision/station_geometry.py
STATION_WALL_MM = 6.0                  # wall drawn beyond the gap; the window keeps 2.5 mm of it


def _station_canvas(H, W, gap_px, wall_px, gap_level, wall, outside, at_px=(0.0, 0.0)):
    canvas = np.full((H, W, 3), float(outside), np.float32)
    cx, cy = W / 2 + at_px[0], H / 2 + at_px[1]
    ox, oy = MW / 2 + gap_px[0] + wall_px, MH / 2 + gap_px[1] + wall_px
    canvas[int(cy - oy):int(cy + oy), int(cx - ox):int(cx + ox)] = wall
    ix, iy = MW / 2 + gap_px[0], MH / 2 + gap_px[1]
    canvas[int(round(cy - iy)):int(round(cy + iy)), int(round(cx - ix)):int(round(cx + ix))] = gap_level
    return canvas, (int(round(cx - ix)), int(round(cy - iy)), int(round(cx + ix)), int(round(cy + iy)))


@dataclass(frozen=True)
class StationBridge:
    """The strip of floor across position 7's opening (ADR-0020 Amendment 1), as the lens sees it (T-0468). It crosses
    the picture from side to side past the card's rear end, which is drawn at the bottom. Distances are mm from the
    lens axis at the card plane; all [derived] in lanes/vision/station_geometry.py `bridge()`."""
    top_mm: float = 50.7               # the upper edge of its side face: the first of it the lens sees, going outward
    under_mm: float = 52.9             # where the side face ends and the underside begins
    far_mm: float = 58.0
    side_level: float = 91             # what a mid-grey print (reflecting 0.2) reads there, a card's white being 230
    under_level: float = 143
    blur_mm: float = 0.41              # sigma of its out-of-focus edge: 70 mm from a lens focused at 112.8
    light: tuple = ((29.6, 1.0), (35.6, 0.85), (44.5, 0.83), (50.0, 0.81))    # (mm, share of the light left), linear

    def __call__(self, img, y_mm):
        """Lay the bar over a picture. y_mm: each row's distance from the lens axis."""
        soft = lambda at: 0.5 * (1 + np.tanh((y_mm - at) / (self.blur_mm * 1.25)))       # noqa: E731  about a Gaussian's edge
        a, b, c = (soft(v)[:, None, None] for v in (self.top_mm, self.under_mm, self.far_mm))
        return img * (1 - a + c) + self.side_level * (a - b) + self.under_level * (b - c)

    def shade(self, y_mm):
        """The factor on each row's sRGB level for the light the bar keeps off it (gamma 2.2)."""
        return np.interp(y_mm, *zip(*self.light)) ** (1 / 2.2)


@dataclass(frozen=True)
class StationMirror:
    """Something below the card that the glossy card mirrors into the lens (T-0474): the camera's pale flat cable. A
    rectangle, mm from the lens axis at the card plane, x across and y along (rear positive, drawn at the bottom), that
    adds `light` to whatever the card shows there, as a share of the light its white sends back. Only a card mirrors it:
    the empty station does not. The defaults are lanes/vision/station_geometry.py `cable()`, all [derived from assumed]."""
    x0_mm: float = 4.5
    x1_mm: float = 13.6
    y0_mm: float = -21.6
    y1_mm: float = 3.8
    light: float = 0.0084
    blur_mm: float = 0.34              # sigma of its out-of-focus edge: its image stands 236 mm from a lens focused at 112.8

    def __call__(self, card, x_mm, y_mm):
        """Lay it over the card's own picture (level 230 is its white, gamma 2.2)."""
        soft = lambda v, at: 0.5 * (1 + np.tanh((v - at) / (self.blur_mm * 1.25)))       # noqa: E731
        there = ((soft(y_mm, self.y0_mm) - soft(y_mm, self.y1_mm))[:, None] *
                 (soft(x_mm, self.x0_mm) - soft(x_mm, self.x1_mm))[None, :])[..., None]
        return 230 * ((np.maximum(card, 0) / 230) ** 2.2 + self.light * there) ** (1 / 2.2)


@dataclass(frozen=True)
class StationBow:
    """How the head holds a card over the lens (T-0508; ADR-0006 Amendment 1): the bellows draws its middle up, away from the
    lens, against two posts either side of the cup. The card bends about its long middle line only, flat under the cup's lip,
    free outside the posts: `lanes/mech/peel_posts.py`'s strip with the lip holding it, the case that bows most.
    `lanes/vision/bowed_focus.py` holds the typed figures to that file. All [derived from assumed].

    bow_mm      the card's middle over its long edges: 0, or up to 4.3 with the bellows fully closed
    held_mm     how far beyond a flat card on the relaxed lip (DISTANCE_MM) the posts' tips hold it
    focus_mm    where the lens is focused, beyond DISTANCE_MM; None draws no defocus"""
    bow_mm: float = 4.3
    held_mm: float = 2.5
    focus_mm: float | None = 0.0

    DISTANCE_MM = 112.8                # lens to a flat card on the relaxed lip (ICD-06 section 1)
    POST_MM, LIP_MM, HALF_MM = 17.0, 5.2, 31.5         # half the tips' spacing, the lip's radius, half a card's short side
    APERTURE_MM = 4.74 / 1.8           # focal length over f-number (ADR-0006)

    def height(self, x_mm):
        """mm beyond DISTANCE_MM of the card's face, x_mm across from the cup's middle."""
        x, span = np.abs(np.asarray(x_mm, np.float64)), self.POST_MM - self.LIP_MM
        t = np.clip((x - self.LIP_MM) / span, 0, 1)
        drop = 1.5 * t ** 2 - 0.5 * t ** 3 + 1.5 / span * np.clip(x - self.POST_MM, 0, None)      # from the middle, 1 at the posts
        over = self.bow_mm / (1 + 1.5 / span * (self.HALF_MM - self.POST_MM))                      # the middle over the tips
        return self.held_mm + over * (1 - drop)

    def sigma_mm(self, height_mm):
        """The defocus of a face at this height as a Gaussian, mm on the card: a disc of the aperture's cone, over 4."""
        if self.focus_mm is None:
            return np.zeros_like(height_mm)
        return self.APERTURE_MM * np.abs(height_mm - self.focus_mm) / (self.DISTANCE_MM + self.focus_mm) / 4

    def lines(self, x_mm):
        """For each x of the picture (mm at DISTANCE_MM): (place on the card laid flat, mm across; how much larger the picture
        is there than what it shows, along; the face's height)."""
        x = np.linspace(-45, 45, 9001)                                  # where the face is, seen from above
        h = self.height(x)
        arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(h)))])
        arc -= arc[len(x) // 2]
        seen = x * self.DISTANCE_MM / (self.DISTANCE_MM + h)
        return np.interp(x_mm, seen, arc), 1 + np.interp(x_mm, seen, h) / self.DISTANCE_MM, np.interp(x_mm, seen, h)

    def __call__(self, img, m, size):
        """`img` laid into a picture of `size` (width, height) px by the affine `m`, as `cv2.warpAffine` does for a flat card,
        but bent, seen from the lens and out of focus. The cup stands at the picture's middle, whatever the card's own place."""
        W, H = size
        across, larger, h = self.lines((np.arange(W) - W / 2) / PX_PER_MM)
        y = (np.arange(H) - H / 2)[:, None] * larger[None, :] + H / 2
        x = np.broadcast_to(across * PX_PER_MM + W / 2, y.shape)
        back = cv2.invertAffineTransform(m)
        out = cv2.remap(img, *((back[i, 0] * x + back[i, 1] * y + back[i, 2]).astype(np.float32) for i in range(2)), cv2.INTER_LINEAR)
        # A few tenths of a pixel of blur, by column. OpenCV's sampled Gaussian does nothing at such widths, so its variance is laid on by
        # passes of a three-point kernel, which has exactly the variance asked for.
        var = (self.sigma_mm(h) * PX_PER_MM).astype(np.float32) ** 2
        out = out.astype(np.float32)
        passes = int(np.ceil(var.max() / 0.5))
        v = var.reshape((1, W) + (1,) * (img.ndim - 2)) / max(1, passes)
        for _ in range(passes):
            for axis in (0, 1):
                pad = np.pad(out, [(1, 1) if k == axis else (0, 0) for k in range(out.ndim)], mode="edge")
                before, after = (pad[:-2], pad[2:]) if axis == 0 else (pad[:, :-2], pad[:, 2:])
                out = out * (1 - v) + (before + after) * (v / 2)
        return out


# What `real_eval.py bowed` compares (T-0508): (name, the card, the calibration's cards in turn, the px/mm the calibration is told).
# "As set for a flat card" is the machine until T-0508: focus and px/mm for 112.8 mm, while the head holds the card higher.
FOCUS_MM = 2.0                         # where the lens is focused beyond a flat card (lanes/vision/bowed_focus.py)
HELD_PX_PER_MM = PX_PER_MM * StationBow.DISTANCE_MM / (StationBow.DISTANCE_MM + StationBow.held_mm)      # at the posts' tips
_FLAT = StationBow(0.0, 0.0, 0.0)      # what was assumed until T-0508: a flat card on the relaxed lip, in focus
_SET, _UNSET = (tuple(StationBow(b, focus_mm=f) for b in (0.0, 2.0, 4.3)) for f in (FOCUS_MM, 0.0))
BOWED_ROWS = (("flat, on the relaxed lip", _FLAT, (_FLAT,), PX_PER_MM),
              ("flat, drawn up to the posts", _SET[0], _SET, HELD_PX_PER_MM),
              ("bowed 2 mm", _SET[1], _SET, HELD_PX_PER_MM),
              ("bowed 4.3 mm", _SET[2], _SET, HELD_PX_PER_MM),
              ("flat, drawn up to the posts; camera as set for a flat card", _UNSET[0], _UNSET, PX_PER_MM),
              ("bowed 4.3 mm; camera as set for a flat card", _UNSET[2], _UNSET, PX_PER_MM))


def _camera(img, p, rng, gain, tint):
    img = img * gain * (1 + tint)
    if p["blur"] > 0:
        img = cv2.GaussianBlur(img, (0, 0), rng.uniform(0.3, 1.0) * p["blur"] + 0.01)
    img = img + rng.normal(0, p["noise"], img.shape)
    img = np.clip(img, 0, 255).astype(np.uint8)
    ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, p["jpeg"]])
    return cv2.imdecode(buf, cv2.IMREAD_COLOR)


def station_photo(master_bgr, rng, tol_mm=1.45, rot_deg=2.0, gap_level=20, wall=110, outside=60, level="expected",
                  margin=1.6, frame=None, bridge=None, falloff=None, card_at_mm=(0.0, 0.0), walls_at_mm=(0.0, 0.0),
                  mirror=None, bow=None):
    """(photo, empty, nominal): one picture of a card held in the station, a picture of the empty station taken with
    the same camera settings (own noise; the photo's brightness varies by the level's gain, the empty one's does
    not), and the card's nominal outline in the frame. The card is anywhere within +-tol_mm each way and +-rot_deg,
    either way up; the wall's edge hides whatever of it passes the gap. Frame: the card plus `margin` times itself,
    or `frame` = (height, width) px. `bridge`: a StationBridge to draw in both pictures; it draws nothing from `rng`, so
    a seed gives the same card, pose and noise with and without. `falloff`: the light over the card's place (rows along,
    1 = brightest, linear), for a card lit less at its corners; None is even light. `card_at_mm`, `walls_at_mm`: how far
    (across, along) the place the card is held at, and the walls with the bridge, stand from the middle of the picture
    (T-0325); they too draw nothing from `rng`, and `nominal` goes with the card. `mirror`: a StationMirror
    the card reflects (T-0474), in the photo only; nothing from `rng` either. `bow`: a StationBow, how the head bends the card
    (T-0508); None is a flat card in focus at the height the picture's scale is for. Nothing from `rng` either."""
    p = dict(LEVELS[level])
    H, W = frame if frame else (int(MH * margin), int(MW * margin * 1.05))
    gap_px = (STATION_GAP_MM[0] * PX_PER_MM, STATION_GAP_MM[1] * PX_PER_MM)
    canvas, (x0, y0, x1, y1) = _station_canvas(H, W, gap_px, STATION_WALL_MM * PX_PER_MM, gap_level, wall, outside,
                                               [v * PX_PER_MM for v in walls_at_mm])
    r = int(2.5 * PX_PER_MM)
    alpha = np.zeros((MH, MW), np.uint8)
    cv2.rectangle(alpha, (r, 0), (MW - r, MH), 255, -1)
    cv2.rectangle(alpha, (0, r), (MW, MH - r), 255, -1)
    for c in ((r, r), (MW - r, r), (r, MH - r), (MW - r, MH - r)):
        cv2.circle(alpha, c, r, 255, -1)
    ang = rng.uniform(-rot_deg, rot_deg) + (180 if rng.random() < 0.5 else 0)
    m = cv2.getRotationMatrix2D((MW / 2, MH / 2), ang, rng.uniform(0.995, 1.005))
    m[0, 2] += (W - MW) / 2 + (rng.uniform(-tol_mm, tol_mm) + card_at_mm[0]) * PX_PER_MM
    m[1, 2] += (H - MH) / 2 + (rng.uniform(-tol_mm, tol_mm) + card_at_mm[1]) * PX_PER_MM
    lay = bow if bow is not None else lambda img, m, size: cv2.warpAffine(img, m, size, flags=cv2.INTER_LINEAR)
    wc, wa = lay(master_bgr, m, (W, H)), lay(alpha, m, (W, H))
    wa[:y0], wa[y1:], wa[:, :x0], wa[:, x1:] = 0, 0, 0, 0
    a = (wa.astype(np.float32) / 255)[..., None]
    if falloff is not None:
        lit = np.pad(cv2.resize(np.asarray(falloff, np.float32), (MW, MH)),
                     (((H - MH) // 2, H - MH - (H - MH) // 2), ((W - MW) // 2, W - MW - (W - MW) // 2)), mode="edge")
        wc = wc * (lit ** (1 / 2.2))[..., None]
    if mirror is not None:
        mm = lambda n: ((np.arange(n) + 0.5 - n / 2) / PX_PER_MM).astype(np.float32)     # noqa: E731
        wc = mirror(wc.astype(np.float32), mm(W), mm(H))
    img = canvas * (1 - a) + wc * a
    if bridge is not None:
        y_mm = ((np.arange(H) + 0.5 - H / 2) / PX_PER_MM).astype(np.float32)
        y_mm = y_mm - np.float32(walls_at_mm[1])
        shade = bridge.shade(y_mm).astype(np.float32)[:, None, None]
        img, canvas = bridge(img * shade, y_mm), bridge(canvas * shade, y_mm)
    if p["glare"] > 0 and rng.random() < 0.7:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        gx, gy = rng.uniform(0.35, 0.65) * W, rng.uniform(0.3, 0.7) * H
        g = np.exp(-(((xx - gx) / (W * 0.12)) ** 2 + ((yy - gy) / (H * 0.07)) ** 2))
        img = img + (255 - img) * (g[..., None] * p["glare"] * rng.uniform(0.5, 1.0))
    photo = _camera(img, p, rng, rng.uniform(1 - p["gain"], 1 + p["gain"]), rng.uniform(-p["tint"], p["tint"], 3))
    empty = _camera(canvas.copy(), p, rng, 1.0, 0.0)
    nx, ny = (W - MW) / 2 + card_at_mm[0] * PX_PER_MM, (H - MH) / 2 + card_at_mm[1] * PX_PER_MM
    nominal = np.array([[nx, ny], [nx + MW, ny], [nx + MW, ny + MH], [nx, ny + MH]], np.float32)
    return photo, empty, nominal
