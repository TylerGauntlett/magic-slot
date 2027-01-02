"""Each rule of check_guides.py fails on a step that breaks it (T-0115). Run: python3 -m pytest lanes/docs -q"""
import importlib.util
import re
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


def test_a_command_block_under_a_field_stays_in_the_step():
    block = ("- **Do:** On the bases, type this command:\n\n        press --board\n\n"
             "- **Check:** It prints:\n\n        pressed\n\n")
    errors, _, _ = run(GOOD.replace("- **Do:** On the bases, press the board down.\n- **Check:** It does not move.\n",
                                    block))
    assert errors == []
    st = [s for s in cg.steps(GOOD.replace("- **Check:** It does not move.\n", block[block.index("- **Check"):]).splitlines())
          if s["num"] == "1.2"][0]
    assert st["blocks"] == [("Check", "pressed")] and [f for f, _ in st["fields"]][-1] == "If not"
    # a block that is not indented under a field still ends the step: Check and If not are then missing
    bad("- **Check:** It does not move.\n", "```\npress --board\n```\n- **Check:** It does not move.\n",
        "missing field Check")


def test_open_forms():
    bad("`OPEN`: no board has been fitted → B-003", "OPEN: no board has been fitted", "`OPEN`: <what> → <task>")
    bad("`OPEN`: no board has been fitted → B-003", "`OPEN`: no board has been fitted", "`OPEN`: <what> → <task>")
    bad("> OPEN: not drawn → T-0187", "> OPEN: not drawn", "'> OPEN: <what> → <task>'")


def clean():
    """GOOD with nothing --release objects to: no OPEN of either form, no marker, no tag (T-0206)."""
    text = GOOD[:GOOD.index("## 2. Rail")].replace("(`bin_base`, P- not allocated)", "(S-001)")
    text = text.replace("`OPEN`: no board has been fitted → B-003", "Press harder.")
    assert run(text, release=True)[0] == []
    return text


def release_errors_on(old, new):
    text = clean()
    assert old in text, old
    return run(text.replace(old, new), release=True)[0]


def test_release_finds_backticked_open_alone():
    """Only the field-level `OPEN` is in the guide, so the error can come from nothing else (T-0206)."""
    errors = release_errors_on("Press harder.", "`OPEN`: no board has been fitted → B-003")
    assert len(errors) == 1 and "no [assumed] and no OPEN" in errors[0], errors


def test_release_finds_assumed_anywhere():
    errors = release_errors_on("Both bases move as one", "Both bases move as one `[assumed]`")
    assert len(errors) == 1 and "no [assumed]" in errors[0], errors


def test_release_finds_derived_from_assumed():
    """T-0115's review: `[derived from assumed: …]` passed --release. It rests on an assumption, so it fails (T-0206)."""
    errors = release_errors_on("Both bases move as one", "Both bases move as one `[derived from assumed: ADR-0016]`")
    assert len(errors) == 1 and "no [assumed]" in errors[0], errors
    assert release_errors_on("Both bases move as one", "Both bases move as one `[derived: CAD]`") == []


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


def test_every_number_of_a_step_list_is_checked():
    """T-0115's review: only the first two numbers of a list were looked up (T-0206)."""
    errors, _, _ = run(GOOD.replace("as in step 1.1.", "as in steps 1.1, 1.2 and 1.1."))
    assert errors == []
    bad("as in step 1.1.", "as in steps 1.1, 1.2 and 1.7.", "mentions step 1.7")
    bad("as in step 1.1.", "as in steps 1.1, 1.8 and 1.2.", "mentions step 1.8")
    bad("as in step 1.1.", "as in steps 1.1, 1.2, 1.9 or 1.1.", "mentions step 1.9")


def test_dash_ranges_and_free_form_repeats_fail():
    """A repeat is the fixed line of STYLE.md rule 8; 'Repeat 1.1-1.2' and 'steps 1.1-1.2' fail (T-0206)."""
    line = "Do steps 1.1 and 1.2 once more for the other row."
    bad(line, "Repeat 1.1-1.2 for the other row.", "not with a dash")
    bad(line, "Repeat 1.1-1.2 for the other row.", "STYLE.md rule 8")
    bad(line, "Repeat 1.1–1.9 for the other row.", "STYLE.md rule 8")
    bad(line, "Repeat steps 1.1 and 1.2 for the other row.", "STYLE.md rule 8")
    bad("as in step 1.1.", "as in steps 1.1-1.2.", "not with a dash")
    bad("as in step 1.1.", "as in steps 1.1-1.7.", "mentions step 1.7")
    errors, _, _ = run(GOOD.replace("It does not move.", "It does not move more than 0.5-1.0 mm."))
    assert errors == []  # a dash between two measurements is not a step range


