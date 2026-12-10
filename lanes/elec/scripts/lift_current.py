#!/usr/bin/env python3
"""Lift motor current: the window between lifting the head reliably and not crushing a stack (T-0052, corrected T-0159).

A stalled lift (cup switch failed, or the follower jammed on the top rail) pushes with whatever torque the motor
current gives. T-0093 found 139 N at the cup and T-0164 (ADR-0016 Amendment 2, correcting T-0126's 67) 80 N on the
follower at the motor's full 59 N cm. This
lists, for each current Klipper can set on this board's TMC2209, the torque, whether the lift still raises its load
with margin, and the force at a stall. Inputs are tagged where they are defined; run:

    python3 lanes/elec/scripts/lift_current.py
"""
import math

# Klipper's own arithmetic (klippy/extras/tmc2130.py, read through CI at klipper f7e0207, 2026-12-05):
#   I_rms = (cs + 1) * vref / (32 * (R_sense + 0.020) * sqrt(2)),  vref 0.18 V (vsense=1) or 0.32 V, cs 0..31
R_SENSE = 0.110            # [verified] maker's schematic R10/R12... "0R11"; also Klipper's default sense_resistor
MAX_CURRENT = 2.000        # A, Klipper's cap for the TMC2209 [verified: klipper f7e0207, tmc2209.py]


def klipper_current(cs, vsense=True):
    return (cs + 1) * (0.18 if vsense else 0.32) / (32 * (R_SENSE + 0.020) * math.sqrt(2))


def klipper_bits(current, vsense):
    """Klipper's _calc_current_bits: the nearest code for a requested current, clamped to 0..31."""
    cs = int(32.0 * (R_SENSE + 0.020) * current * math.sqrt(2.0) / (0.18 if vsense else 0.32) + 0.5) - 1
    return max(0, min(31, cs))


def klipper_choice(run_current):
    """What Klipper programs for a requested run_current (TMCCurrentHelper._calc_current, tmc2130.py:150-160 at
    f7e0207): vsense = 1 always, unless the code saturates at 31 and the vsense = 0 code lands nearer the request.
    So below 0.979 A Klipper never uses vsense = 0 (T-0159; T-0052's search wrongly offered those codes)."""
    cs = klipper_bits(run_current, True)
    if cs == 31:
        cur = klipper_current(cs, True)
        if cur < run_current:
            cs2 = klipper_bits(run_current, False)
            if abs(run_current - klipper_current(cs2, False)) < abs(run_current - cur):
                return klipper_current(cs2, False), cs2, False
    return klipper_current(cs, True), cs, True


def settable():
    """Every (current, cs, vsense) Klipper can be made to program, by requesting 0.001 A to MAX_CURRENT."""
    found = {}
    for k in range(1, int(MAX_CURRENT * 1000) + 1):
        i, cs, vs = klipper_choice(k / 1000)
        found[(cs, vs)] = (i, cs, vs)
    return sorted(found.values())

HOLD_TORQUE = 0.59         # N m at 2.0 A rated [verified, ADR-0005]
RATED = 2.0                # A per phase [verified, ADR-0005]
LEAD = 0.008               # m per turn, T8 screw (ADR-0003)
MASS = 1.1                 # kg the lift raises: head, beam, reach motor, plate [assumed] T-0126 ("under 1.1 kg")
G = 9.81
FOLLOWER_SHARE = 80 / 139  # follower load per unit cup force at a top-rail stall [derived from T-0164 (ADR-0016
                           # Amendment 2: 80 N, not T-0126's 67) and T-0093 (139 N)]; T-0179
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
    for i, cs, vs in settable():
        if torque(i, "low") >= need:
            return i, cs, vs
    return None


def main():
    codes = settable()
    lo, hi = codes[0][0], codes[-1][0]
    low_codes = [c for c in codes if c[2]]
    print(f"Klipper programs {len(codes)} settings on this board: {lo:.3f} A to {hi:.3f} A RMS; vsense 1 in steps of "
          f"{klipper_current(1, True) - lo:.3f} A up to {low_codes[-1][0]:.3f} A, vsense 0 only above that "
          f"({sum(not c[2] for c in codes)} codes)")
    print(f"full torque, eta 0.3: {axial(HOLD_TORQUE, 0.3):.0f} N at the cup (T-0093: 139 N)")
    print()
    print("eta   lowest current that lifts {:.1f} kg x{:.0f}   stall push down at cup   stall push up   follower".format(
        MASS, LIFT_MARGIN))
    for eta in (0.2, 0.25, 0.3, 0.35, 0.4):
        i, cs, vs = lowest_setting(eta)
        up = axial(torque(i, "high"), eta)  # the motor's push alone; a stall into the top rail
        print(f"{eta:4.2f}  {i:5.3f} A (cs {cs}, vsense {int(vs)})                "
              f"{up + MASS*G:6.1f} N                 {up - MASS*G:6.1f} N       "
              f"{FOLLOWER_SHARE*up:5.1f} N{'  within 15 N' if FOLLOWER_SHARE*up <= FOLLOWER_LIMIT else '  over 15 N'}")
    print()
    i0 = lo
    print(f"At the lowest setting, {i0:.3f} A (cs 0, vsense 1):")
    for eta in (0.2, 0.3, 0.4):
        lift_ratio = axial(torque(i0, "low"), eta) / (MASS * G)
        up = axial(torque(i0, "high"), eta)
        print(f"  eta {eta}: lift force / weight {lift_ratio:.2f} ({'lifts' if lift_ratio >= 1 else 'does not lift'}); "
              f"motor push at a stall {up:.1f} N, follower {FOLLOWER_SHARE*up:.1f} N")
    print()
    print("If the current is chosen for one efficiency and the screw turns out to have another:")
    i = klipper_current(9, True)
    for eta in (0.2, 0.3, 0.4):
        lift_ratio = axial(torque(i, "low"), eta) / (MASS * G)
        up = axial(torque(i, "high"), eta)
        print(f"  {i:.3f} A at eta {eta}: lift force / weight {lift_ratio:.2f}; follower at a stall {FOLLOWER_SHARE*up:.1f} N")


def configured(run_current=0.31):
    """What Klipper programs for the pin file's lift run_current (ICD-02 section 2, one number), and what it does."""
    i, cs, vs = klipper_choice(run_current)
    print(f"Configured: run_current {run_current} -> Klipper programs {i:.3f} A (cs {cs}, vsense {int(vs)})")
    for eta in (0.2, 0.3, 0.4):
        up = axial(torque(i, "high"), eta)
        print(f"  eta {eta}: lift force / weight {axial(torque(i, 'low'), eta) / (MASS * G):.2f}; follower at a "
              f"stall {FOLLOWER_SHARE * up:.1f} N ({'within' if FOLLOWER_SHARE * up <= FOLLOWER_LIMIT else 'over'} "
              f"{FOLLOWER_LIMIT:.0f} N)")


if __name__ == "__main__":
    main()
    print()
    configured()
