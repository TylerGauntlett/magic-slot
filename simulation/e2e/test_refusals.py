"""Refusals and Klipper errors end to end, and the carried-card travel rule (T-0195).

Until T-0195 every command in every recorded stream was one the twin carried out, so the Klipper replay
(`simulation/klipper/replay.py`) showed only that the firmware accepts what the twin accepts. Each scenario here makes
the twin refuse a command with an ICD-03 section 3 (a) name, asserts that name and that nothing moved, and leaves the
command in the scenario's stream as `_SIM_STEP N=<n> TWIN=E_…`. The replay then fails unless Klipper with
`machine.cfg` refuses the same command with the same name. Afterwards the service files more cards and the catalog is
checked against the twin, so a refusal is shown to leave the machine and the service usable.

Which refusals a healthy service meets, and which only a wrong command can produce:

* **Met by a healthy service**: `E_NOT_HOMED` (the idle timeout released the motors; a probe failed and left the
  lift's frame shifted) and `E_WALL_COUNT` (the end cap is off, so `MEASURE_WALL` finds no striker). The service
  meets `E_WALL_COUNT` itself here, through its own wall count. It never sends a motion command unhomed, so
  `E_NOT_HOMED` is sent through its link by the harness, as a job would that raced the idle timeout.
* **Only from a wrong command** (a service bug, or a calibration job's mistake): `E_UNKNOWN_POCKET`,
  `E_BAD_PARAMETER`, `E_NOT_AT_POCKET`, `E_HEAD_DOWN`, `E_CARD_HELD`. The harness sends each through the service's
  own `motion.Link`, as a job with that bug would, so the stream holds exactly what Moonraker would have been sent.
* **Met when a person opens a cover**: `E_COVER_OPEN` (T-0229: the twin has the cover loop; the replay opens Klipper's
  with `_SIM_BUTTON`). Every motor command refuses it first; after the loop closes, `E_NOT_HOMED` until `HOME`.
* **Not reachable by any command the service has**: `E_REACH_LIMIT`, the answer to an extra reach only machine.cfg's
  internal `_GOTO` takes. `simulation/klipper/test_macros.py` sends the twin and Klipper the same lines (T-0367).

Every number here is from the `[assumed]` twin (`simulation/twin/params.py`); nothing is measured on a machine.
"""
import pytest

import movetime as M
from harness import P, World, printings_for
from pickplace import Stop
from test_e2e import as_full_as_the_mvp, filed_world, settled
from twin import MotionError

QUIET = P.FaultRates()          # no random faults: each scenario forces exactly the one it is about


def refused(call, *args, **kwargs) -> str:
    """Send one command through the service's link; it must be refused. Returns the `E_` name."""
    with pytest.raises(MotionError) as err:
        call(*args, **kwargs)
    assert err.value.code, f"refused without an E_ name: {err.value}"
    return err.value.code


def where(twin) -> tuple:
    """Everything a refusal must leave as it was (ICD-03 section 3 a: refused before anything moves)."""
    return (twin.x_mm, twin.y_mm, twin.level, twin.down, twin.at, twin.at_station, twin.pump, twin.homed,
            round(twin.clock_s, 6) if hasattr(twin, "clock_s") else None)


def carry_on(world: World, n: int, seed: int) -> None:
    """The service files `n` more cards after the refusals (homing first if it has to), and the catalog holds."""
    assert world.file(printings_for(n, seed)) == n
    settled(world)


# ---- refusals only a wrong command produces ------------------------------------------------------------------------