HEAD = "| Piece | File name | How many | Looks like |\n| --- | --- | --- | --- |\n"


def test_parts_table_agrees_with_the_drawn_wall():
    """The assembly guide's table of printed pieces against demo/cad_positions.json (T-0206)."""
    table = HEAD + "| Bin | `bin_shell` | 4 | Six pockets |\n| Rail keeper | `bin_keeper` | 12 | A small block |\n"
    assert cg.check_parts_table(table, {"bin_shell": 4, "bin_keeper": 12}) == []
    warns = cg.check_parts_table(table, {"bin_shell": 5, "bin_keeper": 12})
    assert len(warns) == 1 and "4 × `bin_shell`" in warns[0] and "has 5" in warns[0]
    drawn = cg.drawn_counts()
    assert drawn.get("bin_keeper") == 12 and "bin_keeper_top" not in drawn  # top and back keepers are one piece
    wrong = cg.check_parts_table((cg.GUIDE / "ASSEMBLY.md").read_text(), drawn)
    assert wrong == [], "correct these rows of the parts table in release/guide/ASSEMBLY.md in this pull request (T-0370)"


def test_parts_table_is_checked_both_ways():
    """A drawn piece with no row (a deleted row) and a row with no drawn piece are both reported (T-0257)."""
    real = (cg.GUIDE / "ASSEMBLY.md").read_text()
    drawn = cg.drawn_counts()
    rows, total = cg.parts_table(real)
    assert "bin_board_tray" in rows and total is not None
    # plant a missing row: delete the board tray's
    planted = "\n".join(l for l in real.splitlines() if "`bin_board_tray`" not in l)
    out = cg.check_parts_table(planted, drawn)
    assert any("`bin_board_tray`" in w and "no row" in w for w in out)
    assert any("'In all'" in w for w in out)  # the total no longer adds up either
    # a row for a piece the machine does not have
    extra = HEAD + "| Key | `bin_key` | 8 | A bow-tie |\n"
    assert any("`bin_key`" in w and "does not have" in w for w in cg.check_parts_table(extra, {"bin_shell": 4}))
    # a total that does not add up
    bad_total = HEAD + "| Bin | `bin_shell` | 4 | Six pockets |\n| **In all** | | **5** | |\n"
    assert any("'In all' says 5" in w for w in cg.check_parts_table(bad_total, {"bin_shell": 4}))
    assert cg.check_parts_table(bad_total.replace("**5**", "**4**"), {"bin_shell": 4}) == []


def test_a_deleted_total_row_fails(monkeypatch, tmp_path, capsys):
    """Deleting the table's 'In all' row fails the check in draft mode, not only at release (T-0292)."""
    real = (cg.GUIDE / "ASSEMBLY.md").read_text()
    assert cg.check_table_total(real) == []
    planted = "\n".join(l for l in real.splitlines() if not l.startswith("| **In all**"))
    for name in cg.GUIDES + ["STYLE.md"]:
        (tmp_path / name).write_text(planted if name == "ASSEMBLY.md" else (cg.GUIDE / name).read_text())
    monkeypatch.setattr(cg, "GUIDE", tmp_path)
    assert cg.main([]) == 1
    assert "no '**In all**' row" in capsys.readouterr().out


def test_an_unknown_id_fails_in_any_field():
    """A bought row the register lacks fails wherever a step names it, not only under Parts (T-0292)."""
    bad("It does not move.", "It does not move the S-999.", "step 1.2: S-999 is not in")
    bad("It does not move.", "It does not move the F-999.", "step 1.2: F-999 is not in")


def test_parts_table_is_an_error_at_release(monkeypatch, capsys):
    """Draft mode warns; --release fails on a table that disagrees with the drawing (T-0257)."""
    drawn = dict(cg.drawn_counts(), not_in_the_table=1)
    monkeypatch.setattr(cg, "drawn_counts", lambda path=None: drawn)
    assert cg.main([]) == 0
    assert "warning: ASSEMBLY.md: the drawn machine has 1 × `not_in_the_table`" in capsys.readouterr().out
    cg.main(["--release"])
    assert "ERROR: ASSEMBLY.md: the drawn machine has 1 × `not_in_the_table`" in capsys.readouterr().out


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


# The setup guide against the script its step 3.6 runs (T-0429): every line on which release/software/install.sh stops or
# warns has a row, and nothing is quoted that the script does not print.
INSTALL = cg.ROOT / "release" / "software" / "install.sh"
VARIABLE = re.compile(r"\$\((?:[^()]|\([^()]*\))*\)|\$\{(?:[^{}]|\{[^{}]*\})*\}|\$(?:\w+|[*#?])")


