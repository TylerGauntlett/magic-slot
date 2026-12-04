"""Checks on demo/components.json, the inventory of every bought and electrical part the blueprint draws (T-0103).

CI runs the same checks through `python3 demo/build.py --check` (workflow `demo`); this file also proves that the
checks bite, by breaking a copy of the inventory and expecting each break to be reported.

    python3 -m pytest demo/tests -q
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import build  # noqa: E402

DOC = json.loads(build.COMPONENTS.read_text())
BOM = build.bom_rows()


def problems(doc=DOC, bom=BOM):
    return build.check_components(copy.deepcopy(doc), bom)


def test_inventory_is_clean():
    assert problems() == []


def test_every_bom_row_is_drawn_or_excluded_with_a_reason():
    drawn = {e["bom_id"] for e in DOC["components"] + DOC["paths"] if e["bom_id"]}
    excluded = {x["bom_id"]: x["reason"] for x in DOC["excluded"]}
    for row in BOM:
        assert row in drawn or excluded.get(row), row
    assert not drawn & set(excluded)


def test_a_new_bom_row_nobody_placed_fails_the_build():
    bom = dict(BOM, **{"S-999": {"id": "S-999", "part": "A part bom added and nobody drew"}})
    assert any("S-999" in p for p in problems(bom=bom))


def test_dropping_a_drawn_part_fails_the_build():
    doc = copy.deepcopy(DOC)
    doc["components"] = [e for e in doc["components"] if e["bom_id"] != "S-017"]      # the control board
    assert any("S-017" in p for p in problems(doc))


def test_an_exclusion_needs_a_reason_and_a_real_row():
    doc = copy.deepcopy(DOC)
    doc["excluded"].append({"bom_id": "S-998", "reason": ""})
    found = problems(doc)
    assert any("no reason" in p for p in found) and any("not a row" in p for p in found)


def test_an_envelope_without_an_evidence_tag_fails():
    doc = copy.deepcopy(DOC)
    doc["components"][0]["size_tag"] = "about 750 mm"
    assert any("evidence tag" in p for p in problems(doc))


def test_a_fixed_part_outside_the_enclosure_fails_unless_it_is_meant_to_be_outside():
    doc = copy.deepcopy(DOC)
    board = next(e for e in doc["components"] if e["id"] == "board")
    board["position_mm"][1] = -40                                     # in front of the front face
    assert any(p.startswith("board: outside the enclosure") for p in problems(doc))
    outside = [e["id"] for e in DOC["components"] if e["outside"]]
    assert sorted(outside) == ["brick", "pi-supply"]                 # the 24 V adapter and the Pi's wall plug, nothing else


def test_positions_go_stale_when_the_twin_moves(monkeypatch):
    monkeypatch.setattr(build.P, "PITCH_Z_MM", 90.0)
    assert any("twin values that have changed" in p for p in problems())


def test_the_full_build_of_the_task_is_present():
    ids = {e["id"]: e for e in DOC["components"] + DOC["paths"]}
    motion = ["track-motor", "lift-motor", "reach-motor", "track-belt", "track-pulley", "track-idler", "track-rail",
              "lift-screw", "lift-nut", "lift-coupler", "mast-column", "reach-belt", "reach-pulley", "reach-idler",
              "cart-wheel-1", "cart-wheel-4", "lift-wheel-1", "lift-wheel-4"]
    rest = ["board", "pi", "camera", "light-strip-1", "light-strip-2", "pump", "valve", "vacuum-sensor", "cup", "brick",
            "w-mains", "dc-jack", "pi-supply", "x-home-switch", "y-home-switch", "z-home-switch", "cup-switch",
            "tray-switch-28", "tray-switch-29", "tray-switch-30", "w-loop-track", "w-loop-mast", "w-loop-beam"]
    assert not [i for i in motion + rest if i not in ids]
    assert sum(e.get("bom_id") == "S-026" and "points_mm" not in e for e in ids.values()) == 3      # three steppers
    assert ids["lift-motor"]["rides"] == "track" and ids["lift-nut"]["rides"] == "lift" and ids["cup"]["rides"] == "reach"
    assert ids["track-motor"]["rides"] is None and ids["brick"]["outside"]
    assert set(DOC["categories"]) == {"motion", "electronics", "power", "pneumatics", "light/camera", "switches", "wiring"}
    assert {e["category"] for e in ids.values()} == set(DOC["categories"])


def test_no_screen_on_the_machine():
    """ADR-0022 decision 5: the blueprint shows where the user interacts and never draws a display on the machine."""
    for e in DOC["components"]:
        assert not any(w in e["name"].lower() for w in ("screen", "display", "touchscreen", "monitor")), e["id"]
    assert any("no screen" in c["note"] for c in DOC["context"])


def test_overlaps_are_reported_not_hidden():
    doc = copy.deepcopy(DOC)
    found = build.interferences(doc)
    assert all(c["overlap_mm"] > 0.5 for c in found)
    pump = next(e for e in doc["components"] if e["id"] == "pump")
    valve = next(e for e in doc["components"] if e["id"] == "valve")
    pump["connects_to"], valve["connects_to"] = [], []
    valve["position_mm"] = list(pump["position_mm"])                 # put one part inside another
    assert any({c["a"], c["b"]} == {"pump", "valve"} for c in build.interferences(doc))
    template = (build.ROOT / "demo" / "template.html").read_text()
    assert "CP.interferences" in template and "CP.known_conflicts" in template      # and the page lists them
