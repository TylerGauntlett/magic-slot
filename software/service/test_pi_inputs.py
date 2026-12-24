"""The Pi's own inputs (`pi_inputs.py`, T-0395) on stand-in pins and a stand-in sensor: what counts as an answer, what is refused, and that
the service's machine built as `--hardware pi` files, holds and stops by them. What only a real Pi can show is in the finding."""
from __future__ import annotations

import re
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

import catalog_file
import hardware
import motion
import pi_inputs
from pi_inputs import InputFailed, PiInputs, Trays, VacuumSensor
from pickplace import Machine, Stop
from test_moonraker import Behind, Stand, status

ROOT = Path(__file__).resolve().parents[2]
AIR = 101.0


# ---- the trays, one look at a time ------------------------------------------------------------------------------------------

class Pins:
    """`levels[pocket]` is what the pin says, or an error."""
    def __init__(self):
        self.levels, self.opened, self.closed, self.now = {10: 1, 11: 1, 12: 1}, 0, 0, 0.0

    def open(self, pins):
        self.opened += 1
        return {pocket: self.device(pocket) for pocket in pins}

    def device(self, pocket):
        pins = self

        class Device:
            @property
            def value(self):
                if isinstance(pins.levels[pocket], Exception):
                    raise pins.levels[pocket]
                return pins.levels[pocket]

            def close(self):
                pins.closed += 1
        return Device()


@pytest.fixture
def pins():
    return Pins()


@pytest.fixture
def trays(pins):
    t = Trays(open_pins=pins.open, clock=lambda: pins.now, start=False)
    look(t, pins)
    return t


def look(trays, pins, levels="111", pocket=11):
    """One look per digit, each PERIOD_S after the last."""
    for level in levels:
        pins.levels[pocket] = int(level)
        pins.now += pi_inputs.PERIOD_S
        trays.look()


def test_a_closed_switch_is_a_seated_tray_and_each_tray_has_its_own(trays, pins):
    assert [trays.seated(p) for p in (10, 11, 12)] == [True] * 3
    look(trays, pins, "000")
    assert [trays.seated(p) for p in (10, 11, 12)] == [True, False, True]
    assert [trays.pulls(p) for p in (10, 11, 12)] == [0, 1, 0]
    with pytest.raises(ValueError):
        trays.seated(9)


def test_a_bouncing_switch_is_one_change(trays, pins):
    look(trays, pins, "0101100")
    assert trays.seated(11) and trays.pulls(11) == 0, "not steady yet"
    look(trays, pins, "0")
    assert not trays.seated(11) and trays.pulls(11) == 1
    look(trays, pins, "1011010")
    assert not trays.seated(11)
    look(trays, pins, "111")
    assert trays.seated(11) and trays.pulls(11) == 1
    look(trays, pins, "0111")
    assert trays.pulls(11) == 1, "one disturbed look is no pull"


def test_a_tray_pulled_and_put_back_between_two_questions_is_counted(trays, pins):
    look(trays, pins, "000111")
    assert trays.seated(11) and trays.pulls(11) == 1
    look(trays, pins, "000111")
    assert trays.pulls(11) == 2


def test_a_tray_that_is_out_at_the_start_was_not_pulled(pins):
    t = Trays(open_pins=pins.open, clock=lambda: pins.now, start=False)
    look(t, pins, "000")
    assert not t.seated(11) and t.pulls(11) == 0


def test_a_pin_that_cannot_be_read_is_not_an_open_tray_and_its_return_counts_as_a_pull(trays, pins):
    pins.levels[12] = OSError("bad file")
    assert trays.look() is False
    for pocket in (10, 11, 12):
        with pytest.raises(InputFailed, match="tray switches cannot be read .*bad file"):
            trays.seated(pocket)
    assert pins.closed == 3
    pins.levels[12], pins.now = 1, pins.now + pi_inputs.REOPEN_S
    trays.look()
    with pytest.raises(InputFailed):
        trays.seated(11)                                         # not steady yet
    look(trays, pins)
    assert pins.opened == 2 and trays.seated(11) and [trays.pulls(p) for p in (10, 11, 12)] == [1, 1, 1]


def test_an_old_look_is_no_answer(trays, pins):
    pins.now += pi_inputs.STALE_S + 0.1
    with pytest.raises(InputFailed, match="not been read"):
        trays.seated(10)


