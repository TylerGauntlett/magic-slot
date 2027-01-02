#!/usr/bin/env bash
# CI's check of install.sh (T-0158; workflow fw-pi-install). Runs as root inside an arm64 container whose PID 1 is
# systemd, once on Debian 13 and once on the pinned Raspberry Pi OS Lite image's own files (T-0213), after install.sh has run once as the user `pi`. It checks, in order:
#   1. both services are enabled and running, neither waits for the network, Moonraker reaches Klipper, Klipper says it cannot reach the board
#   2. a second run of install.sh changes nothing: no file rewritten, no service restarted
#   3. the Python environments hold exactly the versions in pip-build-tools.txt and pip-constraints-*.txt
#   4. with Klipper's controller simulated (Klipper's own file-output mode, against the real board's data dictionary,
#      built here from the installed Klipper tree), HOME and the smoke commands sent through Moonraker's HTTP API run;
#      host and board report the same pinned version; a refusal comes back through Moonraker with its E_ name
#   4a. (T-0480) the commands of steps 4.1 to 4.4 of the setup guide, taken out of the guide, run as a reader types them and find
#      what their Check lines promise
#   4b. the saved calibration (T-0340; ICD-03 section 2): SET_POCKET_OFFSET and SET_LEVEL_OFFSET sent, save_variables read
#      back through Moonraker, and again after a firmware restart; then with Klipper's variables file deleted, emptied,
#      cut short at five places and filled with zero bytes, what Klipper does at start-up, and which restart brings it back;
#      (T-0348) a new Klipper process moves a file aside that Klipper would refuse, leaves any other as it is, and starts
#      whatever happens to that check; the check reads the file as the installed Klipper does (test-check-variables.py)
#   4c. (T-0448) the check of the motors before the first HOME: check-motors.py runs CHECK_MOTOR through Moonraker, a motor said to
#      turn the wrong way runs with its direction reversed after the restart it asks for and after install.sh has run again, and
#      a machine is not counted as checked before every part has passed; (T-0480) with the board gone, as with the 24 V plug out,
#      it says so, and once the board is back it starts Klipper again by itself; install.sh names the check until it is done
#   5. Moonraker listens on the Pi's own address only, and its update manager is absent; the README's clone works
#   6. the recognition index (T-0212, T-0256): the pinned pair in ~/card-catalog/index; a wrong checksum (either file)
#      or format is refused with the index left as it was and nothing left behind; a pin change keeps the old index in
#      previous/; an index newer than the pin is kept on a re-run, and CARD_CATALOG_INDEX=pinned goes back to the pin
#      from previous/; a run killed at each point of the swap, then run again, loses nothing and leaves nothing
#      (T-0343) while another program holds the lock on the card data the install says so, waits and then goes on
#      (T-0356) the service, a stand-in unit here, is restarted once an index was replaced under it, and otherwise left alone
#   7. the guide pages (T-0212, T-0256, T-0299): the pinned release is in ~/card-catalog/guide, file for file, and
#      served; a wrong checksum is refused by name with the pages left as they were; with GUIDE_TAG empty the step is
#      skipped; a new pin (a stand-in archive, from incoming/) replaces the pages; an archive reaching outside its folder, or holding a link, is refused, also
#      with the bad entry first among 6,000; a run killed at each point of the swap, then run again, ends whole
#   8. (T-0213) an edited file in a clone is not overwritten; a program that fails (pip, git, apt-get) ends the install
#      with 1 and a FAIL line; with pypi.org gone and an environment missing it changes nothing and ends with 2
#      (T-0601) a clone that must move while git's lock is in it: a lock a killed git left is removed and the install goes
#      on; a lock a running git holds is left alone, waited for, and after the limit refused
# With the argument "offline" (the workflow has disconnected the container's network and restarted it) it checks
# instead that both services came up without a network, and that an
# installed machine with no network changes nothing, says the index and the guide pages are missing (exit 3), and takes
# them from incoming/.
# With "repeat N" (the workflow's input of that name; T-0553) it runs part 8a N times instead, each time after Klipper
# was restarted twice in a row, and then shows what the wait in sv_restart is for (see lock_control).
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
CC="$H/card-catalog"
IDX="$CC/index"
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
VENV="$REPO/release/firmware/versions.env"
set_pins() {  # set_pins KEY=VALUE...: edit the container's copy of versions.env; its first form is in /root/versions.env.orig
  cp /root/versions.env.orig "$VENV"
  for kv in "$@"; do sed -i "s|^${kv%%=*}=.*|$kv|" "$VENV"; done
}
# A new Klipper process, as after power off and on. reset-failed: systemd refuses a sixth start within 10 s.
# It returns once Klipper has asked git about its own folder ("git describe --dirty", then "git status"), which it does
# at every start and writes down as "Git version:" when it has the answers. Both take .git/index.lock, and a git that is
# stopped just then can leave the file behind for good. git itself passes over it in silence, until the first command
# that must write the index: 8a's "git checkout", minutes later (T-0553, run 52620024647).
asked_git() { grep -c '^Git version:' "$DATA/logs/klippy.log" || true; }
sv_restart() {
  local n; n="$(asked_git)"
  systemctl reset-failed klipper; systemctl restart klipper || return 1
  for _ in $(seq 900); do [ "$(asked_git)" -le "$n" ] || return 0; sleep 0.1; done
  echo "Klipper did not write down its git version within 90 s"; return 1
}
LOCK="$H/klipper/.git/index.lock"
no_lock() { [ ! -e "$LOCK" ]; }

sha() { sha256sum "$1" | cut -d' ' -f1; }
run_install() {  # run_install [VAR=VALUE...]: install.sh as pi, with those variables set; sets out and rc
  if out="$(as_pi "$* magic-slot/release/firmware/install.sh" 2>&1)"; then rc=0; else rc=$?; fi
  echo "$out" | sed 's/^/    | /'
}
# said [GREP OPTIONS] PATTERN: the last run_install printed it. No pipe: under pipefail "echo | grep -q" fails when grep
# leaves at the first match while echo is still writing (T-0340, T-0213).
said() { grep -q "$@" <<< "$out"; }
said_fail() { [ "$rc" -eq 1 ] && said 'install: FAIL: '; }
edited_clone() {  # part 8a
  local head_before
  # A git that still runs is waited for. A lock no git holds is a fault of an earlier part, and is named here, not removed.
  wait_for 30 no_lock || { fail "$LOCK is there before 8a begins, since $(stat -c %y "$LOCK"); git now: $(pgrep -a git || echo "none runs, so one was stopped while it held it")"; exit 1; }
  echo '# a local edit' >> "$H/klipper/README.md"
  set_pins "KLIPPER_REF=v0.13.0" "KLIPPER_COMMIT=61c0c8d2ef40340781835dd53fb04cc7a454e37a"
  head_before="$(as_pi "git -C klipper rev-parse HEAD")"
  run_install
  said_fail && said "$H/klipper has local changes" && ok "refused: exit 1, says which folder" || fail "local edit: exit $rc"
  [ "$(tail -1 "$H/klipper/README.md")" = '# a local edit' ] && [ "$(as_pi "git -C klipper rev-parse HEAD")" = "$head_before" ] && ok "the edit is still there and the tree did not move" || fail "the edit or the commit was lost"
  no_lock && ok "install.sh left no git lock when it refused" || fail "install.sh left $LOCK"
  cp /root/versions.env.orig "$VENV"; as_pi "git -C klipper checkout --quiet README.md"
}
names_check() { said 'done\. Check: .*check-motors\.py switches$'; }  # install.sh's last line sends the reader to the check
said_second() { grep -q "$@" <<< "$second"; }  # the same of section 2's run
leftovers() { find "$CC" -maxdepth 1 -name '.*' ! -name .card-data.lock -printf '%f '; }  # the swap's and staging folders, if any
index_is() {  # index_is DIR NPZ_SHA JSON_SHA
  [ -f "$1/index.npz" ] && [ "$(sha "$1/index.npz")" = "$2" ] && [ "$(sha "$1/index.json")" = "$3" ]
}

# The same two restarts without the wait, the second a little later each time: how many leave the lock behind. It counts
# and asserts nothing, because it is a matter of microseconds. The file is removed only with Klipper stopped, when
# systemd has seen its last process end.
lock_control() {  # lock_control TRIES
  local left=0 at="" ms
  for i in $(seq "$1"); do
    ms=$((i % 50)); systemctl reset-failed klipper; systemctl restart klipper
    sleep "$(printf '0.%03d' "$ms")"; systemctl stop klipper
    no_lock || { left=$((left + 1)); at="$at $ms"; rm -f "$LOCK"; }
  done
  systemctl start klipper
  echo "control: Klipper stopped 0 to 49 ms after its start, $1 times: index.lock left behind $left times (ms:${at:- none})"
}
if [ "${1:-}" = repeat ]; then
  echo "== repeat: part 8a $2 times, each after two restarts of Klipper in a row"
  cp "$VENV" /root/versions.env.orig
  for i in $(seq "$2"); do
    echo "-- $i of $2"
    sv_restart && sv_restart || fail "Klipper was not restarted"
    edited_clone
  done
  for i in $(seq $(($2 * 10))); do sv_restart || fail "restart $i"; systemctl stop klipper; no_lock || { fail "a lock left at restart $i"; break; }; done
  ok "$(($2 * 10)) restarts, each stopped as soon as sv_restart returned"
  lock_control $(($2 * 100))
  [ "$bad" -eq 0 ] && echo "PASS: repeat" || echo "FAILED"
  exit "$bad"
fi

