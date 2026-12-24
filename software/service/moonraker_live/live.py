"""The motion client against the real Moonraker and the real Klipper with a simulated board (T-0353). `run.sh` runs it; the plain
`pytest software/service` does not (it needs Klipper built). Every figure it prints is a measurement of that set-up.

The board steps in real time and its switches answer from where the steps have taken it (`rig.py`, `board_gpio.c`), so a `HOME`
homes, the wall is counted, a touch stops on a floor, and a move can be cut in half. What it cannot show is in the finding.
"""
from __future__ import annotations

import sys
import threading
import time
from pathlib import Path

import pytest

SERVICE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SERVICE), str(Path(__file__).resolve().parent), str(SERVICE.parents[1] / "simulation" / "twin")]

import hardware  # noqa: E402
import motion  # noqa: E402
import moonraker  # noqa: E402
from pickplace import Machine  # noqa: E402
from rig import FLOOR_MM, LIGHTS, PER_MM, PUMP, VALVE, Rig, until  # noqa: E402
from twin import MotionError  # noqa: E402

WALL = hardware.drawn_wall(3)       # as wide as the rig's striker stands for
TOP = next(p for p in WALL.pockets.values() if p.role == "storage" and p.level == 1 and p.column == 1)
LOW = next(p for p in WALL.pockets.values() if p.role == "storage" and p.level == 0 and p.column == 1)
FAR = next(p for p in reversed(WALL.pockets.values()) if p.role == "storage" and p.level == 1 and p.col == 8)
READ_S = 1.0                     # a read while a command runs answers within this. Klipper collects status every 0.25 s


class Wires:
    """Stands for the Pi's own inputs (ADR-0008 `PiInputs`): the pump makes vacuum when the cup is on something, never here."""
    def vacuum_ok(self) -> bool:
        return False

    def tray_seated(self, pocket: int) -> bool:
        return True


def note(*what) -> None:
    print("   ", *what, flush=True)


def timed(what: str, command):
    t0 = time.monotonic()
    got = command()
    note(f"{what}: {time.monotonic() - t0:.2f} s")
    return got


def client(rig: Rig, **kw) -> moonraker.MoonrakerMotion:
    return moonraker.MoonrakerMotion(rig.api, Wires(), **kw)


@pytest.fixture(scope="module")
def rig(tmp_path_factory):
    r = Rig(tmp_path_factory.mktemp("rig")).up()
    m = client(r)
    assert until(r.api.exists, 30), "Moonraker did not start"
    assert until(lambda: m.state == motion.READY, 60), m.shutdown_message
    m.close()
    yield r
    r.close()


@pytest.fixture
def link(rig):
    """The client as the service holds it, on a firmware that is ready and homed; whatever the test before left."""
    m = client(rig)
    bring_back(rig, m)
    rig.board.floor = round(FLOOR_MM[1] * PER_MM[2])
    m.home()
    yield motion.Link(m)
    m.close()


def bring_back(rig, m) -> None:
    for name in ("moonraker", "klipper"):
        if name in rig.procs:
            rig.thaw(name)
    rig.board.cover_open = 0
    rig.cable_in()
    for _ in range(4):
        assert until(lambda: m.state != motion.STARTUP, 120)
        step = motion.next_restart(m.state, m.shutdown_message, motion.STARTUP)
        if step is None:
            break
        getattr(m, step[0])()
        time.sleep(1.5)
    assert m.state == motion.READY, m.shutdown_message


class Running:
    """A command on a thread of its own, as the machine's thread sends it; `err` is what it raised."""
    def __init__(self, command):
        self.err, self.ended = None, None
        self.thread = threading.Thread(target=self._run, args=(command,), daemon=True)
        self.thread.start()

    def _run(self, command) -> None:
        try:
            command()
        except BaseException as err:  # noqa: BLE001
            self.err = err
        self.ended = time.monotonic()

    def join(self, seconds: float) -> "Running":
        self.thread.join(seconds)
        assert not self.thread.is_alive(), "the command never ended"
        return self


# ---- the commands and the reads --------------------------------------------------------------------------------

