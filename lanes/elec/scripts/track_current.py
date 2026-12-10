#!/usr/bin/env python3
"""Track motor current: run and hold, against the 17HS15-1504S1's 1.5 A rating and the heat under a printed floor (T-0179).

The track motor rides the cart upright, shaft down, its top face at Z_bin -3: 3 mm under the bins' printed floor
(ADR-0027 Amendment 1, ICD-01 section 6). It stands still far longer than it moves: through every pick and place the
lift and the reach move while the track holds. So the heat that matters is the heat at standstill, and that is set by
the hold current, not the run current. This prints, for the run current the pin file sets and the hold currents
considered, what Klipper programs, the force at the pinion, the copper loss and a temperature-rise sweep.

    python3 lanes/elec/scripts/track_current.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lift_current import klipper_choice  # noqa: E402  Klipper's own current arithmetic for this board's TMC2209

# --- the motor: StepperOnline 17HS15-1504S1 (register S-047) -------------------------------------------------------
HOLD_TORQUE = 0.45   # N m [verified: https://www.omc-stepperonline.com/17hs15-1504s-x1.html, series table row
RATED = 1.5          # A   "17HS15-1504S1 | Bipolar | Yes | 45 | 4.4 | 2.3 | 1.5 | — | 39", stored copy 2026-12-09,
R_PHASE = 2.3        # ohm  read 2026-12-10; the S1's own page refuses automated reads]
INSULATION_C = 130.0  # degC, class B [verified: same page, "Insulation Class: B 130°C", 2026-12-10]
RISE_AT_RATED = 80.0  # K, both phases at rated current, free air [assumed: the usual catalogue figure for this class
                      # of NEMA 17; not printed on the page read]

# --- the drive (ADR-0027 section 1 and Amendment 1) ------------------------------------------------------------------
PINION_R = 0.010     # m, KHK SS1-20A pitch radius [verified via ADR-0027]
NEEDED = 5.8         # N to move 2.8 kg at 1 m/s^2 against 3 N drag [derived from assumed, ADR-0027 Amendment 1]
FULL_STEP_MM = 62.61 / 200   # mm a full step: 20 teeth x 3.1304 mm a turn, 200 steps [derived]
DETENT = 0.022       # N m, detent torque [assumed: about 5 % of holding torque, typical; not published for this SKU]

RUN = 0.8                       # A, the pin file's run_current (T-0169), kept
HOLDS = (None, 0.6, 0.4, 0.3)   # hold currents considered; None = no hold_current (hold at run current)
CHOSEN_HOLD = 0.4               # T-0179's choice, proposed to fw

# Sweep for the heat (ladder rung 3): free air to twice the thermal resistance (enclosed under the bin, still air),
# room 20 to 35 degC.
ENCLOSURE = (1.0, 1.5, 2.0)
ROOM = (20.0, 35.0)
PLA_SOFT, PETG_SOFT = 55.0, 70.0   # degC, about where each starts to soften [assumed: typical glass transition]


def programmed(i):
    return klipper_choice(i)[0]


def force(i_rms, peak=False):
    """N at the pinion. Reliable: rated current read as RMS. Stall: read as peak (sqrt 2 more). Linear below rated."""
    k = math.sqrt(2) if peak else 1.0
    return HOLD_TORQUE * min(1.0, k * i_rms / RATED) / PINION_R


def loss(i_rms):
    """Copper loss standing still, both phases: with microstepping each phase carries I_rms on average."""
    return 2 * i_rms ** 2 * R_PHASE


def rise(i_rms, enclosure):
    return RISE_AT_RATED * loss(i_rms) / loss(RATED) * enclosure


def detent_shift(i_rms):
    """mm the rotor sits off its commanded microstep under the detent torque at this current (small-angle sine law)."""
    t = HOLD_TORQUE * min(1.0, i_rms / RATED)
    return (2 / math.pi) * math.asin(min(1.0, DETENT / t)) * FULL_STEP_MM


def main():
    run = programmed(RUN)
    print(f"17HS15-1504S1: {HOLD_TORQUE * 100:.0f} N cm, {RATED} A, {R_PHASE} ohm; rated loss {loss(RATED):.2f} W")
    print(f"Run current {RUN} A -> Klipper programs {run:.3f} A ({run / RATED:.0%} of rated)")
    print(f"  force at the pinion {force(run):.1f} N against {NEEDED} N needed ({force(run) / NEEDED:.1f} x); "
          f"stall push on the hard stop at most {force(run, peak=True):.1f} N (full current: 45 N)")
    print(f"  loss while running {loss(run):.2f} W")
    print()
    print("Standing still (most of the time in a session):")
    head = "".join(f"  rise x{e:<4}" for e in ENCLOSURE)
    print(f"  hold          programmed  loss    force   shift{head}  case at 35 degC room, worst")
    for h in HOLDS:
        i = run if h is None else programmed(min(h, RUN))
        rs = [rise(i, e) for e in ENCLOSURE]
        worst = ROOM[1] + rs[-1]
        label = "none (= run)" if h is None else f"{h} A"
        print(f"  {label:13s} {i:6.3f} A  {loss(i):5.2f} W  {force(i):5.1f} N  {detent_shift(i):.3f}"
              + "".join(f"  {r:9.1f} K" for r in rs) + f"  {worst:5.1f} degC"
              + ("  <- chosen" if h == CHOSEN_HOLD else ""))
    i = programmed(CHOSEN_HOLD)
    print()
    print(f"Moving from hold {i:.3f} A to run {run:.3f} A shifts the rotor by at most "
          f"{abs(detent_shift(i) - detent_shift(run)):.3f} mm (about {abs(detent_shift(i) - detent_shift(run)) / 0.0196:.1f}"
          f" microsteps), against a placing budget of +-0.75 mm [derived from assumed detent]")
    none_worst = ROOM[1] + rise(run, ENCLOSURE[-1])
    hold_worst = ROOM[1] + rise(i, ENCLOSURE[-1])
    print(f"Worst case (35 degC room, enclosure x{ENCLOSURE[-1]}): no hold {none_worst:.0f} degC "
          f"({'over' if none_worst > PLA_SOFT else 'under'} PLA's {PLA_SOFT:.0f}); hold {CHOSEN_HOLD} A "
          f"{hold_worst:.0f} degC ({'over' if hold_worst > PLA_SOFT else 'under'} PLA's {PLA_SOFT:.0f}). "
          f"Motor limit {INSULATION_C:.0f} degC (class B)")
    assert force(run) >= 2 * NEEDED, "run current no longer gives twice the force needed"
    assert force(i) >= 2 * NEEDED, "hold current no longer holds twice the force needed"
    assert hold_worst < PLA_SOFT, "the chosen hold current can soften a PLA floor"


if __name__ == "__main__":
    main()
