"""Each chapter's parts list against the sum of its steps (T-0615). Run: python3 -m pytest lanes/docs -q"""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_guides as cg  # noqa: E402
import parts_sums as ps  # noqa: E402

GUIDES = {n: (cg.GUIDE / n).read_text() for n in cg.GUIDES}


def planted(old, new, name="ASSEMBLY.md"):
    """The differences found when `old`, which stands once in the guide, reads `new`."""
    assert GUIDES[name].count(old) == 1, (old, GUIDES[name].count(old))
    return ps.check({**GUIDES, name: GUIDES[name].replace(old, new)})[0]


def test_every_list_agrees_with_its_steps():
    wrong, _, compared = ps.check(GUIDES)
    assert wrong == [], "correct the chapter's 'Parts for this chapter' line, or the step; a difference that is right goes into REASONS"
    assert compared > 200     # an empty comparison agrees with everything


# The five the first cold read found by hand (T-0570), planted again as they stood, in today's chapters
@pytest.mark.parametrize("old, new, chapter, part", [
    (" 2 flat head screws #6-32,", "", 4, "flat head screw #6-32"),
    ("1 mast (236 mm", "2 masts (236 mm", 7, "mast"),
    ("1 button head screw M4 × 10 (coated", "2 button head screws M4 × 10 (coated", 15, "button head screws M4 × 10"),
    ("3 reed clips, tape", "4 reed clips, tape", 25, "reed clips"),
    ("1 screw M2 × 5, glue", "2 screws M2 × 5, glue", 26, "screws M2 × 5"),
])
def test_the_cold_reads_five_are_found(old, new, chapter, part):
    found = planted(old, new)
    assert len(found) == 1 and f"chapter {chapter}:" in found[0] and part in found[0], found


def test_a_wrong_count_in_a_step_names_the_steps():
    assert planted("- **Parts:** 10 × cable tie (S-076)", "- **Parts:** 9 × cable tie (S-076)") == [
        "ASSEMBLY.md: chapter 6: cable ties: the list says 10, steps 6.12 add up to 9"]


def test_a_part_on_one_side_only_is_found():
    assert "step 8.12 picks up '1 × cord bung" in planted(", 1 cord bung. Tools", ". Tools")[0]
    assert "heron: the list has it" in planted(", 1 cord bung. Tools", ", 1 cord bung, 1 heron. Tools")[0]
    assert "the list says no number" in planted("1 cable tie, polyimide tape, 1 wire label.", "1 cable tie, polyimide tape, wire labels.")[0]


def test_a_repeat_line_counts():
    found = planted("Do steps 23.1 to 23.4 twice more for", "Do steps 23.1 to 23.4 once more for")
    assert "ASSEMBLY.md: chapter 23: clips: the list says 9, steps 23.3 add up to 6" in found
    assert any("assembly prop" in f and "REASONS has 3 and 1" in f for f in found)     # a reason holds both counts


def test_a_reason_nothing_needs_fails():
    wrong = ps.compare(GUIDES["ASSEMBLY.md"], {**ps.REASONS, (3, "heron"): (1, 2, "none")})[0]
    assert wrong == ["REASONS names chapter 3's 'heron', which the chapter's list does not have"]


def test_every_entry_is_counted_or_listed():
    """No entry of a list is passed over: each is compared, or stands in the output with its chapter."""
    text = GUIDES["ASSEMBLY.md"]
    wrong, unread, compared = ps.compare(text)
    lists = re.findall(r"^Parts for this chapter:.*?(?=\n\n)", text, re.M | re.S)
    total = sum(len(ps.entries(" ".join(one.split()))) for one in lists)
    assert wrong == [] and compared + len([u for u in unread if "no steps" not in u]) == total


def test_how_an_entry_is_read():
    read = [(name, n) for _, name, _, n in ps.entries(
        "Parts for this chapter: the cart from chapter 7, 1 camera bin and 2 bins with their panes, 2 rail pieces (543 and 216 mm of S-023), "
        "1 24 V adapter, 24 AWG wire, the 5 bases; 2 screws M3 × 8. Tools: 3 mm hex key.")]
    assert read == [("cart", 1), ("camera bin", 1), ("bins", 2), ("rail pieces", 2), ("24 V adapter", 1), ("24 AWG wire", None),
                    ("bases", 5), ("screws M3 × 8", 2)]
    assert ps.words("socket head screws M3 × 8") == {"socket", "head", "screw", "m3x8"}


def test_two_entries_that_fit_alike_are_an_error():
    assert any("or two alike" in f for f in planted("1 cord bung. Tools", "1 cord bung, 1 bung. Tools") + planted("1 cord bung. Tools", "1 cord bung, 1 cord bung. Tools"))


def test_the_manuals_table_of_a_column():
    name = "USER_MANUAL.md"
    assert planted("| Magnet, 6 × 3 mm | S-041 | 10 |", "| Magnet, 6 × 3 mm | S-041 | 8 |", name) == [
        "USER_MANUAL.md: chapter 12's table: Magnet, 6 × 3 mm (S-041): the table says 8, the steps add up to 10"]
    assert "no row for it" in planted("| Plug lead, cut in two: the plug behind the column | S-084 | 1 |\n", "", name)[0]


def test_the_check_prints_what_it_did_not_compare(capsys):
    assert cg.main([]) == 0
    out = capsys.readouterr().out
    assert "ASSEMBLY.md: chapter 9: 'the 24 V adapter" in out and "SETUP.md: no step has a Parts field" in out
