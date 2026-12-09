#!/usr/bin/env bash
# CI's check of install.sh (T-0158; workflow fw-pi-install). Runs as root inside an arm64 Debian 13 container whose
# PID 1 is systemd, after install.sh has run once as the user `pi`. It checks, in order:
#   1. both services are enabled and running, Moonraker reaches Klipper, Klipper says it cannot reach the board
#   2. a second run of install.sh changes nothing: no file rewritten, no service restarted
#   3. the Python environments hold exactly the versions in pip-constraints-*.txt
#   4. with Klipper's controller simulated (Klipper's own file-output mode, against the real board's data dictionary,
#      built here from the installed Klipper tree), HOME and the smoke commands sent through Moonraker's HTTP API run;
#      host and board report the same pinned version; a refusal comes back through Moonraker with its E_ name
#   5. Moonraker listens on the Pi's own address only, and its update manager is absent
# The simulated controller is the only change to what install.sh left: a systemd drop-in that adds Klipper's
# "-o FILE -d DICT" to the unit's own command line, so Klipper writes what it would send the board to a file.
set -euo pipefail

U=pi
H=/home/$U
REPO="$H/magic-slot"
DATA="$H/printer_data"
API=http://127.0.0.1:7125
# shellcheck source=versions.env
. "$REPO/release/firmware/versions.env"
VERSION="$KLIPPER_REF-0-g${KLIPPER_COMMIT:0:7}"
bad=0
ok() { echo "ok: $*"; }
fail() { echo "FAIL: $*"; bad=1; }
as_pi() { sudo -u "$U" -H bash -c "cd $H && $*"; }
jq_py() { python3 -c "import json,sys; d=json.load(sys.stdin); print($1)"; }
wait_for() {  # wait_for SECONDS CMD...: retry until CMD succeeds
  local n="$1"; shift
  for _ in $(seq "$n"); do if "$@" > /dev/null 2>&1; then return 0; fi; sleep 1; done
  return 1
}

echo "== 1. services after the first run"
for s in klipper moonraker; do
  systemctl is-enabled --quiet "$s" && systemctl is-active --quiet "$s" && ok "$s enabled and running" || fail "$s not enabled and running"
done
if wait_for 60 curl -fsS "$API/server/info"; then
  info="$(curl -fsS "$API/server/info")"
  echo "$info" | jq_py "'klippy_connected', d['result']['klippy_connected'], 'state', d['result']['klippy_state']"
  [ "$(echo "$info" | jq_py "d['result']['klippy_connected']")" = True ] && ok "Moonraker is connected to Klipper's socket" || fail "Moonraker is not connected to Klipper"
  msg="$(curl -fsS "$API/printer/info" | jq_py "d['result']['state'] + ': ' + d['result']['state_message'].splitlines()[0]" || true)"
  echo "Klipper: $msg"
  case "$msg" in error:*|startup:*) ok "with no board, Klipper reports it (state ${msg%%:*})";; *) fail "Klipper state with no board: $msg";; esac
else
  fail "Moonraker did not answer on $API"; journalctl -u moonraker --no-pager | tail -30
fi

echo "== 2. a second run changes nothing"
pids() { for s in klipper moonraker; do systemctl show -p MainPID --value "$s"; done | tr '\n' ' '; }
sums() { (find "$DATA/config" "$DATA/systemd" -type f; ls /etc/systemd/system/klipper.service /etc/systemd/system/moonraker.service) | sort | xargs sha256sum; }
before_pids="$(pids)"; before_sums="$(sums)"
if second="$(as_pi "magic-slot/release/firmware/install.sh" 2>&1)"; then rc=0; else rc=$?; fi
echo "$second"
[ "$rc" -eq 0 ] && ok "second run exit 0" || fail "second run exit $rc"
if echo "$second" | grep -E 'wrote |installed$| at v| started$| restarted$| enabled$|built$|installing '; then fail "the second run changed something (lines above)"; else ok "the second run reported nothing changed"; fi
[ "$(pids)" = "$before_pids" ] && ok "services not restarted (PIDs $before_pids)" || fail "PIDs moved: $before_pids -> $(pids)"
[ "$(sums)" = "$before_sums" ] && ok "config and unit files byte-identical" || fail "files changed on the second run"

echo "== 3. Python environments hold the constraints exactly"
for e in klipper:klippy-env moonraker:moonraker-env; do
  name="${e%%:*}"; env="$H/${e##*:}"
  got="$("$env/bin/pip" freeze --all | grep -viE '^pip==' | sort -f)"
  want="$(grep -vE '^\s*(#|$)' "$REPO/release/firmware/pip-constraints-$name.txt" | sort -f)"
  echo "--- $name freeze (python $("$env/bin/python" -c 'import platform; print(platform.python_version(), platform.machine())'))"; echo "$got"
  if [ "$got" = "$want" ]; then ok "$name environment = pip-constraints-$name.txt"; else fail "$name environment differs from pip-constraints-$name.txt:"; diff <(echo "$want") <(echo "$got") || true; fi
done

