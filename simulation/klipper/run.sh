#!/usr/bin/env bash
# Run Klipper with no hardware and no Docker: fetch a pinned Klipper, build the data dictionary for its
# "Linux process" controller, then run the sample machine config and a G-code file through Klipper's batch mode.
#
#   simulation/klipper/run.sh            set up if needed, then check config/printer-batch.cfg with smoke.gcode
#   simulation/klipper/run.sh CFG GCODE  check another config and G-code file
#
# Needs: git, make, gcc, python3 with venv, network access to github.com/Klipper3d/klipper and PyPI.
# Exit 0 only if the config loads and every G-code line is accepted. Work files go in simulation/klipper/.work/.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="${KLIPPER_WORK:-$HERE/.work}"
REF="${KLIPPER_REF:-v0.14.0}"
PY="${PYTHON:-python3}"
CFG="${1:-$HERE/config/printer-batch.cfg}"
GCODE="${2:-$HERE/smoke.gcode}"
K="$WORK/klipper"

mkdir -p "$WORK"
if [ ! -d "$K/.git" ]; then
  git clone --quiet --depth 1 --branch "$REF" https://github.com/Klipper3d/klipper "$K"
fi
echo "klipper: $REF $(git -C "$K" rev-parse --short HEAD)"

if [ ! -x "$WORK/venv/bin/python" ]; then
  "$PY" -m venv "$WORK/venv"
  "$WORK/venv/bin/pip" install --quiet -r "$K/scripts/klippy-requirements.txt"
fi

if [ ! -f "$K/out/klipper.dict" ]; then
  echo "CONFIG_MACH_LINUX=y" > "$K/.config"
  make -C "$K" olddefconfig > "$WORK/make.log" 2>&1
  make -C "$K" -j"$(nproc)" >> "$WORK/make.log" 2>&1 || { tail -30 "$WORK/make.log"; exit 1; }
fi

if [ "$#" -eq 0 ]; then "$HERE/facts.sh" "$K" || true; fi

OUT="$WORK/run-$(basename "$CFG" .cfg)"
rm -rf "$OUT"; mkdir -p "$OUT"
set +e
"$WORK/venv/bin/python" "$K/klippy/klippy.py" "$CFG" -i "$GCODE" -o "$OUT/out.serial" -v \
  -d "$K/out/klipper.dict" > "$OUT/klippy.log" 2>&1
rc=$?
set -e
"$WORK/venv/bin/python" "$K/klippy/parsedump.py" "$K/out/klipper.dict" "$OUT/out.serial" > "$OUT/commands.txt" 2>/dev/null || true

# Klipper reports a rejected config or G-code line in its log, not always in its exit code.
problems="$(grep -vE '^DEBUG:' "$OUT/klippy.log" | grep -nE 'Config error|Internal error|Unknown command|Error on|Unhandled exception|^!! |shutdown' || true)"
steps="$(grep -c 'queue_step' "$OUT/commands.txt" || true)"
echo "exit code $rc; controller commands: $(wc -l < "$OUT/commands.txt"); step commands: $steps"
if [ "$rc" -ne 0 ] || [ -n "$problems" ] || [ "$steps" -eq 0 ]; then
  echo "FAIL: $CFG"
  echo "$problems" | head -20
  tail -15 "$OUT/klippy.log"
  exit 1
fi
echo "ok: $CFG loaded and $(grep -cvE '^\s*(;|$)' "$GCODE") G-code lines ran. Output in $OUT"
