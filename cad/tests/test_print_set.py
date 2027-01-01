"""The print plan catches what would leave a piece out, print it twice or in the wrong filament (T-0473). Needs no build."""
import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cad"))
import print_set as ps  # noqa: E402


def test_the_page_is_current_and_nothing_is_missing():
    assert ps.problems() == []
    assert ps.PLAN.read_text() == ps.render(), "run `python3 cad/print_set.py --write`"


def test_a_new_piece_must_get_a_plate(monkeypatch):
    man = dict(ps.manifest(), bin_new=ps.manifest()["bin_clip"])
    monkeypatch.setattr(ps, "manifest", lambda: man)
    assert any("bin_new" in p and "on no plate" in p for p in ps.problems())


@pytest.mark.parametrize("change, text", [
    (lambda pl: pl.pop(next(i for i, p in enumerate(pl) if p.id == "W1")), "bin_shell: 3 on the plates for the machine, 4 counted"),
    (lambda pl: pl.append(ps.Plate("W99", "W", {"bin_clip": 1})), "bin_clip: 10 on the plates for the machine, 9 counted"),
    (lambda pl: pl.append(ps.Plate("W99", "W", {"cart_bridge": 1, "bin_clip": 1}, "", {})), "plate W99 mixes filaments"),
    (lambda pl: pl.append(ps.Plate("W1", "W", {"bin_clip": 1}, "", {})), "plate W1 twice"),
])
def test_a_wrong_plate_fails_by_name(monkeypatch, change, text):
    plates = copy.deepcopy(ps.PLATES)
    change(plates)
    monkeypatch.setattr(ps, "PLATES", plates)
    assert any(text in p for p in ps.problems()), ps.problems()


def test_the_drawn_machine_is_what_the_plan_prints(tmp_path):
    drawn = [{"part": n} for n, c in ps.needed().items() if n != "bin_prop" for _ in range(c)] + [{"part": "a_bought_part"}]
    f = tmp_path / "assembly.json"
    f.write_text(json.dumps({"instances": drawn}))
    assert ps.problems(f) == []
    f.write_text(json.dumps({"instances": drawn + [{"part": "bin_tray"}]}))
    assert any("bin_tray: the drawn machine holds 4" in p for p in ps.problems(f))


def test_a_changed_piece_keeps_a_marked_figure_until_it_is_sliced_again():
    man = {"bin_clip": {"stl_sha256": "new", "volume_mm3": 200.0}}
    sl = {"pieces": {"bin_clip": {"stl_sha256": "old", "volume_mm3": 100.0, "g": 1.0, "min": 10.0}}, "plates": {}}
    assert ps.figures("bin_clip", man, sl) == (2.0, 20.0, "~")
    sl["pieces"]["bin_clip"]["stl_sha256"] = "new"
    assert ps.figures("bin_clip", man, sl) == (1.0, 10.0, "")


def test_a_piece_moved_to_another_plastic_is_marked_until_it_is_sliced_again():
    """T-0612: the window pane went from PLA to PETG without a change of shape."""
    man = {"bin_window": {"stl_sha256": "same", "volume_mm3": 100.0}}
    sl = {"pieces": {"bin_window": {"stl_sha256": "same", "volume_mm3": 100.0, "g": 1.0, "min": 10.0, "plastic": "PLA"}}, "plates": {}}
    assert ps.figures("bin_window", man, sl)[2] == "~"
    sl["pieces"]["bin_window"]["plastic"] = "PETG"
    assert ps.figures("bin_window", man, sl)[2] == ""


def test_the_window_panes_are_clear_and_alone_on_their_plate():
    assert ps.row("bin_window") == ps.CLEAR and [p.pieces for p in ps.PLATES if "bin_window" in p.pieces] == [{"bin_window": 5}]


def test_a_spool_too_few_on_the_parts_list_fails_by_name(monkeypatch):
    rows = [dict(r, qty=5) if r["id"] == ps.BLACK else r for r in ps.bom.rows()]
    monkeypatch.setattr(ps.bom, "rows", lambda: rows)
    assert any("more filament than the parts list has: S-086: 5 on the parts list, 6 needed" in p for p in ps.problems()), ps.problems()


def test_a_bench_print_the_register_does_not_count_fails(monkeypatch):
    plates = copy.deepcopy(ps.PLATES)
    next(p for p in plates if p.id == "B1").pieces["photo_station"] = 2
    monkeypatch.setattr(ps, "PLATES", plates)
    assert any(p.startswith("photo_station: 2 on the plates for the bench only, 1 in") for p in ps.problems()), ps.problems()
