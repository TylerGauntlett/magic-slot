#!/usr/bin/env python3
"""See every switch read and every motor turn the right way, before the machine's first HOME (T-0448; setup guide, chapter 4).

    release/firmware/check-motors.py switches    each home switch and the wall-end switch, pressed and let go by hand
    release/firmware/check-motors.py track       one small, slow move of the cart
    release/firmware/check-motors.py reach       the same for the pick head
    release/firmware/check-motors.py lift        the same for the lift
    release/firmware/check-motors.py start       once all four have passed: write that down, and start the service

Run on the Pi, as the user who ran install.sh (not root), in this order. HOME drives each axis toward its switch at up to
40 mm/s and trusts both the direction and the switch; nothing in the machine can tell a motor that turns the wrong way. So
the service does not start (release/software/card-catalog.service, ConditionPathExists) until `start` has written
~/card-catalog/motors-checked, and `start` writes it only when the four parts have passed. Running a part again, after
wiring was changed for example, takes that file away and stops the service first.

Every part first sees that the firmware runs. After the 24 V plug was out it does not, and does not come back by itself: the
control board has no other supply, and Klipper stays stopped. So this starts Klipper again (T-0480).

A motor that turns the wrong way is put right here: the reversed direction pin goes into a small file beside printer.cfg,
card-catalog-direction-<axis>.cfg, which printer.cfg loads last and install.sh never touches.

Exit status: 0 the part passed; 1 it did not, and the last lines say what to do. Standard library only.
"""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = os.environ.get("CARD_CATALOG_MOONRAKER", "http://127.0.0.1:7125")
CONFIG = Path.home() / "printer_data" / "config"
DATA = Path.home() / "card-catalog"
PASSED = DATA / "motors-check"          # one empty file for each part that has passed
CHECKED = DATA / "motors-checked"       # what card-catalog.service waits for
UNIT = Path("/etc/systemd/system/card-catalog.service")
WAIT_S = 180                            # for a person to press or let go of a switch
POLL_S = 0.2
START_S = 120                           # one start of Klipper, which looks for its board for 90 s (ICD-03 section 3 c)
STILL_SHUT_DOWN = "config as it is shutdown"        # Klipper's words for a board that kept its power and has to be reset

# What comes before each part: the "Way round" lines of steps 4.8 to 4.12 of the setup guide, letter for letter (lanes/docs/
# test_check_guides.py). They say when the lift tower's lid is on: without it the lift's home lever catches as the mast slides
# in or out (ICD-01 section 5, "The lift's stop in the tower").
BEFORE = {
    "switches": "Keep the lift tower's lid on. Take it off for the fourth switch only, the lift's, once the mast is back in the tower.",
    "track": "First put the lift tower's lid back on. With the lift as step 4.8 left it, slide the mast behind the middle of the first bins. "
             "If the lid does not lie flat, the lift stands too high: lower it until the lid does.",
    "reach": "First slide the pick head about 20 mm away from you along its beam. The mast stays where step 4.9 left it.",
    "lift": "First, with the lift tower's lid on, slide the mast into the tower until its switch clicks. Now take the lid off, and turn the "
            "coupler two full turns, so that the lift goes down.",
    "start": "First put the lift tower's lid and both back covers on again, and push the three trays in. Leave the mast and the lift where they are.",
}
PLUG_BACK = ("Plug the 24 V in again, and type the command again: it finds the firmware stopped and starts it by itself, "
             "which takes up to two minutes.")

