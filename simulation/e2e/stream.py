"""The command stream a scenario sent, as G-code Klipper can replay (T-0175).

The suite runs the real service on the twin by Python calls (`motion.Link` → `Twin`). `Recorder` stands between the
two: the service's `Link` wraps a `Recorder`, the `Recorder` forwards every attribute to the twin at the moment it is
used (so a test that replaces a twin method after the `World` is built still works), and every ICD-03 command that
passes is written down as the G-code line Moonraker would send, with what the twin answered.

`simulation/klipper/replay.py` then runs each stream through the real Klipper, in batch mode, with
`simulation/klipper/config/machine.cfg` unchanged, and fails on any line Klipper refuses that the twin accepted, any
refusal whose `E_` name differs from the twin's, any parameter the firmware's macros do not read, and any move out of
range.

A stream is plain G-code with these kinds of extra line, both from `config/sim-replay.cfg` and both replay-only:

* `_SIM_STEP N=<n> TWIN=<answer>`: before each command, its number and what the twin answered (`ok` or an `E_` name).
  A refusal carries the twin's text after the name as a comment, `; text: <detail>` (empty for a bare name; T-0264),
  which Klipper ignores and the replay holds machine.cfg's text to.
  replay.py checks Klipper's answer against it. A command whose answer Klipper cannot check is not sent (see below).
* `MEASURE_WALL` is sent and runs for real (T-0229; T-0170 to T-0228 wrote it `; not sent`). Batch mode has no
  wall-end switch, so `_SIM_STRIKER X=<mm>` before it puts the twin's striker (nominal, joints and backlash:
  `Twin.striker_mm`; `X=0` with the cap off) where replay.py's switch shim reads it, and machine.cfg's own search finds
  it step by step. `_SIM_CLOCK` before and after it (`PLANNED=` the twin's queued seconds, `MOVES=` its pieces) lets
  replay.py hold Klipper's planner clock to the twin's; `_SIM_COUNTED` after an accepted one checks machine.cfg counted
  the twin's travel and columns.
* `_SIM_BUTTON BUTTON=cover_loop STATE=1` and `STATE=0` (T-0229): where the twin's cover loop opened and closed (a
  person at a lid or the end cap, `Twin.open_cover`, `add_column`, `remove_column`). machine.cfg's own press_gcode runs.
  A cover opened during a `MEASURE_WALL` (`open_cover(during=...)`) stops the search part way; batch mode reads the
  loop only between commands, so that `MEASURE_WALL` is written `; not sent` and the opening follows it.
* `_SIM_TRIP`, `_SIM_PROBE_ERROR`, `_SIM_HOME_FAILED`, `_SIM_RESTART`, `_SIM_IDLE`: batch mode has no switches, no
  mains and no clock, so these put the firmware's state where the twin says the machine went: the cup's switch tripped
  at this height; the probe failed (frame left shifted); homing failed (motors off); power was cut or the firmware
  shut down and restarted (outputs off, state forgotten, motors off); the idle timeout fired. Each is the state
  machine.cfg's own code leaves in that case, written as the variables and `M84` it would leave. `CAL_TOUCH` (T-0216)
  ends in machine.cfg's own `TOUCH`, so it is followed by `_SIM_TRIP` or `_SIM_PROBE_ERROR` exactly as `TOUCH` is.

* `_SIM_IDLE` then `_SIM_STILL_ON` (T-0397): the idle timeout fired while the pump ran (a card held over a tray that is out).
  machine.cfg's own idle script runs, and must leave the axes homed, all motors on and the card counted as held; it names neither
  the pump nor the valve (replay.py's `check_shims`).

A command the twin answered without checking it (a failure queued with `fail_next`, which the twin acts out before its
own refusals; any command while the firmware is shut down) is written as a comment, `; not sent: …`: Klipper would
have checked it, the twin did not, so there is nothing to compare. Two injected failures are the exception: a probe
error on TOUCH and a homing error on HOME (T-0195) happen after every refusal has passed (HOME has none), so the
command is sent and `_SIM_PROBE_ERROR` or `_SIM_HOME_FAILED` follows it. The same holds for a probe error on CAL_TOUCH.
A travel whose look at the track found no switch (T-0520) fails part of the way, which batch mode has no switch for: `; not sent`, and
`_SIM_HOME_FAILED` puts the firmware where that leaves it.
"""
from __future__ import annotations

