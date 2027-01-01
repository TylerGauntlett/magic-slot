"""A track motor that stalls in the middle of a job (T-0420; ICD-03 section 4, `STATE_MACHINE.md` section 15).

The wall is built off its drawing and calibrated by the service's own job. Then the cart jams in one track move of a job, drawn at
random: the motor loses whole pole pairs, the cart bridge turns, no command fails. Three ways it is found:

* **by a jam**: the card in the air when the motor stalls comes down off its pocket by all of it and lodges in the mouth, if that and the
  chance errors of its pick and its place come to more than the lead-in (T-0518). The person frees it and says so, and the service
  sends `HOME` before it checks the answer (T-0489), reads one stall more in `track_slips`, calibrates the whole wall inside the running job
  and ends it;
* **by the firmware's own look at the track** on every fifth level change with an empty cup (T-0494, T-0520), when nothing jams: every later
  card is picked as far off as it is set down, so it hangs off its cup by as much and goes in, however large the stall (T-0493), and a stall
  inside the lead-in shows as little. The service reads the count after that travel (T-0519) and calibrates before the next card, inside the job;
* **by a `HOME` nothing asked for**, when the job ends before the next look: the service sends one at the start of every job and after every 100
  cards (T-0489, T-0569), and the idle timeout homes too. The next job then calibrates before its first card.

The person here draws a front tray out to reach a card stuck in it, and takes a cover off for a jam anywhere else. With the tray no cover
opens, so only the answer makes the service send `HOME`; each stall is asked about once.

And one way it is not mended: the turned bridge leaves a bin past `SET_POCKET_OFFSET`'s 3.0 mm, so the service tries twice, ends the job
and waits; a person squares the bridge, has the wall calibrated and asks for the list again.

Every calibration, with the bridge as it was and as the jam left it, are in the stream, and real Klipper replays it. How many cards go
down before a stall is found is `stall_study.py`'s. How a real motor stalls is `[assumed]`: the test says what the software does then.
"""
import random

import as_built as B
import calibrate as C
import pytest

from harness import P, World, printings_for, track_moves
from test_e2e import a_deck, as_full_as_the_mvp, exactly, on_the_tray, settled

QUIET = P.FaultRates()          # no other fault: every jam below is the stall's
WORST_MM = 0.5                  # [derived from assumed] ICD-03 section 6 b step 5's bar, as test_wall_calibration.py
STATION_MM = 1.0                # [assumed] what the fitted station is held to there and in simulation/twin/test_calibration.py
BUILD_SEED = 4                  # a build every bin of which stays within 3.0 mm with the bridge turned 0.8 mm either way
BUILD_AT_THE_LIMIT = 1          # one bin is so far off that a turn to the left puts it past 3.0 mm
JAMS_FOR_SURE = 4               # pole pairs, 5.0 mm: past the 2.5 mm lead-in also when the pick's and the place's chance errors (0.75 mm each)
                                # both take from it (T-0518). Two pole pairs jam the card in the air in about 5 of 6 runs only
SEEDS = (1, 2)


def calibrated(columns: int, seed: int, build: int = BUILD_SEED) -> tuple[World, list]:
    """A wall off its drawing that the service has calibrated, with cards in it, and the list its later calibrations go into."""
    world = World(faults=QUIET, seed=seed, columns=columns, build=B.ASSUMED, build_seed=build)
    world.person.lids = "tray"
    m, asked = world.m, []
    assert m.calibrate_wall() is not None, m.calibration_error
    assert worst(world) <= WORST_MM
    world.file(printings_for(as_full_as_the_mvp(60, columns), seed))
    assert world.events("jam") == 0 and m.calibration_lost() is None
    real = m.calibrate

    def calibrate(pockets):
        asked.append(pockets)
        return real(pockets)
    m.calibrate = calibrate
    return world, asked


def worst(world: World) -> float:
    """Ground truth: how far the worst pocket is from where the cup comes down over it, a turned bridge included. The photo station has
    no floor to touch, so its place is fitted from two pockets and it has a bar of its own (ICD-03 section 6)."""
    twin, lever = world.twin, lambda row: P.BRIDGE_LEVER_REAR_MM + row * P.PITCH_Y_MM
    turned = {p: (dx + twin.bridge_turn_mm * lever(twin.wall.position(p)[1]) / lever(1), dy) for p, (dx, dy) in twin.offsets.items()}
    off = C.errors(twin, offsets=turned)
    assert off.pop(twin.layout.station[0]) <= STATION_MM
    return max(off.values())


def jams_somewhere(world: World, seed: int, card_moves: int, **stall) -> dict:
    """One of the job's track moves, drawn at random, stalls the motor. A card move makes at least two of them."""
    return track_moves(world, random.Random(f"{world.columns} {seed}").randrange(2 * card_moves), **stall)


