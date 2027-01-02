"""What `human/bench/B-002-pick-rig.md` has a person type, taken out of the page and run (T-0546), its configuration and its cycle script (T-0596),
and the commands of `B-006-base-joint.md` (T-0595), its 1,000-pass script `lanes/fw/joint_passes.py` too (T-0620).

    run.sh pick_rig.py            (the workflow `bench pages`, in two jobs: `-k "not b006"` and `-k b006`, so a test for B-006 has `b006` in its name)

The same real Moonraker and Klipper on the same simulated board as `first_build.py`, on port 7125, but with the machine's three motor drivers
(`board_tmcuart.c`), so that a current is set and HOME has the track motor's step count to compare.

What is not as on the bench:
- B-002 runs on the rig's own `rig.cfg`, put in as setup L says, B-006 on the machine's `machine.cfg`; both with the pins of the simulated board;
- the cards are a pile that is as high as it has cards in it, a pressure that falls 0.25 s after the valve's pin and the picks the test orders to
  fail (`Cards`). This shows what the cycle script does and writes down, nothing of what a cup does;
- the vacuum sensor, the tray switches and the camera are stand-ins (`stand_ins/`); of the scripts that read them this shows that they run and
  what they print, nothing of the parts.

A command Klipper does not know is answered `ok`, and so is one with a misspelt parameter, which is ignored. So every step is held to what the
board did, or to the figures Klipper worked out from it. Each step is a function of the page, so that `test_a_typo_on_the_page_is_found` can run it on a page
with one wrong letter. SKIPPED and JOINT_SKIPPED name the steps with commands that are not run, and why; a step with a new command fails until it is in one of the two.
"""
from __future__ import annotations

import csv
import io
import json
import os
import random
import re
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE), str(HERE.parents[2] / "lanes" / "fw")]

import joint_passes  # noqa: E402
import params as P  # noqa: E402
import pi_inputs  # noqa: E402
import pick_cycles  # noqa: E402
from page import ANSWER, bullet, note, part  # noqa: E402
from rig import CONFIG, FLOOR_MM, LIGHTS, PER_MM, PUMP, ROOT, VALVE, Rig, State, until  # noqa: E402

PAGE = (ROOT / "human" / "bench" / "B-002-pick-rig.md").read_text()
JOINT = (ROOT / "human" / "bench" / "B-006-base-joint.md").read_text()
DRIVERS = "".join(re.findall(r"(?ms)^\[tmc2209 .*?(?=^\[|\Z)", (CONFIG / "mcu-skr-mini-e3-v3.cfg").read_text()))
PINS = DRIVERS.replace("PC11", "gpio20").replace("PC10", "gpio21")
MACHINE = f"[include {CONFIG}/mcu-linux.cfg]\n[include {CONFIG}/machine.cfg]\n{PINS}"
RIG_CFG = "rig.cfg"                         # beside printer.cfg in the test's folder, as on the Pi
ON_THE_RIG = f"[include {CONFIG}/mcu-linux.cfg]\n{PINS}[include machine.cfg]\n"       # printer.cfg's own line, which setup L's `sed` changes
Z_ENABLE, Z_DRIVER = 12, 1                  # mcu-linux.cfg; the lift driver's address in mcu-skr-mini-e3-v3.cfg
TOP, FLOOR = -1.0, FLOOR_MM[1]              # where HOME leaves the lift, and where the board's cup switch trips
STOP_X = 660.0                              # B-006: "about 660 mm to the stop at three columns"

SKIPPED = {
    "30": "two supplies switched in either order: live.py starts and loses this board in every order; what stays off and cold is the bench's",
}


# ---- the page ---------------------------------------------------------------------------------------------------------

def steps(page: str) -> dict[str, str]:
    """{setup letter or step number: its text}, without the record tables."""
    page = re.sub(r"(?ms)^## [^\n]*\brecord\b.*?(?=^## |\Z)", "", page)
    found = list(re.finditer(r"(?m)^(?:\*\*([A-Z])\. |(\d+)\. | +(\d+b)\. |## )", page))
    return {"".join(filter(None, m.groups())): page[m.start():n.start() if n else None]
            for m, n in zip(found, [*found[1:], None]) if any(m.groups())}


def blocks(text: str) -> list[str]:
    return [re.sub(rf"(?m)^{indent}", "", body) for indent, body in re.findall(r"(?ms)^( *)```\w*\n(.*?)^ *```$", text)]


def codes(text: str) -> list[str]:
    """The inline code of a text, each on one line."""
    return [" ".join(c.split()) for c in re.findall(r"`([^`]+)`", re.sub(r"(?ms)^ *```.*?^ *```$", "", text))]


COMMAND = re.compile(r"(G\d+( |$)|M\d+$|HOME$|PRESSES$|FIRMWARE_RESTART$|[A-Z_]{4,}( [A-Z_]+=\S+)+$|QUERY_|gc |curl |tail |python3 )")


def commands(text: str) -> list[str]:
    return [c for c in codes(text) if COMMAND.match(c)]


def script(page: str, step: str, name: str) -> str:
    """The Python block the step has a person save as `name`."""
    text = steps(page)[step]
    _, after = re.split(rf"[Ss]ave this as `{re.escape(name)}`", text, maxsplit=1)
    return blocks(after)[0]


def number(pattern: str, text: str) -> float:
    (n,) = re.findall(pattern, text)
    return float(n)


# ---- the machine ------------------------------------------------------------------------------------------------------

def start(folder: Path, config: str) -> Rig:
    r = Rig(folder, 7125, config).up()
    r.config = config
    ready(r)
    return r


def ready(r: Rig) -> None:
    def asked() -> bool:
        got = subprocess.run(["curl", "-s", "http://127.0.0.1:7125/printer/info"], capture_output=True, text=True).stdout
        return '"state":"ready"' in got
    assert until(asked, 90, 0.2), r.klipper_says().get("state_message") or "Klipper or Moonraker did not start"


@pytest.fixture(scope="module")
def klippers(tmp_path_factory):
    """One Klipper at a time, because the page's commands name one port: the last one asked for stays."""
    now: dict[str, Rig] = {}

    def get(name: str) -> Rig:
        if name not in now:
            for old in now.values():
                old.close()
            now.clear()
            folder = tmp_path_factory.mktemp(name)
            if name == "rig":
                (folder / "config").mkdir()
                (folder / "config" / "machine.cfg").write_text((CONFIG / "machine.cfg").read_text())
            now[name] = r = start(folder, ON_THE_RIG if name == "rig" else MACHINE)
            r.board.stop = round(STOP_X * PER_MM[0])
            if name == "rig":
                put_in_rig_cfg(Shell(r), PAGE)
        return now[name]
    yield get
    for r in now.values():
        r.close()


@pytest.fixture
def rig(klippers):
    return klippers("rig")


@pytest.fixture
def machine(klippers):
    return klippers("machine")


class Shell:
    """A login on the Pi with the page's helpers pasted."""
    def __init__(self, rig: Rig, page: str = PAGE):
        self.rig, self.page = rig, page
        (self.helpers,) = [b for b in blocks(page) if b.startswith("gc() ")]

    def run(self, lines: str, **env) -> str:
        got = subprocess.run(["bash"], input=f"{self.helpers}{lines}\n", text=True, capture_output=True, timeout=300,
                             env={**os.environ, **env}, cwd=ROOT)
        assert not got.stderr, got.stderr
        return got.stdout

    def gc(self, command: str, look: int = 60) -> list[str]:
        """Send one command as the page says, then look at what Klipper said. -> its lines, without the `// ` before each."""
        assert '"' not in command and "<" not in command and "…" not in command, command
        first, *said = self.run(f'gc "{command}"\nsaid {look}').splitlines()
        assert first == ANSWER, first
        assert command in said, f"`said {look}` does not reach back to the command"
        said = said[len(said) - said[::-1].index(command):]
        unknown = [line for line in said if "Unknown command" in line]
        assert not unknown, unknown
        return [line.removeprefix("// ") for line in said]

    def rig_limits(self) -> dict:
        got = self.run("curl -s 'http://127.0.0.1:7125/printer/objects/query?toolhead=max_velocity,max_accel'")
        return json.loads(got)["result"]["status"]["toolhead"]

    def restart(self, command: str = "FIRMWARE_RESTART", settings: dict | None = None) -> None:
        """FIRMWARE_RESTART, with those `settings` of rig.cfg changed as the page has a person do it; all others as they were."""
        cfg = self.rig.folder / "config" / RIG_CFG
        if cfg.exists():
            text = (CONFIG / RIG_CFG).read_text()
            for name, value in (settings or {}).items():
                text, n = re.subn(rf"(?m)^#set {name}: .*$", f"{name}: {value}", text)
                assert n == 1, f"rig.cfg has {n} lines `#set {name}: `"
            cfg.write_text(text)
        boots = self.rig.board.boots
        assert self.run(f'gc "{command}"').strip() == ANSWER
        assert until(lambda: self.rig.board.boots > boots, 30), "the board did not start again"
        ready(self.rig)