import inspect
from pathlib import Path

from twin import (COMMANDS, HOME_MESSAGES, LOOK_COMMANDS, LOOK_MESSAGES, PROBE_MESSAGES, FirmwareShutdown, KlipperError, MotionError)
from twin import PROBE_COMMANDS as PROBES   # TOUCH and CAL_TOUCH: each is followed by _SIM_TRIP or _SIM_PROBE_ERROR

HEADER = "; Card Catalog end-to-end command stream (T-0175). Replay: simulation/klipper/replay.py"


def _num(v: float) -> str:
    return f"{float(v):.4f}".rstrip("0").rstrip(".") if float(v) != int(float(v)) else str(int(float(v)))


def gcode(name: str, bound: inspect.BoundArguments) -> str:
    """The ICD-03 section 1 line for a twin call (names and parameters as machine.cfg's macros read them)."""
    a = bound.arguments
    if name in ("home", "park", "goto_station", "grip", "release", "lift", "measure_wall"):
        return name.upper()
    if name in ("goto_pocket", "tray_release"):
        return f"{name.upper()} POCKET={int(a['pocket_id'])}"
    if name == "touch":
        line = "TOUCH"
        if a.get("samples", 1) != 1:
            line += f" SAMPLES={int(a['samples'])}"
        if a.get("expect") is not None:
            line += f" EXPECT={_num(a['expect'])}"
        return line
    if name == "lights":
        return f"LIGHTS ON={1 if a['on'] else 0}"
    if name == "set_pocket_offset":
        return f"SET_POCKET_OFFSET POCKET={int(a['pocket_id'])} DX={_num(a['dx'])} DY={_num(a['dy'])}"
    if name == "cal_touch":                       # T-0216: calibration's touch (ICD-03 sections 1 and 6)
        return f"CAL_TOUCH POCKET={int(a['pocket_id'])} DX={_num(a['dx'])} DY={_num(a['dy'])}"
    if name == "set_level_offset":
        return f"SET_LEVEL_OFFSET LEVEL={int(a['level'])} DZ={_num(a['dz'])}"
    raise ValueError(f"no G-code for {name}")


