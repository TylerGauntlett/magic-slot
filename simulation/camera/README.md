# camera — the synthetic station camera (T-0042)

Makes the pictures the photo station's camera would take, from a card image: the card held face-down on the
cup, seen from below by a Raspberry Pi Camera Module 3 at 110 mm (ADR-0006, ICD-06 section 1), lit by the two
LED strips, with perspective, defocus, uneven light, glare, exposure and colour error, sensor noise and JPEG.
Lane `sim` owns it; `vision` and `app` use it.

**It is not evidence about real photographs.** Every degradation is a parameter `[assumed]` until bench request
B-001 photographs real cards; then the parameters are fitted (below) and the model becomes a replay of the bench.

| File | What |
| --- | --- |
| `camera.py` | The model (`photograph`, `light_maps`, `defocus_sigma_px`, `card_outline_px`), the parameters (`Degradation`, `LEVELS`), and the adapter: `Camera.capture() -> Frame`, with `SyntheticCamera`, `TwinCamera` and `LensCamera` (the real camera is not here: ADR-0008, lane `vision`) |
| `accuracy.py` | Scores the recognition prototype (`software/recognition/recog.py`) on this camera; `--sweep field=a,b,c` runs one parameter across a range |
| `test_camera.py` | 19 tests: determinism, geometry against ADR-0006, light (including which side is bright, T-0157), the twin's camera, recognition through it |
| `test_lens_camera.py` | 13 tests of `LensCamera` (T-0608): where it is sharpest, its scale and time, one visit's pictures |

Needs `numpy`, `opencv-python`, `Pillow` (for the stand-in cards) and `tesseract` for the recognition test.
Run `python3 -m pytest simulation/camera -q` (about half a minute). CI runs it as `sim camera` (`.github/workflows/sim-camera.yml`)
on every change to `simulation/camera/`, `simulation/twin/` or `software/recognition/`.

## The adapter

```python
class Camera:
    def capture(self) -> Frame          # Frame.image: BGR uint8 array, the input of ICD-06 section 2
```

- `SyntheticCamera(card, level, seed, scale)` — photographs what `card()` returns (an image and a truth dict).
- `TwinCamera(twin, source, level, seed, scale)` — the twin's station camera. It sees what
  `Twin.visible_printing()` reports (the lower card on the cup, at the station, lights on), a dark frame when the
  station lights are off and the empty station otherwise. `source(printing)` returns that printing's card image.
- `LensCamera(twin, source, level, seed, scale)` — the same with a lens that can be set, so that "Calibrate the camera" sweeps its focus
  (T-0608). Settings and `for_height` are `pi_camera.py`'s. **Its optics are `[assumed]`:** the face is blurred evenly by how far the lens is from
  the height where `lanes/vision/bowed_focus.py` says a sweep over the bent card stops; the card itself is drawn flat. Used by
  `simulation/e2e/test_camera_calibration.py`; `hardware.py`'s twin, and so the playground, keep `TwinCamera`.

`Frame.truth` (printing, pose, seed, capture number) is filled only by simulated cameras, for tests. The service
must never read it. The real camera, `Picamera2Camera`, is `software/service/pi_camera.py` (ADR-0008,
T-0396); no real camera has run it yet.

**Deterministic:** capture *n* of a camera with seed *s* draws from `numpy.random.default_rng([s, n])`, so the
same seed gives the same bytes, and one extra picture in a test does not change any other.

`scale` reads the sensor at a fraction of full size (0.5 → 2304 × 1296), like a binned mode; tests use 0.25 for
speed. A full frame takes about 2.5 to 2.8 s to make on x86-64 `[measured: this session]`.

## The model

| Effect | How | Parameter (`Degradation`) |
| --- | --- | --- |
| Where the card is | Uniform draws of offset, height, in-plane rotation and tilt about each axis; half the cards upside down | `shift_mm`, `height_mm`, `yaw_deg`, `tilt_deg`, `upside_down_share` |
| Perspective | Pinhole projection of the tilted card plane (exact for a flat card), square pixels, f = 3466 px from the 41° vertical field: 31.5 px/mm at 110 mm | fixed (ADR-0006) |
| Focus | Thin lens, 4.74 mm, F1.8, focused at 110 mm + calibration error; blur circle from the height error, sigma = diameter / 4, plus a base blur | `focus_error_mm`, `blur_px` |
| Light | Two strips of Lambertian emitters (100 × 8 mm, 60 mm either side of the axis, 40 mm below the card) lighting a Lambertian card; exposure set to the brightest point of a flat card | `exposure`, `exposure_ev` |
| Glare | A gloss lobe around the mirror direction: bright where the strips' reflection falls on the card for its tilt | `glare`, `gloss_deg` |
| Lens fall-off | The share of natural cos⁴ fall-off left after the camera's correction | `vignette` |
| Colour | Per-channel white-balance error | `tint` |
| Sensor | Photon noise from the full-well figure, read noise, all in linear light; then sRGB and JPEG | `full_well`, `read_noise`, `jpeg_quality` |
| Behind the card | A flat grey | `background` (ICD-06: not black; what the camera really sees there is open, conflict 8) |
| Lights off | A dark frame with read noise | `lights_on` |

Not modelled: card curl, warp and sag (contact physics, ADR-0007), lens distortion, the camera's own sharpening and
denoising, foil and textured finishes, dust, a second card's edge showing under the first.

Levels: `clean`, `expected` (ICD-06's station as drawn: ±5 mm, ±2.5 mm) and `harsh`, named like T-0017's.

## Fitting to B-001

B-001 part A photographs real cards at the station. Each `Degradation` field says what it would be fitted from:

1. **Pose:** find the card outline in each photo (`recog.locate`), fit `Pose` with `card_outline_px` (least squares
   on the four corners); the spread of the fitted poses gives `shift_mm`, `height_mm`, `yaw_deg`, `tilt_deg`.
2. **Focus:** the edge spread of the card's border at best focus gives `blur_px`; the focus sweep gives `focus_error_mm`.
3. **Light:** a photo of a plain white card gives the light map; compare with `light_maps(Pose(), …)`. If they
   differ in shape, the strip geometry in `camera.py` is wrong, not just a parameter.
4. **Glare and gloss:** photos of a glossy and a foil card at a few tilts give `glare` and `gloss_deg`.
5. **Noise:** variance against mean over a flat patch gives `full_well` and `read_noise`.

Then rerun `accuracy.py` and compare with B-001 part B's accuracy on the same cards: if they agree, the model is a
usable replay of the bench; if not, the difference is what it misses.

## Plugging into the accuracy measurement

`accuracy.py` already scores T-0017's pipeline on this camera with the stand-in cards. For real Scryfall images,
`synth_compatible_photograph(master, level, rng, background)` has the call shape of `synth.photograph`, so
`software/recognition/real_eval.py` (lane `vision`) can score the station camera by importing it in place of
`synth.photograph` on its line `photo = synth.photograph(master, level, rng, background=background)`. That is a
proposed `vision` task, not done here (another lane's file).
