#!/usr/bin/env bash
# Install the Card Catalog service on the Raspberry Pi (T-0354). Run it after release/firmware/install.sh, from the same
# copy of this repository, as the same user (not root):
#
#   release/software/install.sh
#
# It installs, and changes nothing else:
#   - the libraries the service uses, from Debian's own packages, the camera's and the pins' from Raspberry Pi's (apt); never with pip
#   - the service's program in ~/card-catalog-service
#   - one systemd service, card-catalog, which runs as this user and answers on port 80
#   - a second one, card-catalog-screen, which shows the app on the panel on the lift tower (T-0521): a browser full screen, its
#     program in ~/card-catalog-screen. Without a panel on the Pi's DISPLAY socket it is skipped, and the first does not notice
#   - on Raspberry Pi OS it switches the header's I2C bus on, which the vacuum sensor is on (raspi-config)
# It downloads neither the recognition index nor the guide pages: the firmware install put them in ~/card-catalog
# (ICD-06 section 5). The catalog, also in ~/card-catalog, is never touched.
#
# The service is started, and starts with the Pi, only once its program can run the real machine. Until then
# (software/service/hardware.py, MISSING_ON_A_PI) it is installed switched off, and the last lines say so.
# Nor does it start before a person has checked the motors and the home switches: its first command is HOME, which trusts both
# (T-0448). release/firmware/check-motors.py writes ~/card-catalog/motors-checked, the unit waits for that file, and the
# last line here says so.
#
# Running it twice is harmless: what is in place says "unchanged", and the service restarts only when its program or
# its unit changed. Interrupted at any point, run it again.
#
# Exit status: 0 all in place; 1 anything else, always with a "FAIL:" line.
set -Eeuo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
APP="$HOME/card-catalog-service"
DATA="$HOME/card-catalog"
SCREEN="$HOME/card-catalog-screen"
CHECKED="$DATA/motors-checked"  # the name is also in card-catalog.service and in check-motors.py
UNIT=/etc/systemd/system/card-catalog.service
SCREEN_UNIT=/etc/systemd/system/card-catalog-screen.service
# What the program is made of, at the places it has in this repository: the files find each other by them. Of each
# folder its Python files, without the tests; the three documents hold the pocket table, the catalog's schema and the
# machine's speeds, which the program reads. The simulated machine (simulation/) is part of it: the service still takes
# numbers and the calibration's geometry from it, and "--hardware twin" runs the whole service without a machine.
FOLDERS=(software/service software/recognition simulation/twin simulation/camera)
FILES=(docs/interfaces/ICD-01-wall.json docs/interfaces/ICD-05-catalog-schema.md simulation/klipper/config/machine.cfg
       software/app/web/index.html software/app/web/app.js software/app/web/app.css)     # the app, which api.py serves at /
# Raspberry Pi's own packages, which Debian does not have: the camera's library (T-0396), and what gpiozero reads the tray switches with
# (T-0395). The vacuum sensor needs no library.
PI_PKGS=(python3-picamera2 python3-lgpio)
PKGS=(python3 python3-numpy python3-opencv python3-pil python3-starlette python3-uvicorn tesseract-ocr tesseract-ocr-eng python3-gpiozero)
# The machine's own screen: a browser, its sandbox, what gives the browser a screen on a system without a desktop, and letters.
PKGS+=(chromium chromium-sandbox cage fonts-dejavu-core)

say() { printf '%s\n' "install: $*"; }
die() { printf '%s\n' "install: FAIL: $*" >&2; exit 1; }
failed() {  # a program that fails where nothing here handles it: status 1 and a line, whatever its own status was
  [ "$BASH_SUBSHELL" -eq 0 ] || return 0
  die "a step stopped with status $1 (line $2: ${3%%$'\n'*}); what it said is above. Put that right and run $0 again"
}
trap 'failed "$?" "$LINENO" "$BASH_COMMAND"' ERR

[ "$(id -u)" -ne 0 ] || die "run this as the Pi's normal user, not root (the service runs as that user)"
command -v sudo > /dev/null || die "sudo is needed"
for f in "${FILES[@]}" software/service/serve.py; do
  [ -f "$ROOT/$f" ] || die "$ROOT/$f is missing: run this from a full copy of the repository"
done
# shellcheck disable=SC1091
. /etc/os-release
[ "${VERSION_CODENAME:-}" = trixie ] || die "this release is made for Raspberry Pi OS Lite (64-bit) on Debian 13 trixie; this is ${VERSION_CODENAME:-unknown}. Nothing was changed"
if [ -e "$DATA" ] && [ ! -O "$DATA" ]; then
  die "$DATA belongs to $(stat -c %U "$DATA"), not to $(id -un): run this as the user who ran release/firmware/install.sh. Nothing was changed"