def test_the_thread_looks_by_itself_and_ends(pins):
    t = Trays(open_pins=pins.open)
    assert t.seated(10)
    pins.levels[10] = 0
    wait_for(lambda: not t.seated(10))
    t.close()
    assert not t._thread.is_alive() and pins.closed == 3


def test_pins_that_cannot_be_opened_raise_at_the_read_not_at_the_start():
    def none(pins):
        raise ImportError("No module named 'gpiozero'")
    t = Trays(open_pins=none)
    with pytest.raises(InputFailed, match="No module named"):
        t.seated(10)
    t.close()


def test_the_real_library_reads_a_low_pin_as_seated():
    """gpiozero itself, on its own stand-in pins: the pull-up holds an open switch's pin high."""
    pytest.importorskip("gpiozero")
    from gpiozero import Device
    from gpiozero.pins.mock import MockFactory
    before, Device.pin_factory = Device.pin_factory, MockFactory()
    try:
        t = Trays()
        assert [t.seated(p) for p in (10, 11, 12)] == [False] * 3
        pin = Device.pin_factory.pin(27)
        assert pin.pull == "up"
        pin.drive_low()
        wait_for(lambda: t.seated(11))
        assert not t.seated(10) and not t.seated(12)
        pin.drive_high()
        wait_for(lambda: t.pulls(11) == 1)
        t.close()
        Trays().close()                                          # the pins were let go: they can be taken again
    finally:
        Device.pin_factory.reset()
        Device.pin_factory = before


def wait_for(true, limit=5.0):
    until = time.monotonic() + limit
    while not true():
        assert time.monotonic() < until
        time.sleep(0.005)


# ---- the sensor --------------------------------------------------------------------------------------------------------------

def answer(kpa, state=0x40):
    low, high = pi_inputs.COUNTS
    return bytes([state]) + round(low + kpa / pi_inputs.FULL_KPA * (high - low)).to_bytes(3, "big")


class Bus:
    """Gives `answers` one after the other, the last one for ever: bytes, or an error."""
    def __init__(self, *answers):
        self.answers, self.written, self.opened, self.closed = list(answers), [], 0, 0

    def open(self):
        self.opened += 1
        return self

    def write(self, data):
        self.written.append(data)

    def read(self, n):
        got = self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]
        if isinstance(got, Exception):
            raise got
        return got[:n]

    def close(self):
        self.closed += 1


def sensor(*answers):
    bus, now = Bus(*answers), [0.0]
    return VacuumSensor(bus.open, lambda: now[0], lambda s: now.__setitem__(0, now[0] + s)), bus


def test_the_reading_is_the_datasheet_s_formula():
    s, bus = sensor(bytes([0x40]) + (1677722).to_bytes(3, "big"))
    assert s.kpa() == 0 and bus.written == [bytes([0xAA, 0, 0])]
    s, _ = sensor(bytes([0x40]) + (15099494).to_bytes(3, "big"))
    assert s.kpa() == pytest.approx(172.37, abs=0.01)            # 25 psi
    s, _ = sensor(answer(AIR))
    assert s.kpa() == pytest.approx(AIR, abs=0.001)


def test_a_busy_sensor_is_asked_again_until_it_is_done():
    s, bus = sensor(answer(5, 0x60), answer(5, 0x60), answer(AIR))
    assert s.kpa() == pytest.approx(AIR, abs=0.001) and len(bus.written) == 1


@pytest.mark.parametrize("wrong, said", [
    (bytes([0xFF] * 4), "broken answer"), (bytes(4), "broken answer"), (b"\x40\x80", "broken answer"), (b"", "broken answer"),
    (answer(AIR, 0x44), "fault of its own"), (answer(AIR, 0x41), "fault of its own"), (answer(AIR, 0x60), "stays busy"),
    (b"\x40\x00\x00\x00", "impossible"), (b"\x40\xff\xff\xff", "impossible"), (OSError(121, "Remote I/O error"), "does not answer"),
    (TimeoutError(110, "Connection timed out"), "does not answer")])
def test_a_wrong_answer_and_a_silent_bus_are_failures_and_once_is_forgiven(wrong, said):
    s, _ = sensor(wrong)
    with pytest.raises(InputFailed, match=said):
        s.kpa()
    if said != "stays busy":                                     # there the good answer would be the same question's
        s, _ = sensor(wrong, answer(AIR))
        assert s.kpa() == pytest.approx(AIR, abs=0.001)


