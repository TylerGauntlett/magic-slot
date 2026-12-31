#!/usr/bin/env bash
# What the machine's programs take of the Pi's memory, all at once (T-0544). Needs an arm64 Linux with Docker, best a GitHub runner
# (ubuntu-24.04-arm): `bash lanes/vision/pi_memory/run.sh` from the repository's folder, about 10 min. No workflow starts it; the run
# whose figures finding T-0544 uses is named there.
# It puts both install scripts on a clean Debian 13, as fw-pi-install and service-install do, and starts Klipper (its controller simulated),
# Moonraker, the service with the real index, and the screen's browser, drawing into memory. measure.sh then reads them.
# Not a Raspberry Pi: no camera, no panel, no graphics driver, another kernel. The system's own share cannot be read here.
set -euo pipefail
docker build -t pi-memory - <<'EOF'
FROM debian:trixie@sha256:db311a288aef4e4e0a3c2c1de9a948150774c7a16ac449fc117c899faff8902c
RUN apt-get update -q && DEBIAN_FRONTEND=noninteractive apt-get install -y -q --no-install-recommends \
      systemd systemd-sysv dbus sudo ca-certificates curl iproute2 procps \
    && useradd -m -s /bin/bash -G sudo pi && echo 'pi ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/pi
STOPSIGNAL SIGRTMIN+3
CMD ["/lib/systemd/systemd"]
EOF
docker rm -f pi > /dev/null 2>&1 || true
docker run -d --name pi --hostname card-catalog --privileged --cgroupns=host -v /sys/fs/cgroup:/sys/fs/cgroup:rw \
  --tmpfs /run --tmpfs /run/lock pi-memory
for _ in $(seq 60); do case "$(docker exec pi systemctl is-system-running 2> /dev/null || true)" in running|degraded) break;; esac; sleep 1; done
docker cp "$PWD" pi:/home/pi/magic-slot
docker exec pi chown -R pi:pi /home/pi/magic-slot
for part in firmware software; do
  docker exec -u pi -w /home/pi -e HOME=/home/pi pi "magic-slot/release/$part/install.sh" > "/tmp/install-$part.log" 2>&1 ||
    { tail -40 "/tmp/install-$part.log"; exit 1; }
done
docker exec pi bash /home/pi/magic-slot/lanes/vision/pi_memory/measure.sh
