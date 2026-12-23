"""The twin by itself: commands, signals, and each fault. Run: python3 -m pytest simulation/twin

Every test names its layout (T-0091): the enclosed machine, except the two at the end of the layout section, which
are pinned to the open wall on purpose and go when `P.OPEN_WALL_LAYOUT` goes."""
import re
from pathlib import Path

import pytest

import movetime as M
import params as P
from twin import MotionError, Twin, default_pockets

T = P.CARD_THICKNESS_MM
L = P.ENCLOSED_LAYOUT
OPEN = P.OPEN_WALL_LAYOUT
A, B = 15, 25                    # two storage pockets on the bottom level, in both layouts


def quiet(**faults):
    """A twin with exact touch heights, so tests can compare heights with ==."""
    return Twin(params=P.Params(faults=P.FaultRates(**faults), touch_noise_mm=0.0, place_error_mm=0.0), layout=L)


def loaded(n=3, **faults):
    t = quiet(**faults)
    t.load(A, [f"p{i}" for i in range(n)])
    t.home(); t.measure_wall()    # counted, as the service does after HOME: else the firmware holds moves to the starter (T-0245)
    return t


def pick(t, pocket):
    t.goto_pocket(pocket); t.touch(); t.grip(); t.lift()


def place(t, pocket):
    t.goto_pocket(pocket); h = t.touch(); t.release(); t.lift()
    return h


def look(t):
    """What the camera reads: the enclosed machine sees a card only over the station with the lights on."""
    t.goto_station(); t.lights(True)
    seen = t.visible_printing()
    t.lights(False)
    return seen


# ---- layout ------------------------------------------------------------------------------------

def test_no_layout_means_the_default_layout():
    """Holds whichever layout `DEFAULT_LAYOUT` names; conftest.py runs every test under both."""
    assert Twin().layout is P.DEFAULT_LAYOUT
    assert [p.pocket_id for p in default_pockets()] == [p.pocket_id for p in default_pockets(layout=P.DEFAULT_LAYOUT)]
    assert set(Twin().pockets) == {p.pocket_id for p in default_pockets()}


def test_pocket_outside_travel_is_rejected():
    pockets = default_pockets(layout=L)
    pockets[0].col = 9                                       # a tenth column: 73 + 9 x 72 = 721 mm, beyond 649 mm of track
    with pytest.raises(ValueError, match="outside axis travel"):
        Twin(pockets, layout=L)


# Pinned to the open wall (ADR-0003) on purpose. `software/service` (lane `app`) still runs on it until T-0092, so its
# two behaviours the enclosed machine does not have stay under test here. Delete these two with `OPEN_WALL_LAYOUT`.

def test_open_wall_layout_is_the_wall_of_adr_0003():
    pockets = default_pockets(layout=OPEN)
    assert len(pockets) == 36
    roles = [p.role for p in pockets]
    assert roles.count("storage") == 31                      # 36 less the five reserved pockets     
    assert sorted(r for r in roles if r != "storage") == ["input", "output", "reject", "scratch", "scratch"]
    assert not OPEN.station and not OPEN.trays and Twin(layout=OPEN).trays == {}
    assert max(p.xyz[0] for p in pockets) == P.TRAVEL_X_MM   # same grid as the enclosed machine: 73 + 8 x 72 = 649 mm


def test_open_wall_camera_sees_a_held_card_wherever_it_is():
    t = Twin(params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0), layout=OPEN)
    t.load(A, ["p0", "p1"]); t.home()
    pick(t, A)
    assert t.visible_printing() == "p1"                      # no station, no lights: the stand-in from before T-0063
    with pytest.raises(MotionError) as e:
        t.goto_station()
    assert e.value.code == "E_UNKNOWN_POCKET"


# ---- pick and place ----------------------------------------------------------------------------

def test_pick_takes_the_top_card_and_seals():
    t = loaded(3)
    assert not t.vacuum_ok()
    pick(t, A)
    assert [c.printing for c in t.held] == ["p2"]
    assert t.printings()[A] == ["p0", "p1"]
    assert t.vacuum_ok() and t.visible_printing() is None    # over the pocket the camera sees nothing
    assert look(t) == "p2"


def test_place_puts_the_card_on_top_and_vents():
    t = loaded(3)
    t.load(B, ["q0"])
    pick(t, A)
    assert place(t, B) == pytest.approx(2 * T)               # one card there plus the one on the cup
    assert t.printings()[B] == ["q0", "p2"]                  # bottom first: position 0 is the bottom (ICD-05)
    assert not t.held and not t.vacuum_ok()


def test_touch_reports_stack_height():
    t = loaded(3)
    t.goto_pocket(A)
    assert t.touch() == pytest.approx(3 * T)
    t.lift()
    t.goto_pocket(B)
    assert t.touch() == 0.0                                  # empty pocket: the floor


def test_lift_without_pump_takes_nothing():
    t = loaded(3)
    t.goto_pocket(A); t.touch(); t.lift()
    assert not t.held and len(t.pockets[A].stack) == 3


