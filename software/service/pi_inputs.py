"""What the Raspberry Pi reads itself (ADR-0008 `PiInputs`; ICD-02 section 3; T-0395): the three trays' seated switches on its
header pins and the vacuum sensor on its I2C bus. Nothing here goes near Moonraker, and any thread may ask at any time.

**A read that fails is never an answer.** `tray_seated` and `vacuum_ok` return True or False only for a reading that can be believed;
anything else raises `InputFailed` with a reason a person can read. `motion.Link` turns it into a `SensorError`, and the state machine
stops in `FAULT` (`sensor_failed`) with the card still held. A tray switch's broken wire is the exception: it reads as a tray that is out (ICD-02
section 3), which stops the machine too.

**The switches** are looked at every PERIOD_S by a thread of this module, and a change counts once STEADY looks in a row agree, so a
bouncing contact is one change. `tray_pulls(pocket)` counts how often a tray has come out since the start: the state machine compares it
with the count it last saw, and so learns of a tray that was pulled and put back between two of its own reads. If the thread could not
look for GAP_S (a pin that failed, a Pi that stood still), nobody knows what happened meanwhile, and each tray counts as pulled once.

**The sensor** measures the absolute pressure in the cup's line, and the air outside is 101 kPa at the sea and 83 in Denver. So a card is
"held" when the line is `params.vacuum_ok_below_kpa` under the air *as last measured with the pump off* (`zero`, which
`moonraker.MoonrakerMotion` calls before every `GRIP`). That measurement is kept in a file, because the service can restart while the
pump holds a card, and the line then says nothing about the air. The datasheet is Honeywell's "MicroPressure MPR Series", 32332628
issue A, https://www.farnell.com/datasheets/2548296.pdf, read 2026-12-24 ("datasheet" below).

gpiozero is imported when a `PiInputs` is made, never when this module is. The bus needs no library: Linux serves it as a file.
"""
from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path

import motion  # noqa: F401  puts simulation/twin on the path
import params as P

# ---- the pins and the bus (ICD-02 section 3; `test_pi_inputs.py` holds these to its text) ----------------------------------
TRAY_PINS = {10: 17, 11: 27, 12: 22}   # tray's pocket -> GPIO number; the Pi's pull-up, low = seated
BUS = "/dev/i2c-1"
ADDRESS = 0x18                         # also the datasheet's example for the very part, MPRLS0025PA00001A (figure 2)

PERIOD_S = 0.01                        # [assumed] 100 looks a second at three pins
STEADY = 3                             # [assumed] looks that must agree; a small switch bounces for less than 20 ms
GAP_S = 0.5                            # [assumed] nobody pulls a tray, takes its cards and shuts it again in less
STALE_S = 1.0                          # [assumed] an older look at the pins is no answer
REOPEN_S = 1.0                         # [assumed] between two tries at pins that failed

COMMAND = bytes((0xAA, 0x00, 0x00))    # "Output Measurement Command" (datasheet table 10, step 1)
CONVERT_S = 0.005                      # "wait at least 5 ms" (table 10, step 2), then its busy flag is asked
BUSY_S = 0.1                           # [assumed] still busy after this is a fault; the sensor measures 200 times a second (table 5)
POWERED, BUSY, MEMORY, SATURATED = 0x40, 0x20, 0x04, 0x01     # the status byte (section 2.5)
ALWAYS_0 = 0x9A                        # its other four bits; a bus with nobody on it reads all ones
COUNTS = (1677722, 15099494)           # 10 % and 90 % of 2^24: transfer function A (section 4.0)
FULL_KPA = 25 * 6.894757               # 0 to 25 psi absolute (figure 2)
TRIES = 3                              # [assumed] a disturbed reading is taken again
ANSWER_S = 5.0                         # [assumed] for a whole reading, its tries included, whatever Linux does with a silent bus
AIR_KPA = (50.0, 115.0)                # [assumed] what the air can be: 5,000 m up, and more than any weather at the sea
KEEP_KPA = 0.3                         # [assumed] a smaller change of the air is not written to the memory card


class InputFailed(RuntimeError):
    """One of the Pi's own inputs gave no reading that can be believed; the text says why."""


# ---- the trays -------------------------------------------------------------------------------------------------------------

def _open_pins(pins: dict[int, int]) -> dict:
    """{pocket: something whose `value` is 1 while the switch is closed, with a `close()`}."""
    from gpiozero import InputDevice  # noqa: PLC0415
    out: dict = {}
    try:
        for pocket, gpio in pins.items():
            out[pocket] = InputDevice(gpio, pull_up=True)       # with the pull-up, `value` 1 is a low pin
    except BaseException:
        _close(out)
        raise
    return out