if [ "${1:-}" = offline ]; then
  echo "== offline: an installed machine with no network"
  if timeout 10 bash -c 'exec 3<> /dev/tcp/github.com/443' 2> /dev/null; then fail "github.com is still reachable: the test is not offline"; exit 1; fi
  ok "github.com cannot be reached"
  # The workflow restarted the container after cutting its network: systemd has started everything again from nothing.
  answers() { curl -fsS -m 10 "$API/server/info"; }
  wait_for 120 answers && systemctl is-active --quiet klipper && systemctl is-active --quiet moonraker && ok "started with no network: both services running, Moonraker answers $(systemd-analyze time 2> /dev/null | head -1 || true)" || { fail "started with no network: klipper $(systemctl is-active klipper), moonraker $(systemctl is-active moonraker)"; systemctl list-jobs --no-pager; }
  pids() { for s in klipper moonraker; do systemctl show -p MainPID --value "$s"; done | tr '\n' ' '; }
  cfgsums() { find "$DATA/config" "$DATA/systemd" -type f | sort | xargs sha256sum; }
  before_pids="$(pids)"; before_cfg="$(cfgsums)"
  mkdir -p /root/saved; cp "$IDX/index.npz" "$IDX/index.json" /root/saved/
  rm -rf "$IDX/index.npz" "$IDX/index.json" "$IDX/previous" "$CC/guide"
  run_install
  [ "$rc" -eq 3 ] && ok "exit 3 with the index and the guide pages missing and no network" || fail "exit $rc, want 3"
  said 'WARNING: no network' && ok "it says there is no network" || fail "no 'no network' warning"
  said "NOT DONE: index: $INDEX_TAG is not on this Pi.*$CC/incoming/" && ok "it says the index is missing and where to copy it" || fail "no NOT DONE line naming incoming/"
  said "NOT DONE: guide pages: $GUIDE_TAG is not on this Pi.*$CC/incoming/" && ok "it says the guide pages are missing and where to copy them" || fail "no NOT DONE line for the guide pages"
  [ ! -e "$CC/guide" ] && [ -z "$(leftovers)" ] && ok "no empty guide folder made, nothing left behind" || fail "guide folder or leftovers: $(leftovers)"
  [ "$(pids)" = "$before_pids" ] && ok "services not restarted" || fail "PIDs moved: $before_pids -> $(pids)"
  [ "$(cfgsums)" = "$before_cfg" ] && ok "config unchanged" || fail "config changed offline"
  systemctl is-active --quiet klipper && systemctl is-active --quiet moonraker && ok "both services still running" || fail "a service stopped"
  # Copied in by hand, under other names: the checksum decides, not the name.
  install -o "$U" -g "$U" -m 0644 /root/saved/index.npz "$CC/incoming/copied-from-usb.npz"
  install -o "$U" -g "$U" -m 0644 /root/saved/index.json "$CC/incoming/manifest (1).json"
  install -o "$U" -g "$U" -m 0644 /root/real/guide-pages.tar.gz "$CC/incoming/guide-pages (1).tar.gz"
  run_install
  [ "$rc" -eq 0 ] && ok "exit 0 once the files are in incoming/" || fail "exit $rc, want 0"
  index_is "$IDX" "$INDEX_SHA256" "$INDEX_JSON_SHA256" && said "from $CC/incoming$" && ok "the pinned index installed from incoming/" || fail "index not installed from incoming/"
  [ "$(cat "$CC/guide/.release")" = "$GUIDE_TAG $GUIDE_SHA256" ] && [ -f "$CC/guide/index.html" ] && said "guide pages: installed $GUIDE_TAG into $CC/guide" && ok "the pinned guide pages installed from incoming/" || fail "guide pages not installed from incoming/"
  [ -z "$(ls -A "$CC/incoming")" ] && said "removed $CC/incoming/copied-from-usb.npz (a copy of a file now installed)" && ok "the copies taken from incoming/ removed, and said" || fail "incoming/ not emptied: $(ls -A "$CC/incoming")"
  run_install
  [ "$rc" -eq 0 ] && said "index: unchanged ($INDEX_TAG)" && said "guide pages: unchanged ($GUIDE_TAG)" && ok "a further offline run: index and guide pages unchanged, exit 0" || fail "further offline run: exit $rc"
  [ "$bad" -eq 0 ] && echo "PASS: offline" || echo "FAILED"
  exit "$bad"
fi

echo "== 1. services after the first run"
for s in klipper moonraker; do
  systemctl is-enabled --quiet "$s" && systemctl is-active --quiet "$s" && ok "$s enabled and running" || fail "$s not enabled and running"
done
connected() { [ "$(curl -fsS "$API/server/info" | jq_py "d['result']['klippy_connected']")" = True ]; }
if wait_for 60 curl -fsS "$API/server/info"; then
  wait_for 60 connected || true  # Moonraker answers a moment before it has reached Klipper (run 48686348883)
  info="$(curl -fsS "$API/server/info")"
  echo "$info" | jq_py "'klippy_connected', d['result']['klippy_connected'], 'state', d['result']['klippy_state']"
  [ "$(echo "$info" | jq_py "d['result']['klippy_connected']")" = True ] && ok "Moonraker is connected to Klipper's socket" || fail "Moonraker is not connected to Klipper"
  # Moonraker can report itself connected a moment before it answers printer/info (T-0138's race, run 48333205755):
  # ask until it gives a state, as section 4 does.
  klipper_state() { curl -fsS "$API/printer/info" | jq_py "d['result']['state'] + ': ' + d['result']['state_message'].splitlines()[0]"; }
  wait_for 60 klipper_state || true
  msg="$(klipper_state || true)"
  echo "Klipper: $msg"
  case "$msg" in error:*|startup:*) ok "with no board, Klipper reports it (state ${msg%%:*})";; *) fail "Klipper state with no board: $msg";; esac
else
  fail "Moonraker did not answer on $API"; journalctl -u moonraker --no-pager | tail -30
fi

units="$(systemctl show -p Requires -p Wants -p After klipper moonraker)"
case "$units" in *network*) fail "a service waits for the network: $units";; *) ok "neither service waits for the network";; esac

echo "== 2. a second run changes nothing"
pids() { for s in klipper moonraker; do systemctl show -p MainPID --value "$s"; done | tr '\n' ' '; }
sums() { (find "$DATA/config" "$DATA/systemd" "$CC" -type f; ls /etc/systemd/system/klipper.service /etc/systemd/system/moonraker.service) | sort | xargs sha256sum; }
before_pids="$(pids)"; before_sums="$(sums)"
if second="$(as_pi "magic-slot/release/firmware/install.sh" 2>&1)"; then rc=0; else rc=$?; fi
echo "$second"
[ "$rc" -eq 0 ] && ok "second run exit 0" || fail "second run exit $rc"
if echo "$second" | grep -E 'wrote |installed$| at v| started$| restarted$| enabled$|built$|installing |: installed |taken from'; then fail "the second run changed something (lines above)"; else ok "the second run reported nothing changed"; fi
[ "$(pids)" = "$before_pids" ] && ok "services not restarted (PIDs $before_pids)" || fail "PIDs moved: $before_pids -> $(pids)"
[ "$(sums)" = "$before_sums" ] && ok "config and unit files byte-identical" || fail "files changed on the second run"

echo "== 3. Python environments hold the constraints exactly"
for e in klipper:klippy-env moonraker:moonraker-env; do
  name="${e%%:*}"; env="$H/${e##*:}"
  got="$("$env/bin/pip" freeze --all | sort -f)"
  want="$(sed -n 's/^\([^ #]*==[^ ]*\).*/\1/p' "$REPO/release/firmware/pip-build-tools.txt" "$REPO/release/firmware/pip-constraints-$name.txt" | sort -f)"
  echo "--- $name freeze (python $("$env/bin/python" -c 'import platform; print(platform.python_version(), platform.machine())'))"; echo "$got"
  if [ "$got" = "$want" ]; then ok "$name environment = pip-build-tools.txt and pip-constraints-$name.txt"; else fail "$name environment differs from pip-constraints-$name.txt:"; diff <(echo "$want") <(echo "$got") || true; fi
done

echo "== 4. HOME through Moonraker to a simulated board"
# The board's data dictionary (its command set and pin names), built from the installed tree with Debian's Arm
# toolchain. Only the dictionary is used; the firmware file itself is fw-board's job (a different compiler here).
DEBIAN_FRONTEND=noninteractive apt-get install -y -q --no-install-recommends gcc-arm-none-eabi libnewlib-arm-none-eabi binutils-arm-none-eabi make > /dev/null
rm -rf /tmp/kb; cp -R "$H/klipper" /tmp/kb
cp "$REPO/release/firmware/skr-mini-e3-v3.config" /tmp/kb/.config
make -C /tmp/kb olddefconfig > /tmp/kb-make.log 2>&1 && make -C /tmp/kb -j"$(nproc)" >> /tmp/kb-make.log 2>&1 || { tail -30 /tmp/kb-make.log; exit 1; }
install -m 0644 /tmp/kb/out/klipper.dict /tmp/board.dict
board_ver="$(python3 -c 'import json; print(json.load(open("/tmp/board.dict"))["version"])')"
exec_line="$(sed -n 's/^ExecStart=//p' /etc/systemd/system/klipper.service)"
mkdir -p /etc/systemd/system/klipper.service.d
printf '[Service]\nExecStart=\nExecStart=%s -o /tmp/board.serial -d /tmp/board.dict\n' "$exec_line" > /etc/systemd/system/klipper.service.d/ci-simulated-board.conf
systemctl daemon-reload; sv_restart || fail "Klipper was not restarted"
ready() { [ "$(curl -fsS "$API/printer/info" | jq_py "d['result']['state']")" = ready ]; }
if wait_for 90 ready; then ok "Klipper ready on the installed printer.cfg with the board's dictionary"; else
  fail "Klipper not ready"; curl -fsS "$API/printer/info" || true; tail -40 "$DATA/logs/klippy.log"; exit 1; fi
