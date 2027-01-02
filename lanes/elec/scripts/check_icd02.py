#!/usr/bin/env python3
"""Does ICD-02 state the lengths and lifts that elec's scripts compute? (T-0283)

    python3 lanes/elec/scripts/check_icd02.py              compare; exit 1 on any difference
    python3 lanes/elec/scripts/check_icd02.py --self-test  change each stated figure in memory and require a failure

`cable_runs.py` (wire lengths, from cad's seats), `pi_reach.py` (the Pi's flat cables) and `cover_sensor.py` (the lift that
opens a reed) each print figures that ICD-02 states in prose and tables. Nothing tied the two together, so a moved seat
could change a cut length and leave the document behind. Each rule below names a section, a pattern whose groups are the
stated figures, and what the scripts give now; a pattern that matches nothing, or twice, fails too, so rewording a line
means editing its rule here.

CI: `.github/workflows/elec-cables.yml`. It needs numpy but not build123d: `cable_runs.py` and `cover_sensor.py` parse
cad's source, and without build123d `pi_reach.py` uses the route figures it records, which its own `--test` holds to cad's
drawing in CI's `cad` workflow.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import base_access as BA  # noqa: E402
import cable_runs as CR  # noqa: E402
import cover_sensor as CS  # noqa: E402
import pi_reach as PR  # noqa: E402

ICD = ROOT / "docs" / "interfaces" / "ICD-02-electrical.md"
NUM = r"([\d,]+(?:\.\d+)?)"

# A figure ICD-02 is known to have wrong, and the task that corrects it. The check prints it and passes; once the figure
# is right it FAILS until the name is taken out of here, so an exemption cannot outlive its reason.
PENDING = {}

def section(text, name):
    """The text of `### <name>. ...` up to the next heading of its level or above."""
    m = re.search(rf"^### {re.escape(name)}\. .*?(?=^##+ |\Z)", text, re.M | re.S)
    if not m:
        raise SystemExit(f"check_icd02: ICD-02 has no section {name}")
    return m.start(), m.group(0)


def head_rules():
    """The rules that read the way from the cable post to the cup (T-0587), by themselves, so that `self_test_head()` can ask them again."""
    H, pair = CR.head(), CR.head_pair(1.3)
    edge = min((abs(p[0] - H.S.FLAT_W / 2), p[1]) for p in H.loop(H.R.HEAD_Y[1]) if p[1] > H.CROSS_Y)[1]
    return [
        ("beam loop, section 4", "4", rf"^\| Beam loop, R {NUM} .*over the flat's right edge at y {NUM}, across at y {NUM} between its two screws to X −{NUM}, .*"
         rf"\| {NUM} mm of tube from the post to the fitting's mouth, {NUM} mm more to its stop; the pair {NUM} mm from the post to the switch's lugs",
         (H.LEG_X, edge, H.CROSS_Y, H.LEG_X, CR.head_way(), H.kq2.TUBE_IN, sum(mm for _, mm in pair)), 1),
        ("air tube, section 4", "4", rf"^\| Vacuum tube, tee to cup .*\| {NUM} mm at ×1\.3, {NUM} mm to cut", CR.tube_cut(), 0),
        ("cup switch, section 4", "4", rf"^\| Cup switch [^|]*\|[^|]*\| {NUM} mm \| \**{NUM} mm", CR.cut_lengths()["cup switch"], 0)]


def lights_rules():
    """W08's way and cut, and what the 18 AWG adds up to (T-0602)."""
    w08, wire = CR.lights_pair(), {c: sum(mm for _, mm in runs) for c, runs in CR.power_wire().items()}
    return [
        ("W08, section 8", "8", rf"^\| `W08 FAN1` .*then 18 AWG, \*\*{NUM} mm cut\*\*", (w08["cut"],), 0),
        ("W08's way, section 7", "7", rf"The way is {NUM} mm along the drawn line, {NUM} mm counted square\. The pigtail reaches {NUM} mm of it; {NUM} mm more",
         (w08["line"], w08["way"], CR.PIGTAIL, w08["lift"]), 0),
        ("W08, section 7", "7", rf"That makes {NUM} mm of 18 AWG at ×1\.3, \*\*{NUM} mm cut\*\*", (w08["at13"], w08["cut"]), 0),
        ("18 AWG in all, section 7", "7", rf"{NUM} mm of red and {NUM} mm of black at most: .*, {NUM} mm for `W06`.*and {NUM} mm of red for the fuse",
         (wire["red"], wire["black"], CR.pump_piece(), CR.FUSE_PIECE), 0)]