def printed(script):
    """What the script can say, with `…` for each variable: (its stops and warnings, all its other lines)."""
    stops, others = [], []
    for line in script.splitlines():
        code = VARIABLE.sub("…", line.split("  #")[0])
        for m in re.finditer(r'\b(die|say) "(.*?)"(?=\s*(?:;|$|\)))', code):
            text = m.group(2)
            if m.group(1) == "die":
                stops.append("FAIL: " + text)
            elif re.match(r"WARNING|NOT ", text):
                stops.append(text)
            else:
                others.append(text)
    return stops, others


def quotes(span, text):
    """`span`, as a guide quotes it, is the beginning of `text`; a `…` in it stands for what differs from Pi to Pi."""
    return re.match(".+?".join(re.escape(part) for part in span.split("…")), text) is not None


def install_gaps(guide, script):
    stops, others = printed(script)
    table = guide.split("### If the service's install stops\n")[1].split("\n> OPEN")[0]
    rows = re.findall(r"^\| `([^`]+)` \|", table, re.M)
    step = guide.split("### Step 3.6 ·")[1].split("**Chapter check.**")[0]
    said = [s.removeprefix("install: ") for s in re.findall(r"`((?:install: |WARNING: )[^`]+)`", step)]
    return ([f"no row: {t}" for t in stops if not any(quotes(r, t) for r in rows)]
            + [f"not printed: {r}" for r in rows if not any(quotes(r, t) for t in stops)]
            + [f"not printed: {s}" for s in said if not any(quotes(s, t) for t in stops + others)])


def test_the_setup_guide_has_every_line_the_services_install_stops_or_warns_on():
    script, guide = INSTALL.read_text(), (cg.GUIDE / "SETUP.md").read_text()
    calls = len(re.findall(r'\bdie "|\bsay "(?:WARNING|NOT )', script))
    assert len(printed(script)[0]) == calls >= 16                # the reading above misses none of them
    assert install_gaps(guide, script) == []


def test_a_line_the_guide_lacks_or_makes_up_is_found():
    script, guide = INSTALL.read_text(), (cg.GUIDE / "SETUP.md").read_text()
    assert install_gaps(guide, script + '\nsay "WARNING: the lamp is out"\n') == ["no row: WARNING: the lamp is out"]
    gone = [l for l in guide.splitlines() if not l.startswith("| `WARNING: no card data in")]
    assert [g[:30] for g in install_gaps("\n".join(gone), script)] == ["no row: WARNING: no card data "]
    reworded = script.replace("I2C could not be switched on", "The bus is off")
    assert len(install_gaps(guide, reworded)) == 2               # the new line has no row, the old row no line
    reworded = script.replace("done: the service waits", "ready: it waits")
    assert install_gaps(guide, reworded) == ["not printed: done: the service waits, and no motor turns"]


# The setup guide against release/firmware/check-motors.py (T-0448): steps 4.8 to 4.12 give its commands in its order, and name
# the cable and socket it names. The service does not start before the last of them, so a missing one leaves the reader stuck.
def test_the_setup_guide_runs_every_part_of_the_check_of_the_motors():
    spec = importlib.util.spec_from_file_location("check_motors", cg.ROOT / "release" / "firmware" / "check-motors.py")
    cm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cm)
    guide = (cg.GUIDE / "SETUP.md").read_text()
    assert re.findall(r"^ {8}~/magic-slot/release/firmware/check-motors\.py (\w+)$", guide, re.M) == [*cm.PARTS, "start"]
    for n, part in enumerate(cm.PARTS, 8):
        step = guide.split(f"### Step 4.{n} ·")[1].split("\n### ")[0]
        assert f"check-motors.py {part}\n" in step and f"`PASSED: {part}`" in step, part
        if part in cm.MOTORS:
            label, socket = cm.MOTORS[part][4:6]
            assert f"cable `{label}` belongs in socket {socket}" in step, part
    # What the script says before each part is the step's own Way round line: when the tower's lid is on, and where things stand (T-0480).
    for n, part in enumerate([*cm.PARTS, "start"], 8):
        assert re.findall(r"^- \*\*Way round:\*\* (.+)$", guide.split(f"### Step 4.{n} ·")[1].split("\n### ")[0], re.M) == [cm.BEFORE[part]], part
    # After the 24 V plug was out: the guide's paragraph promises what the script says and does.
    promise = "type the command again: it finds the firmware stopped and starts it by itself, which takes up to two minutes."
    assert promise in " ".join(guide.split()) and promise in cm.PLUG_BACK
    source = Path(cm.__file__).read_text()
    assert "`The Card Catalog service is running`" in guide and "The Card Catalog service is running" in source


