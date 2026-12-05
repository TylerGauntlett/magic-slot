"""Synthetic camera for the photo station (T-0042).

Turns a card image (a Scryfall scan, or a stand-in drawn by `software/recognition/synth.py`) into what the
station's camera would deliver: the card held face-down on the cup, seen from below by a Raspberry Pi Camera
Module 3 at 110 mm, lit by two LED strips, with perspective, defocus, uneven light, glare off the gloss,
exposure and colour error, sensor noise and JPEG compression.

Everything that varies from picture to picture is drawn from a seeded generator, so a seed gives the same bytes
every time. Every degradation is a field of `Degradation`, so B-001's photographs can later be fitted by changing
numbers, not code (see `README.md`, "Fitting to B-001").

Geometry, frame of reference (millimetres): the lens is at the origin looking up (+z); the card face is the plane
z = `distance_mm` when the card is held flat and centred. World X runs along the sensor's long side and the card's
long side (ADR-0006: "card long side along the sensor's long side"), world Y along the short sides. Image x follows
world X, image y follows world Y.

Physics kept: pinhole projection (exact for a flat card, so perspective from tilt is right), thin-lens defocus
from the height error, Lambertian light from two line sources, a mirror-like glare lobe placed where the strips'
reflection really falls for the card's tilt, photon and read noise. Not kept: card curl, warp or sag (contact
physics, ADR-0007), lens distortion, rolling shutter, the ISP's own sharpening and denoising.
"""
from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass, field

import cv2
import numpy as np

# ---------------------------------------------------------------- fixed facts of the station (ICD-06 section 1)

SENSOR_PX = (4608, 2592)           # IMX708 [verified in ADR-0006: Camera Module 3 product brief, 2026-12-01]
FOV_V_DEG = 41.0                   # vertical field of view [verified in ADR-0006, same source]
FOV_H_DEG = 66.0                   # horizontal [verified in ADR-0006]; not used: square pixels from FOV_V, see below
FOCAL_MM = 4.74                    # [verified in ADR-0006]
F_NUMBER = 1.8                     # [verified in ADR-0006]
PIXEL_MM = 0.0014                  # 1.4 um, the pitch ADR-0006's blur limit uses (2 px = 0.0028 mm) [derived in ADR-0006]
DISTANCE_MM = 110.0                # lens to card face [derived] ADR-0006, ICD-06
CARD_MM = (88.0, 63.0)             # long, short; ISO/IEC 7810 ID-1 size used by Magic cards [assumed: 63 x 88 mm as ADR-0006 uses]
CORNER_R_MM = 2.5                  # [assumed] as in synth.photograph
STRIP_OFFSET_MM = 60.0             # strips' sideways offset from the lens axis, along world Y [derived] ADR-0006
STRIP_BELOW_MM = 40.0              # strips' height below the card face [derived] ADR-0006
STRIP_LEN_MM = 100.0               # along world X [derived] ADR-0006
STRIP_WIDTH_MM = 8.0               # emitting width behind the diffuser [assumed: the 8 mm strip ADR-0006 names]

# Square pixels with the focal length in pixels taken from the vertical field, so a flat centred card is seen at
# ICD-06's 31.5 px/mm. (The 66 degree horizontal figure would give 32.3 px/mm: the two datasheet angles are
# rounded differently. The 2.5 % difference is inside what B-001 will correct.)
F_PX = (SENSOR_PX[1] / 2) / math.tan(math.radians(FOV_V_DEG / 2))     # 3466 px [derived]