def test_every_command_does_on_the_board_what_icd03_says(rig, link):
    x, y = TOP.xy
    assert link.homed and rig.mm == (0.0, 0.0, -1.0) and link.wall_columns == 0 and link.state == motion.READY
    link.goto_pocket(TOP.pocket_id)
    assert rig.mm == pytest.approx((x, y, -1.0), abs=0.03)
    link.touch()
    assert link.last_probe_z == pytest.approx(FLOOR_MM[1], abs=0.03) and rig.mm[2] == pytest.approx(FLOOR_MM[1], abs=0.03)
    link.touch(samples=3, expect=-42.0)
    assert link.last_probe_z == pytest.approx(FLOOR_MM[1], abs=0.03)
    link.grip()
    assert until(lambda: rig.board.out[PUMP] and rig.board.out[VALVE], 2)
    link.lift()
    assert rig.mm[2] == -1.0
    link.release()
    assert until(lambda: not rig.board.out[PUMP] and not rig.board.out[VALVE], 2)
    link.lights(True)
    assert until(lambda: rig.board.out[LIGHTS], 2)
    link.lights(False)
    assert until(lambda: not rig.board.out[LIGHTS], 2)
    link.goto_station()
    link.park()
    assert rig.mm == pytest.approx((0.0, y, -1.0), abs=0.03)
    assert link.cal_touch(TOP.pocket_id, 1.0, -2.0) == pytest.approx(FLOOR_MM[1], abs=0.03)
    assert rig.mm[:2] == pytest.approx((x + 1.0, y - 2.0), abs=0.03)
    link.park()
    tray = next(iter(WALL.layout.trays))
    link.tray_release(tray)
    link.park()


def test_the_saved_calibration_reads_back_as_sent_and_after_a_restart(rig, link):
    link.set_pocket_offset(TOP.pocket_id, 0.35, -0.00001)
    link.set_level_offset(0, -1.25)
    want = ({TOP.pocket_id: (0.35, 0.0)}, {0: -1.25})
    assert (link.offsets, link.level_dz) == want
    link.firmware_restart()
    during = []
    assert until(lambda: during.append((link.offsets, link.level_dz)) or link.state == motion.READY, 30)
    assert (link.offsets, link.level_dz) == want
    assert all(o in (None, want[0]) and d in (None, want[1]) for o, d in during), "never `nothing stored` while it restarts"
    assert (None, None) in during
    link.set_pocket_offset(TOP.pocket_id, 0.0, 0.0)
    link.set_level_offset(0, 0.0)


def test_the_wall_is_counted_and_a_wall_with_no_striker_is_refused(rig, link):
    assert timed("MEASURE_WALL, three columns", link.measure_wall) == pytest.approx(654.0, abs=0.5)
    assert link.wall_columns == 3 == link.wall.columns and link.pockets == WALL.pockets
    striker, rig.board.striker = rig.board.striker, 10 ** 8
    try:
        t0 = time.monotonic()
        with pytest.raises(MotionError) as e:
            link.measure_wall()
        note(f"MEASURE_WALL, no striker at all: refused after {time.monotonic() - t0:.2f} s")
        assert motion.classify(e.value) == "refused:E_WALL_COUNT" and e.value.code == "E_WALL_COUNT"
        assert link.wall_columns == 0 and link.wall.columns == 2
    finally:
        rig.board.striker = striker


def test_home_from_the_far_end_of_the_widest_wall_ends_inside_its_time_limit(rig, link):
    rig.stand(x=875.0, y=118.0, z=-144.0)                        # four columns, the lift sunk, the cup far out
    t0 = time.monotonic()
    link.home()
    took = time.monotonic() - t0
    note(f"HOME from (875, 118, -144): {took:.1f} s of {motion.timeout_s('home'):.0f}")
    assert rig.mm == (0.0, 0.0, -1.0)
    assert took * 1.25 < motion.timeout_s("home")


@pytest.mark.parametrize("what, kind", [
    ("before HOME", motion.NOT_HOMED), ("head down", "refused:E_HEAD_DOWN"), ("no such pocket", "refused:E_UNKNOWN_POCKET"),
    ("switch never trips", "no_trigger"), ("switch already pressed", "triggered_prior"), ("cover off", motion.COVER_OPEN),
    ("home switch dead", "home_failed")])
