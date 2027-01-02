#!/usr/bin/env python3
"""The print plan and the print set (T-0473, order-point line OP-9 of ADR-0023).

  python3 cad/print_set.py --write                       write release/print/print-plan.md
  python3 cad/print_set.py --check                       fail if that page is not what the inputs give, or the plan has a hole
  python3 cad/print_set.py --pack cad/out DIR            lay the print files out under the names the plan gives (CI's artifact `print-set`)
      --assembly cad/out/blueprint/assembly.json         with --check: the plan prints what the drawn machine holds

Inputs: cad/manifest.lock.json (every piece, its volume and the hash of its mesh), lanes/qa/supports.md (supports),
lanes/bom/build_bom.py (which filament row a piece takes, how many the machine needs), cad/sliced.json (grams and minutes from
Bambu Studio, by cad/print_slice.py), and what this file states: the P- numbers' pieces, the plates and what waits.
After a change to a part: `python3 cad/build.py --update-lock`, then `--write` here. A piece changed since it was sliced keeps a
figure scaled by its volume, marked ~, until `print slice` has run again.
"""
import argparse, dataclasses, hashlib, json, math, pathlib, re, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAN = ROOT / "release" / "print" / "print-plan.md"
MANIFEST = ROOT / "cad" / "manifest.lock.json"
SLICED = ROOT / "cad" / "sliced.json"
SUPPORTS = ROOT / "lanes" / "qa" / "supports.md"
sys.path.insert(0, str(ROOT / "lanes" / "bom"))
import build_bom as bom  # noqa: E402

BLACK, GREY, PETG, CLEAR = "S-086", "S-081", "S-087", "S-093"
ROWS = (BLACK, GREY, PETG, CLEAR)
FOLDER = {BLACK: "black-pla", GREY: "grey-pla", PETG: "black-petg", CLEAR: "clear-petg"}
SPOOL = {BLACK: "black PLA", GREY: "matte grey PLA", PETG: "black PETG", CLEAR: "clear PETG"}
NEVER = {"retriever_envelope", "sample_tray", "pocket_study"}      # in cad's manifest, on no plate (PRINTED_LEFT_OUT says why)
BRIM = {"beam_root"}                                                # its PRINT_NOTE; no other piece gets one

# Every P- number (ADR-0012 section 7): what it is, its files. No file: not drawn, and the reason.
P_NUMBERS = {
    "P-001": ("Card stand for the recognition bench", ["photo_station", "photo_station_frame", "photo_station_frame_wide"], ""),
    "P-002": ("Light diffuser", [], "Nothing to print: B-001 takes baking paper or frosted tape"),
    "P-003": ("Pick head", ["pick_head", "pick_head_mount", "pick_head_plunger"], ""),
    "P-004": ("Peel-post inserts", ["peel_post_2", "peel_post_2_5", "peel_post_3"], ""),
    "P-005": ("Test pocket", ["rig_pocket"], "For B-002 only: the machine has none. Each needs an insert (P-006) in its rear wall"),
    "P-006": ("Pocket-mouth lip inserts", ["rig_lip_0", "rig_lip_0_5", "rig_lip_1"], "For B-002 only: none, 0.5 and 1.0 mm; the machine's bins have the 0.5 mm lip printed on"),
    "P-007": ("Hand handle for the pick head", ["rig_handle"], "For B-002 stage 1 only: the machine has none"),
    "P-008": ("Bracket, pick head to lift carriage", ["rig_bracket"], "For B-002 stage 2 only: it stands for the machine's beam, rail and carriage on the root block (P-028)"),
    "P-009": ("Pocket shuttle with spacers", ["rig_shuttle", "rig_key", "rig_spacer_1", "rig_spacer_1_5", "rig_spacer_2", "rig_spacer_2_5", "rig_spacer_3_5", "rig_bay", "rig_bay_tail", "rig_tray"], "For B-002 stage 2 only: the plate the pockets slide on, its key, five thicknesses of spacer, and one tray bay of the input/output bin with a short tray, to stand in a pocket's place"),
    "P-010": ("Rig column parts", ["rig_foot", "rig_deck", "rig_stop"], "For B-002 stage 2 only: the column's foot with the motor's shelf, the deck for the shuttle, the home switch's stop. The nut sits in the root block (P-028)"),
    "P-011": ("Assembly prop, a tool", ["bin_prop"], ""),
    "P-027": ("Mast cap", ["mast_cap"], ""),
    "P-028": ("Beam root block", ["beam_root"], ""),
    "P-029": ("Reach motor mount", ["reach_motor_mount"], ""),
    "P-030": ("Cart bridge", ["cart_bridge"], ""),
    "P-031": ("Joint frame, rear piece", ["bin_frame"], ""),
    "P-032": ("Lift stop", ["bin_tower_stop"], ""),
    "P-033": ("Joint frame, strut", ["bin_strut"], ""),
    "P-034": ("Loop arm", ["loop_arm"], ""),
    "P-035": ("Mast loop foot", ["mast_loop_foot"], ""),
    "P-036": ("Lens film holder", ["lens_film_cap", "lens_film_ring"], ""),
}