host_ver="$(curl -fsS "$API/printer/info" | jq_py "d['result']['software_version']")"
echo "host $host_ver, board build $board_ver, pinned $VERSION"
[ "$host_ver" = "$VERSION" ] && [ "$board_ver" = "$VERSION" ] && ok "host and board report $VERSION" || fail "versions differ"

echo "== 4a. the setup guide's own commands, steps 4.1 to 4.4 (T-0480)"
guide_step() {  # guide_step N TEXT: the first command under step 4.N's Do line, run as the reader; it must print one line with TEXT
  local cmd got
  cmd="$(awk -v n="### Step 4.$1 " 'index($0, "### ") == 1 { on = index($0, n) == 1; go = 0 } on && /^- \*\*Do:/ { go = 1 }
    on && go && /^        / { sub(/^ +/, ""); print; exit }' "$REPO/release/guide/SETUP.md")"
  [ -n "$cmd" ] || { fail "step 4.$1: no command found in SETUP.md"; return 0; }
  got="$(cd "$H" && sudo -u "$U" -H bash -c "$cmd" || true)"
  echo "    \$ $cmd"; echo "    $got"
  if [ "$(wc -l <<< "$got")" = 1 ] && grep -qF -- "$2" <<< "$got"; then ok "step 4.$1 prints $2"; else fail "step 4.$1 printed '$got', want $2"; fi
}
guide_step 1 "$VERSION"
guide_step 2 '"ready"'
guide_step 3 "\"$VERSION\""
guide_step 4 "\"$VERSION\""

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

echo "== 4b. the saved calibration through Moonraker, and a lost or damaged variables file (T-0340)"
VARS="$DATA/config/card-catalog-variables.cfg"
cp -p "$VARS" /root/variables.orig
echo "--- the installed Klipper's save_variables.py: how the file is read and written"
sed -n '/def __init__/,$p' "$H/klipper/klippy/extras/save_variables.py"
starts() { grep -c '^Start printer at' "$DATA/logs/klippy.log" || true; }
# Every question here has a time limit: Moonraker can hold one for ever (the last part of this section).
state() { curl -sS -m 10 "$API/printer/info" 2> /dev/null | jq_py "d['result']['state'] if 'result' in d else 'none: ' + str(d.get('error', {}).get('message'))" 2> /dev/null; }
settled() { [ "$(starts)" -gt "$starts0" ] && case "$(state)" in ready|error|shutdown) true;; *) false;; esac; }
# Klipper's old state can still be read just after a restart is asked for, so wait for a new start in its log first.
restarted() {  # restarted CMD...: do it, wait for Klipper to start and settle; sets st, the state it settled in
  starts0="$(starts)"
  "$@" > /dev/null || fail "'$*' failed"
  wait_for 90 settled || fail "Klipper did not settle after '$*'"
  st="$(state)"
}
fw_restart() { curl -fsS -m 30 -X POST "$API/printer/firmware_restart"; }  # as the service recovers (ICD-03 section 3 c)
saved() {  # the calibration as the service will ask for it: ICD-03 section 2's object and field, on one line
  curl -fsS -m 10 "$API/printer/objects/query?save_variables=variables" | jq_py "json.dumps(d['result']['status']['save_variables']['variables'], sort_keys=True)"
}
saved_is() {  # saved_is WHAT JSON
  local got; got="$(saved || true)"
  if [ "$got" = "$2" ]; then ok "$1: $got"; else fail "$1: got '$got', want '$2'"; fi
}
put_vars() { printf '%b' "$1" > "$VARS"; }  # in place: owner and mode stay

rm -f "$VARS"; restarted fw_restart
[ "$st" = ready ] && ok "variables file deleted: Klipper starts (ready)" || fail "variables file deleted: state $st"
saved_is "file deleted: no names, so every offset counts as 0" '{}'
[ -f "$VARS" ] && ok "Klipper made an empty file in its place ($(stat -c '%U, %s bytes' "$VARS"))" || fail "no file was made"
curl -fsS "$API/printer/objects/list" | grep '"save_variables"' > /dev/null && ok "Moonraker lists the object save_variables" || fail "save_variables is not in printer/objects/list"
for c in "SET_POCKET_OFFSET POCKET=14 DX=0.35 DY=-0.25" "SET_LEVEL_OFFSET LEVEL=0 DZ=-1.25" "SET_LEVEL_OFFSET LEVEL=1 DZ=0.3"; do
  code="$(send "$c")"; [ "$code" = 200 ] && ok "$c: HTTP 200" || { fail "$c: HTTP $code"; cat /tmp/reply.json; }
done
WANT='{"l0_dz": -1.25, "l1_dz": 0.3, "p14_dx": 0.35, "p14_dy": -0.25}'
saved_is "read back straight away" "$WANT"
restarted fw_restart
[ "$st" = ready ] && ok "ready after a firmware restart" || fail "state $st after a firmware restart"
saved_is "read back after a firmware restart" "$WANT"
echo "--- the file as Klipper wrote it"; cat "$VARS"
cp -p "$VARS" /root/variables.good

show_error() { curl -sS -m 10 "$API/printer/info" | jq_py "d['result']['state_message']" | sed 's/^/    | /'; }
starts_with() {  # starts_with WHAT TEXT JSON: Klipper starts on this file, and serves these values
  put_vars "$2"; restarted fw_restart
  if [ "$st" = ready ]; then ok "$1: Klipper starts, no error"; saved_is "$1: what it then holds" "$3"; else fail "$1: state $st"; show_error; fi
}
asides() { find "$DATA/config" -name "$(basename "$VARS").damaged*" -printf '%f\n' | sort; }  # the files moved aside
sums_aside() { (cd "$DATA/config" && asides | xargs -r sha256sum); }
refuses() {  # refuses WHAT TEXT: Klipper does not start on this file; a new process moves it aside and does (T-0348)
  local was n before after
  cat /root/variables.good > "$VARS"; restarted sv_restart  # from a Klipper that runs
  [ "$st" = ready ] || fail "$1: not ready before the case"
  put_vars "$2"; was="$(sha "$VARS")"; before="$(sums_aside)"; n="$(asides | wc -l)"
  restarted fw_restart  # the same process: the check does not run
  if [ "$st" = error ]; then ok "$1: Klipper does not start (state error)"; else fail "$1: state $st, want error"; fi
  show_error
  curl -sS -m 10 "$API/printer/info" | grep 'Unable to parse existing variable file' > /dev/null && ok "$1: the message names the variable file" || fail "$1: another message"
  restarted sv_restart
  [ "$st" = ready ] && ok "$1: a new Klipper process (as after power off and on) starts: ready" || { fail "$1: state $st in a new Klipper process"; show_error; }
  saved_is "$1: nothing is stored then" '{}'
  after="$(sums_aside)"
  [ "$(asides | wc -l)" -eq $((n + 1)) ] && [ "$(grep -c "^$was " <<< "$after")" -eq 1 ] && ok "$1: the damaged file is kept beside it, byte for byte" || fail "$1: kept: $after; want one more, with $was"
  # Every line there was before is still there: an earlier damaged file is neither overwritten nor renamed.
  [ -z "$before" ] || { [ -z "$(grep -vxF -f <(printf '%s\n' "$after") <<< "$before")" ] && ok "$1: the $n moved aside before it are untouched" || fail "$1: before: $before; after: $after"; }
}
starts_with "file emptied" '' '{}'
starts_with "cut between two lines" '[Variables]\nl0_dz = -1.25\n' '{"l0_dz": -1.25}'
starts_with "cut inside a number" '[Variables]\nl0_dz = -1.25\nl1_dz = 0.3\np14_dx = 0.3' '{"l0_dz": -1.25, "l1_dz": 0.3, "p14_dx": 0.3}'
refuses "cut after the equals sign" '[Variables]\nl0_dz = -1.25\nl1_dz = '
refuses "cut inside a name" '[Variables]\nl0_dz = -1.25\nl1_'
refuses "cut inside the first line" '[Varia'
refuses "filled with zero bytes" '\0\0\0\0\0\0\0\0\0\0\0\0'

echo "--- moved aside by the check:"; asides
[ "$(asides | tr '\n' ' ')" = "$(basename "$VARS").damaged $(basename "$VARS").damaged-2 $(basename "$VARS").damaged-3 $(basename "$VARS").damaged-4 " ] && ok "four damaged files, four names" || fail "names: $(asides | tr '\n' ' ')"
said_in_journal="$(journalctl -u klipper --no-pager -o cat | grep '^check-variables: ' || true)"
printf '%s\n' "$said_in_journal"
[ "$(grep -c 'was damaged .* Moved to ' <<< "$said_in_journal")" -eq 4 ] && ok "the service's journal names each one and why" || fail "the journal does not name four"

echo "--- a file Klipper accepts is left as it is by a new Klipper process (T-0348)"
rm -f "$VARS".damaged*
id_of() { stat -c '%i %s %y %z %U %a' "$VARS"; sha "$VARS"; }  # also its inode and times: not even rewritten
left_alone() {  # left_alone WHAT TEXT JSON
  local was; put_vars "$2"; was="$(id_of)"; restarted sv_restart
  [ "$st" = ready ] && [ "$(id_of)" = "$was" ] && [ -z "$(asides)" ] && ok "$1: ready, the file untouched, nothing beside it" || fail "$1: state $st; before: $was; after: $(id_of); beside it: $(asides)"
  saved_is "$1: what Klipper holds" "$3"
}
left_alone "a good file" "$(cat /root/variables.good)\n" "$WANT"
left_alone "an empty file" '' '{}'
left_alone "a file cut between two lines" '[Variables]\nl0_dz = -1.25\n' '{"l0_dz": -1.25}'
CHECK="$DATA/systemd/check-variables.py"
pre="$(sed -n 's/^ExecStartPre=-//p' /etc/systemd/system/klipper.service)"  # the unit's own command, run as its user
case "$pre" in *" $CHECK $VARS") ok "the service runs the check on $VARS";; *) fail "the service's check: '$pre'";; esac
conf="$(sed -n '/^\[save_variables\]/,/^filename:/s/^filename: *//p' "$DATA/config/printer.cfg")"
[ "${conf/#\~/$H}" = "$VARS" ] && ok "and that is the file printer.cfg names" || fail "printer.cfg names '$conf'"
rm -f "$VARS"
as_pi "$pre" && [ ! -e "$VARS" ] && [ -z "$(asides)" ] && ok "a missing file: the check ends with 0 and makes nothing" || fail "a missing file: the check failed or made something"
restarted sv_restart
[ "$st" = ready ] && saved_is "a missing file: Klipper starts and makes its own" '{}' || fail "a missing file: state $st"