def test_the_firmware_s_errors_arrive_as_the_service_reads_them(rig, link, what, kind):
    p = TOP.pocket_id
    if what == "before HOME":
        link.firmware_restart()
        assert until(lambda: link.state == motion.STARTUP, 5) and until(lambda: link.state == motion.READY, 30)
    elif what != "cover off":
        link.goto_pocket(p)
    if what == "head down":
        link.touch()
    if what == "switch never trips":
        rig.board.floor = -10 ** 6
    if what == "switch already pressed":
        rig.board.floor = 0
    if what == "cover off":
        rig.board.cover_open = 1
        assert until(lambda: link.cover_open, 5)
    command = {"no such pocket": lambda: link.goto_pocket(99), "switch never trips": link.touch, "switch already pressed": link.touch,
               "home switch dead": link.home}.get(what, lambda: link.goto_pocket(p))
    if what == "home switch dead":                               # the lift's: it stands 200 mm under where it says it is
        rig.stand(z=-500.0)
    with pytest.raises(MotionError) as e:
        command()
    err = motion.HomeFailed(e.value) if what == "home switch dead" else e.value
    note(what, "->", motion.text(e.value).splitlines()[0])
    assert not isinstance(e.value, motion.LinkError) and motion.classify(err) == kind
    assert e.value.code == (kind.split(":")[1] if ":" in kind else None), "a macro's name, and only that, is a code (T-0407)"
    assert link.state == motion.READY
    if what == "home switch dead":
        assert not link.homed
        rig.stand(z=-20.0)
    rig.board.cover_open = 0
    assert until(lambda: not link.cover_open, 5)


# ---- from another thread while a command runs ---------------------------------------------------------------------

def test_every_read_a_request_makes_answers_while_a_command_runs(rig, link):
    reads = {"homed": lambda: link.homed, "state": lambda: link.state, "shutdown_message": lambda: link.shutdown_message,
             "cover_open": lambda: link.cover_open, "wall_columns": lambda: link.wall_columns, "last_probe_z": lambda: link.last_probe_z,
             "offsets": lambda: link.offsets, "level_dz": lambda: link.level_dz,
             "vacuum_ok": link.vacuum_ok, "tray_seated": lambda: link.tray_seated(10)}
    count = Running(link.measure_wall)
    assert until(lambda: rig.moving(0.1), 5)
    worst = dict.fromkeys(reads, 0.0)
    asked = 0
    end = time.monotonic() + 20

    def ask_all() -> None:
        nonlocal asked
        while time.monotonic() < end:
            for name, read in reads.items():
                t0 = time.monotonic()
                read()
                worst[name] = max(worst[name], time.monotonic() - t0)
                asked += 1
    asking = [Running(ask_all) for _ in range(3)]                # three requests at once
    for a in asking:
        assert a.join(30).err is None
    assert count.thread.is_alive(), "the count ended first: nothing was shown"
    note(f"{asked} reads from three threads during MEASURE_WALL; the longest:",
         ", ".join(f"{n} {s * 1000:.0f} ms" for n, s in worst.items()))
    assert max(worst.values()) < READ_S
    assert count.join(120).err is None and link.wall_columns == 3


def test_an_emergency_stop_from_another_thread_cuts_a_move_short_and_fails_its_command(rig, link):
    link.measure_wall()
    link.goto_pocket(FAR.pocket_id)
    link.grip()
    assert until(lambda: rig.board.out[PUMP], 2)
    move = Running(link.park)
    assert until(lambda: rig.moving(0.05) > 50 and rig.mm[0] < FAR.xy[0] - 60, 5), "not moving"
    t0 = time.monotonic()
    link.emergency_stop()
    answered = time.monotonic()
    assert until(lambda: not rig.moving(0.01), 2, 0)
    still = time.monotonic()
    x = rig.mm[0]
    move.join(5)
    note(f"stop answered in {(answered - t0) * 1000:.0f} ms, no step after {(still - t0) * 1000:.0f} ms, the command failed after "
         f"{(move.ended - t0) * 1000:.0f} ms; stopped at X {x} on the way from {FAR.xy[0]} to 0")
    assert 5 < x < FAR.xy[0] - 60
    assert isinstance(move.err, MotionError) and not isinstance(move.err, motion.LinkError)
    assert "Shutdown due to webhooks request" in motion.text(move.err)
    assert until(lambda: not rig.board.out[PUMP], 2) and link.state == "shutdown" and not rig.moving(1.0)
    with pytest.raises(MotionError):
        link.home()
    assert not rig.moving(1.0) and rig.mm[0] == x


