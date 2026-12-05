"""The service's motion adapter: how it reads what the firmware says (ICD-03 sections 2 and 3; task T-0105).

Three things the state machine (`pickplace.py`) needs from ICD-03 and must not get wrong:

1. **Which error it was.** A refusal is reported inside Klipper's own wrapper, for example
   ``Error evaluating 'gcode_macro TOUCH:gcode': gcode.CommandError: E_NOT_AT_POCKET``, so the `E_` name is searched
   for anywhere in the text, never matched at the start. Klipper's own command errors carry no `E_` name and are
   recognised by their wording (section 3 b). A shutdown is told by the firmware state, not by text (section 3 c), so
   it is not classified here: the state machine reads `homed` and the vacuum.
2. **What a touch height means.** `_CC.touch_z` is Z_motion: 0 at the lift's home switch at the top of the tower and
   every working height negative (section 2, section 5). The service turns it into millimetres above the pocket's
   floor with its own floor table (section 2; section 6 items e and f).
3. **When `HOME` must come first**: after any probe error (T-0109: everything answers `E_NOT_HOMED` until `HOME`),
   after the firmware released the motors on idle (section 4), and after an `E_NOT_HOMED` refusal.

`test_icd03.py` holds `ERROR_NAMES` equal to section 3 (a) and every phrase in `KLIPPER_PHRASES` to a row of 3 (b).
The twin (`simulation/twin`) stands in for Moonraker: its `MotionError` text carries the `E_` name as the firmware's
would, its `KlipperError` carries Klipper's text, and `last_probe_z` is `_CC.touch_z`.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "simulation" / "twin"))

import params as P  # noqa: E402
from twin import MotionError  # noqa: E402

# ICD-03 section 3 (a): every name a named command refuses with. Nothing moved; the pump is as it was.
ERROR_NAMES = ("E_NOT_HOMED", "E_HEAD_DOWN", "E_NOT_AT_POCKET", "E_UNKNOWN_POCKET", "E_CARD_HELD",
               "E_BAD_PARAMETER", "E_REACH_LIMIT")

# ICD-03 section 3 (b): Klipper's own command errors, by a phrase each message contains. The head has moved.
# "No trigger" also answers a failed HOME; that one is told by the command, not the text (`HomeFailed` below).
KLIPPER_PHRASES = {
    "No trigger on": "no_trigger",                         # TOUCH reached its bound: without EXPECT, the switch has failed
    "Probe triggered prior to movement": "triggered_prior",  # switch already pressed, or its wire broken (normally closed)
    "Probe samples exceed samples_tolerance": "samples",   # TOUCH SAMPLES=n disagreed twice; the head is down
    "still triggered after retract": "endstop_stuck",      # HOME only
    "Move out of range": "out_of_range",                   # should not happen through the named commands
    "Must home axis first": "out_of_range",
}

PROBE_ERRORS = {"no_trigger", "triggered_prior", "samples"}   # after any of these nothing moves until HOME (T-0109)
SWITCH_FAILED = {"no_trigger", "triggered_prior"}             # the cup switch cannot be trusted: a person must look

_NAME = re.compile(r"(?<![A-Z0-9_])E_[A-Z0-9_]*[A-Z0-9]")


class HomeFailed(MotionError):
    """`HOME` failed (ICD-03 section 3 b: "No trigger" or "Endstop … still triggered after retract" in reply to
    `HOME`). Klipper has switched the motors off and the position is unknown: a person must look. The service raises
    this around its own `HOME` so the cause is known by the command that failed, not guessed from the text."""

    def __init__(self, cause: BaseException):
        super().__init__(None, f"HOME failed: {text(cause)}")
        self.cause = cause


def text(err: BaseException) -> str:
    """What the service would read from Moonraker: Klipper's message if there is one, else the error's text."""
    return getattr(err, "message", None) or str(err)


def error_name(message: str) -> str | None:
    """The ICD-03 section 3 (a) name anywhere in `message`, or None. A name may be preceded by Klipper's wrapper and
    followed by a few words of detail; a token that only looks like one but is not listed is not a name."""
    for found in _NAME.findall(message):
        if found in ERROR_NAMES:
            return found
    return None


def classify(err: BaseException | None) -> str | None:
    """One word for what went wrong: `refused:<E_ name>`, a `KLIPPER_PHRASES` value, `home_failed`, or `other`
    (a shutdown, a timeout, a lost connection: the state machine tells these apart by `homed` and the vacuum).
    None when there was no error (a restart found a journal)."""
    if err is None:
        return None
    if isinstance(err, HomeFailed):
        return "home_failed"
    message = text(err)
    name = error_name(message)
    if name:
        return f"refused:{name}"
    for phrase, kind in KLIPPER_PHRASES.items():
        if phrase in message:
            return kind
    return "other"


def needs_home(kind: str | None) -> bool:
    """After this error, nothing may move until `HOME` succeeds (ICD-03 sections 3 and 4)."""
    return kind in PROBE_ERRORS or kind == "refused:E_NOT_HOMED" or kind == "endstop_stuck"


def nominal_floor_z(level: int, tray: bool) -> float:
    """Z_motion at which the empty cup trips on a pocket's floor, from the drawings: the level's travel height less
    the plunge to an empty storage floor (−42.3 top level, −142.3 bottom, ICD-03 section 5), raised by a tray's
    floor rise [derived from assumed: ICD-03 section 5, params.LIFT_REACH_ABOVE_LEVEL_MM, TRAY_FLOOR_RISE_MM 1.8 mm
    from finding T-0065]. The floor table's seed until calibration measures each floor (ICD-03 section 6 e, f)."""
    return round(P.travel_z(level) - P.LIFT_REACH_ABOVE_LEVEL_MM + (P.TRAY_FLOOR_RISE_MM if tray else 0.0), 4)


class FloorTable:
    """The service's per-pocket floor Z (ICD-03 section 2). Seeded from the drawings; `set` takes a measured floor
    (calibration, items e and f) when the service's calibration job exists."""

    def __init__(self, pockets, trays: set[int]):
        self.z = {p.pocket_id: nominal_floor_z(p.level, p.pocket_id in trays) for p in pockets}

    def set(self, pocket: int, floor_z: float) -> None:
        self.z[pocket] = floor_z

    def height(self, pocket: int, touch_z: float) -> float:
        """Millimetres above this pocket's floor of a trip at `touch_z` (ICD-03's negative Z). Below the floor is
        negative: an open tray's bay (finding T-0104) or a floor that moved."""
        return round(touch_z - self.z[pocket], 4)