@dataclass(frozen=True)
class Degradation:
    """Every way a picture can be worse than ideal. Ranges are +/- half-widths of a uniform draw per picture.

    All values are [assumed] until fitted to B-001's photographs. The comments say what each would be fitted from.
    """

    # where the card is (ICD-06: centred within +/-5 mm, height within +/-2.5 mm)
    shift_mm: float = 5.0          # sideways offset in X and Y        <- B-001: card centre spread across photos
    height_mm: float = 2.5         # height error, moves scale and focus <- B-001: card size spread
    yaw_deg: float = 2.0           # rotation in the card plane          <- B-001: edge angle spread
    tilt_deg: float = 1.5          # about either card axis: perspective and where glare falls <- B-001: keystone
    upside_down_share: float = 0.5 # cards go into the tray either way up [assumed]
    # optics
    focus_error_mm: float = 0.0    # focus set at distance + this (calibration error) <- B-001 A focus sweep
    blur_px: float = 0.6           # lens and ISP blur at perfect focus, Gaussian sigma <- B-001: edge spread at best focus
    vignette: float = 0.3          # share of natural cos^4 fall-off the ISP leaves uncorrected <- B-001: flat-field shot
    # light
    exposure: float = 0.85         # linear brightness of white card stock where the light is strongest (1 = clipping)
    exposure_ev: float = 0.25      # +/- per-picture exposure error in stops <- B-001: brightness spread
    tint: float = 0.04             # +/- per-channel white balance error <- B-001: grey patch
    glare: float = 2.5             # brightness of the strips' mirror image on the card, x white <- B-001 A glare check
    gloss_deg: float = 4.0         # spread of the glare lobe (surface roughness) <- B-001: glare spot size
    lights_on: bool = True
    background: int = 110          # sRGB grey seen around the card (ICD-06: not black; the real one is open, conflict 8)
    # sensor and file
    full_well: float = 3000.0      # photo-electrons at white: sets shot noise <- B-001: noise in a flat patch
    read_noise: float = 0.002      # read noise, share of white
    jpeg_quality: int = 90         # Picamera2's default JPEG quality is not checked [assumed]

    def replace(self, **kw) -> "Degradation":
        return dataclasses.replace(self, **kw)


LEVELS = {
    # The three levels of T-0017 and T-0058 restated as camera parameters. "expected" is ICD-06's station as drawn.
    "clean": Degradation(shift_mm=1.0, height_mm=0.5, yaw_deg=0.5, tilt_deg=0.3, blur_px=0.4, vignette=0.1,
                         exposure_ev=0.05, tint=0.01, glare=1.0, full_well=8000.0, read_noise=0.001, jpeg_quality=95),
    "expected": Degradation(),
    "harsh": Degradation(shift_mm=5.0, height_mm=4.0, yaw_deg=6.0, tilt_deg=4.0, focus_error_mm=2.0, blur_px=1.2,
                         vignette=0.6, exposure_ev=0.7, tint=0.10, glare=5.0, gloss_deg=6.0, full_well=1000.0,
                         read_noise=0.005, jpeg_quality=70),
}


@dataclass
class Pose:
    """Where the card was for one picture (the ground truth a test can check against)."""
    x_mm: float = 0.0
    y_mm: float = 0.0
    dz_mm: float = 0.0
    yaw_deg: float = 0.0
    tilt_x_deg: float = 0.0        # about the card's long axis (world X): moves glare across the short side
    tilt_y_deg: float = 0.0        # about the short axis
    upside_down: bool = False

    def rotation(self) -> np.ndarray:
        def rx(a):
            c, s = math.cos(a), math.sin(a)
            return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])

        def ry(a):
            c, s = math.cos(a), math.sin(a)
            return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])

        def rz(a):
            c, s = math.cos(a), math.sin(a)
            return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

        yaw = self.yaw_deg + (180.0 if self.upside_down else 0.0)
        return rx(math.radians(self.tilt_x_deg)) @ ry(math.radians(self.tilt_y_deg)) @ rz(math.radians(yaw))


@dataclass
class Frame:
    """One picture, as the adapter hands it to the service: a BGR uint8 array (ICD-06 section 2 input).

    `truth` is filled only by simulated cameras: what was in front of the lens. The service must never read it;
    tests do."""
    image: np.ndarray
    truth: dict = field(default_factory=dict)


# ---------------------------------------------------------------- colour helpers

def _to_linear(srgb01):
    return np.where(srgb01 <= 0.04045, srgb01 / 12.92, ((srgb01 + 0.055) / 1.055) ** 2.4)


def _to_srgb(lin):
    lin = np.clip(lin, 0.0, 1.0)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - 0.055)


# ---------------------------------------------------------------- the model

def draw_pose(deg: Degradation, rng: np.random.Generator) -> Pose:
    u = lambda a: float(rng.uniform(-a, a)) if a > 0 else 0.0            # noqa: E731
    return Pose(x_mm=u(deg.shift_mm), y_mm=u(deg.shift_mm), dz_mm=u(deg.height_mm), yaw_deg=u(deg.yaw_deg),
                tilt_x_deg=u(deg.tilt_deg), tilt_y_deg=u(deg.tilt_deg),
                upside_down=bool(rng.random() < deg.upside_down_share))


def card_points(pose: Pose, u_mm: np.ndarray, v_mm: np.ndarray, distance_mm: float = DISTANCE_MM):
    """World positions of card-plane points (u along the long side, v along the short side) and the face normal."""
    r = pose.rotation()
    local = np.stack([u_mm, v_mm, np.zeros_like(u_mm)], axis=-1)
    centre = np.array([pose.x_mm, pose.y_mm, distance_mm + pose.dz_mm])
    pts = local @ r.T + centre
    normal = r @ np.array([0.0, 0.0, -1.0])                               # the face looks down at the lens
    return pts, normal