def test_wrong_commands_are_refused_with_the_firmwares_names_and_nothing_moves(columns):
    """Each wrong command is refused with the name machine.cfg gives it, in machine.cfg's order, and leaves the head,
    the cup and the pump where they were. The replay checks Klipper refuses each the same way."""
    world = filed_world(columns, 31, QUIET, cards=as_full_as_the_mvp(20, columns))
    link, twin = world.m.twin, world.twin
    beyond = twin.wall.positions + 1                         # no such grid position on this wall
    pocket = min(world.storage, key=world.m._count)
    other = max(world.storage, key=world.m._count)
    link.goto_pocket(pocket)
    cases = [
        ("E_UNKNOWN_POCKET", link.goto_pocket, (beyond,), {}),
        ("E_UNKNOWN_POCKET", link.set_pocket_offset, (beyond, 0.0, 0.0), {}),
        ("E_BAD_PARAMETER", link.set_pocket_offset, (pocket, P.MAX_POCKET_OFFSET_MM + 1.0, 0.0), {}),
        ("E_BAD_PARAMETER", link.touch, (), {"samples": 0}),
        ("E_BAD_PARAMETER", link.touch, (), {"expect": 5.0}),          # above travel height (Z is negative going down)
    ]
    for want, call, args, kwargs in cases:
        before = where(twin)
        assert refused(call, *args, **kwargs) == want, (call, args, kwargs)
        assert where(twin) == before
    assert twin.offsets.get(pocket, (0.0, 0.0)) == (0.0, 0.0)          # the refused offset was not stored

    link.touch()                                             # the head is down on the stack
    before = where(twin)
    assert refused(link.goto_pocket, other) == "E_HEAD_DOWN"
    assert refused(link.goto_station) == "E_HEAD_DOWN"
    assert where(twin) == before
    link.lift()

    link.goto_station()                                      # the station has no floor to touch
    before = where(twin)
    assert refused(link.touch) == "E_NOT_AT_POCKET"
    assert where(twin) == before

    link.goto_pocket(pocket)
    link.grip()                                              # pump on in the air over an empty-handed cup
    before = where(twin)
    assert refused(link.measure_wall) == "E_CARD_HELD"
    assert where(twin) == before
    link.release()
    assert not twin.held
    carry_on(world, 4, 310)


# ---- refusals a healthy service meets ------------------------------------------------------------------------------

def test_unhomed_motion_is_refused_after_the_idle_timeout_and_after_a_failed_probe(columns):
    """The idle timeout released the motors: a move is refused `E_NOT_HOMED`. Homed again, a probe fails (no trigger):
    the lift's frame stays shifted and every move is refused `E_NOT_HOMED` until `HOME`, though the axes still read homed
    (machine.cfg, finding T-0109)."""
    from twin import NO_TRIGGER                              # noqa: PLC0415
    world = filed_world(columns, 32, QUIET, cards=as_full_as_the_mvp(10, columns))
    link, twin = world.m.twin, world.twin
    pocket = min(world.storage, key=world.m._count)
    twin.wait(P.IDLE_TIMEOUT_S + 1.0)
    assert not twin.homed
    assert refused(link.goto_pocket, pocket) == "E_NOT_HOMED"
    assert refused(link.lift) == "E_NOT_HOMED"
    link.home()
    link.goto_pocket(pocket)
    twin.fail_next("touch", NO_TRIGGER)
    with pytest.raises(MotionError):
        link.touch()
    assert twin.homed and twin.probe_locked
    before = where(twin)
    assert refused(link.lift) == "E_NOT_HOMED"
    assert refused(link.goto_station) == "E_NOT_HOMED"
    assert where(twin) == before
    link.home()
    carry_on(world, 3, 320)


