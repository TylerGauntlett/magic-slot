#!/usr/bin/env bash
# Install the machine's firmware host half on a Raspberry Pi 4 running Raspberry Pi OS Lite (T-0158; step 4 of the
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
#   - the recognition index (ICD-06 section 5) in ~/card-catalog/index: index.npz and index.json from the release
#     INDEX_TAG, both checked against versions.env; the one it replaces is kept in ~/card-catalog/index/previous (T-0212)
#   - the guide pages (lanes/docs/RECORD.md decision 4) in ~/card-catalog/guide, from the release GUIDE_TAG, for the
#     service's help link; while versions.env names no guide release (none is built yet) this step says so and skips
# Every version comes from versions.env and nothing else. Updates are off: Moonraker's update manager is not
# configured, the index is never fetched newer than INDEX_TAG, and a version changes only when versions.env changes
# and this script runs again. (A newer index on the user's say is the service's "Check for an update", not this.)
#
# Running it twice is harmless: a step whose result is already in place says "unchanged" and does nothing; a service
# is restarted only when something it runs changed. The calibration file (card-catalog-variables.cfg) is never
# touched. The Card Catalog service (app's, release/software/) is installed by its own script, after this one; it
# reads the index and the guide pages where this script puts them and does not fetch them again.
#
# With no network: before anything is installed, the script changes nothing, says so and exits 2; once Klipper and
# Moonraker are in place, everything already installed passes "unchanged" and only what must be downloaded is missed.
# A pinned file that cannot be downloaded can be copied into ~/card-catalog/incoming/ from another computer (USB
# stick or scp; any file name is accepted if its SHA256 is the pinned one); then run this again.
#
# Exit status: 0 all in place; 2 no network and nothing installed yet (nothing changed); 3 everything in place except
# the index or the guide pages, which could not be fetched (what to do is printed last); 1 anything else.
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
CC="$HOME/card-catalog"
IDX="$CC/index"
GUIDE="$CC/guide"
INCOMING="$CC/incoming"
RELEASES=https://github.com/TylerGauntlett/magic-slot/releases/download
restart_klipper=0
restart_moonraker=0
missed=()

say() { printf '%s\n' "install: $*"; }
die() { printf '%s\n' "install: FAIL: $*" >&2; exit 1; }
# github.com reachable on 443 (bash's own /dev/tcp: works before apt has installed anything)
online() { timeout 10 bash -c 'exec 3<> /dev/tcp/github.com/443' 2> /dev/null; }

[ "$(id -u)" -ne 0 ] || die "run this as the Pi's normal user, not root (the services run as that user)"
command -v sudo > /dev/null || die "sudo is needed"
for f in printer.cfg machine.cfg mcu-skr-mini-e3-v3.cfg; do
  [ -f "$SRC_CFG/$f" ] || die "$SRC_CFG/$f is missing: run this from a full copy of the repository"
done
for v in KLIPPER_REF KLIPPER_COMMIT MOONRAKER_REF MOONRAKER_COMMIT INDEX_TAG INDEX_SHA256 INDEX_JSON_SHA256 INDEX_FORMAT INDEX_HASH_VERSION; do
  [ -n "${!v:-}" ] || die "versions.env does not set $v"
done
# shellcheck disable=SC1091
. /etc/os-release
say "on $PRETTY_NAME ($(uname -m)), user $(id -un); Klipper $KLIPPER_REF, Moonraker $MOONRAKER_REF"
case "${VERSION_CODENAME:-}" in trixie) ;; *) say "WARNING: versions.env pins Raspberry Pi OS on Debian 13 trixie; this is ${VERSION_CODENAME:-unknown}";; esac

# 0. Network. A first install downloads Klipper, Moonraker, their Python packages and the index; with no network it
# would stop half way, so it stops here instead, before changing anything. Once both are installed, a run with no
# network still does everything that needs no download (pip is told not to look for packages).
if online; then
  net=1
else
  net=0
  if [ ! -d "$KDIR/.git" ] || [ ! -d "$MDIR/.git" ]; then
    say "no network: github.com cannot be reached, and Klipper and Moonraker are not installed yet. Nothing was changed."
    say "Connect the Pi to the internet (the Wi-Fi set in Raspberry Pi Imager, or an Ethernet cable) and run $0 again."
    exit 2
  fi
  say "WARNING: no network (github.com cannot be reached); doing only what needs no download"
  export PIP_NO_INDEX=1
fi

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
    [ "$net" = 1 ] || die "packages ${missing[*]} are missing and there is no network; connect the Pi and run this again"
    say "installing ${missing[*]}"
    sudo apt-get update -q
    sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q --no-install-recommends "${missing[@]}"
  fi