def test_a_bus_that_failed_is_opened_again():
    s, bus = sensor(OSError(5, "I/O error"), answer(AIR))
    s.kpa()
    assert (bus.opened, bus.closed) == (2, 1)

    def none():
        raise FileNotFoundError(2, "No such file", pi_inputs.BUS)
    with pytest.raises(InputFailed, match="is I2C switched on"):
        VacuumSensor(none).kpa()


def test_two_threads_do_not_mix_their_questions():
    s, bus = sensor(answer(AIR))
    inside, most = [], []
    bus.write = lambda data: (inside.append(1), most.append(len(inside)), time.sleep(0.005))
    real = bus.read
    bus.read = lambda n: (inside.pop(), real(n))[1]
    threads = [threading.Thread(target=s.kpa) for _ in range(8)]
    [t.start() for t in threads], [t.join() for t in threads]
    assert max(most) == 1 and len(most) == 8


def test_a_read_that_never_ends_ends_here_and_nothing_piles_up_behind_it(monkeypatch):
    monkeypatch.setattr(pi_inputs, "ANSWER_S", 0.1)
    s, bus = sensor(answer(AIR))
    back, real = threading.Event(), bus.read
    bus.read = lambda n: (back.wait(5), real(n))[1]
    with pytest.raises(InputFailed, match="no answer within"):
        s.kpa()
    with pytest.raises(InputFailed, match="earlier question"):
        s.kpa()
    assert len(bus.written) == 1
    back.set()
    wait_for(lambda: not s._lock.locked())
    assert s.kpa() == pytest.approx(AIR, abs=0.001)


# ---- the two together: the air ------------------------------------------------------------------------------------------------

def inputs(keep, *answers):
    s, bus = sensor(*answers)
    return PiInputs(keep, trays=SimpleNamespace(close=lambda: None), sensor=s), bus


@pytest.mark.parametrize("air", [101.0, 83.0])                   # the sea, Denver
def test_held_is_a_line_well_under_the_air_wherever_the_machine_stands(tmp_path, air):
    i, bus = inputs(tmp_path / "air.json", answer(air))
    assert not i.zeroed
    with pytest.raises(InputFailed, match="never been measured"):
        i.vacuum_ok()
    i.zero()
    assert i.vacuum_ok() is False
    for kpa, held in ((-20, True), (-10.5, True), (-9.5, False), (-2, False)):
        bus.answers = [answer(air + kpa)]
        assert i.vacuum_ok() is held
    bus.answers = [OSError(121, "Remote I/O error")]
    with pytest.raises(InputFailed):
        i.vacuum_ok()


def test_a_restart_with_the_pump_on_still_knows_the_air(tmp_path):
    i, _ = inputs(tmp_path / "air.json", answer(AIR))
    i.zero()
    i, bus = inputs(tmp_path / "air.json", answer(AIR - 20))
    assert i.zeroed and i.vacuum_ok() is True
    bus.answers = [answer(20)]
    with pytest.raises(InputFailed, match="not the air's pressure"):
        i.zero()
    assert i.vacuum_ok() is True, "a bad measurement does not replace a good one"


@pytest.mark.parametrize("text", ["", "{", "[]", "null", '{"air_kpa": null}', '{"air_kpa": 3}', '{"air_kpa": NaN}'])
def test_a_spoiled_file_is_no_measurement(tmp_path, text):
    (tmp_path / "air.json").write_text(text)
    assert not inputs(tmp_path / "air.json", answer(AIR))[0].zeroed


def test_a_small_change_of_the_weather_is_not_written(tmp_path):
    keep = tmp_path / "air.json"
    i, bus = inputs(keep, answer(AIR))
    i.zero()
    keep.unlink()
    bus.answers = [answer(AIR + 0.1)]
    i.zero()
    assert not keep.exists()
    bus.answers = [answer(AIR + 1)]
    i.zero()
    assert keep.exists()


def test_a_folder_that_cannot_be_written_does_not_stop_the_machine(tmp_path):
    i, _ = inputs(tmp_path / "gone" / "air.json", answer(AIR))
    i.zero()
    assert i.vacuum_ok() is False


# ---- what the documents and the firmware say ------------------------------------------------------------------------------------

