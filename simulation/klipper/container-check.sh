#!/usr/bin/env bash
# CI only (needs Docker): run Klipper + Moonraker + a simulated ATmega644p in the virtual-klipper-printer
# container, load the sample machine config, and drive it through Moonraker's HTTP API in real time.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
IMAGE="${VKP_IMAGE:-ghcr.io/mainsail-crew/virtual-klipper-printer:latest}"
API=http://localhost:7125
DATA="$(mktemp -d)"   # becomes the container's printer_data; the container takes ownership of it
MSG="$(mktemp)"

state() {
  curl -s --max-time 5 "$API/printer/info" > "$MSG" || true
  python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["result"]["state"])' "$MSG" 2>/dev/null || echo unreachable
}
wait_for() {  # wait_for <state> <tries, about 2 s each>
  for _ in $(seq "$2"); do s="$(state)"; [ "$s" = "$1" ] && return 0; sleep 2; done
  echo "FAIL: wanted state '$1', got '$s'"; cat "$MSG"; echo
  docker exec printer sh -c 'tail -40 /home/printer/printer_data/logs/klippy.log' || true
  return 1
}
gcode() {
  out="$(curl -s --max-time 120 -X POST "$API/printer/gcode/script" --data-urlencode "script=$1")"
  echo "  $1 -> $out"
  case "$out" in *'"result"'*) return 0;; *) return 1;; esac
}

docker pull -q "$IMAGE"
echo "image: $(docker image inspect --format '{{index .RepoDigests 0}}' "$IMAGE")"
docker run -d --name printer -p 7125:7125 -v "$DATA:/home/printer/printer_data" \
  --tmpfs /tmp:exec --tmpfs /home/printer/printer_data/comms "$IMAGE" > /dev/null
trap 'docker rm -f printer > /dev/null 2>&1 || true' EXIT

# First start copies the image's own example config; wait until Moonraker answers, then swap in ours.
for _ in $(seq 60); do [ "$(state)" != unreachable ] && break; sleep 1; done
echo "state with the image's example config: $(state)"
docker exec -u root printer sh -c 'rm -rf /home/printer/printer_data/config/addons'
for f in machine.cfg mcu-simulavr.cfg; do docker cp -q "$HERE/config/$f" printer:/home/printer/printer_data/config/$f; done
docker cp -q "$HERE/config/printer-container.cfg" printer:/home/printer/printer_data/config/printer.cfg
docker exec -u root printer chown -R printer: /home/printer/printer_data/config
docker restart printer > /dev/null   # a clean start of Klipper, Moonraker and the simulated controller
wait_for ready 40
echo "ok: sample config loaded; Klipper reports ready"

# The simulated controller has nothing wired to its inputs, so homing cannot finish. Set the position by hand.
gcode "SET_KINEMATIC_POSITION X=0 Y=0 Z=20"
gcode "G1 X50 Y20 Z30 F6000"
gcode "SET_PIN PIN=pump VALUE=1"
gcode "SET_PIN PIN=valve VALUE=1"
gcode "M400"
q="$(curl -s "$API/printer/objects/query?toolhead=position&output_pin%20pump=value&output_pin%20valve=value&probe=last_query")"
echo "  status: $q"
python3 - "$q" <<'PY'
import json, sys
s = json.loads(sys.argv[1])["result"]["status"]
pos = s["toolhead"]["position"][:3]
assert [round(v, 3) for v in pos] == [50.0, 20.0, 30.0], pos
assert s["output_pin pump"]["value"] == 1.0 and s["output_pin valve"]["value"] == 1.0, s
print("ok: moved to", pos, "with pump and valve on")
PY
echo "homing against inputs that never change (expected to be refused or to fail):"
gcode "G28 X" && { echo "FAIL: homing X succeeded with no switch modelled"; exit 1; } || echo "  as expected"
[ "$(state)" = ready ] || echo "note: state after failed homing is $(state)"
