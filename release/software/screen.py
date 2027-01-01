#!/usr/bin/env python3
"""The app on the machine's own screen (T-0521, ADR-0025). card-catalog-screen.service runs this inside `cage`.

    screen.py --connected   exit 0 when a panel is on the Pi's DISPLAY socket, 1 when none is (it looks for up to 10 s)
    screen.py               opens the browser full screen, shows screen.html until the service answers, then the app's machine page,
                            and switches the panel's backlight with the page

The page goes black by itself after the time set in the app (`darkens()` in app.js) and then calls `machineBacklight("off")`.
That function exists only in this browser: it is a DevTools binding, and DevTools is reached through a pipe that the browser inherits
(`--remote-debugging-pipe`), never through a port. So nothing is opened to the network, nor to other programs on the Pi.

Only Python's standard library. For the tests: CARD_CATALOG_SYS stands in for /sys, CARD_CATALOG_URL for the service's address,
CARD_CATALOG_BROWSER for the browser and flags added to it.
"""
import fcntl
import json
import math
import os
import select
import shlex
import signal
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SYS = Path(os.environ.get("CARD_CATALOG_SYS", "/sys"))
URL = os.environ.get("CARD_CATALOG_URL", "http://localhost")
APP = URL + "/?screen=machine"
CHECKED = Path.home() / "card-catalog" / "motors-checked"      # card-catalog.service waits for it (T-0448)
SCALE = 2                       # 720 × 1280 pixels shown as 360 × 640, a phone's layout (wireframes, "Panel")
PANEL_WAIT_S = 10               # the panel's driver may come up after this unit [assumed: how late the driver is; settled by the first build]
ASK_S = 1                       # between two questions whether the service answers
# The machine needs no internet and its browser asks nobody for anything (T-0575). By itself Debian's Chromium asks Google for up to six things at
# a start, --disable-background-networking or not, and what it asks differs between builds. So no list of things to switch off, but one rule: every
# name other than the service's own is unknown to the browser, which then asks nobody where it is.
NAMES = f"MAP * ~NOTFOUND, EXCLUDE {urllib.parse.urlsplit(URL).hostname}"
BINDING = "machineBacklight"    # the name app.js calls


def say(text):
    print(f"screen: {text}", flush=True)


def connected():
    """Whether a panel is on the DISPLAY (DSI) socket. An HDMI monitor is not the machine's screen."""
    for f in SYS.glob("class/drm/card*-DSI-*/status"):
        try:
            if f.read_text().strip() == "connected":
                return True
        except OSError:
            pass
    return False


def backlight(on):
    """Full or off. Off is brightness 0, not a blanked output: the picture, and with it the touch, stay as they are."""
    for d in SYS.glob("class/backlight/*"):
        try:
            level = (d / "max_brightness").read_text().strip() if on else "0"
            (d / "brightness").write_text(level)
        except OSError as why:
            say(f"the backlight {d.name} cannot be switched: {why}")


def service_answers():
    try:
        with urllib.request.urlopen(URL + "/api/v1/status", timeout=2) as r:
            return r.status == 200
    except (OSError, ValueError):
        return False


def start_page():
    return (HERE / "screen.html").as_uri() + ("" if CHECKED.exists() else "#setup")


