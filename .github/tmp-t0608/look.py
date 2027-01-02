import sys, time, types
sys.path[:0] = ["simulation/camera", "software/service"]
import cv2, numpy as np
import camera as C, focus
rng = np.random.default_rng(0)
card = cv2.resize(rng.integers(0, 255, (117, 84, 3), np.uint8), (672, 936), interpolation=cv2.INTER_NEAREST)
t = types.SimpleNamespace(station_visits=1, lit=True, station_offset_mm=0.0, held=[types.SimpleNamespace(uid=1)], visible_printing=lambda: "a",
                          camera_waits=lambda **k: None)
for scale in (0.3, 0.5):
    plain = C.TwinCamera(t, lambda p: card, "expected", scale=scale)
    lens = C.LensCamera(t, lambda p: card, "expected", scale=scale)
    for name, cam in (("TwinCamera", plain), ("LensCamera", lens)):
        cam.capture()
        a = time.time()
        for i in range(6):
            picture = cam.capture().image
        b = time.time()
        for i in range(6):
            focus.sharpness(picture, 30.1 * scale, (88.0, 63.0)[::-1])
        print(f"{sys.platform} scale {scale} {name}: {(b - a) / 6:.3f} s a picture, {(time.time() - b) / 6:.3f} s its sharpness", flush=True)
