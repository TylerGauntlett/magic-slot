#!/usr/bin/env bash
# Run Klipper with no hardware and no Docker: fetch a pinned Klipper, build the data dictionary for its
# "Linux process" controller, then run the sample machine config and a G-code file through Klipper's batch mode.
#
#   simulation/klipper/run.sh            set up if needed, then: smoke.gcode must run clean, every refusal in
#                                        refuse.gcode must be reported, and test_macros.py must pass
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


# run_klippy CFG GCODE [NAME] -> sets OUT (.work/run-NAME), rc, problems, steps
run_klippy() {
  OUT="$WORK/run-${3:-$(basename "$1" .cfg)}"
  rm -rf "$OUT"; mkdir -p "$OUT"
  rm -f /tmp/card-catalog-variables.cfg
  set +e
  "$WORK/venv/bin/python" "$K/klippy/klippy.py" "$1" -i "$2" -o "$OUT/out.serial" -v \
    -d "$K/out/klipper.dict" > "$OUT/klippy.log" 2>&1
  rc=$?
  set -e
  "$WORK/venv/bin/python" "$K/klippy/parsedump.py" "$K/out/klipper.dict" "$OUT/out.serial" > "$OUT/commands.txt" 2>/dev/null || true
  # Klipper reports a rejected config or G-code line in its log, not always in its exit code.
  problems="$(grep -vE '^DEBUG:' "$OUT/klippy.log" | grep -nE 'Config error|Internal error|Unknown command|Error on|Error evaluating|Unhandled exception|^!! |shutdown|^WARNING:root:Move out of range' || true)"
  steps="$(grep -c 'queue_step' "$OUT/commands.txt" || true)"
  echo "exit code $rc; controller commands: $(wc -l < "$OUT/commands.txt"); step commands: $steps"
}

# 1. A config and a G-code file that must be accepted line for line.
run_klippy "$CFG" "$GCODE"
if [ "$rc" -ne 0 ] || [ -n "$problems" ] || [ "$steps" -eq 0 ]; then
  echo "FAIL: $CFG"
  echo "$problems" | head -20
  grep -vE "^DEBUG:" "$OUT/klippy.log" | tail -60; "$HERE/facts.sh" "$K" || true
  exit 1
fi
echo "ok: $CFG loaded and $(grep -cvE '^\s*(;|$)' "$GCODE") G-code lines ran. Output in $OUT"
[ "$#" -eq 0 ] || exit 0

# 2. Commands the firmware must refuse: each "; expect: N TEXT" line of refuse.gcode must be reported N times.
# Klipper logs a macro's own error once as "ERROR:root:Error evaluating '<macro>': gcode.CommandError: <text>"
# and its own move errors as "WARNING:root:<text>". Batch mode carries on after a refused line and exits non-zero.
run_klippy "$CFG" "$HERE/refuse.gcode" refuse
bad=0
while read -r _ _ n text; do
  got="$(grep -cE "^(ERROR:root:Error evaluating .*CommandError: |WARNING:root:)$text" "$OUT/klippy.log" || true)"
  echo "refused $got x $text"
  if [ "$got" -ne "$n" ]; then echo "FAIL: expected $n x '$text'"; bad=1; fi
done < <(grep '^; expect:' "$HERE/refuse.gcode")
want="$(grep '^; expect:' "$HERE/refuse.gcode" | awk '{s+=$3} END {print s}')"
all="$(grep -cE "^(ERROR:root:Error evaluating|WARNING:root:Move out of range)" "$OUT/klippy.log" || true)"
if [ "$all" -ne "$want" ]; then echo "FAIL: $all refusals logged, $want expected"; bad=1; fi
if echo "$problems" | grep -qE 'Config error|Internal error|Unhandled exception|shutdown'; then echo "FAIL: more than refusals"; bad=1; fi
[ "$bad" -eq 0 ] || { grep -vE "^DEBUG:" "$OUT/klippy.log" | grep -E "^(ERROR|WARNING)" | tail -60; "$HERE/facts.sh" "$K" || true; exit 1; }
echo "ok: every refusal in refuse.gcode was reported, and nothing else went wrong"

# 3. The macros rendered with Jinja2 against a model of the machine (no Klipper needed for this part).
CC_KLIPPER="$K" "$WORK/venv/bin/python" "$HERE/test_macros.py"   # T-0293: one check runs Klipper's own homing.py

# 4. The Klipper documentation and source lines this config relies on; fails if a relied-on message has changed.
"$HERE/facts.sh" "$K"

# 5. The motor currents Klipper programs from the real pin file, against what its comment says (T-0201).
"$WORK/venv/bin/python" "$HERE/driver_currents.py" "$K"
"$WORK/venv/bin/python" "$HERE/driver_currents.py" "$K" --self-test
