"""The shell lines of `human/bench/B-007-first-build.md`, taken out of the page and run as they stand (T-0507). `run.sh` runs it after
`live.py`: the same real Moonraker and Klipper on the same simulated board, here on port 7125, which the page's helpers name.

What is not as on the Pi:
- `sudo` is a stand-in that writes down what it was asked and does nothing: there is no `card-catalog` unit here. What the unit would
  start, the service's own program (`serve.Service` with its HTTP server), is started by the test, on port 80;
- step 3.4's loop runs `ROUNDS` times, not as often as the page says; how long the page's count takes is worked out from that;
- the board never loses a step and has no motor driver to count them, so `track_slips` moves only when the test says so.

A command Klipper does not know is answered `ok` too, so the answers alone prove nothing: every pass is also held to where the cart went,
to the pump, and to Klipper's log.
"""
from __future__ import annotations

import json
import os
import re
import statistics
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

import pytest

SERVICE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SERVICE), str(Path(__file__).resolve().parent), str(SERVICE.parents[1] / "simulation" / "twin")]

import hardware  # noqa: E402
import motion  # noqa: E402
import moonraker  # noqa: E402
import serve  # noqa: E402
from rig import CONFIG, PUMP, ROOT, Rig, until  # noqa: E402

PAGE = (ROOT / "human" / "bench" / "B-007-first-build.md").read_text()
UNIT = "card-catalog"                       # release/software/install.sh installs it under this name
ROUNDS = 8                                  # of step 3.4's loop, in place of the page's count
ANSWER = '{"result":"ok"}'                  # what Moonraker prints
WALL = hardware.drawn_wall(3)
MACHINE = (CONFIG / "machine.cfg").read_text()
ACCEL, SPEED = (float(re.search(rf"(?m)^{k}: *(\S+)", MACHINE).group(1)) for k in ("max_accel", "max_velocity"))


def note(*what, sep=" ") -> None:
    print("   ", sep.join(str(w) for w in what), flush=True)


# ---- the page ---------------------------------------------------------------------------------------------------------

def part(page: str, heading: str) -> str:
    """The text under the one heading that starts so, up to the next heading of its depth or above."""
    found = re.findall(rf"(?ms)^(?={re.escape(heading)}\b)(#+) [^\n]*\n(.*?)(?=^#{{1,{heading.index(' ')}}} |\Z)", page)
    assert len(found) == 1, f"{len(found)} headings {heading!r} on the page"
    return found[0][1]


def block(text: str) -> str:
    found = re.findall(r"(?ms)^```\n(.*?)^```$", text)
    assert len(found) == 1, f"{len(found)} code blocks where one was expected"
    return found[0]


def bullet(text: str, name: str) -> str:
    found = re.findall(rf"(?m)^- \*\*{re.escape(name)}\*\*(.*)$", text)
    assert len(found) == 1, f"{len(found)} bullets {name!r}"
    return found[0]


def typed(text: str) -> list[str]:
    """What a sentence tells a person to type: its inline code that starts with a command."""
    return [c for c in re.findall(r"`([^`]+)`", re.sub(r"(?ms)^```$.*?^```$", "", text)) if re.match(r"(gc|ask|sudo) ", c)]


class Pass:
    """Step 3.4's lines as the page has them, or (`second`) as its "record only" bullet changes them."""
    def __init__(self, page: str, rounds: int, second: bool = False, count_wall: bool = True):
        step = part(page, "### Step 3.4")
        self.lines = block(step)
        (count,) = re.findall(r"\$\(seq (\d+)\)", self.lines)
        self.page_rounds = int(count)
        (self.printed,) = re.findall(r"The loop prints one line, `([^`]*)`", bullet(step, "Check:"))
        self.there, self.back = (WALL.pockets[int(p)].xy[0] for p in re.findall(r"POCKET=(\d+)", block(part(PAGE, "### Step 3.4"))))
        if second:
            more = bullet(step, "Then, record only:")
            (self.limit,) = [c for c in typed(more) if "SET_VELOCITY_LIMIT" in c]
            (few, many) = re.search(r"after `MEASURE_WALL` and (\d+) in place of (\d+)", more).groups()
            assert many == count, f"the second pass changes {many}, the lines say {count}"
            assert int(few) < int(many)
            assert self.lines.count('gc "MEASURE_WALL"\n') == 1
            self.lines = self.lines.replace('gc "MEASURE_WALL"\n', f'gc "MEASURE_WALL"\n{self.limit}\n')
        if not count_wall:                       # the wall is still counted from the pass before: 49 s less
            self.lines = self.lines.replace('; gc "MEASURE_WALL"', "")
        self.answers = len(re.findall(r'\bgc "', re.sub(r"(?m)^for .*$", "", self.lines)))
        self.rounds = rounds
        self.lines = self.lines.replace(f"$(seq {count})", f"$(seq {rounds})")