@dataclasses.dataclass
class Plate:
    id: str
    stage: str
    pieces: dict
    why: str = ""
    machine: dict = None      # how many of them go into the machine; None: all

    def used(self):
        return self.pieces if self.machine is None else self.machine


STAGES = {
    "T": ("Test prints, before anything is bought",
          "From filament you own. They answer whether the parts fit, and they are **not** parts of the machine: the bases are drawn again after "
          "B-006 Part A. Print B-003's and B-005's coupons first, from the folder `bench-coupons`; their own pages say how."),
    "B": ("Bench prints, when the order has arrived",
          "B-001 and B-002 run before the wall is printed. What passes here goes into the machine and is not printed again."),
    "W": ("The wall", "After B-001 and B-002 have passed. W1 first: it is the piece the machine has most of, so it shows early whether the grams below are right."),
    "R": ("What moves, and its mounts", "After B-002, but for R2, which its stage 2 already uses. R2 and R3 wait for one reading each, named in \"What waits\"."),
}
PLATES = [
    Plate("T1", "T", {"bin_base_board": 1}, "B-006 Part A", {}),
    Plate("T2", "T", {"bin_base": 1}, "B-006 Part A", {}),
    Plate("B1", "B", {"photo_station": 1, "lens_film_cap": 1, "lens_film_ring": 1}, "B-001: the stand's box, and the machine's own lens film holder",
          {"lens_film_cap": 1, "lens_film_ring": 1}),
    Plate("B2", "B", {"photo_station_frame": 1}, "B-001: the card rest", {}),
    Plate("B3", "B", {"photo_station_frame_wide": 1}, "B-001: the fallback's card rest", {}),
    Plate("B4", "B", {"pick_head": 1, "pick_head_mount": 2, "pick_head_plunger": 1, "peel_post_2": 2, "peel_post_2_5": 2, "peel_post_3": 2, "bin_tray": 1},
          "B-002: the head, a second mount plate to pull on, the three pairs of posts, and one tray",
          {"pick_head": 1, "pick_head_mount": 1, "pick_head_plunger": 1, "peel_post_2_5": 2, "bin_tray": 1}),
    Plate("B5", "B", {"reach_motor_mount": 1, "mast_loop_foot": 1}, "B-002 step 54: both go into the machine if the cable loop passes there; if not, they are drawn again"),
    Plate("B6", "B", {"bin_cap_base": 1, "bin_reed_holder": 1}, "B-006 Part B: the end cap base and one reed clip"),
    Plate("B7", "B", {"rig_pocket": 2, "rig_handle": 1, "rig_lip_0": 2, "rig_lip_0_5": 2, "rig_lip_1": 2}, "B-002 stage 1: the two test pockets (P-005), their lip inserts (P-006) and the head's handle (P-007). The machine has none of them", {}),
    Plate("B8", "B", {"rig_deck": 1}, "B-002 stage 2: the lift rig's deck (P-010), on its top", {}),
    Plate("B9", "B", {"rig_foot": 1, "rig_stop": 1, "rig_bracket": 1}, "B-002 stage 2: the rest of the lift rig (P-008, P-010). It also takes plate R2, once its row in \"What waits\" is settled, and plate B5", {}),
    Plate("B10", "B", {"rig_shuttle": 1, "rig_key": 1, "rig_spacer_1": 1, "rig_spacer_1_5": 1, "rig_spacer_2": 1, "rig_spacer_2_5": 1, "rig_spacer_3_5": 3}, "B-002 stage 2: the shuttle for the two test pockets, its key and its spacers (P-009)", {}),
    Plate("B11", "B", {"rig_bay": 1, "rig_bay_tail": 1, "rig_tray": 1}, "B-002 stage 2, steps 23 to 25, 31, 32 and 51: one tray bay of the input/output bin in two pieces, and a tray with short runners for the shuttle (P-009). Steps 23 to 25 and 31 take the whole tray of plate B4", {}),
    Plate("W1", "W", {"bin_shell": 1}, "**Weigh it** and read \"How much filament\" below"),
    Plate("W2", "W", {"bin_shell": 1}),
    Plate("W3", "W", {"bin_shell": 1}),
    Plate("W4", "W", {"bin_shell": 1}),
    Plate("W5", "W", {"bin_shell_cam": 1}, "Black: the card mirrors what lies under it"),
    Plate("W6", "W", {"bin_shell_io": 1}, "**The only grey piece in the machine**: its walls stand round the card in the picture"),
    Plate("W7", "W", {"bin_tower_base": 1}),
    Plate("W8", "W", {"bin_base_pi": 1}),
    Plate("W9", "W", {"bin_base_board": 1}),
    Plate("W10", "W", {"bin_base": 1}),
    Plate("W11", "W", {"bin_tower": 1}),
    Plate("W12", "W", {"bin_tower_top": 1}),
    Plate("W13", "W", {"bin_cap": 1}),
    Plate("W14", "W", {"bin_cap_top": 1}),
    Plate("W15", "W", {"bin_tray": 2, "bin_cord_bung": 1}, "The other two trays"),
    Plate("W16", "W", {"bin_deck_pi": 1, "bin_deck_board": 1, "bin_prop": 1}),
    Plate("W17", "W", {"bin_clip": 9, "bin_keeper": 12, "bin_plug": 3, "bin_reed_holder": 2}, "The small pieces: count them off the plate"),
    Plate("W18", "W", {"bin_back_first": 1}),
    Plate("W19", "W", {"bin_back": 1}),
    Plate("W20", "W", {"bin_back": 1}),
    Plate("W21", "W", {"bin_lid_first": 1}),
    Plate("W22", "W", {"bin_lid": 1}),
    Plate("W23", "W", {"bin_lid": 1}),
    Plate("W24", "W", {"bin_tower_lid": 1, "bin_cap_lid": 1}),
    Plate("W25", "W", {"screen_frame": 1}),
    Plate("W26", "W", {"bin_frame": 1, "bin_strut": 1}, "The first joint frame, alone: B-006 Part C tries it (steps 4.5 to 4.7)"),
    Plate("W27", "W", {"bin_frame": 2, "bin_strut": 2}, "After B-006 Part C"),
    Plate("W28", "W", {"bin_window": 5}, "**The only clear pieces**: the panes you look through into the bins. Clean the plate first: every mark on it shows in the pane"),
    Plate("R1", "R", {"track_motor_mount": 1, "mast_cap": 1, "bin_tower_stop": 1}),
    Plate("R2", "R", {"beam_root": 1}, "With a brim, the only piece that gets one. B-002 stage 2 already carries the head on it: print it once stage 1 has read step 49"),
    Plate("R3", "R", {"cart_bridge": 1}),
    Plate("R4", "R", {"bin_board_tray": 1, "loop_arm": 1}),
]