fi
case "$HOME" in *[!A-Za-z0-9/._-]*) die "the home folder's name '$HOME' has a character this script will not write into a unit";; esac
say "on $PRETTY_NAME ($(uname -m)), user $(id -un)"

# 1. Libraries, from Debian (ADR-0008 section 4): its security team patches them, with the rest of the Pi. The camera's and the pins' come from
#    Raspberry Pi's archive, which every Raspberry Pi OS image is set up for; Lite does not have the camera's installed.
if [ -f /etc/rpi-issue ]; then
  PKGS+=("${PI_PKGS[@]}")
else
  say "WARNING: this is not Raspberry Pi OS, so ${PI_PKGS[*]} are not installed: no picture can be taken and no tray switch read"
fi
missing=()
for p in "${PKGS[@]}"; do
  [[ "$(dpkg-query -W -f='${Status}' "$p" 2> /dev/null || true)" = *"install ok installed" ]] || missing+=("$p")
done
if [ "${#missing[@]}" -eq 0 ]; then
  say "system packages unchanged"
else
  say "installing ${missing[*]}"
  if ! sudo apt-get -o DPkg::Lock::Timeout=600 update -q ||
     ! sudo DEBIAN_FRONTEND=noninteractive apt-get -o DPkg::Lock::Timeout=600 install -y -q --no-install-recommends "${missing[@]}"; then
    die "the packages could not be installed; what apt said is above. If the Pi is not on the network, connect it and run $0 again. Nothing else was changed"
  fi
fi

# The vacuum sensor's bus (ICD-02 section 3) is off in a new Raspberry Pi OS. raspi-config says 0 for on.
if command -v raspi-config > /dev/null; then
  i2c() { sudo raspi-config nonint get_i2c 2> /dev/null || true; }
  if [ "$(i2c)" = 0 ]; then
    say "I2C unchanged: on"
  else
    sudo raspi-config nonint do_i2c 0 || true  # judged by what it then says of itself
    [ "$(i2c)" = 0 ] || die "I2C could not be switched on; what raspi-config said is above. Switch it on with 'sudo raspi-config' (Interface Options, I2C) and run $0 again"
    say "I2C switched on"
  fi
  [ -e /dev/i2c-1 ] || say "WARNING: /dev/i2c-1 is not there yet, so the vacuum sensor cannot be read. Restart the Pi"
fi

# 2. The program. Built whole beside the installed one, tried, and only then renamed into its place.
if [ ! -d "$APP" ] && [ -d "$APP.old" ]; then mv -T "$APP.old" "$APP"; fi  # both left by a run that was cut off
rm -rf "$APP.new" "$APP.old"
OWED=.restart-owed  # in the program's folder until systemd runs what was written, also if this run is cut off before that
trap 'rm -rf "$APP.new"' EXIT
for d in "${FOLDERS[@]}"; do
  mkdir -p "$APP.new/$d"
  for f in "$ROOT/$d"/*.py; do
    case "${f##*/}" in test_*|conftest.py) ;; *) install -m 0644 "$f" "$APP.new/$d/";; esac
  done
done
for f in "${FILES[@]}"; do mkdir -p "$APP.new/${f%/*}"; install -m 0644 "$ROOT/$f" "$APP.new/$f"; done
if [ -d "$APP" ] && diff -rq -x __pycache__ -x "$OWED" "$APP.new" "$APP" > /dev/null; then
  say "$APP unchanged"
else
  (cd "$APP.new/software/service" && PYTHONDONTWRITEBYTECODE=1 python3 -c 'import serve, hardware, station; hardware.drawn_wall(2); station._recog()') ||
    die "the program does not load with this Pi's libraries; what Python said is above. The installed one, if any, was left as it was"
  : > "$APP.new/$OWED"
  if [ -d "$APP" ]; then mv -T "$APP" "$APP.old"; fi
  mv -T "$APP.new" "$APP"
  rm -rf "$APP.old"
  say "wrote $APP"
fi

# The screen's program, two small files. The unit starts it anew when one of them, or the app, has changed.
SCREEN_OWED=.restart-owed
mkdir -p "$SCREEN"
if [ ! -e "$APP/$OWED" ] && cmp -s "$HERE/screen.py" "$SCREEN/screen.py" && cmp -s "$HERE/screen.html" "$SCREEN/screen.html"; then
  say "$SCREEN unchanged"
else
  : > "$SCREEN/$SCREEN_OWED"
  install -m 0644 "$HERE/screen.py" "$HERE/screen.html" "$SCREEN/"
  say "wrote $SCREEN"
fi

