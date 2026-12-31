#!/usr/bin/env bash
# The motion client against the Moonraker and Klipper that release/firmware/install.sh has installed for this user, with a
# simulated board (T-0353). Leaves the installed folders, configs and services as they are: everything runs from a temporary
# folder, on its own sockets and port. Needs gcc, make, and Python with pytest. Arguments go to pytest (-k stop, say).
# Then the shell lines of the first-build page, B-007 (T-0507, first_build.py): these need port 7125 free, as the page names it, port 80,
# curl, and the service's libraries (release/software/install.sh lists Debian's).
#   run.sh pick_rig.py ...    in their place: the scripts and commands of the pick rig's page, B-002 (T-0546, pick_rig.py), on port 7125 as well.
#   Elsewhere: KLIPPER, MOONRAKER (checkouts), KLIPPER_PY, MOONRAKER_PY (their Python), MOONRAKER_CONF (may be empty).
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
export KLIPPER="${KLIPPER:-$HOME/klipper}" MOONRAKER="${MOONRAKER:-$HOME/moonraker}"
export KLIPPER_PY="${KLIPPER_PY:-$HOME/klippy-env/bin/python}" MOONRAKER_PY="${MOONRAKER_PY:-$HOME/moonraker-env/bin/python}"
export MOONRAKER_CONF="${MOONRAKER_CONF-$HOME/printer_data/config/moonraker.conf}"
work="$(mktemp -d /tmp/moonraker-live.XXXXXX)"            # short: a Unix socket's path may have 107 characters
echo "Klipper $(git -C "$KLIPPER" describe --tags --always), Moonraker $(git -C "$MOONRAKER" describe --tags --always), logs in $work"
"$here/build_board.sh" "$KLIPPER" "$work/board"
export BOARD_ELF="$work/board/out/klipper.elf"
tests=("$here/live.py" "$here/first_build.py")
if [ "${1:-}" = pick_rig.py ]; then tests=("$here/pick_rig.py"); shift; fi
python3 -m pytest "${tests[@]}" -v -s -p no:cacheprovider --basetemp="$work/t" "$@"