echo "--- the check reads the file as the installed Klipper does"
as_pi "klippy-env/bin/python magic-slot/release/firmware/test-check-variables.py klipper" || fail "check-variables.py and the installed Klipper differ (lines above)"

echo "--- a check that fails never stops Klipper"
cat /root/variables.good > "$VARS"; cp -p "$CHECK" /root/check-variables.py
broken() {  # broken WHAT: with the check in the state it is in now, a new Klipper process starts on the good file
  local t0=$SECONDS; restarted sv_restart
  [ "$st" = ready ] && ok "$1: Klipper starts, ready ($((SECONDS - t0)) s)" || fail "$1: state $st"
  saved_is "$1: the calibration is there" "$WANT"
}
echo 'raise RuntimeError("test")' > "$CHECK"; broken "the check raises an error"
echo 'import os; os.kill(os.getpid(), 9)' > "$CHECK"; broken "the check is killed"
rm -f "$CHECK"; broken "the check is missing"
echo 'import signal, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(3600)' > "$CHECK"; broken "the check hangs and ignores being told to stop"
rm -f "$CHECK"; cp -p /root/check-variables.py "$CHECK"
# A damaged file it cannot move (no write permission on the folder): Klipper is started all the same, and refuses it.
put_vars '[Variables]\nl0_'; chmod a-w "$DATA/config"; restarted sv_restart; chmod u+w "$DATA/config"
[ "$st" = error ] && [ -z "$(asides)" ] && ok "a damaged file that cannot be moved: Klipper is started, and says so (state error)" || fail "a damaged file that cannot be moved: state $st, beside it: $(asides)"
restarted sv_restart
[ "$st" = ready ] && ok "and the next start moves it: ready" || fail "state $st once the folder can be written again"
rm -f "$VARS".damaged*

echo "--- what brings it back from there without a new Klipper process"
pl_restart() { curl -fsS -m 30 -X POST "$API/printer/restart"; }  # Klipper's RESTART: the same process, the board not reset
# Klipper restarted in the same process, because a new one would mend the file.
damage() { cat /root/variables.good > "$VARS"; restarted sv_restart; put_vars '[Variables]\nl0_'; restarted fw_restart; [ "$st" = error ] || fail "not in the state error before the case: $st"; }
damage
code="$(curl -sS -m 10 -o /tmp/reply.json -w '%{http_code}' "$API/printer/objects/query?save_variables=variables")"
echo "save_variables asked for in that state: HTTP $code $(head -c 200 /tmp/reply.json)"
code="$(curl -sS -m 10 -o /tmp/reply.json -w '%{http_code}' -X POST "$API/printer/gcode/script" --data-urlencode script=HOME)"
echo "HOME in that state: HTTP $code $(head -c 200 /tmp/reply.json)"
[ "$code" != 200 ] && ok "no command runs in that state" || fail "HOME was accepted with Klipper in error"
restarted pl_restart
[ "$st" = error ] && ok "POST /printer/restart on the damaged file: error again, and Moonraker answers" || fail "state $st after /printer/restart"
as_pi "mv $VARS $VARS.damaged"; restarted pl_restart
[ "$st" = ready ] && ok "the file moved aside, then POST /printer/restart: ready" || fail "state $st with the file moved aside, after /printer/restart"
saved_is "nothing is stored then" '{}'

# With no serial port at the board's path (the board unplugged or without power, and this container always),
# firmware_restart fails inside Klipper before it closes Moonraker's connection, so Moonraker waits for ever on the old
# one. This is about the port, not the damaged file: the same request with a port there is the second case.
PORT="$(sed -n 's/^serial: *//p' "$DATA/config/mcu-skr-mini-e3-v3.cfg" | head -1)"
again() { [ "$(starts)" -gt "$starts0" ]; }
fw_restart_in_error() {  # sets n (Klipper starts since) and st (Moonraker's answer, or "no answer")
  damage; as_pi "mv $VARS $VARS.damaged"; starts0="$(starts)"
  code="$(curl -sS -m 30 -o /tmp/reply.json -w '%{http_code}' -X POST "$API/printer/firmware_restart" || true)"
  wait_for 30 again || true; sleep 5
  n="$(($(starts) - starts0))"; st="$(state || echo 'no answer')"
  echo "firmware_restart: HTTP $code; Klipper started $n time(s) since; printer/info in 10 s: $st"
}
echo "--- firmware_restart in the state error, no serial port at $PORT"
[ -e "$PORT" ] && fail "$PORT exists: this case needs it missing"
fw_restart_in_error
if [ "$n" -ge 1 ] && [ "$st" = "no answer" ]; then ok "known (ICD-03 section 3 c): Klipper restarts, Moonraker answers nothing from then on"
else fail "Moonraker now answers '$st': put ICD-03 section 3 c right"; fi
grep 'could not open port' "$DATA/logs/klippy.log" | tail -1 || true
restarted sv_restart
[ "$st" = ready ] && ok "a new Klipper process (as after power off and on) brings it back: ready" || fail "state $st after a new Klipper process"
echo "--- the same with a serial port there"
# A pseudo-terminal has no DTR line, which Klipper's reset needs, so borrow one of the runner's own ports if it has one.
tty="$(python3 - <<'EOF' || true
import fcntl, glob, os, struct, sys, termios
for p in sorted(glob.glob("/dev/ttyAMA*") + glob.glob("/dev/ttyS*")):
    try:
        fd = os.open(p, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        fcntl.ioctl(fd, termios.TIOCMBIS, struct.pack("I", termios.TIOCM_DTR))
        termios.tcgetattr(fd)
        print(p); break
    except OSError as e:
        print(p, e, file=sys.stderr)
EOF
)"
if [ -n "$tty" ]; then
  mkdir -p "$(dirname "$PORT")"; ln -s "$tty" "$PORT"; chmod a+rw "$tty"
  fw_restart_in_error
  [ "$st" = ready ] && ok "with a port there ($tty): Klipper restarts and Moonraker answers, ready" || fail "with a port there ($tty): '$st'"
  rm -f "$PORT"; restarted sv_restart
else echo "not shown: this runner has no serial port with a DTR line"; fi

echo "--- control: firmware_restart in the state shutdown"
curl -fsS -m 10 -X POST "$API/printer/emergency_stop" > /dev/null
is_shutdown() { [ "$(state)" = shutdown ]; }
wait_for 20 is_shutdown && ok "emergency stop: state shutdown" || fail "no shutdown after the emergency stop: $(state)"
restarted fw_restart
[ "$st" = ready ] && ok "firmware_restart after a shutdown: ready, and Moonraker answers" || fail "state '$st' after firmware_restart from shutdown"
rm -f "$VARS.damaged"
cat /root/variables.good > "$VARS"; restarted fw_restart
saved_is "a copy of the good file put back: all of it is there again" "$WANT"
cat /root/variables.orig > "$VARS"; restarted fw_restart
[ "$st" = ready ] || fail "not ready with the first file put back: $st"