class Trace:
    """The lift (or another axis: 0 is the track) while something runs: [(seconds, mm)], looked at every 2 ms."""
    def __init__(self, rig: Rig, axis: int = 2):
        self.rig, self.axis, self.at, self._stop = rig, axis, [], threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def _run(self) -> None:
        while not self._stop.wait(0.002):
            self.at.append((time.monotonic(), self.rig.board.pos[self.axis] / PER_MM[self.axis]))

    def __enter__(self) -> "Trace":
        self._thread.start()
        return self

    def __exit__(self, *_) -> None:
        self._stop.set()
        self._thread.join()

    def top_speed(self, over: float = 0.3) -> float:
        """mm/s over the fastest stretch of `over` seconds."""
        best, i = 0.0, 0
        for t, z in self.at:
            while t - self.at[i][0] > over:
                i += 1
            if i:
                best = max(best, abs(z - self.at[i][1]) / (t - self.at[i][0]))
        return best

    def arrivals(self) -> list[int]:
        """How fast the lift came onto its home switch, each time, mm/s, over the last 0.5 mm."""
        out, below = [], None
        for t, z in self.at:
            if z < -0.5:
                below = t
            elif z >= 0 and below is not None:
                out.append(round(0.5 / (t - below)))
                below = None
        return out


def go(sh: Shell, move: str) -> Trace:
    """Send a move and wait until it has ended."""
    with Trace(sh.rig) as seen:
        sh.gc(move)
        sh.gc("M400")
    return seen


def touches(said: list[str]) -> tuple[list[float], str]:
    """PROBE_ACCURACY's heights and its last line; `speed=` and `samples=` are in the first."""
    assert said[0].startswith("PROBE_ACCURACY at "), said
    heights = [float(m) for line in said for m in re.findall(r"^probe: .*z=(-?[\d.]+)$", line)]
    assert said[-1].startswith("probe accuracy results:") and "standard deviation" in said[-1], said[-1]
    return heights, said[-1]


def touch(sh: Shell, command: str, count: int, speed: float = 5.0, look: int = 60) -> float:
    """-> the average."""
    said = sh.gc(command, look)
    sh.gc("M400")                                                   # it answers while the lift still makes its last 2 mm up
    heights, last = touches(said)
    assert f"(samples={count} " in said[0] and f" speed={speed:.1f} " in said[0], said[0]
    assert len(heights) == count and heights == pytest.approx([FLOOR] * count, abs=0.05)
    return number(r"average (-?[\d.]+)", last)


def dead(rig: Rig) -> None:
    """Stopped at once and for good: no step, outputs off, Klipper in `shutdown`."""
    assert until(lambda: rig.klipper_says().get("state") == "shutdown", 5)
    assert rig.moving(0.5) == 0 and not rig.board.out[PUMP] and not rig.board.out[VALVE]


# ---- the steps on the machine's own configuration ------------------------------------------------------------------------

def put_in_rig_cfg(sh: Shell, page: str) -> None:
    """Setup L's three lines."""
    (lines,) = [b for b in blocks(steps(page)["L"]) if "rig.cfg" in b]
    home, boots = sh.rig.folder / "home", sh.rig.board.boots
    home.mkdir(exist_ok=True)
    if not (home / "printer_data").exists():
        (home / "printer_data").symlink_to(sh.rig.folder)
    assert sh.run(lines, HOME=str(home)).strip() == ANSWER
    assert until(lambda: sh.rig.board.boots > boots, 30), "the board did not start again"
    ready(sh.rig)
    assert "\n[include rig.cfg]\n" in (sh.rig.folder / "config" / "printer.cfg").read_text()


def step_L(sh: Shell, page: str) -> None:
    text = steps(page)["L"]
    pi, board, *_ = commands(text)
    said_pi, said_board = re.findall(r'`"\w+_version": "([^"]+)"`', text)
    assert json.loads(sh.run(pi))["result"]["software_version"] == said_pi
    # build_board.sh changed two files, so this board's own version says `-dirty` and when it was built
    assert json.loads(sh.run(board))["result"]["status"]["mcu"]["mcu_version"].startswith(said_board)
    put_in_rig_cfg(sh, page)
    assert "E_NOT_HOMED" in sh.run('gc "RIG_POCKET"')                # it is rig.cfg that runs
    query, move, wait, _restart = [c for c in commands(text) if c.startswith("gc ")]
    assert query == 'gc "QUERY_ENDSTOPS"' and move == 'gc "G1 …"' and wait == 'gc "M400"'
    first, *said = sh.run(f"{query}\nsaid").splitlines()
    assert first == ANSWER and "stepper_z:" in said[-1] and len(said) <= 10
    sh.run('gc "QUERY_ENDSTOSP"')
    assert "Unknown command" in sh.run("said"), "a mistyped command does not show as the page says"
    sh.gc("HOME")
    t0 = time.monotonic()
    sh.gc("G1 Z-60 F600")
    assert time.monotonic() - t0 < 3, "`gc` waited for the move"
    sh.run(wait)
    assert sh.rig.mm[2] == -60.0, "M400 did not wait for the move"


def step_M(sh: Shell, page: str) -> None:
    text = steps(page)["M"]
    on, off, lit = commands(text)
    outputs = dict(re.findall(r"\b(HE0|FAN0|FAN1)\s+\(`(\w+)`\)", text))
    for socket, pin in (("HE0", PUMP), ("FAN0", VALVE), ("FAN1", LIGHTS)):
        for command, level in ((on, 1), (off, 0)):
            sh.gc(command.replace("<name>", outputs[socket]))
            assert until(lambda: bool(sh.rig.board.out[pin]) == bool(level), 2), (command, socket)
    lights_script(sh, page, lit)


def lights_script(sh: Shell, page: str, line: str) -> None:
    import cv2  # noqa: PLC0415
    folder = sh.rig.folder / "lit"
    folder.mkdir(exist_ok=True)
    (folder / "lit.py").write_text(script(page, "M", "lit.py"))
    for link in ("software", "simulation", "docs", "cad"):         # the page's "repository's folder", without writing pictures into ours
        if not (folder / link).exists():
            (folder / link).symlink_to(ROOT / link)
    changes, done = [bool(sh.rig.board.out[LIGHTS])], threading.Event()

    def watch() -> None:
        while not done.wait(0.02):
            if (now := bool(sh.rig.board.out[LIGHTS])) != changes[-1]:
                changes.append(now)
    watcher = threading.Thread(target=watch, daemon=True)
    watcher.start()
    line = line.replace("<ExposureTime>", "8000").replace("<AnalogueGain>", "1.0").replace("<best>", "5.0")
    got = subprocess.run(["bash", "-c", line], cwd=folder, text=True, capture_output=True, timeout=120, env=bench_env(
        BENCH_LIGHTS=f"{sh.rig.folder / 'board.state'}:{State.out.offset + LIGHTS}"))
    done.set()
    watcher.join()
    assert got.returncode == 0, got.stderr[-600:]
    assert changes[1 if changes[0] else 0:] == [False, True] * 5, changes     # off and on again, five times
    light = {name: cv2.imread(str(folder / f"{name}.jpg")).mean() for name in ("lit_steady", *(f"lit{n}" for n in range(5)))}
    assert min(light.values()) > 150, light
    sh.gc("SET_PIN PIN=lights VALUE=0")


def step_N(sh: Shell, page: str) -> None:
    (move,) = [c for c in commands(steps(page)["N"])]
    (turned,) = re.findall(r"`dir_pin: (\S+)` in `rig.cfg`", steps(page)["N"])
    sh.gc("M84")
    sh.rig.stand(z=-70.0)
    sh.gc(move)
    sh.gc("M400")
    assert until(lambda: sh.rig.mm[2] == pytest.approx(-65.0, abs=0.02), 3), f"the lift stands at {sh.rig.mm[2]}, 5 mm up is -65"
    sh.restart(settings={"dir_pin": turned})
    sh.gc(move)
    sh.gc("M400")
    assert until(lambda: sh.rig.mm[2] == pytest.approx(-70.0, abs=0.02), 3), f"with {turned} the lift does not turn the other way: {sh.rig.mm[2]}"
    sh.restart()