class Recorder:
    """The twin as the service sees it, writing down every command. Pass it where the twin would go."""

    def __init__(self, twin):
        object.__setattr__(self, "_twin", twin)
        object.__setattr__(self, "lines", [HEADER, f"; columns: {twin.wall.columns}"])   # replay.py sets the firmware's width from this
        object.__setattr__(self, "steps", 0)
        object.__setattr__(self, "_seen", len(twin.events))
        object.__setattr__(self, "_sigs", {n: inspect.signature(getattr(type(twin), n)) for n in COMMANDS})

    # ---- forwarding ----------------------------------------------------------------------------------

    def __getattr__(self, name: str):
        value = getattr(self._twin, name)
        if name in COMMANDS and callable(value):
            return lambda *args, **kwargs: self._send(name, value, args, kwargs)
        if name in ("firmware_restart", "restart") and callable(value):
            def restart(*args, **kwargs):
                self._events()
                out = value(*args, **kwargs)
                self._events()
                return out
            return restart
        return value

    def __setattr__(self, name: str, value) -> None:
        setattr(self._twin, name, value)

    # ---- recording -----------------------------------------------------------------------------------

    def _events(self) -> None:
        """Shims for what happened to the machine since the last look (twin.events), in order."""
        twin = self._twin
        for kind, *_ in twin.events[self._seen:]:
            if kind in ("power_loss", "shutdown", "firmware_restart", "restart"):
                self.lines.append(f"_SIM_RESTART ; {kind}")
            elif kind in ("cover_opened", "cover_closed"):
                self.lines.append(f"_SIM_BUTTON BUTTON=cover_loop STATE={1 if kind == 'cover_opened' else 0} ; {kind}")
            elif kind == "idle_off":
                self.lines.append("_SIM_IDLE ; the idle timeout fired")
            elif kind == "idle_held":
                self.lines += ["_SIM_IDLE ; the idle timeout fired with a card held", "_SIM_STILL_ON"]
        object.__setattr__(self, "_seen", len(twin.events))

    def _send(self, name: str, call, args, kwargs):
        twin = self._twin
        self._events()
        bound = self._sigs[name].bind(None, *args, **kwargs)
        bound.apply_defaults()
        line = gcode(name, bound)
        queued = len(twin._fail.get(name, []))
        was_ready = twin.state == "ready"
        n = self.steps + 1
        object.__setattr__(self, "steps", n)
        try:
            out = call(*args, **kwargs)
        except BaseException as err:
            injected = len(twin._fail.get(name, [])) < queued
            self._answer(n, name, line, err, injected, was_ready)
            raise
        if name == "measure_wall":                   # T-0229: sent, the striker and the clock around it
            plan = twin.last_wall_plan
            self.lines += self._striker() + [f"_SIM_STEP N={n} TWIN=ok", line,
                                             f"_SIM_CLOCK PLANNED={plan.klipper_s:.6f} MOVES={len(plan.blocks)}",
                                             f"_SIM_COUNTED TRAVEL={_num(out)} COLUMNS={twin.wall_columns}"]
            self._events()
            return out
        self.lines += [f"_SIM_STEP N={n} TWIN=ok", line]
        if name in PROBES:                          # CAL_TOUCH ends in machine.cfg's own TOUCH (T-0216)
            self.lines.append(f"_SIM_TRIP Z={_num(twin.z_mm)} TOUCH_Z={_num(twin.last_probe_z)}")
        self._events()
        return out

    def _striker(self, clock: bool = True) -> list[str]:
        """Before a MEASURE_WALL: the twin's striker for the switch shim, and the clock before the search."""
        x = self._twin.striker_mm
        return [f"_SIM_STRIKER X={_num(x) if x is not None else 0}"] + (["_SIM_CLOCK"] if clock else [])

    def _answer(self, n: int, name: str, line: str, err: BaseException, injected: bool, was_ready: bool) -> None:
        """Write a command the twin did not carry out, and the shim for the state it left."""
        msg = str(getattr(err, "message", None) or err)
        if name == "measure_wall" and getattr(err, "code", None) == "E_COVER_OPEN" and any(
                e[0] == "cover_opened" for e in self._twin.events[self._seen:]):
            self.lines.append(f"; not sent: {line} ; the cover loop opened during the search, which batch mode cannot "
                              f"replay (it reads the loop only between commands): {msg}")
            self._events()
            return
        if name == "measure_wall" and was_ready and not injected and isinstance(err, MotionError) and getattr(err, "code", None):
            self.lines += self._striker(clock=False)  # refused: the same switch, so Klipper refuses it the same way; no clock
        probe = name in PROBES and isinstance(err, KlipperError) and msg in PROBE_MESSAGES
        home = name == "home" and isinstance(err, KlipperError) and msg in HOME_MESSAGES
        if not was_ready or isinstance(err, FirmwareShutdown) or (injected and not (probe or home)):
            self.lines.append(f"; not sent: {line} ; the twin answered without checking it: {msg}")
            if name in LOOK_COMMANDS and isinstance(err, KlipperError) and msg in LOOK_MESSAGES:
                self.lines.append(f"_SIM_HOME_FAILED ; the look at the track: {msg}")
        elif probe or home:                             # every refusal checked and passed; the switch did the rest
            self.lines += [f"_SIM_STEP N={n} TWIN=ok", line,
                           ("_SIM_PROBE_ERROR" if probe else "_SIM_HOME_FAILED") + f" ; twin: {msg}"]
        elif isinstance(err, MotionError) and getattr(err, "code", None):
            self.lines += [f"_SIM_STEP N={n} TWIN={err.code} ; text: {getattr(err, 'detail', '')}", line]
        else:                                           # anything else: a harness-made shutdown and the like
            self.lines.append(f"; not sent: {line} ; the twin answered without checking it: {msg}")
        self._events()

    def text(self) -> str:
        self._events()
        return "\n".join(self.lines) + "\n"

    def write(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.text())
        return path