fi
# The serial port to the board belongs to group dialout (Raspberry Pi OS puts the first user in it already).
if id -nG | tr ' ' '\n' | grep -qx dialout; then :; else sudo usermod -aG dialout "$(id -un)"; say "added $(id -un) to dialout"; fi

# 2. Source at the pinned commit. A clone of the tag (not of a bare commit) keeps the tag, so Klipper reports
# "v0.14.0-0-gc9559fa", the same version string the board firmware carries (README step 5).
checkout() {  # checkout DIR URL REF COMMIT -> sets changed=1 if the tree moved
  local dir="$1" url="$2" ref="$3" commit="$4" got
  changed=0
  if [ ! -d "$dir/.git" ]; then
    git -c advice.detachedHead=false clone --quiet --depth 1 --branch "$ref" "$url" "$dir"
    changed=1
  fi
  got="$(git -C "$dir" rev-parse HEAD)"
  if [ "$got" != "$commit" ]; then
    [ "$net" = 1 ] || die "$dir must move to $ref, which needs the network; connect the Pi and run this again (nothing after this point was changed)"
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

# 6. The recognition index (ICD-06 section 5; T-0212). Exactly the release INDEX_TAG, never a newer one: both files
# must have the SHA256 pinned in versions.env, and index.json must name that index.npz and the format and hash version
# the software reads. The index it replaces goes to $IDX/previous (one step back; the older one there is dropped).
# Where the files come from, in order: $IDX/previous (a step back to a pin used before needs no download),
# $INCOMING (copied in by hand), the release on GitHub.
sha() { sha256sum "$1" | cut -d' ' -f1; }
# fetch_pinned NAME URL SHA256 DEST: put the file whose SHA256 is SHA256 at DEST, from $INCOMING or URL. Returns 1 if
# neither has it (no network, or nothing matching copied in); dies on a download whose checksum is wrong.
fetch_pinned() {
  local name="$1" url="$2" want="$3" dest="$4" f
  for f in "$INCOMING"/*; do
    if [ -f "$f" ] && [ "$(sha "$f")" = "$want" ]; then cp "$f" "$dest"; say "$name: taken from $f"; got_from+=("$INCOMING"); return 0; fi
  done
  [ "$net" = 1 ] || return 1
  if ! curl -fsSL --retry 3 --connect-timeout 15 --max-time 600 -o "$dest" "$url"; then
    say "WARNING: $name: could not download $url"; return 1
  fi
  [ "$(sha "$dest")" = "$want" ] || die "$name from $url has SHA256 $(sha "$dest"), versions.env pins $want; nothing was replaced"
  got_from+=("release")
}
mkdir -p "$IDX" "$INCOMING"
index_ok() {  # index_ok DIR: DIR holds the pinned pair
  [ -f "$1/index.npz" ] && [ -f "$1/index.json" ] && [ "$(sha "$1/index.json")" = "$INDEX_JSON_SHA256" ] &&
    [ "$(sha "$1/index.npz")" = "$INDEX_SHA256" ]
}
if index_ok "$IDX"; then
  say "index: unchanged ($INDEX_TAG)"
else
  stage="$CC/.staging-index"
  rm -rf "$stage"; mkdir -p "$stage"
  from=""; got_from=()
  if index_ok "$IDX/previous"; then
    cp "$IDX/previous/index.npz" "$IDX/previous/index.json" "$stage/"; from="$IDX/previous"
  elif fetch_pinned index.json "$RELEASES/$INDEX_TAG/index.json" "$INDEX_JSON_SHA256" "$stage/index.json" &&
       fetch_pinned index.npz "$RELEASES/$INDEX_TAG/index.npz" "$INDEX_SHA256" "$stage/index.npz"; then
    case " ${got_from[*]} " in
      *" release "*"$INCOMING"*|*"$INCOMING"*" release "*) from="the release on GitHub and $INCOMING";;
      *" release "*) from="the release on GitHub";;
      *) from="$INCOMING";;
    esac
  fi
  if [ -z "$from" ]; then
    rm -rf "$stage"
    missed+=("index: $INDEX_TAG is not on this Pi$( [ ! -f "$IDX/index.npz" ] || echo "; the index already here was left in place" ). Either run this again with the network, or download index.npz and index.json from https://github.com/TylerGauntlett/magic-slot/releases/tag/$INDEX_TAG on another computer, copy both into $INCOMING/ and run this again. Until then the machine cannot identify cards.")
  else
    # index.json is pinned by its own hash; these say the pin pair belongs together and to this software.
    meta="$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(d["sha256"], d["format"], d["hash_version"], d["printings"])' "$stage/index.json")" ||
      die "index.json of $INDEX_TAG cannot be read"
    read -r j_sha j_fmt j_hv printings <<< "$meta"
    [ "$j_sha" = "$INDEX_SHA256" ] || die "index.json names index.npz $j_sha, versions.env pins $INDEX_SHA256"
    if [ "$j_fmt" != "$INDEX_FORMAT" ] || [ "$j_hv" != "$INDEX_HASH_VERSION" ]; then
      die "index $INDEX_TAG is format $j_fmt, hash version $j_hv; this software reads format $INDEX_FORMAT, hash version $INDEX_HASH_VERSION"
    fi
    if [ -f "$IDX/index.npz" ] || [ -f "$IDX/index.json" ]; then
      rm -rf "$IDX/previous.new"; mkdir "$IDX/previous.new"
      for f in index.npz index.json; do [ ! -f "$IDX/$f" ] || mv "$IDX/$f" "$IDX/previous.new/$f"; done
      rm -rf "$IDX/previous"; mv "$IDX/previous.new" "$IDX/previous"
    fi
    chmod 0644 "$stage/index.npz" "$stage/index.json"
    mv "$stage/index.json" "$IDX/index.json"; mv "$stage/index.npz" "$IDX/index.npz"
    rm -rf "$stage"
    say "index: installed $INDEX_TAG ($printings printings) into $IDX, from $from$( [ ! -d "$IDX/previous" ] || echo "; the one it replaced is in $IDX/previous" )"
  fi
fi

# 7. The guide pages (lanes/docs/RECORD.md decision 4; T-0212). One archive, GUIDE_ASSET of the release GUIDE_TAG,
# whose top level holds index.html; unpacked whole into $GUIDE, which the service serves for its help link. The
# archive's tag and checksum are written to $GUIDE/.release so a second run can tell it is unchanged.
if [ -z "${GUIDE_TAG:-}" ]; then
  say "guide pages: none published yet (versions.env sets no GUIDE_TAG); the help link has no pages to open"
elif [ -f "$GUIDE/.release" ] && [ "$(cat "$GUIDE/.release")" = "$GUIDE_TAG $GUIDE_SHA256" ]; then
  say "guide pages: unchanged ($GUIDE_TAG)"
else
  if [ -z "${GUIDE_SHA256:-}" ] || [ -z "${GUIDE_ASSET:-}" ]; then die "versions.env sets GUIDE_TAG but not GUIDE_ASSET and GUIDE_SHA256"; fi
  stage="$CC/.staging-guide"
  rm -rf "$stage"; mkdir -p "$stage/pages"
  if fetch_pinned "$GUIDE_ASSET" "$RELEASES/$GUIDE_TAG/$GUIDE_ASSET" "$GUIDE_SHA256" "$stage/$GUIDE_ASSET"; then
    # Only plain relative paths: nothing absolute, no "..", no links, so the archive cannot write outside $GUIDE.
    if tar -tzvf "$stage/$GUIDE_ASSET" | awk '{print substr($1,1,1)}' | grep -qv '^[-d]$'; then die "$GUIDE_ASSET holds something other than files and folders"; fi
    if tar -tzf "$stage/$GUIDE_ASSET" | grep -qE '(^/|(^|/)\.\.(/|$))'; then die "$GUIDE_ASSET holds a path outside its own folder"; fi
    tar -xzf "$stage/$GUIDE_ASSET" -C "$stage/pages" --no-same-owner --no-same-permissions
    [ -f "$stage/pages/index.html" ] || die "$GUIDE_ASSET of $GUIDE_TAG has no index.html at its top level"
    chmod -R u=rwX,go=rX "$stage/pages"
    printf '%s %s\n' "$GUIDE_TAG" "$GUIDE_SHA256" > "$stage/pages/.release"
    rm -rf "$GUIDE.old"; [ ! -d "$GUIDE" ] || mv "$GUIDE" "$GUIDE.old"
    mv "$stage/pages" "$GUIDE"; rm -rf "$GUIDE.old" "$stage"
    say "guide pages: installed $GUIDE_TAG into $GUIDE ($(find "$GUIDE" -name '*.html' | wc -l) pages)"
  else
    rm -rf "$stage"
    missed+=("guide pages: $GUIDE_TAG is not on this Pi. Run this again with the network, or download $GUIDE_ASSET from https://github.com/TylerGauntlett/magic-slot/releases/tag/$GUIDE_TAG, copy it into $INCOMING/ and run this again. Until then the help link has no pages to open.")
  fi
fi

say "done. Check: HOME from the app; Klipper must report $KLIPPER_REF-0-g${KLIPPER_COMMIT:0:7} on the host and the board"
if [ "${#missed[@]}" -gt 0 ]; then
  for m in "${missed[@]}"; do say "NOT DONE: $m"; done
  exit 3
fi
