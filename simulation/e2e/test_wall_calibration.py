"""Calibration end to end, and through Klipper (T-0216; ICD-03 sections 1, 5 and 6).

T-0131 gave the twin `CAL_TOUCH` and `SET_LEVEL_OFFSET` and ran ICD-03 section 6's method against it
(`simulation/twin/calibrate.py`), but the end-to-end stream had no G-code for either command, so real Klipper never
saw one. Here a wall is built off its drawing (`as_built.ASSUMED`, with a sagging shelf so that some floors lie past
the touch's bound), the method runs through the service's own `motion.Link` as the service's calibration job would
(lane app has none yet: T-0226), and every command it sends goes into the scenario's stream:

* `HOME`, then `MEASURE_WALL` (machine.cfg holds `CAL_TOUCH` to the starter's two columns until the wall is counted);
* two to five hundred `CAL_TOUCH POCKET= DX= DY=`, each followed by `_SIM_TRIP` where the twin's switch tripped, a
  `_SIM_PROBE_ERROR` then `HOME` where a floor lay past the bound (Klipper's "No trigger", ICD-03 section 3 b), and
  some refused `E_BAD_PARAMETER` ("outside the reach": the job tries a wall the reach cannot get to and skips it), which
  Klipper must refuse with the same name;
* `PARK`, `SET_LEVEL_OFFSET LEVEL= DZ=` for both levels, `SET_POCKET_OFFSET` for every pocket.

`simulation/klipper/replay.py` then runs the stream through Klipper with `machine.cfg` unchanged: every one of those
commands must be accepted, with its parameters, in the state the twin says the machine was in. Afterwards the service
files cards into the calibrated wall and the catalog is checked against the twin.

Every number here is from the `[assumed]` twin (`simulation/twin/params.py`, `as_built.py`); nothing is measured.
"""
from dataclasses import replace

import as_built as B
import calibrate as C
from harness import P, World, printings_for
from test_e2e import as_full_as_the_mvp, settled

QUIET = P.FaultRates()          # no random faults: the build errors are the subject
SAGGING = replace(B.ASSUMED, top_sd=0.8)   # [assumed] calibration_sim's sagging shelf: some floors past CAL_TOUCH's bound
BUILD_SEED = 55                 # a build whose job meets at least one "No trigger" at every width (asserted below)
WORST_MM = 0.5                  # [derived from assumed] ICD-03 section 6 b step 5's bar, as simulation/twin/test_calibration.py


def test_a_wall_built_off_its_drawing_is_calibrated_through_klipper_and_then_filed(columns):
    world = World(faults=QUIET, seed=40 + columns, columns=columns, build=SAGGING, build_seed=BUILD_SEED)
    t = world.twin
    assert any(max(map(abs, m)) > 1.0 for m in t.misplaced.values()), "the build must be off its drawing"
    rec = world.calibrate()

    errors = C.errors(t)                     # what the twin holds after the job (T-0259; `rec` is not read: T-0264)
    station = t.layout.station[0]
    worst = max(v for p, v in errors.items() if p != station)
    assert worst <= WORST_MM, f"worst pocket {worst:.3f} mm from its true centre"
    assert set(rec.offsets) >= set(t.pockets) and t.offsets.keys() >= set(t.pockets)
    assert set(t.level_dz) == set(range(P.BLOCKS_HIGH)) == set(rec.level_dz)
    assert rec.probe_errors, "no CAL_TOUCH met a floor past its bound: the stream has no _SIM_PROBE_ERROR after one"

    text = world.stream.text()
    for line in ("CAL_TOUCH POCKET=", "SET_LEVEL_OFFSET LEVEL=0 DZ=", "SET_LEVEL_OFFSET LEVEL=1 DZ=",
                 "SET_POCKET_OFFSET POCKET=", "_SIM_PROBE_ERROR", "_SIM_COUNTED TRAVEL="):
        assert line in text, f"the stream has no {line!r}"
    lines = text.splitlines()
    sent, refused = 0, 0
    for i, line in enumerate(lines):
        if line.startswith("CAL_TOUCH "):
            sent += 1
            if " TWIN=E_BAD_PARAMETER " in lines[i - 1] + " ":   # a wall out of the reach: the job tries it and skips it,
                refused += 1                                     # and Klipper must refuse it with the same name
            else:                                                # carried out: followed by where the twin's switch tripped
                assert lines[i + 1].startswith(("_SIM_TRIP ", "_SIM_PROBE_ERROR")), (line, lines[i + 1])
    assert refused > 0 and sent == rec.touches + len(rec.probe_errors) + refused

    n = as_full_as_the_mvp(30, columns)
    assert world.file(printings_for(n, 400 + columns)) == n
    assert world.events("jam") == 0, "a calibrated wall takes every card"
    settled(world)
