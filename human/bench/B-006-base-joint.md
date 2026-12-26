# B-006: Base joint — do two printed bases join tight, and does the rack run on across the seam?

Requested by: T-0230 · Status: requested

Stages: Part A (chapters 1 and 2) can run now and waits only on the two prints; Part B (chapter 3) waits on O-003, the
one order (T-0191 and T-0254 have drawn the cap base, so steps 3.6 to 3.9 wait on nothing else); Part C (chapter 4) waits on the
first build. None has run.

**Part A needs nothing bought: it is runnable now.** Two prints of the machine's own bin bases, the board base and
the plain base (columns 1 and 2 of the wall, joined as the machine joins them, so nothing is wasted if they pass, but
only while `cad` has not redrawn either base: step 1.1 records which `cad` run the files came from, and if
`cad/manifest.lock.json` lists a different `stl_sha256` for either piece by the time the machine is printed, that base
is reprinted), calipers, a 2 mm hex key, a sheet of paper, a strap or belt, a book or wood block at least 15 mm thick, and a short
length of the filament you print with. (No calipers? Part A waits for S-034, already the calipers line of
O-003.) About 2 hours of hands-on time after the prints. **Part B** uses parts
already on the one order (O-003), a third print (the end cap base) and a hacksaw for one rail cut; nothing more is
bought. **Part C** is a short list for the first build, when the cart,
board and firmware exist.

## Why

The wall grows by columns (ADR-0027): every column stands on its own printed base, and the bases are joined end to
end by two tapered pins and a printed snap latch released with a 2 mm hex key through a hole in the front (finding
T-0187). The track's rack is printed on the floor of each base (69 teeth of module 1 in 216 mm; finding T-0167), so
the cart's pinion crosses a printed seam at every joint. Six findings left questions about that joint that only a
print can answer, and two of them decide whether a four-column wall can calibrate at all.

**The two figures the calibration depends on** (finding T-0177, swept apart for this request by
`lanes/qa/joint_split_sweep.py`). A joint's error has two halves, and they do very different things:

| Half | What it is | What it does to the pockets | Four-column wall: calibration starts to stop at | Pass mark here |
| --- | --- | --- | --- | --- |
| **Base gap** `g` | The next base sits further along, *with* its rack | Nothing adds up: pockets move with the teeth the pinion is on. Only the pockets placed from the next rack (each column's third pocket column) see one gap | **0.35 mm** a joint on built walls (2 of 24 stop, against 1 of 24 with no joint error); never on a wall as drawn: the wall count refuses first, at about 2.4 mm a joint | **TH-J2c: ≤ 0.30 mm** |
| **Tooth spacing** `s` | The next base's teeth are off *relative to that base* | Adds up along the wall: the last pocket of four columns sits behind four of them | **0.12 mm** a joint on built walls (2 of 24 stop); **0.75 mm** on a wall as drawn | **TH-J2d: within ±0.10 mm** |

All `[computed from assumed]`: the twin's walls built at the assumed print errors, touch noise 0.030 mm, 24 seeds,
every joint off the same way, `SET_POCKET_OFFSET`'s ±3.0 mm limit (`python3 lanes/qa/joint_split_sweep.py`; the
tooth-spacing column reproduces `test_calibration.py`'s `JOINT_STOPS`, 18 of 24 at ±0.45 mm). ADR-0027 allows
0.45 mm a joint for the two together `[assumed]`. At that figure a joint that is all tooth spacing stops calibration
on 18 of 24 four-column walls; one that is all base gap, on 3 to 6. So the two are read apart, from the same teeth,
with the calipers: once with the bases latched and once with them strapped tight.

What else this request answers, and who asked:

| Question | Asked by | Where |
| --- | --- | --- |
| Do the pins seat, does the latch click home, hold, and let go with the hex key, 20 times? Does the catch hold the faces together, or should it be drawn 0.2 mm short to pull them tight (C-588)? | T-0187 | Steps 2.3 to 2.11, TH-J2a, b, c |
| Does the 10.5 mm leaf under the rail print as a free spring, and does it come back? | T-0187 | Steps 1.2, 1.3, TH-J2g |
| The step at the seam; the printed rack's roots (0.66 mm gap, under two nozzle widths) and tips (0.84 mm) | T-0155, T-0167 | Steps 1.4, 2.7, 3.5, TH-J2e, f |
| Does an Adafruit 5467 half stay in its seat dry, and what are its flange and nose? Joint loop under 100 Ω over 20 mate cycles | T-0202, T-0071 | Steps 3.1 to 3.3, TH-J2j |
| The rail step over the seam saddle, and does the leaf push the rails together? | T-0155, T-0187 | Step 3.4, TH-J2i |
| The wall-end switch's force on its lever and the striker leaf's stiffness and strength | T-0180 | Steps 3.7 to 3.9, TH-J2k |
| Does the cap's striker leaf, a 57 mm fin 1.8 mm thick (T-0254), print straight, and survive being pushed to the stop? | T-0191 | Steps 3.6, 3.9, TH-J2k |
| Backlash, track force, 1,000 passes, the stall at 0.8 A, where the striker and cap wall really are, the top rail piece going on tilted | T-0155, T-0166, T-0177, T-0223 | Part C, TH-J2h, l |
| Whether `REMAINDER_MM` 10 mm (the wall count's window) has room | T-0170 | Record: g + s against 2.39 mm a joint |

What it does not test: the bins on the bases (their fit is B-003's and the calibration's), the shelf between bins
(B-005), months of creep, or a joint made between a bin base and the tower or cap base (the same drawn joint;
first build).

## You need

| Item | ID | Printed or bought | Part | Notes |
| --- | --- | --- | --- | --- |
| Board base, one | P- not allocated (`bin_base_board`) | printed | A | The machine's own part, column 1 of the wall: 228 × 247 × 71.6 mm, 393.9 cm³ of solid model `[derived: cad/manifest.lock.json]`. It is **base A** below |
| Base, one | P- not allocated (`bin_base`) | printed | A | The machine's own part, column 2 of the wall: 228 × 247 × 71.6 mm, 390.3 cm³ of solid model `[derived: cad/manifest.lock.json]`. It is **base B** below. The joint between the two is the track rail's real seam (finding T-0187), so both become the machine's columns 1 and 2 if they pass |
| PLA filament, up to about 1 kg | — | owned | A | (395.4 + 391.7) cm³ × 1.24 g/cm³ `[assumed]` = 976 g if printed solid; walls and infill take less. Use the filament the machine will be printed in |
| Two 30 mm pieces of that filament (1.75 mm), cut side by side from one spool | — | owned | A | The **rods**: laid in two tooth gaps, the calipers measure over them. Any two identical round rods 1.5 to 2.0 mm will do `[assumed]` |
| Calipers that read 0.01 or 0.02 mm, with a depth rod | S-034 | owned, or bought | A, B, C | Already the calipers line of O-003 (C-08). Nothing new to order. Repeatability about ±0.02 mm `[assumed]` |
| Metric hex key, 2 mm | — | owned | A | In the assembly guide's tool list (`release/guide/ASSEMBLY.md`, "Tools you must own") |
| One sheet of printer paper | — | owned | A | A 0.1 mm feeler `[assumed: 80 g/m² paper]` |
| A strap, or a trouser belt, at least 1.5 m | — | owned | A | Pulls the two bases tight end to end, round the top band of their walls only (step 2.5) |
| A book or wood block, at least 15 mm thick and about 100 × 15 mm or more on its face | — | owned | A | The **pad**: stands between the strap and base B's right-hand face so the strap never touches the latch arm, pins or rail tongue that stand out of that face (up to 12 mm) |
| Kitchen scale reading to 1 g | — | owned | B, C | |
| Multimeter with a resistance range | — | owned | B | As B-002 |
| Joint contacts, Adafruit 5467, one pair | S-051 | bought (O-003) | B | One of the four pairs the machine uses |
| 2020 V-slot rail: one 216 mm add-on piece of the track rail, and the 543 mm piece or any offcut of 100 mm or more | S-023 | bought (O-003) | B | S-023 comes as two 1.5 m bars, cut by hand (BOM cut list, bar 2 = 216 + 216). Cut one 216 mm piece from bar 2 for step 3.4; the rest of the bar is the offcut. The right-hand piece in step 3.4 must be the 216 mm one: its right end has to reach base B's leaf |
| Fine-tooth hacksaw (24 or 32 teeth an inch) and a mitre box, a flat file | — | owned `[assumed]` | B | What cuts S-023 (finding T-0205 kept hand cutting and named these). Saw square in the mitre box, file the burr off; the cut end is the one that meets the other piece in step 3.4, so a crooked cut shows there as ends that do not touch |
| Pinion, KHK SS1-20A | S-044 | bought (O-003) | B, C | |
| Track motor, 17HS15-1504S1 | S-047 | bought (O-003) | B, C | In Part B only a handle for the pinion; not powered |
| Contact switch D2F-01FL-D, one | S-015 | bought (O-003) | B | One of the ten (two are spares) |
| End cap base with its striker leaf | P- not allocated (`bin_cap_base`) | printed | B | As T-0191 drew it, with its leaf re-drawn by T-0254 and its top corner cut by T-0305 (both merged; Part A's two prints did not change): 82 × 247 × 71.6 mm, 178.2 cm³ of solid model `[derived: cad/manifest.lock.json]`. Its **striker leaf** is a fin 1.8 mm thick standing 57 mm up from the floor of the trough, 8 mm wide up to 52 mm and 6.1 mm wide over that, where its front corner (the side away from the back wall) is cut away `[derived: cad/parts/bin_shell.py, LEAF_RELIEF, T-0305]`: that notch is meant. Print it from the current file. Its face 69.5 mm in from the cap's joint face and its back 7.7 mm in front of the inside of its end wall; on the end wall's inside, 21.4 mm in front of the leaf (y 199.6 to 207.6 against the leaf's 229 to 237) and 20 to 28 mm up, the 8 × 8 mm **stop face** stands 0.5 mm proud `[derived: probe of cad/parts/bin_shell.py PIECES, T-0276]` `[derived: cad/parts/bin_shell.py, STRIKER, STOP_FACE; read again off the built print file by T-0278]`. Used in steps 3.6, 3.8 and 3.9 |
| Metric hex keys, 4 mm and 5 mm, and a pencil | — | owned `[assumed]` | B | Gauges under the striker leaf in steps 3.8 (5 mm) and 3.9 (4 mm); the assembly guide's metric hex key set; the pencil pushes the leaf |
| The first build: cart on its rail, board flashed, firmware running | — | — | C | `release/guide/ASSEMBLY.md` and `SETUP.md` |

Print files: open the repository on GitHub → **Actions** → **cad** → the newest run on `main` → **Artifacts** →
`print-files`; `bin_base_board` and `bin_base` (and, for Part B, `bin_cap_base`) are in it as `.3mf` and `.stl`. Or build them: `python3 cad/build.py`
(setup in `cad/README.md`).

What needs support, from the drawing (`python3 lanes/qa/overhang_scan.py`, which lists every face of the print file
that faces down more steeply than 45 degrees above the plate) `[derived: cad/parts/bin_shell.py]`:

- **The plain base: nothing.** The only one-sided overhangs are short: on the right-hand face, the two pins (cones
  6 mm long whose undersides face down) and the latch arm (a flat underside 6 mm long and up to 4 mm wide with its barb, 30 mm up); the
  leaf (a strip 10.5 mm long sloping up 1.5 mm, over its recess: TH-J2g reads it); inside, the bosses behind the pins
  and the contact seat's frame, 4 mm each. Every other downward face is a bridge between two walls (the cable port's
  top, 60 mm, and the hole tops). That a 6 mm one-sided overhang and a 60 mm bridge print clean in PLA on the stock
  profile with no support is `[assumed]`; steps 1.1, 1.4 and 2.3 are where it shows.
- **The board base: nothing either.** T-0311 redrew it: the deck over the cable loop is now a plate of its own
  (`bin_deck_board`), printed flat and screwed on later, and the top of the notch in each side wall rises at 45 degrees.
  **Leave support off.** It reads as the plain base above, with a wall 18 mm tall across its middle and three posts in
  front of it `[derived: python3 lanes/qa/overhang_scan.py bin_base_board, 2026-12-22]`. This request does not use the deck
  plate: do not print it for Part A. **T-0412 (2026-12-24) moved the two screw holes in this base's floor** (2.6 mm across, 2.5 deep, for the
  control board's tray); nothing Part A measures changed. A board base printed before that still serves this request, and the machine too if
  the two new holes are drilled by hand. A print file fetched before T-0311 merged still has the deck, and its rear pin
  and sockets sit elsewhere: fetch both files again, from the same `cad` run, so the two bases fit each other.
- **T-0333 (2026-12-26) redrew the rail's snaps in both bases**: on each of the three saddles in the trough, two legs 1.2 mm thick now
  stand in a pocket 10 mm deep, so that they can bend. Leave the pocket free of support; clear any strings out of it. Nothing Part A
  measures changed, so a base printed before still serves this request. For the machine, print it again: its old snaps are
  likely to crack when the rail goes in `[derived: finding T-0333]`.
- **The end cap base (Part B): nothing** (every other printed piece: `lanes/qa/supports.md`). The striker leaf stands straight up and the stop face is 0.5 mm proud;
  the rest is the same short ledges and bridges as inside the plain base.

Print time: **not sliced**; no slicer runs in an agent session. Up to about 11 to 18 hours a base if printed solid
`[assumed: 391.7 and 395.4 cm³ at 6 to 10 mm³/s]`, less with the stock infill. Step 1.1 records the real figure.

Names used below. Lay the two bases side by side as they stand in the machine, fronts towards you. **Base A** is the
board base, on the left: its right-hand face carries the two pins and the latch arm, and the rail tongue with its
leaf. **Base B** is the plain base, on the right: its left-hand face has the two sockets and the latch's window, and
its front wall has the small release hole, 2.5 mm across, about halfway up (its centre 36 mm up of the base's 71.6) and 3 to 5.5 mm in from that face `[derived: probe of cad/parts/bin_shell.py PIECES, T-0276]`. Base B's right-hand face carries pins, a latch arm
and a tongue of its own, for the next column; nothing in this request joins to them, and they must not be pressed on.
The **rack** is the row of teeth on the low curb along the floor of each base's trough. Its teeth face backward,
towards the back of the base, so each tooth gap is a short upright groove in the curb's back face, 13 mm tall. The
**joint gap** is the tooth gap the seam runs through (each rack ends in half a gap, so two ends make one gap). Gaps are
counted from it: gap −5 is the fifth gap to its left, on base A; gap +5 the fifth to its right, on base B.

## Steps

## 1. Print and look (Part A, runnable now)

Parts for this chapter: 1 × P- not allocated (`bin_base_board`), 1 × P- not allocated (`bin_base`). Tools: calipers S-034.

### Step 1.1 · Print the board base and the plain base

- **Parts:** 1 × board base P- not allocated (`bin_base_board`), 1 × base P- not allocated (`bin_base`)
- **Tools:** the printer and its PLA (owned)
- **Picture:** none needed
- **Way round:** as the print file has them: do not rotate or flip; the rack's teeth print flat, as in the machine
- **Do:** In Bambu Studio, print each base alone with the stock 0.20 mm PLA profile, no brim and no supports.
- **Check:** Both bases come off whole, no corner lifted; the slopes over the notches in the board base's side walls are not curled or ragged, and the pins' and latch arm's undersides are smooth, not drooped or stringy. Record: slicer time and filament, real time, filament brand and colour, and the commit of the `cad` run the files came from (on its Actions page). Pass mark: none (record only).
- **If not:** Record what failed and where; reprint before going on. A lifted corner, or a droop under a pin or the latch arm, goes to `mech` and `cad` as a print note. If the slicer put support into the leaf's recess, the leaf is likely fused: say so in step 1.2.

### Step 1.2 · Measure the leaf on each base's seam saddle

- **Parts:** none
- **Tools:** calipers S-034
- **Picture:** none needed
- **Way round:** the leaf is the thin strip on the seam saddle at each base's right-hand end, under where the rail's front lip will lie
- **Do:** On each base, measure how far the leaf's tip stands above the saddle's top with the depth rod, three times.
- **Check:** The leaf is a free strip, not fused to its recess, and stands at least 1.0 mm above the saddle (drawn 1.5 mm). Pass mark: **TH-J2g**.
- **If not:** Record the height and photograph it. A leaf printed shut or drooped flat is a fail of TH-J2g: `cad` redraws it (finding T-0187 doubted the 10.5 mm one-sided bridge).

### Step 1.3 · Press each leaf flat ten times

- **Parts:** none
- **Tools:** calipers S-034
- **Picture:** none needed
- **Do:** Press each leaf down into its recess with a fingertip and let it spring back, ten times.
- **Check:** Measured as in step 1.2, it is back to within 0.3 mm of its first height, with no crack or white mark at its root. Pass mark: **TH-J2g**.
- **If not:** Record the new height and where it marked. A leaf that stays down cannot push the rails together (step 3.4).

### Step 1.4 · Check the rack's teeth at both ends of each base

- **Parts:** none
- **Tools:** the two rods (owned filament)
- **Picture:** none needed
- **Way round:** the rod upright, pushed forward into the groove with a fingertip from behind the rack
- **Do:** At each end of each rack, stand one rod in each of the ten gaps nearest the end.
- **Check:** The rod goes in to the bottom of every groove, stands upright, and touches both flanks; no tooth tip is missing, split or blobbed. Photograph one end close up. Pass mark: **TH-J2f** (a). The roots will print rounded (0.66 mm gap): record only.
- **If not:** Record which gaps the rod does not enter and why (a filled root, a strand). A gap that will not take the rod is a fail of TH-J2f: `cad` looks at the tooth form (C-447).

**Chapter check.** Two whole bases, each with a free leaf and a rack whose end gaps all take a rod.

## 2. The joint and the rack across it (Part A, runnable now)

Parts for this chapter: the two bases from chapter 1; two rods; a sheet of paper; a strap and the pad. Tools: calipers S-034, 2 mm hex key.

How to read **over the rods** (used in steps 2.2, 2.4, 2.6 and 2.11): stand both rods upright in the two gaps named,
each one resting on the trough floor, and pinch each forward into its groove with a fingertip from behind the rack, so
it touches both flanks. Close the calipers' outside jaws gently on the outer sides of the two rods level with the top
of the curb, the same height every time, read, take the calipers off. Three readings each time; write down all
three. The number is about 33 mm `[derived: 10 pitches of 3.1304 mm plus a rod]`; only the differences matter.

### Step 2.1 · Measure the two rods

- **Parts:** none
- **Tools:** calipers S-034; the two rods (owned filament)
- **Picture:** none needed
- **Do:** Measure each rod's diameter in two directions, at its middle.
- **Check:** The two rods agree to within 0.03 mm. Record all four readings. Pass mark: none (record only).
- **If not:** Cut two more pieces from another place on the spool.

### Step 2.2 · Measure over the rods on each base alone

- **Parts:** none
- **Tools:** calipers S-034; the two rods
- **Picture:** none needed
- **Do:** On each base, measure over the rods in two gaps ten apart, both at least ten gaps from either end of the rack.
- **Check:** Three readings each: **M_A** on base A, **M_B** on base B; each base's three within 0.03 mm. Pass mark: none (record only).
- **If not:** Re-seat the rods and read again; if they still scatter, record the scatter: it sets how small a difference this request can see.

### Step 2.3 · Push the two bases together

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Way round:** base A on the left, base B on the right, both upright on the table, fronts flush
- **Do:** Slide base B onto base A's two pins and push until the latch clicks.
- **Check:** It goes together by hand, with no tool and no tapping, and you hear or feel the click. Pass mark: **TH-J2a**, **TH-J2b**.
- **If not:** Record where it stops and how far apart the faces are. Do not force it. Pins that will not enter, or a latch that will not click, fail TH-J2a or TH-J2b: `cad` (finding T-0187).

### Step 2.4 · Measure across the joint, latched

- **Parts:** none
- **Tools:** calipers S-034; the two rods
- **Picture:** none needed
- **Do:** Hands off the bases, measure over the rods in gap −5 and gap +5.
- **Check:** Three readings: **M_L**, within 0.03 mm of each other. Pass mark: none yet (step 2.6 uses it).
- **If not:** Re-seat the rods and read again.

### Step 2.5 · Pull a strap tight round the top of both bases, end to end

- **Parts:** none
- **Tools:** a strap or belt (owned); the pad (a book or block at least 15 mm thick, owned); a sheet of paper
- **Picture:** none needed
- **Way round:** the strap runs lengthwise round the top band of the walls only, no lower than 55 mm above the table: on base B's right-hand face the latch arm, pins and rail tongue for the next column stand out up to 12 mm between 3.5 and 53 mm up: the rail tongue's underside slopes from 3.5 mm up at the face to 15.5 mm at its tip, and the pins' tops are at 47.9 (front) and 52.9 (rear, moved by T-0311) `[derived: cad/parts/bin_shell.py PIN_YZ, PIN_D0, LATCH_Z, SEAM_TONGUE; T-0276, T-0311]`. Stand the pad flat against base B's right-hand face, its bottom edge no lower than 55 mm up, so the strap bears on the pad and never on that face. Base A's left-hand face is flat (sockets only): the strap may bear on it directly
- **Do:** Pull the strap tight so it presses the two outer end faces towards each other.
- **Check:** Nothing on base B's right-hand face is touched by the strap or the pad, and the edge of the paper slid along the seam on the front, back and top enters it nowhere: the faces meet. Pass mark: **TH-J2a**.
- **If not:** Record where the paper enters. If the strap rides down, take it off and press the two outer end faces together with two flat hands above the pins instead, with a helper reading the calipers in step 2.6. Faces that will not meet fail TH-J2a: something stands proud on a face (a pin boss, a seam on the print). Photograph it for `cad`.

### Step 2.6 · Measure across the joint, strapped

- **Parts:** none
- **Tools:** calipers S-034; the two rods
- **Picture:** none needed
- **Do:** With the strap still tight, measure over the rods in gap −5 and gap +5.
- **Check:** Three readings: **M_P**. Work out **g = M_L − M_P** (the base gap) and **s = M_P − (M_A + M_B) / 2** (the tooth spacing across the joint). Pass marks: **TH-J2c: g ≤ 0.30 mm**; **TH-J2d: s within ±0.10 mm**.
- **If not:** A g over 0.30 mm says the latch leaves the faces apart: the catch is drawn 0.2 mm short to pull them tight (C-588), `cad`. An s outside ±0.10 mm says a four-column wall will not calibrate reliably as the firmware stands: `fw` stores a per-column X offset or widens `max_offset` (finding T-0177) before a fourth column is added. Neither stops a two- or three-column wall by itself: record and go on.

How to read the **step across the seam** (step 2.7). *In the floor*: rest the end of the calipers' beam on the
higher floor beside the seam, the depth rod reaching over onto the lower one, and read the rod. *In the tip line*:
the tips are lands only 0.84 mm wide, too narrow for the depth rod, so read it with paper instead. Close the calipers
and hold the straight back edge of the beam flat against base A's tooth tips, level with the top of the curb,
reaching over the seam onto at least five of base B's tips. Slide a sheet of paper (0.1 mm) and then the same sheet
folded once (0.2 mm) between the beam and base B's tips nearest the seam. Then hold the beam on base B's tips and try
base A's. Whichever side the paper enters is the side whose tips stand back; the folded sheet entering on either side
is a step of 0.20 mm or more `[assumed: 80 g/m² paper, 0.1 mm a sheet]`.

### Step 2.7 · Measure the step across the seam

- **Parts:** none
- **Tools:** calipers S-034; a sheet of paper
- **Picture:** none needed
- **Do:** With the strap tight, measure the step from base A to base B in the trough floor and the tooth-tip line, as above.
- **Check:** The floor: three readings by the depth rod (up or down). The tip line: on each side, whether the single sheet enters and whether the folded sheet enters (towards or away from the corridor). The floor's step **≤ 0.20 mm**, and the folded sheet enters on neither side of the tip line. Pass mark: **TH-J2e**.
- **If not:** Record which way the step goes. The tip line's step changes the pinion's backlash at the seam (0.20 mm of step is about 0.15 mm of backlash `[derived: 2 × 0.20 × tan 20°]`); over 0.20 mm, `mech` re-reads the mesh budget.

### Step 2.8 · Pull the bases apart without the key

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Do:** With the strap off, hold base A down with one hand and pull base B firmly away with the other.
- **Check:** The joint does not part, and the latch does not crack or whiten. Pass mark: **TH-J2b** (hold).
- **If not:** A joint that parts by hand fails TH-J2b: the barb holds too little. Record how hard you pulled (gently, firmly, as hard as you can).

### Step 2.9 · Insert the hex key into the release hole

- **Parts:** none
- **Tools:** 2 mm hex key
- **Picture:** none needed
- **Way round:** the release hole is the small hole in base B's front wall, about halfway up and 3 to 5.5 mm from the seam
- **Do:** With the 2 mm hex key pushed into the release hole, pull base B away.
- **Check:** The bases part with the key alone; nothing else is needed. Pass mark: **TH-J2b** (release).
- **If not:** Record how far the key went in and what it met. A latch the key cannot free fails TH-J2b: `cad` (finding T-0187, the release hole).

### Step 2.10 · Push together and release twenty times

- **Parts:** none
- **Tools:** 2 mm hex key
- **Picture:** none needed
- **Do:** Join the bases until the latch clicks and part them with the key, twenty times.
- **Check:** Twenty clicks and twenty releases; afterwards no white mark, crack or bent arm at the latch's root, and no loose plastic from the pins. Pass mark: **TH-J2b** (20 of 20).
- **If not:** Record the cycle at which it changed and what you saw.

### Step 2.11 · Measure across the joint, latched, after the twenty

- **Parts:** none
- **Tools:** calipers S-034; the two rods
- **Picture:** none needed
- **Do:** Join the bases a last time, hands off, and measure over the rods in gap −5 and gap +5.
- **Check:** Three readings: **M_L20**. Work out **g20 = M_L20 − M_P**: still **≤ 0.30 mm**. Pass mark: **TH-J2c** (after 20).
- **If not:** A gap that grew with use says the catch or the window wears: record both figures for `cad`.

**Chapter check.** The two bases stand latched as one, sit flat on the table without rocking (press each corner),
and every reading of chapter 2 is written down. Leave them latched; Part B starts by parting them.

## 3. With parts from the order (Part B)

Parts for this chapter: S-051, S-023, S-044, S-047, S-015; P- not allocated (`bin_cap_base`) for steps 3.6 to 3.9. Tools: calipers S-034, multimeter, kitchen scale, 2 mm, 4 mm and 5 mm hex keys, a pencil, hacksaw and mitre box.

> Part B needs only parts already on O-003, the one order, and a third print, the end cap base. It runs when they arrive.

**First, part the two bases.** Chapter 2 left them latched, but step 3.1 seats the contacts in the joint faces, which
are hidden while the bases are together. Part them with the 2 mm hex key as in step 2.9, and stand them a hand's width
apart, base A on the left.

### Step 3.1 · Seat one 5467 half in each base's contact seat

- **Parts:** 1 pair of joint contacts S-051
- **Tools:** calipers S-034
- **Picture:** none needed
- **Way round:** pins out through the face, the open back of the seat behind for the wires
- **Do:** Into the contact seat on each base's joint face, push one half of the 5467 pair, dry, with no glue.
- **Check:** Each half goes in by hand and stays when its base is tipped face down. Measure each half's flange and nose lengths and the body's width and height (T-0202, T-0187: the seat is drawn 17.4 × 7.4 mm `[assumed]`). Pass mark: **TH-J2j** (a).
- **If not:** Record the body's size and whether it was loose or would not enter: `cad` sizes the seat from the reading.

### Step 3.2 · Measure each pin's resistance through the joint

- **Parts:** none
- **Tools:** multimeter, 2 mm hex key
- **Picture:** none needed
- **Way round:** the bases joined again until the latch clicks, as in step 2.3
- **Do:** Read the resistance from each pin's back on base A to the same pin's back on base B.
- **Check:** Six readings, each **under 25 Ω**. Pass mark: **TH-J2j** (b).
- **If not:** Record which pin and its reading. Re-seat the halves once and read again before recording a fail.

### Step 3.3 · Push the bases together and part them twenty times

- **Parts:** none
- **Tools:** multimeter, 2 mm hex key
- **Picture:** none needed
- **Do:** Part the bases with the key and join them again twenty times, reading pins 1 and 6 through the joint each time.
- **Check:** All forty readings **under 25 Ω**, and neither half is pulled out of its seat when the bases part. Pass mark: **TH-J2j** (b, c).
- **If not:** Record the cycle and the reading. A half that comes out with the other base fails TH-J2j (c): `cad` adds a retainer (proposed in finding T-0187).

### Step 3.4 · Lay the two rail pieces over the seam

- **Parts:** 2 rail pieces S-023 (the 216 mm add-on piece, and the 543 mm piece or an offcut of 100 mm or more)
- **Tools:** calipers S-034
- **Picture:** none needed
- **Way round:** as the machine has them (finding T-0187): the left-hand piece on base A's saddles, its right end at the seam; the 216 mm piece on base A's seam-saddle tongue and base B's saddles, its left end over base A's leaf and its right end against base B's leaf, which stands up on base B's own seam saddle at the far right
- **Do:** Lay the two rail pieces end to end across the seam, pressing the 216 mm piece's left end down over base A's leaf.
- **Check:** Base A's leaf folds flat into its recess under the 216 mm piece, which lies on the saddle and not on the leaf; base B's leaf stands against the 216 mm piece's right end and pushes it left until the two pieces' ends touch; the step between the two rails' tops at their meeting ends, by the depth rod, is **≤ 0.20 mm**. Pass mark: **TH-J2i**; whether the ends touch: record only. Record too, for each saddle a rail lies on: did its snap click in under a hand's push, is either of its two legs cracked or white at the foot, and does the rail stay down when you pull it up with a finger?
- **If not:** Record the step and which piece sits high. A piece that rides up on base A's leaf says the leaf does not fold into its recess: `cad`. Ends that stand apart say base B's leaf, the last leaf in the line and the only one that pushes, does not push hard enough: record the gap and step 1.2's height for that leaf, for `mech`.

### Step 3.5 · Push the pinion along the rack across the joint

- **Parts:** 1 pinion S-044 on the shaft of 1 track motor S-047 (not powered)
- **Tools:** none
- **Picture:** none needed
- **Do:** Holding the motor, roll the pinion along the rack from gap −15 to gap +15 and back, ten times.
- **Check:** It meshes all the way and crosses the joint without catching, jumping a tooth or shaving plastic. Pass mark: **TH-J2f** (b).
- **If not:** Record where it caught and photograph the teeth there.

How to hold the end cap base for steps 3.8 and 3.9: stand it on the table on its **end wall** (the outer end, with
no joint in it), so its open joint side faces up. The striker leaf then lies level, 7.7 mm above the inside of the end
wall, with the face the cart's switch lever meets (the **lever-side face**, towards the joint side) on top. The lever
meets that face about 6 mm below the leaf's free end (51.05 mm up from the trough floor) `[derived from assumed: finding
T-0255; ICD-01 section 6]`; press there, and read every bend there too, not at the free end.

### Step 3.6 · Print the end cap base and look at its striker leaf

- **Parts:** 1 end cap base P- not allocated (`bin_cap_base`)
- **Tools:** the printer and its PLA (owned); calipers S-034
- **Picture:** none needed
- **Way round:** as the print file has it, floor down; the leaf prints standing straight up, a fin 1.8 mm thick and 57 mm tall, 8 mm wide up to 52 mm and 6.1 mm wide over that (its front corner is cut away; the edge towards the back wall is straight all the way up)
- **Do:** Print the end cap base alone with the stock 0.20 mm PLA profile, no supports and no brim.
- **Check:** The leaf stands free and straight. Read it from the cap's open joint side: the trough is open there down to the floor, and nothing stands between the joint face and the leaf, nor in the 4 mm between the leaf and the back wall `[derived: probe of cad/parts/bin_shell.py PIECES, T-0276]`. Lay the calipers level, the end of the beam flat on the joint-side end of the cap's back wall (3 mm wide, full height), and run the depth rod in along the leaf's back-wall edge until it just touches the leaf's lever-side face: stop when the light between them goes, and do not push, because 2 g bends the leaf about 0.1 mm at the lever's place `[derived from assumed: k 0.184 N/mm]`. Take each reading three times and keep the smallest. Read it at three heights: within 5 mm of the floor (**R_root**), 51 mm up from the floor, the lever's place (**R_lever**), and within 3 mm of the free end (**R_free**); drawn 69.5 mm at each. Then run the rod in past the leaf's edge, between it and the back wall, to the inside of the end wall: **E**, drawn 79.0 mm. Measure the leaf's thickness **t** at its free end with the jaws (drawn 1.8 mm). The gap at each height is E − R − t, drawn 7.7 mm at all three `[derived: cad/parts/bin_shell.py, STRIKER]`. Pass: the gaps at root and free end agree within 0.3 mm (the same as R_root and R_free agreeing within 0.3 mm), no layer is split or shifted along its height, and it is not fused to anything. If your calipers' beam will not sit on the back wall's end with the rod on the leaf (`[assumed]`: a common 150 mm calipers, beam about 16 mm wide with the rod at its middle, reaches), hold a steel rule flat against the joint face across the ends of the back wall and the floor and rest the beam on the rule: E and every R are then read from the same face, so the gaps come out the same. Record E, t, the three R readings, the three gaps and the print time. Pass mark: **TH-J2k** (d).
- **If not:** Record the two gaps and where it leans or split, and photograph it: `cad` (findings T-0191, T-0254) thickens or shortens the leaf, or adds a brim to it.

### Step 3.7 · Measure the wall-end switch's operating force

- **Parts:** contact switch S-015
- **Tools:** kitchen scale
- **Picture:** none needed
- **Do:** Press the switch's lever down onto the scale's pan by its body, slowly, and read the scale at the click.
- **Check:** The click comes at **25 g or less** (0.25 N, the data sheet's maximum `[verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-09]`); three readings. Pass mark: **TH-J2k** (a).
- **If not:** Record the readings; a heavier lever bends the striker leaf further before the trip (step 3.8).

### Step 3.8 · Measure the striker leaf's stiffness

- **Parts:** none
- **Tools:** kitchen scale, 5 mm hex key, a pencil, calipers S-034
- **Picture:** none needed
- **Way round:** the cap base standing on its end wall on the scale's pan, the scale zeroed with it there, the leaf level and its lever-side face up; the 5 mm hex key's long arm laid on the inside of the end wall under the lever's place, which is just below the cut corner (the key's middle 6 mm in from the leaf's free end, so the leaf meets it where it is pushed), across it. Touch the cap base only through the pencil, so the scale reads only the push
- **Do:** Press the leaf at the lever's place with the pencil's blunt end, slowly, down onto the hex key, reading the scale as it meets.
- **Check:** Three readings, in grams. The bend is step 3.6's gap at the lever's place (E − R_lever − t) less the key's size across its flats (measure it: about 5.0 mm, so a bend of about 2.7 mm). The key goes under the push, not under the free end: a leaf pushed 51.05 mm out along its 57 bends (3 × 57 − 51.05) ÷ (2 × 51.05) = 1.17 times as far at its tip as where it is pushed, so a bend read at the tip makes k about 15 % low `[derived: cantilever with a point load]`; the design's k is at the lever's place `[derived from assumed: finding T-0255]`. **k** in N/mm = grams ÷ 102 ÷ that bend. Work out **step 3.7's force ÷ k**: **≤ 1.36 mm**, the most the leaf may bend before the switch trips `[derived from assumed: finding T-0255]`. Record k against the design's 0.184 to 0.342 N/mm `[derived from assumed: python3 lanes/mech/section_check.py, T-0255]` (so the scale should read about 50 to 95 g). Pass mark: **TH-J2k** (b).
- **If not:** Record both figures: `mech` re-reads the room between the trip and the stop. A reading that jumps as the leaf meets the key: take the last steady one before it.

### Step 3.9 · Push the striker leaf to its stop twenty times

- **Parts:** none
- **Tools:** 4 mm hex key
- **Picture:** none needed
- **Way round:** the cap base on its end wall on the table, the 4 mm hex key's long arm laid on the inside of the end wall under the lever's place (its middle 6 mm in from the leaf's free end), across it, as in step 3.8
- **Do:** Press the leaf at the lever's place with a fingertip down onto the hex key, twenty times.
- **Check:** No crack, white mark or split layer at its root, and it springs back straight: step 3.6's two gaps again within 0.3 mm. The key stops the leaf about 4.0 mm off the end wall at the lever's place, 0.1 mm further than the 4.1 mm it reaches there when the cart is on its hard stop `[derived from assumed: finding T-0330]`. That clearance is read at the lever's contact height; the free end bends about 0.6 mm more, so it comes to about 3.4 mm off the wall at the stop `[derived: 3.64 mm × 0.17]`. Pass mark: **TH-J2k** (c).
- **If not:** Record the cycle and where it marked: the leaf is near its limit across the layers (at most 12.0 of 13.3 MPa at the stop; on the key about 11.5 with a leaf of the design's middle stiffness and up to 15 with the stiffest, 0.342 N/mm, against the 20 at which layers are taken to part `[derived from assumed: finding T-0330]`: so record step 3.8's k beside a crack). Do not press it further than the key: down to the end wall is about twice the bend the machine gives it.

**Chapter check.** The two bases latched with their contacts reading under 25 Ω, the rails lying flush across the
seam, and the pinion rolling over the joint; the striker leaf printed straight and whole after twenty stops.

## 4. On the first build (Part C)

Parts for this chapter: the first build, nothing more. Tools: calipers S-034, kitchen scale.

> OPEN: a script that runs 1,000 passes of the cart across the joints and reads `MEASURE_WALL` before and after → fw (proposed by T-0230)

### Step 4.1 · Measure the backlash over each base and across the joint

- **Parts:** none
- **Tools:** calipers S-034
- **Picture:** none needed
- **Way round:** over column 1's base, column 2's base and the joint between them
- **Do:** With the track motor holding, rock the cart by hand at each place, reading its play with the depth rod.
- **Check:** Three readings at each place; every one **0.20 to 0.70 mm** (drawn 0.45 `[derived from assumed: ADR-0027 Amendment 1]`). Pass mark: **TH-J2h**.
- **If not:** Record the three places' figures: `mech` re-sets the motor's axis (ICD-01 section 6).

### Step 4.2 · Measure the force to drag the cart

- **Parts:** none
- **Tools:** kitchen scale
- **Picture:** none needed
- **Do:** With the motors off, push the cart along the rail with the scale's pan held upright against it, steadily.
- **Check:** Record the reading while it moves, at three places; the design assumes about 3 N (306 g) `[assumed: finding T-0166]`. Pass mark: none (record only).
- **If not:** If your scale will not read held on its side, skip the step and say so.

### Step 4.3 · Run `MEASURE_WALL` five times

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Do:** In the console, run `MEASURE_WALL` five times and copy each line it prints.
- **Check:** Five counts that agree with the columns built; the remainder in each within ±10 mm, its spread across the five **≤ 0.5 mm**; record how far past the trip the cart stopped. Pass mark: **TH-J2l** (a).
- **If not:** Copy the error line (`wall_count` or the trip's absence) for `fw`.

### Step 4.4 · Run the cart across the joints 1,000 times

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Do:** Run the 1,000-pass script at travel speed and 1,000 mm/s², ending with one more `MEASURE_WALL`.
- **Check:** No error in the console, the last `MEASURE_WALL` within 0.5 mm of step 4.3's mean, and no white dust or shaved teeth at a joint. Pass mark: **TH-J2l** (b).
- **If not:** Copy the console's error for `fw`. `OPEN`: the 1,000-pass script → fw

### Step 4.5 · Fit a top rail piece tilted, left end first

- **Parts:** none
- **Tools:** calipers S-034
- **Picture:** none needed
- **Do:** At the second column, lower the top rail's add-on piece onto its frame left end first and tilted, until it lies level and the frame's snap has clicked into both pieces' slots. Then pull each of the two rail ends down, away from the lids, with a finger.
- **Check:** It seats with no tool, and the step at that seam, read across the two pieces' undersides (where the mast cap's roller runs) with the depth rod as in step 3.4, is **≤ 0.20 mm** `[assumed: ADR-0027, T-0252]`. Both ends stay up under the lids when pulled: the one snap on the frame's rib straddles the seam and holds both (finding T-0252). Also record the first joint frame's print shrink: its tab-to-rib length is drawn 214.6 mm, and 0.5 mm short or long (0.23 %) is what the fit allows `[assumed: finding T-0252]`. Then **carry the joint once as the guide has you carry it**: on a table edge, join two rail pieces by one frame's snap alone, lift them by both pieces, one hand on each, walk a step, and set them down again, three times. Did the joint open, or the two ends slide apart? The guide's steps "Press the short rail piece up into the second frame" and "Lower the rail and its three frames onto the wall" (21.6 and 22.2) rest on it holding `[assumed]`. Pass mark: **TH-J2i** for the step; the snap and the frame: record only.
- **If not:** Record what it met on the way down (finding T-0166).

**Chapter check.** A wall of the built width that counts itself the same five times running and after 1,000 passes,
with its backlash inside 0.20 to 0.70 mm at every place read.

## Record

Every threshold is proposed by T-0230 and `[assumed]`; `lanes/qa/thresholds.md` rows TH-J2a to TH-J2l are where
qa adopts or changes them. Use the mean of the three readings in each row. A row marked "record only" never fails
this request (`thresholds.md` section 9).

| Measurement | Pass threshold | Result |
| --- | --- | --- |
| Slicer estimate and real print time a base; filament brand, colour (1.1) | record only | |
| Leaf height above the saddle, each base; after ten presses (1.2, 1.3) | **TH-J2g**: free, ≥ 1.0 mm; back within 0.3 mm; no crack | |
| Rod sits in each of the ten end gaps, each end of each rack; photo (1.4) | **TH-J2f (a)**: every gap | |
| Rod diameters (2.1) | record only; the two within 0.03 mm | |
| M_A, M_B (2.2) | record only | |
| Bases join by hand, latch clicks (2.3); paper enters the seam nowhere, strapped (2.5) | **TH-J2a** | |
| M_L (2.4), M_P (2.6) | record only | |
| **g = M_L − M_P**: the base gap, latched (2.6) | **TH-J2c: ≤ 0.30 mm** (calibration at four columns starts to stop at 0.35) | |
| **s = M_P − (M_A + M_B) / 2**: the tooth spacing across the joint (2.6) | **TH-J2d: within ±0.10 mm** (starts to stop at 0.12; 0.75 on a wall as drawn) | |
| Step across the seam: floor by the depth rod; tip line, does the single and the folded sheet enter on either side (2.7) | **TH-J2e**: floor ≤ 0.20 mm; the folded sheet (0.2 mm) enters on neither side | |
| Holds a firm pull without the key (2.8); parts with the key (2.9); 20 of 20, no mark (2.10) | **TH-J2b** | |
| g20 = M_L20 − M_P (2.11) | **TH-J2c: ≤ 0.30 mm** | |
| g + s, against the 2.39 mm a joint that breaks the wall count at four columns (`REMAINDER_MM` 10 mm, T-0170) | record only | |
| 5467 half seats dry and stays tipped; body, flange and nose sizes (3.1) | **TH-J2j (a)** | |
| Six pins through the joint (3.2); pins 1 and 6 over 20 cycles, halves stay seated (3.3) | **TH-J2j (b, c): each < 25 Ω**; 20 of 20 | |
| Rail step at the seam; do the ends touch (3.4) | **TH-J2i: ≤ 0.20 mm**; ends: record only | |
| Pinion across the joint, 10 of 10 (3.5) | **TH-J2f (b)** | |
| Cap base printed; striker leaf's gap to the end wall at root and free end (3.6) | **TH-J2k (d)**: within 0.3 mm of each other, no split layer | |
| D2F lever force at the click (3.7) | **TH-J2k (a): ≤ 25 g** | |
| Striker leaf k; force ÷ k (3.8); twenty pushes onto the 4 mm key (3.9) | **TH-J2k (b): ≤ 1.36 mm**; (c) no crack, still straight | |
| Backlash over columns 1 and 2 and their joint (4.1) | **TH-J2h: 0.20 to 0.70 mm** | |
| Drag force (4.2) | record only (3 N assumed) | |
| `MEASURE_WALL` ×5: counts, remainders, stop past the trip (4.3) | **TH-J2l (a)**: counts right, spread ≤ 0.5 mm | |
| After 1,000 passes (4.4) | **TH-J2l (b)**: no error, within 0.5 mm, no wear | |
| Top rail piece on tilted; the step at its seam (4.5) | **TH-J2i: ≤ 0.20 mm** | |
| Both rail ends held up by the frame's snap when pulled (4.5) | record only | |
| Two rail pieces on one snap, lifted by both and set down, three times: did the joint open, and how far (4.5) | record only: if it opens, `docs` has the rail joined on the wall instead | |
| First joint frame, tab to rib, drawn 214.6 mm (4.5) | record only (within 0.5 mm assumed) | |

Why these lines:

- **TH-J2c, 0.30 mm; TH-J2d, ±0.10 mm.** Just inside where the twin's calibration starts to stop more four-column
  walls than it does with perfect joints (0.35 and 0.12 mm, table above). The two halves are read apart because
  ADR-0027's 0.45 mm for both together is 18 of 24 stopped walls if it is all tooth spacing and 3 to 6 if it is all
  gap. At three columns the marks sit right at the edge rather than inside it: tooth spacing starts to stop at
  0.12 mm (1 of 24, from 0) and base gap at 0.30 mm (2 of 24) `[computed from assumed: --columns 3]`, so a
  reading at either mark is a near miss for `sim` to re-run on the measured figures, not a pass with room.
- **What a fail means.** TH-J2c failing points at the latch (draw it in, C-588). TH-J2d failing does not condemn the
  joint: it says `max_offset` ±3.0 mm or a per-column offset (fw, finding T-0177) must change before a fourth column.
- **TH-J2e and TH-J2i, 0.20 mm.** T-0155's rail step `[assumed]`; for the tip line it is about 0.15 mm of backlash,
  inside TH-J2h's range.
- **TH-J2j, 25 Ω.** T-0071's 100 Ω for the loop `[assumed threshold]`, shared by the four mated joints of the MVP
  wall (finding T-0187: four joints on the drawn wall), a quarter each.
- **TH-J2k, 25 g, 1.36 mm and 0.3 mm.** The D2F data sheet's 0.25 N `[verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-09]` (read by T-0129, carried by T-0180) and the bend T-0255 allows
  the 1.8 mm leaf before the trip `[derived from assumed]`. The leaf's 0.3 mm lean is `[assumed]`: a tenth of the bend
  it takes at the stop, and the same allowance TH-J2g gives the seam saddle's leaf.
- **TH-J2h, 0.20 to 0.70 mm.** ADR-0027 Amendment 1's range for the centre distance's tolerance `[derived from
  assumed]`.

## Results (Tyler fills in)

Date, numbers, photos if useful, anything that surprised you.