# ---- the machine ------------------------------------------------------------------------------------------------------

class Air:
    def vacuum_ok(self) -> bool:
        return False

    def tray_seated(self, pocket: int) -> bool:
        return True


@pytest.fixture(scope="module")
def rig(tmp_path_factory):
    r = Rig(tmp_path_factory.mktemp("rig"), port=7125).up()
    m = moonraker.MoonrakerMotion(r.api, Air())
    assert until(r.api.exists, 30), "Moonraker did not start"
    assert until(lambda: m.state == motion.READY, 60), m.shutdown_message
    m.close()
    yield r
    r.close()


@pytest.fixture(scope="module")
def shell(rig, tmp_path_factory):
    """`shell(lines, page)`: what a login on the Pi prints for `lines`, the page's helpers pasted first; `shell.sudo` is what
    was asked of `sudo` since the last call."""
    there = tmp_path_factory.mktemp("bin")
    asked = there / "asked"
    (there / "sudo").write_text(f'#!/bin/sh\necho "$*" >> {asked}\n')
    (there / "sudo").chmod(0o755)

    def run(lines: str, page: str = PAGE) -> list[str]:
        asked.write_text("")
        got = subprocess.run(["bash"], input=block(part(page, "## You need")) + lines + "\n", text=True, capture_output=True, timeout=900,
                             env={**os.environ, "PATH": f"{there}:{os.environ['PATH']}"})
        run.sudo = asked.read_text().split("\n")[:-1]
        assert not got.stderr, got.stderr
        return got.stdout.split("\n")[:-1]
    return run


def limit() -> float:
    with urllib.request.urlopen("http://127.0.0.1:7125/printer/objects/query?toolhead=max_accel", timeout=5) as r:
        return json.load(r)["result"]["status"]["toolhead"]["max_accel"]


def send(script: str) -> None:
    urllib.request.urlopen("http://127.0.0.1:7125/printer/gcode/script?" + urllib.parse.urlencode({"script": script}), timeout=60).close()


class Watch:
    """The cart between the two pockets, as the board has it: `legs` is [(to, seconds under way, arrived, pump on all the way)]."""
    def __init__(self, rig: Rig, there: float, back: float):
        self.rig, self.ends = rig, (there, back)
        self.legs, self._stop = [], threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def _run(self) -> None:
        last, left, on = None, None, True
        while not self._stop.wait(0.002):
            x, now = self.rig.mm[0], time.monotonic()
            at = next((e for e in self.ends if abs(x - e) < 0.03), None)
            on = on and bool(self.rig.board.out[PUMP])
            if at is None or at == last:
                if at is not None:                               # still there: the leg begins when it leaves
                    left, on = now, True
                continue
            if last is not None:
                self.legs.append((at, now - left, now, on))
            last, left, on = at, now, True

    def __enter__(self) -> "Watch":
        self._thread.start()
        return self

    def __exit__(self, *_) -> None:
        self._stop.set()
        self._thread.join()