def step_11(sh: Shell, page: str) -> None:
    text = steps(page)["11"]
    asked = [c for c in commands(text) if c.startswith("PROBE")]
    assert len(asked) == 3, asked
    look = int(number(r"`said (\d+)`", text))
    sh.gc("HOME")
    for command, speed in zip(asked, (5.0, 10.0, 20.0)):
        touch(sh, command, 50, speed, look)


def step_11b(sh: Shell, page: str) -> None:
    text = steps(page)["11b"]
    (_lower, thirty) = commands(text)
    sh.gc("HOME")
    touch(sh, thirty, 30, look=int(number(r"`said (\d+)`", text)))


def step_19(sh: Shell, page: str) -> None:
    (off,) = commands(steps(page)["19"])
    sh.gc("HOME")
    assert not sh.rig.board.out[Z_ENABLE]                           # `!Z_ENABLE`: low is on
    sh.gc(off)
    assert until(lambda: sh.rig.board.out[Z_ENABLE], 3), "the lift's motor is still on"


def step_20(sh: Shell, page: str) -> None:
    line, restart, home = commands(steps(page)["20"])
    sh.gc("HOME")
    sh.gc("SET_PIN PIN=pump VALUE=1")
    with Trace(sh.rig) as seen:
        printed = sh.run(line).split()
    assert printed == [ANSWER] * 2, printed
    dead(sh.rig)
    z = sh.rig.mm[2]
    note(f"step 20: stopped at {z} mm, {seen.top_speed():.0f} mm/s")
    assert -100 < z < -40, f"the lift stopped at {z}: not about mid travel"
    assert seen.top_speed() == pytest.approx(50, abs=2)
    sh.restart(restart)
    sh.gc(home)
    assert sh.rig.mm[2] == TOP


def step_29(sh: Shell, page: str) -> None:
    home, ten, off, again = commands(steps(page)["29"])
    averages = []
    for _ in range(2):
        sh.gc(home)
        averages.append(touch(sh, ten, 10))
    more = [c for c in codes(steps(page)["29"]) if re.fullmatch(r"SAMPLES=\d+", c)]
    averages.append(touch(sh, re.sub(r"SAMPLES=\d+", more[0], ten), 30))
    sh.gc(off)
    assert until(lambda: sh.rig.board.out[Z_ENABLE], 3)
    sh.rig.stand(z=sh.rig.mm[2] - 3.0)                              # by hand
    sh.gc(again)
    averages.append(touch(sh, ten, 10))
    assert max(averages) - min(averages) < 0.02, averages


def step_29b(sh: Shell, page: str) -> None:
    text = steps(page)["29b"]
    _full, _raise, query, g28, home, *_ = commands(text)
    words = {word for c in codes(text) for word in re.findall(r"stepper_z:\w+", c)}
    assert len(words) == 2
    seen = set()
    sh.gc("HOME")
    for z in (0.0, -20.0):
        sh.gc(f"G1 Z{z} F600")
        sh.gc("M400")
        seen |= set(re.findall(r"stepper_z:\w+", " ".join(sh.gc(query))))
    assert seen == words, f"Klipper says {seen}, the page {words}"
    parts = dict(zip("abcd", re.split(r"(?m)^ +\([abcd]\) ", text)[1:]))
    held: dict[str, str] = {}
    # what each part sets, and how fast the lift then comes onto its switch
    for name, arrivals in (("a", [10]), ("b", [20]), ("c", [10, 2]), ("d", [10, 5])):
        held.update(re.findall(r"`(\w+): (\d+)`", parts[name]))
        sh.restart(settings=held)
        sh.rig.stand(z=-30.0)
        with Trace(sh.rig) as trace:
            sh.gc(g28 if name in "ab" else home)
        note(f"step 29b ({name}) {held}: onto the switch at {trace.arrivals()} mm/s")
        assert trace.arrivals() == pytest.approx(arrivals, rel=0.15), (name, held)
    sh.restart()


def step_34(sh: Shell, page: str) -> None:
    text = steps(page)["34"]
    ten, stroke, restart, home = commands(text)
    pairs = [(50, 300), *((int(v), int(a)) for v, a in re.findall(r"(\d+) mm/s and\s+(\d+) mm/s²", text))]
    assert len(pairs) == 3, pairs
    for v, a in pairs:
        if v != 50:
            sh.restart(restart, {"max_z_velocity": v, "max_z_accel": a})
        sh.gc(home)
        touch(sh, ten, 10)
        go(sh, "G1 Z-1 F600")                                       # the slow move a person may have made before
        top = max(go(sh, stroke.replace("…", z)).top_speed() for z in ("-140", "-1"))
        note(f"step 34: {v} mm/s asked, {top:.1f} on the board")
        assert top == pytest.approx(v, rel=0.03)
    sh.restart()


def step_37(sh: Shell, page: str) -> None:
    moves = commands(steps(page)["37"])
    assert len(moves) == 4, moves
    sh.gc("HOME")
    for move, z in zip(moves, (-65, -70, -75, -70)):
        go(sh, re.sub(r"<target([+-]\d+)?>", lambda m: str(-70 + int(m[1] or 0)), move))
        assert sh.rig.mm[2] == pytest.approx(z, abs=0.01)


def step_39(sh: Shell, page: str) -> None:
    text = steps(page)["39"]
    ten, start_a, slow, back_a, g28, ten_c, relative, tenth, fine, off_it, absolute, g28_c = commands(text)
    run_step = lambda: (sh.rig.board.driver[Z_DRIVER][0] >> 8) & 31        # IHOLD_IRUN's run current, 0 to 31
    sh.gc("HOME")
    touch(sh, ten, 10)
    # (a): down by 0.025 A, and what Klipper prints for each of the driver's steps
    printed = {float(p): float(a) for p, a in re.findall(r"`(0\.\d\d)A`(?: is)? (0\.\d+)", text)}
    amps = float(re.search(r" CURRENT=([\d.]+)", start_a)[1])
    met = {}
    while amps > 0.18:
        (line,) = sh.gc(re.sub(r" CURRENT=[\d.]+", f" CURRENT={amps:.3f}", start_a))
        met[number(r"^Run Current: ([\d.]+)A", line)] = round((run_step() + 1) * 0.18 / (32 * 0.130 * 2 ** 0.5), 3)
        amps -= 0.025
    assert met == printed, f"Klipper prints {met}, the page says {printed}"
    sh.gc(back_a)
    assert run_step() == 9
    go(sh, "G1 Z-100 F3000")
    assert go(sh, slow.replace("…", "-80")).top_speed() == pytest.approx(10, abs=0.3)
    # (c)
    sh.gc(g28)
    first = touch(sh, ten_c, 10)
    sh.gc(relative)
    z = sh.rig.mm[2]
    for move, mm in ((tenth, -0.1), (tenth, -0.1), (fine, -0.02), (off_it, 20.0)):
        go(sh, move)
        z += mm
        assert sh.rig.board.pos[2] / PER_MM[2] == pytest.approx(z, abs=0.008), move
    sh.gc(absolute)
    sh.gc(g28_c)
    assert touch(sh, ten_c, 10) == pytest.approx(first, abs=0.02)


def step_52(sh: Shell, page: str) -> None:
    healthy, stopped, info = commands(steps(page)["52"])
    text = script(page, "52", "restart.py")
    assert text.count("range(10)") == text.count("< 180") == 1         # ten times; and how long it waits for a board that never restarts
    folder = sh.rig.folder / "restart"
    folder.mkdir(exist_ok=True)
    (folder / "restart.py").write_text(text.replace("range(10)", "range(2)").replace("< 180", "< 20"))
    sh.gc("HOME")
    for line, before in ((healthy, "ready"), (stopped, "shutdown")):
        boots, steps_made = sh.rig.board.boots, sh.rig.board.steps
        printed = sh.run(f"cd {folder}\n{line}").splitlines()
        note(*printed, sep="\n    ")
        assert [p.split(",")[0] for p in printed] == [f"{n}: {before} -> ready" for n in (1, 2)], printed
        assert sh.rig.board.boots == boots + 2 and sh.rig.board.steps == steps_made, "restarts, and nothing moves"
    assert json.loads(sh.run(info))["result"]["state"] == "ready"