echo "== 4. HOME through Moonraker to a simulated board"
# The board's data dictionary (its command set and pin names), built from the installed tree with Debian's Arm
# toolchain. Only the dictionary is used; the firmware file itself is fw-board's job (a different compiler here).
DEBIAN_FRONTEND=noninteractive apt-get install -y -q --no-install-recommends gcc-arm-none-eabi libnewlib-arm-none-eabi binutils-arm-none-eabi make > /dev/null
rm -rf /tmp/kb; cp -r "$H/klipper" /tmp/kb
cp "$REPO/release/firmware/skr-mini-e3-v3.config" /tmp/kb/.config
make -C /tmp/kb olddefconfig > /tmp/kb-make.log 2>&1 && make -C /tmp/kb -j"$(nproc)" >> /tmp/kb-make.log 2>&1 || { tail -30 /tmp/kb-make.log; exit 1; }
install -m 0644 /tmp/kb/out/klipper.dict /tmp/board.dict
board_ver="$(python3 -c 'import json; print(json.load(open("/tmp/board.dict"))["version"])')"
exec_line="$(sed -n 's/^ExecStart=//p' /etc/systemd/system/klipper.service)"
mkdir -p /etc/systemd/system/klipper.service.d
printf '[Service]\nExecStart=\nExecStart=%s -o /tmp/board.serial -d /tmp/board.dict\n' "$exec_line" > /etc/systemd/system/klipper.service.d/ci-simulated-board.conf
systemctl daemon-reload; systemctl restart klipper
ready() { [ "$(curl -fsS "$API/printer/info" | jq_py "d['result']['state']")" = ready ]; }
if wait_for 90 ready; then ok "Klipper ready on the installed printer.cfg with the board's dictionary"; else
  fail "Klipper not ready"; curl -fsS "$API/printer/info" || true; tail -40 "$DATA/logs/klippy.log"; exit 1; fi
host_ver="$(curl -fsS "$API/printer/info" | jq_py "d['result']['software_version']")"
echo "host $host_ver, board build $board_ver, pinned $VERSION"
[ "$host_ver" = "$VERSION" ] && [ "$board_ver" = "$VERSION" ] && ok "host and board report $VERSION" || fail "versions differ"
send() { curl -sS -o /tmp/reply.json -w '%{http_code}' -X POST "$API/printer/gcode/script" --data-urlencode "script=$1"; }
code="$(send HOME)"
[ "$code" = 200 ] && ok "HOME through Moonraker: HTTP 200" || { fail "HOME: HTTP $code"; cat /tmp/reply.json; }
homed="$(curl -fsS "$API/printer/objects/query?toolhead=homed_axes" | jq_py "d['result']['status']['toolhead']['homed_axes']")"
[ "$homed" = xyz ] && ok "homed_axes = xyz" || fail "homed_axes = $homed"
n=0
while read -r line; do
  code="$(send "$line")"; n=$((n + 1))
  [ "$code" = 200 ] || { fail "'$line': HTTP $code $(jq_py "d.get('error',{}).get('message','')" < /tmp/reply.json)"; }
done < <(grep -vE '^\s*(;|$)' "$REPO/simulation/klipper/smoke.gcode" | sed 's/\s*;.*$//')
ok "$n smoke.gcode lines sent through Moonraker"
steps="$(as_pi "klippy-env/bin/python klipper/klippy/parsedump.py /tmp/board.dict /tmp/board.serial" 2> /dev/null | grep -c queue_step || true)"
[ "$steps" -gt 0 ] && ok "$steps step commands written for the board" || fail "no step commands reached the board's output"
send FIRMWARE_RESTART > /dev/null; wait_for 60 ready || fail "not ready after FIRMWARE_RESTART"
code="$(send "GOTO_POCKET POCKET=14")"; reply="$(cat /tmp/reply.json)"
case "$code:$reply" in 400:*E_NOT_HOMED*) ok "GOTO_POCKET before HOME refused through Moonraker: HTTP 400, E_NOT_HOMED";;
  *) fail "GOTO_POCKET before HOME: HTTP $code $(echo "$reply" | head -c 300)";; esac

echo "== 5. Moonraker's reach"
listen="$(ss -ltnH 'sport = :7125' | awk '{print $4}' | sort -u | tr '\n' ' ')"
echo "listening: $listen"
case "$listen" in "127.0.0.1:7125 ") ok "Moonraker listens on 127.0.0.1 only";; *) fail "Moonraker listens on $listen";; esac
code="$(curl -s -o /dev/null -w '%{http_code}' "$API/machine/update/status")"
[ "$code" = 404 ] && ok "update manager absent (HTTP 404)" || fail "update manager answered HTTP $code"
grep -E '^(ERROR|WARNING)' "$DATA/logs/moonraker.log" | tail -10 || true

rm -f /etc/systemd/system/klipper.service.d/ci-simulated-board.conf
[ "$bad" -eq 0 ] && echo "PASS: install.sh on $(. /etc/os-release; echo "$PRETTY_NAME") $(uname -m)" || echo "FAILED"
exit "$bad"
