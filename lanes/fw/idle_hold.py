#!/usr/bin/env python3
"""What the parked retriever does when the firmware lets its motors go after 600 s (T-0369): the lift, the cart, the reach.

A stepper without current still resists a little (detent torque). No page gives it for these motors, so it is taken as a
share of the holding torque, 5 % [assumed: elec's figure for the track motor, track_current.py], and the share that would
break each statement is printed beside it. Nothing here is measured: B-002 steps 19 and 20 (TH-P11) measure the lift.

    python3 lanes/fw/idle_hold.py
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "lanes/elec/scripts"), str(ROOT / "simulation/twin")]
import lift_current as L  # noqa: E402  mass, lead and holding torque of the lift
import params as P  # noqa: E402
import track_current as T  # noqa: E402

SHARE = T.DETENT / T.HOLD_TORQUE    # 5 % [assumed]
BACK_DRIVE = (1.0, 0.52)            # share of the weight's push that turns the screw: none lost; ADR-0003's figure [assumed]
CART_KG, CART_DRAG_N = 2.8, 3.0     # [assumed] ADR-0027 section 1, lanes/mech/section_check.py TRACK_DRAG_N
CART_RIGHT_MM = 107.0               # the track motor's far edge from the mast's centre [derived: ADR-0027 Amendment 1]
SINK_MM = 144.3 - 1.0               # from the top level's travel height to the lift's lowest place, ICD-03 section 5


def main():
    weight = L.MASS * L.G
    print(f"Lift: {weight:.1f} N on an {L.LEAD * 1000:.0f} mm lead; detent {SHARE:.1%} of {L.HOLD_TORQUE} N m = "
          f"{SHARE * L.HOLD_TORQUE * 1000:.0f} mN m")
    for eff in BACK_DRIVE:
        turn = weight * L.LEAD / (2 * math.pi) * eff
        print(f"  {eff:.0%} of the weight turns the screw: {turn * 1000:.1f} mN m; held {SHARE * L.HOLD_TORQUE / turn:.1f} times; "
              f"sinks if the detent is under {turn / L.HOLD_TORQUE:.1%} of holding")
    print(f"  if it sinks: at most {SINK_MM:.0f} mm in the well, {weight * SINK_MM / 1000:.1f} J at the bottom with no friction at all")
    detent = T.DETENT / T.PINION_R
    start = detent + CART_DRAG_N
    print(f"Cart: {start:.1f} N to start it by hand ({CART_DRAG_N} drag + {detent:.1f} detent); held on the track motor it is "
          f"{T.force(T.programmed(T.CHOSEN_HOLD)):.1f} N more than the drag")
    print(f"  by itself it rolls only on a slope over {math.degrees(math.asin(CART_DRAG_N / CART_KG / L.G)):.1f} degrees (drag alone)")
    face = P.Wall(2).travel_x_mm + P.PITCH_X_MM / 2
    print(f"  parked, its far edge is {face - CART_RIGHT_MM:.0f} mm short of the seam where the third column goes on (X {face:.0f})")


if __name__ == "__main__":
    main()
