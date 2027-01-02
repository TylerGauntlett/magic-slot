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
#   - a check that the klipper service runs before Klipper, ~/printer_data/systemd/check-variables.py: a calibration file
#     that lost power half written, on which Klipper would not start, is moved aside (T-0348; ICD-03 section 3 c)
#   - the recognition index (ICD-06 section 5) in ~/card-catalog/index: index.npz and index.json from the release
#     INDEX_TAG, both checked against versions.env; the one it replaces is kept in ~/card-catalog/index/previous (T-0212);
#     an installed index newer than INDEX_TAG (put there by hand or by a newer release) is kept and said (T-0256)
#   - the guide pages (lanes/docs/RECORD.md decision 4) in ~/card-catalog/guide, from the release GUIDE_TAG, for the
#     service's help link; if versions.env names no guide release (GUIDE_TAG empty) this step says so and skips
# Every version comes from versions.env and nothing else. Updates are off: Moonraker's update manager is not
# configured, the index is never fetched newer than INDEX_TAG, and a version changes only when versions.env changes
# and this script runs again.
#
# Running it twice is harmless: a step whose result is already in place says "unchanged" and does nothing; a service
# is restarted only when something it runs changed. This script never touches the
# calibration file (card-catalog-variables.cfg). The Card Catalog service (app's, release/software/) is installed by its own script, after this one; it
# reads the index and the guide pages where this script puts them and does not fetch them again.
#
# With no network (github.com or pypi.org unreachable): until Klipper, Moonraker and their Python packages are in, the
# script changes nothing, says so and exits 2; once they are in, what is installed passes "unchanged" and only
# what must be downloaded is missed. Interrupted at any point, it loses nothing: run it again (step 6 says how).
# A pinned file that cannot be downloaded can be copied into ~/card-catalog/incoming/ from another computer (USB
# stick or scp; any file name is accepted if its SHA256 is the pinned one); then run this again.
#
# Exit status: 0 all in place; 2 no network and nothing installed yet (nothing changed); 3 everything in place except
# the index or the guide pages, which could not be fetched (what to do is printed last); 1 anything else, always with a
# "FAIL:" line, also when a program the script calls (apt-get, git, pip) is what failed (T-0213).
#
# Environment (all optional):
#   CARD_CATALOG_MCU_SERIAL  the board's serial path, if the board is not plugged in or more than one is
#   CARD_CATALOG_SKIP_APT=1  do not run apt (the packages are already there)
#   CARD_CATALOG_INDEX=pinned  install INDEX_TAG even over a newer index (which then goes to previous/)
# shellcheck source-path=SCRIPTDIR
set -Eeuo pipefail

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
# A program that fails where nothing here handles it ends the run with status 1 and a line, never with its own status:
# pip can end with 2 or 3, which this script keeps for "nothing was changed" and "NOT DONE" (T-0213). In a subshell the trap leaves the
# status alone; the main shell then comes here with it.
failed() {
  [ "$BASH_SUBSHELL" -eq 0 ] || return 0
  die "a step stopped with status $1 (line $2: ${3%%$'\n'*}); what it said is above. Nothing is lost: put that right and run $0 again"
}
trap 'failed "$?" "$LINENO" "$BASH_COMMAND"' ERR
# HOST reachable on 443 (bash's own /dev/tcp: works before apt has installed anything). Two hosts matter: github.com
# (Klipper, Moonraker, the index and the guide pages; release files are then served from a GitHub download host,
# whose failure is caught by curl) and pypi.org (the Python packages). apt's mirror is whatever the Pi is set to.
reach() { timeout 10 bash -c "exec 3<> /dev/tcp/$1/443" 2> /dev/null; }

[ "$(id -u)" -ne 0 ] || die "run this as the Pi's normal user, not root (the services run as that user)"
command -v sudo > /dev/null || die "sudo is needed"
[ -f "$HERE/check-variables.py" ] || die "$HERE/check-variables.py is missing: run this from a full copy of the repository"
for f in printer.cfg machine.cfg mcu-skr-mini-e3-v3.cfg; do
  [ -f "$SRC_CFG/$f" ] || die "$SRC_CFG/$f is missing: run this from a full copy of the repository"
done
for v in KLIPPER_REF KLIPPER_COMMIT MOONRAKER_REF MOONRAKER_COMMIT INDEX_TAG INDEX_SHA256 INDEX_JSON_SHA256 INDEX_FORMAT INDEX_HASH_VERSION; do
  [ -n "${!v:-}" ] || die "versions.env does not set $v"
