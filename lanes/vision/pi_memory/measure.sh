#!/usr/bin/env bash
# Runs as root inside run.sh's container. PSS counts memory that several processes share once.
set -euo pipefail
H=/home/pi; R=$H/magic-slot; HERE=$R/lanes/vision/pi_memory; W=$H/bench
# What is free with the disk cache emptied first: builds and installs leave gigabytes there, and a reading taken over them drifts.
avail() { sync; echo 3 > /proc/sys/vm/drop_caches; sleep 2; awk '/^MemAvailable/ {print int($2/1024)}' /proc/meminfo; }
# "own" can only go to swap; "from files" is program code and the like, which Linux counts as available because it can read it again.
pss() {
  for p in "$@"; do cat "/proc/$p/smaps_rollup" 2> /dev/null || true; done |
    awk -v n=$# '/^Pss:/ {t+=$2} /^Pss_File:/ {f+=$2} END {printf "%d MB in %d processes (%d own, %d from files)\n", t/1024, n, (t-f)/1024, f/1024}'
}
unit() { local g; g="$(systemctl show -p ControlGroup --value "$1")"; pss $(cat "/sys/fs/cgroup$g/cgroup.procs"); }   # unquoted: one word each
screen_pids() { pgrep -u pi -f 'cage|chromium|screen\.py'; }
state() { curl -s -m 10 http://localhost/api/v1/status | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d.get("state"), d.get("card_data"))' 2> /dev/null || echo none; }
wait_state() { for _ in $(seq "$1"); do case "$(state)" in $2*) return 0;; esac; sleep 1; done; echo "(state after $1 s: $(state))"; }
wait_log() { for _ in $(seq 120); do journalctl -t card-catalog-screen --no-pager | grep -q "shows http://localhost" && return 0; sleep 1; done; echo "(the app was not shown)"; }

echo "== the simulated controller"
DEBIAN_FRONTEND=noninteractive apt-get install -y -q --no-install-recommends gcc-arm-none-eabi libnewlib-arm-none-eabi binutils-arm-none-eabi make wlr-randr > /dev/null
cp -R $H/klipper /tmp/kb; cp $R/release/firmware/skr-mini-e3-v3.config /tmp/kb/.config
{ make -C /tmp/kb olddefconfig && make -C /tmp/kb -j4; } > /tmp/kb.log 2>&1 || { tail -30 /tmp/kb.log; exit 1; }
cp /tmp/kb/out/klipper.dict /tmp/board.dict; chmod 644 /tmp/board.dict
line="$(sed -n 's/^ExecStart=//p' /etc/systemd/system/klipper.service)"
mkdir -p /etc/systemd/system/{klipper,card-catalog,card-catalog-screen}.service.d
printf '[Service]\nExecStart=\nExecStart=%s -o /dev/null -d /tmp/board.dict\n' "$line" > /etc/systemd/system/klipper.service.d/sim.conf
F=/var/lib/screen-test; mkdir -p $F/class/drm/card1-DSI-1 $F/class/backlight/panel
echo connected > $F/class/drm/card1-DSI-1/status; echo 200 | tee $F/class/backlight/panel/max_brightness > $F/class/backlight/panel/brightness
printf '#!/bin/sh\nwlr-randr --output HEADLESS-1 --custom-mode 720x1280\nexec "$@"\n' > $F/panel.sh; chmod 755 $F/panel.sh; chown -R pi $F
cat > /etc/systemd/system/card-catalog-screen.service.d/no-panel.conf <<EOF
[Service]
Environment=CARD_CATALOG_SYS=$F WLR_BACKENDS=headless WLR_RENDERER=pixman WLR_LIBINPUT_NO_DEVICES=1
ExecStart=
ExecStart=/usr/bin/cage -d -s -- $F/panel.sh /usr/bin/python3 $H/card-catalog-screen/screen.py
EOF
sudo -u pi touch $H/card-catalog/motors-checked
systemctl daemon-reload

echo "== the pictures"
sudo -u pi mkdir -p $W
sudo -u pi python3 $HERE/bench.py pictures $W

systemctl stop card-catalog-screen card-catalog moonraker klipper; sleep 5
start="$(avail)"; echo "RESULT nothing of the machine running: $start MB available"
systemctl start klipper; systemctl start moonraker; sleep 25
echo "RESULT Klipper: $(unit klipper)"
echo "RESULT Moonraker: $(unit moonraker)"
echo "Klipper says: $(curl -s http://localhost:7125/printer/info | head -c 300)"
for hw in twin pi; do
  systemctl stop card-catalog-screen card-catalog; journalctl --rotate > /dev/null 2>&1; journalctl --vacuum-time=1s > /dev/null 2>&1
  printf '[Service]\nEnvironment=MAGIC_SLOT_HARDWARE=%s GPIOZERO_PIN_FACTORY=mock\n' "$hw" > /etc/systemd/system/card-catalog.service.d/hw.conf
  systemctl daemon-reload; systemctl start card-catalog; wait_state 120 idle
  echo "RESULT service, --hardware $hw: $(unit card-catalog); state $(state)"
  systemctl start card-catalog-screen; wait_log; sleep 60
  echo "RESULT screen, $hw: $(pss $(screen_pids))"
  echo "RESULT all of it at rest, $hw: $((start - $(avail))) MB less available than with nothing running"
  before="$(avail)"
  sudo -u pi python3 $HERE/bench.py watch /tmp/low.txt & w=$!
  (cd $W && sudo -u pi python3 $HERE/bench.py identify $H/card-catalog/index/index.npz)
  pkill -f 'bench.py watch' || true; wait $w || true
  echo "RESULT while B-001's ident.py runs, $hw: at most $((before - $(cat /tmp/low.txt))) MB more; $((start - $(cat /tmp/low.txt))) MB in all"
done
systemctl stop card-catalog-screen card-catalog moonraker klipper; sleep 5
end="$(avail)"; echo "RESULT everything stopped again: $end MB available, $((start - end)) MB less than at the start (the drift in the figures above)"