def rules():
    """[(name, section, pattern, (expected, ...), decimals)]"""
    cut = CR.cut_lengths()
    out = []

    def add(name, sec, pattern, *want, dp=0):
        out.append((name, sec, pattern, want, dp))

    # Section 4, "Wire lengths, board to part": the figure at x1.3 and the length to buy or cut
    for row, wire in (("Track motor X ", "track motor X"), ("Lift motor Z ", "lift motor Z"),
                      ("Wall-end switch", "wall-end switch"), ("Reach motor Y ", "reach motor Y"),
                      ("Y home switch ", "Y home switch"), ("Z home switch ", "Z home switch")):
        add(f"{wire}, section 4", "4", rf"^\| {row}[^|]*\|[^|]*\| {NUM} mm \| \**{NUM} mm", *cut[wire])
    # Section 4, the two chains' rows: ends, lanes, radius and length as cad draws them (T-0422)
    add("track loop, section 4", "4", rf"^\| Track loop, .*fixed end at x {NUM}, y {NUM}\b.*moving end at X \+{NUM} from the mast, y {NUM}\b"
        rf".*\| {NUM} mm of 10 × 10 mm chain, R {NUM} as drawn", *CR.TRACK_FIXED[:2], *CR.TRACK_MOVING[:2], CR.TRACK_CHAIN, CR.TRACK_R, dp=1)
    add("mast loop, section 4", "4", rf"^\| Mast loop, .*fixed end at X \+{NUM}, y {NUM}, z {NUM}\b.*moving end at X \+{NUM}, b − {NUM}\b"
        rf".*\| {NUM} mm of 7 × 7 mm chain, R {NUM};", *CR.MAST_FIXED, CR.MAST_MOVING[0], -CR.MAST_MOVING[2], CR.MAST_CHAIN, CR.MAST_R, dp=1)
    out += head_rules()
    add("X home switch's lugs, section 2", "2", rf"^\| X home switch .*its lugs at \(X −{NUM}, Y {NUM}, Z {NUM}\)",
        -CR.X_HOME[0], CR.X_HOME[1], CR.X_HOME[2], dp=2)
    for label, wire in (("W03 XM", "track motor X"), ("W04 ZAM", "lift motor Z"), ("W05 YM", "reach motor Y")):
        add(f"{label} needs, section 4", "4", rf"^\| `{label}` \|[^|]*\| {NUM} mm", cut[wire][1])
        add(f"{label} needs, section 8", "8", rf"^\| `{label}` \|[^|]*\|[^|]*\|[^|]*\| {NUM} (?:mm )?of", cut[wire][1])
    # Section 7, what is reached and seen with the machine closed (T-0300)
    t, b = BA.from_tower(), BA.from_behind()
    add("microSD card, section 7", "7", rf"^\| Pi's microSD card .*: {NUM} mm down from .* then {NUM} mm to the right .* stands {NUM} mm over the card",
        BA.LID - BA.PI_UNDER, t["the microSD card"], BA.card_window()[1])
    add("the Pi's pins, section 7", "7", rf"^\| Plugs on the Pi's pins.*pin 15 is {NUM} mm past the wall, pin 25 {NUM} mm.*cable window, {NUM} mm",
        t["header pin 15"], t["header pin 25"], t["the power plug"])
    add("the sensor's plug, section 7", "7", rf"^\| The sensor's own plug.*plug is {NUM} mm past the wall", t["the sensor's own plug"])
    add("USB at the Pi, section 7", "7", rf"^\| USB cable, Pi end .*: {NUM} mm past the tower's wall", t["the Pi's USB sockets"])
    add("USB at the board, section 7", "7", rf"^\| USB cable, board end.*begins {NUM} mm in front of", b["the control board"])
    add("the board's lights, section 7", "7", rf"^\| The board's two red lights .*passes {NUM} mm over the board's face", BA.seen_from_behind(BA.B["BOARD_AT"][1]) - BA.BOARD_FACE, dp=1)
    add("the Pi's lights, section 7", "7", rf"^\| The Pi's red and green lights.*ends {NUM} mm short.*held {NUM} mm or more down",
        BA.PI_FACE - BA.tower_slope(BA.LID, BA.WALL - BA.B["TOWER"]), BA.LID - BA.camera_height(BA.MID))
    x_home, w01 = cut["X home pair (W10)"], cut["24 V pair (W01)"]
    add("X home pair, section 4", "4", rf"to the board: {NUM} mm at ×1\.3, \*\*cut {NUM} mm\*\*", *x_home)
    # Section 7, "The two fixed runs on the floor"; section 8, the wiring table
    add("W01, section 7", "7", rf"^\| `W01` [^|]*\|[^|]*\| {NUM} mm \| \*\*{NUM} mm", *w01)
    add("W10, section 7", "7", rf"^\| `W10` [^|]*\|[^|]*\| {NUM} mm \| \*\*{NUM} mm", *x_home)
    add("W01, section 8", "8", rf"^\| `W01 24V` .*\*\*{NUM} m cut\*\*", w01[1] / 1000, dp=2)
    out += lights_rules()
    for label, mm in (("W10 XSTOP", x_home[1]), ("W11 YSTOP", cut["Y home switch"][1]), ("W12 ZSTOP", cut["Z home switch"][1]),
                      ("W13 PROBE-CUP", cut["cup switch"][1]), ("W14 PROBE-END", cut["wall-end switch"][1])):
        add(f"{label}, section 8", "8", rf"^\| `{label}` \|[^|]*\|[^|]*\|[^|]*\| {NUM} mm", mm)
    # The cover loop: section 6's totals and W15's two wires
    rows, total = CR.cover_loop_summary(3)
    w15 = [mm for n, mm in rows if " W15 " in n]
    harness_rows = [(n, mm) for n, mm in rows if n.startswith("col0")]
    harness = [mm for _, mm in harness_rows]
    add("W15, section 8", "8", rf"^\| `W15 TH0-COVER` .*\(28 AWG, {NUM} and {NUM} mm cut\) \| {NUM} mm in two wires", *w15, sum(w15))
    add("cover loop's wire, section 6", "6", rf"\*\*{NUM} wires, {NUM} m for three columns; {NUM} m \(six wires\) per add-on; "
        rf"{NUM} m at four columns\*\*", len(rows), total / 1000, sum(harness) / 1000, CR.cover_loop_summary(4)[1] / 1000, dp=2)
    add("BL and BR, section 6", "6", rf"\*\*BL \(left contact to the plug's lead\) {NUM} mm, BR \(right contact to it\) {NUM} mm\*\*",
        *(mm for n, mm in harness_rows if CR.in_groove(n)))
    ways = CR.laid_ways()                                     # T-0581: BL and Return round the deck wall's posts in two of the bases
    bl, br, back = (ways[n] for n in ("base: left contact to plug", "base: plug to right contact", "return: right contact to left contact"))
    add("Return, section 6", "6", rf"\*\*Return \(right contact to left\) {NUM} mm\*\*", next(mm for n, mm in harness_rows if " return: " in n))
    add("BL and BR's way, section 6", "6", rf"BL has {NUM} mm left to go in the plain base, {NUM} in the board's and {NUM} in the Pi's, and BR {NUM} mm",
        bl["plain"], bl["board"], bl["pi"], br["plain"])
    add("Return's way, section 6", "6", rf"Return has {NUM} mm in the plain base and {NUM} in the Pi's", back["plain"], back["pi"])
    add("the posts' square corners, section 6", "6", rf"pressed into every corner of the posts it needs {NUM} mm more in the Pi base and {NUM} in the board's",
        *(CR.slants(CR.deck_wall_way(b)) for b in ("pi", "board")))
    add("the lead's joints, section 6", "6", rf"joints fall {NUM} mm in front of a groove", CR.lead_joint(), dp=1)
    tray = list(CR.tray_cuts().values())                      # T-0400: Pi to tower, then A, B, C
    add("W21, section 8", "8", rf"^\| `W21 TRAY-A` .*\*\*{NUM} mm\*\*, to the lift tower; .*\*\*{NUM} mm\*\* \(section 7", tray[0], tray[1])
    for label, mm in (("W22 TRAY-B", tray[2]), ("W23 TRAY-C", tray[3])):
        add(f"{label}, section 8", "8", rf"^\| `{label}` .*same; {NUM} mm, then \*\*{NUM} mm\*\*", tray[0], mm)
    # The plug at the post's foot (T-0362): how many, how its cable is cut, the pocket it needs
    add("plugs, section 6", "6", rf"\*\*One plug a bin column: {NUM} in the MVP, {NUM} at four columns\.\*\*", CR.ncols_plugs(3), CR.ncols_plugs(4))
    add("plug's cable, section 6", "6", rf"Cut the {NUM} mm cable {NUM} mm from the socket: {NUM} mm stay on the plug",
        CR.PLUG_CABLE, CR.POST_TAIL, CR.BASE_TAIL)
    add("plug's pocket, section 6", "6", rf"\*\*{NUM} mm wide × {NUM} mm deep × {NUM} mm tall\*\*", *CR.PLUG_ROOM)
    # The Pi's flat cables: the lengths bought, the route allowed, and what the camera's route uses
    add("camera cable and limit, section 5", "5", rf"^\| Pi CSI to camera [^|]*\|[^|]*?{NUM} mm[^|]*\| at most {NUM} mm",
        PR.CSI_CABLE, PR.CSI_LIMIT)
    add("screen cable, section 5", "5", r"^\| Pi DSI to the screen [^|]*\|[^|]*\| at most " + NUM + " mm", 457)                    # the length pi_reach.test() asserts reaches from the drawn Pi
    add("camera limit, section 3", "3", rf"\*\*Route at most {NUM} mm\*\*", PR.CSI_LIMIT)
    used = PR.camera_report(out=lambda *_: None)
    used = (min(used.values()), max(used.values()))
    add("camera cable used, section 3", "3", rf"As routed today {NUM} to {NUM} mm", *used)
    add("camera cable used, section 7", "7", rf"CSI socket: {NUM} to {NUM} mm of the", *used)
    add("camera cable used, W17", "8", rf"route at most {NUM} mm, {NUM} to {NUM} mm as routed", PR.CSI_LIMIT, *used)
    # The screen's power lead (T-0618)
    lead = CR.screen_lead()
    add("screen lead, W19", "8", rf"Way {NUM} mm as drawn, {NUM} mm with `J1` at the far edge; a cable of {NUM} mm or more goes without them, "
        rf"one under {NUM} mm takes a second pair", lead["way"], lead["need"], lead["need"], lead["one"])
    add("screen lead's loss, W19", "8", rf"at most {NUM} mm of cable and jumpers, {NUM} V lost there and back", lead["longest"], lead["drop"], dp=2)
    # The lift that opens a reed
    lift = CS.lift_summary()
    add("stated lift, section 6", "6", rf"\*\*A cover lifted {NUM} mm opens its reed\*\*", lift["stated"])
    add("stated lift, bench row", "6", rf"of any cover lifting \*\*{NUM} mm\*\*", lift["stated"])
    add("pull-in range, section 6", "6", rf"every pull-in from {NUM} to {NUM} A of potential difference", lift["pull_min"], lift["pull_max"])
    add("worst lift, section 6", "6", rf"worst {NUM} mm \(back cover, weakest reed\)", lift["worst"], dp=1)
    add("closing lift, section 6", "6", rf"closes again {NUM} to {NUM} mm up", *lift["closes"], dp=1)
    add("direct reading, section 6", "6", rf"opens at {NUM} to {NUM} mm for a 10 A reed and {NUM} to {NUM} mm for a 15 A one",
        *lift["direct10"], *lift["direct15"], dp=1)
    add("10 mm needs, section 6", "6", rf"a pull-in of at least {NUM} A", lift["need10"], dp=1)
    return out