def step_53(sh: Shell, page: str) -> None:
    timeout, current, enable, off, restart = commands(steps(page)["53"])
    sh.gc("M84")
    assert until(lambda: sh.rig.board.out[Z_ENABLE], 3)
    (line,) = sh.gc(timeout)
    assert number(r"set to ([\d.]+) s", line) == number(r"TIMEOUT=(\d+)", timeout) > 7200          # longer than the step's two hours
    (line,) = sh.gc(current)
    assert f"`{line}`" in steps(page)["53"], line
    assert [(sh.rig.board.driver[Z_DRIVER][0] >> bits) & 31 for bits in (8, 0)] == [12, 12]        # 0.398 A, run and hold
    sh.gc(enable)
    assert until(lambda: not sh.rig.board.out[Z_ENABLE], 3), "the motor does not hold"
    sh.gc(off)
    assert until(lambda: sh.rig.board.out[Z_ENABLE], 3)
    sh.restart(restart)
    assert (sh.rig.board.driver[Z_DRIVER][0] >> 8) & 31 == 9, "the lift's own current is not back"
    # how long the motors now hold: Klipper has it from its configuration again
    assert "timeout set" not in sh.run("said 5").lower()


def step_55(sh: Shell, page: str) -> None:
    up, stop, restart, home = commands(steps(page)["55"])
    sh.gc("HOME")
    go(sh, "G1 Z-60 F3000")
    sh.gc("SET_PIN PIN=pump VALUE=1")
    sh.gc("SET_PIN PIN=valve VALUE=1")
    sh.gc(up.replace("…", "-1"))
    assert until(lambda: sh.rig.moving(0.1), 3) and sh.rig.board.out[PUMP]
    assert sh.run(stop).strip() == ANSWER
    dead(sh.rig)
    assert -60 < sh.rig.mm[2] < -40, sh.rig.mm
    sh.restart(restart)
    sh.gc(home)


STEPS = {f.__name__.removeprefix("step_"): f for f in (step_L, step_M, step_N, step_11, step_11b, step_19, step_20, step_29, step_29b,
                                                       step_34, step_37, step_39, step_52, step_53, step_55)}


# ---- B-006, chapter 4 ------------------------------------------------------------------------------------------------------

JOINT_SKIPPED: dict[str, str] = {}
TRAVEL = r"MEASURE_WALL travel ([\d.]+) mm: (\d) columns"


def joint_steps(page: str) -> dict[str, str]:
    """{step number: its text}."""
    return {n: part(page, f"### Step {n}") for n in re.findall(r"(?m)^### Step (\d+\.\d+) ", page)}


def to_send(text: str) -> list[str]:
    """The commands of a step's "Do:", in its order: words in capitals, misspelt ones too, and a script's line."""
    return [c for c in codes(bullet(text, "Do:")) if re.fullmatch(r"[A-Z_]{4,}( \S+=\S+)*|python3 .*", c) and c != "OPEN"]


def look_back(sh: Shell, text: str) -> list[str]:
    """What the `said` of a step's "Do:" shows."""
    (said,) = [c for c in codes(bullet(text, "Do:")) if re.fullmatch(r"said( \d+)?", c)]
    return sh.run(said).splitlines()


def shown(text: str, word: str) -> str:
    """The one line of Klipper's that the "Check:" has a person look for, by a word in it."""
    (line,) = {c for c in codes(bullet(text, "Check:")) if c.startswith("// ") and word in c}
    return line


def five_counts(sh: Shell, page: str) -> None:
    text = part(page, "### Step 4.3")
    home, wall = to_send(text)
    assert f"`{wall}` five times" in bullet(text, "Do:")
    sh.gc(home)
    for _ in range(5):
        sh.gc(wall)
    lines = [line for line in look_back(sh, text) if line.startswith("// MEASURE_WALL travel")]
    note(f"B-006 step 4.3: {lines}")
    assert len(lines) == 5, lines
    read = [re.fullmatch("// " + TRAVEL, line).groups() for line in lines]
    assert re.fullmatch("// " + TRAVEL, shown(text, "MEASURE_WALL")), "the page shows another line than Klipper's"
    drawn = dict(zip("234", map(float, re.search(r"(\d+) mm for two columns, (\d+) for three, (\d+) for four", text).groups())))
    setting = lambda name: number(rf"(?m)^variable_{name}: ([\d.]+)", (CONFIG / "machine.cfg").read_text())
    for n, mm in drawn.items():
        assert mm == setting("x0") + setting("pitch_x") * (int(n) * setting("col_pockets") - 1) + setting("striker_gap"), (n, mm)
    rest = [float(t) - drawn[n] for t, n in read]                   # the board's striker stands where three columns have it
    assert {n for _, n in read} == {"3"} and max(map(abs, rest)) <= 0.5 and max(rest) - min(rest) <= 0.5, rest


def plug_apart(sh: Shell, page: str) -> None:
    text = part(page, "### Step 4.10")
    (query,) = to_send(text)
    closed, apart = shown(text, "RELEASED"), shown(text, "PRESSED")
    board = sh.rig.board
    sh.gc("HOME")
    try:
        for is_open, line in ((0, closed), (1, apart), (0, closed)):
            board.cover_open = is_open
            time.sleep(0.5)
            sh.gc(query)
            assert look_back(sh, text)[-1] == line
            if is_open:                                             # "no motor command starts"
                made = board.steps
                refused = sh.run('gc "HOME"')
                assert refused.startswith('{"error":') and "E_COVER_OPEN" in refused, refused
                assert sh.rig.moving(0.5) == 0 and board.steps == made
    finally:
        board.cover_open = 0
        time.sleep(0.5)


def slip_on_purpose(sh: Shell, page: str) -> None:
    text = part(page, "### Step 4.12")
    home, wall, shove, home2, wall2 = to_send(text)
    word = next(c for c in codes(bullet(text, "Check:")) if c.startswith("track motor"))
    sh.gc(home)
    assert not [line for line in sh.gc(home) if word in line]
    before = sh.gc(wall)[-1]
    slips = sh.rig.board.slips
    sh.gc(shove)
    sh.gc("M400")
    slips = sh.rig.board.slips - slips
    said = sh.gc(home2)
    after = sh.gc(wall2)[-1]
    note(f"B-006 step 4.12: {before} | {slips} slips | {said} | {after}")
    (expected,) = re.findall(r"then about ([\d,]+) slips", page)
    assert slips == pytest.approx(int(expected.replace(",", "")), rel=0.05)
    assert [line for line in said if line.startswith(word)], said
    (t1, n1), (t2, n2) = (re.fullmatch(TRAVEL, line).groups() for line in (before, after))
    assert n1 == n2 == "3" and abs(float(t1) - float(t2)) <= 0.5
    copied = [line.removeprefix("// ") for line in look_back(sh, text)]
    assert before in copied and after in copied and [line for line in copied if line.startswith(word)], copied


class PassRun:
    """Step 4.4's line, typed in the login's own folder, with a few passes in place of the thousand."""
    def __init__(self, sh: Shell, page: str, passes: int = 4):
        (line,) = to_send(part(page, "### Step 4.4"))
        assert joint_passes.parse(line.split()[2:]).passes == 1000, line
        line, n = re.subn(r"--passes 1000$", f"--passes {passes}", line)
        assert n == 1, line
        self.home = sh.rig.folder / "home"                          # where the script finds Moonraker's socket, as on the Pi
        self.home.mkdir(exist_ok=True)
        for name, there in (("magic-slot", ROOT), ("printer_data", sh.rig.folder)):
            if not (self.home / name).exists():
                (self.home / name).symlink_to(there)
        self.log = self.home / f"passes-{time.monotonic_ns()}.txt"
        self.proc = subprocess.Popen(["bash", "-c", f"exec {line} --log {self.log}"], cwd=self.home, text=True, stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, env=bench_env(HOME=self.home))

    def under_way(self) -> None:
        """Until the cart is in the middle of a pass."""
        assert until(lambda: self.log.exists() and " passes between " in self.log.read_text(), 120, 0.01), "no pass was begun"
        time.sleep(1.3)

    def end(self, seconds: float = 180) -> str:
        printed, _ = self.proc.communicate(timeout=seconds)
        note(*printed.splitlines(), sep="\n    ")
        return printed


def travels(printed: str) -> list[tuple[float, str]]:
    return [(float(mm), n) for mm, n in re.findall("(?m)^" + TRAVEL, printed)]