echo "== 4c. the check of the motors and switches before the first HOME (T-0448)"
python3 "$REPO/release/firmware/test-check-motors.py" && ok "check-motors.py against its stand-in" || fail "check-motors.py against its stand-in (above)"
dir_pin() { curl -fsS "$API/printer/objects/query?configfile=settings" | jq_py "d['result']['status']['configfile']['settings']['stepper_$1']['dir_pin']"; }
check_motors() {  # check_motors PART KEYS: as pi, with those keys typed; sets out and rc
  if out="$(as_pi "printf '$2' | magic-slot/release/firmware/check-motors.py $1" 2>&1)"; then rc=0; else rc=$?; fi
  echo "$out" | sed 's/^/    | /'
}
wait_for 60 ready || fail "not ready"
# The board without its power, and back (T-0480): without the drop-in Klipper looks for a board that is not there.
no_board=/etc/systemd/system/klipper.service.d/ci-simulated-board.conf
as_pi "mkdir -p card-catalog/motors-check && touch card-catalog/motors-check/switches"
mv "$no_board" /tmp/board.conf; systemctl daemon-reload; sv_restart || fail "Klipper was not restarted"  # check-motors.py restarts it again at once
check_motors reach '\n1\n'
[ "$rc" = 1 ] && said 'does not come back' && said '24 V plug' && ! said 'Hands out' && ok "no board: it waits, says so, and moves nothing" || fail "no board: exit $rc"
gone="$(state)"; echo "Klipper with no board: $gone"
mv /tmp/board.conf "$no_board"; systemctl daemon-reload; systemctl reset-failed klipper
starts0="$(starts)"
check_motors reach '\n1\n'
[ "$gone" = error ] && [ "$(starts)" -gt "$starts0" ] && [ "$rc" = 0 ] && said 'Starting it again' && said 'PASSED: reach' && ok "the board is back: it starts Klipper again by itself and goes on" || fail "the board is back: exit $rc, Klipper was '$gone'"
rm -rf "$CC/motors-check"
is_now="$(dir_pin x)"
# The simulated board's switches always read open, so the part that waits for a person's hand is the stand-in's; here it counts as passed.
as_pi "mkdir -p card-catalog/motors-check && touch card-catalog/motors-check/switches"
check_motors reach '\n1\n'
[ "$rc" = 0 ] && said "PASSED: reach" && ok "CHECK_MOTOR runs on the board's drivers, through Moonraker" || fail "reach: exit $rc"
code="$(send PARK)"
[ "$code" = 400 ] && grep -q E_NOT_HOMED /tmp/reply.json && ok "after it the machine counts as not homed" || fail "PARK after CHECK_MOTOR: HTTP $code"
check_motors track '\n2\n'
[ "$rc" = 1 ] && [ "$(dir_pin x)" = "!$is_now" ] && [ "$(dir_pin y)" = Y_DIR ] && ok "a motor that turned the wrong way: Klipper runs with $(dir_pin x)" || fail "exit $rc, dir_pin '$(dir_pin x)', was '$is_now'"
run_install
[ -f "$DATA/config/card-catalog-direction-x.cfg" ] && [ "$(dir_pin x)" = "!$is_now" ] && ok "install.sh leaves the direction alone" || fail "the direction is gone after install.sh"
names_check && ! said 'HOME' && ok "install.sh's last line sends a machine not checked yet to the check, not to HOME" || fail "install.sh's last line (above)"
as_pi "touch card-catalog/motors-checked"; run_install
said "done\. Check: Klipper must report $VERSION" && ! names_check && ok "and not a machine that has been checked" || fail "install.sh's last line on a checked machine (above)"
rm "$CC/motors-checked"
check_motors start '\n'
[ "$rc" = 1 ] && said "track, lift" && [ ! -e "$CC/motors-checked" ] && ok "not counted as checked with two parts to go" || fail "start: exit $rc"
rm -rf "$DATA/config/card-catalog-direction-x.cfg" "$CC/motors-check"
send FIRMWARE_RESTART > /dev/null; wait_for 60 ready || fail "not ready after FIRMWARE_RESTART"

echo "== 5. Moonraker's reach"
listen="$(ss -ltnH 'sport = :7125' | awk '{print $4}' | sort -u | tr '\n' ' ')"
echo "listening: $listen"
case "$listen" in "127.0.0.1:7125 ") ok "Moonraker listens on 127.0.0.1 only";; *) fail "Moonraker listens on $listen";; esac
code="$(curl -s -o /dev/null -w '%{http_code}' "$API/machine/update/status")"
[ "$code" = 404 ] && ok "update manager absent (HTTP 404)" || fail "update manager answered HTTP $code"
grep -E '^(ERROR|WARNING)' "$DATA/logs/moonraker.log" | tail -10 || true

echo "== 5b. the README's route: a clone of the repository holds the script"
rm -rf /tmp/clone-check
if as_pi "git clone --quiet --depth 1 https://github.com/TylerGauntlett/magic-slot /tmp/clone-check" && [ -x /tmp/clone-check/release/firmware/install.sh ] && [ -f /tmp/clone-check/simulation/klipper/config/machine.cfg ]; then
  ok "git clone --depth 1 of the public repository gives an executable install.sh and the config (main, not this branch)"
else fail "the README's clone command did not give a runnable install.sh"; fi
rm -rf /tmp/clone-check

echo "== 6. the recognition index"
cp "$VENV" /root/versions.env.orig
REAL_NPZ="$INDEX_SHA256"; REAL_JSON="$INDEX_JSON_SHA256"
index_is "$IDX" "$REAL_NPZ" "$REAL_JSON" && ok "after the first run: $INDEX_TAG in $IDX, both checksums as pinned" || fail "the pinned index is not in $IDX"
[ ! -e "$IDX/previous" ] && ok "a first install has no previous index" || fail "$IDX/previous exists after a first install"
[ "$(stat -c %U "$IDX/index.npz")" = "$U" ] && ok "owned by $U" || fail "owner $(stat -c %U "$IDX/index.npz")"
python3 -c 'import sys,zipfile; n=sorted(zipfile.ZipFile(sys.argv[1]).namelist()); print(n); sys.exit(n != ["hashes.npy","records.npy"])' "$IDX/index.npz" && ok "index.npz holds hashes and records" || fail "index.npz is not the expected archive"
said_second "index: unchanged ($INDEX_TAG)" && ok "the second run said the index is unchanged" || fail "the second run did not say 'index: unchanged'"
# A stand-in index: any bytes do, the script checks checksums and the manifest only.
F=/root/fixture; rm -rf "$F"; mkdir -p "$F"
head -c 4096 /dev/urandom > "$F/index.npz"
fx_json() {  # fx_json FORMAT HASH_VERSION > file
  printf '{"format": %s, "hash_version": %s, "sha256": "%s", "printings": 3, "faces": 3, "bulk_updated_at": "2999-12-31T00:00:00+00:00"}\n' "$1" "$2" "$(sha "$F/index.npz")"
}
fx_json 1 1 > "$F/index.json"; fx_json 2 1 > "$F/index-f2.json"
FX_NPZ="$(sha "$F/index.npz")"; FX_JSON="$(sha "$F/index.json")"; FX_F2="$(sha "$F/index-f2.json")"

echo "-- 6a. pins that the release does not match: download refused, index left alone, nothing left behind"
mkdir -p /root/real; cp "$IDX/index.npz" "$IDX/index.json" /root/real/
set_pins "INDEX_SHA256=$FX_NPZ" "INDEX_JSON_SHA256=$FX_JSON"
run_install
[ "$rc" -eq 1 ] && said 'index.json from .* versions.env pins' && ok "index.json downloaded with the wrong checksum: exit 1, said so" || fail "wrong-checksum index.json: exit $rc"
index_is "$IDX" "$REAL_NPZ" "$REAL_JSON" && [ ! -e "$IDX/previous" ] && ok "index left as it was" || fail "the index changed after a refused download"
[ -z "$(leftovers)" ] && ok "no staging files left" || fail "left in $CC: $(leftovers)"
# index.json as pinned, index.npz not: the second download is the one refused.
set_pins "INDEX_SHA256=$FX_NPZ"
run_install
[ "$rc" -eq 1 ] && said 'index.npz from .* versions.env pins' && ok "index.npz downloaded with the wrong checksum: exit 1, said so" || fail "wrong-checksum index.npz: exit $rc"
index_is "$IDX" "$REAL_NPZ" "$REAL_JSON" && [ ! -e "$IDX/previous" ] && ok "index left as it was" || fail "the index changed after a refused index.npz"
[ -z "$(leftovers)" ] && ok "no staging files left (about 11 MB were downloaded)" || fail "left in $CC: $(leftovers)"

echo "-- 6b. a manifest of a format the software does not read: refused"
install -o "$U" -g "$U" -m 0644 "$F/index.npz" "$CC/incoming/index.npz"
install -o "$U" -g "$U" -m 0644 "$F/index-f2.json" "$CC/incoming/index.json"
set_pins "INDEX_SHA256=$FX_NPZ" "INDEX_JSON_SHA256=$FX_F2"
run_install
[ "$rc" -eq 1 ] && said 'format 2' && ok "format 2 refused: exit 1" || fail "format 2: exit $rc"
index_is "$IDX" "$REAL_NPZ" "$REAL_JSON" && ok "index left as it was" || fail "the index changed after a refused format"
[ -f "$CC/incoming/index.npz" ] && [ -z "$(leftovers)" ] && ok "incoming/ kept its files, no staging files left" || fail "after the refusal: incoming $(ls -A "$CC/incoming"), left $(leftovers)"

echo "-- 6c. a new pin: the old index goes to previous/"
install -o "$U" -g "$U" -m 0644 "$F/index.json" "$CC/incoming/index.json"
set_pins "INDEX_TAG=index-29991231" "INDEX_SHA256=$FX_NPZ" "INDEX_JSON_SHA256=$FX_JSON"
run_install
[ "$rc" -eq 0 ] && said "index: installed index-29991231 .* from $CC/incoming; the one it replaced (Default Cards of 20261204, [0-9]* printings) is in $IDX/previous" && ok "new pin installed from incoming/, the line says where the old one went: exit 0" || fail "new pin: exit $rc"
index_is "$IDX" "$FX_NPZ" "$FX_JSON" && ok "current = the new pin" || fail "current is not the new pin"
index_is "$IDX/previous" "$REAL_NPZ" "$REAL_JSON" && ok "previous = $INDEX_TAG" || fail "previous does not hold $INDEX_TAG"
[ -z "$(ls -A "$CC/incoming")" ] && ok "the files taken from incoming/ removed" || fail "incoming/ holds $(ls -A "$CC/incoming")"

echo "-- 6d. a re-run over an index newer than the pin keeps it and says so; CARD_CATALOG_INDEX=pinned goes back"
cp /root/versions.env.orig "$VENV"
run_install
[ "$rc" -eq 0 ] && said "index: kept the one in $IDX (Default Cards of 29991231, 3 printings): it is newer than the pinned $INDEX_TAG" && ok "the newer index kept: exit 0, said so" || fail "newer index: exit $rc"
index_is "$IDX" "$FX_NPZ" "$FX_JSON" && index_is "$IDX/previous" "$REAL_NPZ" "$REAL_JSON" && ok "current and previous untouched" || fail "a newer index was changed"
run_install CARD_CATALOG_INDEX=pinned
[ "$rc" -eq 0 ] && said "index: installed $INDEX_TAG .* from $IDX/previous; the one it replaced (Default Cards of 29991231, 3 printings) is in $IDX/previous$" && ok "CARD_CATALOG_INDEX=pinned: $INDEX_TAG back from previous/, exit 0" || fail "back to the pin: exit $rc"
index_is "$IDX" "$REAL_NPZ" "$REAL_JSON" && index_is "$IDX/previous" "$FX_NPZ" "$FX_JSON" && ok "current = $INDEX_TAG, previous = the stand-in" || fail "current/previous wrong after going back"
run_install
[ "$rc" -eq 0 ] && said "index: unchanged ($INDEX_TAG)" && ok "and once more: unchanged" || fail "after going back, a further run: exit $rc"