def project(pts: np.ndarray, scale: float = 1.0) -> np.ndarray:
    """Pinhole projection of world points to pixels of a sensor read at `scale` (1 = full 4608 x 2592)."""
    f = F_PX * scale
    cx, cy = SENSOR_PX[0] * scale / 2, SENSOR_PX[1] * scale / 2
    return np.stack([f * pts[..., 0] / pts[..., 2] + cx, f * pts[..., 1] / pts[..., 2] + cy], axis=-1)


def _strip_samples(n_len: int = 21, n_wid: int = 3) -> np.ndarray:
    pts = []
    for side in (-1, 1):
        for x in np.linspace(-STRIP_LEN_MM / 2, STRIP_LEN_MM / 2, n_len):
            for w in np.linspace(-STRIP_WIDTH_MM / 2, STRIP_WIDTH_MM / 2, n_wid):
                pts.append((x, side * STRIP_OFFSET_MM + w, DISTANCE_MM - STRIP_BELOW_MM))
    return np.array(pts)


_STRIPS = _strip_samples()


def light_maps(pose: Pose, deg: Degradation, grid=(44, 32), distance_mm: float = DISTANCE_MM):
    """Diffuse irradiance (1 = the brightest point of a flat centred card) and glare brightness (x white) over the card face.

    Returned as two (grid[1], grid[0]) arrays over u = -44..44 mm (columns) and v = -31.5..31.5 mm (rows).
    The strips are Lambertian emitters facing up; the glare lobe is a Gaussian in the angle between the view ray
    reflected off the face and the direction to each strip sample (a Phong-like gloss).
    """
    gu, gv = grid
    u, v = np.meshgrid(np.linspace(-CARD_MM[0] / 2, CARD_MM[0] / 2, gu), np.linspace(-CARD_MM[1] / 2, CARD_MM[1] / 2, gv))
    pts, n = card_points(pose, u, v, distance_mm)
    to_s = _STRIPS[None, None, :, :] - pts[:, :, None, :]                # card point -> strip sample
    r = np.linalg.norm(to_s, axis=-1)
    d = to_s / r[..., None]
    cos_card = np.clip(d @ n, 0, None)                                   # light arriving on the face
    cos_strip = np.clip(-d[..., 2], 0, None)                             # strip faces +z
    diffuse = (cos_card * cos_strip / r ** 2).sum(axis=-1)

    ref = _flat_peak()

    view = pts / np.linalg.norm(pts, axis=-1, keepdims=True)             # lens -> card point
    refl = view - 2 * (view @ n)[..., None] * n                          # mirrored ray leaving the card
    cosang = np.clip((d * refl[:, :, None, :]).sum(-1), -1, 1)
    ang = np.arccos(cosang)
    sig = math.radians(deg.gloss_deg)
    lobe = np.exp(-0.5 * (ang / sig) ** 2) * (cos_card > 0)
    glare = lobe.max(axis=-1) * deg.glare                                # `glare` where the mirror image of a strip falls
    return diffuse / ref, glare


_FLAT_PEAK = []


def _flat_peak() -> float:
    """Brightest diffuse irradiance on a flat, centred card: the level `Degradation.exposure` refers to (an
    auto-exposure that keeps the brightest white of the card just below clipping)."""
    if not _FLAT_PEAK:
        gu, gv = 89, 64
        u, v = np.meshgrid(np.linspace(-CARD_MM[0] / 2, CARD_MM[0] / 2, gu), np.linspace(-CARD_MM[1] / 2, CARD_MM[1] / 2, gv))
        pts, n = card_points(Pose(), u, v)
        to_s = _STRIPS[None, None, :, :] - pts[:, :, None, :]
        r = np.linalg.norm(to_s, axis=-1)
        d = to_s / r[..., None]
        _FLAT_PEAK.append(float((np.clip(d @ n, 0, None) * np.clip(-d[..., 2], 0, None) / r ** 2).sum(-1).max()))
    return _FLAT_PEAK[0]


def defocus_sigma_px(dz_mm: float, deg: Degradation, scale: float = 1.0) -> float:
    """Gaussian sigma of the blur at the card, in pixels of the sensor read at `scale`.

    Thin lens focused at DISTANCE_MM + focus_error_mm: blur circle on the sensor b = f^2 |s - s_f| / (N s (s_f - f)).
    A disc of diameter b has the second moment of a Gaussian with sigma b / 4 per axis.
    """
    s_f = DISTANCE_MM + deg.focus_error_mm
    s = DISTANCE_MM + dz_mm
    b_mm = FOCAL_MM ** 2 * abs(s - s_f) / (F_NUMBER * s * (s_f - FOCAL_MM))
    sig_defocus = b_mm / PIXEL_MM / 4
    return math.hypot(sig_defocus, deg.blur_px) * scale