def _close(devices: dict) -> None:
    for device in devices.values():
        try:
            device.close()
        except Exception:  # noqa: BLE001  it is being given up
            pass


class Trays:
    def __init__(self, pins=TRAY_PINS, open_pins=None, clock=time.monotonic, start=True):
        self.pins, self._open, self._clock = dict(pins), open_pins or _open_pins, clock
        self._devices: dict | None = None
        self._lock = threading.Lock()                            # over everything below
        self._seated: dict[int, bool | None] = dict.fromkeys(self.pins)
        self._pulls = dict.fromkeys(self.pins, 0)
        self._run = {pocket: (None, 0) for pocket in self.pins}  # (what the last looks read, how many in a row)
        self._at: float | None = None                            # the last look that worked
        self._why: str | None = None
        self._told = threading.Event()                           # there is an answer, or a reason for none
        self._closing = threading.Event()
        self._thread = threading.Thread(target=self._watch, name="trays", daemon=True)
        if start:
            self._thread.start()

    def _watch(self) -> None:
        while not self._closing.wait(PERIOD_S if self.look() else REOPEN_S):
            pass
        if self._devices is not None:
            _close(self._devices)

    def look(self) -> bool:
        """One look at every pin. False: it failed, and the pins are opened afresh at the next."""
        try:
            if self._devices is None:
                self._devices = self._open(self.pins)
            levels = {pocket: bool(device.value) for pocket, device in self._devices.items()}
        except Exception as err:  # noqa: BLE001  whatever the library raises: no reading
            if self._devices is not None:
                _close(self._devices)
                self._devices = None
            with self._lock:
                self._why = f"the tray switches cannot be read ({type(err).__name__}: {err})"
            self._told.set()
            return False
        now = self._clock()
        with self._lock:
            if self._at is not None and now - self._at > GAP_S:
                for pocket in self.pins:
                    self._pulls[pocket] += 1
                    self._run[pocket] = (None, 0)
                    self._seated[pocket] = None
            self._at = now
            for pocket, level in levels.items():
                last, n = self._run[pocket]
                n = n + 1 if level == last else 1
                self._run[pocket] = (level, n)
                if n >= STEADY and level != self._seated[pocket]:
                    if self._seated[pocket] and not level:
                        self._pulls[pocket] += 1
                    self._seated[pocket] = level
            if None not in self._seated.values():
                self._why = None
                self._told.set()
        return True

    def seated(self, pocket: int) -> bool:
        if pocket not in self.pins:
            raise ValueError(f"pocket {pocket} is not on a tray")
        self._told.wait(STALE_S)                                 # the first looks after the start
        with self._lock:
            if self._why is not None:
                raise InputFailed(self._why)
            if self._seated[pocket] is None or self._clock() - self._at > STALE_S:
                raise InputFailed(f"the tray switches have not been read for over {STALE_S:g} s")
            return self._seated[pocket]

    def pulls(self, pocket: int) -> int:
        with self._lock:
            return self._pulls[pocket]

    def close(self) -> None:
        self._closing.set()
        if self._thread.is_alive():
            self._thread.join(2 * REOPEN_S)


# ---- the vacuum sensor -----------------------------------------------------------------------------------------------------

class _Bus:
    """The sensor's address on the Pi's bus: Linux's `/dev/i2c-1` (https://docs.kernel.org/6.16/i2c/dev-interface.html, read 2026-12-24)."""
    I2C_SLAVE = 0x0703                                           # <linux/i2c-dev.h>; B-002's `vac.py` uses the same

    def __init__(self):
        import fcntl  # noqa: PLC0415
        self.fd = os.open(BUS, os.O_RDWR)
        try:
            fcntl.ioctl(self.fd, self.I2C_SLAVE, ADDRESS)
        except BaseException:
            os.close(self.fd)
            raise

    def write(self, data: bytes) -> None:
        os.write(self.fd, data)

    def read(self, n: int) -> bytes:
        return os.read(self.fd, n)

    def close(self) -> None:
        os.close(self.fd)


