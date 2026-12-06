#!/bin/sh
# Pi parity check (T-0043, ADR-0008). Runs the Pi-side Python code on arm64 Debian 13 "trixie" (the base of the
# pinned Raspberry Pi OS, release/firmware/versions.env) with the distribution's own packages, as the Pi would have
# them from apt, never from pip. Run from the repository root inside that container:
#   sh simulation/pi/parity.sh
# Prints the platform facts, runs the five Pi-side suites, then times recognition on stand-in photos. The time is a
# GitHub arm64 runner's, not a Pi 4's: it says the code runs on arm64, not how fast it runs on the Pi (ADR-0008 §5).
set -eu
echo "== platform"
echo "arch:     $(uname -m)"
. /etc/os-release && echo "os:       $PRETTY_NAME"
python3 - <<'PY'
import platform, sqlite3
import numpy, cv2, PIL, pytest
print(f"python:   {platform.python_version()}")
print(f"sqlite:   {sqlite3.sqlite_version}")
print(f"numpy:    {numpy.__version__}")
print(f"opencv:   {cv2.__version__}")
print(f"pillow:   {PIL.__version__}")
print(f"pytest:   {pytest.__version__}")
PY
echo "tesseract: $(tesseract --version 2>&1 | head -n 1)"

echo "== suites"
for suite in software/service simulation/twin software/recognition simulation/camera simulation/e2e; do
  echo "-- $suite"
  python3 -m pytest "$suite" -q -p no:cacheprovider
done

echo "== recognition time on stand-in photos (this runner, not a Pi 4)"
WORK=$(mktemp -d)
python3 software/recognition/cli.py demo-data "$WORK" --n 200 --photos 20 --seed 1
python3 software/recognition/cli.py build-index --bulk "$WORK/bulk.json" --images "$WORK/images" --out "$WORK/index.npz"
python3 software/recognition/cli.py identify --index "$WORK/index.npz" "$WORK"/photos/*.jpg > "$WORK/out.jsonl"
python3 - "$WORK/out.jsonl" <<'PY'
import json, statistics, sys
rows = [json.loads(l) for l in open(sys.argv[1])]
secs = sorted(r["seconds"] for r in rows)
print(f"photos: {len(rows)}  exact: {sum(r['outcome'] == 'exact' for r in rows)}  "
      f"median s: {statistics.median(secs):.3f}  max s: {secs[-1]:.3f}")
PY
echo "== parity: pass"