def joints_of(columns: int) -> list[float]:
    """Where the cart stands when its pinion is on a joint of the rack, the end cap's last, mm."""
    at = [x / 10 for x in range(0, 9000)]
    return [next(x for x in at if P.rack_under_pinion(x) == n) for n in range(1, columns + 1)]


def joint_run(sh: Shell, page: str) -> None:
    board, passes = sh.rig.board, 4
    sh.gc("HOME")
    with Trace(sh.rig, 0) as seen:
        run = PassRun(sh, page, passes)
        printed = run.end()
    assert run.proc.returncode == 0, printed[-600:]
    (t1, n1), (t2, n2) = travels(printed)
    assert n1 == n2 == "3" and abs(t2 - t1) <= 0.5
    assert f"{passes} passes in " in printed and "no error, no slip" in printed and run.log.read_text() == printed
    x = [mm for _, mm in seen.at]
    for joint in joints_of(3):                                      # each pass once; each of the two MEASURE_WALLs there and back
        crossed = sum((a < joint) != (b < joint) for a, b in zip(x, x[1:]))
        assert crossed == passes + 4, f"the pinion went over the joint at {joint} mm {crossed} times"
    assert seen.top_speed() == pytest.approx(200, abs=4)
    assert sh.rig.mm[2] == TOP and not board.out[PUMP]
    last = [line for line in sh.run("said 30").splitlines() if re.fullmatch("// " + TRAVEL, line)][-1]
    assert last == f"// MEASURE_WALL travel {t2:.2f} mm: 3 columns"  # what the page has a person compare with step 4.3


JOINT_STEPS = {"4.3": five_counts, "4.4": joint_run, "4.10": plug_apart, "4.12": slip_on_purpose}


def passes_slip(sh: Shell) -> None:
    """The track motor loses one pole pair in the middle of a pass: the least a stall can cost."""
    run = PassRun(sh, JOINT)
    run.under_way()
    sh.rig.board.pos[0] -= 64
    printed = run.end()
    (t1, _), (t2, _) = travels(printed)
    assert run.proc.returncode == 1 and "STOPPED: the track motor slipped" in printed and 1 <= t2 - t1 <= 2, printed


def passes_cover(sh: Shell) -> None:
    """A cover is lifted: the pass ends, and nothing moves after it."""
    run = PassRun(sh, JOINT, 1000)
    run.under_way()
    try:
        sh.rig.board.cover_open = 1
        printed = run.end(20)
        assert run.proc.returncode == 1 and "STOPPED: " in printed and "E_COVER_OPEN" in printed and "1 of 1000 passes made" in printed, printed
        assert sh.rig.moving(0.5) == 0 and sh.rig.klipper_says()["state"] == "ready"
    finally:
        sh.rig.board.cover_open = 0
        time.sleep(0.5)


def passes_stopped(sh: Shell, how: int) -> None:
    run = PassRun(sh, JOINT, 1000)
    run.under_way()
    assert sh.rig.moving(0.05)
    run.proc.send_signal(how)
    printed = run.end(20)
    assert run.proc.returncode == 1 and "Stopped: the motors are off" in printed, printed
    dead(sh.rig)
    sh.restart()


def passes_wrong_speed(sh: Shell) -> None:
    """What step 3.4 of B-007 may have left set."""
    sh.gc("SET_VELOCITY_LIMIT ACCEL=1500")
    made = sh.rig.board.steps
    printed = PassRun(sh, JOINT).end(20)
    assert "1500.0 mm/s²" in printed and sh.rig.board.steps == made, printed
    sh.gc(re.search(r"SET_VELOCITY_LIMIT VELOCITY=\d+ ACCEL=\d+", printed)[0])
    assert joint_passes.ACCEL == sh.rig_limits()["max_accel"] and joint_passes.SPEED == sh.rig_limits()["max_velocity"]


PASS_FAULTS = {"a slip": passes_slip, "a cover": passes_cover, "Ctrl-C": lambda sh: passes_stopped(sh, signal.SIGINT),
               "the login goes": lambda sh: passes_stopped(sh, signal.SIGHUP), "another speed": passes_wrong_speed}


class FastTrack:
    """`MoonrakerMotion` without a machine, for a whole run of step 4.4: it slips once, in pass `slip_in`."""
    state, wall_columns, track_slips = "ready", 3, 7                # 7: from earlier sessions

    def __init__(self, slip_in: int | None):
        self.pockets, self.slip_in, self.at, self.lost = joint_passes.moonraker.hardware.drawn_wall(3).pockets, slip_in, None, False
        self.sent: list = []
        self.moonraker = self

    def ask(self, *_):
        return {"status": {"toolhead": {"max_velocity": 200.0, "max_accel": 1000.0}}}

    def home(self) -> None:
        self.sent.append("HOME")
        self.track_slips += self.lost
        self.at, self.lost = None, False

    def measure_wall(self) -> float:
        self.sent.append("MEASURE_WALL")
        self.at = None
        return 654.0 + 1.5 * self.lost

    def goto_pocket(self, n: int) -> None:
        if self.at not in (None, n):
            self.sent.append("pass")
            self.lost |= self.sent.count("pass") == self.slip_in
        self.at = n


# ---- setup O and P, steps 43 (d) and 44: the switches, as the page has a person write them down ------------------------------

def step_switches(sh: Shell, page: str) -> None:
    text = steps(page)
    r = sh.rig
    striker = r.board.striker
    sh.restart()
    try:
        def state(query: str, name: str) -> str:
            # a button's own script may run at that moment: then "cover open" stands there too, or the answer comes a little later
            said = [line for line in sh.gc(query) if line.startswith(f"{name}: ")]
            return said[-1].removeprefix(f"{name}: ") if said else "no answer yet"

        def lever(pressed: bool) -> None:
            r.board.striker = r.board.pos[0] + (0 if pressed else 1000)
            time.sleep(0.05)

        (cover, home, *_), (wall_end, *_, presses) = commands(text["O"]), commands(text["P"])
        assert home == "HOME"
        assert set(c for s in ("43", "44") for c in commands(text[s]) if not c.startswith("tail ")) == {cover, home}
        for is_open, word in ((1, "PRESSED"), (0, "RELEASED")) * 2:
            r.board.cover_open = is_open
            assert until(lambda: state(cover, "cover_loop") == word, 2, 0.1), f"the cover loop does not read {word}"
        for pressed, word in ((False, "RELEASED"), (True, "PRESSED")) * 2:
            lever(pressed)
            assert until(lambda: state(wall_end, "wall_end") == word, 2, 0.1), f"the lever does not read {word}"
        lever(False)
        time.sleep(0.5)
        counts = lambda: [int(n) for n in re.fullmatch(r"presses (\d+), releases (\d+)", sh.gc(presses)[-1]).groups()]
        start_at = counts()
        for _ in range(100):                                       # one of the page's ten rounds, faster than a hand
            lever(True)
            lever(False)
        time.sleep(1)
        assert [b - a for a, b in zip(start_at, counts())] == [100, 100], (start_at, counts())

        # 43 (d): the line in the log, seen by the page's own `tail`
        (tail,) = [c for c in commands(text["43"]) if c.startswith("tail ")]
        home = r.folder / "home"
        watch = subprocess.Popen(["bash", "-c", tail], stdout=subprocess.PIPE, text=True, env={**os.environ, "HOME": str(home)}, start_new_session=True)
        seen: list[float] = []
        threading.Thread(target=lambda: [seen.append(time.monotonic()) for _ in watch.stdout], daemon=True).start()
        time.sleep(1)
        late = []
        try:
            for n in range(1, 6):
                assert len(seen) == n - 1, "a line nobody lifted a cover for"
                t0 = time.monotonic()
                r.board.cover_open = 1
                assert until(lambda: len(seen) == n, 2, 0.01), f"{len(seen)} lines after {n} lifts"
                late.append(seen[-1] - t0)
                r.board.cover_open = 0
                time.sleep(0.3)
        finally:
            os.killpg(watch.pid, 15)
        note(f"step 43 (d): the line is there after {1000 * max(late):.0f} ms at most")
        assert 0 < max(late) < 0.5
        # setup O: what the rig refuses while the loop is open, and after
        r.board.cover_open = 1
        time.sleep(0.3)
        assert "E_COVER_OPEN" in sh.run('gc "HOME"')
        r.board.cover_open = 0
        time.sleep(0.3)
        assert "E_NOT_HOMED" in sh.run('gc "RIG_POCKET"')
        sh.gc("HOME")
    finally:
        r.board.cover_open, r.board.striker = 0, striker


