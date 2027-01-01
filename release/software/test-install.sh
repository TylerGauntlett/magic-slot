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
#   5b. (T-0521) the machine's own screen, on a stand-in: `cage` draws into memory instead of on a panel, and a folder takes the place of
#      /sys. No panel: skipped, not failed, not tried again. With one: the start page, then the app's machine page, 360 x 640 at
#      scale 2, one picture of it kept; the backlight off and on with the page; no port opened; no name asked for but the machine's own (T-0575); a browser that ends is started again,
#      five times at most. The real panel, its driver, its touch and the console switch are the first build's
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
SCREEN="$H/card-catalog-screen"
SCREEN_UNIT=/etc/systemd/system/card-catalog-screen.service
SCREEN_DROP=/etc/systemd/system/card-catalog-screen.service.d
state() { find "$APP" "$UNIT" "$SCREEN" "$SCREEN_UNIT" -type f -not -path '*/__pycache__/*' -printf '%p %T@ %i\n' | sort; }
code() { curl -s -m 10 -o /dev/null -w '%{http_code}' "$@" || true; }                    # the HTTP status, 000 for no answer
answers() { [ "$(code http://localhost/api/v1/status)" = 200 ]; }
wait_for() { local n="$1"; shift; for _ in $(seq "$n"); do if "$@" > /dev/null 2>&1; then return 0; fi; sleep 1; done; return 1; }
trays() { curl -s -m 10 http://localhost/api/v1/status | python3 -c 'import json,sys; print(*(t["state"] for t in json.load(sys.stdin)["trays"]))'; }
finish() { [ "$bad" = 0 ] || { echo "== FAILED"; journalctl -u card-catalog --no-pager -n 60; journalctl -t card-catalog-screen --no-pager -n 100; exit 1; }; echo "== all passed"; exit 0; }
idle() { grep -q '"state": *"idle"' <<< "$(curl -s -m 10 http://localhost/api/v1/status)"; }

if [ "${1:-}" = restarted ]; then
  echo "== the machine switched on again, with no network"
  check "the service is up by itself" wait_for 120 answers
  check "its machine homed and counted" wait_for 120 idle
  is "started again meanwhile" "$(prop NRestarts)" 0
  # It starts after the service, with a login session of its own: `activating` for a moment, on a slow runner for seconds (T-0545).
  check "the screen is on by itself" wait_for 60 systemctl is-active card-catalog-screen
  shows() { grep -q "screen: shows http://localhost/?screen=machine at 360 x 640, scale 2" <<< "$(journalctl -b -t card-catalog-screen --no-pager)"; }
  check "and shows the app" wait_for 120 shows
  finish
fi

echo "== 1. the first run"
for p in python3-numpy python3-opencv python3-pil python3-starlette python3-uvicorn tesseract-ocr tesseract-ocr-eng python3-gpiozero \
         chromium chromium-sandbox cage fonts-dejavu-core; do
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

sprop() { systemctl show -p "$1" --value card-catalog-screen; }
is "the screen: switched on" "$(systemctl is-enabled card-catalog-screen || true)" enabled
case " $(sprop After) " in *" card-catalog.service "*) ok "it starts after the service";; *) fail "After: $(sprop After)";; esac
case " $(sprop Requires) $(prop After) $(prop Wants) $(prop Requires) " in *"card-catalog.service"*|*screen*) fail "one of the two needs the other";; *) ok "neither needs the other";; esac
is "no panel here: skipped, state, result and starts again" "$(systemctl is-active card-catalog-screen || true) $(sprop Result) $(sprop NRestarts)" "inactive exec-condition 0"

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
said "system packages unchanged" && said "$APP unchanged" && said "$UNIT unchanged" && said "$SCREEN unchanged" && said "$SCREEN_UNIT unchanged" && said "no screen found on the Pi's DISPLAY socket" && ok "it says all are unchanged, and that there is no screen" || fail "not all said unchanged"
said "done: http://" && ! said "NOT SWITCHED ON" && ok "it says where the app is" || fail "does not say where the app is"
echo "# edited" >> "$APP/software/service/serve.py"; echo "# edited" >> "$UNIT"; echo "# edited" >> "$SCREEN/screen.py"; echo "# edited" >> "$SCREEN_UNIT"
run_install
if grep -q "# edited" "$APP/software/service/serve.py" "$UNIT" "$SCREEN/screen.py" "$SCREEN_UNIT"; then fail "an edited file was kept"; else ok "edited files put back"; fi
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