def agree(said, want, dp):
    """`said` is `want` to the digits it was written with (a whole number of mm or A may be rounded; `dp` places at most)."""
    places = len(said.split(".")[1]) if "." in said else 0
    return places <= max(dp, 1) and abs(float(said.replace(",", "")) - want) <= 0.5 * 10 ** -places + 1e-6


def compare(text, todo):
    """(problems, pending): one line per rule ICD-02 breaks."""
    problems, pending = [], []
    for name, sec, pattern, want, dp in todo:
        found = list(re.finditer(pattern, section(text, sec)[1], re.M))
        if len(found) != 1:
            problems.append(f"{name}: the line this rule reads was found {len(found)} times (once expected)")
            continue
        said = found[0].groups()
        ok = all(agree(s, w, dp) for s, w in zip(said, want))
        line = f"{name}: ICD-02 says {' / '.join(said)}, the scripts give {' / '.join(f'{w:.2f}'.rstrip('0').rstrip('.') for w in want)}"
        if name in PENDING:
            (problems if ok else pending).append(
                f"{name}: ICD-02 is right now; take it out of PENDING" if ok else f"{line} (left to {PENDING[name]})")
        elif not ok:
            problems.append(line)
    return problems, pending


def self_test(text, todo):
    """Change every stated figure, one at a time, and require the check to name its rule. Returns how many were tried."""
    tried = 0
    for name, sec, pattern, want, dp in todo:
        if name in PENDING:
            continue
        at, body = section(text, sec)
        m = re.search(pattern, body, re.M)
        for g in range(1, m.re.groups + 1):
            said = m.group(g)
            places = len(said.split(".")[1]) if "." in said else 0
            wrong = f"{float(said.replace(',', '')) + 2 * 10 ** -places:.{places}f}"   # two of its last digit
            broken = text[:at + m.start(g)] + wrong + text[at + m.end(g):]
            got = compare(broken, [(name, sec, pattern, want, dp)])[0]
            if not got:
                raise SystemExit(f"check_icd02 --self-test: {name}: {said} changed to {wrong} went unnoticed")
            tried += 1
    return tried