def run_pass(rig, shell, page: str = PAGE, slips: tuple = (), **kw) -> tuple[Pass, list, float]:
    """Run the pass and hold it to all the page says of it. -> the pass, its legs, seconds a round trip."""
    p = Pass(page, **kw)
    before = rig.log.stat().st_size
    with Watch(rig, p.there, p.back) as seen:
        printed = shell(p.lines, page)
    with rig.log.open("rb") as f:
        f.seek(before)
        log = f.read().decode(errors="replace")
    unknown = re.findall(r"Unknown command:?.*", log)
    assert not unknown, unknown
    assert printed.count(ANSWER) == p.answers, "\n".join(printed)
    want = f"{2 * p.rounds} {ANSWER}"
    rest = [line.strip() for line in printed if line != ANSWER]
    assert rest == [*slips[:1], want, *slips[1:]], "\n".join(printed)
    assert p.printed == f"{2 * p.page_rounds} {ANSWER}", f"the page says the loop prints {p.printed!r}"
    assert shell.sudo == [f"systemctl stop {UNIT}"]
    # MEASURE_WALL has gone past both pockets before, and the loop's first leg begins at the well: neither counts.
    legs = seen.legs[-(2 * p.rounds - 1):]
    assert [leg[0] for leg in legs] == [p.back, *[p.there, p.back] * (p.rounds - 1)], seen.legs
    assert all(leg[3] for leg in legs), "the pump was off while the cart ran"
    assert until(lambda: not rig.board.out[PUMP], 2) and rig.mm == (0.0, 0.0, -1.0), "RELEASE and HOME come last"
    return p, legs, (legs[-1][2] - legs[0][2]) / (p.rounds - 1)


def out_s(p: Pass, legs: list) -> float:
    """The middle time of the move to the farther pocket: one move, from rest to rest."""
    return statistics.median(s for to, s, *_ in legs if to == p.there)


def drawn_s(p: Pass, accel: float) -> float:
    return (p.there - p.back) / SPEED + SPEED / accel


# ---- the steps --------------------------------------------------------------------------------------------------------

def test_step_2_4_the_cover_question(rig, shell):
    """`RELEASED` with everything closed, `PRESSED` with a cover raised."""
    (ask,) = typed(bullet(part(PAGE, "### Step 2.4"), "Do:"))
    assert ask in typed(part(PAGE, "## You need")), "the helpers' example is another question"
    for cover_open, word in ((0, "RELEASED"), (1, "PRESSED"), (0, "RELEASED")):
        rig.board.cover_open = cover_open
        time.sleep(0.5)
        (line,) = shell(ask)
        note(ask, "->", line)
        assert json.loads(line)["result"]["status"] == {"gcode_button cover_loop": {"state": word}}
        assert f"`{word}`" in bullet(part(PAGE, "### Step 2.4"), "Check:")


def test_step_3_4_the_long_run(rig, shell):
    assert limit() == ACCEL
    p, legs, round_s = run_pass(rig, shell, rounds=ROUNDS)
    minutes = p.page_rounds * round_s / 60
    note(f"a round trip takes {round_s:.2f} s: the page's {p.page_rounds} take {minutes:.1f} min; the way out "
         f"{out_s(p, legs):.3f} s, {drawn_s(p, ACCEL):.3f} by {SPEED:.0f} mm/s and {ACCEL:.0f} mm/s2")
    (said,) = re.findall(r"runs fast for about (\d+) minutes", part(PAGE, "### Step 3.4"))
    assert f"Run the cart for {said} minutes" in PAGE and minutes == pytest.approx(int(said), abs=1.0)
    assert out_s(p, legs) == pytest.approx(drawn_s(p, ACCEL), abs=0.03)


def test_step_3_4_the_second_pass_and_what_ends_it(rig, shell):
    """The higher limit is in force while the cart runs, and stays: neither `HOME` nor the service's start ends it. The page's last line does."""
    send("SAVE_VARIABLE VARIABLE=track_slips VALUE=3")           # a machine that has slipped before: both lines print, and equal
    p, legs, _ = run_pass(rig, shell, rounds=ROUNDS, second=True, slips=('"track_slips":3', '"track_slips":3'))
    accel = float(re.search(r"ACCEL=(\d+)", p.limit).group(1))
    note(f"{p.limit}: the way out {out_s(p, legs):.3f} s, {drawn_s(p, accel):.3f} by {accel:.0f} mm/s2; the limit afterwards {limit():.0f}")
    assert drawn_s(p, ACCEL) - drawn_s(p, accel) > 0.06
    assert out_s(p, legs) == pytest.approx(drawn_s(p, accel), abs=0.03)
    assert limit() == accel


