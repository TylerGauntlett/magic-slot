# `release/firmware/` — how the firmware reaches the machine

The builder never compiles anything (T-0117; promise C-113). There are two pieces of firmware, and each gets onto the
machine by copying a file someone else built.

| Piece | Runs on | The builder gets it as | Built by |
| --- | --- | --- | --- |
| Klipper's controller half (`firmware.bin`) | the SKR Mini E3 V3.0 board | one file, copied to a microSD card | CI, `fw-board` workflow, from `versions.env` and `skr-mini-e3-v3.config`; published on the release `FIRMWARE_TAG` |
| Klipper's host half, Moonraker, the machine config | the Raspberry Pi 4 | Raspberry Pi OS Lite, then `install.sh`, which fetches the pinned versions | the Pi itself, by the script (it compiles Klipper's small helper library and three Python packages while it installs; nobody types a build command) |
| The recognition index, the guide pages | the Raspberry Pi 4, for the Card Catalog service | `install.sh` downloads them from this repository's releases, pinned in `versions.env` | CI: `vision-index` builds and publishes the index (ICD-06 section 5); `guide-pages` builds and publishes the guides in `release/guide/` as web pages |

## The route, in outline (steps 1 and 2 are chapters 10 and 9 of the assembly guide, the rest is in the setup guide)

