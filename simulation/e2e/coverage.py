#!/usr/bin/env python3
"""What the end-to-end suite exercises of each interface document (T-0176). Writes `COVERAGE.md`.

    python3 simulation/e2e/coverage.py            # runs the suite once (about a minute) and rewrites COVERAGE.md
    python3 simulation/e2e/coverage.py --check    # the same, but fails if COVERAGE.md is not what it would write

It runs `pytest simulation/e2e` in-process with a plugin that watches, per test, without changing what runs:

* every ICD-03 command the twin received (class-level wrappers on `Twin`), its parameters and how it ended,
  classified as the service classifies it (`motion.classify`): ok, an `E_` refusal, a Klipper error, no answer. A
  refusal acted out by `fail_next` is kept apart from one the twin's own checks made (only those are compared with
  Klipper in the replay); a failed HOME is `home_failed`, as the service files it; PARK run by the twin's own idle
  timeout is not a command and is not counted (T-0195). CI runs the suite only through this script, so its streams
  are the ones replayed;
* every status and sensor read through the service's `motion.Link` (ICD-03 section 2, ICD-02);
* the service's public calls (`Machine.intake`, `jam_cleared`, …), the jobs its runner starts (`jobs.Jobs.start`, T-0389)
  and the estimate: the functions ICD-04's endpoints call; and its state-machine transitions, `FAULT` causes and recoveries;
* at the end of each test, from each service's catalog: the ICD-05 move kinds and reasons, the suspect and verified
  causes, and whether the `missing`, `review_queue` and `checkout` views held rows; the identification outcomes
  (ICD-06); the wall's width and numbering, the pocket roles visited (ICD-01); the twin's own events.

Then it writes one table per ICD: each item, whether a test exercises it, and which. Counts are left out on purpose:
recognition results differ by library version (finding T-0043), so only which tests reach an item is stable.
Nothing here is a measurement of a machine.
"""
from __future__ import annotations

import argparse
import functools
import re
import sys
from collections import defaultdict
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "COVERAGE.md"
sys.path.insert(0, str(HERE))

import harness  # noqa: E402  (puts the twin and the service on the path)
import motion  # noqa: E402
import pickplace  # noqa: E402
import twin as twin_mod  # noqa: E402

API = ("intake", "transfer", "retrieve", "reverify", "jam_cleared", "loose_resolved", "fault_cleared",
       "tray_opened", "tray_closed", "stop")