# name: (what it is, Klipper's name for it, how to press it, how to let go of it, its label and its socket on the control board)
SWITCHES = {
    "track": ("the track's home switch", "stepper_x", "Slide the mast gently into the lift tower until this line changes",
              "Slide the mast out of the lift tower, behind the first bins", "W10 XSTOP", "X-STOP"),
    "reach": ("the reach's home switch", "stepper_y", "Slide the pick head along the beam toward you until this line changes",
              "Slide the pick head about 20 mm away from you again", "W11 YSTOP", "Y-STOP"),
    "wall end": ("the wall-end switch", None, "On the cart's end cap side, press the switch's lever with a fingertip",
                 "Let go of the lever", "W14 PROBE-END", "Z-probe"),
    "lift": ("the lift's home switch", "stepper_z", "Slide the mast into the lift tower again, with the tower's lid on. Now take the lid off. Turn the lift's coupler slowly so "
             "that the lift rises, and stop as soon as this line changes", "Turn the coupler slowly back, and stop as soon as this line changes", "W12 ZSTOP", "Z-STOP"),
}
# part: (axis, what moves, the right way, the wrong way, the motor's label and socket, where to put it before)
MOTORS = {
    "track": ("X", "the cart with the mast", "toward the end cap, away from the lift tower", "toward the lift tower", "W03 XM", "XM",
              "behind the middle of the first bins"),
    "reach": ("Y", "the pick head", "away from you, toward the front of the machine", "toward you", "W05 YM", "YM",
              "about 20 mm forward of its rear end"),
    "lift": ("Z", "the lift", "down", "up", "W04 ZAM", "ZM", "two turns of the coupler below its switch, in the lift tower"),
}
PARTS = ("switches", *MOTORS)


class Stop(Exception):
    """The part has not passed; the text says what to do."""


class Refused(Stop):
    """Moonraker answered, and the answer is no; while Klipper is not there it refuses everything."""


def say(text=""):
    print(text, flush=True)


def call(path, data=None, timeout=60):
    """One request to Moonraker: GET, or POST when `data` is given. Its `result`."""
    body = None if data is None else urllib.parse.urlencode(data).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(API + path, data=body), timeout=timeout) as answer:
            return json.load(answer)["result"]
    except urllib.error.HTTPError as err:
        text = err.read().decode(errors="replace")
        try:
            text = json.loads(text)["error"]["message"]
        except (ValueError, KeyError, TypeError):
            pass
        raise Refused(f"The firmware refused: {text.strip()}") from None
    except (OSError, ValueError, KeyError) as err:
        raise Stop(f"The firmware does not answer ({err}). Do step 4.2 of the setup guide, then this step again.") from None


def status(name, field):
    return call("/printer/objects/query?" + urllib.parse.quote(name))["status"].get(name, {}).get(field)


def state():
    """(Klipper's state, its own words for it), read together; the state is None while Moonraker has no Klipper to ask."""
    try:
        info = call("/printer/info", timeout=10)
    except Refused as why:
        return None, str(why)
    return info.get("state"), info.get("state_message", "").strip()


def first(words):
    """The line that says why. The rest names Klipper's own commands, which nobody types here; step 4.2 prints it whole."""
    return words.partition("\n")[0]


def ready():
    """Return once the firmware runs. A stopped one, as after the 24 V plug was out, is started again, once."""
    now, words = state()
    if now == "ready":
        return
    if CHECKED.exists():                                 # only at `start`: a service that may drive the machine waits for this firmware
        raise Stop(f"The firmware is not ready: {first(words)}\nDo step 4.2 of the setup guide, then this step again.")
    if now == "startup":
        say("The firmware is starting. This takes up to two minutes.")
    else:
        say(f"The firmware has stopped, as it does when the 24 V plug was out. It says: {first(words)}\nStarting it again. This takes up to two minutes.")
        if not service("restart", unit="klipper"):
            raise Stop("The firmware could not be started again. What systemctl said is above. Do step 3.5 of the setup guide, then this step again.")
    reset, end = False, time.monotonic() + START_S
    while time.monotonic() < end:                        # to the end: an old state can still be read for a moment after a restart
        time.sleep(1)
        try:
            now, words = state()
            if now == "ready":
                say("The firmware runs.")
                return
            if STILL_SHUT_DOWN in words and not reset:
                reset = True
                call("/printer/firmware_restart", {})
        except Stop:                                     # restarting
            pass
    raise Stop(f"The firmware does not come back. It says: {first(words)}\nLook whether the 24 V plug is in, and type the command again. If that does "
               "not help, do step 4.2 of the setup guide, then this step again.")


