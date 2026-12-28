#!/usr/bin/env python3
"""The cover sensors, the cover holds and the tray hold for N48 and for N52 magnets, side by side (T-0459).

    python3 lanes/elec/scripts/magnet_grades.py          the table; exit 1 if a grade fails a row

Nothing is computed here that another script owns: each check is run from its own file with the magnet's remanence changed.
- sensors: cover_sensor.py (its BR), over its 18 walls and its lifts at blade spans 5, 7 and 8 mm;
- covers: lanes/cad/magnet_pull.py. Its pulls are scaled to the seller's figure at contact, so changing its BR ALONE CHANGES
  NOTHING: the scale takes it out again (and `pair_pull` keeps the BR it was made with). A pull goes with the remanence squared, so the seller's figure is scaled by that too;
- trays: the "tray hold" rows of lanes/mech/section_check.py, which reads magnet_pull.py;
- covers' weights as drawn, and the pull on steel that passes a cover: lanes/mech/cover_check.py. It needs build123d;
  without it magnet_pull.py's typed weights stand and the steel rows are left out, and the script says so.
Limits are the owners' own; none is typed here.
"""
import contextlib
import importlib.util
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cover_sensor as CS  # noqa: E402

ROOT = CS.ROOT
PULL = os.path.join(ROOT, "lanes", "cad", "magnet_pull.py")
SECTION = os.path.join(ROOT, "lanes", "mech", "section_check.py")
COVERS = os.path.join(ROOT, "lanes", "mech", "cover_check.py")


def load(name, path):
    """The file as a fresh module, its printing dropped. section_check.py ends in sys.exit() when a row fails: kept."""
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            spec.loader.exec_module(m)
        except SystemExit:
            pass
    return m


def pull_model(br):
    """magnet_pull.py for a magnet of remanence `br`, left in sys.modules for section_check.py to import."""
    mp = load("magnet_pull", PULL)
    want = mp.pair_pull(1.0) * mp.table()[1] * (br / mp.BR) ** 2
    mp.SELLER_PULL_N *= (br / mp.BR) ** 2
    mp.BR = br
    mp.pair_pull = mp._puller(*mp.GRID)                  # the one made at import holds the old remanence
    assert abs(mp.pair_pull(1.0) * mp.table()[1] / want - 1) < 1e-6, "the new remanence did not reach magnet_pull.py's pulls"
    return mp


def sensors(br):
    """[(row, value, limit, 'max' or 'min')] of cover_sensor.py at remanence `br`."""
    CS.BR = br
    on_at, on_ext, opens = [], [], []
    walls = [(n, c, s) for n in (2, 3, 4) for c in CS.CAPS for s in (5.0, 7.0, 8.0)]
    ok = True
    for n, cap, span in walls:
        good, (close_max, _, _, release), rows = CS.check(n, cap, span, verbose=False)
        ok &= good
        for _, _, low, near, _ in rows:
            on_at.append((low - near) / CS.T_AT[1])
            on_ext.append((low - near) / close_max)
            opens.append(release / near)
    lift, bench = CS.lift_summary(), CS.bench_gap(CS.STATED_LIFT)
    rows = [("reed closed, cover on: field over 15 A (times)", min(on_at), CS.MARGIN_CLOSE_AT, "min"),
            ("reed closed, cover on: over the strongest pull-in (times)", min(on_ext), CS.MARGIN_CLOSE_EXTREME, "min"),
            ("reed open, cover off: release over the other magnets (times)", min(opens), CS.MARGIN_OPEN, "min"),
            ("lift by which every reed opens (mm)", lift["worst"], lift["stated"], "max")]
    said = {"closes coming down (mm)": lift["closes"], "opens, 10 A read directly (mm)": lift["direct10"],
            "opens, 15 A read directly (mm)": lift["direct15"], "pull-in that opens by 10 mm (A)": (lift["need10"],),
            "bench gap for the stated lift, lid / back (mm)": (min(g for k, g in bench.items() if k != "back"), bench["back"])}
    assert ok == all(holds(r) for r in rows[:3]), "this script reads cover_sensor.check() otherwise than it judges itself"
    return rows, said


def holds(row):
    _, value, limit, way = row
    return value <= limit if way == "max" else value >= limit