# ---- the scripts that read the Pi's own inputs ---------------------------------------------------------------------------

def bench_env(**more) -> dict:
    return {**os.environ, "PYTHONPATH": str(HERE / "stand_ins"), "PYTHONUNBUFFERED": "1", "PYTHONDONTWRITEBYTECODE": "1", **{k: str(v) for k, v in more.items()}}


class Bench:
    """One of the page's scripts running, with the pressure and the pins a test gives it."""
    def __init__(self, folder: Path, page: str, step: str, name: str, line: str):
        (folder / name).write_text(script(page, step, name))
        self.world = folder / "world.json"
        self.set(101.3, ())
        self.lines: list[str] = []
        python, saved = line.split()
        assert python == "python3" and saved == name, line
        self.proc = subprocess.Popen([python, str(folder / name)], cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     text=True, env=bench_env(BENCH_WORLD=self.world))
        threading.Thread(target=lambda: self.lines.extend(ln.rstrip("\n") for ln in self.proc.stdout), daemon=True).start()

    def set(self, kpa: float, low) -> None:
        new = self.world.with_suffix(".new")
        new.write_text(json.dumps({"kpa": kpa, "low": list(low)}))
        new.replace(self.world)

    def next(self, what, seconds: float = 5) -> str:
        """The first line from now on that `what` is true of."""
        n = len(self.lines)
        got = until(lambda: next((ln for ln in self.lines[n:] if what(ln)), None), seconds)
        assert got, self.lines[-4:]
        return got

    def __enter__(self) -> "Bench":
        return self

    def __exit__(self, *_) -> None:
        self.proc.kill()
        self.proc.wait()


def vac(folder: Path, page: str) -> None:
    line = commands(steps(page)["B"])[0]
    with Bench(folder, page, "B", "vac.py", line) as b:
        for kpa in (101.3, 60.0):
            b.set(kpa, ())
            b.next(lambda ln: re.fullmatch(rf" *[\d.]+ s +{kpa} kPa", ln))


def trays(folder: Path, page: str) -> None:
    line = commands(steps(page)["50"])[0]
    with Bench(folder, page, "50", "trays.py", line) as b:
        assert until(lambda: b.lines, 10), "it did not start"
        for tray, gpio in pi_inputs.TRAY_PINS.items():
            for low, word in (((gpio,), "home"), ((), "out")):
                threading.Timer(0.1, b.set, (101.3, low)).start()
                assert re.fullmatch(rf"tray {tray}: {word}, 1 changes in [\d.]+ ms", b.next(lambda ln: ln.startswith("tray ")))


def inputs(folder: Path, page: str) -> None:
    line = commands(steps(page)["50"])[1]
    with Bench(folder, page, "50", "inputs.py", line) as b:
        b.proc.stdin.write("\n")
        b.proc.stdin.flush()
        first = b.next(lambda ln: "kPa" in ln, 15)
        assert re.search(r"[+-]0\.0 kPa  no card +10:out +0 11:out +0 12:out +0$", first), first
        for tray, gpio in pi_inputs.TRAY_PINS.items():
            for _ in range(20):
                b.set(101.3, (gpio,))
                time.sleep(0.08)
                b.set(101.3, ())
                time.sleep(0.08)
            assert b.next(lambda ln: re.search(rf"\b{tray}:out +20\b", ln))
        b.set(101.3 - 40, ())
        b.next(lambda ln: "-40.0 kPa  HELD" in ln)
        b.set(101.3, ())
        b.next(lambda ln: "no card" in ln)


STEPS["O, P, 43, 44"] = step_switches
ALONE = {"B": vac, "50, trays": trays, "50, inputs": inputs}


# ---- the cycle script: steps 12, 14 to 16, 28, 32 and 54 -------------------------------------------------------------------

T, HANG = pick_cycles.T, -0.2               # how much lower than the card itself a held one trips the switch: made up, to see it measured
GRIPS_S, VENTS_S = 0.25, 0.15               # made up: from the valve's pin to the pressure


class Hands:
    """Who slides the shuttle, puts cards in and counts them."""
    def __init__(self):
        self.pile, self.here, self.held = {"pocket A": 0, "pocket B": 0, "the tray": 0}, "pocket A", 0

    def surface(self) -> float:
        """Where the cup's switch trips now."""
        return FLOOR_MM[0] + (self.pile[self.here] + self.held) * T + (HANG if self.held else 0)

    def clear(self) -> bool:
        return True

    def answer(self, question: str) -> str:
        """What a person does and types. They never touch a pocket while the lift moves or the head is down in one."""
        if where := re.match(r"(pocket [AB]|the tray) under the cup", question):
            assert self.clear(), question
            self.here = where[1]
            if more := re.search(r"(EMPTY)|(ONE)|all (\d+) cards", question):
                self.pile[self.here] = 0 if more[1] else 1 if more[2] else int(more[3])
        elif question.startswith("Count"):
            return " ".join(str(self.pile[name]) for name in re.findall(r"pocket [AB]|the tray", question)[:2])
        elif question.startswith("The tray is empty"):
            self.pile = {**self.pile, "the tray": self.pile["pocket B"], "pocket B": 0}
        return ""


class Cards(Hands):
    """The same with a cup, on the simulated board. `plan` says what each pick does, in order: the cards it takes (0: none, and no vacuum),
    or "drop": one that falls back onto the pile 20 mm up. When it is used up, every pick takes one."""
    def __init__(self, rig: Rig, plan=()):
        super().__init__()
        self.rig, self.plan, self.world = rig, list(plan), rig.folder / "world.json"
        self.trips = True                                           # False: the cup's switch is broken
        self._doomed, self._pressure = False, []                    # [(when, kPa)] to come
        self._kpa(101.3)
        self._end = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _kpa(self, kpa: float) -> None:
        new = self.world.with_suffix(".new")
        new.write_text(json.dumps({"kpa": kpa, "low": []}))
        new.replace(self.world)

    def clear(self) -> bool:
        return self.rig.moving(0.1) == 0 and self.rig.mm[2] >= -101.01

    def _run(self) -> None:
        board, was = self.rig.board, False
        while not self._end.wait(0.001):
            now, z = time.monotonic(), board.pos[2] / PER_MM[2]
            on = bool(board.out[VALVE] and board.out[PUMP])
            if on and not was and z < self.surface() + 0.5:
                what = self.plan.pop(0) if self.plan else 1
                self._doomed = what == "drop"
                self.held = min(1 if self._doomed else what, self.pile[self.here])
                self.pile[self.here] -= self.held
                if self.held:
                    self._pressure.append((now + GRIPS_S, 101.3 - 40))
            if self.held and (was and not on or self._doomed and z > self.surface() + 20):
                self.pile[self.here] += self.held
                self.held, self._doomed = 0, False
                self._pressure.append((now + VENTS_S, 101.3))
            was = on
            if self._pressure and now >= self._pressure[0][0]:
                self._kpa(self._pressure.pop(0)[1])
            board.floor = round((self.surface() if self.trips else -200) * PER_MM[2])

    def close(self) -> None:
        self._end.set()
        self._thread.join()
        self.rig.board.floor = round(FLOOR_MM[1] * PER_MM[2])


class Script:
    """The page's command line running, and somebody at the keyboard."""
    def __init__(self, sh: Shell, line: str, cards: Cards):
        python, script, *args = line.split()
        assert (python, script) == ("python3", "lanes/fw/pick_cycles.py"), line
        self.cards, self.asked, self.printed = cards, [], ""
        self.log = sh.rig.folder / f"picks-{time.monotonic_ns()}.csv"
        self.proc = subprocess.Popen([sys.executable, script, *args, "--log", str(self.log), "--socket", str(sh.rig.api)], cwd=ROOT, text=True,
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=bench_env(BENCH_WORLD=cards.world))
        self._told = threading.Event()
        threading.Thread(target=self._listen, daemon=True).start()

    def _listen(self) -> None:
        while c := self.proc.stdout.read(1):
            self.printed += c
        self.proc.wait()
        self._told.set()

    def question(self, seconds: float = 60) -> str | None:
        """The next question, or None when it has ended."""
        def look():
            if self._told.is_set():
                return "ended"
            tail = self.printed.rsplit("\a", 1)
            return tail[1] if len(tail) == 2 and self.printed.count("\a") > len(self.asked) and tail[1].endswith((") ", "): ", ":) ")) else None
        got = until(look, seconds, 0.01)
        assert got, f"no question for {seconds} s: {self.printed[-400:]}"
        if got == "ended":
            return None
        self.asked.append(got)
        return got

    def type(self, text: str) -> None:
        self.proc.stdin.write(text + "\n")
        self.proc.stdin.flush()

    def until(self, what: str | None = None) -> str | None:
        """Answer every question up to the one with `what` in it, or to the end."""
        while (q := self.question()) is not None:
            if what and what in q:
                return q
            self.type(self.cards.answer(q))
        assert what is None, f"it ended before it asked {what!r}: {self.printed[-600:]}"
        return None

    def rows(self) -> list[dict]:
        with open(self.log, newline="") as f:
            return [r for r in csv.DictReader(f) if r["from"]]


