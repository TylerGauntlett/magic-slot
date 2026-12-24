#!/usr/bin/env bash
# Build the control board's firmware from the pinned Klipper, check it is the file the release names, and load the
# real machine config (real board pins + machine.cfg) against that build's own data dictionary (T-0117).
#
#   release/firmware/build.sh            build, compare with FIRMWARE_SHA256, check the real config; exit 0 if all hold
#   release/firmware/build.sh --print    also print the new hash (for a pull request that changes a pin)
#
# Needs: git, make, python3, and the Arm toolchain (Ubuntu: apt install gcc-arm-none-eabi libnewlib-arm-none-eabi).
# Needs the simulator set up first (simulation/klipper/run.sh), whose Python environment runs Klipper's host here.
# Output: release/firmware/.work/firmware.bin (not committed; CI uploads it). The builder never runs this:
# they download firmware.bin (lanes/fw/findings/T-0117.md, the install route).
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
WORK="$HERE/.work"
SIMWORK="${KLIPPER_WORK:-$ROOT/simulation/klipper/.work}"
# shellcheck disable=SC1091
. "$HERE/versions.env"
K="$WORK/klipper"
mkdir -p "$WORK"

if [ ! -d "$K/.git" ]; then
  git clone --quiet --depth 1 --branch "$KLIPPER_REF" https://github.com/Klipper3d/klipper "$K" 2>/dev/null
fi
got="$(git -C "$K" rev-parse HEAD)"
[ "$got" = "$KLIPPER_COMMIT" ] || { echo "FAIL: $KLIPPER_REF is $got, versions.env pins $KLIPPER_COMMIT"; exit 1; }

gcc_v="$(arm-none-eabi-gcc --version | head -1)"
gcc_ok=1
case "$gcc_v" in *"$ARM_GCC_VERSION"*) ;; *) gcc_ok=0; echo "WARNING: toolchain '$gcc_v' is not $ARM_GCC_VERSION: the hash will differ";; esac
# Klipper's build compresses its data dictionary into the firmware with the build Python's zlib, so that library is
# part of the pin too (a zlib-ng Python gave a file 8 bytes longer). The canonical build is Ubuntu 24.04's own Python.
BPY="${BUILD_PYTHON:-/usr/bin/python3}"
zlib_v="$("$BPY" -c 'import zlib; print(zlib.ZLIB_RUNTIME_VERSION)')"
[ "$zlib_v" = "$BUILD_ZLIB_VERSION" ] || echo "WARNING: $BPY uses zlib $zlib_v, not $BUILD_ZLIB_VERSION: the hash will differ"

cp "$HERE/skr-mini-e3-v3.config" "$K/.config"
make -C "$K" PYTHON="$BPY" olddefconfig > "$WORK/make.log" 2>&1
make -C "$K" clean >> "$WORK/make.log" 2>&1
make -C "$K" PYTHON="$BPY" -j"$(nproc)" >> "$WORK/make.log" 2>&1 || { tail -30 "$WORK/make.log"; exit 1; }
cp "$K/out/klipper.bin" "$WORK/firmware.bin"
cp "$K/out/klipper.dict" "$WORK/klipper-skr-mini-e3-v3.dict"
sum="$(sha256sum "$WORK/firmware.bin" | cut -d' ' -f1)"
ver="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' "$WORK/klipper-skr-mini-e3-v3.dict")"
echo "firmware.bin: $(stat -c %s "$WORK/firmware.bin") bytes, sha256 $sum, Klipper $ver, built with $gcc_v and zlib $zlib_v"
[ "${1:-}" != "--print" ] || echo "FIRMWARE_SHA256=$sum"
bad=0
if [ "$sum" != "$FIRMWARE_SHA256" ]; then
  bad=1
  echo "FAIL: sha256 differs from versions.env FIRMWARE_SHA256 ($FIRMWARE_SHA256)"
  # Say plainly which input moved, so a changed runner is not mistaken for a changed firmware (T-0158).
  if [ "$gcc_ok" = 0 ]; then
    echo "  Cause: the Arm compiler is '$gcc_v', not the pinned $ARM_GCC_VERSION. Klipper writes the compiler version into"
    echo "  the file, so the hash moved with the compiler, not with Klipper or the config. Build with the pinned toolchain"
    echo "  (versions.env ARM_GCC_DEB) or, if the compiler change is meant, update ARM_GCC_VERSION and FIRMWARE_SHA256 together."
  elif [ "$zlib_v" != "$BUILD_ZLIB_VERSION" ]; then
    echo "  Cause: the build Python's zlib is $zlib_v, not $BUILD_ZLIB_VERSION; it compresses Klipper's command list into the file."
  else
    echo "  The compiler and zlib are the pinned ones, so Klipper, skr-mini-e3-v3.config or the build itself changed the file."
  fi