# The user manual against the app it describes (T-0449): each step's **Screen** is a title the app shows, and each button a **Do**
# line says to tap is in the app's own words. A renamed screen or button turns `guide pages` red until the manual follows.
WEB = cg.ROOT / "software" / "app" / "web"
BUILT = {"It is not coming back": '"It is" : "They are"} not coming back'}       # words the app puts together, and the code that does


def screens(app, page):
    """The names a person sees at the top of the app's screens; Home's title is the app's own name, so it goes by its tab."""
    table = app.split("const TITLE = {")[1].split("};")[0]
    titles = dict(re.findall(r'(\w+): "([^"]+)"', table))
    routes = app.split("const SCREENS = {")[1].split("};")[0]
    assert set(titles) == {part.split(":")[0].strip() for part in routes.split(",")}       # the reading above misses none of them
    titles["home"] = re.search(r'data-tab="home">([^<]+)<', page).group(1)
    return set(titles.values())


def app_gaps(manual, app, page):
    known = screens(app, page) | {"none"}                         # `none`: a step away from the app
    steps = re.findall(r"^### (Step [\d.]+) .*?(?=^#|\Z)", manual, re.M | re.S)
    named = re.findall(r"^- \*\*Screen:\*\* (.+)$", manual, re.M)
    taps = [b for do in re.findall(r"^- \*\*Do:\*\* (.+)$", manual, re.M) if re.search(r"\btap\b", do) for b in re.findall(r"\*\*(.+?)\*\*", do)]
    assert len(named) == len(steps) > 90 and len(taps) > 15
    return ([f"no such screen: {n}" for n in sorted(set(named) - known)]
            + [f"no such words: {b}" for b in sorted(set(taps)) if BUILT.get(b, b) not in app + page])


def test_the_manual_names_the_apps_screens_and_buttons():
    assert app_gaps((cg.GUIDE / "USER_MANUAL.md").read_text(), (WEB / "app.js").read_text(), (WEB / "index.html").read_text()) == []


def test_a_renamed_screen_or_button_is_found():
    manual, app, page = (cg.GUIDE / "USER_MANUAL.md").read_text(), (WEB / "app.js").read_text(), (WEB / "index.html").read_text()
    assert app_gaps(manual, app.replace('review: "Review"', 'review: "Look again"'), page) == ["no such screen: Review"]
    assert app_gaps(manual, app, page.replace(">Home<", ">Start<")) == ["no such screen: Home"]
    assert app_gaps(manual, app.replace("Yes, it is this printing", "That is it"), page) == ["no such words: Yes, it is this printing"]


# The guides' numbers in the app's text (T-0542): "The setup guide, chapter 6, says how to put it on." Each number the app names
# has a row here: what a sentence naming it is about, and the heading it leads to for that. The first has to stand in the sentence,
# the second in a heading of the number: a step's own title, or a chapter's title or one of its headings between steps. A chapter
# the app names for two things has both in its row (T-0583). When a renumbering turns this red, correct the app's text (and
# software/app/test_app_in_browser.py, the wireframes and ICD-04, which have the same words) or the guide, and the row.
NAMED = {
    ("USER_MANUAL.md", "8"): {"half out of the tower": "half out of the lift tower", "plugs at the pi": "a sensor's plug at the pi",
                            "a wire or a contact may be broken": "the app still says one is open"},
    ("USER_MANUAL.md", "10"): {"card data": "card data"},
    ("USER_MANUAL.md", "19"): {"under column 2": "opening column 2"},
    ("USER_MANUAL.md", "21"): {"under column 2": "closing column 2"},
    ("SETUP.md", "6"): {"card data": "card data"},
}
BOOK = {"USER_MANUAL.md": r"user_manual\.md|(?:user )?manual|user guide", "SETUP.md": r"setup\.md|setup guide",
        "ASSEMBLY.md": r"assembly\.md|assembly guide"}
NUMBERS = r"((?:\d+(?:\.\d+)?(?:, and |, | and | or | to )?)+)"
NUMBER = re.compile(rf"\bchapters?\b(?: {NUMBERS})?|\bsteps? (?=\d+\.\d){NUMBERS}", re.I)


def named_numbers(source):
    """[(guide, number, the sentence)] for every chapter or step the app's text names. The guide is the one named nearest to
    it in the same quoted text; None when there is none. The number is None for a "chapter" that no number follows."""
    found = []
    for text in re.split(r'["`\n]', source):
        books = [(m, guide) for guide, words in BOOK.items() for m in re.finditer(rf"\b(?:{words})\b", text, re.I)]
        for m in NUMBER.finditer(text):
            near = min(books, key=lambda b: max(b[0].start() - m.end(), m.start() - b[0].end()), default=(None, None))[1]
            found += [(near, n, text) for n in re.findall(r"\d+(?:\.\d+)?", m.group(1) or m.group(2) or "") or [None]]
    return found


