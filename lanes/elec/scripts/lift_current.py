#!/usr/bin/env python3
"""Lift motor current: the window between lifting the head reliably and not crushing a stack (T-0052).

A stalled lift (cup switch failed, or the follower jammed on the top rail) pushes with whatever torque the motor
current gives. T-0093 found 139 N at the cup and T-0126 67 N on the follower at the motor's full 59 N cm. This
lists, for each current Klipper can set on this board's TMC2209, the torque, whether the lift still raises its load
with margin, and the force at a stall. Inputs are tagged where they are defined; run:

    python3 lanes/elec/scripts/lift_current.py
"""
import math

# Klipper's own arithmetic (klippy/extras/tmc2130.py, read through CI at klipper f7e0207, 2026-12-05):
#   I_rms = (cs + 1) * vref / (32 * (R_sense + 0.020) * sqrt(2)),  vref 0.18 V (vsense=1) or 0.32 V, cs 0..31
R_SENSE = 0.110            # [verified] maker's schematic R10/R12... "0R11"; also Klipper's default sense_resistor
def klipper_current(cs, vsense=True):
    return (cs + 1) * (0.18 if vsense else 0.32) / (32 * (R_SENSE + 0.020) * math.sqrt(2))

HOLD_TORQUE = 0.59         # N m at 2.0 A rated [verified, ADR-0005]
RATED = 2.0                # A per phase [verified, ADR-0005]
LEAD = 0.008               # m per turn, T8 screw (ADR-0003)
MASS = 1.1                 # kg the lift raises: head, beam, reach motor, plate [assumed] T-0126 ("under 1.1 kg")
G = 9.81
FOLLOWER_SHARE = 67 / 139  # follower load per unit cup force at a top-rail stall [derived from T-0126, T-0093]
FOLLOWER_LIMIT = 15.0      # N, keeps the backstop tongue a spare (T-0126)
LIFT_MARGIN = 2.0          # torque available / torque to hold the load still [assumed]: acceleration, speed, friction


def torque(i_rms, model):
    """Motor torque. 'low' treats rated current as RMS (what it can be relied on to give); 'high' treats it as
    peak, so I_peak = sqrt(2) * I_rms (what a stall can push with). Both linear below rated [assumed]."""
    k = 1.0 if model == "low" else math.sqrt(2)
    return HOLD_TORQUE * min(1.0, k * i_rms / RATED)


def axial(t, eta):
    return 2 * math.pi * t * eta / LEAD


def lowest_setting(eta):
    """Lowest Klipper setting whose reliable torque lifts MASS with LIFT_MARGIN at screw efficiency eta."""
    need = LIFT_MARGIN * MASS * G * LEAD / (2 * math.pi * eta)
    settings = sorted((klipper_current(cs, vs), cs, vs) for cs in range(32) for vs in (True, False))
    for i, cs, vs in settings:
        if torque(i, "low") >= need:
            return i, cs, vs
    return None


def main():
    lo, hi = klipper_current(0, True), klipper_current(31, False)
    print(f"Klipper range on this board: {lo:.3f} A to {hi:.3f} A RMS (capped at 2.000 by Klipper); "
          f"steps of {klipper_current(1, True) - lo:.3f} A below {klipper_current(31, True):.3f} A")
    print(f"full torque, eta 0.3: {axial(HOLD_TORQUE, 0.3):.0f} N at the cup (T-0093: 139 N)")
    print()
    print("eta   lowest current that lifts {:.1f} kg x{:.0f}   stall push down at cup   stall push up   follower".format(
        MASS, LIFT_MARGIN))
    for eta in (0.2, 0.25, 0.3, 0.35, 0.4):
        i, cs, vs = lowest_setting(eta)
        up = axial(torque(i, "high"), eta)  # the motor's push alone; a stall into the top rail
        print(f"{eta:4.2f}  {i:5.3f} A (cs {cs}, vsense {int(vs)})                "
              f"{up + MASS*G:6.1f} N                 {up - MASS*G:6.1f} N       "
              f"{FOLLOWER_SHARE*up:5.1f} N{'  within 15 N' if FOLLOWER_SHARE*up <= FOLLOWER_LIMIT else ''}")
    print()
    print("If the current is chosen for one efficiency and the screw turns out to have another:")
    i = klipper_current(9, True)
    for eta in (0.2, 0.3, 0.4):
        lift_ratio = axial(torque(i, "low"), eta) / (MASS * G)
        up = axial(torque(i, "high"), eta)
        print(f"  {i:.3f} A at eta {eta}: lift force / weight {lift_ratio:.2f}; follower at a stall {FOLLOWER_SHARE*up:.1f} N")


if __name__ == "__main__":
    main()