def quiet(rig: Rig) -> None:
    assert until(lambda: not rig.board.out[PUMP] and not rig.board.out[VALVE], 2), "the pump or the valve is still on"
    assert rig.moving(0.5) == 0


def cycle_line(page: str, step: str, **other) -> str:
    """The step's command, with these of its numbers made small."""
    (line,) = [c for c in commands(steps(page)[step]) if "pick_cycles.py --c" in c]
    for name, value in other.items():
        line, n = re.subn(rf"--{name} \d+", f"--{name} {value}", line)
        assert n == 1, line
    return line


def cycle_run(sh: Shell, page: str) -> None:
    """Three cycles of step 12: a pick that misses once, a pocket that runs empty, two cards at once."""
    cards = Cards(sh.rig, [1, 0, 1, 1, 2])
    try:
        s = Script(sh, cycle_line(page, "12", cards=2, cycles=3), cards)
        s.until()
        note(*s.printed.replace("\a", "").splitlines(), sep="\n    ")
        assert s.proc.returncode == 0
        rows = s.rows()
        assert [(r["from"], r["to"]) for r in rows] == [("pocket A", "pocket B")] * 2 + [("pocket B", "pocket A")]
        assert [int(r["attempts"]) for r in rows] == [2, 1, 1] and [int(r["moved"]) for r in rows] == [1, 1, 2]
        assert [r["flags"] for r in rows] == ["", "", "double (2 cards)"]
        floor = FLOOR_MM[0]
        for r, before, there in zip(rows, (2, 1, 2), (0, 1, 0)):
            took = int(r["moved"])
            got = {c: float(r[c]) for c in ("touch_z", "expected_z", "grip_s", "held_kpa", "place_z", "place_expected_z", "vent_s", "cycle_s")}
            assert got["touch_z"] == pytest.approx(floor + before * T, abs=0.02) == got["expected_z"]
            assert got["place_z"] == pytest.approx(floor + (there + took) * T + HANG, abs=0.02)
            assert got["place_expected_z"] == pytest.approx(floor + (there + 1) * T + HANG, abs=0.02)
            # the clock: the pin's own moment, worked out from Klipper's, against the pressure that follows the pin
            assert got["grip_s"] == pytest.approx(GRIPS_S, abs=0.06) and got["vent_s"] == pytest.approx(VENTS_S, abs=0.06), got
            assert got["held_kpa"] == pytest.approx(40, abs=0.1) and 5 < got["cycle_s"] < 20
        for words in ("TH-P1  hand counts that differ from the log: 0 of 1", "doubles the log flagged: 1", "missed at first, then picked: 1", "TH-P5  dropped: 0"):
            assert words in s.printed, words
        assert s.log.with_suffix(".txt").exists() and sh.rig.mm[2] == TOP
        quiet(sh.rig)
    finally:
        cards.close()


def cycle_stops(sh: Shell, page: str) -> None:
    """A card that falls, three picks without vacuum, a login that goes; `q`; Ctrl-C while the lift moves with a card; a switch that never trips."""
    rig = sh.rig
    line = cycle_line(page, "12", cards=2, cycles=4)
    cards = Cards(rig, [1, "drop", 0, 0, 0])
    try:
        s = Script(sh, line, cards)
        assert "pocket A" in s.until("fell off")
        quiet(rig)
        s.type("")
        s.until("Three picks without vacuum")
        quiet(rig)
        assert rig.mm[2] == -101.0
        s.type("")
        s.until("pocket B under the cup, hands")                    # a card hangs on the cup
        assert rig.board.out[PUMP]
        made = rig.board.steps
        s.proc.send_signal(signal.SIGHUP)
        s.until()
        assert rig.board.steps == made, "it moved after the login was gone"
        quiet(rig)
        assert [r["flags"] for r in s.rows()] == ["drop in the lift", "no vacuum in 3 tries", "cut short"]
        assert rig.klipper_says()["state"] == "ready"

        s = Script(sh, line, cards)
        s.until("pocket B under the cup, EMPTY")
        s.type("q")
        s.until()
        assert s.proc.returncode == 0 and "Ended by you. Pump and valve are off and the head is up" in s.printed
        quiet(rig)

        for broken in (False, True):                                # with the first card, as it goes up
            s = Script(sh, line, cards)
            s.until("ONE card")
            s.type(cards.answer(s.asked[-1]))
            assert until(lambda: cards.held and rig.moving(0.05) and rig.mm[2] > -138, 30, 0.01), "no card on the way up"
            if broken:
                cards.trips = False
                s.until()
                assert s.proc.returncode == 1 and "STOPPED: " in s.printed and "No trigger on probe after full movement" in s.printed, s.printed[-400:]
                quiet(rig)
                sh.gc("HOME")
            else:
                s.proc.send_signal(signal.SIGINT)
                s.until()
                assert "motor are off" in s.printed, s.printed[-500:]
                dead(rig)
                assert "FIRMWARE_RESTART" in s.printed and rig.mm[2] < -101, rig.mm
                sh.restart()
    finally:
        cards.close()


def strokes(sh: Shell, page: str) -> None:
    slow, fast = [c for c in commands(steps(page)["54"]) if "--strokes" in c]
    cards = Cards(sh.rig)
    try:
        for line, count, speed in ((slow, 5, 10), (fast, 500, 50)):
            assert f"--strokes {count} --speed {speed}" in line
            with Trace(sh.rig) as seen:
                s = Script(sh, line.replace(f"--strokes {count}", "--strokes 1" if speed == 10 else "--strokes 3"), cards)
                s.until()
            heights = [z for _, z in seen.at]
            assert s.proc.returncode == 0 and "the lift came home +0.000 mm off" in s.printed, s.printed
            assert min(heights) == pytest.approx(-142.3, abs=0.02)
            assert seen.top_speed() == pytest.approx(speed, abs=1.5)        # homing is slower, or as slow
            note(f"step 54: {s.printed.splitlines()[-2:]}")
    finally:
        cards.close()


CYCLES = {"12": cycle_run, "12, its stops": cycle_stops, "54": strokes}
SAME_SCRIPT = {"14": (100, 100), "15": (10, 100), "28": (10, 2000), "32": (100, 100)}         # the cards and cycles the step's text asks for


class Fast(Hands):
    """The cycle script's `Head` and `Line` in one, without a lift: each touch is 0.03 mm (TH-H2) loose, one pick in `of` takes two cards."""
    def __init__(self, seed: int, of: int):
        super().__init__()
        self.dice, self.of, self.doubles, self.moving = random.Random(seed), of, 0, False
        self.slip = 0                                               # cards to miscount, once

    def touch(self, samples: int = 1) -> float:
        return sum(self.dice.gauss(self.surface(), 0.03) for _ in range(samples)) / samples

    def grip(self) -> float:
        two = self.pile[self.here] > 1 and self.dice.random() < 1 / self.of
        self.held = min(1 + two, self.pile[self.here])
        self.pile[self.here] -= self.held
        self.doubles += two
        return 0.0

    def release(self) -> float:
        self.pile[self.here] += self.held
        self.held = 0
        return 0.0

    def since(self, _t: float) -> list[tuple[float, float]]:
        return [(0.1, 40.0 if self.held else 0.0)]

    def first(self, _t: float, what, _wait: float) -> float | None:
        return 0.1 if what(self.since(0)[0][1]) else None

    def holds(self) -> bool:
        return self.held > 0

    def home(self) -> float:
        return 0.0

    over = lift = zero = lambda self: None

    def answer(self, question: str) -> str:
        said = super().answer(question)
        if said and self.slip:
            a, b = map(int, said.split())
            said, self.slip = f"{a} {b - self.slip}", 0
        return said


# ---- nothing left out, nothing passed over ---------------------------------------------------------------------------------

