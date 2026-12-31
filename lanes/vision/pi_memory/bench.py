"""The parts of measure.sh that are Python (T-0544).

    pictures FOLDER    empty.jpg, cal1..5.jpg and c001..012.jpg at the camera's 4608 x 2592, drawn (never photographs)
    identify INDEX     B-001 Part B's ident.py on them, step for step, with the process's memory after each
    watch FILE         writes the lowest MemAvailable (MB) seen, ten readings a second, until it is stopped
"""
import pathlib
import sys
import threading
import time

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "software" / "recognition"))


def available():
    for line in open("/proc/meminfo", encoding="ascii"):
        if line.startswith("MemAvailable"):
            return int(line.split()[1]) // 1024


def watch(path):
    low = 10**9
    while True:
        now = available()
        if now < low:
            low = now
            pathlib.Path(path).write_text(str(low))
        time.sleep(0.1)


def pictures(folder):
    import cv2
    import full_index
    import numpy as np
    import synth
    recs, specs = synth.make_collection(12, seed=37)
    rng = np.random.default_rng(37)
    for i, r in enumerate(recs[:12], 1):
        photo, empty, _ = full_index.station_frame(synth.render(**specs[r["id"]]), rng)
        if i == 1:
            cv2.imwrite(f"{folder}/empty.jpg", empty)
        if i <= 5:
            cv2.imwrite(f"{folder}/cal{i}.jpg", photo)
        cv2.imwrite(f"{folder}/c{i:03}.jpg", photo)
    print(f"{len(recs[:12])} pictures, {photo.shape[1]} x {photo.shape[0]}")


def vm(field):
    for line in open("/proc/self/status", encoding="ascii"):
        if line.startswith(field + ":"):
            return int(line.split()[1]) // 1024


def step(name):
    print(f"RESULT ident.py, {name}: {vm('VmRSS')} MB now, {vm('VmHWM')} MB at its highest in this step", flush=True)
    pathlib.Path("/proc/self/clear_refs").write_text("5")          # the highest starts afresh


def identify(index_path):
    import cv2
    import recog
    step("programs loaded")
    index = recog.Index.load(index_path)
    step("index loaded")
    px = 2592 / 84.348                                             # full_index.station_frame's
    cal = recog.calibrate(cv2.imread("empty.jpg"), [cv2.imread(f"cal{i}.jpg") for i in range(1, 6)], px)
    step("calibration from six pictures")
    seen, stop = [0], threading.Event()

    def reader():                                                  # tesseract is a process of its own
        while not stop.wait(0.01):
            for p in pathlib.Path("/proc").glob("[0-9]*"):
                try:
                    if (p / "comm").read_text().startswith("tesseract"):
                        seen[0] = max(seen[0], int((p / "statm").read_text().split()[1]) * 4 // 1024)
                except (OSError, IndexError):
                    pass
    threading.Thread(target=reader, daemon=True).start()
    for p in sorted(pathlib.Path().glob("c0*.jpg")):
        index.identify(cv2.imread(str(p)), station=cal)
    recog.ocr_collector_line(recog.warp(cal.crop(cv2.imread("c001.jpg")), cal.place, scale=3))   # also when no card came close
    stop.set()
    step("twelve cards identified")
    print(f"RESULT the reader (tesseract) beside it: {seen[0]} MB resident at most")


if __name__ == "__main__":
    {"pictures": pictures, "identify": identify, "watch": watch}[sys.argv[1]](sys.argv[2])