def _card_alpha(h: int, w: int) -> np.ndarray:
    a = np.zeros((h, w), np.uint8)
    r = max(1, int(round(CORNER_R_MM / CARD_MM[0] * h)))
    cv2.rectangle(a, (r, 0), (w - 1 - r, h - 1), 255, -1)
    cv2.rectangle(a, (0, r), (w - 1, h - 1 - r), 255, -1)
    for c in ((r, r), (w - 1 - r, r), (r, h - 1 - r), (w - 1 - r, h - 1 - r)):
        cv2.circle(a, c, r, 255, -1, cv2.LINE_AA)
    return a


def photograph(card_bgr: np.ndarray | None, deg: Degradation, rng: np.random.Generator, *, scale: float = 1.0,
               pose: Pose | None = None) -> tuple[np.ndarray, Pose | None]:
    """One picture. `card_bgr` is the card upright and portrait (any size; a Scryfall image is 672 x 936 "large"),
    or None for an empty station. Returns (BGR uint8 image of the sensor read at `scale`, the pose used)."""
    W, H = int(round(SENSOR_PX[0] * scale)), int(round(SENSOR_PX[1] * scale))
    exposure = deg.exposure * 2 ** float(rng.uniform(-deg.exposure_ev, deg.exposure_ev)) if deg.exposure_ev else deg.exposure
    tint = 1 + rng.uniform(-deg.tint, deg.tint, 3) if deg.tint else np.ones(3)
    bg_lin = float(_to_linear(np.array(deg.background / 255.0)))
    img = np.full((H, W, 3), bg_lin, np.float32)

    if not deg.lights_on:
        img[:] = 0.0                                                     # the shroud is dark: nothing but noise
        card_bgr = None

    if card_bgr is not None:
        pose = pose or draw_pose(deg, rng)
        sh, sw = card_bgr.shape[:2]
        albedo = _to_linear(card_bgr.astype(np.float32) / 255.0)
        diffuse, glare = light_maps(pose, deg)
        # light maps are indexed (v rows, u columns); the portrait source has u down its rows and v across columns
        diffuse_src = cv2.resize(np.ascontiguousarray(diffuse.T), (sw, sh), interpolation=cv2.INTER_CUBIC)
        glare_src = cv2.resize(np.ascontiguousarray(glare.T), (sw, sh), interpolation=cv2.INTER_CUBIC)
        lit = albedo * diffuse_src[..., None] + glare_src[..., None]
        # source pixel (col c, row r) -> card plane u = row along the long side, v = minus column (a rotation)
        src = np.array([[0, 0], [sw, 0], [sw, sh], [0, sh]], np.float32)
        u = (src[:, 1] / sh - 0.5) * CARD_MM[0]
        v = -(src[:, 0] / sw - 0.5) * CARD_MM[1]
        pts, _ = card_points(pose, u, v)
        dst = project(pts, scale).astype(np.float32)
        m = cv2.getPerspectiveTransform(src, dst)
        warped = cv2.warpPerspective(lit.astype(np.float32), m, (W, H), flags=cv2.INTER_LINEAR)
        alpha = cv2.warpPerspective(_card_alpha(sh, sw), m, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32) / 255
        img = img * (1 - alpha[..., None]) + warped * alpha[..., None]

    if deg.lights_on:
        img = img * exposure
        if deg.vignette:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            rr2 = ((xx - W / 2) ** 2 + (yy - H / 2) ** 2) / (F_PX * scale) ** 2
            cos4 = 1.0 / (1.0 + rr2) ** 2
            img *= (1 - deg.vignette + deg.vignette * cos4)[..., None]
        img *= tint[None, None, :].astype(np.float32)
        sig = defocus_sigma_px(pose.dz_mm if pose else 0.0, deg, scale)
        if sig > 0.05:
            img = cv2.GaussianBlur(img, (0, 0), sig)

    # noise in linear light: photon noise (Gaussian approximation of Poisson) and read noise
    clipped = np.clip(img, 0, 1)
    sd = np.sqrt(clipped / deg.full_well + deg.read_noise ** 2).astype(np.float32)
    img = clipped + rng.standard_normal(img.shape, dtype=np.float32) * sd
    out = (_to_srgb(img) * 255.0 + 0.5).astype(np.uint8)
    ok, buf = cv2.imencode(".jpg", out, [cv2.IMWRITE_JPEG_QUALITY, int(deg.jpeg_quality)])
    return cv2.imdecode(buf, cv2.IMREAD_COLOR), pose