# One wrong letter each. The first two are answered `ok` by Klipper.
SLIPS = {"a command nobody knows": ('gc "GOTO_POCKET POCKET=8"', 'gc "GOTO_POCKTE POCKET=8"'),
         "the pump's": ('gc "GRIP"', 'gc "GRPI"'),
         "a pocket the macro refuses": ('gc "GOTO_POCKET POCKET=8"', 'gc "GOTO_POCKET POCKET=80"'),
         "the helper's address": ("printer/gcode/script --data", "printer/gcode/scrpt --data")}


@pytest.mark.parametrize("wrong", SLIPS, ids=[k.replace(" ", "-") for k in SLIPS])
def test_a_typo_on_the_page_is_found(rig, shell, wrong):
    was, typo = SLIPS[wrong]
    assert PAGE.count(was) == 1
    with pytest.raises(AssertionError) as e:
        run_pass(rig, shell, PAGE.replace(was, typo), rounds=2, count_wall=False)
    note(f"{typo!r}: {str(e.value).splitlines()[0][:150]}")
    send("RELEASE")
    send("HOME")


def test_a_right_page_passes_where_the_typos_fail(rig, shell):
    run_pass(rig, shell, rounds=2, count_wall=False, slips=('"track_slips":3', '"track_slips":3'))


# ---- the service, on the calibration the firmware holds: from here on the pockets are not where they are drawn ------------------------

@pytest.fixture(scope="module")
def service(rig, tmp_path_factory):
    """The service's own program on the rig's Moonraker and on port 80, started as its unit would start it, with no catalog yet:
    so it takes the calibration the firmware has saved into its record."""
    folder = tmp_path_factory.mktemp("service")
    m = moonraker.MoonrakerMotion(rig.api, Air())
    s = serve.Service(hardware.Hardware(m, None, dict, close=m.close), folder)
    sock = serve.listen("127.0.0.1", 80)
    sock.listen(16)
    server = serve.Server(s.app, access_log=False)
    thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
    thread.start()
    machine = s.machine_thread.machine
    assert until(lambda: machine.state == "IDLE", 150), (machine.state, machine.fault, machine.fault_message)
    yield s
    server.should_exit = True
    thread.join(20)
    s.close()
    sock.close()


@pytest.fixture(scope="module")
def offsets(rig):
    """A calibration in the firmware, sent as the service sends one: {pocket: (dx, dy)}, {level: dz}."""
    pockets = {i: (round(0.01 * i - 0.2, 2), round(0.3 - 0.02 * i, 2)) for i in WALL.pockets}
    levels = {0: -0.35, 1: 0.2}
    for i, (dx, dy) in pockets.items():
        send(f"SET_POCKET_OFFSET POCKET={i} DX={dx} DY={dy}")
    for level, dz in levels.items():
        send(f"SET_LEVEL_OFFSET LEVEL={level} DZ={dz}")
    return pockets, levels


def test_step_3_3_what_the_calibration_found(shell, offsets, service):
    pockets, levels = offsets
    note("after the service's start the limit is", f"{limit():.0f} mm/s2")
    printed = shell(block(part(PAGE, "### Step 3.3")))
    note(*printed, sep="\n    ")
    want = [f"level {level} dz {dz}" for level, dz in levels.items()]
    for k, name in enumerate(("dx", "dy")):
        far = max(pockets, key=lambda i: abs(pockets[i][k]))
        want.append(f"largest {name} {pockets[far][k]} at pocket {far} ; average {round(sum(d[k] for d in pockets.values()) / len(pockets), 2)}")
    assert printed == want


def test_step_3_4_when_done(shell):
    lines = typed(bullet(part(PAGE, "### Step 3.4"), "When done:"))
    printed = shell("\n".join(lines))
    assert printed == [ANSWER] * (len(lines) - 1)
    assert shell.sudo == [f"systemctl start {UNIT}"] and lines[-1].startswith("sudo ")
    assert limit() == ACCEL, "the machine would go on with the second pass's limit"