echo "-- 6d2. a copy from incoming/ that is cut short (a full card): refused, index left alone (T-0213)"
head -c 8000000 /dev/urandom > "$F/c.npz"
printf '{"format": 1, "hash_version": 1, "sha256": "%s", "printings": 5, "faces": 5, "bulk_updated_at": "2999-12-29T00:00:00+00:00"}\n' "$(sha "$F/c.npz")" > "$F/c.json"
install -o "$U" -g "$U" -m 0644 "$F/c.npz" "$F/c.json" "$CC/incoming/"
set_pins "INDEX_TAG=index-29991229" "INDEX_SHA256=$(sha "$F/c.npz")" "INDEX_JSON_SHA256=$(sha "$F/c.json")"
run_install "ulimit -f 4096;"  # no file above 4 MiB: cp stops half way, as it does with no space left
[ "$rc" -eq 1 ] && said 'FAIL: index.npz could not be copied whole from' && ok "a cut-off copy refused: exit 1, said so" || fail "cut-off copy: exit $rc"
index_is "$IDX" "$REAL_NPZ" "$REAL_JSON" && [ -z "$(leftovers)" ] && [ -f "$CC/incoming/c.npz" ] && ok "index left as it was, nothing left behind, incoming/ kept" || fail "after the cut-off copy: left $(leftovers)"
rm -f "$CC/incoming/"*; cp /root/versions.env.orig "$VENV"

echo "-- 6e. interrupted at each point of the swap, then run again: nothing lost, nothing left behind"
# State before each: current = $INDEX_TAG, previous = stand-in A. The pin becomes stand-in B, from incoming/, so a
# finished run has B current, $INDEX_TAG in previous/, and A removed with a line saying so.
head -c 4096 /dev/urandom > "$F/b.npz"
printf '{"format": 1, "hash_version": 1, "sha256": "%s", "printings": 4, "faces": 4, "bulk_updated_at": "2999-12-30T00:00:00+00:00"}\n' "$(sha "$F/b.npz")" > "$F/b.json"
FXB_NPZ="$(sha "$F/b.npz")"; FXB_JSON="$(sha "$F/b.json")"
real_kept() { index_is "$IDX" "$REAL_NPZ" "$REAL_JSON" || index_is "$IDX/previous" "$REAL_NPZ" "$REAL_JSON" || index_is "$CC/.index.old" "$REAL_NPZ" "$REAL_JSON"; }
for point in index-built index-marker-written index-ready index-old-moved index-new-in; do
  rm -rf "$IDX"; mkdir -p "$IDX/previous"
  cp /root/real/index.npz /root/real/index.json "$IDX/"; cp "$F/index.npz" "$IDX/previous/index.npz"; cp "$F/index.json" "$IDX/previous/index.json"
  chown -R "$U:$U" "$IDX"
  install -o "$U" -g "$U" -m 0644 "$F/b.npz" "$CC/incoming/b.npz"; install -o "$U" -g "$U" -m 0644 "$F/b.json" "$CC/incoming/b.json"
  set_pins "INDEX_TAG=index-29991230" "INDEX_SHA256=$FXB_NPZ" "INDEX_JSON_SHA256=$FXB_JSON"
  run_install CARD_CATALOG_TEST_STOP_AT="$point"
  [ "$rc" -eq 137 ] && said "test: stopping at $point" && ok "$point: killed there (exit 137)" || fail "$point: not killed there, exit $rc"
  real_kept && ok "$point: $INDEX_TAG still on the Pi after the kill (left: $(leftovers))" || fail "$point: $INDEX_TAG lost by the kill"
  run_install
  [ "$rc" -eq 0 ] && ok "$point: the next run exits 0" || fail "$point: the next run exit $rc"
  index_is "$IDX" "$FXB_NPZ" "$FXB_JSON" && index_is "$IDX/previous" "$REAL_NPZ" "$REAL_JSON" && ok "$point: current = the new pin, previous = $INDEX_TAG (both files)" || fail "$point: current/previous wrong: $(ls -A "$IDX" "$IDX/previous" 2>&1 | tr '\n' ' ')"
  said "the older one that was in $IDX/previous (Default Cards of 29991231, 3 printings) was removed" && ok "$point: the removed index has its line" || fail "$point: no line for the removed index"
  [ -z "$(leftovers)" ] && [ -z "$(ls -A "$CC/incoming")" ] && ok "$point: no swap folders left, incoming/ emptied" || fail "$point: left $(leftovers), incoming $(ls -A "$CC/incoming")"
done
cp /root/versions.env.orig "$VENV"
run_install CARD_CATALOG_INDEX=pinned
index_is "$IDX" "$REAL_NPZ" "$REAL_JSON" && ok "back to $INDEX_TAG" || fail "could not go back to $INDEX_TAG"
rm -rf "$IDX/previous"

echo "-- 6f. the lock on the card data (T-0343; what the service does with it is software/service/test_card_data.py's)"
[ "$(stat -c '%U %s' "$CC/.card-data.lock")" = "$U 0" ] && ok "the lock's file is there, empty, owned by $U" || fail "the lock's file: $(ls -l "$CC/.card-data.lock" 2>&1)"
as_pi "flock -n $CC/.card-data.lock true" && ok "free after every run above, the killed ones included" || fail "still held after the runs above"
rm -f /tmp/lock-held
as_pi "nohup flock $CC/.card-data.lock sh -c 'touch /tmp/lock-held; until grep -qs waiting.for.another /tmp/lock-run; do sleep 0.2; done; sleep 2' > /dev/null 2>&1 &"
wait_for 10 test -e /tmp/lock-held || fail "the lock could not be taken for the test"
as_pi "magic-slot/release/firmware/install.sh" > /tmp/lock-run 2>&1 && rc=0 || rc=$?
out="$(cat /tmp/lock-run)"; echo "$out" | sed 's/^/    | /'
[ "$rc" -eq 0 ] && said 'waiting for another program' && said "index: unchanged ($INDEX_TAG)" && ok "held by another program: the install waited, then went on: exit 0" || fail "with the lock held: exit $rc"

echo "-- 6g. the Card Catalog service (T-0356): restarted when the index was replaced and it runs, left alone otherwise"
# A stand-in unit of the service's name: the install only asks whether it is active and restarts it. ExecStart notes
# which index it found, and whether the card data's lock was free, as the service's own start would.
cat > /etc/systemd/system/card-catalog.service <<EOF
[Service]
User=$U
ExecStart=/bin/sh -c 'if flock -n $CC/.card-data.lock true; then l=free; else l=held; fi; echo "\$(sha256sum < $IDX/index.npz | cut -c1-64) \$l" >> /tmp/service-starts; exec sleep infinity'
EOF
: > /tmp/service-starts; chown "$U" /tmp/service-starts
systemctl daemon-reload
starts() { wc -l < /tmp/service-starts; }
service_pid() { systemctl show -p MainPID --value card-catalog; }
new_pin() {  # the stand-in index B as the pin, its files in incoming/
  install -o "$U" -g "$U" -m 0644 "$F/b.npz" "$F/b.json" "$CC/incoming/"
  set_pins "INDEX_TAG=index-29991230" "INDEX_SHA256=$FXB_NPZ" "INDEX_JSON_SHA256=$FXB_JSON" "$@"
}
new_pin; run_install
[ "$rc" -eq 0 ] && index_is "$IDX" "$FXB_NPZ" "$FXB_JSON" && [ "$(starts)" = 0 ] && ! systemctl is-active --quiet card-catalog && ! said 'restarting card-catalog' && ok "stopped: the index replaced, the service left stopped, nothing said" || fail "with the service stopped: exit $rc, $(starts) start(s)"
systemctl start card-catalog; wait_for 10 test -s /tmp/service-starts || fail "the stand-in service did not start"
p0="$(service_pid)"
run_install
[ "$rc" -eq 0 ] && said 'index: unchanged' && [ "$(service_pid)" = "$p0" ] && ok "running, index unchanged: not restarted" || fail "index unchanged: exit $rc, PID $p0 -> $(service_pid)"
cp /root/versions.env.orig "$VENV"; run_install CARD_CATALOG_INDEX=pinned
two_starts() { [ "$(starts)" = 2 ]; }
wait_for 10 two_starts || true
[ "$rc" -eq 0 ] && said 'restarting card-catalog' && [ "$(service_pid)" != "$p0" ] && [ "$(tail -1 /tmp/service-starts)" = "$REAL_NPZ free" ] && ok "running, index replaced: restarted once, with the new index in place and the lock free" || fail "index replaced: exit $rc, starts: $(cat /tmp/service-starts)"
[ "$(tail -n 1 <<< "$out" | cut -c1-14)" = "install: done." ] && ok "the last line is still the one that says done" || fail "last line: $(tail -n 1 <<< "$out")"
# A run that stops after the index is in (here at the guide's checksum) must not leave the service on the old one.
p0="$(service_pid)"; new_pin "GUIDE_TAG=guide-20261226" "GUIDE_SHA256=$FXB_NPZ"; run_install
[ "$rc" -eq 1 ] && index_is "$IDX" "$FXB_NPZ" "$FXB_JSON" && said 'restarting card-catalog' && [ "$(service_pid)" != "$p0" ] && ok "a run that fails at the guide pages, after the index: restarted all the same, exit 1" || fail "failed at the guide: exit $rc, PID $p0 -> $(service_pid)"
# Killed between the index going in and the restart: the next run finds the marker and makes up for it.
cp /root/versions.env.orig "$VENV"; run_install CARD_CATALOG_INDEX=pinned CARD_CATALOG_TEST_STOP_AT=index-new-in
p0="$(service_pid)"; [ "$rc" -eq 137 ] || fail "not killed at index-new-in: exit $rc"
run_install
[ "$rc" -eq 0 ] && said 'index: unchanged' && said 'restarting card-catalog' && [ "$(service_pid)" != "$p0" ] && ok "killed before the restart: the next run restarts it" || fail "after a kill: exit $rc, PID $p0 -> $(service_pid)"
systemctl stop card-catalog; rm -f /etc/systemd/system/card-catalog.service /tmp/service-starts; systemctl daemon-reload
index_is "$IDX" "$REAL_NPZ" "$REAL_JSON" || fail "section 6g did not end on $INDEX_TAG"
rm -rf "$IDX/previous"