def test_a_wall_with_its_end_cap_off_is_refused_and_counted_once_it_is_back(columns):
    """A person has the end cap off when the service starts. Its `MEASURE_WALL` after `HOME` finds no striker within
    four columns' travel plus the margin: the firmware refuses `E_WALL_COUNT`, the service stops in `FAULT`
    (`wall_count`) before any card moves. The cap goes back, the person says so, recovery counts the wall and filing
    carries on."""
    world = World(faults=QUIET, seed=33, columns=columns, end_cap=False)
    assert world.m.state == "FAULT" and world.m.fault == "wall_count" and not world.m.wall_known
    assert world.twin.wall_travel_mm is None and world.events("measure_wall") == 1
    world.person.fill_feed(printings_for(3, 330))
    dst, alt = world.filing_pockets()
    with pytest.raises(Stop) as stop:                        # no card moves while the wall is uncounted
        world.m.intake(dst, alt)
    assert stop.value.kind == "busy" and world.m.state == "FAULT"
    assert not world.twin.pump and not world.twin.held
    world.twin.wall_closed = True
    world.person.attend()
    assert world.m.state == "IDLE" and world.m.wall_known
    for _ in range(3):
        dst, alt = world.filing_pockets()
        world.m.intake(dst, alt)
    settled(world)



# ---- the wall's count after a restart (T-0245; machine.cfg since T-0223, ICD-03 section 2 `_CC.wall_columns`) ---------

NOT_MEASURED = "beyond the starter: the wall is not measured, MEASURE_WALL first"   # machine.cfg `_GOTO`'s own text


def test_a_restarted_firmware_holds_every_move_to_the_starter_until_the_wall_is_counted_again(columns):
    """machine.cfg forgets `_CC.wall_columns` whenever Klipper starts again (a power cut, `FIRMWARE_RESTART`) and then
    holds `GOTO_POCKET` and `CAL_TOUCH` to the two-column starter's wall until `MEASURE_WALL` counts it. After each kind
    of restart the harness sends, through the service's own link, a move to a pocket past the starter before the count:
    the twin refuses it with machine.cfg's name and nothing moves, and the replay holds Klipper to the same refusal on
    the same line (`_SIM_RESTART` puts Klipper where the twin went). A starter pocket is reached meanwhile; after
    `MEASURE_WALL` the far pocket is too. Then the service, which reads the count as 0, counts the wall itself before
    its next cycle and files on. On a two-column wall the starter is the whole wall: nothing is past it."""
    world = filed_world(columns, 35, QUIET, cards=as_full_as_the_mvp(20, columns))
    link, twin = world.m.twin, world.twin
    assert twin.wall_columns == columns
    near = min(p for p in world.storage if twin.pockets[p].column < P.COLUMNS_MIN)
    far = [p for p in world.storage if twin.pockets[p].column >= P.COLUMNS_MIN]
    assert bool(far) is (columns > P.COLUMNS_MIN)
    counts = world.events("measure_wall")

    for restart in (twin.power_loss, link.firmware_restart):
        restart()
        assert twin.wall_columns == 0 and not twin.homed
        link.home()
        assert twin.wall_columns == 0                                       # HOME does not count
        for pocket in far[:1] + far[-1:]:
            before = where(twin)
            with pytest.raises(MotionError) as err:
                link.goto_pocket(pocket)
            assert err.value.code == "E_UNKNOWN_POCKET" and NOT_MEASURED in str(err.value)
            assert refused(link.cal_touch, pocket, 0.0, 0.0) == "E_UNKNOWN_POCKET"  # CAL_TOUCH as GOTO_POCKET (machine.cfg since T-0224; twin T-0229)
            assert where(twin) == before
        link.goto_pocket(near)                                              # the starter is reached uncounted
        assert twin.at == near
        link.park()

    link.measure_wall()
    assert twin.wall_columns == columns
    for pocket in far[:1] + far[-1:]:
        link.goto_pocket(pocket)
        assert twin.at == pocket
    link.park()

    twin.power_loss()                                                       # and once more, for the service to meet
    assert twin.wall_columns == 0
    carry_on(world, 4, 350)
    assert twin.wall_columns == columns and world.events("measure_wall") >= counts + 2


# ---- the carried-card travel rule (T-0195 amendment, from T-0122's review) ------------------------------------------