# Not to be printed for the machine yet: pieces, until what, why. The change that settles a row takes it out.
WAITS = [
    (["bin_base", "bin_base_board", "bin_base_pi", "bin_tower_base", "bin_cap_base"], "B-006 Part A is read",
     "It can change every base once more. T1 and T2 are printed before that, as test pieces only"),
    (["bin_base_board"], "also B-002 step 1 is read and the pump's seat is drawn (T-0413)", "The seat follows the maker's drawing of the pump (T-0566); nobody has measured one"),
    (["bin_frame", "bin_strut"], "B-006 step 3.12 has measured the joined plug and the slot",
     "The plug's pocket in the frame's foot is drawn for guessed sizes; one wrong size costs all three frames"),
    (["bin_shell_cam"], "B-001 is read", "The strips' and the camera's seats in it are drawn on guessed sizes"),
    (["beam_root"], "B-002 step 49 is inside its limits", "The arm that holds the lift nut is one print with the block"),
    (["cart_bridge"], "B-002 step 45 is inside its limits", "It is drawn for one seller's cart plate"),
]


# ---- the inputs --------------------------------------------------------------------------------------------------
def manifest():
    return json.loads(MANIFEST.read_text())


def printed():
    """Every piece that is on a plate, by name."""
    return sorted({n for p in PLATES for n in p.pieces})


