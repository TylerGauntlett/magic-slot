# `release/software/` — how the Card Catalog service reaches the Pi

The service is the program that drives the machine, keeps the catalog and answers the app. It goes on the Pi after the
firmware half (`release/firmware/README.md` step 4), from the same copy of this repository, as the same user:

```
~/magic-slot/release/software/install.sh
```

The service's first command is `HOME`, so on a new machine it waits until a person has checked every switch and motor with
`release/firmware/check-motors.py` (setup guide, steps 4.7 to 4.12): until `~/card-catalog/motors-checked` is there, its unit does
not start, and the script's last line says so. After that the script starts the service, and it starts with the Pi. On Raspberry Pi OS it switches on the header's I2C bus, which
the vacuum sensor is on; if it then says that `/dev/i2c-1` is not there yet, restart the Pi. To watch the program without a machine:
`python3 ~/card-catalog-service/software/service/serve.py --hardware twin`, then `http://<host name>.local:8080/api/v1/status`.

| What | Where | From |
| --- | --- | --- |
| The libraries it uses | the system's own | Debian's packages, and Raspberry Pi's own for the camera and the pins (`python3-picamera2`, `python3-lgpio`), by `apt`; nothing by `pip` |
| The program | `~/card-catalog-service/` | this repository: a copy, so updating or deleting the repository's folder does not touch a running service |
| The service `card-catalog` | `/etc/systemd/system/card-catalog.service` | `card-catalog.service` here, with the user's name filled in |

| The machine's own screen, `card-catalog-screen` | `/etc/systemd/system/card-catalog-screen.service`, `~/card-catalog-screen/` | `card-catalog-screen.service`, `screen.py` and `screen.html` here; `chromium` and `cage` (which shows one program full screen on a system without a desktop) by `apt` |

The catalog itself (`~/card-catalog/catalog.db`) is never touched by the script. It downloads neither the card data nor the
guide pages: the firmware install put them in `~/card-catalog/` (ICD-06 section 5), and the script says so if the
card data is not there.

Running it again is harmless: what is in place is left, and the service restarts only if its program or unit changed.
A card on its way at that moment is finished from the service's journal after the restart. Changes made by hand to the
program or the unit are overwritten; to keep one, use `sudo systemctl edit card-catalog`, which the script leaves alone.

It ends with 0 when all is in place and with 1 and a `FAIL:` line otherwise. Without a network it fails only if a package
is missing.

## The address

`http://<host name>.local`, or the Pi's number (`http://192.168.…`), with no port. The host name is the one set in
Raspberry Pi Imager. The service answers only to the Pi's own host name, with or without a number that the network added to it
(`card-catalog-2`), and to numbers such as `192.168.…` (ICD-04 section 1); after changing the host name, restart the Pi.

**Two machines with one host name on the same network:** the network adds a number to the name of the second one,
and it answers there: `http://card-catalog-2.local`. (A network sometimes does this to a single machine too.) Which of the two gets the
number can change when they are restarted, and the app does not say which machine it shows, so give one a name of its own:
`sudo hostnamectl set-hostname card-catalog-b`, then restart the Pi.

## If it does not answer

- `systemctl status card-catalog` says whether it runs, and `journalctl -u card-catalog` what it said. A line with `condition` means
  that the motors have not been checked, or are being checked again.
- It waits up to two minutes at power-on for Moonraker, and the app shows "Starting up". After that it says that the machine does not
  answer.
- It is started again 10 s after a failure, at most five times in half an hour. After that it stays off until the Pi is restarted, or
  `sudo systemctl reset-failed card-catalog && sudo systemctl start card-catalog`.

## The machine's own screen

`card-catalog-screen` starts after the service and shows the app's machine page on the panel on the Pi's `DISPLAY` socket: first a page
of its own ("Starting up", or "Not set up yet" until the motors are checked), then the app as soon as the service answers. It switches
the panel's light off when the page goes dark, and on again with it. The page tells it so through a pipe between the browser and
`screen.py`: no port is opened, not even inside the Pi.

- **No panel on that socket:** the unit is skipped, and the service does not notice. A monitor on HDMI is not taken for the machine's screen. After connecting a
  panel, restart the Pi.
- **It stays dark or stopped:** `journalctl -t card-catalog-screen` prints what it said (`journalctl -u` finds only the starts and stops). A browser that ends
  is started again after 5 s, at most five times in ten minutes; then it stays off until the Pi is restarted.
- **Without it:** `sudo systemctl disable --now card-catalog-screen`; running the install again switches it back on.

## Files

| File | What |
| --- | --- |
| `install.sh` | The install |
| `card-catalog.service` | The systemd unit it fills in |
| `card-catalog-screen.service`, `screen.py`, `screen.html` | The app on the machine's own screen |
| `test-install.sh` | CI's check of all of it (workflow `service install`), on arm64 Debian 13 and on the files of the pinned Raspberry Pi OS Lite image |