def test_an_open_cover_refuses_every_motor_command_first_and_the_service_homes_and_counts_after(columns):
    """A person lifts a lid while the head is over a pocket (T-0229; ICD-03 section 1 "The cover loop"). Every command
    that moves a motor is refused `E_COVER_OPEN` before anything else, the head stays, the lights still answer. The lid
    goes back: `E_NOT_HOMED` until the service's `cover_closed` homes and counts the wall again; filing carries on. The
    replay opens and closes Klipper's own loop at the same points, so machine.cfg refuses each the same way."""
    world = filed_world(columns, 34, QUIET, cards=as_full_as_the_mvp(10, columns))
    link, twin = world.m.twin, world.twin
    pocket = max((p for p in world.storage if world.m._count(p)), key=lambda p: twin.pockets[p].xyz[0])
    link.goto_pocket(pocket)
    twin.open_cover()
    world.m.cover_opened()
    before = where(twin)
    for name, args in (("home", ()), ("park", ()), ("goto_pocket", (pocket,)), ("goto_station", ()), ("touch", ()),
                       ("lift", ()), ("cal_touch", (pocket, 0.0, 0.0)), ("tray_release", (world.m.output,)),
                       ("measure_wall", ())):
        assert refused(getattr(link, name), *args) == "E_COVER_OPEN", name
    assert where(twin) == before and twin.wall_columns == 0
    link.lights(True)
    link.lights(False)
    twin.close_cover()
    assert refused(link.goto_pocket, pocket) == "E_NOT_HOMED"
    world.m.cover_closed()
    assert world.m.state == "IDLE" and world.m.wall_known and twin.wall_columns == columns and twin.x_mm == 0.0
    assert "_SIM_BUTTON BUTTON=cover_loop STATE=1" in world.stream.text()
    carry_on(world, 4, 340)


def test_a_carried_card_never_crosses_the_track_forward_of_the_line(columns):
    """ADR-0016 Amendment 1: with the pump on, the track and the lift move only with the cup at or behind
    `movetime.RULE_LINE_Y_MM`. A retrieval digs, delivers and restores across columns and levels with cards on the cup;
    every track or lift move the twin made with the pump on is checked against the line (`Twin.carry_track_ys`, ground
    truth). The firmware's path is the same function (`sim-klipper`, finding T-0122)."""
    world = filed_world(columns, 34, QUIET, cards=as_full_as_the_mvp(150, columns))
    deep = max(world.storage, key=world.m._count)
    rows = world.m.db.execute("SELECT card_id FROM placement WHERE pocket_id = ? ORDER BY position", (deep,)).fetchall()
    assert len(rows) >= 3
    assert world.retrieve(rows[0][0]) is not None                       # the bottom card: everything above it is dug
    ys = world.twin.carry_track_ys
    assert len(ys) >= 10, "too few carried moves to show the rule"
    assert max(ys) <= M.RULE_LINE_Y_MM + 1e-9, f"a carried card crossed the track {max(ys) - M.RULE_LINE_Y_MM:.2f} mm forward of the line"
    settled(world)


def test_the_travel_rule_check_fails_a_path_that_breaks_the_rule(columns, monkeypatch):
    """The check in `settled` is not vacuous: with the twin's path planner told to ignore the pump (as a firmware that
    forgot the rule would move), the same retrieval carries a card across the track forward of the line, and the check
    fails. Only the path's corners change; the clock is the planner's as before."""
    real = M.travel_path
    monkeypatch.setattr(M, "travel_path", lambda a, b, carrying=False, **kw: real(a, b, carrying=False, **kw))
    world = filed_world(columns, 34, QUIET, cards=as_full_as_the_mvp(150, columns))
    deep = max(world.storage, key=world.m._count)
    bottom = world.m.db.execute("SELECT card_id FROM placement WHERE pocket_id = ? ORDER BY position", (deep,)).fetchone()[0]
    world.retrieve(bottom)
    with pytest.raises(AssertionError, match="forward of the line"):
        settled(world)
