#!/usr/bin/env bash
# Install the machine's firmware host half on a Raspberry Pi 4 running Raspberry Pi OS Lite (T-0158; step 3 of the
# route in release/firmware/README.md). Run it from a copy of this repository, as the Pi's normal user (the one set in
# Raspberry Pi Imager), not as root:
#
#   release/firmware/install.sh
#
# It installs, and changes nothing else:
#   - Klipper at KLIPPER_COMMIT in ~/klipper, its Python environment in ~/klippy-env
#   - Moonraker at MOONRAKER_COMMIT in ~/moonraker, its Python environment in ~/moonraker-env
#   - the machine config (simulation/klipper/config: printer.cfg, machine.cfg, mcu-skr-mini-e3-v3.cfg) and
#     moonraker.conf in ~/printer_data/config, with the board's /dev/serial/by-id name written into the pin file
#   - two systemd services, klipper and moonraker, enabled and started
# Every version comes from versions.env and nothing else. Updates are off: Moonraker's update manager is not
# configured, and a version changes only when versions.env changes and this script runs again.
#
# Running it twice is harmless: a step whose result is already in place says "unchanged" and does nothing; a service
# is restarted only when something it runs changed. The calibration file (card-catalog-variables.cfg) is never
# touched. The Card Catalog service (app's, release/software/) is installed by its own script, after this one.
#
# Environment (all optional):
#   CARD_CATALOG_MCU_SERIAL  the board's serial path, if the board is not plugged in or more than one is
#   CARD_CATALOG_SKIP_APT=1  do not run apt (the packages are already there)
# shellcheck source-path=SCRIPTDIR
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
SRC_CFG="$ROOT/simulation/klipper/config"
# shellcheck source=versions.env
. "$HERE/versions.env"

DATA="$HOME/printer_data"
KDIR="$HOME/klipper"
KENV="$HOME/klippy-env"
MDIR="$HOME/moonraker"
MENV="$HOME/moonraker-env"
UNITS=/etc/systemd/system
BOARD_GLOB="/dev/serial/by-id/usb-Klipper_stm32g0b1xx_*"
PLACEHOLDER="/dev/serial/by-id/REPLACE_WITH_THE_BOARD_ID"
restart_klipper=0
restart_moonraker=0

say() { printf '%s\n' "install: $*"; }
die() { printf '%s\n' "install: FAIL: $*" >&2; exit 1; }

[ "$(id -u)" -ne 0 ] || die "run this as the Pi's normal user, not root (the services run as that user)"
command -v sudo > /dev/null || die "sudo is needed"
for f in printer.cfg machine.cfg mcu-skr-mini-e3-v3.cfg; do
  [ -f "$SRC_CFG/$f" ] || die "$SRC_CFG/$f is missing: run this from a full copy of the repository"
done
for v in KLIPPER_REF KLIPPER_COMMIT MOONRAKER_REF MOONRAKER_COMMIT; do
  [ -n "${!v:-}" ] || die "versions.env does not set $v"
done
# shellcheck disable=SC1091
. /etc/os-release
say "on $PRETTY_NAME ($(uname -m)), user $(id -un); Klipper $KLIPPER_REF, Moonraker $MOONRAKER_REF"
case "${VERSION_CODENAME:-}" in trixie) ;; *) say "WARNING: versions.env pins Raspberry Pi OS on Debian 13 trixie; this is ${VERSION_CODENAME:-unknown}";; esac

# 1. System packages: what Klipper's host and Moonraker need to build their Python environments and run.
# Klipper's host compiles a small C helper (gcc); Moonraker's libnacl needs libsodium, Pillow needs libjpeg and zlib.
# Not installed: Klipper's board toolchains (the board firmware is prebuilt by CI), PackageKit and polkit rules
# (only Moonraker's update manager and machine control use them, and both are off).
PKGS=(git python3-venv python3-dev libffi-dev build-essential libsodium-dev zlib1g-dev libjpeg-dev libopenjp2-7 curl)
if [ "${CARD_CATALOG_SKIP_APT:-0}" = 1 ]; then
  say "apt skipped (CARD_CATALOG_SKIP_APT=1)"
else
  missing=()
  for p in "${PKGS[@]}"; do dpkg-query -W -f='${Status}' "$p" 2> /dev/null | grep -q 'install ok installed' || missing+=("$p"); done
  if [ "${#missing[@]}" -eq 0 ]; then
    say "system packages unchanged"
  else
    say "installing ${missing[*]}"
    sudo apt-get update -q
    sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q --no-install-recommends "${missing[@]}"
  fi
fi
# The serial port to the board belongs to group dialout (Raspberry Pi OS puts the first user in it already).
if id -nG | tr ' ' '\n' | grep -qx dialout; then :; else sudo usermod -aG dialout "$(id -un)"; say "added $(id -un) to dialout"; fi