# ---- the service's own machine on it ------------------------------------------------------------------------------

class Recorder:
    """The client, with the restarts it is asked for written down."""
    def __init__(self, inner):
        object.__setattr__(self, "inner", inner)
        object.__setattr__(self, "sent", [])

    def __getattr__(self, name):
        if name in ("restart", "firmware_restart"):
            self.sent.append(name)
        return getattr(self.inner, name)


def machine_on(rig) -> tuple[Machine, Recorder]:
    m = Recorder(client(rig))
    machine = Machine(m, pause=time.sleep)
    assert machine.state == "IDLE", (machine.state, machine.fault, machine.fault_message)
    return machine, m


def uncounted(m) -> Machine:
    """The service's machine without its 49 s count, for the tests that restart the firmware again and again."""
    def announce(machine):
        machine._measure_wall = lambda job_id=None: setattr(machine, "wall_known", True)
    machine = Machine(m, pause=time.sleep, announce=announce)
    assert machine.state == "IDLE", (machine.state, machine.fault, machine.fault_message)
    return machine


@pytest.fixture
def machine(rig, link):
    machine, m = machine_on(rig)
    yield machine, m
    m.close()


def test_the_service_s_machine_starts_counts_and_touches(rig, machine):
    machine, _ = machine
    assert machine.wall_known and machine.wall_travel == pytest.approx(654.0, abs=0.5)
    assert machine._probe(TOP.pocket_id) == pytest.approx(0.0, abs=0.05)      # mm above the floor, by the service's floor table
    rig.board.floor = round(FLOOR_MM[0] * PER_MM[2])
    assert machine._probe(LOW.pocket_id) == pytest.approx(0.0, abs=0.05)


@pytest.mark.parametrize("after", [0.0, 0.5, 1.0, 1.5, 2.0, 4.0])
def test_stop_now_while_the_firmware_restarts_ends_in_stopped_and_nothing_moves(rig, link, after):
    """T-0359: there may be no Klipper to stop."""
    m = Recorder(client(rig))
    machine = uncounted(m)
    try:
        machine.stop()
        assert (machine.state, machine.fault) == ("FAULT", "stopped")
        steps = rig.board.steps
        found = {}

        def press() -> None:                                     # the request's thread; this one is the machine's
            assert until(lambda: "firmware_restart" in m.sent, 5, 0.005)
            time.sleep(after)
            found["klipper"] = rig.klipper_says().get("state", "no Klipper")
            t0 = time.monotonic()
            found["err"] = machine.stop_now()
            found["took"] = time.monotonic() - t0
        pressed = Running(press)
        machine.fault_cleared()
        assert pressed.join(15).err is None
        machine.settle_stop(found["err"])
        note(f"{after:.2f} s after the restart was asked for: Klipper was {found['klipper']!r}, the stop took {found['took']:.2f} s")
        assert found["err"] is None
        assert (machine.state, machine.fault) == ("FAULT", "stopped")
        assert not rig.moving(3.0)
        moved = rig.board.steps - steps
        assert moved == 0 or found["klipper"] == "ready", f"{moved} steps"  # ready: recovery's HOME may have begun, and was cut
        assert m.state in ("shutdown", "error")
        machine.fault_cleared()                                  # and the person's next answer brings it back
        assert machine.state == "IDLE", (machine.fault, machine.fault_message)
    finally:
        m.close()


# The table of ICD-03 section 3 (c): what happened to the board while it was unplugged, and what the service then has to send.
RETURNS = [
    ("kept its power", ["firmware_restart", "restart"], ["restart"]),
    ("had shut down", ["firmware_restart", "firmware_restart"], ["restart", "firmware_restart"]),
    ("lost its power", ["firmware_restart"], ["restart"]),
]