class VacuumSensor:
    def __init__(self, open_bus=None, clock=time.monotonic, sleep=time.sleep):
        self._open, self._clock, self._sleep = open_bus or _Bus, clock, sleep
        self._bus = None
        self._lock = threading.Lock()                            # one conversation at a time

    def kpa(self) -> float:
        """The absolute pressure in the line, or `InputFailed` within ANSWER_S. The bus is read on a thread of its own, because nothing
        else could end a read that Linux does not; until such a one comes back no other is begun."""
        box: dict = {}

        def work():
            try:
                box["kpa"] = self._ask()
            except BaseException as err:  # noqa: BLE001  it has nowhere else to go on this thread
                box["error"] = err
        worker = threading.Thread(target=work, name="vacuum", daemon=True)
        worker.start()
        worker.join(ANSWER_S)
        if "kpa" in box:
            return box["kpa"]
        raise box.get("error") or InputFailed(f"the vacuum sensor gave no answer within {ANSWER_S:g} s")

    def _ask(self) -> float:
        if not self._lock.acquire(timeout=ANSWER_S / 2):
            raise InputFailed("the vacuum sensor has not answered an earlier question")
        try:
            why = None
            for _ in range(TRIES):
                try:
                    if self._bus is None:
                        self._bus = self._open()
                    return self._measure()
                except InputFailed as err:
                    why = err
                except OSError as err:                           # nobody at the address, a stuck bus, no bus at all
                    why = InputFailed(f"the vacuum sensor does not answer ({err}): is its cable in, and is I2C switched on?")
                    self.close()
            raise why
        finally:
            self._lock.release()

    def _measure(self) -> float:
        self._bus.write(COMMAND)
        self._sleep(CONVERT_S)
        until = self._clock() + BUSY_S
        while True:
            got = self._bus.read(4)                              # the status, then the reading, highest byte first (table 10, step 3)
            if len(got) != 4 or got[0] & ALWAYS_0 or not got[0] & POWERED:
                raise InputFailed(f"the vacuum sensor gave a broken answer ({bytes(got).hex(' ') or 'nothing'})")
            if not got[0] & BUSY:
                break
            if self._clock() >= until:
                raise InputFailed("the vacuum sensor stays busy")
            self._sleep(0.001)
        if got[0] & (MEMORY | SATURATED):
            raise InputFailed(f"the vacuum sensor reports a fault of its own (status {got[0]:#04x})")
        counts = int.from_bytes(got[1:], "big")
        if not COUNTS[0] <= counts <= COUNTS[1]:
            raise InputFailed(f"the vacuum sensor gave an impossible reading ({counts} counts)")
        return (counts - COUNTS[0]) * FULL_KPA / (COUNTS[1] - COUNTS[0])

    def close(self) -> None:
        bus, self._bus = self._bus, None
        if bus is not None:
            try:
                bus.close()
            except OSError:
                pass


# ---- the port --------------------------------------------------------------------------------------------------------------

class PiInputs:
    """`moonraker.MoonrakerMotion(inputs=PiInputs(folder / "air.json"))`. Making one never fails: a service whose pins or bus cannot be
    opened starts, and says why at the first read."""

    def __init__(self, keep: Path | None = None, trays: Trays | None = None, sensor: VacuumSensor | None = None):
        self._keep = keep
        self._trays = trays or Trays()
        self._sensor = sensor or VacuumSensor()
        self._air = self._kept = self._load()

    def tray_seated(self, pocket: int) -> bool:
        return self._trays.seated(pocket)

    def tray_pulls(self, pocket: int) -> int:
        """How often the tray has come out since the start. It only grows, so any number of readers may each compare it."""
        return self._trays.pulls(pocket)

    def vacuum_ok(self) -> bool:
        """A card is on the cup. Before the first `zero` on this machine there is nothing to compare with: `InputFailed`."""
        if self._air is None:
            raise InputFailed("the air's pressure has never been measured, so the vacuum cannot be told. Switch the machine's 24 V "
                              "supply off and on if this stays")
        return self._sensor.kpa() - self._air < P.Params.vacuum_ok_below_kpa

    @property
    def zeroed(self) -> bool:
        return self._air is not None

    def zero(self) -> None:
        """Measure the air. The caller knows that the pump is off and the cup's line open."""
        kpa = self._sensor.kpa()
        if not AIR_KPA[0] <= kpa <= AIR_KPA[1]:
            raise InputFailed(f"with the pump off the vacuum sensor reads {kpa:.0f} kPa, which is not the air's pressure")
        self._air = kpa
        if self._keep is not None and (self._kept is None or abs(kpa - self._kept) >= KEEP_KPA):
            new = self._keep.with_suffix(".new")
            try:
                new.write_text(json.dumps({"air_kpa": round(kpa, 2)}))
                new.replace(self._keep)
                self._kept = kpa
            except OSError:                                      # a full or worn card: this run knows it, only a restart would not
                pass

    def _load(self) -> float | None:
        try:
            kpa = float(json.loads(self._keep.read_text())["air_kpa"])
        except (AttributeError, OSError, ValueError, KeyError, TypeError):
            return None
        return kpa if AIR_KPA[0] <= kpa <= AIR_KPA[1] else None

    def close(self) -> None:
        self._trays.close()
        self._sensor.close()