def card_outline_px(pose: Pose, scale: float = 1.0) -> np.ndarray:
    """The card's four corners in the picture (pixels), for tests and for fitting to B-001."""
    u = np.array([-1, 1, 1, -1]) * CARD_MM[0] / 2
    v = np.array([-1, -1, 1, 1]) * CARD_MM[1] / 2
    pts, _ = card_points(pose, u, v)
    return project(pts, scale)


# ---------------------------------------------------------------- the adapter

class Camera:
    """The camera adapter the service calls (ICD-06 section 2's input side). Real and simulated cameras both
    implement `capture()`; nothing else is part of the contract. T-0043 writes this into ADR-0008."""

    def capture(self) -> Frame:                                          # pragma: no cover - interface
        raise NotImplementedError


class SyntheticCamera(Camera):
    """A camera that photographs whatever `card()` says is in front of it.

    `card` is a zero-argument callable returning the card's image (BGR, portrait) and a truth dict, or (None, {})
    for an empty station. The n-th capture uses the generator seeded with (seed, n), so a run is reproducible and
    one extra capture does not change any other picture.
    """

    def __init__(self, card, degradation: Degradation | str = "expected", seed: int = 0, scale: float = 1.0):
        self.card = card
        self.degradation = LEVELS[degradation] if isinstance(degradation, str) else degradation
        self.seed = int(seed)
        self.scale = float(scale)
        self.count = 0

    def capture(self) -> Frame:
        rng = np.random.default_rng([self.seed, self.count])
        self.count += 1
        card, truth = self.card()
        image, pose = photograph(card, self.degradation, rng, scale=self.scale)
        truth = dict(truth, pose=pose, capture=self.count - 1, seed=self.seed)
        return Frame(image, truth)


class TwinCamera(SyntheticCamera):
    """The station camera of the machine twin: sees the lower card on the cup when the head is at the photo
    station and the lights are on (`Twin.visible_printing`), the empty station when nothing is held, and the dark
    shroud when the lights are off. `source` maps a printing (the twin's stand-in for a Scryfall id) to its image.
    """

    def __init__(self, twin, source, degradation: Degradation | str = "expected", seed: int = 0, scale: float = 1.0):
        self.twin = twin
        self.source = source
        super().__init__(self._look, degradation, seed, scale)

    def capture(self) -> Frame:
        lit = bool(getattr(self.twin, "lit", True))
        base = self.degradation
        self.degradation = base if lit else base.replace(lights_on=False)
        try:
            return super().capture()
        finally:
            self.degradation = base

    def _look(self):
        printing = self.twin.visible_printing()
        if printing is None:
            return None, {"printing": None}
        return self.source(printing), {"printing": printing}


class PiCamera(Camera):
    """The real camera through Picamera2, as ADR-0006 sets it up: full sensor, fixed focus. **Untested: no Pi and
    no camera in this session.** The calls follow the Picamera2 manual as remembered, not as read [assumed]; T-0043
    and B-001 confirm them. Picamera2's "RGB888" format is laid out B, G, R in memory, which is what OpenCV and
    `recog` expect [assumed]."""

    def __init__(self, lens_position_dioptre: float = 1000.0 / DISTANCE_MM):
        from picamera2 import Picamera2                                  # only on the Pi
        from libcamera import controls
        self.cam = Picamera2()
        self.cam.configure(self.cam.create_still_configuration(main={"size": SENSOR_PX, "format": "RGB888"}))
        self.cam.set_controls({"AfMode": controls.AfModeEnum.Manual, "LensPosition": lens_position_dioptre})
        self.cam.start()

    def capture(self) -> Frame:
        return Frame(self.cam.capture_array("main"))


# ---------------------------------------------------------------- a drop-in for the recognition scorers

def synth_compatible_photograph(master_bgr, level, rng, background=110, upside_down=None, scale=0.5):
    """Same call shape as `software/recognition/synth.photograph`, so `evaluate.py` and `real_eval.py` can score
    the station camera by swapping one function (README, "Plugging into the accuracy measurement")."""
    deg = LEVELS[level].replace(background=background)
    if upside_down is not None:
        deg = deg.replace(upside_down_share=1.0 if upside_down else 0.0)
    img, _ = photograph(master_bgr, deg, rng, scale=scale)
    return img