echo "== 7. the guide pages"
guide_is() { [ "$(cat "$CC/guide/.release" 2> /dev/null)" = "$1 $2" ]; }  # guide_is TAG SHA
# The release's archive, downloaded here a second time: what is on the Pi must be its files and nothing else. Kept for
# the offline run, which has no network to fetch it with.
curl -fsSL --retry 3 -o /root/real/guide-pages.tar.gz "https://github.com/TylerGauntlett/magic-slot/releases/download/$GUIDE_TAG/$GUIDE_ASSET"
[ "$(sha /root/real/guide-pages.tar.gz)" = "$GUIDE_SHA256" ] && ok "release $GUIDE_TAG holds the archive versions.env pins" || fail "$GUIDE_ASSET of $GUIDE_TAG is $(sha /root/real/guide-pages.tar.gz), not the pin"
rm -rf /root/real/guide; mkdir -p /root/real/guide; tar -xzf /root/real/guide-pages.tar.gz -C /root/real/guide --no-same-owner
real_guide() { guide_is "$GUIDE_TAG" "$GUIDE_SHA256" && diff -r --exclude=.release /root/real/guide "$CC/guide"; }
real_guide && ok "the first run installed $GUIDE_TAG into $CC/guide: $(find "$CC/guide" -name '*.html' -printf '%f ')" || fail "the pinned guide pages are not in $CC/guide"
[ "$(stat -c %U "$CC/guide/index.html")" = "$U" ] && ok "owned by $U" || fail "guide owner $(stat -c %U "$CC/guide/index.html")"
said_second "guide pages: unchanged ($GUIDE_TAG)" && ok "the second run said the guide pages are unchanged" || fail "the second run did not say 'guide pages: unchanged'"
as_pi "nohup python3 -m http.server --bind 127.0.0.1 8099 -d $CC/guide > /tmp/http.log 2>&1 &"
if wait_for 20 curl -fsS http://127.0.0.1:8099/user-manual.html && curl -fsS http://127.0.0.1:8099/ > /tmp/guide-index && grep -q '<title>Card Catalog guides' /tmp/guide-index; then
  ok "a static web server run as $U serves $CC/guide (stand-in for the service's help link)"
else fail "the pages could not be served"; cat /tmp/http.log; fi
pkill -f 'http.server --bind 127.0.0.1 8099' || true

echo "-- 7a. a pin the release does not match, no pin, and a new pin"
set_pins "GUIDE_SHA256=$FX_NPZ"
run_install
[ "$rc" -eq 1 ] && said "$GUIDE_ASSET from .*/$GUIDE_TAG/$GUIDE_ASSET has SHA256 $GUIDE_SHA256, versions.env pins $FX_NPZ" && ok "$GUIDE_ASSET downloaded with the wrong checksum: exit 1, named" || fail "wrong-checksum $GUIDE_ASSET: exit $rc"
real_guide && [ -z "$(leftovers)" ] && ok "pages left as they were, nothing left behind" || fail "after the refusal: left $(leftovers)"
set_pins "GUIDE_TAG=" "GUIDE_SHA256="
run_install
[ "$rc" -eq 0 ] && said 'guide pages: none pinned' && real_guide && ok "with GUIDE_TAG empty the install says none is pinned, leaves the pages and goes on" || fail "GUIDE_TAG empty: exit $rc"
G=/root/guide-src; rm -rf "$G"; mkdir -p "$G/good/pictures"
printf '<!doctype html><title>Card Catalog guides (stand-in)</title><a href="user-manual.html">User manual</a>\n' > "$G/good/index.html"
printf '<!doctype html><title>User manual (stand-in)</title>\n' > "$G/good/user-manual.html"
head -c 100 /dev/urandom > "$G/good/pictures/step-1-1.png"
tar -czf "$G/guide-pages.tar.gz" -C "$G/good" .
GSHA="$(sha "$G/guide-pages.tar.gz")"
install -o "$U" -g "$U" -m 0644 "$G/guide-pages.tar.gz" "$CC/incoming/guide-pages.tar.gz"
set_pins "GUIDE_TAG=guide-29991231" "GUIDE_SHA256=$GSHA"
run_install
[ "$rc" -eq 0 ] && said 'guide pages: installed guide-29991231' && ok "a new pin, a stand-in archive from incoming/, installed: exit 0" || fail "guide archive: exit $rc"
[ -f "$CC/guide/index.html" ] && [ -f "$CC/guide/user-manual.html" ] && [ -f "$CC/guide/pictures/step-1-1.png" ] && [ ! -e "$CC/guide/setup.html" ] && ok "its pages at $CC/guide, none of the old ones" || fail "pages not at $CC/guide"
guide_is guide-29991231 "$GSHA" && ok ".release names the tag and checksum" || fail ".release wrong"
[ "$(stat -c %U "$CC/guide/index.html")" = "$U" ] && ok "owned by $U" || fail "guide owner $(stat -c %U "$CC/guide/index.html")"
run_install
[ "$rc" -eq 0 ] && said 'guide pages: unchanged (guide-29991231)' && ok "a second run: guide unchanged" || fail "guide second run: exit $rc"
echo "-- 7b. archives that reach outside their folder, or hold a link: refused, pages left alone"
mkdir -p "$G/evil"; printf 'x' > "$G/evil/index.html"
# Written with Python's tarfile: GNU tar strips a leading "../" when it creates an archive.
python3 -c 'import sys,tarfile; t=tarfile.open(sys.argv[1],"w:gz"); t.add(sys.argv[2],"index.html"); t.add(sys.argv[2],"../escaped.html"); t.close()' "$G/dotdot.tar.gz" "$G/evil/index.html"
ln -sf /etc/passwd "$G/evil/link.html"; tar -czf "$G/link.tar.gz" -C "$G/evil" index.html link.html
# The same two, each with the bad entry first and 6,000 good files after it: enough listing (about 0.5 MB) that tar
# is still writing when the check has its answer (T-0256).
python3 - "$G" "$G/evil/index.html" << 'PY'
import io, sys, tarfile
g = sys.argv[1]
for name, bad in (("big-link", "link"), ("big-dotdot", "dotdot")):
    t = tarfile.open(f"{g}/{name}.tar.gz", "w:gz")
    if bad == "link":
        ti = tarfile.TarInfo("aaa-link.html"); ti.type = tarfile.SYMTYPE; ti.linkname = "/etc/passwd"; t.addfile(ti)
    else:
        ti = tarfile.TarInfo("../escaped.html"); ti.size = 1; t.addfile(ti, io.BytesIO(b"x"))
    t.add(sys.argv[2], "index.html")
    for i in range(6000):
        ti = tarfile.TarInfo(f"pages/page-{i:05d}-of-a-long-guide.html"); ti.size = 1; t.addfile(ti, io.BytesIO(b"x"))
    t.close()
PY
# What let the T-0212 script accept both big archives was "tar | grep -q" under pipefail, and whether it did depended on
# timing. So the lines themselves are looked for, not the accident: install.sh pipes nothing into "grep -q".
if grep -nE '^[^#]*\|[[:space:]]*grep -[a-zA-Z]*q' "$REPO/release/firmware/install.sh"; then fail "install.sh pipes into grep -q (above)"; else ok "install.sh pipes nothing into grep -q"; fi
for a in dotdot link big-dotdot big-link; do
  rm -f "$CC/incoming/"*
  install -o "$U" -g "$U" -m 0644 "$G/$a.tar.gz" "$CC/incoming/$a.tar.gz"
  set_pins "GUIDE_TAG=guide-bad-$a" "GUIDE_SHA256=$(sha "$G/$a.tar.gz")"
  run_install
  [ "$rc" -eq 1 ] && said -E 'holds (something other than files|a path outside)' && ok "$a archive refused: exit 1" || fail "$a archive: exit $rc"
  [ -z "$(leftovers)" ] && [ -f "$CC/incoming/$a.tar.gz" ] && ok "$a: nothing left behind, incoming/ kept the file" || fail "$a: left $(leftovers)"
  guide_is guide-29991231 "$GSHA" && [ ! -e "$CC/guide/link.html" ] && ok "pages left as they were" || fail "pages changed by the $a archive"
done
[ -z "$(find "$H" -name escaped.html)" ] && ok "nothing written outside the guide folder" || fail "a file landed outside the guide folder"
rm -f "$CC/incoming/"*
cp /root/versions.env.orig "$VENV"
run_install
[ "$rc" -eq 0 ] && real_guide && ok "back to $GUIDE_TAG" || fail "could not go back to $GUIDE_TAG: exit $rc"

