"""What `human/bench/B-002-pick-rig.md` has a person type, taken out of the page and run (T-0546), and the commands of `B-006-base-joint.md` (T-0595).

    run.sh pick_rig.py            (the workflow `bench pages`; about 29 min)

The same real Moonraker and Klipper on the same simulated board as `first_build.py`, on port 7125, but with the machine's three motor drivers
(`board_tmcuart.c`), so that a current is set and HOME has the track motor's step count to compare.

What is not as on the bench:
- the configuration is the machine's own (`machine.cfg`): the rig's, `rig.cfg`, is not written. So `HOME` and `G28 Z` find X and Y as well;
- the switches of setup O and P are read by a second Klipper with nothing in it but what the page has a person add for them;
- the vacuum sensor, the tray switches and the camera are stand-ins (`stand_ins/`); of the scripts that read them this shows that they run and
  what they print, nothing of the parts.

A command Klipper does not know is answered `ok`, and so is one with a misspelt parameter, which is ignored. So every step is held to what the
board did, or to the figures Klipper worked out from it. Each step is a function of the page, so that `test_a_typo_on_the_page_is_found` can run it on a page
with one wrong letter. SKIPPED and JOINT_SKIPPED name the steps with commands that are not run, and why; a step with a new command fails until it is in one of the two.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]

import pi_inputs  # noqa: E402
from page import ANSWER, bullet, note, part  # noqa: E402
from rig import CONFIG, FLOOR_MM, LIGHTS, PER_MM, PUMP, ROOT, VALVE, Rig, State, until  # noqa: E402

PAGE = (ROOT / "human" / "bench" / "B-002-pick-rig.md").read_text()
JOINT = (ROOT / "human" / "bench" / "B-006-base-joint.md").read_text()
DRIVERS = "".join(re.findall(r"(?ms)^\[tmc2209 .*?(?=^\[|\Z)", (CONFIG / "mcu-skr-mini-e3-v3.cfg").read_text()))
MACHINE = (f"[include {CONFIG}/mcu-linux.cfg]\n[include {CONFIG}/machine.cfg]\n"
           + DRIVERS.replace("PC11", "gpio20").replace("PC10", "gpio21"))
Z_ENABLE, Z_DRIVER = 12, 1                  # mcu-linux.cfg; the lift driver's address in mcu-skr-mini-e3-v3.cfg
TOP, FLOOR = -1.0, FLOOR_MM[1]              # where HOME leaves the lift, and where the board's cup switch trips
STOP_X = 660.0                              # B-006: "about 660 mm to the stop at three columns"

SKIPPED = {
    "12": "the 500-cycle script is not written (fw, with rig.cfg)",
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
def rig(tmp_path_factory):
    r = start(tmp_path_factory.mktemp("rig"), MACHINE)
    r.board.stop = round(STOP_X * PER_MM[0])
    yield r
    r.close()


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

    def restart(self, command: str = "FIRMWARE_RESTART", settings: str = "") -> None:
        """FIRMWARE_RESTART, with `settings` after the configuration (a section given twice: the later line holds)."""
        cfg = self.rig.folder / "config" / "printer.cfg"
        cfg.write_text(cfg.read_text().split("# for one step\n")[0] + (f"# for one step\n{settings}" if settings else ""))
        boots = self.rig.board.boots
        assert self.run(f'gc "{command}"').strip() == ANSWER
        assert until(lambda: self.rig.board.boots > boots, 30), "the board did not start again"
        ready(self.rig)


class Trace:
    """The lift while something runs: [(seconds, mm)], looked at every 2 ms."""
    def __init__(self, rig: Rig):
        self.rig, self.at, self._stop = rig, [], threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def _run(self) -> None:
        while not self._stop.wait(0.002):
            self.at.append((time.monotonic(), self.rig.board.pos[2] / PER_MM[2]))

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

def step_L(sh: Shell, page: str) -> None:
    text = steps(page)["L"]
    pi, board, *_ = commands(text)
    said_pi, said_board = re.findall(r'`"\w+_version": "([^"]+)"`', text)
    assert json.loads(sh.run(pi))["result"]["software_version"] == said_pi
    # build_board.sh changed two files, so this board's own version says `-dirty` and when it was built
    assert json.loads(sh.run(board))["result"]["status"]["mcu"]["mcu_version"].startswith(said_board)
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
    sh.gc("M84")
    sh.rig.stand(z=-70.0)
    sh.gc(move)
    sh.gc("M400")
    assert until(lambda: sh.rig.mm[2] == pytest.approx(-65.0, abs=0.02), 3), f"the lift stands at {sh.rig.mm[2]}, 5 mm up is -65"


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
    # what each part sets, and how fast the lift then comes onto its switch: G28 looks for it twice, in the corridor and in the well
    for name, arrivals in (("a", [10, 10]), ("b", [20, 20]), ("c", [10, 2] * 2), ("d", [10, 5] * 2)):
        held.update(re.findall(r"`(\w+): (\d+)`", parts[name]))
        sh.restart(settings="[stepper_z]\n" + "".join(f"{k}: {v}\n" for k, v in held.items()))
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
            sh.restart(restart, f"[printer]\nmax_z_velocity: {v}\nmax_z_accel: {a}\n")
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

JOINT_SKIPPED = {"4.4": "the 1,000-pass script is not written (fw)"}
TRAVEL = r"MEASURE_WALL travel ([\d.]+) mm: (\d) columns"


def joint_steps(page: str) -> dict[str, str]:
    """{step number: its text}."""
    return {n: part(page, f"### Step {n}") for n in re.findall(r"(?m)^### Step (\d+\.\d+) ", page)}


def to_send(text: str) -> list[str]:
    """The commands of a step's "Do:", in its order: words in capitals, misspelt ones too."""
    return [c for c in codes(bullet(text, "Do:")) if re.fullmatch(r"[A-Z_]{4,}( \S+=\S+)*", c) and c != "OPEN"]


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