def self_test_channels(text):
    """Shrink every channel ICD-02 states by 0.1 mm, change its wire count, then give each route a wire more than cad's width
    takes: each must be named. Returns how many were tried."""
    tried = 0
    for name, (n, wide, deep) in CR.stated_channels(text).items():
        row = f"| **{name}** | {n} | {wide} × {deep} mm |"
        assert text.count(row) == 1, row
        for wrong in (f"| **{name}** | {n} | {CR.width_for(n) - 0.1:.1f} × {deep} mm |", f"| **{name}** | {n + 1} | {wide} × {deep} mm |",
                      f"| **{name}** | {n} | {wide} × {deep - 0.5:.1f} mm |"):
            if not any(p.startswith(name + ":") for p in CR.channel_problems(text.replace(row, wrong))):
                raise SystemExit(f"check_icd02 --self-test: {row} changed to {wrong} went unnoticed")
            tried += 1
        need = CR.channels()
        more = 4                               # wires: more than any width drawn or stated takes
        need[name] = (more, CR.width_for(more), need[name][2])
        if not any(p.startswith(f"{name}: {more} wires need") for p in CR.channel_problems(text, need)):
            raise SystemExit(f"check_icd02 --self-test: {more} wires in {name} went unnoticed")
        tried += 1
    return tried