# 2. Source at the pinned commit. A clone of the tag (not of a bare commit) keeps the tag, so Klipper reports
# "v0.14.0-0-gc9559fa", the same version string the board firmware carries (README step 4).
checkout() {  # checkout DIR URL REF COMMIT -> sets changed=1 if the tree moved
  local dir="$1" url="$2" ref="$3" commit="$4" got
  changed=0
  if [ ! -d "$dir/.git" ]; then
    git -c advice.detachedHead=false clone --quiet --depth 1 --branch "$ref" "$url" "$dir"
    changed=1
  fi
  got="$(git -C "$dir" rev-parse HEAD)"
  if [ "$got" != "$commit" ]; then
    git -C "$dir" fetch --quiet --depth 1 origin "refs/tags/$ref:refs/tags/$ref"
    git -C "$dir" checkout --quiet --force "$commit"
    changed=1
  fi
  got="$(git -C "$dir" rev-parse HEAD)"
  [ "$got" = "$commit" ] || die "$url $ref is $got, versions.env pins $commit"
  if [ -n "$(git -C "$dir" status --porcelain --untracked-files=no)" ]; then
    die "$dir has local changes; move it aside and run again"
  fi
  if [ "$changed" = 1 ]; then say "$dir at $ref ($commit)"; else say "$dir unchanged ($ref)"; fi
}
checkout "$KDIR" https://github.com/Klipper3d/klipper "$KLIPPER_REF" "$KLIPPER_COMMIT"
[ "$changed" = 0 ] || restart_klipper=1
checkout "$MDIR" https://github.com/Arksine/moonraker "$MOONRAKER_REF" "$MOONRAKER_COMMIT"
[ "$changed" = 0 ] || restart_moonraker=1

# 3. Python environments, from each project's own requirements file at the pinned commit, held to the exact
# versions CI installed (pip-constraints-*.txt; a requirement that moves outside them fails here, not on the Pi).
venv() {  # venv ENV REQUIREMENTS CONSTRAINTS -> sets changed=1 if anything was installed
  local env="$1" req="$2" con="$3" before after
  changed=0
  [ -x "$env/bin/python" ] || { python3 -m venv "$env"; changed=1; }
  before="$("$env/bin/pip" freeze --all 2> /dev/null | sort)"
  # From the requirements file's folder: Moonraker's names a wheel folder relative to it.
  (cd "$(dirname "$req")" && "$env/bin/pip" install --quiet --disable-pip-version-check -r "$req" -c "$con")
  after="$("$env/bin/pip" freeze --all 2> /dev/null | sort)"
  [ "$before" = "$after" ] || changed=1
  if [ "$changed" = 1 ]; then say "$env installed"; else say "$env unchanged"; fi
}
venv "$KENV" "$KDIR/scripts/klippy-requirements.txt" "$HERE/pip-constraints-klipper.txt"
[ "$changed" = 0 ] || restart_klipper=1
venv "$MENV" "$MDIR/scripts/moonraker-requirements.txt" "$HERE/pip-constraints-moonraker.txt"
[ "$changed" = 0 ] || restart_moonraker=1
# Klipper's C helper: built now, so the first start does not wait on gcc (Klipper's own installer does the same).
if [ ! -f "$KDIR/klippy/chelper/c_helper.so" ] || [ "$restart_klipper" = 1 ]; then
  "$KENV/bin/python" -m compileall -q "$KDIR/klippy" > /dev/null
  "$KENV/bin/python" "$KDIR/klippy/chelper/__init__.py"
  say "Klipper's C helper built"
fi

# 4. The machine config. Files are replaced only when they differ, and each replaced one is said.
mkdir -p "$DATA/config" "$DATA/logs" "$DATA/comms" "$DATA/gcodes" "$DATA/database" "$DATA/systemd"
place() {  # place SRC DEST [service-to-restart]
  if [ -f "$2" ] && cmp -s "$1" "$2"; then return 0; fi
  install -m 0644 "$1" "$2"
  say "wrote $2"
  case "${3:-}" in klipper) restart_klipper=1;; moonraker) restart_moonraker=1;; esac
}
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
place "$SRC_CFG/printer.cfg" "$DATA/config/printer.cfg" klipper
place "$SRC_CFG/machine.cfg" "$DATA/config/machine.cfg" klipper

# The board's serial name: the one board plugged in, else the name an earlier run wrote, else the placeholder
# (Klipper then reports that it cannot reach the board, and running this again with the board plugged in fixes it).
serial="${CARD_CATALOG_MCU_SERIAL:-}"
if [ -z "$serial" ]; then
  # shellcheck disable=SC2206
  found=($BOARD_GLOB)
  if [ "${#found[@]}" -gt 1 ]; then die "more than one Klipper board: ${found[*]}; set CARD_CATALOG_MCU_SERIAL"; fi
  if [ -e "${found[0]}" ]; then serial="${found[0]}"; fi