fi
case "$ver" in "$KLIPPER_REF"-0-g*) ;; *) echo "FAIL: built version $ver is not the pinned tag $KLIPPER_REF"; bad=1;; esac

# The real machine config, as the Pi will load it, against this board's data dictionary in Klipper's batch mode:
# every pin name must exist on this processor and every smoke.gcode line must run (no hardware involved).
PY="$SIMWORK/venv/bin/python"
[ -x "$PY" ] || { echo "FAIL: run simulation/klipper/run.sh first (it sets up $PY)"; exit 1; }
CFG="$ROOT/simulation/klipper/config"
check() {  # check PINFILE NAME -> rc and problems
  cat > "$WORK/$2.cfg" <<EOF
[include $1]
[include $CFG/machine.cfg]
[save_variables]
filename: $WORK/variables.cfg
[gcode_macro _HAS_TRACK_COUNT]
gcode:
  {% if not printer.endstop_phase.last_home.stepper_x %}
    { action_raise_error("no step count for stepper_x") }
  {% endif %}
EOF
  # After the smoke run (it homes): with the real pins' TMC drivers Klipper gives the X motor's step count, which HOME
  # needs to notice a stalled track motor (machine.cfg _TRACK, T-0369). mcu-linux.cfg has no driver and no count.
  { cat "$ROOT/simulation/klipper/smoke.gcode"; echo; echo _HAS_TRACK_COUNT; } > "$WORK/$2.gcode"
  rm -f "$WORK/variables.cfg"
  set +e
  "$PY" "$SIMWORK/klipper/klippy/klippy.py" "$WORK/$2.cfg" -i "$WORK/$2.gcode" \
    -o "$WORK/$2.serial" -v -d "$WORK/klipper-skr-mini-e3-v3.dict" > "$WORK/$2.log" 2>&1
  rc=$?
  set -e
  problems="$(grep -vE '^DEBUG:' "$WORK/$2.log" | grep -E 'Config error|Internal error|Unknown command|Error on|Error evaluating|Unhandled exception|^!! |shutdown|not a valid pin' || true)"
}
check "$CFG/mcu-skr-mini-e3-v3.cfg" real-board
steps="$("$PY" "$SIMWORK/klipper/klippy/parsedump.py" "$WORK/klipper-skr-mini-e3-v3.dict" "$WORK/real-board.serial" 2>/dev/null | grep -c queue_step || true)"
if [ "$rc" -ne 0 ] || [ -n "$problems" ] || [ "$steps" -eq 0 ]; then
  echo "FAIL: the real board config does not load or run against the board's data dictionary"; echo "$problems" | head; bad=1
else
  echo "ok: real board pins + machine.cfg loaded against the SKR Mini E3 V3.0 dictionary; smoke.gcode ran ($steps step commands), HOME has the track motor's step count"
fi
sed 's/PUMP=PC8/PUMP=PZ9/' "$CFG/mcu-skr-mini-e3-v3.cfg" > "$WORK/bad-pin-skr.cfg"
check "$WORK/bad-pin-skr.cfg" bad-board
if [ "$rc" -eq 0 ]; then echo "FAIL: a pin this processor does not have (PZ9) was accepted"; bad=1; else echo "ok: a pin the board does not have is rejected"; fi
exit $bad