def self_test_way():
    """Move one face of each part the cables pass (k: which of x0, y0, z0, x1, y1, z1) a few mm into their way and require the check
    to name that part. Returns how many were tried."""
    tried = 0
    for name, k, mm in (("loop arm, post", 3, 3.0), ("track motor", 0, -3.0), ("track rail", 5, 5.0), ("reach motor", 2, -11.0),
                        ("wall-end web, tab", 4, 4.0), ("wall-end web, post", 4, 3.0)):
        boxes = CR.cart_boxes()
        boxes[name][k] += mm
        if not any(p.endswith("cad's " + name) for p in CR.way_problems(boxes=boxes)):
            raise SystemExit(f"check_icd02 --self-test: {name} moved {mm:+} mm into the cables' way went unnoticed")
        tried += 1
    # on the lift (T-0443): the way as it was drawn until then, up behind the reach motor mount, and one through each other kind of thing
    x, y, z = CR.MAST_MOVING
    for name, way in (("top guide rail", [(x, 229.5, -42.0), (x, 229.5, 13.0)]), ("mast chain", [(x + 17.5, y, -42.0), (x + 17.5, y, 0.0)]),
                      ("track motor", [(x, y, -58.0), (x, 226.0, -58.0)]), ("bins", [(80.0, 190.0, -10.0), (80.0, 199.0, -10.0)]),
                      ("reach motor mount", [(50.0, 200.0, -8.0), (60.0, 200.0, -8.0)])):
        if not any(p.endswith(("cad's " + name)) for p in CR.lift_way_problems({"wrong": way})):
            raise SystemExit(f"check_icd02 --self-test: a way on the lift through the {name} went unnoticed")
        tried += 1
    return tried


