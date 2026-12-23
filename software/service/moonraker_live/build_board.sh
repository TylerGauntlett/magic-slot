#!/usr/bin/env bash
# Build the simulated board: Klipper's "Linux process" controller with board_gpio.c in place of its gpio.c (T-0353).
#   build_board.sh KLIPPER_FOLDER OUT_FOLDER     leaves OUT_FOLDER/out/klipper.elf; the Klipper folder is not changed
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
rm -rf "$2"; cp -r "$1" "$2"
cp "$here/board_gpio.c" "$2/src/linux/gpio.c"
echo CONFIG_MACH_LINUX=y > "$2/.config"
{ make -C "$2" olddefconfig && make -C "$2" -j"$(nproc)"; } > "$2/make.log" 2>&1 || { tail -30 "$2/make.log"; exit 1; }
ls -l "$2/out/klipper.elf"