def number_gaps(source, guides, named=NAMED):
    gaps, seen = [], set()
    for guide, number, text in named_numbers(source):
        at = f"{guide} {number}"
        about = {word: heading for word, heading in named.get((guide, number), {}).items() if word in text.lower()}
        seen |= {(guide, number, word) for word in about}
        if guide is None or number is None:
            gaps.append(f"which guide, which number: {text}")
        elif (guide, number) not in named:
            gaps.append(f"no row in NAMED: {at}")
        elif not about:
            gaps.append(f"the app's sentence is not about {' or '.join(named[guide, number])}: {text}")
        elif not cg.headings(guides[guide], number):
            gaps.append(f"no such chapter or step: {at}")
        else:
            gaps += [f"not about {heading}: {at}" for heading in about.values()
                     if not any(heading in h.lower() for h in cg.headings(guides[guide], number))]
    return gaps + [f"the app does not name it: {guide} {number}, {word}" for (guide, number), row in named.items() for word in row
                   if (guide, number, word) not in seen]


def app_and_guides():
    source = "\n".join((WEB / name).read_text() for name in ("app.js", "index.html"))
    return source, {name: (cg.GUIDE / name).read_text() for name in cg.GUIDES}


def renumbered(guide, first, by):
    """The guide after a chapter was put in before chapter `first` (by 1) or taken out there (by -1)."""
    def moved(m):
        return m.group(1) + str(int(m.group(2)) + (by if int(m.group(2)) >= first else 0)) + m.group(3)
    if by < 0:
        guide = re.sub(rf"^## {first}\. .*?(?=^## )", "", guide, flags=re.M | re.S)
    else:
        guide = re.sub(rf"^(?=## {first}\. )", "## 0. A new chapter\n\n", guide, flags=re.M)
    guide = re.sub(r"^(## |### Step )(\d+)(\.)", moved, guide, flags=re.M)
    return guide.replace("## 0. A new chapter", f"## {first}. A new chapter") if by > 0 else guide


def test_the_chapters_and_steps_the_app_names_are_the_ones_it_means():
    source, guides = app_and_guides()
    assert number_gaps(source, guides) == []


def test_a_renumbered_guide_is_found():
    source, guides = app_and_guides()
    for name, chapter in (("USER_MANUAL.md", 10), ("SETUP.md", 6)):
        for first, by in ((chapter, 1), (chapter - 1, 1), (chapter - 1, -1)):
            moved = {**guides, name: renumbered(guides[name], first, by)}
            assert f"not about card data: {name} {chapter}" in number_gaps(source, moved), (first, by)
    assert number_gaps(source, {**guides, "SETUP.md": renumbered(guides["SETUP.md"], 7, 1)}) == []       # behind it: nothing moves
    manual = lambda first, by: number_gaps(source, {**guides, "USER_MANUAL.md": renumbered(guides["USER_MANUAL.md"], first, by)})
    assert manual(22, 1) == []
    opened, closed = ["not about opening column 2: USER_MANUAL.md 19"] * 2, ["not about closing column 2: USER_MANUAL.md 21"] * 2
    assert sorted(manual(19, 1)) == closed + opened                # the two messages on the USB cable
    assert manual(20, 1) == closed                                 # a chapter put in between: 19 is right still, 21 is not
    assert {"not about half out of the lift tower: USER_MANUAL.md 8", "not about a sensor's plug at the pi: USER_MANUAL.md 8",
            "not about the app still says one is open: USER_MANUAL.md 8"} <= set(manual(8, 1))
    cut = guides["SETUP.md"].split("## 6. ")[0]
    assert number_gaps(source, {**guides, "SETUP.md": cut}) == ["no such chapter or step: SETUP.md 6"]


