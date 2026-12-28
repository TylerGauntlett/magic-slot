"""T-0455: `real_eval.py eval --check` is red when an answer the pipeline's own rule reports as certain is wrong.

The photo model and the pipeline are replaced where `cmd_eval` calls them: the photo carries its scenario and card, and
the answers depend on scenario *and rule*. Each pair has its own wrong count, so a count fixed at 0, taken from another
rule's column or from another scenario's photos shows."""
import json
import sys

import cv2
import numpy as np
import pytest

import real_eval
import recog
import synth

N = 12                                                 # cards; every scenario photographs all of them
# {row of the report: what synth.photograph and Index.measure must be given}, typed here and not read from real_eval
ROWS = {"expected, grey background, hash + OCR": ("expected", 110, True),
        "clean, grey background, hash + OCR": ("clean", 110, True),
        "harsh, grey background, hash + OCR": ("harsh", 110, True),
        "expected, hash only (no OCR)": ("expected", 110, False),
        "expected, matte black background": ("expected", 20, True)}
RULES = ("honest", "number", "legacy")


def _plan(k, rule):
    """(confident and wrong, of those the wrong name, confident) in scenario k under a rule. Within a scenario the three
    rules' wrong counts differ, and so do the scenarios' under one rule."""
    wrong = 1 + (k + 2 * RULES.index(rule)) % 7
    return wrong, k % 2, wrong + 2