class Browser:
    """The browser, and DevTools' messages to and from it: JSON, each ended by a zero byte, on its file descriptors 3 and 4."""

    def __init__(self, page):
        high = []
        for fd in (*os.pipe(), *os.pipe()):                      # out of the way of 3 and 4, which the browser needs
            high.append(fcntl.fcntl(fd, fcntl.F_DUPFD_CLOEXEC, 10))
            os.close(fd)
        its_in, self.out, self.inp, its_out = high
        os.dup2(its_in, 3)
        os.dup2(its_out, 4)
        profile = Path(os.environ["RUNTIME_DIRECTORY"]) / "profile"
        # The browser's zoom, as Ctrl and + set it, in its own unit. Not --force-device-scale-factor: on Wayland that leaves the
        # picture in a quarter of the panel (seen in Chromium's own window, finding T-0521).
        settings = profile / "Default" / "Preferences"
        settings.parent.mkdir(parents=True, exist_ok=True)
        settings.write_text(json.dumps({"partition": {"default_zoom_level": {"x": math.log(SCALE, 1.2)}}}))
        self.process = subprocess.Popen(
            [*shlex.split(os.environ.get("CARD_CATALOG_BROWSER", "/usr/bin/chromium")), "--remote-debugging-pipe",
             f"--user-data-dir={profile}", "--kiosk", "--ozone-platform=wayland",
             "--no-first-run", "--noerrdialogs", "--disable-infobars", "--disable-pinch", "--overscroll-history-navigation=0",
             "--disable-features=Translate", f"--host-resolver-rules={NAMES}", "--disable-sync",
             "--disable-component-update", "--disable-background-networking",
             "--password-store=basic", f"--disk-cache-size={20 << 20}", page], pass_fds=(3, 4))
        for fd in (3, 4, its_in, its_out):
            os.close(fd)
        self.left, self.n = b"", 0

    def send(self, method, session=None, **params):
        self.n += 1
        message = {"id": self.n, "method": method, "params": params, **({"sessionId": session} if session else {})}
        os.write(self.out, json.dumps(message).encode() + b"\0")
        return self.n

    def messages(self, wait):
        """What came within `wait` seconds; None when the browser is gone."""
        if not select.select([self.inp], [], [], wait)[0]:
            return []
        got = os.read(self.inp, 1 << 16)
        if not got:
            return None
        *whole, self.left = (self.left + got).split(b"\0")
        return [json.loads(m) for m in whole]


def run():
    backlight(True)
    browser = Browser(start_page())
    browser.send("Target.setAutoAttach", autoAttach=True, waitForDebuggerOnStart=True, flatten=True)
    session = None              # the one page's
    app = False                 # whether it shows the app
    opening = sized = None      # the ids of the questions whose answers matter
    asked = 0.0
    while True:
        got = browser.messages(ASK_S)
        if got is None:
            say(f"the browser ended, status {browser.process.wait()}")
            return 1
        for m in got:
            method, p = m.get("method"), m.get("params", {})
            if method == "Target.attachedToTarget":
                its = p["sessionId"]
                if p["targetInfo"]["type"] == "page" and session is None:
                    session = its
                    browser.send("Page.enable", its)
                    browser.send("Inspector.enable", its)
                    browser.send("Runtime.enable", its)
                    browser.send("Runtime.addBinding", its, name=BINDING)
                browser.send("Runtime.runIfWaitingForDebugger", its)
            elif m.get("sessionId") != session or session is None:
                continue
            elif method == "Runtime.bindingCalled" and p["name"] == BINDING:
                on = p["payload"] != "off"
                backlight(on)
                say(f"backlight {'on' if on else 'off'}")
            elif method == "Page.loadEventFired":
                sized = browser.send("Runtime.evaluate", session, returnByValue=True, expression=(
                    "`${location.href} at ${innerWidth} x ${innerHeight}, scale ${devicePixelRatio}`"))
            elif method == "Inspector.targetCrashed":            # memory ran out, most likely: the page is opened again
                say("the page crashed")
                backlight(True)
                app = False
                browser.send("Page.navigate", session, url=start_page())
            elif m.get("id") == sized and sized:
                say("shows " + str(m.get("result", {}).get("result", {}).get("value")))
            elif m.get("id") == opening and opening and (m.get("error") or m.get("result", {}).get("errorText")):
                say("the app did not open")                      # the service went away in between
                app = False
                browser.send("Page.navigate", session, url=start_page())
        if session and not app and time.monotonic() - asked >= ASK_S:
            if service_answers():
                app = True
                opening = browser.send("Page.navigate", session, url=APP)
            asked = time.monotonic()


def main():
    if sys.argv[1:] == ["--connected"]:
        until = time.monotonic() + PANEL_WAIT_S
        while not connected():
            if time.monotonic() >= until:
                say("no panel on the DISPLAY socket, so there is nothing to show the app on")
                return 1
            time.sleep(0.5)
        return 0
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    try:
        return run()
    except BrokenPipeError:
        say("the browser is gone")
        return 1
    finally:
        backlight(True)         # never a dark panel with nothing behind it that could wake it


if __name__ == "__main__":
    sys.exit(main())