def row(piece):
    """The register row of the filament a piece takes."""
    return bom.filament(piece)


def plastic(piece):
    return bom.plastic(piece)


def needed():
    """{piece: how many the machine holds}, from the register's own lists."""
    return bom.in_machine()


def supports():
    """(every piece in supports.md, {piece: what to support}) from its two tables."""
    text = SUPPORTS.read_text()
    pieces = text.split("## The pieces")[1].split("\n## ")[0]
    verdict = {}
    for line in pieces.splitlines():
        m = re.match(r"\| `(\w+)`", line)
        if m:
            verdict[m.group(1)] = line.rstrip(" |").split("|")[-1].strip(" *")
    where = {}
    for line in text.split("## Where the supports go")[1].split("\n## ")[0].splitlines():
        m = re.match(r"\| `(\w+)` \|", line)
        if m:
            where[m.group(1)] = line.strip("| \n").split(" | ")[-1].strip()
    needs = {p for p, v in verdict.items() if v != "no supports"}
    if needs != set(where):
        raise SystemExit(f"supports.md: its two tables name different pieces: {sorted(needs ^ set(where))}")
    return verdict, where


def sliced():
    return json.loads(SLICED.read_text()) if SLICED.exists() else {"pieces": {}, "plates": {}}


def figures(piece, man, sl):
    """(grams, minutes or None, how): how is '' as sliced, '~' scaled by volume since the piece changed or never sliced."""
    g, how = bom.piece_grams(piece, man, sl["pieces"])
    got = sl["pieces"].get(piece)
    if not got:
        return g, None, how
    return g, got["min"] * (man[piece]["volume_mm3"] / got["volume_mm3"] if how else 1), how


def plate_figures(p, man, sl):
    """The plate's own figures when it was sliced with these pieces as they are now, else the sum of its pieces'."""
    each = {n: figures(n, man, sl) for n in p.pieces}
    whole = sl["plates"].get(p.id)
    if whole and whole["pieces"] == p.pieces and not any(h for *_, h in each.values()):
        return whole["g"], whole["min"], ""
    g = sum(each[n][0] * c for n, c in p.pieces.items())
    m = None if any(e[1] is None for e in each.values()) else sum(each[n][1] * c for n, c in p.pieces.items())
    return g, m, "" if sum(p.pieces.values()) == 1 and not any(h for *_, h in each.values()) else "~"


def shape(piece, man):
    return man[piece]["stl_sha256"][:8]