done
# shellcheck disable=SC1091
. /etc/os-release
say "on $PRETTY_NAME ($(uname -m)), user $(id -un); Klipper $KLIPPER_REF, Moonraker $MOONRAKER_REF"
# The Python packages are pinned as files for Debian 13's Python on 64-bit Arm, so on anything else pip would refuse them
# half way through: refuse first, with what to do (T-0213; release/firmware/README.md step 1).
if [ "${VERSION_CODENAME:-}" != trixie ] || [ "$(dpkg --print-architecture)" != arm64 ]; then
  die "this release is made for Raspberry Pi OS Lite (64-bit) on Debian 13 trixie; this is ${VERSION_CODENAME:-unknown}, $(dpkg --print-architecture). Nothing was changed. Write the card again with that system: if Raspberry Pi Imager's Lite (64-bit) is newer than Debian 13, take the Legacy Lite (64-bit) if that is Debian 13"
fi

# 0. Network. A first install downloads Klipper, Moonraker, their Python packages and the index; with either host
# missing it would stop half way, so it stops here instead, before changing anything. The same without pypi.org while a
# Python environment lacks a pinned package (a first run cut off after the clones). Once all of that is in, a run
# without a host still does everything that does not need it (pip is told not to look for packages without pypi.org).
pins() { sed -n 's/^\([A-Za-z0-9_.-]*==[^ ]*\).*/\1/p' "$@"; }  # the name==version lines of pip-*.txt, without hashes
env_ready() {  # env_ready ENV CONSTRAINTS: ENV holds every pinned package at its version
  local have
  [ -x "$1/bin/pip" ] || return 1
  have="$("$1/bin/pip" freeze --all 2> /dev/null)" || return 1
  [ -z "$(pins "$HERE/pip-build-tools.txt" "$2" | grep -vxF -f <(printf '%s\n' "$have") || true)" ]
}
github=0; pypi=0
if reach github.com; then github=1; fi
if reach pypi.org; then pypi=1; fi
unreached="$( [ "$github" = 1 ] || printf 'github.com '; [ "$pypi" = 1 ] || printf 'pypi.org ' )"
unreached="${unreached% }"
if [ "$github" = 1 ] || [ "$pypi" = 1 ]; then net=1; else net=0; fi
if [ -n "$unreached" ]; then
  lacking=""
  if [ ! -d "$KDIR/.git" ] || [ ! -d "$MDIR/.git" ]; then
    lacking="Klipper and Moonraker are not installed yet"
  elif [ "$pypi" = 0 ] && ! { env_ready "$KENV" "$HERE/pip-constraints-klipper.txt" && env_ready "$MENV" "$HERE/pip-constraints-moonraker.txt"; }; then
    lacking="the Python packages of Klipper and Moonraker are not all installed yet"
  fi
  if [ -n "$lacking" ]; then
    say "no network: ${unreached// / and } cannot be reached, and $lacking. Nothing was changed."
    say "Connect the Pi to the internet (the Wi-Fi set in Raspberry Pi Imager, or an Ethernet cable) and run $0 again."
    exit 2
  fi
  if [ "$net" = 0 ]; then
    say "WARNING: no network ($unreached cannot be reached); doing only what needs no download"
  else
    say "WARNING: $unreached cannot be reached; doing only what does not need it"
  fi
  [ "$pypi" = 1 ] || export PIP_NO_INDEX=1
fi

# 1. System packages: what Klipper's host and Moonraker need to build their Python environments and run.
# Klipper's host compiles a small C helper (gcc); Moonraker's libnacl needs libsodium, Pillow needs libjpeg and zlib.
# Not installed: Klipper's board toolchains (the board firmware is prebuilt by CI), PackageKit and polkit rules
# (only Moonraker's update manager and machine control use them, and both are off). No versions are given: Debian's
# mirrors keep only the newest version of a package, so a pinned one would stop the install at the next security
# update (T-0213). What was installed is in /var/log/apt/history.log. A fresh Pi may be updating itself: wait for it.
PKGS=(git python3-venv python3-dev libffi-dev build-essential libsodium-dev zlib1g-dev libjpeg-dev libopenjp2-7 curl)
if [ "${CARD_CATALOG_SKIP_APT:-0}" = 1 ]; then
  say "apt skipped (CARD_CATALOG_SKIP_APT=1)"
else
  missing=()
  for p in "${PKGS[@]}"; do [[ "$(dpkg-query -W -f='${Status}' "$p" 2> /dev/null || true)" = *"install ok installed" ]] || missing+=("$p"); done
  if [ "${#missing[@]}" -eq 0 ]; then
    say "system packages unchanged"
  else
    [ "$net" = 1 ] || die "packages ${missing[*]} are missing and there is no network; connect the Pi and run this again"
    say "installing ${missing[*]}"
    sudo apt-get -o DPkg::Lock::Timeout=600 update -q
    sudo DEBIAN_FRONTEND=noninteractive apt-get -o DPkg::Lock::Timeout=600 install -y -q --no-install-recommends "${missing[@]}"
  fi
