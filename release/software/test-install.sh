#!/usr/bin/env bash
# CI's check of install.sh (T-0354; workflow service-install). Runs as root inside an arm64 container whose PID 1 is
# systemd, after install.sh has run once as the user `pi`. The firmware install has not run there, so this shows that
# the service comes up without Moonraker, Klipper, an index or guide pages. It checks, in order:
#   1. what the first run left: Debian's packages and no pip, the camera's library on Pi OS (its names, and no camera there), the program, the pins' libraries, I2C on, the unit switched on
#   1b. (T-0448) no person has checked the motors: the service is not started, by the install or by systemctl, so nothing sends HOME;
#      once ~/card-catalog/motors-checked is there the same install starts it. Section 6 takes the file away again
#   2. a second run changes nothing; an edited program file and an edited unit are put back
#   3. the unit as installed runs the real machine's program (`--hardware pi`) with nothing connected: it answers and stays up. Then
#      with the pins' library on its own stand-in pins: the trays read open. No Moonraker, so nothing moves (T-0395)
#   4. on the simulated machine (a drop-in changes the command's --hardware and nothing else): GET /status on port 80, as
#      `pi`, under the Pi's own names, with a number the network added too, and no other; exit 1 (the port taken) is tried again;
#      a stop ends it cleanly
#   5. a changed program restarts a running service, an unchanged one does not; the catalog is left alone
#   6. what stops the install: root, another user's data folder, a program that does not load, apt failing
# "restarted": the machine was started again with the unit enabled and no network: the service is up by itself.
set -euo pipefail

