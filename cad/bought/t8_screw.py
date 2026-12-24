"""T8 lead screw, 8 mm lead (4-start, 2 mm pitch), as bought and trimmed (ADR-0026). Register row S-020.

Frame: the screw's axis on z, centred on x = y = 0, its bottom end on z = 0. Drawn as a plain rod at the thread's
major diameter: a 4-start thread, or even rings every pitch (739 kB), is far over the 60 kB a bought part may take
(ADR-0026 decision 6). The length is the manifest's (cad/assembly.py), never typed here.
"""
from build123d import Align, Cylinder

PAGE = "https://robotshop.com/products/servocity-3501-series-lead-screw-8mm-lead-4-start-200mm-length"
MAJOR_D = 8.0         # mm                         [verified: PAGE, 2026-12-05] "8mm" lead screw (register S-020)
LEAD = 8.0            # mm a turn                  [verified: PAGE, 2026-12-05] "8mm Lead", "4-Start"
PITCH = 2.0           # mm between thread crests   [derived] lead over starts
LENGTH = 175.0        # mm as trimmed              [assumed] ADR-0016 Amendment 3 C8 (T-0374; was 182), a 200 mm screw cut down
COLOUR = (0.70, 0.71, 0.73, 1.0)                    # stainless [verified: PAGE] "stainless"
EVIDENCE = (f"{MAJOR_D:g} mm, {LEAD:g} mm lead, 4-start, stainless [verified: {PAGE}, 2026-12-05]; trimmed to "
            f"{LENGTH:g} mm [assumed: ADR-0016]; drawn as a plain rod: the thread is not drawn")
ENVELOPE = (MAJOR_D, MAJOR_D, LENGTH)


def build(length=LENGTH):
    return Cylinder(MAJOR_D / 2, length, align=(Align.CENTER, Align.CENTER, Align.MIN))