def pulls(br, drawn):
    """The hold rows at remanence `br`; `drawn` is cover_check.py as a module, or None."""
    mp = pull_model(br)
    scale = mp.table()[1]
    if drawn:
        grams = {"lid plate": drawn.lid_g, "tower lid": drawn.tower_lid_g, "cap lid": drawn.cap_lid_g}
        mp.COVERS = {k: (pair, grams.get(k, g), up) for k, (pair, g, up) in mp.COVERS.items()}
    back = mp.pair_pull(mp.GAPS_DRAWN["back cover to its rail keeper"]) * scale
    rows = [("back cover held: a quarter of a pair's pull (N)", back / 4, mp.NEED_N["back cover to its rail keeper"], "min")]
    rows += [(f"{k}: force to take it off (N)", v, mp.MAX_LIFT_N, "max") for k, v in mp.take_off_n(scale).items()]
    sec = load("section_check_grade", SECTION)
    for name, value, limit, _, _ in sec.rows:
        if name.startswith("tray hold"):
            rows.append((name, value, limit, "max" if "pull-out" in name else "min"))
    assert sum(r[0].startswith("tray hold") for r in rows) == 3, "section_check.py's tray hold rows were renamed"
    if drawn:
        steel, typed = drawn.PULL_STEEL_N, drawn.BR
        drawn.PULL_STEEL_N, drawn.BR = steel * (br / drawn.MP.BR) ** 2, br
        rows += [("lid magnet on the follower's bearings (N)", drawn.pull_n(13.0), drawn.FOLLOWER_LOAD_N / 100, "max"),
                 ("back cover's magnet on the reach motor (N)", drawn.pull_n(9.0), 0.39 * drawn.G / 100, "max")]
        drawn.PULL_STEEL_N, drawn.BR = steel, typed
    # the edge: how much stronger than today's a pair may be before the first cover needs over the limit
    heaviest = max(mp.take_off_n(scale).items(), key=lambda kv: kv[1])
    pair, g, up = mp.COVERS[heaviest[0]]
    weight = g / 1000 * 9.81 if up else 0.0
    most = (mp.MAX_LIFT_N - weight) / 2
    raw = weight + 2 * mp.pair_pull(mp.GAPS_DRAWN[pair])        # the model's own newtons, not scaled to the seller
    said = {"pull of a pair at 2.1 and 1.0 mm (N)": (back, mp.pair_pull(1.0) * scale),
            f"{heaviest[0]}: the pull a pair may have before the limit (N)": (most,),
            f"{heaviest[0]} with the model NOT scaled to the seller (N)": (raw,)}
    return rows, said


def main():
    drawn = load("cover_check", COVERS) if importlib.util.find_spec("build123d") else None
    if drawn is None:
        print("no build123d: covers' weights as typed in magnet_pull.py, the steel rows of cover_check.py left out\n")
    before = CS.BR
    cols = [("N48", CS.BR_USED["N48"])] + [(g, b) for g in CS.BR_RANGE for b in CS.BR_RANGE[g]]
    got = []
    for grade, br in cols:
        (a, sa), (b, sb) = sensors(br), pulls(br, drawn)
        got.append((a + b, {**sa, **sb}))
    CS.BR = before
    print(f"{'':68s}{'limit':>9s}" + "".join(f"{g + ' ' + format(b, '.2f'):>14s}" for g, b in cols))
    bad = []
    for i, (name, _, limit, way) in enumerate(got[0][0]):
        line = f"{name:68s}{('<= ' if way == 'max' else '>= ') + format(limit, '.3g'):>9s}"
        for (grade, br), (rows, _) in zip(cols, got):
            line += f"{rows[i][1]:12.3f}{'  ' if holds(rows[i]) else ' X'}"
            if not holds(rows[i]):
                bad.append(f"{grade} at {br} T: {name} {rows[i][1]:.3f} against {limit:.3g}")
        print(line)
    print("\nstated, no limit of their own:")
    for key in got[0][1]:
        print(f"{key:77s}" + "".join(f"{' / '.join(format(v, '.2f') for v in said[key]):>14s}" for _, said in got))
    if bad:
        raise SystemExit("\nFAILS: " + "; ".join(bad))
    print("\nboth grades pass every row, at both ends of their range")


if __name__ == "__main__":
    main()