U=pi
H=/home/$U
APP="$H/card-catalog-service"
UNIT=/etc/systemd/system/card-catalog.service
DROP=/etc/systemd/system/card-catalog.service.d
bad=0
ok() { echo "ok: $*"; }
fail() { echo "FAIL: $*"; bad=1; }
check() { local what="$1"; shift; if "$@" > /dev/null 2>&1; then ok "$what"; else fail "$what"; fi; }   # check WHAT COMMAND...
prop() { systemctl show -p "$1" --value card-catalog; }
is() { [ "$2" = "$3" ] && ok "$1: $2" || fail "$1: '$2', want '$3'"; }                  # is WHAT GOT WANT
run_install() {  # run_install [FOLDER]: install.sh as pi; sets out and rc
  if out="$(sudo -u "$U" -H "${1:-$H/magic-slot}/release/software/install.sh" 2>&1)"; then rc=0; else rc=$?; fi
  sed 's/^/    | /' <<< "$out"
}
said() { grep -q "$@" <<< "$out"; }
state() { find "$APP" "$UNIT" -type f -not -path '*/__pycache__/*' -printf '%p %T@ %i\n' | sort; }
code() { curl -s -m 10 -o /dev/null -w '%{http_code}' "$@" || true; }                    # the HTTP status, 000 for no answer
answers() { [ "$(code http://localhost/api/v1/status)" = 200 ]; }
wait_for() { local n="$1"; shift; for _ in $(seq "$n"); do if "$@" > /dev/null 2>&1; then return 0; fi; sleep 1; done; return 1; }
trays() { curl -s -m 10 http://localhost/api/v1/status | python3 -c 'import json,sys; print(*(t["state"] for t in json.load(sys.stdin)["trays"]))'; }
finish() { [ "$bad" = 0 ] || { echo "== FAILED"; journalctl -u card-catalog --no-pager -n 60; exit 1; }; echo "== all passed"; exit 0; }
idle() { grep -q '"state": *"idle"' <<< "$(curl -s -m 10 http://localhost/api/v1/status)"; }

if [ "${1:-}" = restarted ]; then
  echo "== the machine switched on again, with no network"
  check "the service is up by itself" wait_for 120 answers
  check "its machine homed and counted" wait_for 120 idle
  is "started again meanwhile" "$(prop NRestarts)" 0
  finish
fi

echo "== 1. the first run"
for p in python3-numpy python3-opencv python3-pil python3-starlette python3-uvicorn tesseract-ocr tesseract-ocr-eng python3-gpiozero; do
  check "$p from Debian" dpkg -s "$p"
done
if [ -f /etc/rpi-issue ]; then
  for p in python3-picamera2 python3-lgpio; do check "$p from Raspberry Pi" dpkg -s "$p"; done
  dpkg-query -W python3-picamera2 python3-libcamera
  # The real library, and no camera on this machine: every name the adapter uses is there, and a picture ends with a reason, in time.
  in_app() { (cd "$APP/software/service" && sudo -u "$U" -H PYTHONDONTWRITEBYTECODE=1 timeout 60 python3 "$@" 2>&1); }
  if out="$(in_app pi_camera.py --check)"; then ok "$out"; else fail "the camera's library: $out"; fi
  out="$(in_app -c 'import pi_camera
try: pi_camera.Picamera2Camera().capture()
except pi_camera.CameraFailed as err: print("CameraFailed:", err)' || true)"
  sed 's/^/    | /' <<< "$out"
  said "^CameraFailed: .*[Cc]amera" && ! said "does not load" && ok "with no camera, a picture ends with a reason" || fail "with no camera: $out"
else
  check "no camera library off Raspberry Pi OS" [ -z "$(dpkg-query -W -f='${Package}' python3-picamera2 2> /dev/null)" ]
fi
[ ! -e "$H/.local/lib" ] && [ -z "$(find /usr/local/lib -name '*.dist-info' -print -quit)" ] && ok "nothing installed with pip" || fail "pip packages found"
is "the program is" "$(stat -c %U "$APP/software/service/serve.py")" "$U"
check "no test files installed" [ -z "$(find "$APP" -name 'test_*' -o -name conftest.py)" ]
is "switched on" "$(systemctl is-enabled card-catalog || true)" enabled
is "not started: nobody has checked the motors" "$(systemctl is-active card-catalog || true)" inactive
if [ -f /etc/rpi-issue ]; then
  is "I2C, as raspi-config says it (0 is on)" "$(raspi-config nonint get_i2c)" 0
  check "and in the Pi's own settings, for the next start" grep -q '^dtparam=i2c_arm=on' /boot/firmware/config.txt
  is "its groups" "$(prop SupplementaryGroups)" "video gpio i2c"
  for g in gpio i2c; do check "a rule gives devices to the group $g" grep -rhE "GROUP=\"$g\"" /etc/udev/rules.d /usr/lib/udev/rules.d; done
  grep -rhE 'GROUP="(gpio|i2c)"' /etc/udev/rules.d /usr/lib/udev/rules.d || true
fi
[ ! -e "$H/card-catalog/index" ] && [ ! -e "$H/card-catalog/guide" ] && ok "no index and no guide pages fetched" || fail "it made an index or guide folder"
is "runs as" "$(prop User)" "$U"
case " $(prop SupplementaryGroups) " in *" video "*) ok "in the camera's group";; *) fail "groups: $(prop SupplementaryGroups)";; esac
case " $(prop After) " in *" moonraker.service "*) ok "started after Moonraker";; *) fail "After: $(prop After)";; esac
case " $(prop After) $(prop Wants) $(prop Requires) " in *network*online*) fail "waits for the network";; *) ok "does not wait for the network";; esac
stop_s="$(cd "$APP/software/service" && PYTHONDONTWRITEBYTECODE=1 python3 -c 'import serve; print(int(serve.STOP_S))')"
unit_stop="$(sed -n 's/^TimeoutStopSec=//p' "$UNIT")"
[ "$unit_stop" -ge $((stop_s + 10)) ] && ok "systemd waits $unit_stop s for a stop, the program takes up to $stop_s" || fail "TimeoutStopSec $unit_stop, STOP_S $stop_s"