class Collector:
    """A pytest plugin: `facts[key]` is the set of tests that reached `key`."""

    def __init__(self):
        self.facts: dict[str, set[str]] = defaultdict(set)
        self.cur = "?"
        self.worlds: list = []
        self.outcomes: dict[str, str] = {}
        self.firmware_own = 0          # > 0 while the twin's idle timeout runs PARK itself (not a command anyone sent)

    def hit(self, key: str) -> None:
        self.facts[key].add(self.cur)

    # ---- the wrappers -------------------------------------------------------------------------------------------

    def install(self) -> None:
        col = self
        for name in twin_mod.COMMANDS:
            real = getattr(twin_mod.Twin, name)

            def wrapped(self_, *args, __real=real, __name=name, **kwargs):
                if col.firmware_own:                    # machine.cfg's [idle_timeout] parking: no command was sent
                    return __real(self_, *args, **kwargs)
                params = []                             # counted only for a command carried out (T-0195)
                if __name == "touch":
                    bound = col_sig(__real, self_, args, kwargs)
                    if bound.get("samples", 1) != 1:
                        params.append("param:TOUCH:SAMPLES")
                    if bound.get("expect") is not None:
                        params.append("param:TOUCH:EXPECT")
                if __name == "goto_pocket" and args:
                    p = self_.pockets.get(args[0])
                    if p is not None:
                        col.hit(f"role:{'tray:' + p.role if p.tray else p.role}")
                queued = len(self_._fail.get(__name, []))
                try:
                    out = __real(self_, *args, **kwargs)
                except BaseException as err:
                    kind = motion.classify(err)
                    if isinstance(err, twin_mod.FirmwareShutdown):
                        kind = "shutdown"
                    elif __name == "home" and isinstance(err, twin_mod.KlipperError):
                        kind = "home_failed"            # the service files it so (motion.HomeFailed), whatever the phrase
                    injected = len(self_._fail.get(__name, [])) < queued
                    if kind.startswith("refused:") and injected:
                        kind = "injected:" + kind       # fail_next acts a refusal out before the twin's own checks (T-0195)
                    col.hit(f"cmd:{__name}:{kind}")
                    col.hit(f"answer:{kind}")
                    raise
                col.hit(f"cmd:{__name}:ok")
                for key in params:
                    col.hit(key)
                return out
            setattr(twin_mod.Twin, name, functools.wraps(real)(wrapped))

        real_wait = twin_mod.Twin.wait

        def wait(self_, *args, **kwargs):
            col.firmware_own += 1
            try:
                return real_wait(self_, *args, **kwargs)
            finally:
                col.firmware_own -= 1
        twin_mod.Twin.wait = functools.wraps(real_wait)(wait)

        real_get = motion.Link.__getattr__

        def link_get(self_, name):
            if name in motion.READS_LINKED | motion.SENSORS:
                col.hit(f"read:{name}")
            return real_get(self_, name)
        motion.Link.__getattr__ = link_get

        for name in API:
            real = getattr(pickplace.Machine, name)

            def api(self_, *args, __real=real, __name=name, **kwargs):
                col.hit(f"api:{__name}")
                return __real(self_, *args, **kwargs)
            setattr(pickplace.Machine, name, functools.wraps(real)(api))

        real_start = harness.jobs.Jobs.start

        def start(self_, request, *args, **kwargs):
            job_id = real_start(self_, request, *args, **kwargs)
            col.hit(f"job:{request['kind']}")           # accepted: a refusal raises (T-0389)
            return job_id
        harness.jobs.Jobs.start = functools.wraps(real_start)(start)

        real_cancel = harness.jobs.Jobs.cancel

        def cancel(self_, job_id):
            done = real_cancel(self_, job_id)
            if done:
                col.hit("job:cancelled")
            return done
        harness.jobs.Jobs.cancel = functools.wraps(real_cancel)(cancel)

        real_estimate = harness.retrieval.estimate

        def estimate(*args, **kwargs):
            col.hit("api:estimate")
            return real_estimate(*args, **kwargs)
        harness.retrieval.estimate = functools.wraps(real_estimate)(estimate)

        real_init = harness.World.__init__

        def world_init(self_, *args, **kwargs):
            real_init(self_, *args, **kwargs)
            col.worlds.append(self_)
        harness.World.__init__ = world_init

    # ---- pytest hooks --------------------------------------------------------------------------------------------

    def pytest_sessionstart(self, session):
        self.install()

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_call(self, item):
        self.cur = short(item)
        self.worlds = []
        yield
        for w in self.worlds:
            self.harvest(w)

    def pytest_runtest_logreport(self, report):
        if report.when == "call" or (report.when == "setup" and report.outcome != "passed"):
            self.outcomes[report.nodeid] = report.outcome

    def harvest(self, w) -> None:
        m, t = w.m, w.twin
        self.hit(f"width:{w.columns}")
        self.hit(f"numbering:{t.wall.numbering}")
        if t.misplaced:
            self.hit("misplaced")
        if t.carry_track_ys:
            self.hit("rule:carried")
        for kind, *_ in t.events:
            self.hit(f"event:{kind}")
        for prev, signal, state in m.trace:
            self.hit(f"state:{state}")
            if state == "FAULT" and signal != "person_repaired":
                self.hit(f"fault:{signal}")
            if prev == "RECOVER":
                self.hit(f"recover:{signal}")
        db = m.db
        for kind, reason in db.execute("SELECT DISTINCT kind, reason FROM move_log"):
            self.hit(f"move:{kind}")
            if kind == "correction":
                self.hit(f"correction:{reason}")
        for event, cause in db.execute("SELECT DISTINCT event, cause FROM pocket_check_log"):
            self.hit(f"check:{event}:{cause}")
        for view in ("missing", "review_queue", "checkout"):
            if db.execute(f"SELECT 1 FROM {view} LIMIT 1").fetchone():
                self.hit(f"view:{view}")
        for (printing,) in db.execute("SELECT scryfall_id FROM ident_log WHERE source = 'vision'"):
            self.hit(f"ident:{'none' if printing is None else 'exact'}:{'camera' if w.eye or w.lens else 'twin'}")
        if w.lens and db.execute("SELECT 1 FROM service_station_cal").fetchone() and w.twin.time_by.get("focus"):
            self.hit("camera:calibrated")


