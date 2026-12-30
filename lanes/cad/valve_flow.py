#!/usr/bin/env python3
"""How long the cup's line takes to empty and to fill again through the bought valve (S-089), beside the pump alone (T-0541).

ADR-0002 Amendment 1 worked the pump out against the line's volume and left the valve out. The valve's maker publishes its flow under
pressure; a small hole passes air in proportion to the absolute pressure before it (ISO 6358), so the figure gives the sonic
conductance C, and the same C holds when the air before it is the room's. Its vent is taken to pass as much as its inlet [assumed]. The tube and the push-in fittings, 2.5 mm across, are
left out: the valve's hole is 0.64 mm.

    python3 lanes/cad/valve_flow.py       # prints the table; exit 1 if a time is over TH-P7's typical 1.0 s
"""
import math

ATM = 1.013                       # bar
LINE_ML = 9.8                     # [derived: ADR-0002, 2.0 m of tube]
PUMP_LPM, PUMP_KPA = 1.1, 40.0    # free flow and dead-end vacuum [verified: ADR-0002 Amendment 1's table, 2026-12-29]
SHEET = "https://www.clippard.com/downloads/PDF_Documents/Product%20Data%20Sheets/EV%20Series%20Mouse%20Valves.pdf"
FLOW = (7.0, 17.0)                # bar gauge, L/min of free air, the plain EV-3 with its 0.64 mm seat [verified: SHEET, 2026-12-30]; the
                                  # sheet's other two figures are the -L and -H valves, with larger seats, not bought
SEAT_SPARE = 2.0                  # a second row with half that flow: dirt, the fittings, a leaner vent [assumed]
CRITICAL = (0.2, 0.5)             # pressure ratio where the hole stops being choked [assumed range]: 0.5 is a smooth nozzle, valves are lower
GRIP_KPA, VENT_KPA = 20.0, 0.13   # the grip threshold ADR-0002 used; a card's own 0.018 N over the 13 mm cup's 133 mm2: under that it falls
LIMIT_S = 1.0                     # TH-P7, typical


def conductance():
    """L/min of free air per bar absolute before the hole."""
    return FLOW[1] / (FLOW[0] + ATM)


def flow(c, b, before, after):
    """L/min of free air from `before` to `after`, bar absolute (ISO 6358)."""
    r = after / before
    if r >= 1.0:
        return 0.0
    return c * before * (1.0 if r <= b else math.sqrt(1.0 - ((r - b) / (1.0 - b)) ** 2))


def pump(p):
    """L/min of free air the pump takes in at `p` bar absolute, falling in a line to nothing at its dead end."""
    return max(0.0, PUMP_LPM * (1.0 - (ATM - p) * 100.0 / PUMP_KPA))


def through(c, b, line):
    """What leaves the line when pump and valve are one after the other: the pressure between them settles where both pass the same."""
    if c is None:
        return pump(line)
    lo, hi = ATM - PUMP_KPA / 100.0, line
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if flow(c, b, line, mid) > pump(mid) else (lo, mid)
    return pump((lo + hi) / 2)


def seconds(c, b, vent=False, start_kpa=PUMP_KPA, dt=0.0005):
    """From the valve's switching to the grip threshold, or with `vent` from the pump's deepest vacuum to a card let go."""
    p, t = (ATM - start_kpa / 100.0, 0.0) if vent else (ATM, 0.0)
    while (p < ATM - VENT_KPA / 100.0) if vent else (p > ATM - GRIP_KPA / 100.0):
        q = flow(c, b, ATM, p) if vent else -through(c, b, p)
        p += q / 60.0 * 1000.0 / LINE_ML * ATM * dt
        t += dt
        if t > 20:
            break
    return t


def main():
    worst = 0.0
    print(f"pump alone, to -{GRIP_KPA:g} kPa: {seconds(None, 0):.2f} s")
    for c in (conductance(), conductance() / SEAT_SPARE):
        for b in CRITICAL:
            g, v = seconds(c, b), seconds(c, b, vent=True)
            worst = max(worst, g, v)
            print(f"C {c:.2f} L/min per bar, b {b}: grip {g:.2f} s, let go {v:.2f} s")
    ok = worst <= LIMIT_S
    print(f"{'ok' if ok else 'FAIL'}: worst {worst:.2f} s against TH-P7's typical {LIMIT_S:g} s")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