def pressed():
    """{switch: is it pressed}, as the firmware reads it now."""
    ends = call("/printer/query_endstops/status")
    out = {name: ends[row[1]] == "TRIGGERED" for name, row in SWITCHES.items() if row[1]}
    out["wall end"] = status("gcode_button wall_end", "state") == "PRESSED"
    return out


def wait_for(name, want, seen):
    """Until switch `name` reads `want`. Any other switch that changes meanwhile is told, and kept in `seen`."""
    last, end = pressed(), time.monotonic() + WAIT_S
    while last[name] != want:
        if time.monotonic() > end:
            return False
        time.sleep(POLL_S)
        now = pressed()
        for other in now:
            if other != name and now[other] != last[other]:
                seen.add(other)
                say(f"    ({SWITCHES[other][0]} reads {'pressed' if now[other] else 'let go'})")
        last = now
    return True


def no_change(name, seen):
    what, _, _, _, label, socket = SWITCHES[name]
    text = f"{what[0].upper()}{what[1:]} did not change in {WAIT_S // 60} minutes. "
    if seen:
        text += (f"Meanwhile this changed: {', '.join(SWITCHES[s][0] for s in sorted(seen))}. If you did not touch that one, two plugs are "
                 "swapped on the control board. ")
    return text + (f"Pull the 24 V plug, and look at the wires labelled {label}: at the control board's socket {socket}, at every "
                   f"connector on their way, and at the switch. {PLUG_BACK}")


def switches():
    say(BEFORE["switches"])
    call("/printer/gcode/script", {"script": "M84"})     # so that the axes slide by hand, also after an earlier move
    for name, (what, _, press, release, _, _) in SWITCHES.items():
        say(f"\n{what[0].upper()}{what[1:]}")
        seen = set()
        if pressed()[name]:
            say(f"  It reads pressed now. {release}.")
            if not wait_for(name, False, seen):
                raise Stop("A wire that is broken or not plugged in reads pressed all the time. " + no_change(name, seen))
        for text, want, word in ((press, True, "PRESSED"), (release, False, "LET GO")):
            say(f"  {text}.")
            if not wait_for(name, want, seen):
                raise Stop(no_change(name, seen))
            say(f"  -> {word}")