echo "== 1b. no HOME before a person has checked the motors and switches"
CHECKED="$H/card-catalog/motors-checked"
started() { prop ExecMainStartTimestampMonotonic; }
systemctl start card-catalog
is "started by hand: the condition holds it, state" "$(systemctl is-active card-catalog || true) $(prop ConditionResult)" "inactive no"
run_install
is "exit" "$rc" 0
said "done: the service waits, and no motor turns, until the motors and switches are checked: $H/magic-slot/release/firmware/check-motors.py switches" && ! said "card-catalog started" && ok "it says what the service waits for" || fail "does not say what it waits for"
is "its program was never run" "$(started)" 0
grep -q 'CHECKED = DATA / "motors-checked"' "$H/magic-slot/release/firmware/check-motors.py" && grep -qx "ConditionPathExists=$CHECKED" "$UNIT" && ok "the check writes the file the unit waits for" || fail "the check and the unit name different files"
sudo -u "$U" mkdir -p "$H/card-catalog"; sudo -u "$U" touch "$CHECKED"
run_install
is "exit" "$rc" 0
said "card-catalog started" && said "done: http://" && ok "checked: the install starts it" || fail "not started once checked"
is "running" "$(systemctl is-active card-catalog || true)" active

echo "== 2. again"
before="$(state)"; pid="$(prop MainPID)"
run_install
is "exit" "$rc" 0
is "the same process" "$(prop MainPID)" "$pid"
is "files written by a second run" "$(diff <(echo "$before") <(state) | wc -l)" 0
said "system packages unchanged" && said "$APP unchanged" && said "$UNIT unchanged" && ok "it says all three are unchanged" || fail "not all said unchanged"
said "done: http://" && ! said "NOT SWITCHED ON" && ok "it says where the app is" || fail "does not say where the app is"
echo "# edited" >> "$APP/software/service/serve.py"; echo "# edited" >> "$UNIT"
run_install
if grep -q "# edited" "$APP/software/service/serve.py" "$UNIT"; then fail "an edited file was kept"; else ok "edited files put back"; fi
is "folders left beside the program" "$(find "$H" -maxdepth 1 -name 'card-catalog-service.*' | wc -l)" 0

echo "== 3. the real machine's program"
check "with nothing connected it answers GET /api/v1/status on port 80" wait_for 60 answers
curl -s http://localhost/api/v1/status; echo
sleep 15   # RestartSec is 10
is "state" "$(systemctl is-active card-catalog || true)" active
is "started again" "$(prop NRestarts)" 0
is "a switch that cannot be read is not an open tray" "$(trays)" "holding empty empty"
mkdir -p "$DROP"
printf '[Service]\nEnvironment=GPIOZERO_PIN_FACTORY=mock\n' > "$DROP/pins.conf"
systemctl daemon-reload; systemctl restart card-catalog
check "with stand-in pins it answers" wait_for 60 answers
is "all three switches open" "$(trays)" "open open open"
systemctl stop card-catalog
is "after a stop" "$(systemctl is-active card-catalog || true) $(prop ExecMainStatus)" "inactive 0"
check "the pins' library left nothing in the program's or the user's folder" [ -z "$(find "$H" -name '.lgd*')" ]
rm -f "$DROP/pins.conf" "$H"/card-catalog/catalog.db*