def test_stacks_have_the_shape_of_icd05_replay():
    t = loaded(2)
    assert t.stacks() == {A: [1, 2]}                         # pocket_id -> ids, bottom first, empty pockets omitted


def test_time_is_what_the_commands_take_and_time_by_adds_up_to_the_clock():
    t = loaded(3)
    home = t.clock_s                                                          # HOME, then MEASURE_WALL (T-0245)
    assert t.time_by["home"] == pytest.approx(M.home_s(levels_below_top=0))   # the twin starts parked on the top level (ICD-03 PARK)
    pick(t, A); place(t, B)
    a, b = t.pockets[A], t.pockets[B]
    card = M.card_move_s((*a.xyz[:2], a.level), (*b.xyz[:2], b.level), 3 * T, 0.0, start=(0.0, 0.0, P.BLOCKS_HIGH - 1))   # HOME ends on the top level
    assert t.clock_s - home == pytest.approx(card)
    assert sum(t.time_by.values()) == pytest.approx(t.clock_s)
    assert set(t.time_by) == {"home", "track", "touch", "grip", "lift", "release"}


def test_cards_are_conserved_whatever_happens():
    t = Twin(params=P.Params(faults=P.FaultRates(missed=0.2, double=0.2, jam=0.2), seed=3), layout=L)
    t.load(A, [f"p{i}" for i in range(60)])
    t.home(); t.measure_wall()
    for i in range(200):
        pick(t, A if i % 2 == 0 else B)
        place(t, B if i % 2 == 0 else A)
        for p in (A, B):
            t.clear_jam(p, "top")
        assert t.count() == 60
    assert {e[0] for e in t.events} >= {"pick", "place", "missed", "double", "jam"}


# ---- refused commands --------------------------------------------------------------------------

def test_motion_before_homing_is_refused():
    t = quiet()
    with pytest.raises(MotionError) as e:
        t.goto_pocket(A)
    assert e.value.code == "E_NOT_HOMED"


def test_travel_with_the_head_down_is_refused():
    t = loaded(1)
    t.goto_pocket(A); t.touch()
    with pytest.raises(MotionError) as e:
        t.goto_pocket(B)
    assert e.value.code == "E_HEAD_DOWN"


def test_goto_pocket_checks_the_id_before_the_head_as_machine_cfg_does():
    """`_GOTO`'s order (T-0279): an id no wall has is `E_UNKNOWN_POCKET` even with the head down, and so are the photo
    station's two positions (T-0313); one a wider wall has, or the last one, is `E_HEAD_DOWN` first. Unhomed comes before all."""
    t = loaded(1)
    t.goto_pocket(A); t.touch()
    for pocket_id, want in ((0, "E_UNKNOWN_POCKET"), (-1, "E_UNKNOWN_POCKET"), (49, "E_UNKNOWN_POCKET"),
                            (7, "E_UNKNOWN_POCKET"), (1, "E_UNKNOWN_POCKET the camera bay has no floor"),
                            (B, "E_HEAD_DOWN"), (48, "E_HEAD_DOWN")):
        with pytest.raises(MotionError) as e:
            t.goto_pocket(pocket_id)
        assert f"{e.value.code} {e.value.detail}".strip() == want, pocket_id
    t.power_loss()
    with pytest.raises(MotionError) as e:
        t.goto_pocket(49)
    assert e.value.code == "E_NOT_HOMED"


def _head_down(t, call, *args):
    t.goto_pocket(A); t.touch()
    return call, args


BARE_IN_MACHINE_CFG = {     # machine.cfg `action_raise_error("E_…")` with nothing after the name; the replay needs Klipper
    "goto_pocket, head down": ("E_HEAD_DOWN", lambda t: _head_down(t, t.goto_pocket, B)),
    "goto_station, head down": ("E_HEAD_DOWN", lambda t: _head_down(t, t.goto_station)),
    "park, head down": ("E_HEAD_DOWN", lambda t: _head_down(t, t.park)),
    "measure_wall, head down": ("E_HEAD_DOWN", lambda t: _head_down(t, t.measure_wall)),
    "touch in the well": ("E_NOT_AT_POCKET", lambda t: (t.touch, ())),
    "touch after goto_station": ("E_NOT_AT_POCKET", lambda t: (t.goto_station(), (t.touch, ()))[1]),
}


@pytest.mark.parametrize("case", BARE_IN_MACHINE_CFG)
def test_head_down_and_not_at_pocket_are_bare_as_in_machine_cfg(case):
    """T-0279: only CI's Klipper replay held these texts (T-0264). The twin's text is empty, and machine.cfg raises the
    name bare everywhere it raises it, so a change on either side fails here, with no Klipper."""
    want, setup = BARE_IN_MACHINE_CFG[case]
    t = loaded(1)
    call, args = setup(t)
    with pytest.raises(MotionError) as e:
        call(*args)
    assert (e.value.code, e.value.detail) == (want, "")
    cfg = (Path(P.__file__).parents[1] / "klipper" / "config" / "machine.cfg").read_text()
    raised = re.findall(r'action_raise_error\("(' + want + r'[^"]*)"', cfg)
    assert raised and set(raised) == {want}