def self_test_head(text):
    """Leave out each stretch from the cable post to the cup, one at a time and then all of them (as until T-0587), and require the air tube's row, or the
    cup switch's, to be named. Returns how many were tried."""
    tried = 0
    for name, rule in (("head_tube", "air tube, section 4"), ("head_pair", "cup switch, section 4")):
        whole = getattr(CR, name)
        for k in (*range(len(whole(*(1.3,) * (name == "head_pair")))), None):
            setattr(CR, name, lambda *f, k=k, whole=whole: [(n, 0.0 if k in (i, None) else mm) for i, (n, mm) in enumerate(whole(*f))])
            try:
                named = compare(text, head_rules())[0]
            finally:
                setattr(CR, name, whole)
            if not any(p.startswith(rule) for p in named):
                raise SystemExit(f"check_icd02 --self-test: {name}() without stretch {'any' if k is None else k + 1} went unnoticed")
            tried += 1
    return tried


def self_test_lights(text):
    """Make W08's drawn way longer than its cut covers, lift the regulator higher, and order less 18 AWG than is cut: each must be named. Returns how
    many were tried."""
    tried, way, lift = 0, CR.lights_way(), CR.lights_lift()
    longer = [*way[:-1], (way[-1][0] - 60.0, *way[-1][1:]), way[-1]]                  # 60 mm out past the terminals and back
    for name, wrong in (("lights_way", longer), ("lights_lift", lift + 50.0)):
        whole = getattr(CR, name)
        setattr(CR, name, lambda wrong=wrong: wrong)
        try:
            named = compare(text, lights_rules())[0]
        finally:
            setattr(CR, name, whole)
        if not any(p.startswith("W08, section 8") for p in named):
            raise SystemExit(f"check_icd02 --self-test: {name}() changed past what W08's cut covers went unnoticed")
        tried += 1
    for c in CR.ROLL:
        for short in ((0, 3000.0), (2, 2000.0)):
            if not any(f"18 AWG {c}:" in p for p in CR.power_wire_problems({**CR.power_wire_bought(), c: short})):
                raise SystemExit(f"check_icd02 --self-test: {short[0]} roll(s) of {short[1]:.0f} mm of {c} 18 AWG went unnoticed")
            tried += 1
    return tried


def main(argv):
    text = ICD.read_text()
    todo = rules()
    problems, pending = compare(text, todo)
    for p in pending:
        print("pending: " + p)
    problems += CR.channel_problems(text)      # section 6's channel table against the routes and cad's widths (T-0289)
    problems += CR.power_wire_problems()       # the 18 AWG on the order covers every run cut from it (T-0602)
    problems += CR.way_problems()              # the cables' way on the cart is clear of what cad draws (T-0422)
    problems += CR.home_wire_problems() + CR.lift_way_problems()   # and on the lift, at every height (T-0443)
    problems += CR.head_problems()             # and it ends on the tube as cad lays it on the beam's flat (T-0587)
    problems += CR.plug_problems()             # a plug left apart, or half in, must read as an open loop (T-0362)
    problems += [f"section 7, the closed machine: no longer true that {name}" for name, ok in BA.verdicts() if not ok]   # T-0300
    if problems:
        print("ICD-02 and elec's scripts differ:\n  " + "\n  ".join(problems))
        return 1
    print(f"check_icd02: {len(todo) - len(pending)} statements of ICD-02 agree with cable_runs.py, pi_reach.py, cover_sensor.py and base_access.py; "
          f"{len(CR.stated_channels(text))} channels take their wires")
    if "--self-test" in argv:
        print(f"check_icd02 --self-test: {self_test(text, todo)} figures changed one at a time, every one caught")
        print(f"check_icd02 --self-test: {self_test_channels(text)} changes to the cover loop's channels, every one caught")
        print(f"check_icd02 --self-test: {self_test_way()} parts put in the cables' way on the cart, every one caught")
        print(f"check_icd02 --self-test: {self_test_head(text)} times a stretch between the cable post and the cup left out, every one caught")
        print(f"check_icd02 --self-test: {self_test_lights(text)} changes to W08's way and to the 18 AWG on the order, every one caught")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