@pytest.fixture
def scripted(tmp_path, monkeypatch):
    """N flat grey "cards" (the grey says which). Returns (run, behave): `behave["plan"]` can be replaced, and
    `behave["name_only"]` = (scenario, rule, card) makes that one answer a certain wrong name."""
    for size in ("normal", "large"):
        (tmp_path / size).mkdir()
    sample = []
    for i in range(N):
        sample.append(dict(id=f"id{i}", name=f"Name {i // 2}", set=f"s{i}", collector_number=str(i), stratum="random",
                           frame="2015", image_status="highres_scan", printings_of_name=2,
                           faces=[{"normal": "x", "large": "x"}]))
        for size, wh in (("normal", (recog.CANON_W, recog.CANON_H)), ("large", (672, 936))):
            cv2.imwrite(str(tmp_path / size / f"id{i}.jpg"), np.full((wh[1], wh[0], 3), 10 + 20 * i, np.uint8))
    (tmp_path / "sample.json").write_text(json.dumps(sample))
    (tmp_path / "stats.json").write_text(json.dumps(dict(
        bulk_file="stand-in", bulk_uri_field="x", bulk_updated_at="x", bulk_bytes=1, bulk_read_seconds=1,
        bulk_read_peak_mb=1, objects=N, image_location={}, eligible_printings=200, eligible_names=N,
        printings_whose_name_has_reprints=N, names_with_reprints=N, max_printings_of_one_name=2,
        double_faced_printings=0, by_frame={}, sample_printings=N, sample_names=N // 2, sample_images=N)))
    given = list(ROWS.values())
    behave = {"plan": _plan}

    monkeypatch.setattr(synth, "photograph", lambda img, level, rng, background=110:
                        (level, background, int(round((float(img.mean()) - 10) / 20))))

    class Evidence:
        timings = {}

    def measure(self, photo, use_ocr=True):
        ev = Evidence()
        ev.k, ev.i = given.index((photo[0], photo[1], use_ocr)), photo[2]
        return ev

    def decide(self, ev, rule):
        wrong, wrong_name, conf = behave["plan"](ev.k, rule)
        i = ev.i
        j = (i + 2) % N if i < wrong_name else i ^ 1 if i < wrong else i       # i ^ 1: the same name's other printing
        res = recog.Result(card_id=f"id{j}", name=f"Name {j // 2}", confident=i < conf, name_confident=i < conf,
                           distance=0, reason="scripted")
        if behave.get("name_only") == (ev.k, rule, i):     # a wrong name reported certain, the printing left open
            res.name, res.name_confident = "Another name", True
        return res

    monkeypatch.setattr(recog.Index, "measure", measure)
    monkeypatch.setattr(recog.Index, "decide", decide)

    def run(capsys, *flags, n=N):
        monkeypatch.setattr(sys, "argv", ["real_eval.py", "eval", "--data", str(tmp_path), "--n", str(n), *flags])
        code = None
        try:
            real_eval.main()
        except SystemExit as e:
            code = e.code
        return code, capsys.readouterr().out

    return run, behave


def test_the_pipelines_own_rule_is_the_one_held_to_zero():
    """`eval_faults` holds RULES[0]: it must be the rule recog and the service decide by when none is named."""
    import inspect
    assert real_eval.RULES[0] == inspect.signature(recog.Index.decide).parameters["rule"].default == "honest"
    assert set(real_eval.RULES) == set(RULES)


def test_every_row_counts_the_wrong_answers_of_its_own_rule_and_scenario(scripted, capsys):
    run, _ = scripted
    code, md = run(capsys)
    assert code is None                                # report only, without --check
    lines = md.splitlines()
    for k, row in enumerate(ROWS):
        for rule in RULES:
            wrong, wrong_name, conf = _plan(k, rule)
            assert (f"| {row} | {real_eval.RULE_LABEL[rule]} | {N} | {conf} | {wrong} | {wrong_name} | {N - conf} | "
                    f"{100 * (N - conf) / N:.1f} % |") in lines
        wrong, wrong_name, conf = _plan(k, "honest")
        assert any(x.startswith(f"| {row} | {N} |") and x.endswith(f"| {conf} | {wrong} | {wrong_name} | {N - conf} |") for x in lines), row


def test_check_names_every_row_with_its_own_rules_count(scripted, capsys):
    run, _ = scripted
    code, md = run(capsys, "--check")
    assert isinstance(code, str)                       # a string: Python prints it and exits 1
    said = code.splitlines()
    for k, row in enumerate(ROWS):
        wrong, wrong_name, _ = _plan(k, "honest")
        assert f"::error::{row}: {wrong} of {N} photos confident and wrong (TH-R1b), {wrong_name} of them the wrong card name (TH-R1a)" in said
    assert "## Speed and memory" in md                 # the whole report is printed before the check fails


@pytest.mark.parametrize("bad", range(len(ROWS)))
def test_check_fails_on_one_wrong_answer_in_any_scenario(scripted, capsys, bad):
    run, behave = scripted
    behave["plan"] = lambda k, rule: (int(k == bad and rule == "honest"), 0, 5)
    code, _ = run(capsys, "--check")
    assert code == f"::error::{list(ROWS)[bad]}: 1 of {N} photos confident and wrong (TH-R1b), 0 of them the wrong card name (TH-R1a)"


@pytest.mark.parametrize("bad", range(len(ROWS)))
def test_check_fails_on_a_wrong_name_reported_certain_with_the_printing_open(scripted, capsys, bad):
    run, behave = scripted
    behave["plan"] = lambda k, rule: (0, 0, 5)
    behave["name_only"] = (bad, "honest", 7)
    code, _ = run(capsys, "--check")
    assert code == f"::error::{list(ROWS)[bad]}: 1 of {N} photos with a wrong card name reported as certain (TH-R1a)"


def test_check_passes_when_only_the_compared_rules_are_wrong(scripted, capsys):
    run, behave = scripted
    behave["plan"] = lambda k, rule: (0, 0, 5) if rule == "honest" else (3, 1, 5)
    code, md = run(capsys, "--check")
    assert code is None
    assert f'rule "honest": 0 of {N * len(ROWS)}' in md and f'rule "legacy": {3 * len(ROWS)} of {N * len(ROWS)}' in md


def test_check_fails_when_nothing_was_certain_under_the_pipelines_rule(scripted, capsys):
    run, behave = scripted
    behave["plan"] = lambda k, rule: (0, 0, 0 if rule == "honest" else 5)
    code, _ = run(capsys, "--check")
    assert code.count("::error::") == 1 and "no photo in any scenario was reported confident" in code


def test_check_names_the_row_without_photos(scripted, capsys):
    run, behave = scripted
    behave["plan"] = lambda k, rule: (0, 0, 5)
    code, _ = run(capsys, "--check", n=0)              # --n counts the first scenario only; the others keep their floor
    assert code == f"::error::{next(iter(ROWS))}: no photo was scored"


def test_a_scenario_that_did_not_run_is_a_fault():
    assert real_eval.eval_faults({}) == [f"{row}: no photo was scored" for row in ROWS]