def test_a_number_the_app_names_anew_or_wrongly_is_found():
    source, guides = app_and_guides()
    assert number_gaps(source.replace("manual, chapter 10", "manual, chapter 11"), guides) == [
        "no row in NAMED: USER_MANUAL.md 11", "the app does not name it: USER_MANUAL.md 10, card data"]
    gone = source.replace("says which plugs at the Pi can be reached", "says more")
    assert gone != source and [g[:40] for g in number_gaps(gone, guides)] == ["the app's sentence is not about half out", "the app does not name it: USER_MANUAL.md"]
    assert number_gaps(source + '\n"See step 6.2 of the setup guide."', guides) == ["no row in NAMED: SETUP.md 6.2"]
    assert number_gaps(source + '\n"See chapter 6."', guides) == ["which guide, which number: See chapter 6."]
    assert number_gaps(source + "\n`The setup guide, chapter ${n}.`", guides) == ["which guide, which number: The setup guide, chapter ${n}."]
    step = {("SETUP.md", "6.2"): {"card data": "card data"}}
    assert number_gaps('"Card data: `SETUP.md`"\n"Fetch the card data: SETUP.md step 6.2"', guides, step) == []
    assert number_gaps('"Fetch the card data: SETUP.md step 6.2"', {**guides, "SETUP.md": renumbered(guides["SETUP.md"], 6, 1)}, step) == [
        "no such chapter or step: SETUP.md 6.2"]
    said = [n[:2] for n in named_numbers('"The user manual, chapters 19 to 21, or step 4.8 of the setup guide."')]
    assert said == [("USER_MANUAL.md", "19"), ("USER_MANUAL.md", "21"), ("SETUP.md", "4.8")]


def test_the_app_calls_each_book_by_its_title():
    """T-0583: no book is called "user guide", and "the guide" could be any of three."""
    assert re.findall(r".*\b(?:user guide|(?:the|a) guide)\b.*", app_and_guides()[0], re.I) == []


# One guide's numbers in another (T-0549): "chapter 7 of the setup guide". check_cross_refs() looks each up in the guide it names.
# After a renumbering the number may still lead somewhere, so each has a row here with the word that must stand in a heading it
# leads to. Numbers in the source comments are looked up too, but have no row: no reader follows them.
POINTED = {
    ("ASSEMBLY.md", "1"): "sensor wires", ("ASSEMBLY.md", "3"): "bridge", ("ASSEMBLY.md", "9"): "firmware", ("ASSEMBLY.md", "10"): "pi's first start",
    ("SETUP.md", "3"): "install", ("SETUP.md", "4"): "firmware", ("SETUP.md", "6"): "card data", ("SETUP.md", "7"): "calibrate",
    ("USER_MANUAL.md", "10"): "card data", ("USER_MANUAL.md", "12"): "adding a column", ("USER_MANUAL.md", "13"): "adding a column",
    ("USER_MANUAL.md", "19"): "opening column 2", ("USER_MANUAL.md", "20"): "opening column 2", ("USER_MANUAL.md", "21"): "closing column 2",
}


def cross_gaps(guides, pointed=POINTED):
    gaps, seen = [], set()
    for name in guides:
        gaps += cg.check_cross_refs(name, guides[name], guides)
        read = re.sub(r"<!--.*?-->", lambda m: re.sub(r"[^\n]", " ", m.group()), guides[name], flags=re.S)
        for guide, nums, start, _ in cg.cross_refs(name, read):
            for n in nums:
                seen.add((guide, n))
                titles = cg.headings(guides[guide], n)
                if (guide, n) not in pointed:
                    gaps.append(f"{name}: no row in POINTED: {guide} {n}")
                elif titles and not any(pointed[guide, n] in t.lower() for t in titles):
                    gaps.append(f"{name}: not about {pointed[guide, n]}: {guide} {n}")
    return gaps + [f"no guide names it: {guide} {n}" for guide, n in pointed if (guide, n) not in seen]


def planted(guides, name, old, new):
    assert guides[name].count(old) == 1, (name, old)
    return {**guides, name: guides[name].replace(old, new)}


def test_the_numbers_one_guide_names_in_another_are_the_ones_it_means():
    assert cross_gaps(app_and_guides()[1]) == []


def test_a_wrong_number_of_another_guide_is_found():
    guides = app_and_guides()[1]
    see = "see chapter 6 of the setup guide"
    # chapters 12 and 15 are the manual's own and not the setup guide's; step 3.6 is both guides'
    assert any("names chapter 12 of SETUP.md, which does not exist" in g for g in cross_gaps(planted(guides, "USER_MANUAL.md", see, "see chapter 12 of the setup guide")))
    assert cross_gaps(planted(guides, "USER_MANUAL.md", see, "see chapter 8 of the setup guide"))[0] == "USER_MANUAL.md: no row in POINTED: SETUP.md 8"
    step = "see step 7.9 of the setup guide"                       # the manual has no step 7.9: right all the same
    right = planted(guides, "USER_MANUAL.md", see, step)
    assert not cg.headings(guides["USER_MANUAL.md"], "7.9") and cg.headings(guides["SETUP.md"], "7.9")
    assert cg.check_cross_refs("USER_MANUAL.md", right["USER_MANUAL.md"], right) == []
    assert cg.check_text("USER_MANUAL.md", right["USER_MANUAL.md"], cg.bom_ids())[0] == []
    wrong = planted(guides, "USER_MANUAL.md", see, "see step 13.5 of the setup guide")      # a step of the manual, not of the setup guide
    assert cg.headings(guides["USER_MANUAL.md"], "13.5")
    assert [e.split(": ", 1)[1] for e in cg.check_cross_refs("USER_MANUAL.md", wrong["USER_MANUAL.md"], wrong)] == ["names step 13.5 of SETUP.md, which does not exist"]
    moved = {**guides, "SETUP.md": renumbered(guides["SETUP.md"], 6, 1)}
    assert "USER_MANUAL.md: not about card data: SETUP.md 6" in cross_gaps(moved)