1. **Pi card.** In Raspberry Pi Imager choose **Raspberry Pi OS Lite (64-bit)** from Imager's own list, set the user
   name, Wi-Fi and SSH on its customisation pages, and write the microSD card (`release/guide/ASSEMBLY.md` step 10.1, on the open bases; T-0461). The
   list holds the newest image, not the one named in `versions.env`: `PIOS_IMAGE` is the one CI runs the install in,
   and Imager may skip its customisation pages for a downloaded file (finding T-0162). Both are Debian 13, which is
   what `install.sh` needs; it brings every other version itself.

   **If Imager's Lite (64-bit) is a newer Debian than 13:** take **Raspberry Pi OS (Legacy) Lite (64-bit)** if that one
   is Debian 13. Raspberry Pi keeps the generation before as Legacy: in December 2026 the current one is Debian 13 and
   Legacy is Debian 12 [verified: https://www.raspberrypi.com/software/operating-systems/, 2026-12-23]. On any other
   generation, or a 32-bit system, `install.sh` stops before changing anything and says so (exit 1): its Python
   packages are pinned as files for Debian 13's Python. If neither entry is Debian 13 any more, this release is too
   old for a new card, and a newer release of the project is needed.
2. **Board card** (done first, while the bases are open: the board's slot is out of reach in the closed machine, T-0300). Download `firmware.bin` from the release
   page <https://github.com/TylerGauntlett/magic-slot/releases/tag/firmware-20261227> (`FIRMWARE_TAG` in `versions.env`; the file stands under
   "Assets") and copy it onto an empty FAT32 microSD card, named exactly
   `firmware.bin`. Put it in the board's slot, power the board, wait one full minute, power off, take
   the card out. The minute is six times what the board's maker gives, "the update will complete after 10S"
   [verified: https://global.bttwiki.com/SKR%20MINI%20E3.html, 2026-12-13]; do not cut the power before it is over. Klipper's own
   instructions for this board flash it this way [verified: Klipper v0.14.0 config/generic-bigtreetech-skr-mini-e3-v3.0.cfg,
   2026-12-05]. The board keeps the firmware; it is never flashed again unless `KLIPPER_REF` changes.
3. **Copy this repository to the Pi.** Log in to the Pi (keyboard and screen, or `ssh <user>@<hostname>.local` with
   the names set in Imager) and, as that user:

   ```
   sudo apt-get update && sudo apt-get install -y git
   git clone --depth 1 https://github.com/TylerGauntlett/magic-slot ~/magic-slot
   ```

   The repository is public, so no account or key is needed. The clone takes `main` until the first release: the tag
   is made when the order point (gate G3) is met, at the commit that met it, and the setup guide's command gains
   `--branch <tag>` in the same change. A tag before then would name a set that has not passed. `fw-pi-install` checks
   that this clone gives a runnable `install.sh`. A Pi with no internet cannot install at all (Klipper, Moonraker and
   their packages are downloaded), so copying the folder from another computer saves nothing: connect the Pi first.
4. **Install.** On the Pi, as the user set in Imager (not root): `~/magic-slot/release/firmware/install.sh`. It
   installs Klipper at `KLIPPER_COMMIT` and Moonraker at `MOONRAKER_COMMIT`, each in its own Python environment held
   to `pip-build-tools.txt` and `pip-constraints-*.txt` (exact versions and SHA256s, from pypi.org only), copies
   `printer.cfg`, `machine.cfg` and the pin file from `simulation/klipper/config/` to `~/printer_data/config/`, writes
   the board's `/dev/serial/by-id/usb-Klipper_stm32g0b1xx_…` name into the pin file, writes `moonraker.conf` (the Pi's
   own address only, no update manager), and enables and starts the `klipper` and `moonraker` services. Plug the board
   in by USB first; if it was not, run the script again once it is. Running it again is always harmless: nothing
   already in place is rewritten, and a service restarts only when something it runs changed. The calibration file
   (`card-catalog-variables.cfg`) is never touched by the script. The `klipper` service reads it before each start, with
   `~/printer_data/systemd/check-variables.py`: a file that lost power half written, on which Klipper would not start, is
   moved to `card-catalog-variables.cfg.damaged` beside it (`.damaged-2` and so on if there is one already), and
   `journalctl -u klipper` says so (ICD-03 section 3 c). Updates are off: a version changes only when this file changes and
   the script runs again. The Card Catalog service is installed after this, by its own script (`release/software/`).

   The same run puts two things there for the service (T-0212), which reads them where they are and does not fetch
   them again:

   | What | Where on the Pi | From | Checked |
   | --- | --- | --- | --- |
   | Recognition index (`index.npz`, `index.json`) | `~/card-catalog/index/`; the one it replaced in `~/card-catalog/index/previous/` | release `INDEX_TAG` (`index-20261204`), never a newer one by itself | both files' SHA256 as pinned; `index.json` names that `index.npz` and format `INDEX_FORMAT`, hash version `INDEX_HASH_VERSION` |
   | Guide pages (`index.html` and the rest) | `~/card-catalog/guide/`, served by the service for its help link | asset `GUIDE_ASSET` of release `GUIDE_TAG` (`guide-20261226`), never a newer one by itself | the archive's SHA256 as pinned; only plain files and folders inside its own folder |

   A newer index comes with a newer release of this software, whose `INDEX_TAG` has moved ("Moving the card data's pin"
   below), and the script run again; the app has no button for it. The pin is a floor: an index newer than `INDEX_TAG`
   (by the Default Cards date in its `index.json`) can only have been put there by hand or by a newer release, and the
   script keeps it and says `index: kept …`; to put the pinned one back over it, run `CARD_CATALOG_INDEX=pinned release/firmware/install.sh`. Whenever the script replaces an
   index, the one it replaces goes to `previous/`, and its line says so; the older one that was in `previous/` is
   removed, and the line says that too. An index it cannot read, or whose two files do not belong together, is
   replaced by the pin whatever its date. The service reads the index only when it starts, so when a run has replaced the
   index and the service (`card-catalog`) is running, the script restarts it and says so just before: the machine then moves by
   itself, home and along the wall. A service that is stopped or not installed is left alone.

   **If it is interrupted** (power cut, Ctrl-C), run it again: nothing is lost. The new index or guide folder is built
   whole beside the old one and swapped in by renaming; the next run finishes a swap that was ready, or puts the old
   folder back, and says which. A refused download or archive leaves nothing behind.

   **If it says `FAIL:`** (exit 1), the line says what stopped it. When that was a program it called (`apt-get`, `git`,
   `pip`), that program's own message is just above. Put it right and run it again. A file you edited in `~/klipper` or
   `~/moonraker` stops it too, before that folder is touched: move the folder aside.
   A lock that a git cut off by a power cut or a stop left in either folder is removed, and the script says so; while
   another git is running it waits up to two minutes, then stops and leaves the lock alone.

   **If it stops for the network.** Exit 2: no network before Klipper, Moonraker and their Python packages were in;
   nothing was changed; connect the Pi and run it again. Exit 3: everything is installed except the index or the guide
   pages, which could not be downloaded; the last lines (`NOT DONE: …`) say which. Either run the script again once
   the Pi is online, or download the files from the release page it names on another computer, copy them into
   `~/card-catalog/incoming/` (USB stick or `scp`; the file names do not matter, the checksum decides) and run it
   again. Once a file is installed, its copy in `incoming/` is removed (a line says so); a file there that matches
   nothing needed is left, and named. Until the index is there the machine cannot identify cards. The script needs
   `github.com` and `pypi.org` for a first install; once Klipper and Moonraker are in, either one missing only skips
   what needs it.
5. **Check.** The host and the board must report the same Klipper version
   (`v0.14.0-0-gc9559fa`); a mismatch means step 2 was skipped.
   Then the motors and switches, before anything sends `HOME`: `release/firmware/check-motors.py` with the words `switches`, `track`,
   `reach`, `lift` and `start`, in that order (setup guide, steps 4.7 to 4.12). A person sees each switch read and each axis move
   5 mm the right way; a motor that turns the other way is turned round in `~/printer_data/config/card-catalog-direction-<axis>.cfg`,
   which the install never touches. Only the last word lets the Card Catalog service start. After the 24 V plug was out Klipper
   stays stopped; `check-motors.py` starts it again by itself (T-0480), and by hand it is `sudo systemctl restart klipper`.

## Moving the card data's pin

For whoever maintains this repository, not for the builder. A new index is published about once a month
(`.github/workflows/vision-index.yml`), and nobody gets it until the pin moves. The `board` check warns on every pull request,
"Pinned card data", while a newer one is published.

1. From the repository's folder, run `python3 lanes/fw/index_pin.py --pins`. It downloads the newest index and compares its
   format and hash version with the ones pinned, and the renumbered sets it was audited with (`audit.renumbered_sets`)
   with `RENUMBERED_SETS` in `software/recognition/recog.py`. If it says "Do not move the pin", the software has to change first.
2. Put the five `INDEX_` lines it prints (the tag, the SHA256 of each file, the format, the hash version) into
   `versions.env`, and the new tag into the comment above them (with today's date and the number of printings) and into step 4's table above.
3. Open a pull request with that and nothing else. `fw-pi-install` installs the new index on a clean machine; `board` stops warning.

## Files

| File | What |
| --- | --- |
| `versions.env` | Every pinned version, each with its evidence: Klipper, Moonraker, the Pi OS image and its SHA256, the Arm toolchain, the firmware's SHA256 and its release, the index release and its two SHA256s, the guide release and its SHA256 |
| `skr-mini-e3-v3.config` | Klipper's build options for the board (six lines; `make olddefconfig` fills in the rest) |
| `install.sh` | Step 4 on the Pi: Klipper, Moonraker, the machine config and both services (T-0158), the index and the guide pages (T-0212), every version from `versions.env` |
| `check-motors.py` | Step 5's check of every switch and motor by a person, before the machine's first `HOME` (T-0448); `test-check-motors.py` runs it against a stand-in Moonraker |
| `pip-constraints-klipper.txt`, `pip-constraints-moonraker.txt`, `pip-build-tools.txt` | The exact Python packages in each environment, with the SHA256 of the file the Pi takes, and the pip and setuptools both use; `install.sh` installs nothing else |
| `pin-hashes.py` | Writes those SHA256s from PyPI after a version in the three files is changed |
| `test-install.sh` | CI's check of `install.sh` (workflow `fw-pi-install`): run twice with systemd, on arm64 Debian 13 and on the files of the pinned Pi OS image, then `HOME` and `smoke.gcode` through Moonraker to a simulated board; `check-motors.py` against it; the index (wrong checksum of either file and format refused, a pin change keeping the old one, a newer index kept, a run killed at each point of the swap), the guide pages (the pinned release file for file, a wrong checksum refused, a new pin, no pin), the service restarted only when its index was replaced (T-0356), and unsafe archives (also with the bad entry among 6,000), what makes the install stop (an edited clone, a program that fails, another Debian), and runs with no network, one after a restart without it |
| `build.sh` | Builds `firmware.bin`, fails unless its SHA256 is `FIRMWARE_SHA256`, then loads the real board's pin file and `machine.cfg` against the board's own data dictionary and runs `smoke.gcode` in batch mode; a wrong pin name must be rejected |

`firmware.bin` itself is not committed. Every run of `fw-board` uploads it as the artifact `card-catalog-board-firmware`, which
expires; the copy the builder takes is the one on the release `FIRMWARE_TAG`, which does not (T-0356). **When the file changes**,
put the new `FIRMWARE_SHA256` and a new `FIRMWARE_TAG` (`firmware-` and the date) in one pull request, with the new name in step 2
above and in the assembly guide's step 9.2, then run the workflow on that branch with "publish" ticked: it builds the file again,
publishes it only if its SHA256 is the pinned one, and never replaces a release. Until then `fw-board` warns on the pull request,
and it fails on `main` and at the order point. The file
depends on the Arm compiler and on the zlib of the Python that builds it (Klipper compresses its command list into
the firmware), so `versions.env` pins both (the compiler as exact Ubuntu package versions, `ARM_*_DEB`, which
`fw-board` installs; if the hash moves, `build.sh` says whether the compiler or zlib moved) and the canonical build is
GitHub's ubuntu-24.04 runner. Two CI runs, one
with Python 3.11 and one with the system Python 3.12, both on zlib 1.3, gave the same SHA256; a session whose Python
uses zlib-ng gave a file 8 bytes longer, which `build.sh` warns about [measured: fw-board runs and this session,
2026-12-05].