def test_every_step_with_a_command_is_run_or_named():
    """`tee` lines and the plain names of a command in other steps are the same scripts again."""
    have = {step for step, text in steps(PAGE).items()
            if [c for c in commands(text) if not c.startswith("python3 vac.py")]}
    run = {s for step in [*STEPS, "12", "54", *SAME_SCRIPT, "50"] for s in step.split(", ")}
    assert "B" in steps(PAGE) and not run & set(SKIPPED)
    assert have - {"B"} == run | set(SKIPPED), (have, run)


def test_every_step_of_b006_with_a_command_is_run_or_named():
    have = {n for n, text in joint_steps(JOINT).items() if "- **Do:**" in text and to_send(text)}
    assert have == set(JOINT_STEPS) | set(JOINT_SKIPPED) and not set(JOINT_STEPS) & set(JOINT_SKIPPED), have


def test_b006_sends_a_command_as_b002_does():
    """The same two lines, before the first step that needs them; and no console, which the machine has not."""
    helpers = lambda page: [b for b in blocks(page) if b.startswith("gc() ")]
    assert helpers(JOINT) == helpers(PAGE) and len(helpers(JOINT)) == 1
    assert JOINT.index("\ngc() ") < min(JOINT.index(f"### Step {n} ") for n in (*JOINT_STEPS, *JOINT_SKIPPED))
    assert "console" not in JOINT.lower()


@pytest.mark.parametrize("slip_in", [None, 1, 250, 300, 1000])
def test_b006_a_whole_run_of_the_passes(slip_in):
    """All 1,000 in a moment: a HOME after every hundred, MEASURE_WALL first and last, and it ends at the first HOME after a slip."""
    track, said = FastTrack(slip_in), []
    run = joint_passes.Passes(track, 1000, said.append)
    if slip_in is None:
        run.run()
        assert said[-1].endswith("+0.00 mm from before them")
    else:
        with pytest.raises(joint_passes.Stopped, match="slipped in the last 100 of"):
            run.run()
    made = -(-(slip_in or 1000) // 100) * 100
    hundreds = ["HOME", "MEASURE_WALL", *(["pass"] * 100 + ["HOME"]) * (made // 100)]
    assert track.sent == (hundreds if made < 1000 else [*hundreds[:-1], "MEASURE_WALL", "HOME"]) and run.done == made


@pytest.mark.parametrize("step", SAME_SCRIPT)
def test_the_page_asks_the_cycle_script_for_what_the_step_says(step):
    args = pick_cycles.parse(cycle_line(PAGE, step).split()[2:])
    assert (args.cards, args.cycles) == SAME_SCRIPT[step] and args.tray == (step == "32")


@pytest.mark.parametrize("step", SAME_SCRIPT)
def test_a_long_run_counts_right(step, monkeypatch, capsys):
    """Whole steps in a moment: the script's count is the piles' own after every hundred cycles, every double is flagged and nothing else is."""
    for seed in range(5):
        args, fast, log = pick_cycles.parse(cycle_line(PAGE, step).split()[2:]), Fast(seed, 50), io.StringIO()
        monkeypatch.setattr(pick_cycles, "ask", fast.answer)
        run = pick_cycles.Cycles(args, fast, fast, log)
        run.run()
        assert len(run.rows) == args.cycles and {p.name: p.cards for p in (run.a, run.b)}.items() <= fast.pile.items()
        flags = [f for row in run.rows for f in row["flags"]]
        doubles = sum(f.startswith("double (2") for f in flags)
        assert doubles == fast.doubles and "UNFLAGGED" not in log.getvalue()
        assert len(flags) - doubles <= args.cycles / 200, flags     # a touch 0.15 mm out by its own looseness
    fast.slip, args.cycles = 1, 1                                   # a card more in the log than in the hand
    run = pick_cycles.Cycles(args, fast, fast, log)
    run.run()
    assert log.getvalue().count("UNFLAGGED") == 1 and "differ from the log: 1 of 1" in "\n".join(run.numbers())
    capsys.readouterr()                                             # thousands of lines nobody reads


# One wrong letter each, and the step that must notice. Klipper answers the first, third and fourth `ok`.
TYPOS = {
    "a command nobody knows": ("N", "FORCE_MOVE STEPPER", "FORCE_MVOE STEPPER"),
    "a parameter Klipper refuses": ("M", "SET_PIN PIN=<name> VALUE=1", "SET_PIN PIM=<name> VALUE=1"),
    "a parameter Klipper ignores": ("11", "PROBE_ACCURACY PROBE_SPEED=10", "PROBE_ACCURACY PROBE_SPED=10"),
    "a speed": ("34", "(`G1 Z… F6000`)", "(`G1 Z… F600`)"),
    "the stop's address": ("55", "printer/emergency_stop`", "printer/emergency_stp`"),
    "restart.py's address": ("52", '"/printer/firmware_restart"', '"/printer/firmware_restrt"'),
    "the helper": ("19", "printer/gcode/script --data", "printer/gcode/scrpt --data"),
    "vac.py's question": ("B", "bytes([0xAA, 0, 0])", "bytes([0xAB, 0, 0])"),
    "inputs.py's name for the sensor": ("50, inputs", "i._sensor.kpa()", "i._sensr.kpa()"),
    "the cover loop's name": ("O, P, 43, 44", "With nothing in the TH0 socket, `QUERY_BUTTON BUTTON=cover_loop`", "With nothing in the TH0 socket, `QUERY_BUTTON BUTTON=cover_lop`"),
}

JOINT_TYPOS = {
    "a command nobody knows": ("4.3", "then `MEASURE_WALL` five times", "then `MEASURE_WAL` five times"),
    "the script's name": ("4.4", "lanes/fw/joint_passes.py --passes", "lanes/fw/joint_pases.py --passes"),
    "the cover loop's name": ("4.10", "BUTTON=cover_loop", "BUTTON=cover_lop"),
    "the helper": ("4.10", "printer/gcode/script --data", "printer/gcode/scrpt --data"),
}


def ids(name: str) -> str:
    return re.sub(r"[^\w.]+", "-", name)


# These come first: the switches' Klipper needs the port that `rig` then keeps.
@pytest.mark.parametrize("what", ALONE, ids=ids)
def test_on_its_own(tmp_path, what):
    ALONE[what](tmp_path, PAGE)


@pytest.mark.parametrize("wrong", [k for k in TYPOS if TYPOS[k][0] in ALONE], ids=ids)
def test_a_typo_is_found_on_its_own(tmp_path, wrong):
    what, was, typo = TYPOS[wrong]
    assert PAGE.count(was) == 1, was
    with pytest.raises(AssertionError) as e:
        ALONE[what](tmp_path, PAGE.replace(was, typo))
    note(f"{typo!r}: {(str(e.value).splitlines() or ['?'])[0][:150]}")


@pytest.mark.parametrize("step", STEPS)
def test_step(rig, step):
    STEPS[step](Shell(rig), PAGE)


@pytest.mark.parametrize("what", CYCLES, ids=ids)
def test_the_cycle_script(rig, what):
    CYCLES[what](Shell(rig), PAGE)


def notices(rig: Rig, run, page: str, was: str, typo: str) -> None:
    assert page.count(was) == 1, was
    wrong = page.replace(was, typo)
    sh = Shell(rig, wrong)
    with pytest.raises(AssertionError) as e:
        run(sh, wrong)
    note(f"{typo!r}: {(str(e.value).splitlines() or ['?'])[0][:150]}")
    if rig.klipper_says().get("state") == "ready":
        Shell(rig).run('gc "M400"')
    Shell(rig).restart()


@pytest.mark.parametrize("wrong", [k for k in TYPOS if TYPOS[k][0] in STEPS], ids=ids)
def test_a_typo_on_the_page_is_found(rig, wrong):
    step, was, typo = TYPOS[wrong]
    notices(rig, STEPS[step], PAGE, was, typo)


# B-006's come last: they are the finished machine's, so another Klipper starts for them.
@pytest.mark.parametrize("step", JOINT_STEPS)
def test_b006_step(machine, step):
    JOINT_STEPS[step](Shell(machine, JOINT), JOINT)


@pytest.mark.parametrize("wrong", JOINT_TYPOS, ids=ids)
def test_a_typo_on_b006_is_found(machine, wrong):
    step, was, typo = JOINT_TYPOS[wrong]
    notices(machine, JOINT_STEPS[step], JOINT, was, typo)


@pytest.mark.parametrize("fault", PASS_FAULTS, ids=ids)
def test_the_passes_of_b006_end_safely(machine, fault):
    PASS_FAULTS[fault](Shell(machine, JOINT))
