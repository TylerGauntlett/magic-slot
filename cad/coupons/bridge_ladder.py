"""B-003 coupon TC-08: seven bridges side by side, 20 to 70 mm, to find the widest one this printer spans without support.

It settles `BRIDGE_MM` in `lanes/qa/overhang_scan.py`, the limit that decides which machine parts get supports. The bars are as
wide as the walls they stand for: the bases' 3 mm end walls over the 60 mm cable ports. The rungs are the spans the machine
relies on (`lanes/qa/supports.md`): 20, 30 and 40 in the bins, 60 in the bases, and 65, which `bin_shell_io` needs and the
present limit refuses.
The two legs are stepped, so every bar has its own ends and touches no neighbour. The shortest is at the front (y = 0): calipers
that reach in from the front to a bar pass only shorter ones, which hang less.
"""
from build123d import Align, Box, Pos

SPANS = (20.0, 30.0, 40.0, 50.0, 60.0, 65.0, 70.0)   # mm clear between the legs, front to back
BAR_W = 3.0      # mm along y: a machine wall [derived: cad/parts/bin_shell.py, the cable port's end wall]
BAR_T = 1.2      # mm, six 0.2 mm layers: the size the calipers read at mid-span, plus whatever hangs under it
GAP = 2.0        # mm between bars [assumed: enough that drooping strands do not touch the next bar]
LEG = 7.0        # mm along x: at least 2 mm of each leg overlaps the next, so the ladder is one solid
HEIGHT = 8.0     # mm under the bars [assumed: room for a strand to hang without reaching the bed]

_MIN = (Align.MIN, Align.MIN, Align.MIN)


def build():
    pitch, part = BAR_W + GAP, None
    for i, span in enumerate(SPANS):
        depth = pitch if i < len(SPANS) - 1 else BAR_W        # each leg runs on to the next bar's
        for x in (-span / 2 - LEG, span / 2):
            leg = Pos(x, i * pitch, 0) * Box(LEG, depth, HEIGHT + BAR_T, align=_MIN)
            part = leg if part is None else part + leg
        part += Pos(-span / 2, i * pitch, HEIGHT) * Box(span, BAR_W, BAR_T, align=_MIN)
    return part