# ---- what must hold ----------------------------------------------------------------------------------------------
def problems(assembly=None):
    man, sl = manifest(), sliced()
    verdict, where = supports()
    out = [f"{p}: in cad's manifest, on no plate (add it to PLATES, or to NEVER with a reason in build_bom.PRINTED_LEFT_OUT)"
           for p in sorted(set(man) - set(printed()) - NEVER)]
    out += [f"{p}: on a plate, not in cad's manifest" for p in printed() if p not in man]
    out += [f"{p}: no row in lanes/qa/supports.md" for p in printed() if p not in verdict]
    have = {}
    for p in PLATES:
        for n, c in p.used().items():
            have[n] = have.get(n, 0) + c
            if c > p.pieces.get(n, 0):
                out.append(f"plate {p.id}: {c} x {n} for the machine, {p.pieces.get(n, 0)} printed")
        if len({row(n) for n in p.pieces}) > 1:
            out.append(f"plate {p.id} mixes filaments")
        if len(p.pieces) > 1 and set(p.pieces) & BRIM:
            out.append(f"plate {p.id}: a piece with a brim shares its plate")
        got = sl["plates"].get(p.id)
        if got and got["pieces"] == p.pieces and got["plates"] != 1:
            out.append(f"plate {p.id} did not fit one plate when it was sliced")
    want = needed()
    out += [f"{n}: {have.get(n, 0)} on the plates for the machine, {want.get(n, 0)} counted in build_bom.py"
            for n in sorted(set(have) | set(want)) if have.get(n, 0) != want.get(n, 0)]
    bench = {}
    for p in PLATES:
        for n, c in p.pieces.items():
            if p.stage != "T" and c > p.used().get(n, 0):
                bench[n] = bench.get(n, 0) + c - p.used().get(n, 0)
    out += [f"{n}: {bench.get(n, 0)} on the plates for the bench only, {bom.BENCH_PRINTED.get(n, 0)} in build_bom.BENCH_PRINTED"
            for n in sorted(set(bench) | set(bom.BENCH_PRINTED)) if bench.get(n, 0) != bom.BENCH_PRINTED.get(n, 0)]
    mass = totals(man, sl)[0]
    out += [f"the plan needs more filament than the parts list has: {x}"
            for x in bom.spool_gaps({r: (m["machine"] + m["bench"]) / 1000 for r, m in mass.items()})]
    ids = [p.id for p in PLATES]
    out += [f"plate {i} twice" for i in sorted({i for i in ids if ids.count(i) > 1})]
    known = set(re.findall(r"^\|\s*(P-\d{3})\s*\|", (ROOT / "docs" / "decisions" / "ADR-0012-f1-reconciliation.md").read_text(), re.M))
    out += [f"{i}: in one of ADR-0012 section 7 and P_NUMBERS only" for i in sorted(known ^ set(P_NUMBERS))]
    files = [f for _, fs, _ in P_NUMBERS.values() for f in fs]
    out += [f"{f}: named by a P- number, on no plate" for f in files if f not in printed()]
    out += [f"{f}: named by two P- numbers" for f in sorted({f for f in files if files.count(f) > 1})]
    out += [f"{n}: in WAITS, on no plate" for ns, _, _ in WAITS for n in ns if n not in printed()]
    if assembly:
        drawn, asm = {}, json.loads(pathlib.Path(assembly).read_text())
        for i in asm["instances"]:
            n = re.sub(r"^(bin_keeper|peel_post_2_5)_\w+$", r"\1", i["part"])      # one print, two ways in (cad/assembly.py)
            if n in man or asm.get("parts", {}).get(i["part"], {}).get("kind") == "printed":
                drawn[n] = drawn.get(n, 0) + 1
        # the prop is a tool: the drawn machine does not hold it
        out += [f"{n}: the drawn machine holds {drawn.get(n, 0)}, the plan prints {want.get(n, 0)} for it"
                for n in sorted((set(drawn) | set(want)) - NEVER - {"bin_prop"}) if drawn.get(n, 0) != want.get(n, 0)]
    return out