def col_sig(fn, self_, args, kwargs) -> dict:
    import inspect
    b = inspect.signature(fn).bind(self_, *args, **kwargs)
    b.apply_defaults()
    return dict(b.arguments)


def short(item) -> str:
    return f"{Path(item.fspath).stem}::{item.name}"


# ---- the tables --------------------------------------------------------------------------------------------------

def any_of(*keys):
    return lambda f: set().union(*(f.get(k, set()) for k in keys))


def startswith(prefix):
    return lambda f: set().union(*(v for k, v in f.items() if k.startswith(prefix)))


def klipper_tests() -> dict[str, str]:
    """Where the firmware's own refusals are tested outside the suite: `refuse.gcode` (run.sh) and `test_macros.py`."""
    files = [ROOT / "simulation" / "klipper" / f for f in ("refuse.gcode", "test_macros.py")]
    out = {}
    for name in motion.ERROR_NAMES:
        hits = [f"`{f.relative_to(ROOT)}`" for f in files if f.exists() and name in f.read_text()]
        if hits:
            out[name] = "Also in " + ", ".join(hits)
    return out


KLIPPER_TESTS = klipper_tests()
UNIT_TESTS = sorted((ROOT / "software" / "service").glob("test_*.py")) + sorted((ROOT / "simulation" / "twin").glob("test_*.py"))


def unit_tests(token: str) -> str:
    """The unit-test files outside the suite that name `token`: where an item the suite misses is tested instead."""
    files = [f"`{f.relative_to(ROOT)}`" for f in UNIT_TESTS if token in f.read_text()]
    return ("unit tests only: " + ", ".join(files)) if files else ""