echo "== 4. the simulated machine"
printf '[Service]\nEnvironment=MAGIC_SLOT_HARDWARE=twin\n' > "$DROP/twin.conf"
systemctl daemon-reload
python3 -c 'import socket,time; s=socket.socket(); s.setsockopt(1,2,1); s.bind(("0.0.0.0",80)); s.listen(); time.sleep(600)' & taken=$!
sleep 1
systemctl start card-catalog
again() { [ "$(prop NRestarts)" -ge 1 ]; }
check "the port taken: started again" wait_for 60 again
said_exit_1() { grep -q 'status=1/' <<< "$(journalctl -u card-catalog --no-pager)"; }   # the property is the newest start's, which may be running
check "because it ended with 1" said_exit_1
kill "$taken"; wait "$taken" 2> /dev/null || true
check "once the port is free it answers GET /api/v1/status on port 80" wait_for 60 answers
curl -s http://localhost/api/v1/status; echo
check "the simulated machine homed and counted its wall" wait_for 120 idle
is "the program's user" "$(ps -o user= -p "$(prop MainPID)")" "$U"
is "its rights beyond a user's (0x400 is ports below 1024)" "$(sed -n 's/^CapEff:\t0*//p' "/proc/$(prop MainPID)/status")" 400
check "the catalog is in the data folder" [ -f "$H/card-catalog/catalog.db" ]
name="$(hostname)"
for h in "$name" "$name.local" 192.168.1.50; do is "asked as $h" "$(code -H "Host: $h" http://localhost/api/v1/status)" 200; done
# What the network calls a second machine of the same name (README, "Two machines with one host name"), and what it is not.
is "asked as $name-2.local" "$(code -H "Host: $name-2.local" http://localhost/api/v1/status)" 200
for h in "$name-x.local" "$name-2.example.org"; do is "asked as $h" "$(code -H "Host: $h" http://localhost/api/v1/status)" 403; done
systemctl stop card-catalog
is "after a stop" "$(systemctl is-active card-catalog || true) $(prop ExecMainStatus)" "inactive 0"

echo "== 5. a running service"
systemctl reset-failed card-catalog   # this test starts it more often than the unit's limit
systemctl start card-catalog
wait_for 60 answers || fail "no answer"
pid="$(prop MainPID)"
run_install
is "unchanged: the same process" "$(prop MainPID)" "$pid"
said "left running" && ok "and it says so" || fail "does not say 'left running'"
cp -R "$H/magic-slot" "$H/newer"; echo "# a newer program" >> "$H/newer/software/service/serve.py"; chown -R "$U:$U" "$H/newer"
db="$(stat -c %i "$H/card-catalog/catalog.db")"
run_install "$H/newer"
[ "$(prop MainPID)" != "$pid" ] && said "card-catalog restarted" && ok "a new program restarts it" || fail "not restarted"
check "and it answers" wait_for 60 answers
is "the catalog file" "$(stat -c %i "$H/card-catalog/catalog.db")" "$db"

echo "== 6. what stops the install"
if out="$("$H/magic-slot/release/software/install.sh" 2>&1)"; then fail "root is accepted"; else said "not root" && ok "root is refused" || fail "$out"; fi
before="$(state)"
echo "import no_such_library" >> "$H/newer/software/service/serve.py"
run_install "$H/newer"
[ "$rc" = 1 ] && said "FAIL: the program does not load" && [ "$(state)" = "$before" ] && answers && ok "a program that does not load leaves the installed one running" || fail "exit $rc"
chown root "$H/card-catalog"
run_install
[ "$rc" = 1 ] && said "FAIL: $H/card-catalog belongs to root" && ok "another user's data folder is refused" || fail "exit $rc"
chown "$U" "$H/card-catalog"
dpkg --remove --force-depends python3-uvicorn > /dev/null 2>&1
mv /etc/apt /etc/apt.away; mkdir -p /etc/apt
run_install
rm -rf /etc/apt; mv /etc/apt.away /etc/apt
[ "$rc" = 1 ] && said "FAIL: the packages could not be installed" && ok "apt failing ends it with 1 and says what to do" || fail "exit $rc"
rm -rf "$H/newer"
run_install   # puts the package and this version's program back
is "and once apt works again, exit" "$rc" 0
rm "$CHECKED"   # as check-motors.py does when a part of the check is made again
run_install
said "card-catalog stopped" && said "done: the service waits" && [ "$(systemctl is-active card-catalog || true)" = inactive ] && ok "no longer checked: the install stops it" || fail "still running without the check"
sudo -u "$U" touch "$CHECKED"
systemctl reset-failed card-catalog 2> /dev/null || true
run_install
is "checked again: running" "$(systemctl is-active card-catalog || true)" active
systemctl enable --quiet card-catalog   # for "restarted"
finish