def test_the_ways_a_guide_names_another_ones_number():
    def said(text):
        return [(g, n) for g, n, _, _ in cg.cross_refs("SETUP.md", text)]
    assert said("chapters 19 to 21 of the user manual") == [("USER_MANUAL.md", ["19", "20", "21"])]
    assert said("the assembly guide's chapter 10; in the user\nmanual, steps 3.1 and 3.2") == [("ASSEMBLY.md", ["10"]), ("USER_MANUAL.md", ["3.1", "3.2"])]
    assert said("ASSEMBLY.md chapters 4, 9 and 10; chapter 3") == [("ASSEMBLY.md", ["4", "9", "10"])]
    assert said("as the assembly guide says at the end of its chapter 3") == [("ASSEMBLY.md", ["3"])]
    assert said("do steps 4.5 and 4.6, and then chapter 19 of the user manual") == [("USER_MANUAL.md", ["19"])]
    assert said("chapter 4 of the setup guide") == []               # its own


# The guides against bench page B-007 (T-0549): each of its readings is named in a guide's `**First build:**` line (STYLE.md
# rule 10), no guide names one it does not have, and each guide step its "When" (or the table of them) names carries the reading: the line stands in
# that step, or stands in the same chapter and names the step ("in this step and in steps 4.10 and 4.11").
B007 = cg.ROOT / "human" / "bench" / "B-007-first-build.md"
MENTIONED = {                                                     # a step in a "When" at which nothing is read
    ("1.6", "A-26.7"): "which sensor has no glue",
    ("2.3", "S-4.8"): "the switches; the three motors start at S-4.9",
    ("4.4", "S-4.5"): "how the Pi is switched off",
}
GUIDE_STEP = re.compile(r"\b([AS])-(\d+\.\d+)")
READING = re.compile(r"\breadings?\s+(\d+\.\d+(?:(?:,?\s+(?:and|or|to)\s+|,\s+)\d+\.\d+)*)")


def due(page):
    """({reading: the guide steps its "When" names}, [(the steps, the readings) of each row of the page's first table])."""
    parts = re.split(r"^### Step (\d+\.\d+) · ", page, flags=re.M)
    when = {n: set(GUIDE_STEP.findall("\n".join(re.findall(r"^- \*\*When:\*\*.*$", body, re.M)))) for n, body in zip(parts[1::2], parts[2::2])}
    rows = page.split("| When | Step here |")[1].split("\n\n")[0]
    return when, [(set(GUIDE_STEP.findall(at)), set(cg.spread(cell))) for at, cell in re.findall(r"^\| (.+?) \| (\d\.\d[^|]*) \|", rows, re.M)]


def first_build_lines(guide):
    """[(the readings, the steps that carry them)] for each `**First build:**` paragraph that names B-007."""
    found = []
    for m in re.finditer(r"^\*\*First build:\*\*.*?(?=\n\n|\Z)", guide, re.M | re.S):
        text = " ".join(m.group().split())
        if "B-007" not in text:
            continue
        above = re.findall(r"^## (\d+)\.|^### Step (\d+\.\d+)", guide[:m.start()], re.M)
        chapter = next(c for c in reversed([c or s.split(".")[0] for c, s in above]))
        named = [n for r in cg.STEP_REF.finditer(text) for n in cg.spread(r.group(1))]
        steps = {n for n in [above[-1][1], *named] if n.split(".")[0] == chapter}
        rest = re.sub(r"\d+\.\d+ (?:mm|cm|m|g|kg|N|V|Hz)\b", "", cg.STEP_REF.sub("", text))
        found.append((set(cg.spread(" ".join(re.findall(r"\d+\.\d+(?: to \d+\.\d+)?", rest)))), steps))
    return found