def reverse(axis):
    """Turn that motor's direction round in the config, and wait until the firmware runs with it."""
    section = "stepper_" + axis.lower()

    def pin():
        return status("configfile", "settings")[section]["dir_pin"].replace(" ", "")
    old = pin()
    new = old[1:] if old.startswith("!") else "!" + old
    path = CONFIG / f"card-catalog-direction-{axis.lower()}.cfg"
    tmp = path.with_name(path.name + ".new")             # not a name printer.cfg loads
    with open(tmp, "w") as f:
        f.write("# Written by release/firmware/check-motors.py: on this machine this motor turned the other way (T-0448).\n"
                f"[{section}]\ndir_pin: {new}\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    try:
        call("/printer/firmware_restart", {})
    except Stop:                                         # the restart can cut its own answer off; what counts is what runs after it
        pass
    end = time.monotonic() + 90
    while time.monotonic() < end:
        time.sleep(1)
        try:
            if state()[0] == "ready" and pin() == new:
                return path
        except Stop:                                     # restarting
            pass
    raise Stop(f"The motor's direction was turned round in {path}, but the firmware did not come back. Do step 4.2 of the setup "
               "guide, then this step again.")


def motor(part):
    axis, what, right, wrong, label, socket, place = MOTORS[part]
    if not (PASSED / "switches").exists():
        raise Stop("The switches come first: run this with the word switches.")
    say(BEFORE[part])
    now = pressed()
    if part == "lift" and not now["track"]:
        say("The lift may move only inside the lift tower. With the tower's lid on, slide the mast into it until the switch clicks. "
            "Then take the lid off.")
        if not wait_for("track", True, set()):
            raise Stop(no_change("track", set()))
    if now[part]:
        raise Stop(f"{what[0].upper()}{what[1:]} stands at its home switch. Put it {place} by hand, and type the command again.")
    while True:
        input(f"Hands out. When you press Enter, {what} moves 5 mm, slowly, and stops. It should go {right}. ")
        call("/printer/gcode/script", {"script": f"CHECK_MOTOR AXIS={axis}"})
        say(f"What did you see?\n  1  it moved {right}\n  2  it moved {wrong}\n  3  nothing moved\n"
            "  4  another part of the machine moved\n  5  I am not sure: move it again")
        answer = ""
        while answer not in ("1", "2", "3", "4", "5"):
            answer = input("Type the number and press Enter: ").strip()
        if answer == "1":
            return
        if answer == "2":
            path = reverse(axis)
            raise Stop(f"That motor turns the other way round on your machine. It is put right now, in {path}.\nPut {what} "
                       f"{place} by hand, and type the same command once more to see it.")
        if answer == "3":
            raise Stop(f"Pull the 24 V plug: a motor's plug is never pulled with the power on. Then look at the motor cable labelled {label}: "
                       f"in the control board's socket {socket}, and at the motor. {PLUG_BACK}")
        if answer == "4":
            raise Stop("Two motor plugs are swapped. Pull the 24 V plug: a motor's plug is never pulled with the power on. Put each cable into the "
                       "control board's socket of its label: " + ", ".join(f"{m[4]} into {m[5]}" for m in MOTORS.values())
                       + ". Plug the 24 V in again, and start again with the word switches: that starts the firmware by itself, which takes up to two minutes.")
        say(f"Put {what} back by hand: {place}.")


def service(*words, unit="card-catalog"):
    return subprocess.run(["sudo", "systemctl", *words, unit]).returncode == 0


def running():
    return subprocess.run(["systemctl", "is-active", "--quiet", "card-catalog"]).returncode == 0


def forget(part):
    """From here on the machine counts as not checked: the service neither runs nor starts."""
    CHECKED.unlink(missing_ok=True)
    (PASSED / part).unlink(missing_ok=True)
    if UNIT.exists() and running():
        say("Stopping the Card Catalog service while the motors are checked.")
        if not service("stop"):
            raise Stop("The service could not be stopped. What systemctl said is above.")


def start():
    left = [p for p in PARTS if not (PASSED / p).exists()]
    if left:
        raise Stop("Not yet: these have not passed: " + ", ".join(left) + ". Run this with each of those words first.")
    say(BEFORE["start"])
    if status("gcode_button cover_loop", "state") == "PRESSED":
        raise Stop("A cover is open: put every lid, every back cover and the end cap on, and type the command again.")
    input("From now on the machine moves by itself. With every cover on, the trays in and your hands out, press Enter. ")
    CHECKED.write_text(time.strftime("Switches and motors checked by a person, %Y-%m-%d %H:%M\n"))
    if not UNIT.exists():
        say("Written down. The Card Catalog service is not installed yet: do step 3.6 of the setup guide.")
    else:
        service("reset-failed")                          # an earlier failure must not hold this start back
        if not (service("start") and running()):
            raise Stop("Written down, but the service did not start: 'systemctl status card-catalog' says why.")
        say("The Card Catalog service is running. The machine finds its home and counts its columns.")


def main(argv):
    if len(argv) != 1 or argv[0] not in (*PARTS, "start"):
        say(__doc__.split("\n\n")[1])
        return 1
    part = argv[0]
    try:
        if os.geteuid() == 0:
            raise Stop("Run this as the Pi's normal user, without sudo.")
        if part == "start":
            ready()
            start()
            return 0
        forget(part)
        ready()
        switches() if part == "switches" else motor(part)
        PASSED.mkdir(parents=True, exist_ok=True)
        (PASSED / part).touch()
    except Stop as why:
        say(f"\nNOT PASSED: {why}")
        return 1
    except (KeyboardInterrupt, EOFError):
        say("\nNOT PASSED: stopped before it was finished. Type the command again.")
        return 1
    say(f"\nPASSED: {part}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