def test_unknown_pocket_and_touch_while_parked_are_refused():
    t = loaded(1)
    with pytest.raises(MotionError) as e:
        t.goto_pocket(99)
    assert e.value.code == "E_UNKNOWN_POCKET"
    with pytest.raises(MotionError) as e:
        t.touch()
    assert e.value.code == "E_NOT_AT_POCKET"


# ---- faults ------------------------------------------------------------------------------------

def test_missed_pick_leaves_the_card_and_shows_no_vacuum():
    t = loaded(3)
    t.force_next("missed")
    pick(t, A)
    assert not t.held and len(t.pockets[A].stack) == 3
    assert not t.vacuum_ok()                                 # the one signal that reveals it
    assert t.events[-1][0] == "missed"


def test_double_pick_takes_two_and_looks_like_one():
    t = loaded(3)
    t.force_next("double")
    pick(t, A)
    assert [c.printing for c in t.held] == ["p1", "p2"]
    assert t.vacuum_ok()                                     # sealed: the sensor cannot tell (ADR-0002 D6)
    assert look(t) == "p1"                                   # the camera sees the lower card, not the top one
    t.goto_pocket(A)
    assert t.touch() == pytest.approx(3 * T)                 # back on the same stack: still 3 high
    t.release(); t.lift()
    assert t.printings()[A] == ["p0", "p1", "p2"]            # and the pair keeps its order when placed


def test_double_pick_shows_in_both_stack_heights():
    t = loaded(3)
    t.force_next("double")
    pick(t, A)
    assert place(t, B) == pytest.approx(2 * T)               # an empty pocket reads two cards high, not one
    t.goto_pocket(A)
    assert t.touch() == pytest.approx(1 * T)                 # the source is one card lower than expected


def test_double_pick_needs_two_cards():
    t = loaded(1)
    t.force_next("double")
    pick(t, A)
    assert len(t.held) == 1


def test_jam_lodges_the_card_in_the_mouth():
    t = loaded(3)
    pick(t, A)
    t.force_next("jam")
    assert place(t, B) == P.POCKET_MOUTH_MM                  # the switch triggers at the mouth, far too high
    assert not t.held and B not in t.stacks()
    assert [c.printing for c in t.pockets[B].lodged] == ["p2"]
    pick(t, B)                                               # nothing can be picked from a jammed pocket
    assert not t.held and not t.vacuum_ok()


def test_clearing_a_jam_by_hand():
    t = loaded(3)
    pick(t, A); t.force_next("jam"); place(t, B)
    t.clear_jam(B, "top")
    assert t.printings()[B] == ["p2"] and not t.pockets[B].lodged
    pick(t, A); t.force_next("jam"); place(t, B)
    assert [c.printing for c in t.clear_jam(B, "out")] == ["p1"]
    assert t.printings()[B] == ["p2"] and t.count() == 2     # the removed card has left the machine


def test_placing_into_a_full_pocket_jams():
    t = Twin(default_pockets(capacity=2, layout=L), P.Params(faults=P.FaultRates(), touch_noise_mm=0.0), layout=L)
    t.load(A, ["a", "b"]); t.load(B, ["x", "y"]); t.home(); t.measure_wall()
    pick(t, A)
    assert place(t, B) == P.POCKET_MOUTH_MM
    assert len(t.pockets[B].lodged) == 1


def test_position_error_beyond_the_lead_in_jams():
    t = Twin(params=P.Params(faults=P.FaultRates(), place_error_mm=10.0, lead_in_mm=0.01, touch_noise_mm=0.0), layout=L)
    t.load(A, ["a"]); t.home(); t.measure_wall()
    pick(t, A); place(t, B)
    assert t.events[-1][0] == "jam"


def test_release_in_the_air_drops_the_card():
    t = loaded(2)
    pick(t, A)
    t.goto_pocket(B); t.release()
    assert len(t.pockets[B].lodged) == 1                     # fell from the safe height: askew in the mouth
    pick(t, A)
    t.park(); t.release()
    assert len(t.lost) == 1 and t.count() == 2


def test_fault_rates_are_parameters_and_seeded():
    def run(seed):
        t = Twin(params=P.Params(faults=P.FaultRates(missed=0.25), seed=seed), layout=L)
        t.load(A, ["x"] * 80); t.home()
        for _ in range(400):
            pick(t, A); place(t, A)
        return [e[0] for e in t.events].count("missed")
    assert run(1) == run(1)                                  # same seed, same faults
    assert 70 <= run(1) <= 130                               # about a quarter of 400 attempts
    assert P.FaultRates() == P.FaultRates(0.0, 0.0, 0.0)     # the default machine is ideal


def test_force_next_rejects_unknown_fault():
    with pytest.raises(ValueError):
        quiet().force_next("fire")