def icd_rows() -> dict[str, tuple[str, list]]:
    """Per ICD: an introduction and rows (item, how to find the tests that reach it, what covers it if none does)."""
    cmd = lambda n: any_of(f"cmd:{n}:ok")
    rows = {}
    rows["ICD-01 mechanical"] = ("Frames, pocket grid, reserved positions, travel, the growing wall.", [
        ("Wall of 3 columns", any_of("width:3"), ""),
        ("Wall of 2 columns", any_of("width:2"), ""),
        ("Wall of 4 columns", any_of("width:4"), ""),
        ("Pockets numbered by column (ICD-01 section 2, the only numbering since T-0177)", any_of("numbering:column"), ""),
        ("A storage pocket visited", any_of("role:storage"), ""),
        ("A scratch pocket visited", any_of("role:scratch"), ""),
        ("The feed tray (input) visited", any_of("role:tray:input"), ""),
        ("The retrieved tray (output) visited", any_of("role:tray:output"), ""),
        ("The reject tray visited", any_of("role:tray:reject"), ""),
        ("The photo station (`GOTO_STATION`)", cmd("goto_station"), ""),
        ("A bin off its drawn centre, inside the offset limit (section 4 and ICD-03 section 6)", any_of("misplaced"), ""),
        ("A column added or removed while the service runs", any_of("event:column_added", "event:column_removed"), "T-0177 / ICD-05 freeze needs (T-0154)"),
    ])
    rows["ICD-02 electrical"] = ("Signals the Pi and the board read; supplies and cables are not simulated.", [
        ("Vacuum sensor read (Pi, I2C)", any_of("read:vacuum_ok"), ""),
        ("Tray seated switches read (Pi GPIO 17 / 27 / 22)", any_of("read:tray_seated"), ""),
        ("A tray opened and closed by a person", any_of("api:tray_opened"), ""),
        ("The cover loop (`^PA0`, read by Klipper): a person opens and closes it (`Twin.open_cover`, T-0229)", any_of("event:cover_opened"),
         "the service reads the loop (`cover_open`) and gets its edges as events (`cover_opened`, `cover_closed`), both since T-0298"),
        ("The wall-end switch (`^PA1`, normally closed, `MEASURE_WALL`)", any_of("cmd:measure_wall:ok"), ""),
        ("No striker found: the end cap off (`MEASURE_WALL` refused `E_WALL_COUNT`)", any_of("cmd:measure_wall:refused:E_WALL_COUNT"), ""),
        ("A sensor read that raises (`sensor_failed`)", any_of("fault:sensor_failed"), unit_tests("sensor_failed")),
    ])
    r3 = []
    for n in twin_mod.COMMANDS:
        note = {"tray_release": "going away (ADR-0016 Amendment 4, T-0165)",
                "park": "the twin's own idle-timeout park is not counted",
                "cal_touch": "sent by `simulation/twin/calibrate.Job` through the service's link (the service's own job, T-0226, runs in `software/service/test_jobs.py`)",
                "set_level_offset": "sent by `simulation/twin/calibrate.Job` through the service's link (the service's own job, T-0226, runs in `software/service/test_jobs.py`)"}.get(n, "")
        r3.append((f"`{n.upper()}` carried out", cmd(n), note))
    r3 += [("`TOUCH SAMPLES=n` carried out", any_of("param:TOUCH:SAMPLES"), "refused only (`SAMPLES=0`); the service never sends it (`pickplace._read_touch`); TH-H2's 0.030 to 0.050 mm band needs it"),
           ("`TOUCH EXPECT=z` carried out", any_of("param:TOUCH:EXPECT"), "refused only (above the head); the service never sends it (`pickplace._read_touch`, T-0137)")]
    elsewhere = {"E_REACH_LIMIT": "in no stream: no command the service sends can ask for the extra reach. `test_macros.py` sends the twin "
                                  "(`Twin._goto`) and the pinned Klipper the same lines and compares every answer (T-0367)"}
    for name in motion.ERROR_NAMES:                       # the twin's own check refused it, so the replay compares Klipper's (T-0195)
        note = elsewhere.get(name, "") + ("; " if name in elsewhere else "") + KLIPPER_TESTS.get(name, "")
        r3.append((f"Refusal `{name}` (section 3 a) by the twin's own check, Klipper's compared in the replay", any_of(f"answer:refused:{name}"),
                   (note.strip("; ") or unit_tests(name))))
    phrase = {v: k for k, v in motion.KLIPPER_PHRASES.items()}
    for kind in sorted(set(motion.KLIPPER_PHRASES.values()) | {"home_failed"}):
        r3.append((f"Klipper error `{kind}` (section 3 b)", any_of(f"answer:{kind}"), unit_tests(kind) or unit_tests(phrase.get(kind, kind))))
    for cause in ("switch_failed", "home_failed", "recovery_failed", "link_lost", "sensor_failed", "cancelled", "shutdown", "stopped"):
        r3.append((f"`FAULT` with cause `{cause}`, then a person clears it", any_of(f"fault:{cause}"),
                   ("a call of the service's own cut off (`motion.Cancelled`), not a job a person cancelled; " if cause == "cancelled" else "") + unit_tests(cause)))
    r3 += [("A firmware shutdown reported by the firmware state (section 3 c)", any_of("answer:shutdown", "event:shutdown"),
            "`test_a_firmware_shutdown_mid_cycle_ends_in_fault_and_a_restart_recovers` (T-0184). " + unit_tests("LOST_COMMS")),
           ("Power cut with a card on the cup", any_of("event:power_loss"), ""),
           ("`firmware_restart`", any_of("event:firmware_restart"), unit_tests("firmware_restart")),
           ("`restart`, in the state `error` (section 3 c)", any_of("event:restart"), unit_tests("next_restart")),
           ("The idle timeout releases the motors (section 4)", any_of("event:idle_off"), ""),
           ("The idle timeout with a card held leaves the motors and the pump on (section 4, T-0397)", any_of("event:idle_held"), ""),
           ("Carried-card travel rule: the cup at or behind the line on every track or lift move with the pump on "
            "(ADR-0016 Amendment 1; asserted by `settled`)", any_of("rule:carried"), ""),
           ("Status read `homed`", any_of("read:homed"), ""),
           ("Status read firmware state (`/printer/info`)", any_of("read:state"), ""),
           ("Status read `_CC.touch_z` (`last_probe_z`)", any_of("read:last_probe_z"), ""),
           ("Status read `_CC.wall_columns` (`wall_columns`, T-0235)", any_of("read:wall_columns"),
            "the twin serves it (`Twin.wall_columns`, T-0245): 0 until `MEASURE_WALL` and after any restart, the starter "
            "held till then; `test_a_restarted_firmware_holds_every_move_to_the_starter_until_the_wall_is_counted_again` "
            "replays the refusal through Klipper; also `simulation/twin/test_wall_count.py`"),
           ("Status read `track_slips` after a `HOME` (section 4: the stalls of the track motor, T-0390)", any_of("read:track_slips"), ""),
           ("A stalled track motor, the cart beside its pockets until a `HOME` (section 4, `Twin.stall_track`; T-0420)", any_of("event:track_stall"), "")]
    rows["ICD-03 motion"] = ("Commands, parameters, errors, rules; the commands also go through real Klipper in T-0175's replay.", r3)
    rows["ICD-04 service API"] = ("Not driven through HTTP here, by design (finding T-0154): each row is the service function an endpoint calls. The HTTP "
                                  "server is `software/service/serve.py` (T-0341); its own tests ask it through a socket, on the twin, and "
                                  "hold every answer to `software/app/openapi.yaml`: `test_serve.py` (the status, Stop now, the guide, the "
                                  "list of routes), `test_jobs.py` and `test_retrieve_job.py` (jobs, the estimate and their refusals), `test_events.py`, `test_attention.py` (questions and answers, a "
                                  "pocket marked suspect), `test_reverify_job.py` and `test_catalog_read.py` (the catalog's reads), all in "
                                  "`software/service/`. `software/app/test_icd04_openapi.py` (T-0219) holds ICD-04 to the same file.", [
        ("`POST /jobs` intake → `Machine.intake`", any_of("api:intake"), ""),
        ("`POST /jobs` retrieve → `jobs._retrieve`, planned by `retrieval.next_move`", any_of("job:retrieve"), ""),
        ("`POST /jobs/{job_id}/cancel` → `Jobs.cancel`, of a `retrieve` job; then `jobs.TIDY` (T-0404)", any_of("job:cancelled"), "other kinds: `test_jobs.py`, "
         "`test_reverify_job.py`, `test_tidy_job.py`, `test_track_slips.py` in `software/service/`"),
        ("No endpoint: the service's own `tidy` job → `jobs._tidy` (2d)", any_of("job:tidy"), ""),
        ("`POST /jobs/estimate` → `retrieval.estimate`", any_of("api:estimate"), ""),
        ("No endpoint: `Machine.retrieve`, the reference for one card (`STATE_MACHINE.md` section 8)", any_of("api:retrieve"), ""),
        ("`reverify` job → `Machine.reverify`", any_of("api:reverify"), ""),
        ("`POST /attention` jam → `Machine.jam_cleared`", any_of("api:jam_cleared"), ""),
        ("`POST /attention` loose card → `Machine.loose_resolved`", any_of("api:loose_resolved"), ""),
        ("`POST /attention` fault → `Machine.fault_cleared`", any_of("api:fault_cleared"), ""),
        ("`POST /jobs` calibrate → `CAL_TOUCH`, `SET_LEVEL_OFFSET`, `SET_POCKET_OFFSET`", lambda f: cmd("cal_touch")(f) & cmd("set_level_offset")(f) & cmd("set_pocket_offset")(f),
         "`World.calibrate` runs `simulation/twin/calibrate.Job` through the service's link; the service's own job (T-0226) over HTTP: `software/service/test_jobs.py`"),
        ("`POST /jobs` calibrate `camera` → `Machine.calibrate_camera`, with the focus sweep", any_of("camera:calibrated"), ""),
        ("`POST /stop` (Stop now, ADR-0025) → `Machine.stop`", any_of("api:stop"), unit_tests("emergency_stop")),
        ("`GET /status`, `/jobs`, `/attention`, `/cards`, `/printings/{scryfall_id}/copies`, `/decks`, `/review`, `/pockets`, `/calibration`, `/guide`", lambda f: set(),
         "served and tested over HTTP: `software/service/test_serve.py`, `test_jobs.py`, `test_attention.py`, `test_catalog_read.py`"),
        ("`GET /events`", lambda f: set(), "served and tested over HTTP: `software/service/test_events.py` (T-0376)"),
        ("`/cards/{card_id}/identity` and `write_off`, `/photos`, `/settings`, the two exports", lambda f: set(),
         "served and tested over HTTP: `software/service/test_corrections.py`, `test_write_off.py`, `test_photos.py` (T-0441, T-0454)"),
    ])
    app_writes = {"remove": "the service writes one for a card it never read, once the reject tray was emptied (T-0382), and for a write-off (T-0454)"}
    r5 = [(f"Move kind `{k}`", any_of(f"move:{k}"), app_writes.get(k, "")) for k in ("intake", "transfer", "checkout", "remove", "correction")]
    r5 += [(f"Correction reason `{r}`", any_of(f"correction:{r}"), unit_tests(r)) for r in ("double", "dropped", "removed_by_hand", "found", "reverify", "missing")]
    for cause in ("height_mismatch", "jam", "obstructed", "pick_failed", "spread", "fault", "user"):
        r5.append((f"Pocket marked suspect: `{cause}` (3.6)", any_of(f"check:suspect:{cause}"),
                   unit_tests(f'"{cause}"') or unit_tests(f"'{cause}'")))
    r5 += [("A suspect pocket verified again", startswith("check:verified:"), ""),
           ("View `missing` holds a card (3.7)", any_of("view:missing"), ""),
           ("View `review_queue` holds a card", any_of("view:review_queue"), ""),
           ("View `checkout` holds a card (3.5)", any_of("view:checkout"), ""),
           ("`service_inflight` read back at recovery (3.9)", startswith("recover:"), "")]
    rows["ICD-05 catalog schema"] = ("What the service wrote, read from each scenario's own catalog after it ran.", r5)
    rows["ICD-06 vision"] = ("The identification call's outcomes as the service receives them.", [
        ("`exact` through the synthetic camera and recognition", any_of("ident:exact:camera"), ""),
        ("`none` (not sure): reject tray and review queue", any_of("ident:none:camera", "ident:none:twin"), ""),
        ("`name_only`", lambda f: set(), "not modelled by the twin or the service yet (ICD-06 section 3, new in the draft)"),
        ("`exact` from the twin's oracle (no camera)", any_of("ident:exact:twin"), ""),
    ])
    return rows