echo "== 5b. the machine's own screen, without a panel"
fake=/var/lib/screen-test   # not under /tmp: it has to outlive the restart
light="$fake/class/backlight/panel/brightness"
mkdir -p "$fake/class/drm/card1-DSI-1" "$fake/class/backlight/panel" "$SCREEN_DROP"
echo disconnected > "$fake/class/drm/card1-DSI-1/status"; echo 200 > "$fake/class/backlight/panel/max_brightness"; echo 7 > "$light"
chown -R "$U" "$fake"
# What stands in for the panel, and nothing else of the unit: cage draws into memory, 720 x 1280, with no touch.
cat > "$fake/panel.sh" <<'EOF'
#!/bin/sh
wlr-randr --output HEADLESS-1 --custom-mode 720x1280
exec "$@"
EOF
chmod 755 "$fake/panel.sh"
cat > "$SCREEN_DROP/no-panel.conf" <<EOF
[Service]
Environment=CARD_CATALOG_SYS=$fake WLR_BACKENDS=headless WLR_RENDERER=pixman WLR_LIBINPUT_NO_DEVICES=1
ExecStart=
ExecStart=/usr/bin/cage -d -s -- $fake/panel.sh /usr/bin/python3 $SCREEN/screen.py
EOF
# The browser's own log of what it does on the network (T-0575). A file of its own, read before broken.conf, which changes the same setting.
printf '[Service]\nEnvironment="CARD_CATALOG_BROWSER=/usr/bin/chromium --log-net-log=%s/net.json"\n' "$fake" > "$SCREEN_DROP/asks.conf"
DEBIAN_FRONTEND=noninteractive apt-get install -y -q --no-install-recommends wlr-randr grim > /dev/null
systemctl daemon-reload
log() { journalctl -t card-catalog-screen --since "$since" --no-pager -o cat; }
logged() { grep -qF "$1" <<< "$(log)"; }
bright() { [ "$(cat "$light")" = "$1" ]; }
setting() { is "dark after $1 s, asked" "$(code -X PUT -H 'Content-Type: application/json' -d "{\"screen_dim_after_s\": $1}" http://localhost/api/v1/settings)" 200; }
since="$(date '+%F %T')"
systemctl start card-catalog-screen || true
is "a socket with no panel on it: skipped" "$(systemctl is-active card-catalog-screen || true) $(sprop Result)" "inactive exec-condition"
echo connected > "$fake/class/drm/card1-DSI-1/status"
systemctl stop card-catalog
systemctl start card-catalog-screen
check "with a panel and no service: the start page" wait_for 60 logged "screen.html at 360 x 640, scale 2"
is "the light is on" "$(cat "$light")" 200
systemctl reset-failed card-catalog 2> /dev/null || true; systemctl start card-catalog
check "the service answers: the app's machine page, 360 x 640 at scale 2" wait_for 120 logged "shows http://localhost/?screen=machine at 360 x 640, scale 2"
main="$(sprop MainPID)"
is "its user" "$(ps -o user= -p "$main")" "$U"
its_pids() { pgrep -u "$U" -f 'cage|chromium|screen\.py'; }   # the login session holds them, not the unit
pids="$(its_pids)"
is "the browser runs among them" "$(ps -o args= -p "$(tr '\n' ',' <<< "$pids" | sed 's/,$//')" | grep -c -- '--remote-debugging-pipe.*--kiosk')" 1
listening="$(for p in $pids; do find "/proc/$p/fd" -lname 'socket:*' -printf '%l\n' 2> /dev/null; done | tr -dc '0-9\n' | sort -u |
  { grep -cxFf <(awk '$4 == "0A" {print $10}' /proc/net/tcp /proc/net/tcp6) || true; })"
is "ports that the browser listens on" "$listening" 0
wait_for 120 idle || fail "the machine did not become idle"
sleep 2
(cd /run/user/"$(id -u "$U")" && sudo -u "$U" env XDG_RUNTIME_DIR="$PWD" WAYLAND_DISPLAY="$(find . -maxdepth 1 -name 'wayland-*' ! -name '*.lock' -printf '%f\n' | head -1)" grim -) > /root/screen.png || fail "no picture of it"
setting 30
check "nobody touches it: the backlight goes off" wait_for 60 bright 0
is "and the page said so" "$(log | grep -c 'screen: backlight off')" 1
setting 3600
check "the page is lit again, and the backlight with it" wait_for 10 bright 200
setting 300
echo "the browser: $(chromium --version 2> /dev/null | head -1)"
check_asks() { python3 - "$fake/net.json" <<'EOF'
# Which names the browser looked up and which addresses it called since its start, from its own log. Exit 1 when one is not the machine's own.
import ipaddress, json, sys
text = open(sys.argv[1]).read()
try:
    log = json.loads(text)
except ValueError:                                         # it is still being written: cut after the last whole event
    log = json.loads(text[:text.rindex("\n")].rstrip().rstrip(",") + "]}")
kinds = {number: name for name, number in log["constants"]["logEventTypes"].items()}
own, others, made = set(), set(), set()
for event in log["events"]:
    kind, p = kinds[event["type"]], event.get("params") or {}
    if kind == "HOST_RESOLVER_MANAGER_REQUEST" and p.get("host"):
        name = p["host"].split("://")[-1].rsplit(":", 1)[0]
        if name.lower() != "~notfound":                    # what screen.py's rule makes of every other name: nobody is asked
            (own if name == "localhost" else others).add(name)
    elif kind == "TCP_CONNECT_ATTEMPT" and p.get("address"):
        address = p["address"].rsplit(":", 1)[0].strip("[]")
        (own if ipaddress.ip_address(address).is_loopback else others).add(address)
    elif kind == "REQUEST_ALIVE" and p.get("url", "").startswith("http") and not p["url"].startswith("http://localhost/"):
        made.add(f"{p['url'].split('?')[0]} (traffic annotation {p.get('traffic_annotation')})")
for what in sorted(made):
    print("record: a request the browser made by itself:", what)
print("asked for:", *sorted(own), "| and not the machine's own:", *(sorted(others) or ["none"]))
sys.exit(bool(others) or "localhost" not in own)           # without localhost the log was not understood
EOF
}
if check_asks; then ok "the browser asked for no name but the machine's own"; else fail "the browser asked for a name that is not the machine's own, or its log could not be read"; fi
kb=0; for p in $(its_pids); do kb=$((kb + $(awk '/^Pss:/ {print $2}' "/proc/$p/smaps_rollup" 2> /dev/null || echo 0))); done
echo "memory of the screen's processes, shared parts counted once: $((kb / 1024)) MB (record only)"
run_install "$H/newer"
said "card-catalog-screen unchanged, left running" && [ "$(sprop MainPID)" = "$main" ] && ok "the install leaves it running" || fail "the install started it anew"
pkill -9 -u "$U" -f -- --type=renderer
check "a page that crashes is opened again" wait_for 30 logged "screen: the page crashed"
again_after() { [ "$(log | sed -n '/the page crashed/,$p' | grep -c 'shows http://localhost/?screen=machine')" -ge 1 ]; }
check "and shows the app" wait_for 60 again_after
printf '[Service]\nEnvironment=CARD_CATALOG_BROWSER=/bin/false\n' > "$SCREEN_DROP/broken.conf"
systemctl daemon-reload; systemctl reset-failed card-catalog-screen; systemctl restart card-catalog-screen || true
given_up() { [ "$(systemctl is-active card-catalog-screen || true)" = failed ]; }
check "a browser that never works is given up" wait_for 90 given_up
answers && ok "and the service does not notice" || fail "the service went with it"
is "nothing of it is left running" "$(its_pids | wc -l)" 0
rm "$SCREEN_DROP/broken.conf"; systemctl daemon-reload; systemctl reset-failed card-catalog-screen; systemctl start card-catalog-screen   # for "restarted"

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