# 3. The systemd services.
tmp="$(mktemp)"
trap 'rm -rf "$APP.new" "$tmp"' EXIT
groups=
for g in video gpio i2c; do if getent group "$g" > /dev/null; then groups+="${groups:+ }$g"; fi; done
sed -e "s|@USER@|$(id -un)|g" -e "s|@HOME@|$HOME|g" -e "s|@GROUPS@|$groups|g" "$HERE/card-catalog.service" > "$tmp"
if [ -f "$UNIT" ] && cmp -s "$tmp" "$UNIT"; then
  say "$UNIT unchanged"
else
  : > "$APP/$OWED"
  sudo install -m 0644 "$tmp" "$UNIT"
  say "wrote $UNIT"
fi
sed -e "s|@USER@|$(id -un)|g" -e "s|@HOME@|$HOME|g" "$HERE/card-catalog-screen.service" > "$tmp"
if [ -f "$SCREEN_UNIT" ] && cmp -s "$tmp" "$SCREEN_UNIT"; then
  say "$SCREEN_UNIT unchanged"
else
  : > "$SCREEN/$SCREEN_OWED"
  sudo install -m 0644 "$tmp" "$SCREEN_UNIT"
  say "wrote $SCREEN_UNIT"
fi
lacking="$(cd "$APP/software/service" && PYTHONDONTWRITEBYTECODE=1 python3 -c 'import hardware; print("\n".join(hardware.MISSING_ON_A_PI))')"

if [ ! -d /run/systemd/system ]; then
  say "WARNING: systemd is not running here, so the service is written but not started"
else
  if [ -e "$APP/$OWED" ] || [ -e "$SCREEN/$SCREEN_OWED" ]; then sudo systemctl daemon-reload; fi
  if [ -z "$lacking" ] && ! systemctl is-enabled --quiet card-catalog; then
    sudo systemctl enable --quiet card-catalog; say "card-catalog enabled: it starts with the Pi"
  fi
  if systemctl is-active --quiet card-catalog; then
    if [ ! -f "$CHECKED" ]; then
      sudo systemctl stop card-catalog; say "card-catalog stopped"
    elif [ -e "$APP/$OWED" ]; then
      sudo systemctl reset-failed card-catalog 2> /dev/null || true  # nor may the unit's limit of starts, which counts this one too
      sudo systemctl restart card-catalog; say "card-catalog restarted"
    else
      say "card-catalog unchanged, left running"
    fi
  elif [ -z "$lacking" ] && [ -f "$CHECKED" ]; then
    sudo systemctl reset-failed card-catalog 2> /dev/null || true  # an earlier failure must not hold this start back
    sudo systemctl start card-catalog; say "card-catalog started"
  fi
  rm -f "$APP/$OWED"

  # The screen last: it opens what the service answers. Nothing here fails the install, because a phone shows the same app.
  if ! systemctl is-enabled --quiet card-catalog-screen; then
    sudo systemctl enable --quiet card-catalog-screen; say "card-catalog-screen enabled: it starts with the Pi"
  fi
  if [ ! -e "$SCREEN/$SCREEN_OWED" ] && systemctl is-active --quiet card-catalog-screen; then
    say "card-catalog-screen unchanged, left running"
  else
    sudo systemctl reset-failed card-catalog-screen 2> /dev/null || true
    sudo systemctl restart card-catalog-screen || true   # up to 10 s without a panel: the unit looks for one that long
    if systemctl is-active --quiet card-catalog-screen; then
      say "card-catalog-screen started: the app is on the machine's own screen"
    else
      say "no screen found on the Pi's DISPLAY socket: use the app on a phone. A screen connected later shows it after a restart of the Pi"
    fi
  fi
  rm -f "$SCREEN/$SCREEN_OWED"
fi

# 4. What the person should know.
[ -f "$DATA/index/index.npz" ] ||
  say "WARNING: no card data in $DATA/index, so the machine cannot name cards. release/firmware/install.sh puts it there; this script does not"
[ -f /etc/systemd/system/moonraker.service ] ||
  say "WARNING: Moonraker is not installed, so the service has no machine to drive. Run release/firmware/install.sh"
if [ -n "$lacking" ]; then
  say "NOT SWITCHED ON: this release's program cannot run the real machine yet. It is installed, and nothing starts it. Missing:"
  while IFS= read -r line; do say "  - $line"; done <<< "$lacking"
  say "To see it on a simulated machine: python3 $APP/software/service/serve.py --hardware twin, then http://$(hostname).local:8080/api/v1/status"
elif [ ! -f "$CHECKED" ]; then
  say "done: the service waits, and no motor turns, until the motors and switches are checked: $ROOT/release/firmware/check-motors.py switches"
else
  say "done: http://$(hostname).local"
fi