def render(facts: dict[str, set[str]], outcomes: dict[str, str]) -> str:
    passed = sum(1 for o in outcomes.values() if o == "passed")
    lines = ["# What the end-to-end suite covers, by interface document",
             "",
             "Generated by `python3 simulation/e2e/coverage.py` (T-0176); CI checks it is current (`--check`). "
             "Do not edit by hand.",
             "",
             f"From one run of `simulation/e2e`: {len(outcomes)} tests, {passed} passed. "
             "\"By\" names up to three tests that reach the item. "
             "\"Not exercised\" items name what covers them instead, or the task that will. "
             "Everything the twin does is `[assumed]` (`simulation/twin/params.py`); none of this is a measurement.",
             ""]
    total = hit = 0
    for icd, (intro, rows) in icd_rows().items():
        lines += [f"## {icd}", "", intro, "", "| Item | Exercised | By, or instead |", "| --- | --- | --- |"]
        for label, find, note in rows:
            tests = sorted(find(facts))
            total += 1
            hit += bool(tests)
            if tests:
                note = re.sub(r";? ?unit tests only: .*$", "", note).rstrip("; ")
                by = ", ".join(f"`{t.split('::')[1]}`" for t in tests[:3]) + (f" and {len(tests) - 3} more" if len(tests) > 3 else "")
                lines.append(f"| {label} | yes | {by}{'. ' + note if note else ''} |")
            else:
                lines.append(f"| {label} | **no** | {note or '—'} |")
        lines.append("")
    lines.insert(6, f"**{hit} of {total} items exercised.**")
    lines.insert(7, "")
    return "\n".join(lines).rstrip() + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="fail if COVERAGE.md differs from what this run would write")
    a = ap.parse_args(argv)
    col = Collector()
    code = pytest.main([str(HERE), "-q", "-p", "no:cacheprovider", "-W", "ignore"], plugins=[col])
    if code != 0:
        print(f"FAIL: the suite did not pass (pytest exit {code}); COVERAGE.md not written")
        return 1
    text = render(col.facts, col.outcomes)
    if a.check:
        if not OUT.exists() or OUT.read_text() != text:
            print("FAIL: simulation/e2e/COVERAGE.md is not current; run python3 simulation/e2e/coverage.py")
            return 1
        print("ok: COVERAGE.md is current")
        return 0
    OUT.write_text(text)
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