JOINT_STEPS = {"4.3": five_counts, "4.10": plug_apart, "4.12": slip_on_purpose}


# ---- setup O and P, steps 43 (d) and 44: the switches, as the page has a person write them down ------------------------------

def buttons_config(page: str, cover_line: str = "") -> str:
    """The two sections and the counter, out of the page. `cover_line`: 43 (d)'s, in place of setup O's empty one."""
    o, p = steps(page)["O"], steps(page)["P"]
    line = lambda text, start: next(c for c in codes(text) if c.startswith(start))
    (counter,) = blocks(p)
    return "\n".join([f"[include {CONFIG}/mcu-linux.cfg]", "[printer]", "kinematics: none", "max_velocity: 1", "max_accel: 1", 
                      line(o, "[gcode_button "), line(o, "pin:"), cover_line or line(o, "press_gcode:"),
                      line(p, "[gcode_button "), line(p, "pin:"), line(p, "press_gcode:"), line(p, "release_gcode:"), counter, ""])


def switches(folder: Path, page: str) -> None:
    text = steps(page)
    cover_line = next(c for c in codes(text["43"]) if c.startswith("press_gcode:"))
    r = start(folder, buttons_config(page))
    sh = Shell(r, page)
    try:
        def state(query: str, name: str) -> str:
            (line,) = sh.gc(query)
            assert line.startswith(f"{name}: "), line
            return line.removeprefix(f"{name}: ")

        def lever(pressed: bool) -> None:
            r.board.striker = r.board.pos[0] + (0 if pressed else 1000)
            time.sleep(0.05)

        (cover,), (wall_end, *_, presses) = commands(text["O"]), commands(text["P"])
        assert set(c for s in ("43", "44") for c in commands(text[s]) if not c.startswith("tail ")) == {cover}
        for is_open, word in ((1, "PRESSED"), (0, "RELEASED")) * 2:
            r.board.cover_open = is_open
            assert until(lambda: state(cover, "cover") == word, 2, 0.1), f"the cover loop does not read {word}"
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
        cfg = r.folder / "config" / "printer.cfg"
        cfg.write_text(cfg.read_text().replace("press_gcode:\n", cover_line + "\n", 1))
        sh.restart()
        (tail,) = [c for c in commands(text["43"]) if c.startswith("tail ")]
        home = r.folder / "home"
        (home / "printer_data").mkdir(parents=True, exist_ok=True)
        (home / "printer_data" / "logs").symlink_to(r.folder / "logs")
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
    finally:
        r.close()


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


ALONE = {"O, P, 43, 44": switches, "B": vac, "50, trays": trays, "50, inputs": inputs}


# ---- nothing left out, nothing passed over ---------------------------------------------------------------------------------

def test_every_step_with_a_command_is_run_or_named():
    """`tee` lines and the plain names of a command in other steps are the same scripts again."""
    have = {step for step, text in steps(PAGE).items()
            if [c for c in commands(text) if not c.startswith("python3 vac.py")]}
    run = set(STEPS) | {"O", "P", "43", "44", "50"}
    assert "B" in steps(PAGE) and not run & set(SKIPPED)
    assert have - {"B", "12"} == run | set(SKIPPED) - {"12"}, (have, run)


def test_every_step_of_b006_with_a_command_is_run_or_named():
    have = {n for n, text in joint_steps(JOINT).items() if "- **Do:**" in text and to_send(text)}
    assert have == set(JOINT_STEPS) | set(JOINT_SKIPPED) and not set(JOINT_STEPS) & set(JOINT_SKIPPED), have


def test_b006_sends_a_command_as_b002_does():
    """The same two lines, before the first step that needs them; and no console, which the machine has not."""
    helpers = lambda page: [b for b in blocks(page) if b.startswith("gc() ")]
    assert helpers(JOINT) == helpers(PAGE) and len(helpers(JOINT)) == 1
    assert JOINT.index("\ngc() ") < min(JOINT.index(f"### Step {n} ") for n in (*JOINT_STEPS, *JOINT_SKIPPED))
    assert "console" not in JOINT.lower()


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
    "the counter's variable": ("O, P, 43, 44", "VARIABLE=down VALUE", "VARIABLE=donw VALUE"),
}

JOINT_TYPOS = {
    "a command nobody knows": ("4.3", "then `MEASURE_WALL` five times", "then `MEASURE_WAL` five times"),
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


@pytest.mark.parametrize("step", JOINT_STEPS)
def test_b006_step(rig, step):
    JOINT_STEPS[step](Shell(rig, JOINT), JOINT)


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


@pytest.mark.parametrize("wrong", JOINT_TYPOS, ids=ids)
def test_a_typo_on_b006_is_found(rig, wrong):
    step, was, typo = JOINT_TYPOS[wrong]
    notices(rig, JOINT_STEPS[step], JOINT, was, typo)