def reading_gaps(page, guides, mentioned=MENTIONED):
    when, rows = due(page)
    listed = {n for _, nums in rows for n in nums}
    lines = {name: first_build_lines(text) for name, text in guides.items()}
    named = {n for found in lines.values() for nums, _ in found for n in nums}
    anywhere = {n for text in guides.values() for m in READING.finditer(text) for n in cg.spread(m.group(1))}
    readings = set(re.findall(r"^### Step (\d+\.\d+) ·", page, re.M))
    gaps = [f"no guide names reading {n}" for n in sorted(readings - named)]
    gaps += [f"B-007 has no reading {n}" for n in sorted((named | anywhere | listed) - readings)]
    gaps += [f"B-007's table lacks reading {n}" for n in sorted(readings - listed)]
    names = {cg.LETTER[name]: name for name in guides}

    def carried(at, nums):
        return any(nums & held and at[1] in steps for held, steps in lines[names[at[0]]])
    asked = [(at, {n}) for n in when for at in when[n]] + [(at, nums) for ats, nums in rows for at in ats]     # a row with two readings: one of them
    for at, nums in sorted(asked, key=lambda a: (sorted(a[1]), a[0])):
        if not carried(at, nums) and not any((n, "-".join(at)) in mentioned for n in nums):
            gaps.append(f"{'-'.join(at)} does not carry reading {' or '.join(sorted(nums))}")
    said = {(n, "-".join(at)) for at, nums in asked for n in nums}
    return list(dict.fromkeys(gaps)) + [f"B-007 does not name it: {n} {at}" for n, at in mentioned if (n, at) not in said]


def test_the_guides_name_each_reading_of_b_007_where_it_is_due():
    page, guides = B007.read_text(), app_and_guides()[1]
    assert len(due(page)[0]) >= 24 and sum(len(first_build_lines(g)) for g in guides.values()) >= 20       # the reading above misses none
    assert sum(g.count("\n**First build:**") for g in guides.values()) == sum(len(first_build_lines(g)) for g in guides.values())
    assert reading_gaps(page, guides) == []
    for name, text in guides.items():                             # where the page is, at the guide's first mention of it
        first = next(s for s in re.split(r"^(?=##)", re.sub(r"<!--.*?-->", "", text, flags=re.S), flags=re.M) if "B-007" in s)
        assert "human/bench/" in first and "github.com/TylerGauntlett/magic-slot" in first, name


def test_a_reading_that_is_moved_added_or_taken_out_is_found():
    page, guides = B007.read_text(), app_and_guides()[1]
    # named in no guide: a reading the page gains, or a line the guide loses
    assert reading_gaps(page + "\n### Step 4.5 · Weigh it\n", guides) == ["no guide names reading 4.5", "B-007's table lacks reading 4.5"]
    line = next(l for l in guides["ASSEMBLY.md"].splitlines() if l.startswith("**First build:** take reading 1.9 "))
    lost = planted(guides, "ASSEMBLY.md", line + "\n\n", "")
    assert reading_gaps(page, lost) == ["no guide names reading 1.9", "A-14.7 does not carry reading 1.9"]
    # named, and not on the page: in a line, and in a tag
    assert "B-007 has no reading 1.4" in reading_gaps(page.replace("### Step 1.4 ·", "### Step 1.10 ·"), guides)
    assert reading_gaps(page, planted(guides, "USER_MANUAL.md", "settled by reading 3.5 of B-007", "settled by reading 5.3 of B-007")) == ["B-007 has no reading 5.3"]
    # the When and the guide part: on the page, in the guide, and at one of a line's several steps
    assert "- **When:** at A-26.2\n" in page
    assert reading_gaps(page.replace("- **When:** at A-26.2\n", "- **When:** at A-26.3\n"), guides) == ["A-26.3 does not carry reading 1.4"]
    assert reading_gaps(page.replace("| After A-26.12, every cover on |", "| After A-26.11 |"), guides) == ["A-26.11 does not carry reading 1.5 or 1.6"]
    late = planted(lost, "ASSEMBLY.md", "\n### Step 14.9 ·", f"\n{line}\n\n### Step 14.9 ·")
    assert reading_gaps(page, late) == ["A-14.7 does not carry reading 1.9"]
    assert reading_gaps(page, planted(guides, "SETUP.md", "in this step and in steps 4.10 and 4.11", "in this step and in step 4.10")) == ["S-4.11 does not carry reading 2.3"]
    again = next(l for l in guides["ASSEMBLY.md"].splitlines() if l.startswith("**First build:** take reading 1.3 of B-007 once more"))
    assert reading_gaps(page, planted(guides, "ASSEMBLY.md", again, "")) == ["A-14.9 does not carry reading 1.3"]     # step 12.12's line names 14.9: too far off
