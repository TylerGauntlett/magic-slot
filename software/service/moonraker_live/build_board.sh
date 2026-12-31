#!/usr/bin/env bash
# Build the simulated board: Klipper's "Linux process" controller with board_gpio.c in place of its gpio.c (T-0353).
#   build_board.sh KLIPPER_FOLDER OUT_FOLDER     leaves OUT_FOLDER/out/klipper.elf; the Klipper folder is not changed
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
rm -rf "$2"; cp -r "$1" "$2"
cp "$here/board_gpio.c" "$2/src/linux/gpio.c"
cp "$here/board_tmcuart.c" "$2/src/tmcuart.c"        # the motor drivers, for a configuration that has them (T-0546)
# A step more than 1 ms late stops the board ("Stepper too far in past"), which a busy virtual machine does by itself. Here it gets
# the 100 ms Klipper's own Linux timer allows. A real board has its own timer and is not late.
grep -q 'timer_from_us(1000))$' "$2/src/stepper.c" || { echo "stepper.c has changed: look at the lateness limit"; exit 1; }
sed -i 's/-timer_from_us(1000))$/-timer_from_us(100000))/' "$2/src/stepper.c"
echo CONFIG_MACH_LINUX=y > "$2/.config"
{ make -C "$2" olddefconfig && make -C "$2" -j"$(nproc)"; } > "$2/make.log" 2>&1 || { tail -30 "$2/make.log"; exit 1; }
ls -l "$2/out/klipper.elf"