echo "-- 7c. the guide swap interrupted at each point, then run again"
for point in guide-built "guide pages-marker-written" "guide pages-ready" "guide pages-old-moved" "guide pages-new-in"; do
  rm -rf "$CC/guide"; cp -R /root/real/guide "$CC/guide"; echo "$GUIDE_TAG $GUIDE_SHA256" > "$CC/guide/.release"; chown -R "$U:$U" "$CC/guide"
  install -o "$U" -g "$U" -m 0644 "$G/guide-pages.tar.gz" "$CC/incoming/guide-pages.tar.gz"
  set_pins "GUIDE_TAG=guide-29991231" "GUIDE_SHA256=$GSHA"
  run_install "CARD_CATALOG_TEST_STOP_AT='$point'"
  [ "$rc" -eq 137 ] && said "test: stopping at $point" && ok "$point: killed there (exit 137)" || fail "$point: not killed there, exit $rc"
  { real_guide || guide_is guide-29991231 "$GSHA" || diff -r --exclude=.release /root/real/guide "$CC/.guide.old"; } > /dev/null && ok "$point: a whole set of pages still on the Pi (left: $(leftovers))" || fail "$point: pages lost by the kill"
  run_install
  [ "$rc" -eq 0 ] && guide_is guide-29991231 "$GSHA" && diff -r --exclude=.release "$G/good" "$CC/guide" && ok "$point: the next run ends with the new pages, whole: exit 0" || fail "$point: the next run: exit $rc"
  [ -z "$(leftovers)" ] && [ -z "$(ls -A "$CC/incoming")" ] && ok "$point: no swap folders left, incoming/ emptied" || fail "$point: left $(leftovers), incoming $(ls -A "$CC/incoming")"
done
cp /root/versions.env.orig "$VENV"
run_install
[ "$rc" -eq 0 ] && real_guide && ok "back to $GUIDE_TAG" || fail "could not go back to $GUIDE_TAG: exit $rc"

echo "== 8. what stops the install says so and ends it with 1; nothing is thrown away (T-0213)"
echo "-- 8a. an edited file in ~/klipper when the pin moves"
edited_clone
echo "-- 8a2. a git lock in ~/klipper when the pin moves (T-0601)"
# The locks are git's own: "git commit -a" takes index.lock and keeps it while its editor is open. The editor here stays
# until /tmp/let-go is there, or the install has said that it waits; it then notes whether the lock was still there. It writes no message, so
# that git gives up its commit and the lock. It ends by itself after 120 s.
cat > /tmp/slow-editor <<EOF
#!/bin/sh
touch /tmp/git-holds
for i in \$(seq 600); do [ ! -e /tmp/let-go ] && ! grep -qs 'waiting for another git' /tmp/git-run || break; sleep 0.2; done
sleep 2; [ ! -e $LOCK ] || touch /tmp/lock-kept
EOF
chmod 755 /tmp/slow-editor
at_pin() { [ "$(as_pi "git -C klipper rev-parse HEAD")" = "$KLIPPER_COMMIT" ]; }
old_clone() {  # ~/klipper as an older release left it, so that this release's pin moves it
  wait_for 30 no_lock || fail "$LOCK is there before the case begins"
  as_pi "git -C klipper fetch --quiet --depth 1 origin refs/tags/v0.13.0:refs/tags/v0.13.0 && git -C klipper checkout --quiet --force v0.13.0" || fail "git could not move the clone"
  ! at_pin || fail "the clone did not go back to v0.13.0"
}
git_holds() {  # a git at work in ~/klipper that holds index.lock
  rm -f /tmp/git-holds /tmp/let-go /tmp/lock-kept /tmp/git-run
  as_pi "GIT_EDITOR=/tmp/slow-editor nohup git -C klipper -c user.name=ci -c user.email=ci@localhost commit -a --allow-empty > /tmp/git-commit 2>&1 &"
  wait_for 20 test -e /tmp/git-holds && [ -e "$LOCK" ] || fail "no git holds the lock: $(cat /tmp/git-commit)"
}
asked_more() { [ "$(asked_git)" -gt "$asked" ]; }
settle() {  # a Klipper the install has started again has asked git about its folder (see sv_restart); asked: its count before
  ! said 'install: klipper restarted' || wait_for 90 asked_more || fail "Klipper did not write down its git version"
}
old_clone; git_holds
pkill -KILL -x git; pkill -f /tmp/slow-editor || true; wait_for 10 eval '! pgrep -x git' || fail "git still runs"
[ -e "$LOCK" ] || fail "the killed git left no lock: the case shows nothing"
as_pi "touch klipper/.git/shallow.lock moonraker/.git/index.lock"  # a fetch's, and one in the other clone, which does not move
asked="$(asked_git)"
run_install
settle
[ "$rc" -eq 0 ] && at_pin && ok "a killed git's lock: the install went on to $KLIPPER_REF: exit 0" || fail "a killed git's lock: exit $rc"
said "removed .*$LOCK" && said "removed .*klipper/.git/shallow.lock" && said "removed .*moonraker/.git/index.lock" && ok "it says which files it removed" || fail "the removal is not said"
[ -z "$(find "$H/klipper/.git" "$H/moonraker/.git" -name '*.lock')" ] && ok "no lock left in either clone" || { fail "a lock is left"; find "$H/klipper/.git" "$H/moonraker/.git" -name '*.lock' -print -delete; }
echo "-- 8a3. the same while a git is at work there"
old_clone; git_holds
run_install CARD_CATALOG_TEST_GIT_WAIT=3
said_fail && said "another git is still at work" && ! at_pin && ok "past the limit: exit 1, says so, the tree did not move" || fail "past the limit: exit $rc"
[ -e "$LOCK" ] && pgrep -x git > /dev/null && ok "the running git still has its lock" || fail "the lock of a running git is gone"
asked="$(asked_git)"
as_pi "magic-slot/release/firmware/install.sh" > /tmp/git-run 2>&1 && rc=0 || rc=$?
out="$(cat /tmp/git-run)"; echo "$out" | sed 's/^/    | /'
settle
[ "$rc" -eq 0 ] && said 'waiting for another git' && ! said 'removed .*\.lock' && at_pin && ok "within the limit: the install waited, then went on: exit 0" || fail "with git at work: exit $rc"
[ -e /tmp/lock-kept ] && ok "the lock was there until that git gave it up" || fail "the lock was gone before that git ended, or the install never said that it waits"
touch /tmp/let-go
wait_for 30 eval '! pgrep -x git' || fail "git still runs"
if [ "$rc" -ne 0 ]; then run_install; fi  # the parts below start from a whole install
echo "-- 8b. a program the install calls fails"
run_install PIP_PROGRESS_BAR=no-such-bar  # pip refuses its configuration and ends with 3, the install's own "NOT DONE"
said_fail && said 'a step stopped with status 3' && ok "pip ending with 3: exit 1 and a FAIL line" || fail "pip ending with 3: exit $rc"
mkdir -p "$H/fake"; printf '#!/bin/sh\necho "fatal: made to fail" >&2; exit 2\n' > "$H/fake/git"; chmod 755 "$H/fake" "$H/fake/git"
run_install "PATH=$H/fake:\$PATH"
said_fail && said 'a step stopped with status 2' && ok "git ending with 2: exit 1 and a FAIL line" || fail "git ending with 2: exit $rc"
rm -rf "$H/fake"
dpkg --purge --force-depends libopenjp2-7 > /dev/null 2>&1; echo 'not { a configuration' > /etc/apt/apt.conf.d/99-ci-broken
run_install
said_fail && said 'a step stopped with status 100' && ok "apt-get ending with 100: exit 1 and a FAIL line" || fail "apt-get ending with 100: exit $rc"
rm -f /etc/apt/apt.conf.d/99-ci-broken
run_install
[ "$rc" -eq 0 ] && said 'installing libopenjp2-7' && ok "put right and run again: exit 0" || fail "after apt was put right: exit $rc"
echo "-- 8b2. another Debian generation"
cp /etc/os-release /root/os-release.orig; sed -i 's/^VERSION_CODENAME=.*/VERSION_CODENAME=forky/' "$(readlink -f /etc/os-release)"
run_install
said_fail && said 'made for Raspberry Pi OS Lite (64-bit) on Debian 13 trixie; this is forky, arm64. Nothing was changed' && ok "refused before anything is done: exit 1, says what to write" || fail "another Debian: exit $rc"
cat /root/os-release.orig > "$(readlink -f /etc/os-release)"
echo "-- 8c. pypi.org cannot be reached"
cp /etc/hosts /root/hosts.orig; echo '127.0.0.1 pypi.org' >> /etc/hosts
run_install
[ "$rc" -eq 0 ] && said 'WARNING: pypi.org cannot be reached' && ok "everything in place: exit 0" || fail "no pypi.org, everything in place: exit $rc"
mv "$H/moonraker-env" /root/moonraker-env.kept
run_install
[ "$rc" -eq 2 ] && said 'the Python packages of Klipper and Moonraker are not all installed yet. Nothing was changed' && ok "clones there, a Python environment missing: exit 2, nothing changed" || fail "no pypi.org, no environment: exit $rc"
[ ! -e "$H/moonraker-env" ] && ok "no environment begun" || fail "a half environment was made"
rm -rf "$H/moonraker-env"; mv /root/moonraker-env.kept "$H/moonraker-env"; cat /root/hosts.orig > /etc/hosts
run_install
[ "$rc" -eq 0 ] && ok "with everything put back: exit 0" || fail "with everything put back: exit $rc"

rm -f /etc/systemd/system/klipper.service.d/ci-simulated-board.conf
[ "$bad" -eq 0 ] && echo "PASS: install.sh on $(. /etc/os-release; echo "$PRETTY_NAME") $(uname -m)$( [ ! -f /etc/rpi-issue ] || echo ", $(head -1 /etc/rpi-issue)")" || echo "FAILED"
exit "$bad"