# ---- the page ----------------------------------------------------------------------------------------------------
def hm(minutes):
    if minutes is None:
        return "?"
    m = int(round(minutes))
    return f"{m // 60} h {m % 60:02d}" if m >= 60 else f"{m} min"


def grams(g, how=""):
    return f"{how}{g:,.0f}" if g >= 10 else f"{how}{g:.1f}"


def totals(man=None, sl=None):
    """{row: {'machine', 'bench', 'test'}} grams, and the same in minutes for every plate: ({..}, {stage: (minutes, plates)})."""
    man, sl = man or manifest(), sl or sliced()
    mass = {r: {"machine": 0.0, "bench": 0.0, "test": 0.0} for r in ROWS}
    time = {s: [0.0, 0] for s in STAGES}
    for p in PLATES:
        for n, c in p.pieces.items():
            g = figures(n, man, sl)[0]
            m = p.used().get(n, 0)
            mass[row(n)]["machine"] += g * m
            mass[row(n)]["test" if p.stage == "T" else "bench"] += g * (c - m)
        t = plate_figures(p, man, sl)[1]
        time[p.stage][0] = None if t is None or time[p.stage][0] is None else time[p.stage][0] + t
        time[p.stage][1] += 1
    return mass, time


def spools_text(mass, by_id, ref):
    """What the first shell's weight says about the black spools. That the list has enough by the slicer's grams, problems() checks."""
    room = by_id[BLACK]["qty"] * 1000 / ((mass[BLACK]["machine"] + mass[BLACK]["bench"]) * float(bom.PRINT_WASTE))
    return (f"**Weigh plate W1.** The slicer says {grams(*ref[::2])} g. The black spools on the list reach while yours is at most {int(ref[0] * room):,} g; "
            "if it is heavier, order one more before you go on.")


