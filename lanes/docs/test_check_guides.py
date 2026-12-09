"""Each rule of check_guides.py fails on a step that breaks it (T-0115). Run: python3 -m pytest lanes/docs -q"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_guides as cg  # noqa: E402

IDS = {"S-001", "F-002"}

GOOD = """# Assembly guide

Status: Draft (test).

## 1. Bases
<!-- source: test -->

Parts for this chapter: 2 bases, 1 board. Tools: none.

### Step 1.1 · Set the two bases side by side

- **Parts:** 2 × base (`bin_base`, P- not allocated)
- **Tools:** none
- **Picture:** required (which edge is the back) — `img/A-1.1.png`, not rendered yet
- **Way round:** Open side up.
- **Warning:** The second base falls over until step 1.2 is done.
- **Do:** In the middle of the table, set the two bases in a row.
- **Check:** The front walls make one straight line.
- **If not:** Turn the base round.

### Step 1.2 · Press the board onto the bases

- **Parts:** 1 × board (S-001), 2 × screw (F-002)
- **Tools:** none
- **Picture:** none needed
- **Do:** On the bases, press the board down.
- **Check:** It does not move.
- **If not:** `OPEN`: no board has been fitted → B-003

Do steps 1.1 and 1.2 once more for the other row.

**Chapter check.** Both bases move as one, as in step 1.1.

## 2. Rail
<!-- source: test -->

> OPEN: not drawn → T-0187
"""


def run(text, name="ASSEMBLY.md", release=False):
    errors, warnings, n, counts, _ = cg.check_text(name, text, IDS, release)
    return errors, warnings, counts


def bad(old, new, expect, release=False):
    assert old in GOOD, old
    errors, _, _ = run(GOOD.replace(old, new), release=release)
    assert any(expect in e for e in errors), errors


def test_good_guide_passes():
    errors, warnings, counts = run(GOOD)
    assert errors == []
    assert counts["P"] == 1 and len(warnings) == 1


def test_title_needs_an_imperative_verb():
    bad("Set the two bases side by side", "The two bases side by side", "imperative verb")
    bad("Set the two bases side by side", "Setting the two bases", "imperative verb")


def test_missing_and_repeated_fields():
    bad("- **Check:** It does not move.\n", "", "missing field Check")
    bad("- **Do:** On the bases, press the board down.\n",
        "- **Do:** On the bases, press the board down.\n- **Do:** Push it.\n", "more than once")


def test_fields_in_order():
    errors, _, _ = run(GOOD.replace("- **Way round:** Open side up.\n", ""))  # Way round is optional
    assert errors == []
    bad("- **Way round:** Open side up.\n- **Warning:** The second base falls over until step 1.2 is done.",
        "- **Warning:** The second base falls over until step 1.2 is done.\n- **Way round:** Open side up.",
        "out of order")
    bad("- **Picture:** none needed\n- **Do:** On the bases, press the board down.",
        "- **Do:** On the bases, press the board down.\n- **Picture:** none needed", "out of order")


def test_do_is_short_one_sentence_no_then():
    bad("set the two bases in a row.", "set the two bases in a row " + "and line them up " * 5 + ".", "words")
    bad("set the two bases in a row.", "set the bases down, then push them together.", "'then'")
    bad("press the board down.", "press the board down. Push it.", "more than one sentence")


def test_every_part_has_an_id_or_marker():
    bad("2 × screw (F-002)", "2 × screw", "without an ID")
    bad("1 × board (S-001)", "1 × board (S-999)", "not in release/bom/bom.csv")
    bad("2 × screw (F-002)", "2 × screw (F-999)", "not in release/bom/bom.csv")


def test_s_not_allocated_is_counted_and_blocks_release():
    text = GOOD.replace("1 × board (S-001)", "1 × board (S- not allocated)")
    errors, warnings, counts = run(text)
    assert errors == [] and counts["S"] == 1 and any("S- not allocated" in w for w in warnings)
    errors, _, _ = run(text, release=True)
    assert any("S- not allocated" in e for e in errors)


def test_picture_form():
    bad("— `img/A-1.1.png`, not rendered yet", "— no picture yet", "Picture must be")
    bad("`img/A-1.1.png`", "`img/A-2.1.png`", "img/A-1.1.png")
    bad("`img/A-1.1.png`, not rendered yet", "`img/A-1.1.png`", "does not exist")


def test_open_forms():
    bad("`OPEN`: no board has been fitted → B-003", "OPEN: no board has been fitted", "`OPEN`: <what> → <task>")
    bad("`OPEN`: no board has been fitted → B-003", "`OPEN`: no board has been fitted", "`OPEN`: <what> → <task>")
    bad("> OPEN: not drawn → T-0187", "> OPEN: not drawn", "'> OPEN: <what> → <task>'")


def test_release_finds_backticked_open_and_assumed_anywhere():
    errors, _, _ = run(GOOD.replace("1 × board (S-001)", "1 × board (S-001)").replace(
        "(`bin_base`, P- not allocated)", "(`bin_base`, S-001)"), release=True)
    assert any("`OPEN`" in e or "OPEN" in e for e in errors)
    bad("Both bases move as one", "Both bases move as one `[assumed]`", "no [assumed]", release=True)


def test_chapter_check_and_parts_line():
    bad("**Chapter check.** Both bases move as one, as in step 1.1.\n", "", "no '**Chapter check.**'")
    bad("Parts for this chapter: 2 bases, 1 board. Tools: none.\n", "", "must open with 'Parts for this chapter")


def test_step_numbers_belong_to_their_chapter_and_run_in_order():
    bad("### Step 1.2 ·", "### Step 1.3 ·", "out of sequence")
    bad("### Step 1.2 ·", "### Step 2.2 ·", "sits in chapter 1")


def test_at_most_twelve_steps():
    step = GOOD[GOOD.index("### Step 1.2"):GOOD.index("Do steps")]
    extra = "".join(step.replace("Step 1.2", f"Step 1.{n}") for n in range(3, 14))
    bad("Do steps 1.1", extra + "Do steps 1.1", "at most 12")


def test_mentioned_steps_exist_and_warnings_look_forward():
    bad("as in step 1.1.", "as in step 1.7.", "mentions step 1.7")
    bad("until step 1.2 is done", "until step 1.1 is done", "not later")


def test_repeat_line_form():
    bad("Do steps 1.1 and 1.2 once more for the other row.", "Do steps 1.1 and 1.2 again.", "repeat line")
    bad("Do steps 1.1 and 1.2 once more for the other row.", "Do steps 1.1 and 1.9 once more for the other row.",
        "only earlier steps")


def test_skeleton_rules():
    errors, _, _ = run("# Setup\n\nStatus: Skeleton\n\n## 1. Power\nSome text.\n", name="SETUP.md")
    assert any("headings and comments only" in e for e in errors)
    assert any("source comment" in e for e in errors)


@pytest.mark.parametrize("name", ["ASSEMBLY.md", "SETUP.md", "USER_MANUAL.md", "STYLE.md"])
def test_the_real_guides_pass(name):
    errors, _, _, _, _ = cg.check_text(name, (cg.GUIDE / name).read_text(), cg.bom_ids(), False)
    assert errors == []
