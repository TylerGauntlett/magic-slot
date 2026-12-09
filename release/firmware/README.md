# `release/firmware/` — how the firmware reaches the machine

The builder never compiles anything (T-0117; promise C-113). There are two pieces of firmware, and each gets onto the
machine by copying a file someone else built.

| Piece | Runs on | The builder gets it as | Built by |
| --- | --- | --- | --- |
| Klipper's controller half (`firmware.bin`) | the SKR Mini E3 V3.0 board | one file, copied to a microSD card | CI, `fw-board` workflow, from `versions.env` and `skr-mini-e3-v3.config` |
| Klipper's host half, Moonraker, the machine config | the Raspberry Pi 4 | Raspberry Pi OS Lite, then `install.sh`, which fetches the pinned versions | the Pi itself, by the script (Klipper's host compiles a small helper library on first start; nobody types a build command) |

## The route, in outline (the setup guide turns this into steps)

1. **Pi card.** Write the Raspberry Pi OS Lite (64-bit) image named in `versions.env` to a microSD card with
   Raspberry Pi Imager, setting the user name, Wi-Fi and SSH in the Imager's settings. Check the download against
   `PIOS_SHA256` if fetched by hand.
2. **Board card.** Copy `firmware.bin` (from this release) onto an empty FAT32 microSD card, named exactly
   `firmware.bin`. Put it in the board's slot, power the board, wait, power off, take the card out. Klipper's own
   instructions for this board flash it this way [verified: Klipper v0.14.0 config/generic-bigtreetech-skr-mini-e3-v3.0.cfg,
   2026-12-05]. The board keeps the firmware; it is never flashed again unless `KLIPPER_REF` changes.
3. **Install.** On the Pi, as the user set in Imager (not root), from a copy of this repository:
   `release/firmware/install.sh`. It installs Klipper at `KLIPPER_COMMIT` and Moonraker at `MOONRAKER_COMMIT`, each
   in its own Python environment held to `pip-constraints-*.txt`, copies `printer.cfg`, `machine.cfg` and the pin
   file from `simulation/klipper/config/` to `~/printer_data/config/`, writes the board's
   `/dev/serial/by-id/usb-Klipper_stm32g0b1xx_…` name into the pin file, writes `moonraker.conf` (the Pi's own
   address only, no update manager), and enables and starts the `klipper` and `moonraker` services. Plug the board in
   by USB first; if it was not, run the script again once it is. Running it again is always harmless: nothing
   already in place is rewritten, and a service restarts only when something it runs changed. The calibration file
   (`card-catalog-variables.cfg`) is never touched. Updates are off: a version changes only when this file changes
   and the script runs again. The Card Catalog service is installed after this, by its own script (`release/software/`).
4. **Check.** `HOME` from the app. The host and the board must report the same Klipper version
   (`v0.14.0-0-gc9559fa`); a mismatch means step 2 was skipped.

## Files

| File | What |
| --- | --- |
| `versions.env` | Every pinned version, each with its evidence: Klipper, Moonraker, the Pi OS image and its SHA256, the Arm toolchain, and the firmware's SHA256 |
| `skr-mini-e3-v3.config` | Klipper's build options for the board (six lines; `make olddefconfig` fills in the rest) |
| `install.sh` | Step 3 on the Pi: Klipper, Moonraker, the machine config and both services, every version from `versions.env` (T-0158) |
| `pip-constraints-klipper.txt`, `pip-constraints-moonraker.txt` | The exact Python packages in each environment; `install.sh` installs nothing else |
| `test-install.sh` | CI's check of `install.sh` (workflow `fw-pi-install`): run twice on arm64 Debian 13 with systemd, then `HOME` and `smoke.gcode` through Moonraker to a simulated board |
| `build.sh` | Builds `firmware.bin`, fails unless its SHA256 is `FIRMWARE_SHA256`, then loads the real board's pin file and `machine.cfg` against the board's own data dictionary and runs `smoke.gcode` in batch mode; a wrong pin name must be rejected |

`firmware.bin` itself is not committed: CI uploads it as the artifact `card-catalog-board-firmware`. The file
depends on the Arm compiler and on the zlib of the Python that builds it (Klipper compresses its command list into
the firmware), so `versions.env` pins both (the compiler as exact Ubuntu package versions, `ARM_*_DEB`, which
`fw-board` installs; if the hash moves, `build.sh` says whether the compiler or zlib moved) and the canonical build is
GitHub's ubuntu-24.04 runner. Two CI runs, one
with Python 3.11 and one with the system Python 3.12, both on zlib 1.3, gave the same SHA256; a session whose Python
uses zlib-ng gave a file 8 bytes longer, which `build.sh` warns about [measured: fw-board runs and this session,
2026-12-05].