fi
if [ -z "$serial" ] && [ -f "$DATA/config/mcu-skr-mini-e3-v3.cfg" ]; then
  serial="$(sed -n 's/^serial: *//p' "$DATA/config/mcu-skr-mini-e3-v3.cfg" | head -1)"
fi
serial="${serial:-$PLACEHOLDER}"
case "$serial" in *[[:space:]\|\&\;]*) die "board serial path '$serial' has a character this script will not write";; esac
sed "s|^serial: $PLACEHOLDER\$|serial: $serial|" "$SRC_CFG/mcu-skr-mini-e3-v3.cfg" > "$TMP/mcu-skr-mini-e3-v3.cfg"
grep -qx "serial: $serial" "$TMP/mcu-skr-mini-e3-v3.cfg" || die "the pin file's serial line is not '$PLACEHOLDER'"
place "$TMP/mcu-skr-mini-e3-v3.cfg" "$DATA/config/mcu-skr-mini-e3-v3.cfg" klipper
if [ "$serial" = "$PLACEHOLDER" ]; then
  say "WARNING: no board found at $BOARD_GLOB; plug the board in by USB and run this again"
else
  say "board: $serial"
fi

# Moonraker: Klipper's socket, the machine's own addresses only (ADR-0011: no remote access in the MVP; the service
# and the screen run on this Pi), no update manager (versions change only through versions.env).
cat > "$TMP/moonraker.conf" << EOF
# Written by release/firmware/install.sh (T-0158). Running the script again rewrites it.
[server]
host: 127.0.0.1
port: 7125
klippy_uds_address: $DATA/comms/klippy.sock

[authorization]
trusted_clients:
    127.0.0.0/8
    ::1/128
EOF
place "$TMP/moonraker.conf" "$DATA/config/moonraker.conf" moonraker
printf 'MOONRAKER_DATA_PATH="%s"\n' "$DATA" > "$TMP/moonraker.env"
place "$TMP/moonraker.env" "$DATA/systemd/moonraker.env" moonraker

# 5. Services. Klipper's command line is the one Klipper's own installer writes, with the paths above.
user="$(id -un)"
cat > "$TMP/klipper.service" << EOF
# Written by release/firmware/install.sh (T-0158).
[Unit]
Description=Klipper host (Card Catalog)
After=network-online.target
Wants=udev.target
Before=moonraker.service

[Service]
Type=simple
User=$user
RemainAfterExit=yes
WorkingDirectory=$KDIR
ExecStart=$KENV/bin/python $KDIR/klippy/klippy.py $DATA/config/printer.cfg -I $DATA/comms/klippy.serial -l $DATA/logs/klippy.log -a $DATA/comms/klippy.sock
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
cat > "$TMP/moonraker.service" << EOF
# Written by release/firmware/install.sh (T-0158).
[Unit]
Description=Moonraker, Klipper's API server (Card Catalog)
Requires=network-online.target
After=network-online.target klipper.service

[Service]
Type=simple
User=$user
RemainAfterExit=yes
EnvironmentFile=$DATA/systemd/moonraker.env
WorkingDirectory=$MDIR
ExecStart=$MENV/bin/python $MDIR/moonraker/moonraker.py -d \$MOONRAKER_DATA_PATH
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
units_changed=0
for s in klipper moonraker; do
  if [ -f "$UNITS/$s.service" ] && cmp -s "$TMP/$s.service" "$UNITS/$s.service"; then continue; fi
  sudo install -m 0644 "$TMP/$s.service" "$UNITS/$s.service"
  say "wrote $UNITS/$s.service"
  units_changed=1
  if [ "$s" = klipper ]; then restart_klipper=1; else restart_moonraker=1; fi
done

if [ ! -d /run/systemd/system ]; then
  say "WARNING: systemd is not running here, so the services are written but not started"
else
  [ "$units_changed" = 0 ] || sudo systemctl daemon-reload
  for s in klipper moonraker; do
    systemctl is-enabled --quiet "$s" 2> /dev/null || { sudo systemctl enable --quiet "$s"; say "$s enabled"; }
    if [ "$s" = klipper ]; then r=$restart_klipper; else r=$restart_moonraker; fi
    if ! systemctl is-active --quiet "$s"; then
      sudo systemctl start "$s"; say "$s started"
    elif [ "$r" = 1 ]; then
      sudo systemctl restart "$s"; say "$s restarted"
    else
      say "$s unchanged, left running"
    fi
  done
fi
say "done. Check: HOME from the app; Klipper must report $KLIPPER_REF-0-g${KLIPPER_COMMIT:0:7} on the host and the board"