fi
# The serial port to the board belongs to group dialout (Raspberry Pi OS puts the first user in it already).
case " $(id -nG) " in *" dialout "*) ;; *) sudo usermod -aG dialout "$(id -un)"; say "added $(id -un) to dialout";; esac

# git's own locks in a clone (T-0601). Klipper asks git about its folder at every start, and a git that loses power, or is
# stopped, at the wrong moment leaves .git/index.lock behind for good. "git status" passes over it in silence; the
# first "git checkout" after it, releases later, ends with 128. git names every lock *.lock and no branch or tag may end so.
# Any running git counts, not only one that stands in DIR: "--git-dir" works on a clone from elsewhere.
GIT_WAIT="${CARD_CATALOG_TEST_GIT_WAIT:-120}"  # seconds; the variable exists for test-install.sh and nothing else
git_locks() { find "$1/.git" -name '*.lock' -printf '%i %T@ %p\n' 2> /dev/null | sort || true; }
running_gits() {  # the process numbers of every git that runs; from /proc, because pgrep may not be installed
  { cat /proc/[0-9]*/stat 2> /dev/null || true; } | sed -n 's/^\([0-9]*\) (git\(-[^)]*\)\{0,1\}) [^ZX].*/\1/p'
}
unlock() {  # unlock DIR: wait for a git at work, remove what a dead one left
  local dir="$1" locks gits told=0 until=$((SECONDS + GIT_WAIT)) f
  while locks="$(git_locks "$dir")"; [ -n "$locks" ]; do
    gits="$(running_gits)"
    # The same files before and after looking: whoever made them was there to be seen, and no git is, so nobody holds them.
    if [ -z "$gits" ] && [ "$(git_locks "$dir")" = "$locks" ]; then
      while read -r _ _ f; do
        rm -f "$f"
        say "removed $f, left behind by a git that was cut off (a power cut, or a stop); no git is running"
      done <<< "$locks"
      return 0
    fi
    if [ "$SECONDS" -ge "$until" ]; then
      die "another git is still at work after $GIT_WAIT s (process ${gits//$'\n'/, }) and $dir is locked, so nothing was changed there. Let it finish, or restart the Pi, and run $0 again"
    fi
    [ "$told" = 1 ] || say "waiting for another git to finish, because $dir is locked (up to $GIT_WAIT s)"
    told=1
    sleep 1
  done
}

# 2. Source at the pinned commit. A clone of the tag (not of a bare commit) keeps the tag, so Klipper reports
# "v0.14.0-0-gc9559fa", the same version string the board firmware carries (README step 5).
checkout() {  # checkout DIR URL REF COMMIT -> sets changed=1 if the tree moved
  local dir="$1" url="$2" ref="$3" commit="$4" got
  changed=0
  if [ ! -d "$dir/.git" ]; then
    rm -rf "$dir.part"  # cloned beside and renamed, so a run cut off in the clone does not leave half a tree as $dir
    git -c advice.detachedHead=false clone --quiet --depth 1 --branch "$ref" "$url" "$dir.part"
    mv -T "$dir.part" "$dir" || die "$dir is in the way (it is not a clone of $url); move it aside and run again"
    changed=1
  fi
  unlock "$dir"
  # Before anything is moved: "checkout --force" below would throw an edited file away without a word (T-0213).
  if [ -n "$(git -C "$dir" status --porcelain --untracked-files=no)" ]; then
    die "$dir has local changes; move it aside and run again"
  fi
  got="$(git -C "$dir" rev-parse HEAD)"
  if [ "$got" != "$commit" ]; then
    [ "$github" = 1 ] || die "$dir must move to $ref, which needs the network; connect the Pi and run this again (nothing after this point was changed)"
    git -C "$dir" fetch --quiet --depth 1 origin "refs/tags/$ref:refs/tags/$ref"
    git -C "$dir" checkout --quiet --force "$commit"
    changed=1
  fi
  got="$(git -C "$dir" rev-parse HEAD)"
  [ "$got" = "$commit" ] || die "$url $ref is $got, versions.env pins $commit"
  if [ "$changed" = 1 ]; then say "$dir at $ref ($commit)"; else say "$dir unchanged ($ref)"; fi
}
checkout "$KDIR" https://github.com/Klipper3d/klipper "$KLIPPER_REF" "$KLIPPER_COMMIT"
[ "$changed" = 0 ] || restart_klipper=1
checkout "$MDIR" https://github.com/Arksine/moonraker "$MOONRAKER_REF" "$MOONRAKER_COMMIT"
[ "$changed" = 0 ] || restart_moonraker=1