def test_the_pins_and_the_address_are_icd02_s():
    icd = (ROOT / "docs/interfaces/ICD-02-electrical.md").read_text()
    assert {int(t): int(g) for t, g in re.findall(r"^\| \*\*Tray (\d+) seated\*\*[^|]*\| \*\*GPIO (\d+) ", icd, re.M)} == pi_inputs.TRAY_PINS
    row, = re.findall(r"^\| Vacuum sensor \(S-010.*$", icd, re.M)
    assert "I2C bus 1" in row and "address 0x18" in row and (pi_inputs.BUS[-1], pi_inputs.ADDRESS) == ("1", 0x18)
    assert set(hardware.drawn_wall(2).layout.trays) == set(pi_inputs.TRAY_PINS)


def test_the_firmware_says_when_the_pump_is_off():
    macros = (ROOT / "simulation/klipper/config/machine.cfg").read_text()
    body = {m[1]: m[2] for m in re.finditer(r"^\[gcode_macro (\w+)\]\n(.*?)(?=^\[)", macros, re.M | re.S)}
    assert "\nvariable_grip: 0\n" in body["_CC"]
    assert "VARIABLE=grip VALUE=1" in body["GRIP"]
    assert body["RELEASE"].index("PIN=pump VALUE=0") < body["RELEASE"].index("G4 P") < body["RELEASE"].index("VARIABLE=grip VALUE=0")


# ---- the whole machine, built as on a Pi ------------------------------------------------------------------------------------------

class Pumped(Behind):
    """`Behind`, whose firmware also says whether it grips."""
    def reply(self, method, params):
        got = super().reply(method, params)
        if method == "printer.objects.query":
            got = status(**{**got["status"], "gcode_macro _CC": {**got["status"]["gcode_macro _CC"], "grip": int(self.twin.pump)}})
        return got


class Pi:
    """`hardware.build("pi")` beside the twin's machine: the client on a stand-in socket, the pins on the twin's trays, the sensor on its
    line, and no camera (the twin's own eye reads the cards)."""
    def __init__(self, tmp_path, monkeypatch):
        self.firmware = Pumped(2)
        self.twin = self.firmware.twin
        (tmp_path / "printer_data/comms").mkdir(parents=True)
        self.stand = Stand(tmp_path / "printer_data/comms/moonraker.sock", self.firmware.reply)
        monkeypatch.setenv("HOME", str(tmp_path))
        self.pins, self.fails, self.folder = Pins(), None, tmp_path / "data"
        self.folder.mkdir()
        self.pins.device = lambda pocket: Wire(self.twin, pocket)
        monkeypatch.setattr(pi_inputs, "_open_pins", self.pins.open)
        monkeypatch.setattr(pi_inputs, "_Bus", self.bus)
        self.hw = None

    def bus(self):
        class Line(Bus):
            def read(line, n):  # noqa: N805
                line.answers = [self.fails or answer(AIR + self.twin.vacuum_kpa())]
                return super().read(n)
        return Line()

    def start(self):
        self.stop()
        self.hw = hardware.build("pi", self.folder)
        self.hw.motion.visible_printing = self.twin.visible_printing
        self.machine = Machine(self.hw.motion, catalog_file.open_catalog(self.folder / "catalog.db", self.hw.motion.pockets.values()),
                               pause=self.hw.pause)
        return self.machine

    def stop(self):
        if self.hw is not None:
            self.machine.db.close()
            self.hw.close()
            self.hw = None

    def pull_and_push(self, pocket):
        """Faster than the machine asks."""
        n = self.hw.motion.tray_pulls(pocket)
        self.twin.pull_tray(pocket)
        wait_for(lambda: self.hw.motion.tray_pulls(pocket) == n + 1)
        self.twin.push_tray(pocket)
        wait_for(lambda: self.hw.motion.tray_seated(pocket))


class Wire:
    def __init__(self, twin, pocket):
        self.twin, self.pocket = twin, pocket

    @property
    def value(self):
        return int(self.twin.tray_seated(self.pocket))

    def close(self):
        pass


@pytest.fixture
def pi(tmp_path, monkeypatch):
    p = Pi(tmp_path, monkeypatch)
    yield p
    p.stop()
    p.stand.close()


def storage(m, n=0):
    return [p.pocket_id for p in m.twin.pockets.values() if p.role == "storage"][n]


