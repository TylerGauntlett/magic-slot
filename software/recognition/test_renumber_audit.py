"""Tests of the renumbered-set audit (T-0101) on stand-in records; the real run is in CI."""
import random

import renumber_audit as ra


def rec(id_, set_, num, released, art="a", oracle=None, frame="2015", **kw):
    r = {"id": id_, "name": "N" + (oracle or id_), "set": set_, "set_name": set_.upper(), "collector_number": num,
         "frame": frame, "released_at": released, "oracle_id": oracle or id_, "illustration_id": art,
         "large": "https://cards.scryfall.io/large/x.jpg", "promo": False, "promo_types": [], "variation": False,
         "set_type": "expansion"}
    r.update(kw)
    return r


def world():
    # und: the originals. ulst: copies numbered afresh. a25: a Masters set, half copies with new numbers, half new art.
    cards = [rec(f"u{i}", "und", str(70 + i), "2020-02-01", art=f"art{i}", oracle=f"o{i}") for i in range(4)]
    cards += [rec(f"l{i}", "ulst", str(40 + i), "2024-01-01", art=f"art{i}", oracle=f"o{i}", set_type="masters") for i in range(4)]
    cards += [rec(f"m{i}", "a25", str(10 + i), "2021-01-01", art=f"art{i}" if i < 2 else f"new{i}", oracle=f"o{i}") for i in range(4)]
    return cards


def test_sources_are_earlier_copies_in_another_set():
    s = ra.find_sources(world())
    assert s["l0"] == "u0" and s["m1"] == "u1"
    assert "u0" not in s and "m2" not in s          # originals and new art have no source


def test_candidate_flag():
    cards = world()
    st = ra.set_stats(cards, ra.find_sources(cards))
    assert st["ulst"]["candidate"] and st["ulst"]["copy_share"] == 1.0
    assert not st["und"]["candidate"]
    assert st["a25"]["candidate"]                     # half copies, all renumbered: only the reads tell it apart


def test_score_read_tells_own_from_source():
    cards = {c["id"]: c for c in world()}
    src = cards["u2"]                                 # und 72
    assert ra.score_read("072/096 UND", cards["l2"], src)["kind"] == "source"
    assert ra.score_read("042 ULST EN", cards["l2"], src)["kind"] == "own"
    assert ra.score_read("", cards["l2"], src)["kind"] == "neither"


def test_listing_does_not_hide_the_own_line():
    # ulst is in RENUMBERED_SETS; the audit must still derive its own number to compare
    assert ra.raw_line(world()[4]).number == "40"
    assert "ulst" in ra.recog.RENUMBERED_SETS


def test_verdict():
    assert ra.verdict({"source": 3}) == "renumbered"
    assert ra.verdict({"own": 5, "source": 1}) == "as numbered"
    assert ra.verdict({"own": 1}) == "undecided"
    assert ra.verdict({"own": 2, "source": 2}) == "undecided"
    assert ra.verdict({"own": 1, "same number": 5}) == "as numbered"


def test_choose_reads_prefers_telling_cards():
    cards = world()
    src = ra.find_sources(cards)
    plan, why = ra.choose_reads(cards, src, ra.set_stats(cards, src), random.Random(1))
    assert why["ulst"] == "listed" and why["a25"] == "candidate"
    a25 = [p for p in plan if p["card"]["set"] == "a25"]
    assert [p["source"] is not None for p in a25[:2]] == [True, True]


def test_undecided_modern_sets_must_be_listed():
    v = ra.verdicts([{"set": "a", "frame": "2015", "fetched": True, "kind": "neither"},
                     {"set": "b", "frame": "2003", "fetched": True, "kind": "neither"}])
    assert v["a"][0] == "unconfirmed" and v["b"][0] == "undecided, old frame"


def test_undecided_without_lookalike_is_not_forced_onto_the_list():
    stats = {"x": {"candidate": False}, "y": {"candidate": True}}
    v = ra.verdicts([{"set": "x", "frame": "2015", "fetched": True, "kind": "neither"},
                     {"set": "y", "frame": "2015", "fetched": True, "kind": "neither"}], stats)
    assert v["x"][0] == "undecided, no look-alike" and v["y"][0] == "unconfirmed"