# 3. Python environments. pip-constraints-*.txt list every package of each at an exact version with the SHA256 of its
# files; pip takes nothing else (--require-hashes, --no-deps). Three packages have no ready-made file for a 64-bit Pi
# and are compiled: with the pip and setuptools of pip-build-tools.txt, not with whatever pip would fetch for it.
# Then each project's own requirements file at the pinned commit is held against the result, so a requirement that
# moved outside the pins fails here. pypi.org only: Raspberry Pi OS also names piwheels.org, whose files are built
# elsewhere and hash differently, so pip's configuration files are not read.
export PIP_CONFIG_FILE=/dev/null PIP_DISABLE_PIP_VERSION_CHECK=1
venv() {  # venv ENV REQUIREMENTS CONSTRAINTS -> sets changed=1 if anything was installed
  local env="$1" req="$2" con="$3" before after unmet
  changed=0
  [ -x "$env/bin/pip" ] || { python3 -m venv "$env"; changed=1; }  # pip comes last: without it the last run was cut off
  before="$("$env/bin/pip" freeze --all 2> /dev/null | sort)"
  "$env/bin/python" -m pip install --quiet --require-hashes --no-deps --only-binary :all: -r "$HERE/pip-build-tools.txt"
  "$env/bin/python" -m pip install --quiet --require-hashes --no-deps --no-build-isolation -r "$con"
  after="$("$env/bin/pip" freeze --all 2> /dev/null | sort)"
  [ "$before" = "$after" ] || changed=1
  # From the requirements file's folder: Moonraker's names a wheel folder relative to it.
  unmet="$( (cd "$(dirname "$req")" && "$env/bin/python" -m pip install --dry-run --no-index --no-deps -r "$req" 2>&1 && "$env/bin/python" -m pip check 2>&1) | grep -v -e '^Requirement already satisfied' -e '^No broken requirements' -e '^Looking in links' -e '^Ignoring ' -e '^WARNING' || true)"
  [ -z "$unmet" ] || die "$con does not meet $req: $unmet"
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
trap 'rm -rf "$TMP"' EXIT  # step 6 widens this to the folders it builds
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

# 5. Services. Klipper's command line is the one Klipper's own installer writes, with the paths above. Neither waits for
# the network, as the projects' own units do: both talk only within this Pi, and the machine must start with the Wi-Fi
# down (T-0213).
# Before each new Klipper process, check-variables.py moves a variables file aside that Klipper would refuse to start on
# (T-0348). It can never keep Klipper from starting: "-" ignores how it ends, and timeout ends it when it hangs, because
# systemd's own time limit on an ExecStartPre fails the service in spite of the "-". A changed copy of the script needs no
# restart: the next start runs it. The file named here is the one printer.cfg's [save_variables] names.
place "$HERE/check-variables.py" "$DATA/systemd/check-variables.py"
user="$(id -un)"
cat > "$TMP/klipper.service" << EOF
# Written by release/firmware/install.sh (T-0158).
[Unit]
Description=Klipper host (Card Catalog)
Wants=udev.target
Before=moonraker.service

[Service]
Type=simple
User=$user
RemainAfterExit=yes
WorkingDirectory=$KDIR
ExecStartPre=-/usr/bin/timeout -k 5 30 $KENV/bin/python $DATA/systemd/check-variables.py $DATA/config/card-catalog-variables.cfg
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
After=klipper.service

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

# 6. The recognition index (ICD-06 section 5; T-0212, T-0256). The release INDEX_TAG is the floor, never fetched newer:
# both files must have the SHA256 pinned in versions.env, and index.json must name that index.npz and the format and
# hash version the software reads. An installed index newer than the pin (it can only have been put there by hand, or by
# a newer release of this script) is kept, and the script says so; CARD_CATALOG_INDEX=pinned installs the pin over it.
# The index it replaces goes to $IDX/previous (one step back); the older one there is removed, and the script says so.
# Where the files come from, in order: $IDX/previous (a step back to a pin used before needs no download),
# $INCOMING (copied in by hand; a copy there of a file in place is removed, with a line), the release on GitHub.
#
# Interruption (power cut, Ctrl-C) at any point loses nothing. The new folder is built whole beside the old one
# ($CC/.index.new: the pair, and previous/ as hard links to the pair it replaces), marked ready ($CC/.index.ready),
# then swapped in by two renames ($IDX to $CC/.index.old, $CC/.index.new to $IDX). The next run finishes a swap that
# was marked ready, puts $CC/.index.old back if $IDX is missing, and drops a folder that was never marked ready.
# CARD_CATALOG_TEST_STOP_AT=<point> kills the script at that point; it exists for test-install.sh and nothing else.
#
# One lock for everything that touches the dotted names (T-0343; ICD-06 section 5): the service settles a cut-off swap
# when it starts, and would take a folder this run is still filling for one that was left behind. The lock is the
# kernel's, on file descriptor 9, held from here until let_go below, just before this script ends: however the script dies,
# it is free again, and the file itself means nothing and is never deleted. The service holds it only while it reads,
# and another run of this script until that ends, so the wait needs no limit: it says what it waits for.
CARD_LOCK="$CC/.card-data.lock"
# The service reads the index once, when it starts, so a running service is restarted once a run has replaced it (T-0356);
# the guide pages it reads at every request. Set when a new index is in place, cleared by the restart.
index_replaced=0
stop_at() { [ "${CARD_CATALOG_TEST_STOP_AT:-}" != "$1" ] || { say "test: stopping at $1"; kill -KILL $$; }; }
# finish_swap WHAT DIR NEW OLD READY: settle what an interrupted run left; afterwards only DIR exists of the four.
# READY holds the end of the line the interrupted run would have said (where the replaced index went); it is said now.
finish_swap() {
  local what="$1" dir="$2" new="$3" old="$4" ready="$5" note
  if [ -f "$ready" ]; then
    note="$(cat "$ready")"
    if [ -d "$new" ]; then
      if [ -d "$dir" ]; then rm -rf "$old"; mv "$dir" "$old"; fi
      mv "$new" "$dir"
    fi
    [ "$what" != index ] || index_replaced=1  # also when only the marker was left: the run that put it there did not get to the restart
    say "$what: finished the swap into $dir that an earlier run did not complete$note"
  fi
  rm -f "$ready"; rm -rf "$new"
  if [ -d "$old" ]; then
    if [ -d "$dir" ]; then rm -rf "$old"; else mv "$old" "$dir"; say "$what: put $dir back from $old, where an earlier run left it"; fi
  fi
}
# swap_in WHAT DIR NEW OLD READY NOTE: NEW is complete; make it DIR.
swap_in() {
  local what="$1" dir="$2" new="$3" old="$4" ready="$5" note="$6"
  # The marker is written inside NEW, which is dropped while there is no marker, and renamed out: whole or not there.
  printf '%s' "$note" > "$new/.ready"
  sync
  stop_at "$what-marker-written"
  mv "$new/.ready" "$ready"
  sync
  stop_at "$what-ready"
  rm -rf "$old"
  [ ! -d "$dir" ] || mv "$dir" "$old"
  stop_at "$what-old-moved"
  mv "$new" "$dir"
  [ "$what" != index ] || index_replaced=1
  stop_at "$what-new-in"
  rm -f "$ready"; rm -rf "$old"
}
# Folders being built are removed on any exit before they are marked ready (a refused checksum leaves nothing behind).
building=()
# let_go: the card data is as this run leaves it. Free the lock, then restart the service if it runs and the index is new.
# In that order: a service that starts while the lock is held waits for it. A service that is stopped, or not installed,
# is left alone. Called before "done", and again on the way out for a run that stopped after the index was in.
let_go() {
  local d
  for d in "${building[@]}"; do [ -f "${d%.new}.ready" ] || rm -rf "$d"; done
  building=()
  exec 9>&-
  [ "$index_replaced" = 1 ] || return 0
  index_replaced=0
  if [ -d /run/systemd/system ] && systemctl is-active --quiet card-catalog; then
    say "restarting card-catalog, so that it uses the index now in $IDX. The machine moves by itself: it finds its home and counts its columns"
    sudo systemctl reset-failed card-catalog 2> /dev/null || true  # the unit's limit of starts counts this one too
    sudo systemctl restart card-catalog || say "WARNING: card-catalog did not restart and may still use the old index: sudo systemctl restart card-catalog"
  fi
}
cleanup() { rm -rf "$TMP"; let_go; }
trap cleanup EXIT
sha() { sha256sum "$1" | cut -d' ' -f1; }
declare -A INCOMING_SHA=()  # each file in $INCOMING hashed at most once a run
# fetch_pinned NAME URL SHA256 DEST: put the file whose SHA256 is SHA256 at DEST, from $INCOMING or URL. Returns 1 if
# neither has it (no network, or nothing matching copied in); dies on a download whose checksum is wrong.
fetch_pinned() {
  local name="$1" url="$2" want="$3" dest="$4" f got
  for f in "$INCOMING"/*; do
    [ -f "$f" ] || continue
    [ -n "${INCOMING_SHA["$f"]:-}" ] || INCOMING_SHA["$f"]="$(sha "$f")"
    [ "${INCOMING_SHA["$f"]}" = "$want" ] || continue
    # The copy is what gets installed, so the copy is what is hashed: "set -e" is off in here (the caller tests it).
    if ! cp "$f" "$dest" || [ "$(sha "$dest")" != "$want" ]; then
      rm -f "$dest"; die "$name could not be copied whole from $f (is the Pi's card full?); nothing was replaced"
    fi
    say "$name: taken from $f"; got_from+=("$INCOMING"); return 0
  done
  [ "$github" = 1 ] || return 1
  if ! curl -fsSL --proto '=https' --proto-redir '=https' --retry 3 --connect-timeout 15 --max-time 600 -o "$dest" "$url" 9>&-; then  # 9>&-: a download that outlives this script does not keep the lock
    rm -f "$dest"; say "WARNING: $name: could not download $url"; return 1
  fi
  got="$(sha "$dest")"
  [ "$got" = "$want" ] || { rm -f "$dest"; die "$name from $url has SHA256 $got, versions.env pins $want; nothing was replaced"; }
  got_from+=("release")
}
drop_installed() {  # drop_installed SHA256...: remove the $INCOMING copies of files now installed (said, one line each)
  local f
  for f in "$INCOMING"/*; do
    [ -f "$f" ] || continue
    [ -n "${INCOMING_SHA["$f"]:-}" ] || INCOMING_SHA["$f"]="$(sha "$f")"
    case " $* " in *" ${INCOMING_SHA["$f"]} "*) rm -f "$f"; say "removed $f (a copy of a file now installed)";; esac
  done
}
link() { ln -f "$1" "$2" 2> /dev/null || cp -p "$1" "$2"; }
mkdir -p "$INCOMING"
exec 9>> "$CARD_LOCK"
if ! flock -n 9; then
  say "waiting for another program that is using the card data in $CC (the service while it starts, or this script running twice). Ctrl-C stops the wait and harms nothing"
  flock 9
fi
rm -rf "$CC/.staging-index" "$CC/.staging-guide"  # left by the T-0212 script after a refused checksum
finish_swap index "$IDX" "$CC/.index.new" "$CC/.index.old" "$CC/.index.ready"
mkdir -p "$IDX"
index_ok() {  # index_ok DIR: DIR holds the pinned pair
  [ -f "$1/index.npz" ] && [ -f "$1/index.json" ] && [ "$(sha "$1/index.json")" = "$INDEX_JSON_SHA256" ] &&
    [ "$(sha "$1/index.npz")" = "$INDEX_SHA256" ]
}
# index_about DIR: one line "STATE DATE PRINTINGS" for the pair in DIR. STATE is ok (the two files belong together and
# are a format and hash version this software reads), none, unreadable, mismatched or format; DATE is the Default
# Cards date it was built from (YYYYMMDD, as in the release tag), or - if it cannot be told.
index_about() {
  python3 - "$1" "$INDEX_FORMAT" "$INDEX_HASH_VERSION" << 'PY'
import hashlib, json, os, re, sys
d, fmt, hv = sys.argv[1], sys.argv[2], sys.argv[3]
if not (os.path.isfile(d + "/index.json") or os.path.isfile(d + "/index.npz")):
    print("none - -"); sys.exit()
try:
    j = json.load(open(d + "/index.json"))
    m = re.search(r"(\d{4})-(\d\d)-(\d\d)", str(j.get("bulk_updated_at") or "")) or re.search(r"(\d{4})(\d\d)(\d\d)", str(j.get("bulk_file") or ""))
    date = "".join(m.groups()) if m else "-"
    printings = str(j.get("printings", "-"))
    h = hashlib.sha256()
    with open(d + "/index.npz", "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
except Exception:
    print("unreadable - -"); sys.exit()
if j.get("sha256") != h.hexdigest():
    state = "mismatched"
elif str(j.get("format")) != fmt or str(j.get("hash_version")) != hv:
    state = "format"
else:
    state = "ok"
print(state, date, printings)
PY
}
describe() {  # describe STATE DATE PRINTINGS: the index in words
  case "$1" in
    ok) echo "Default Cards of $2, $3 printings";;
    format) echo "Default Cards of $2, a format or hash version this software does not read";;
    mismatched) echo "an index.json that does not name the index.npz beside it";;
    *) echo "files that cannot be read as an index";;
  esac
}
pin_date="${INDEX_TAG#index-}"
if index_ok "$IDX"; then
  say "index: unchanged ($INDEX_TAG)"
else
  read -r cur_state cur_date cur_printings <<< "$(index_about "$IDX")"
  if [ "$cur_state" = ok ] && [[ "$cur_date" =~ ^[0-9]{8}$ ]] && [[ "$pin_date" =~ ^[0-9]{8}$ ]] &&
     [ "$cur_date" -gt "$pin_date" ] && [ "${CARD_CATALOG_INDEX:-}" != pinned ]; then
    say "index: kept the one in $IDX ($(describe "$cur_state" "$cur_date" "$cur_printings")): it is newer than the pinned $INDEX_TAG, so it was put there by hand or by a newer release, and nothing was replaced. To put $INDEX_TAG in its place: CARD_CATALOG_INDEX=pinned $0"
  else
    new="$CC/.index.new"; building+=("$new")
    rm -rf "$new"; mkdir -p "$new"
    from=""; got_from=()
    if index_ok "$IDX/previous"; then
      link "$IDX/previous/index.npz" "$new/index.npz"; link "$IDX/previous/index.json" "$new/index.json"; from="$IDX/previous"
    elif fetch_pinned index.json "$RELEASES/$INDEX_TAG/index.json" "$INDEX_JSON_SHA256" "$new/index.json" &&
         fetch_pinned index.npz "$RELEASES/$INDEX_TAG/index.npz" "$INDEX_SHA256" "$new/index.npz"; then
      case " ${got_from[*]} " in
        *" release "*"$INCOMING"*|*"$INCOMING"*" release "*) from="the release on GitHub and $INCOMING";;
        *" release "*) from="the release on GitHub";;
        *) from="$INCOMING";;
      esac
    fi
    if [ -z "$from" ]; then
      rm -rf "$new"
      missed+=("index: $INDEX_TAG is not on this Pi$( [ "$cur_state" = none ] || echo "; the index already here was left in place" ). Either run this again with the network, or download index.npz and index.json from https://github.com/TylerGauntlett/magic-slot/releases/tag/$INDEX_TAG on another computer, copy both into $INCOMING/ and run this again. Until then the machine cannot identify cards.")
    else
      # index.json is pinned by its own hash; these say the pin pair belongs together and to this software.
      meta="$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(d["sha256"], d["format"], d["hash_version"], d["printings"])' "$new/index.json")" ||
        die "index.json of $INDEX_TAG cannot be read"
      read -r j_sha j_fmt j_hv printings <<< "$meta"
      [ "$j_sha" = "$INDEX_SHA256" ] || die "index.json names index.npz $j_sha, versions.env pins $INDEX_SHA256"
      if [ "$j_fmt" != "$INDEX_FORMAT" ] || [ "$j_hv" != "$INDEX_HASH_VERSION" ]; then
        die "index $INDEX_TAG is format $j_fmt, hash version $j_hv; this software reads format $INDEX_FORMAT, hash version $INDEX_HASH_VERSION"
      fi
      chmod 0644 "$new/index.npz" "$new/index.json"
      # What is going where: the current pair to previous/, the older one in previous/ removed unless it is the pin.
      gone=""
      if [ "$cur_state" != none ]; then
        mkdir "$new/previous"
        for f in index.npz index.json; do [ ! -f "$IDX/$f" ] || link "$IDX/$f" "$new/previous/$f"; done
        gone="; the one it replaced ($(describe "$cur_state" "$cur_date" "$cur_printings")) is in $IDX/previous"
      fi
      if [ "$from" != "$IDX/previous" ]; then
        read -r prev_state prev_date prev_printings <<< "$(index_about "$IDX/previous")"
        [ "$prev_state" = none ] || gone="$gone; the older one that was in $IDX/previous ($(describe "$prev_state" "$prev_date" "$prev_printings")) was removed"
      fi
      # Anything else in $IDX (none is written by this script) goes along unchanged.
      for e in "$IDX"/* "$IDX"/.[!.]*; do
        case "${e##*/}" in index.npz|index.json|previous|'*'|'.[!.]*') ;; *) cp -al "$e" "$new/" 2> /dev/null || cp -a "$e" "$new/";; esac
      done
      stop_at index-built
      swap_in index "$IDX" "$new" "$CC/.index.old" "$CC/.index.ready" "$gone"
      say "index: installed $INDEX_TAG ($printings printings) into $IDX, from $from$gone"
    fi
  fi
fi

# 7. The guide pages (lanes/docs/RECORD.md decision 4; T-0212). One archive, GUIDE_ASSET of the release GUIDE_TAG,
# whose top level holds index.html; unpacked whole into $GUIDE, which the service serves for its help link. The
# archive's tag and checksum are written to $GUIDE/.release so a second run can tell it is unchanged. The pages are
# swapped in the same way as the index ($CC/.guide.new, .guide.ready, .guide.old); the pages replaced are not kept.
finish_swap "guide pages" "$GUIDE" "$CC/.guide.new" "$CC/.guide.old" "$CC/.guide.ready"
if [ -z "${GUIDE_TAG:-}" ]; then
  say "guide pages: none pinned (versions.env sets no GUIDE_TAG); the help link has no pages to open"
elif [ -f "$GUIDE/.release" ] && [ "$(cat "$GUIDE/.release")" = "$GUIDE_TAG $GUIDE_SHA256" ]; then
  say "guide pages: unchanged ($GUIDE_TAG)"
else
  if [ -z "${GUIDE_SHA256:-}" ] || [ -z "${GUIDE_ASSET:-}" ]; then die "versions.env sets GUIDE_TAG but not GUIDE_ASSET and GUIDE_SHA256"; fi
  new="$CC/.guide.new"; building+=("$new")
  rm -rf "$new"; mkdir -p "$new"
  archive="$TMP/$GUIDE_ASSET"; got_from=()
  if fetch_pinned "$GUIDE_ASSET" "$RELEASES/$GUIDE_TAG/$GUIDE_ASSET" "$GUIDE_SHA256" "$archive"; then
    # Only plain relative paths: nothing absolute, no "..", no links, so the archive cannot write outside $GUIDE.
    # Each listing is written to a file first and read whole: a pipe into "grep -q" would stop reading at the first
    # match, tar would die of SIGPIPE, and under pipefail the "if" would read that as no match (T-0256).
    tar -tzvf "$archive" > "$TMP/guide-types" || die "$GUIDE_ASSET cannot be read as a .tar.gz"
    tar -tzf "$archive" > "$TMP/guide-names" 2> /dev/null || die "$GUIDE_ASSET cannot be read as a .tar.gz"
    if awk '{print substr($1,1,1)}' "$TMP/guide-types" | grep -v '^[-d]$' > /dev/null; then die "$GUIDE_ASSET holds something other than files and folders"; fi
    if grep -E '(^/|(^|/)\.\.(/|$))' "$TMP/guide-names" > /dev/null; then die "$GUIDE_ASSET holds a path outside its own folder"; fi
    tar -xzf "$archive" -C "$new" --no-same-owner --no-same-permissions
    [ -f "$new/index.html" ] || die "$GUIDE_ASSET of $GUIDE_TAG has no index.html at its top level"
    chmod -R u=rwX,go=rX "$new"
    printf '%s %s\n' "$GUIDE_TAG" "$GUIDE_SHA256" > "$new/.release"
    stop_at guide-built
    swap_in "guide pages" "$GUIDE" "$new" "$CC/.guide.old" "$CC/.guide.ready" ""
    say "guide pages: installed $GUIDE_TAG into $GUIDE ($(find "$GUIDE" -name '*.html' | wc -l) pages)"
  else
    rm -rf "$new"
    missed+=("guide pages: $GUIDE_TAG is not on this Pi. Run this again with the network, or download $GUIDE_ASSET from https://github.com/TylerGauntlett/magic-slot/releases/tag/$GUIDE_TAG, copy it into $INCOMING/ and run this again. Until then the help link has no pages to open.")
  fi
fi
! index_ok "$IDX" || drop_installed "$INDEX_SHA256" "$INDEX_JSON_SHA256"
[ ! -f "$GUIDE/.release" ] || [ "$(cat "$GUIDE/.release")" != "${GUIDE_TAG:-} ${GUIDE_SHA256:-}" ] || drop_installed "$GUIDE_SHA256"
left=()
for f in "$INCOMING"/*; do [ ! -f "$f" ] || left+=("${f##*/}"); done
[ "${#left[@]}" -eq 0 ] || say "$INCOMING holds ${#left[@]} file(s) this run did not use (no pinned file needed has their SHA256): ${left[*]}"
let_go

# What comes next on this machine. Nothing may send HOME before a person has seen every switch and motor (T-0448, T-0480).
say "done. Check: Klipper must report $KLIPPER_REF-0-g${KLIPPER_COMMIT:0:7} on the host and the board (setup guide, steps 4.1 to 4.4)$(
  [ -f "$CC/motors-checked" ] || echo "; then, before anything moves, the switches and motors (steps 4.7 to 4.12): $HERE/check-motors.py switches")"
if [ "${#missed[@]}" -gt 0 ]; then
  for m in "${missed[@]}"; do say "NOT DONE: $m"; done
  exit 3
fi