def test_built_as_on_a_pi_the_machine_files_a_card_and_finds_the_feed_tray_empty(pi):
    m = pi.start()
    assert m.state == "IDLE" and not hardware.MISSING_ON_A_PI
    pi.twin.load(m.input, ["a"])
    m.intake(storage(m))
    assert len(pi.twin.pockets[storage(m)].stack) == 1 and (pi.folder / "air.json").exists()
    with pytest.raises(Stop) as stop:
        m.intake(storage(m))
    assert stop.value.kind == "input_empty"
    assert set(pi.hw.camera_settings()) == {"px_per_mm", "exposure_us", "gain", "lens_position"}


def test_a_tray_pulled_and_put_back_between_two_reads_is_opened_and_shut(pi):
    m = pi.start()
    m._read_tray_switches()
    seen = []
    m.tray_opened, m.tray_closed = (lambda f, name: lambda p: (seen.append((name, p)), f(p)))(m.tray_opened, "out"), \
        (lambda f, name: lambda p: (seen.append((name, p)), f(p)))(m.tray_closed, "in")
    pi.pull_and_push(m.reject)
    m._read_tray_switches()
    assert seen == [("out", m.reject), ("in", m.reject)] and m.state == "IDLE"
    m._read_tray_switches()
    assert len(seen) == 2


def test_a_tray_pulled_and_put_back_under_a_held_card_holds_it_and_then_sets_it_down(pi):
    m = pi.start()
    pi.twin.load(m.input, ["a"])
    m.intake(storage(m))
    m.hook = lambda name: name == "over_dst" and pi.pull_and_push(m.output)
    with pytest.raises(Stop) as stop:
        m.transfer(storage(m), m.output)
    assert (stop.value.kind, m.state, len(pi.twin.held)) == ("tray_held", "TRAY_HELD", 1)
    m.hook = lambda name: None
    m.watch_held_tray()
    assert m.state == "IDLE" and len(pi.twin.pockets[m.output].stack) == 1 and not m.trays_open


def test_a_sensor_that_fails_before_the_grip_grips_nothing_and_once_mended_the_machine_goes_on(pi):
    """Also the first grip this machine ever makes: the air was never measured."""
    m = pi.start()
    pi.twin.load(m.input, ["a"])
    pi.fails = OSError(121, "Remote I/O error")
    with pytest.raises(Stop):
        m.intake(storage(m))
    assert (m.state, m.fault, m.sensor) == ("FAULT", "sensor_failed", "vacuum_ok") and "GRIP" not in pi.firmware.scripts
    pi.fails = None
    m.fault_cleared()
    assert m.state == "IDLE" and m.intake(storage(m)) and len(pi.twin.pockets[storage(m)].stack) == 1


def test_a_sensor_that_fails_with_a_card_held_keeps_it_and_so_does_a_restarted_service(pi):
    m = pi.start()
    pi.twin.load(m.input, ["a"])
    m.hook = lambda name: name == "carrying" and setattr(pi, "fails", OSError(121, "Remote I/O error"))
    with pytest.raises(Stop):
        m.intake(storage(m))
    assert (m.state, m.fault, m.sensor, len(pi.twin.held)) == ("FAULT", "sensor_failed", "vacuum_ok", 1)
    pi.fails = None
    m = pi.start()                                               # the line is under vacuum: only the kept air tells
    assert m.state == "IDLE" and not pi.twin.held and len(m.db.execute("SELECT 1 FROM placement").fetchall()) == 1


def test_a_pin_that_fails_stops_the_machine_by_its_name(pi):
    m = pi.start()
    pi.twin.load(m.input, ["a"])

    def broken(pocket):
        raise InputFailed("the tray switches cannot be read")
    pi.hw.motion.tray_seated = broken
    with pytest.raises(Stop):
        m.intake(storage(m))
    assert (m.state, m.fault, m.sensor) == ("FAULT", "sensor_failed", "tray_seated")


def test_a_failed_read_is_a_sensor_error_with_its_reason(pi):
    pi.start()
    pi.fails = bytes([0xFF] * 4)
    with pytest.raises(motion.SensorError, match="broken answer"):
        motion.Link(pi.hw.motion).grip()
    with pytest.raises(motion.SensorError, match="broken answer"):
        motion.Link(pi.hw.motion).vacuum_ok() if pi.hw.motion._inputs.zeroed else pi.hw.motion.grip()