def render():
    man, sl = manifest(), sliced()
    _, where = supports()
    by_id = {r["id"]: r for r in bom.rows()}
    mass, time = totals(man, sl)
    waits = {n for ns, _, _ in WAITS for n in ns}
    p_of = {f: i for i, (_, fs, _) in P_NUMBERS.items() for f in fs}
    stale = [n for n in printed() if figures(n, man, sl)[2]]
    tag = (f"`[derived: {sl.get('slicer', '?')}, presets \"{sl.get('process', '?')}\" and \"{sl.get('filament', {}).get('PLA', '?')}\" or "
           f"\"{sl.get('filament', {}).get('PETG', '?')}\", run by cad/print_slice.py; nothing has been printed]`")
    o = ["# Print plan", "",
         "Generated by `python3 cad/print_set.py --write` (T-0473). Do not edit: the `cad` workflow fails when this page differs from what the parts give.", "",
         "Every printed piece of the machine and of its bench tests: which file, which filament, how it lies, and in what order.", "",
         "## Where the files are", "",
         "On GitHub: **Actions** → **cad** → the newest green run on `main` → **Artifacts** → `print-set` (you must be signed in; GitHub keeps it 90 days). "
         "It holds this page and one `.3mf` for each piece, in a folder for each filament: `black-pla`, `grey-pla`, `black-petg`, `clear-petg`, and B-003's and B-005's "
         "test pieces in `bench-coupons`. Or build them: `python3 cad/build.py`, then `python3 cad/print_set.py --pack cad/out my-print-set`.", "",
         "**Take every piece of the machine from one print set.** The pieces are drawn to fit each other as they are in that set. The column *Shape* is a "
         "fingerprint of the piece's form. A piece you printed from an older set still serves only if its *Shape* in that set's own copy of this page is the "
         "same as here. That is the whole rule: no dates to compare.", "",
         "## Settings", "",
         f"- Printer: Bambu Lab A1, 0.4 mm nozzle. Process: **{sl.get('process', '0.20mm Standard @BBL A1').split(' @')[0]}**, unchanged but for what follows.",
         f"- Filament preset: **Generic PLA**; for the PETG pieces **Generic PETG**.",
         f"- Plate: {sl.get('plate', 'Textured PEI Plate')}, which is what the figures below were sliced for.",
         "- **Brim: none** (*Others* → *Brim type* → *No-brim*). The bases and lids are 247 mm deep: with a 5 mm brim all round they would not fit the 256 mm plate. "
         "Only `beam_root` gets one: *Outer brim only*.",
         "- Print every piece **the way its file opens**. Slide pieces about on the plate, never turn them onto another face.",
         "- **Supports: off**, except for the pieces under \"Supports\".", "",
         "## The plates, in order", "",
         f"Grams and times: {tag}. Each plate with more than one print was arranged by the slicer without turning anything, and fits. "
         "They leave out the supports. A figure with ~ is not a slicer's own: the piece's figure scaled by volume, or a sum over its pieces."
         + (f" At the moment that holds for {', '.join(f'`{n}`' for n in stale)}." if stale else ""), "",
         "**⏳** marks a piece that must not be printed for the machine yet: see \"What waits\".", ""]
    for s, (title, text) in STAGES.items():
        t, n = time[s]
        o += [f"### {title}", "", text, "", f"{n} plates, {hm(t)} in all.", "",
              "| Plate | Pieces | Filament | g | Time | Note |", "| --- | --- | --- | --- | --- | --- |"]
        for p in PLATES:
            if p.stage != s:
                continue
            g, m, how = plate_figures(p, man, sl)
            names = ", ".join(f"{c} × `{x}`{' ⏳' if x in waits and p.stage != 'T' else ''}" for x, c in p.pieces.items())
            r = row(next(iter(p.pieces)))
            note = [p.why] if p.why else []
            if set(p.pieces) & set(where):
                note.append("supports: " + ", ".join(f"`{x}`" for x in p.pieces if x in where))
            o.append(f"| {p.id} | {names} | {'your own PLA' if s == 'T' else f'{SPOOL[r]}, {r}'} | {grams(g, how)} | {how if m is not None else ''}{hm(m)} | {'; '.join(note)} |")
        o.append("")
    o += ["B-002 also wants one bay of `bin_shell_io` (steps 23 to 25, 31 and 32): cut it off with the slicer's cut tool, or print W6 early and use the whole bin. "
          "The plates above do not count a cut piece. B-002's own rig parts that are not drawn yet are in the last table.", "",
          "## What waits", "", "| Piece | Not before | Why |", "| --- | --- | --- |"]
    o += [f"| {', '.join(f'`{n}`' for n in ns)} | {until[0].upper() + until[1:]} | {why} |" for ns, until, why in WAITS]
    o += ["", "The bases, the frames and the struts are drawn again before the one order is placed, so with a print set made after the order only the bench readings are left to wait for.", "",
          "## Supports", "",
          "In Bambu Studio tick *Enable support*, set *Type* to **tree(manual)**, paint only the faces named here as **enforcer**, slice, and look at the preview: "
          "support there and nowhere else. The exact places are in `lanes/qa/supports.md`, which this table is read from.", "",
          "| Piece | Support this |", "| --- | --- |"]
    o += [f"| `{n}` | {where[n]} |" for n in sorted(where) if n in printed()]
    o += ["", "Every other piece prints bare. Never support the thin springy leaf at a base's right-hand end: support would weld it to the piece.", "",
          "## Every piece", "",
          "| File | P- number | In the machine | Printed in all | Filament | g each | Time alone | Size, mm | Plates | Shape |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    want = needed()
    for n in printed():
        g, m, how = figures(n, man, sl)
        on = [p.id for p in PLATES if n in p.pieces]
        o.append(f"| `{n}`{' ⏳' if n in waits else ''} | {p_of.get(n, '—')} | {want.get(n, 0) or '—'} | {sum(p.pieces.get(n, 0) for p in PLATES)} | {row(n)} | {grams(g, how)} | "
                 f"{how if m is not None else ''}{hm(m)} | {' × '.join(f'{v:.1f}' for v in man[n]['size_mm'])} | {', '.join(on)} | `{shape(n, man)}` |")
    o.append(f"| **In all** | | **{sum(want.values())}** | **{sum(sum(p.pieces.values()) for p in PLATES)}** | | | | | {len(PLATES)} | |")
    o += ["", "A piece with no P- number goes by its file name, here and in the assembly guide.", "",
          "## How much filament", "",
          "| Spool | Machine, g | Bench only, g | Together, g | With a tenth for failed prints and purging | Spools on the parts list |",
          "| --- | --- | --- | --- | --- | --- |"]
    for r in ROWS:
        a, b = mass[r]["machine"], mass[r]["bench"]
        o.append(f"| {r}, {SPOOL[r]} | {a:,.0f} | {b:,.0f} | {a + b:,.0f} | {(a + b) * float(bom.PRINT_WASTE):,.0f} g: {bom.spools((a + b) / 1000)} of 1 kg | {by_id[r]['qty']} |")
    up = {n: v["g_auto_support"] - v["g"] for n, v in sl["pieces"].items() if v.get("g_auto_support")}
    left = [f"`{n}`" for n in sorted(where) if n in printed() and n not in up]
    no_up = f" ({', '.join(left)} {'were' if len(left) > 1 else 'was'} not sliced with supports)" if left else ""
    ref = figures("bin_shell", man, sl)
    o += ["", f"The tests before the order (T1 and T2) take about {mass[BLACK]['test']:,.0f} g more, from filament you own."
          + (f" Supports add at most {math.ceil(sum(up.values()))} g over {len(up)} of the {len(where)} pieces that need them{no_up}: that is what the slicer lays when it places them by itself, "
             "which is more than the painted faces ask for." if up else ""), "",
          spools_text(mass, by_id, ref), "",
          "## Every P- number", "",
          "Each number once. The rest of the printed pieces have none.", "",
          "| Number | What | Files | |", "| --- | --- | --- | --- |"]
    o += [f"| {i} | {what} | {', '.join(f'`{f}`' for f in fs) or '—'} | {why} |" for i, (what, fs, why) in P_NUMBERS.items()]
    return "\n".join(o) + "\n"


def pack(out, dest):
    """The print set: the plan, and each piece's .3mf in its filament's folder. Each file is checked against the plan's shape."""
    out, dest = pathlib.Path(out), pathlib.Path(dest)
    man = manifest()
    for n in printed():
        got = hashlib.sha256((out / f"{n}.stl").read_bytes()).hexdigest()
        if got != man[n]["stl_sha256"]:
            raise SystemExit(f"{n}: the built piece is not the one the plan lists")
        (dest / FOLDER[row(n)]).mkdir(parents=True, exist_ok=True)
        shutil.copy(out / f"{n}.3mf", dest / FOLDER[row(n)] / f"{n}.3mf")
    coupons = sorted((out / "coupons").glob("*.3mf"))
    (dest / "bench-coupons").mkdir(parents=True, exist_ok=True)
    for f in coupons:
        shutil.copy(f, dest / "bench-coupons" / f.name)
    (dest / PLAN.name).write_text(render())
    print(f"print set: {len(printed())} pieces, {len(coupons)} coupons and the plan in {dest}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--assembly", help="cad/out/blueprint/assembly.json")
    ap.add_argument("--pack", nargs=2, metavar=("BUILT", "DIR"))
    a = ap.parse_args()
    bad = problems(a.assembly)
    if a.write:
        PLAN.parent.mkdir(parents=True, exist_ok=True)
        PLAN.write_text(render())
    if a.check and (not PLAN.exists() or PLAN.read_text() != render()):
        bad.append(f"{PLAN.relative_to(ROOT)} is not what the parts give: run `python3 cad/print_set.py --write` and commit it")
    for b in bad:
        print("FAIL", b)
    if a.pack and not bad:
        pack(*a.pack)
    if not bad:
        print(f"ok: {len(printed())} pieces on {len(PLATES)} plates, {len(P_NUMBERS)} P- numbers once each")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