@pytest.mark.parametrize("early", [False, True], ids=["cleared-once-back", "cleared-too-early"])
@pytest.mark.parametrize("board, sent, sent_early", RETURNS, ids=[r[0].replace(" ", "-") for r in RETURNS])
def test_a_board_that_comes_back_is_recovered_with_the_restarts_icd03_lists(rig, link, board, sent, sent_early, early):
    m = Recorder(client(rig))
    machine = uncounted(m)
    try:
        if board == "had shut down":                             # by itself, with the cable already out
            link.emergency_stop()
        rig.cable_out()
        if board == "lost its power":
            rig.board_off()
        assert until(lambda: m.state == "shutdown", 60), m.state
        machine._recover(err=MotionError(None, "the board went away"))
        assert (machine.state, machine.fault) == ("FAULT", "shutdown")
        note("the fault says:", machine.fault_message.splitlines()[0])
        if early:
            t0 = time.monotonic()
            machine.fault_cleared()
            note(f"cleared with the cable out: back in {machine.fault} after {time.monotonic() - t0:.0f} s: "
                 f"{machine.fault_message.strip().splitlines()[0]}")
            assert (machine.state, machine.fault) == ("FAULT", "shutdown") and motion.NO_BOARD in machine.fault_message
        if board == "lost its power":
            rig.board_on()
        rig.cable_in()
        m.sent.clear()
        t0 = time.monotonic()
        machine.fault_cleared()
        note(f"{board}, {'too early first' if early else 'once back'}: {', '.join(m.sent)}; {time.monotonic() - t0:.0f} s to {machine.state}")
        assert machine.state == "IDLE", (machine.fault, machine.fault_message)
        assert m.sent == (sent_early if early else sent)
    finally:
        m.close()


# ---- Moonraker itself ---------------------------------------------------------------------------------------------

def test_moonraker_restarted_under_a_command_is_no_answer_and_the_client_comes_back_by_itself(rig, link):
    link.measure_wall()
    move = Running(lambda: link.goto_pocket(FAR.pocket_id))
    assert until(lambda: rig.moving(0.05) > 50, 5)
    rig.stop("moonraker", 15)
    assert isinstance(move.join(10).err, motion.LinkError) and motion.fault_cause(move.err) == "link_lost"
    with pytest.raises(motion.LinkError):
        link.homed
    t0 = time.monotonic()
    rig.moonraker_on()
    seen = []

    def state():
        try:
            seen.append(link.state)
        except motion.LinkError:
            seen.append("no answer")
        return seen[-1] == motion.READY
    assert until(state, 30)
    note(f"after Moonraker was started: {' '.join(dict.fromkeys(seen))} in {time.monotonic() - t0:.1f} s")
    assert set(seen) <= {"no answer", "startup", "ready"}
    assert link.homed and link.wall_columns == 3                 # Klipper never stopped
    assert until(lambda: not rig.moving(0.3), 10)
    link.park()


def test_a_stop_pressed_as_moonraker_comes_back_still_stops_a_klipper_that_moves(rig, link):
    count = Running(link.measure_wall)                           # moves for 49 s
    assert until(lambda: rig.moving(0.1), 5)
    rig.stop("moonraker", 15)
    count.join(10)
    assert rig.moving(1.0), "Klipper goes on with the command when Moonraker ends"
    rig.moonraker_on()
    t0 = time.monotonic()
    link.emergency_stop()                                        # no socket yet, then no Klipper behind it
    note(f"the stop landed {time.monotonic() - t0:.1f} s after Moonraker was started")
    assert until(lambda: not rig.moving(0.05), 1) and not rig.moving(1.0)
    assert until(lambda: link.state == "shutdown", 5)


@pytest.mark.parametrize("silent", ["moonraker", "klipper"])
def test_no_answer_ends_at_the_limit_for_a_command_a_read_and_a_stop(rig, link, silent):
    quick = client(rig, timeout_s=lambda name: 2.0 if name in motion.COMMANDS_LINKED else 1.0)
    assert quick.homed
    rig.freeze(silent)
    try:
        for name, call, limit in (("park", quick.park, 2.0), ("homed", lambda: quick.homed, 1.0), ("emergency_stop", quick.emergency_stop, 1.0)):
            t0 = time.monotonic()
            with pytest.raises(motion.LinkError) as e:
                call()
            assert limit <= time.monotonic() - t0 < limit + 0.5 and "TimeoutError" in str(e.value) and e.value.command == name
    finally:
        rig.thaw(silent)
    time.sleep(3)
    assert until(lambda: quick.state in ("shutdown", "error"), 30)        # the stop that was asked for did arrive, late
    quick.close()
