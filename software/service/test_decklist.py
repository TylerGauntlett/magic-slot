"""The decklist reader (`decklist.py`; ICD-04 section 2e; T-0360): a test for each of its cases."""
import pytest

from decklist import COUNT_MAX, LINES_TOLD, Names, Unreadable, read

NAMES = Names(["Lightning Bolt", "Shock", "Forest", "Lim-Dûl's Vault", "Fire // Ice", "Delver of Secrets // Insectile Aberration",
               "Hazmat Suit (Used)", "1996 World Champion", "Commander's Sphere", "Who // What // When // Where // Why", "X", "Ice",
               "Æther Vial", "Name Dropping", "+2 Mace"])


def cards(text, **kw):
    return dict(read(text, NAMES, **kw)[0])


def refused(text, **kw):
    with pytest.raises(Unreadable) as why:
        read(text, NAMES, **kw)
    return [(x["line"], x["text"]) for x in why.value.lines]


@pytest.mark.parametrize("line, want", [
    ("4 Lightning Bolt", 4), ("4x Lightning Bolt", 4), ("4X Lightning Bolt", 4), ("4 x Lightning Bolt", 4), ("Lightning Bolt", 1),
    ("  4   lightning  BOLT  ", 4), ("4\tLightning Bolt", 4),
    ("4 Lightning Bolt (M10) 146", 4), ("4 Lightning Bolt (m10)", 4), ("4 Lightning Bolt [M10]", 4), ("4 Lightning Bolt (PLST) M10-146", 4),
    ("4 Lightning Bolt (M10) 146 *F*", 4), ("1x Lightning Bolt (sta) 42★ *E* #burn", 1), ("Lightning Bolt #burn #cheap", 1),
    ("1x Lightning Bolt (sta) 42 *F* [Card Draw]", 1), ("4 Lightning Bolt *F* (M10) 146", 4),
])
def test_a_line_is_a_count_a_name_and_what_a_site_puts_after_it(line, want):
    assert cards(line) == {"Lightning Bolt": want}


@pytest.mark.parametrize("line, name, count", [
    ("Lim-Dul's Vault", "Lim-Dûl's Vault", 1), ("2 lim-dûl’s vault", "Lim-Dûl's Vault", 2), ("Aether Vial", "Æther Vial", 1),
    ("Delver of Secrets", "Delver of Secrets // Insectile Aberration", 1), ("2 Delver of Secrets/Insectile Aberration", "Delver of Secrets // Insectile Aberration", 2),
    ("Fire // Ice", "Fire // Ice", 1), ("Fire", "Fire // Ice", 1), ("Ice", "Ice", 1),         # a card's whole name before a front face
    ("Hazmat Suit (Used)", "Hazmat Suit (Used)", 1), ("2 Hazmat Suit (Used) (UND) 57", "Hazmat Suit (Used)", 2),
    ("1996 World Champion", "1996 World Champion", 1), ("2 1996 World Champion", "1996 World Champion", 2), ("4 X", "X", 4), ("4x X", "X", 4),
    ("+2 Mace", "+2 Mace", 1), ("Who/What/When/Where/Why", "Who // What // When // Where // Why", 1),
])
def test_names_as_people_and_sites_write_them(line, name, count):
    assert cards(line) == {name: count}


def test_the_same_name_on_several_lines_adds_up_in_the_order_they_stand():
    assert read("1 Shock\n2 Lightning Bolt\n\n3 shock (M19) 156", NAMES)[0] == [("Shock", 4), ("Lightning Bolt", 2)]


def test_what_is_not_a_card_is_skipped_and_the_boards_nobody_plays_are_not_wanted():
    text = ("\ufeff// my deck\r\n# a remark\r\nAbout\r\nName Burn and  friends\r\n\r\nCommander:\r\n1 Fire\r\nDECK\r\n2 Shock\r\n\r\nMain\r\n1 Shock\r\nSideboard\r\n1 Forest\r\n"
            "Companion\r\n1 X\r\nMaybeboard:\r\n4 Lightning Bolt\r\nno such card\r\nConsidering\r\n1 Lightning Bolt\r\nTokens\r\n1 Goblin\r\nsideboard\r\n1 Forest")
    assert read(text, NAMES) == ([("Fire // Ice", 1), ("Shock", 3), ("Forest", 2), ("X", 1)], "Burn and  friends")
    assert read("Deck\nName Dropping", NAMES) == ([("Name Dropping", 1)], None)      # only `About` names the deck
    assert read("About\nName\n1 Shock", NAMES) == ([("Shock", 1)], None)
    assert read("Commander's Sphere", NAMES) == ([("Commander's Sphere", 1)], None)  # a heading stands alone on its line
    assert read("\n// nothing\n", NAMES) == ([], None)


def test_every_line_it_cannot_read_is_named_and_nothing_is_taken():
    text = "4 Lightning Bolt\n4 Lightening Bolt (M10) 146\n\n0 Shock\n123456789 Shock\n4\n10000 Shock\n1 Forest"
    assert refused(text) == [(2, "4 Lightening Bolt (M10) 146"), (4, "0 Shock"), (5, "123456789 Shock"), (6, "4"), (7, "10000 Shock")]
    assert cards(f"{COUNT_MAX} Shock") == {"Shock": COUNT_MAX}
    assert len(refused("nonsense\n" * 500)) == LINES_TOLD and refused("y" * 5000) == [(1, "y" * 200)]


def test_without_card_data_a_name_nobody_knows_is_taken_as_written():
    assert cards("4 Lightening Bolt (M10) 146\nlim-dul's vault", strict=False) == {"Lightening Bolt": 4, "Lim-Dûl's Vault": 1}
    assert refused("0 Shock\n3 --", strict=False) == [(1, "0 Shock"), (2, "3 --")]


def test_a_long_paste_of_almost_matches_is_read_quickly():
    text = "\n".join("1 " + "(ab) " * 60 for _ in range(800))                      # under `api.BODY_MAX`
    assert len(refused(text)) == LINES_TOLD
