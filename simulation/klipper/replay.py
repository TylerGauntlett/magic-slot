#!/usr/bin/env python3
"""Replay the end-to-end suite's command streams through the real Klipper (T-0175).

    simulation/klipper/run.sh config/printer-batch.cfg smoke.gcode     # once: fetch and build Klipper in .work/
    python3 -m pytest simulation/e2e                                    # writes simulation/e2e/.streams/*.gcode
    python3 simulation/klipper/replay.py simulation/e2e/.streams/*.gcode
    python3 simulation/klipper/replay.py --self-test                    # bad-stream.gcode must fail, as it says,
                                                                        # and so must an unknown command inside a macro

Each stream (written by `simulation/e2e/stream.py`) is the G-code the service sent the twin in one scenario, each
command after a `_SIM_STEP N=<n> TWIN=<answer>` line. This script runs every stream through Klipper's batch mode with
`config/printer-e2e.cfg`: `machine.cfg` and the Linux-process pins exactly as `run.sh` loads them, plus the
replay-only macros of `config/sim-replay.cfg`. A stream fails on any of:

* `refused`      Klipper refused a command the twin carried out;
* `disagree`     both refused, with different `E_` names, or the twin refused and Klipper carried it out;
* `text`         both refused with the same name, and the twin's text after it (`; text:` on its `_SIM_STEP`) is not
                 machine.cfg's (T-0264): a bare name must be bare in both;
* `parameter`    a parameter the firmware's macro does not read (Klipper itself ignores unknown macro parameters);
* `command`      a line that is not one of the firmware's commands (machine.cfg's macros not starting with `_`);
* `range`        Klipper's "Move out of range";
* `clock`        a `MEASURE_WALL` whose planned time in Klipper (toolhead.print_time) is not the twin's
                 (`_SIM_CLOCK PLANNED=`, T-0229) within 1 ms a queued piece, the one corner 30 ms;
* `klipper`      anything else Klipper reported (an unknown command, an internal error, a shutdown, a config error),
                 a stream whose steps Klipper did not all reach, or klippy exiting non-zero. Klipper answers an unknown
                 command at INFO, not as an error, and also when it is inside a macro body (T-0195): both are caught.

A stream's second line says how wide its wall is (`; columns: 2`, 3 or 4; none means the MVP's three). Every width
replays with the same config, byte for byte: the firmware has no width setting (T-0263 dropped `_CC.cols`, which no
macro read after T-0224). Before a `MEASURE_WALL` the track's travel and the ids are held to the two-column starter's
wall (T-0223); after one, to the measured wall. `[stepper_x] position_max` is the four-column striker's (T-0169). The
width reaches Klipper only as the striker's place (`_SIM_STRIKER`), which is where the twin's wall ends.

`KNOWN` lists streams that fail for a disagreement already owned by a task, as `collide.py`'s `ACCEPTED` does: such a
stream is reported `known` and does not fail the run while its first problem is the one listed. A listed stream that
passes, or fails for anything else, fails the run: whoever fixes the cause deletes its line in the same pull request.

Streams run side by side, one klippy process each, as many at once as this process may use processors (`--jobs`,
T-0496); the report keeps the order the streams were given in. Nothing is shared between two of them: each klippy gets
its own variables file and its own output. A stream whose klippy dies, does not end within `STREAM_LIMIT_S`, or whose
replay itself fails is a `klipper` problem of that stream, by name, and the others are still replayed.

Batch mode has no switches, so homing "succeeds" and a probe "trips" at the end of its travel (README); the
`_SIM_` macros put the state where the twin's switch, mains and clock took it. Two switches are given a state (T-0229,
`GO_ON`): the wall-end switch reads pressed at and past the twin's striker (`_SIM_STRIKER`), so `MEASURE_WALL` runs its
real search, and any `gcode_button` can be set with `_SIM_BUTTON`, which runs its own press or release script (the
cover loop a person opens). What a pass proves: every command the
service sent in the scenario, with its parameters, is one Klipper and machine.cfg accept in that state, with the
same refusals as the twin, and Klipper could plan every move inside the travel limits.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = Path(os.environ.get("KLIPPER_WORK", HERE / ".work"))
CONFIG = HERE / "config" / "printer-e2e.cfg"
MACHINE = HERE / "config" / "machine.cfg"
REPLAY = HERE / "config" / "sim-replay.cfg"
BAD = HERE / "bad-stream.gcode"
KINDS = ("refused", "disagree", "text", "parameter", "command", "range", "klipper", "clock")

# The twin's clock against Klipper's planner for each MEASURE_WALL (T-0229): the moves and dwells the twin queued
# (`_SIM_CLOCK PLANNED=`) against how far Klipper's print_time moved. As simulation/twin/check_klipper_clock.py holds
# single moves: 1 ms a queued piece (every piece starts and ends at rest: an M400 follows each), and the one corner a
# search may have (Z then Y before it, when it starts off travel height and off the beam's home) at most 30 ms faster.
CLOCK_PIECE_S = 0.001
CLOCK_CORNER_S = 0.03

# Streams that fail for a known, owned disagreement: name pattern → (text the first problem must contain, owner).
# Empty since T-0233: the four firmware-restart streams of T-0223 pass now that the service counts the wall again after
# a restart it recovers from.
KNOWN: dict = {}


def known(name: str, problems) -> tuple[str, str] | None:
    """For a stream listed in KNOWN: ('known', owner) when it fails as listed, ('stale', why) otherwise. None if unlisted."""
    for pattern, (text, owner) in KNOWN.items():
        if pattern.match(name):
            if not problems:
                return "stale", f"listed in KNOWN ({owner}) but accepted by Klipper: delete its line"
            if text not in problems[0][2]:
                return "stale", f"listed in KNOWN for {text!r} but its first problem is {problems[0][2]!r}"
            return "known", owner
    return None


_E_NAME = re.compile(r"(?<![A-Z0-9_])(E_[A-Z0-9_]*[A-Z0-9]|SIM_[A-Z0-9_]*[A-Z0-9])")


# ---- what the firmware accepts, read from its config -----------------------------------------------------------

def sections(path: Path) -> dict[str, str]:
    """Each `[section]` of a Klipper config and its body, comments kept."""
    out: dict[str, str] = {}
    name = None
    for line in path.read_text().splitlines():
        m = re.match(r"^\[([^\]]+)\]\s*$", line)
        if m:
            name = m.group(1)
            out[name] = ""
        elif name is not None:
            out[name] += line + "\n"
    return out


def gcode_body(body: str) -> str:
    """The `gcode:` option of a section: its indented lines, comment lines dropped."""
    lines, inside = [], False
    for line in body.splitlines():
        if re.match(r"^gcode:\s*$", line):
            inside = True
            continue
        if inside:
            if line and not line[0].isspace() and not line.startswith("#"):
                break
            if line.strip() and not line.strip().startswith("#"):
                lines.append(line.rstrip())
    return "\n".join(lines)


def firmware_commands(path: Path = MACHINE) -> dict[str, set[str]]:
    """The commands the service may send (machine.cfg's macros whose names do not start with `_`) and the
    parameters each one reads (`params.X` in its own body)."""
    out = {}
    for name, body in sections(path).items():
        if name.startswith("gcode_macro ") and not name.split()[1].startswith("_"):
            out[name.split()[1]] = set(re.findall(r"params\.([A-Z_]+)", gcode_body(body)))
    return out


def initial_variables(path: Path = MACHINE) -> dict[str, str]:
    body = sections(path)["gcode_macro _CC"]
    return dict(re.findall(r"^variable_([a-z_]+):\s*(\S+)", body, re.M))


# ---- the wall's width (T-0177; one config at every width since T-0263) ------------------------------------------

def stream_columns(text: str) -> int | None:
    """The wall width a stream was recorded at (`; columns: N`, written by simulation/e2e/stream.py), or None."""
    m = re.search(r"^; columns: (\d+)\s*$", text, re.M)
    return int(m.group(1)) if m else None


def check_shims() -> list[str]:
    """The replay-only macros must say what machine.cfg says: _SIM_IDLE is [idle_timeout]'s gcode word for word, and
    _SIM_RESTART sets every state variable it touches to machine.cfg's starting value, and touches every one a
    machine.cfg macro writes (a restart starts them all again; T-0263: `wall_travel` was left over). And the idle script
    touches neither the pump nor the valve, so a card held through it stays on the cup (T-0397)."""
    problems = []
    machine, replay = sections(MACHINE), sections(REPLAY)
    if gcode_body(machine["idle_timeout"]) != gcode_body(replay["gcode_macro _SIM_IDLE"]):
        problems.append("_SIM_IDLE differs from machine.cfg [idle_timeout]")
    for pin in re.findall(r"\bPIN=(pump|valve)\b|\b(RELEASE)\b", gcode_body(machine["idle_timeout"])):      # _SIM_STILL_ON cannot read them (T-0397)
        problems.append(f"machine.cfg [idle_timeout] touches {''.join(pin)}: a card held over an open tray would fall")
    start = initial_variables()
    restart = re.findall(r"MACRO=_CC VARIABLE=(\w+) VALUE=(\S+)", gcode_body(replay["gcode_macro _SIM_RESTART"]))
    for var, value in restart:
        if float(value) != float(start[var]):
            problems.append(f"_SIM_RESTART sets {var}={value}, machine.cfg starts it at {start[var]}")
    written = {v for body in machine.values() for v in re.findall(r"MACRO=_CC VARIABLE=(\w+)", gcode_body(body))}
    for var in sorted(written - {v for v, _ in restart}):
        problems.append(f"_SIM_RESTART leaves _CC.{var} as it was; a restart starts it at {start[var]}")
    return problems


# ---- one stream ----------------------------------------------------------------------------------------------

def parse_stream(text: str) -> tuple[dict[int, tuple[str, str]], list[tuple[int, str, str]], dict[int, str]]:
    """Steps (n → (twin's answer, the command line)), the static problems (step, kind, detail), and the twin's text for
    each refusal that carries one (step → `; text:` on its `_SIM_STEP`, T-0264)."""
    known = firmware_commands()
    steps: dict[int, tuple[str, str]] = {}
    problems = []
    texts: dict[int, str] = {}
    step, answer = 0, "ok"
    for raw in text.splitlines():
        line, _, comment = raw.partition(";")
        line = line.strip()
        if not line:
            continue
        m = re.match(r"^_SIM_STEP N=(\d+) TWIN=(\S+)$", line)
        if m:
            step, answer = int(m.group(1)), m.group(2)
            if comment.strip().startswith("text:"):
                texts[step] = comment.strip()[len("text:"):].strip()
            continue
        if line.startswith("_SIM_"):
            continue
        word, *args = line.split()
        if step in steps:
            problems.append((step, "command", f"two commands after one _SIM_STEP: {line}"))
        steps[step] = (answer, line)
        if word not in known:
            problems.append((step, "command", f"not a firmware command: {line}"))
            continue
        for arg in args:
            key = arg.split("=", 1)[0]
            if "=" not in arg or key not in known[word]:
                problems.append((step, "parameter", f"{word} does not read {arg}: {line}"))
    return steps, problems, texts


def klipper_errors(log: str) -> tuple[dict[int, list[str]], list[str], int]:
    """From Klipper's log: the errors after each SIM_STEP marker, the errors before any marker, and the markers seen."""
    per: dict[int, list[str]] = {}
    before: list[str] = []
    step, seen = 0, 0
    for line in log.splitlines():
        if line.startswith("DEBUG:"):
            continue
        m = re.match(r"^INFO:root:SIM_STEP (\d+) ", line)
        if m:
            step, seen = int(m.group(1)), seen + 1
            continue
        err = None
        m = re.match(r"^ERROR:root:Error evaluating '[^']*': gcode\.CommandError: (.*)$", line)
        if m:
            err = m.group(1)
        elif line.startswith("INFO:root:Unknown command:"):
            err = line.split(":", 2)[2]                    # Klipper answers an unknown command at INFO, also inside a macro (T-0195)
        elif line.startswith("WARNING:root:Reactor ") and " busy for " in line:
            pass                                           # the host's own timing note (batch mode runs flat out), not an error
        elif line.startswith("WARNING:root:") and not line.startswith("WARNING:root:Error evaluating"):
            err = line.split(":", 2)[2]                    # Klipper's own command errors: Move out of range, Must home…
        elif re.search(r"Config error|Internal error|Unhandled exception|^!! |[Ss]hutdown", line):
            err = line
        if err is not None:
            (per.setdefault(step, []) if step else before).append(err.strip())
    return per, before, seen


def clock_problems(log: str) -> tuple[list[tuple[int, str, str]], list[float]]:
    """Each `_SIM_CLOCK` pair in the log (a bare one before a MEASURE_WALL, one with PLANNED= after): the step it
    belongs to, the twin's planned seconds and Klipper's. Returns the problems and every difference (Klipper - twin)."""
    problems, diffs = [], []
    step, start = 0, None
    for line in log.splitlines():
        m = re.match(r"^INFO:root:SIM_STEP (\d+) ", line)
        if m:
            step = int(m.group(1))
            continue
        m = re.match(r"^INFO:root:SIM_CLOCK (\S+) (\S+) ([\d.]+)$", line)
        if not m:
            continue
        planned, moves, t = m.group(1), m.group(2), float(m.group(3))
        if planned == "-":
            start = t
            continue
        if start is None:
            problems.append((step, "clock", "a _SIM_CLOCK with PLANNED= and none before it"))
            continue
        got, want = t - start, float(planned)
        diff = got - want
        diffs.append(diff)
        if not -CLOCK_CORNER_S - CLOCK_PIECE_S * int(moves) <= diff <= CLOCK_PIECE_S * int(moves):
            problems.append((step, "clock", f"MEASURE_WALL: Klipper planned {got:.4f} s, the twin {want:.4f} s "
                                            f"({int(moves)} pieces, {diff:+.4f} s)"))
        start = None
    return problems, diffs


def judge(steps, static, per, before, seen, texts) -> list[tuple[int, str, str]]:
    problems = list(static)
    for e in before:
        problems.append((0, "klipper", e))
    for n, (answer, line) in sorted(steps.items()):
        errs = per.get(n, [])
        names = [m.group(1) for e in errs for m in [_E_NAME.search(e)] if m]
        if any(e.startswith("Move out of range") for e in errs):
            problems.append((n, "range", f"{line}: {errs[0]}"))
        elif any(e.startswith("Unknown command") for e in errs):
            problems.append((n, "klipper", f"{line}: {errs[0]}"))
        elif answer == "ok":
            if errs:
                problems.append((n, "refused", f"{line}: Klipper said {errs[0]!r}, the twin carried it out"))
        elif not errs:
            problems.append((n, "disagree", f"{line}: the twin refused {answer}, Klipper carried it out"))
        elif names[:1] != [answer] or len(errs) > 1:
            problems.append((n, "disagree", f"{line}: the twin refused {answer}, Klipper said {errs!r}"))
        elif n in texts and errs[0].split(answer, 1)[-1].strip() != texts[n]:
            problems.append((n, "text", f"{line}: the twin refused {answer} {texts[n]!r}, Klipper said {errs[0]!r}"))
    for n in sorted(set(per) - set(steps)):
        problems.append((n, "klipper", f"after step {n} (a _SIM_ macro): {per[n]!r}"))
    if seen != len(steps):
        problems.append((0, "klipper", f"Klipper reached {seen} of {len(steps)} steps"))
    return problems


# Batch mode stops at a refused command: `GCodeDispatch._respond_error` requests `error_exit` whenever the input is a
# file, so klippy goes on only through what it has already read (a few dozen lines) and exits 255 (T-0195; this is
# why a stream used to stop "about 95 steps" after a refused MEASURE_WALL). A live Klipper behind Moonraker answers
# the error and carries on. The replay starts klippy with that one exit switched off for command errors; a shutdown
# still ends the run (`_handle_shutdown` is untouched), and klippy must then exit 0 at the end of the stream.
GO_ON = """
import os, runpy, sys
SWITCH_EPS_MM = %r
klippy = sys.argv[1]
sys.path.insert(0, klippy.rsplit("/", 1)[0])
import gcode
_respond_error = gcode.GCodeDispatch._respond_error
def respond_error(self, msg):
    fileinput, self.is_fileinput = self.is_fileinput, False
    try:
        _respond_error(self, msg)
    finally:
        self.is_fileinput = fileinput
gcode.GCodeDispatch._respond_error = respond_error

# Switches for the replay (T-0229; config/sim-replay.cfg says what each does). Only gcode_button's state and three
# replay-only commands are added (`_SIM_SIGNAL`, for the self-test only: klippy sends itself that signal, T-0496); machine.cfg's press and release scripts run as Klipper would run them.
import extras.gcode_button as gcode_button
_init, _status = gcode_button.GCodeButton.__init__, gcode_button.GCodeButton.get_status
def init(self, config):
    _init(self, config)
    self.sim_striker = None
    self.gcode.register_mux_command("_SIM_BUTTON", "BUTTON", self.name, self.sim_button)
    if self.name == "wall_end":
        self.gcode.register_command("_SIM_STRIKER", self.sim_set_striker)
        self.gcode.register_command("_SIM_SIGNAL", lambda gcmd: os.kill(os.getpid(), gcmd.get_int("SIGNAL")))
def sim_button(self, gcmd):
    self.last_state = gcmd.get_int("STATE", minval=0, maxval=1)
    script = (self.press_template if self.last_state else self.release_template).render()
    if script.strip():
        self.gcode.run_script_from_command(script)
def sim_set_striker(self, gcmd):
    x = gcmd.get_float("X")
    self.sim_striker = x if x > 0 else None
def get_status(self, eventtime=None):
    if self.sim_striker is not None and not self.last_state:
        x = self.printer.lookup_object("toolhead").get_position()[0]
        return {"state": "PRESSED" if x >= self.sim_striker - SWITCH_EPS_MM else "RELEASED"}
    return _status(self, eventtime)
gcode_button.GCodeButton.__init__ = init
gcode_button.GCodeButton.sim_button = sim_button
gcode_button.GCodeButton.sim_set_striker = sim_set_striker
gcode_button.GCodeButton.get_status = get_status
sys.argv = sys.argv[1:]
runpy.run_path(klippy, run_name="__main__")
""" % 0.000001   # simulation/twin/movetime.py SWITCH_EPS_MM: the twin meets the striker the same way


STREAM_LIMIT_S = 300   # a klippy that has not ended by then is killed (T-0496); the longest stream takes a few seconds


NOT_BUILT = f"no Klipper in {WORK}: run simulation/klipper/run.sh config/printer-batch.cfg smoke.gcode first"


def built() -> bool:
    """Whether run.sh has fetched and built Klipper in WORK."""
    return (WORK / "venv/bin/python").exists() and (WORK / "klipper/out/klipper.dict").exists()


def run_klippy(path: Path, config: Path | None = None) -> tuple[str, int, int]:
    """Run a G-code file through Klipper's batch mode, going on after a refusal (`GO_ON`): klippy's log, its exit code
    and how many bytes it wrote for the controller. Also used by test_macros.py (T-0367). Safe to call from several
    threads: the variables file, the one thing the config names outside its folder, is this run's own (T-0496)."""
    py, klippy, dic = WORK / "venv/bin/python", WORK / "klipper/klippy/klippy.py", WORK / "klipper/out/klipper.dict"
    if not built():
        sys.exit(NOT_BUILT)
    with tempfile.TemporaryDirectory() as tmp:
        serial = Path(tmp) / "out.serial"
        own = Path(tmp) / "printer.cfg"              # a later section's option wins over an included one
        own.write_text(f"[include {(config or CONFIG).resolve()}]\n[save_variables]\nfilename: {tmp}/variables.cfg\n")
        try:
            run = subprocess.run([str(py), "-c", GO_ON, str(klippy), str(own), "-i", str(path), "-o", str(serial), "-v", "-d", str(dic)],
                                 capture_output=True, text=True, timeout=STREAM_LIMIT_S)
        except subprocess.TimeoutExpired as e:
            raise RuntimeError(f"klippy did not end within {e.timeout:g} s and was killed") from None
        log = run.stdout + run.stderr
        return log, run.returncode, serial.stat().st_size if serial.exists() else 0


def replay(path: Path, keep: Path | None = None, config: Path | None = None) -> tuple[dict, list[tuple[int, str, str]]]:
    """Run one stream through Klipper (with `config`, or machine.cfg's at every width). Returns a summary and the
    problems (step, kind, detail)."""
    text = path.read_text()
    steps, static, texts = parse_stream(text)
    log, code, out_bytes = run_klippy(path, config)
    if keep is not None:
        keep.mkdir(parents=True, exist_ok=True)
        (keep / (path.stem + ".klippy.log")).write_text("\n".join(l for l in log.splitlines() if not l.startswith("DEBUG:")))
    per, before, seen = klipper_errors(log)
    problems = judge(steps, static, per, before, seen, texts)
    clocks, diffs = clock_problems(log)
    problems += clocks
    if code != 0:                                # batch mode exits 0 when it reached the end of the file (T-0195)
        problems.append((0, "klipper", f"klippy was killed by signal {-code}" if code < 0 else f"klippy exited with {code}"))
    if out_bytes == 0 and steps:
        problems.append((0, "klipper", "Klipper wrote nothing for the controller"))
    summary = {"stream": path.name, "steps": len(steps), "columns": stream_columns(text),
               "refused_by_twin": sum(1 for a, _ in steps.values() if a != "ok"),
               "commands": Counter(l.split()[0] for _, l in steps.values()), "controller_bytes": out_bytes,
               "clock_diffs": diffs}
    return summary, problems


# ---- all of them, side by side (T-0496) -------------------------------------------------------------------------

def processors() -> int:
    """The processors this process may use, not the machine's: a container can be held to fewer."""
    return len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1


def replay_all(paths, keep: Path | None = None, jobs: int | None = None):
    """`replay` of every path, `jobs` at once, yielded in the order given. Threads are enough: the work is klippy's, a
    process each. Whatever goes wrong with one stream becomes that stream's problem, so no stream can end the run or
    leave the report without its name."""
    def one(path: Path):
        try:
            return replay(path, keep)
        except Exception as e:
            return ({"stream": path.name, "steps": 0, "columns": None, "refused_by_twin": 0, "commands": Counter(),
                     "controller_bytes": 0, "clock_diffs": []},
                    [(0, "klipper", f"not replayed: {type(e).__name__}: {e}")])
    with ThreadPoolExecutor(max_workers=jobs or processors()) as pool:
        yield from pool.map(one, paths)


# ---- the check ------------------------------------------------------------------------------------------------

def expected() -> Counter:
    """What bad-stream.gcode says it must be failed for: kind → how often."""
    want = Counter()
    for line in BAD.read_text().splitlines():
        m = re.match(r"^; expect: (\d+) (\w+)$", line)
        if m:
            want[m.group(2)] += int(m.group(1))
    return want


def self_test(keep: Path | None) -> int:
    """bad-stream.gcode must be failed for exactly the problems its `; expect:` lines list."""
    want = expected()
    _, problems = replay(BAD, keep)
    got = Counter(kind for _, kind, _ in problems)
    for n, kind, detail in problems:
        print(f"  step {n}: {kind}: {detail}")
    ok = got == want and set(want) == set(KINDS)
    print(f"{'ok' if ok else 'FAIL'}: bad-stream.gcode failed with {dict(got)}; expected {dict(want)}, every kind once or more")
    return 0 if ok else 1


UNKNOWN = "_NO_SUCH_COMMAND"   # the self-test's planted line: no macro or Klipper command has this name


def planted_machine_cfg(text: str | None = None) -> str:
    """machine.cfg with one unknown command planted as the first line of LIGHTS' macro body, nothing else changed."""
    text = MACHINE.read_text() if text is None else text
    head = re.search(r"^\[gcode_macro LIGHTS\]\s*$.*?^gcode:\s*$", text, re.M | re.S)
    if head is None:
        raise ValueError("machine.cfg: no [gcode_macro LIGHTS] with a gcode: option")
    return text[:head.end()] + f"\n  {UNKNOWN}" + text[head.end():]


def self_test_macro(keep: Path | None) -> int:
    """An unknown command inside a macro body must fail the replay (T-0195). Klipper answers it at INFO, not as an error,
    and carries on, so a stream whose every line is a firmware command could pass with a broken macro. Replays a
    two-step stream against a copy of the config whose LIGHTS macro starts with `_NO_SUCH_COMMAND`: exactly one problem,
    `klipper` at step 1, naming it; the same stream against the real config must pass."""
    with tempfile.TemporaryDirectory() as tmp:
        stream = Path(tmp) / "unknown-in-macro.gcode"
        stream.write_text("; T-0195 self-test: LIGHTS with an unknown command planted in its body\n"
                          "_SIM_STEP N=1 TWIN=ok\nLIGHTS ON=1\n_SIM_STEP N=2 TWIN=ok\nLIGHTS ON=0\n")
        folder = Path(tmp) / "config"
        shutil.copytree(CONFIG.parent, folder)
        (folder / MACHINE.name).write_text(planted_machine_cfg())
        _, planted = replay(stream, keep, folder / CONFIG.name)
        _, clean = replay(stream, None)
    for n, kind, detail in planted + clean:
        print(f"  step {n}: {kind}: {detail}")
    ok = (not clean and len(planted) == 2 and all(k == "klipper" and UNKNOWN in d for _, k, d in planted)
          and [n for n, _, _ in planted] == [1, 2])
    print(f"{'ok' if ok else 'FAIL'}: an unknown command inside LIGHTS failed steps {[n for n, _, _ in planted]} "
          f"as `klipper` (expected [1, 2]); the real LIGHTS passed with {len(clean)} problems")
    return 0 if ok else 1


def self_test_side_by_side() -> int:
    """The way the streams are run (T-0496), through `main` itself with every stream at once: a good stream, the bad one,
    one whose klippy is killed half way, one that cannot be read, and a good one last. Each must be reported once, in the
    order given, for its own fault only, and the run must fail; the good ones alone must pass. Then one whose klippy
    stops answering must fail at the time limit. And no klippy may touch the variables file printer-batch.cfg names,
    which all of them would share."""
    global STREAM_LIMIT_S
    step = "_SIM_STEP N={} TWIN=ok\nLIGHTS ON={}\n"
    good, broken = step.format(1, 1) + step.format(2, 0), step.format(1, 1) + "_SIM_SIGNAL SIGNAL={}\n" + step.format(2, 0)
    shared = Path(re.search(r"^filename: (\S+)$", (CONFIG.parent / "printer-batch.cfg").read_text(), re.M).group(1))
    failures = []

    def run(paths) -> tuple[int, list[tuple[str, str, list[str]]]]:
        """main's exit code, and from its report each stream's word, name and problem lines."""
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = main([*map(str, paths), "--jobs", str(len(paths))])
        report = []
        for line in out.getvalue().splitlines():
            if m := re.match(r"^(ok|known|FAIL) +(\S+\.gcode): ", line):
                report.append((m.group(1), m.group(2), []))
            elif line.startswith("     step ") and report:
                report[-1][2].append(line.strip())
        return code, report

    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name, text in {"good-first": good, "good-last": good, "killed": broken.format(int(signal.SIGKILL)),
                           "stopped": broken.format(int(signal.SIGSTOP))}.items():
            (folder / f"{name}.gcode").write_text(text)
        (folder / "unreadable.gcode").write_bytes(b"\xff\xfe")
        first, killed, unreadable, last, stopped = (folder / f"{n}.gcode" for n in
                                                    ("good-first", "killed", "unreadable", "good-last", "stopped"))
        shared.unlink(missing_ok=True)
        code, report = run([first, BAD, killed, unreadable, last])
        names = [n for _, n, _ in report]
        if names != [first.name, BAD.name, killed.name, unreadable.name, last.name]:
            failures.append(f"reported {names}")
        else:
            words = [w for w, _, _ in report]
            problems = [p for _, _, p in report]
            if code != 1 or words != ["ok", "FAIL", "FAIL", "FAIL", "ok"]:
                failures.append(f"exit code {code}, streams {words}")
            kinds = Counter(p.split(": ")[1] for p in problems[1])
            if kinds != expected():
                failures.append(f"beside others, bad-stream.gcode failed with {dict(kinds)}")
            if not any("killed by signal 9" in p for p in problems[2]):
                failures.append(f"a killed klippy was reported as {problems[2]}")
            if not any("UnicodeDecodeError" in p for p in problems[3]):
                failures.append(f"an unreadable stream was reported as {problems[3]}")
        code, report = run([first, last])
        if code != 0 or [w for w, _, _ in report] != ["ok", "ok"]:
            failures.append(f"two good streams: exit code {code}, {report}")
        limit, STREAM_LIMIT_S = STREAM_LIMIT_S, 5
        try:
            code, report = run([stopped])
        finally:
            STREAM_LIMIT_S = limit
        if code != 1 or not report or not any("did not end within 5 s" in p for p in report[0][2]):
            failures.append(f"a klippy that stops answering: exit code {code}, {report}")
        if shared.exists():
            failures.append(f"a klippy wrote {shared}, which every stream would share")
    for f in failures:
        print(f"  {f}")
    print("FAIL: streams side by side, for the reasons above" if failures else
          "ok: streams side by side: a bad, a killed, an unreadable and a stopped stream each failed by name, and the "
          "good ones beside them passed")
    return 1 if failures else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("streams", nargs="*", type=Path)
    ap.add_argument("--self-test", action="store_true", help="bad-stream.gcode, a broken macro and broken streams beside good ones must fail as they should")
    ap.add_argument("--jobs", type=int, help="streams at once (default: the processors this process may use)")
    ap.add_argument("--logs", type=Path, help="keep each Klipper log (DEBUG lines dropped) in this folder")
    ap.add_argument("--summary", type=Path, help="append a Markdown table to this file (the job summary)")
    a = ap.parse_args(argv)
    shims = check_shims()
    for p in shims:
        print(f"FAIL: {p}")
    if a.self_test:
        return self_test(a.logs) | self_test_macro(a.logs) | self_test_side_by_side() | (1 if shims else 0)
    if not a.streams:
        ap.error("no streams given")
    if not built():
        sys.exit(NOT_BUILT)
    jobs, began = a.jobs or processors(), time.monotonic()
    rows, bad, n_known, total = [], 0, 0, Counter()
    for s, problems in replay_all(a.streams, a.logs, jobs):
        total.update(s["commands"])
        rows.append((s, problems))
        k = known(s["stream"], problems)
        word = "ok  " if not problems and not k else ("known" if k and k[0] == "known" else "FAIL")
        print(f"{word} {s['stream']}: {s['steps']} commands, "
              f"{s['refused_by_twin']} refused by both, {s['controller_bytes']:,} bytes to the controller", flush=True)
        if k:
            print(f"     {k[0]}: {k[1]}")
        for n, kind, detail in problems[:3 if word == "known" else 20]:
            print(f"     step {n}: {kind}: {detail}")
        if word == "known":
            n_known += 1
        else:
            bad += bool(problems) or bool(k)
    print(f"replayed in {time.monotonic() - began:.0f} s, {jobs} at once on {processors()} processors")
    n_cmds = sum(total.values())
    clock = {}
    for s, _ in rows:
        clock.setdefault(s["columns"], []).extend(s["clock_diffs"])
    clock_line = "MEASURE_WALL clocks, Klipper - twin (T-0229): " + (", ".join(
        f"{k or 'as machine.cfg'} columns {len(d)} compared, {min(d):+.4f} to {max(d):+.4f} s"
        for k, d in sorted(clock.items(), key=lambda kv: kv[0] or 0) if d) or "none compared")
    print(clock_line)
    widths = Counter(s["columns"] for s, _ in rows)
    print("streams by wall width: " + ", ".join(f"{k or 'as machine.cfg'} columns {v}" for k, v in sorted(widths.items(), key=lambda kv: kv[0] or 0)))
    print(f"{len(rows) - bad - n_known} of {len(rows)} streams accepted by Klipper, {n_known} known to fail (KNOWN); "
          f"{n_cmds:,} commands: "
          + ", ".join(f"{k} {v:,}" for k, v in total.most_common()))
    if a.summary:
        with a.summary.open("a") as f:
            f.write("\n### Command streams through Klipper (T-0175)\n\n| Stream | Columns | Commands | Refused by both | Problems |\n"
                    "| --- | ---: | ---: | ---: | --- |\n")
            for s, problems in rows:
                f.write(f"| {s['stream']} | {s['columns'] or 'as machine.cfg'} | {s['steps']} | {s['refused_by_twin']} | "
                        f"{'; '.join(f'{k} at {n}' for n, k, _ in problems[:5]) or 'none'} |\n")
            f.write(f"\n{n_cmds:,} commands: " + ", ".join(f"{k} {v:,}" for k, v in total.most_common()) + "\n")
            f.write(f"\n{clock_line}\n")
    return 1 if bad or shims else 0


if __name__ == "__main__":
    sys.exit(main())