@pytest.mark.parametrize("seed", SEEDS)
def test_a_track_that_stalls_in_a_list_is_calibrated_again_and_the_list_comes_out(columns, seed):
    """Four pole pairs and the bridge turned as far as a jam may turn it, with a card on the cup: 5.8 mm at the front row and 5.1 mm at the
    rear, past the 2.5 mm lead-in whatever the two visits' chance errors are (T-0518)."""
    world, asked = calibrated(columns, seed)
    deck = a_deck(world, seed)
    state = jams_somewhere(world, seed, world.estimate(deck)["moves"], pole_pairs=JAMS_FOR_SURE, carrying=True)
    answers = world.bring(deck)
    assert state["held"] and world.twin.bridge_turn_mm != 0 and world.stops.get("jammed", 0) == world.person.asked["jam"] == 1
    assert world.twin.track_slips == 1 and asked == [None], "one stall, one calibration, of the whole wall"
    assert (answers[-1]["state"], answers[-1]["stopped_because"]) == ("finished", "delivered") and len(answers) == 1
    assert world.m.calibration_lost() is None and worst(world) <= WORST_MM
    exactly(world, deck)
    settled(world)


NO_CARD_SHOWS = pytest.mark.parametrize("stall", [dict(pole_pairs=1, turn_mm=0.0), dict(pole_pairs=2, carrying=False)], ids=["small", "empty-cup"])


@NO_CARD_SHOWS
def test_a_stall_no_card_shows_is_found_by_the_firmwares_look_and_calibrated_inside_the_list(columns, stall):
    """The same two stalls as below, at any moment of the list (T-0520). Before the twin had the look, the list ended with nobody knowing."""
    world, asked = calibrated(columns, 7)
    deck = a_deck(world, 7)
    state = jams_somewhere(world, 7, world.estimate(deck)["moves"], **stall)
    asked_at, real = [], world.m.calibrate

    def calibrate(pockets):
        asked_at.append((world.events("place"), world.twin.track_slips, bool(world.twin.held)))
        return real(pockets)
    world.m.calibrate = calibrate
    answers = world.bring(deck)
    assert "held" in state and world.events("jam") == 0 and [a["stopped_because"] for a in answers] == ["delivered"]
    assert asked == [None] and world.twin.track_slips == 1 and world.twin.track_off_mm == 0.0
    (placed, slips, held), = asked_at
    assert placed < world.events("place") and slips == 1 and not held, "in the middle of the list, with nothing on the cup"
    assert world.m.calibration_lost() is None and worst(world) <= WORST_MM
    exactly(world, deck)
    settled(world)


def after_the_last_look(columns: int, seed: int) -> int:
    """The number of the list's first track move after its last look: the same list, run once with no stall."""
    world, _ = calibrated(columns, seed)
    state, look, last = track_moves(world), world.twin._look, []

    def looks():
        before = world.twin.track_looks
        look()
        if world.twin.track_looks > before:
            last[:] = [state["seen"]]
    world.twin._look = looks
    world.bring(a_deck(world, seed))
    return last[0]


@NO_CARD_SHOWS
def test_a_stall_after_the_last_look_is_found_by_the_idle_timeout_and_calibrated_before_the_next_card(columns, stall):
    """One pole pair, the bridge as it was: 1.25 mm, inside every lead-in. Or two and the bridge turned, with nothing on the cup (T-0493).
    Nothing jams and the list ends before the next look, so the cart still stands beside its pockets, and only the count of the lost steps tells."""
    world, asked = calibrated(columns, 7)
    deck = a_deck(world, 7)
    state = track_moves(world, after_the_last_look(columns, 7), **stall)
    assert world.bring(deck)[-1]["stopped_because"] == "delivered"
    exactly(world, deck)
    assert "held" in state and world.events("jam") == 0 and abs(world.twin.track_off_mm) == stall["pole_pairs"] * P.TRACK_POLE_PAIR_MM
    assert world.twin.track_slips == 0 and world.m.calibration_lost() is None and asked == [], "nobody knows"
    world.person.empty_tray(world.m.output)
    world.twin.wait(P.IDLE_TIMEOUT_S + 1.0)
    assert world.twin.track_slips == 1 and not world.twin.homed
    placed = world.events("place")
    real = world.m.calibrate

    def before_any_card(pockets):
        assert world.events("place") == placed
        return real(pockets)
    world.m.calibrate = before_any_card
    assert world.file(printings_for(3, 70)) == 3
    assert asked == [None] and world.events("jam") == 0 and worst(world) <= WORST_MM
    settled(world)


def test_a_bridge_turned_too_far_to_calibrate_waits_for_a_person_and_the_list_comes_out_afterwards(columns):
    world, asked = calibrated(columns, 3, build=BUILD_AT_THE_LIMIT)
    m, deck = world.m, a_deck(world, 3)
    jams_somewhere(world, 3, world.estimate(deck)["moves"], pole_pairs=JAMS_FOR_SURE, rightward=True, carrying=True)
    answer = world.ask(deck)
    assert world.twin.bridge_turn_mm == -P.BRIDGE_TURN_MM and world.twin.track_slips == 1
    assert (answer["state"], answer["stopped_because"]) == ("failed", "wall_uncalibrated") and asked == [None, None]
    assert m.calibration_lost()["waits_for_person"] and "3.0 mm" in m.calibration_error and not world.twin.held
    came = on_the_tray(world)
    world.twin.bridge_turn_mm = 0.0                                  # squared by hand; the list is asked for again, and what lies on the tray counts
    assert m.calibrate_wall() is not None and m.calibration_lost() is None and worst(world) <= WORST_MM
    assert came != deck and world.bring(deck)[-1]["stopped_because"] == "delivered" and world.twin.track_slips == 1
    exactly(world, deck)
    settled(world)
