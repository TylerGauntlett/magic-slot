# B-006: Base joint — do two printed bases join tight, and does the rack run on across the seam?

Requested by: T-0230 · Status: requested

Stages: Part A (chapters 1 and 2) can run now and waits only on the two prints; Part B (chapter 3) waits on O-003, the
one order (T-0191 and T-0254 have drawn the cap base, so steps 3.6 to 3.9 wait on nothing else); Part C (chapter 4) waits on the
first build, and most of it is done **while** the machine is built: the table at the head of chapter 4 says when. None has run.

**Part A needs nothing bought: it is runnable now.** Two prints of the machine's own bin bases, the board base and
the plain base (columns 1 and 2 of the wall, joined as the machine joins them, so nothing is wasted if they pass, but
only while `cad` has not redrawn either base: step 1.1 records which `cad` run the files came from, and if
`cad/manifest.lock.json` lists a different `stl_sha256` for either piece by the time the machine is printed, that base
is reprinted), calipers, a 2 mm hex key, a sheet of paper, a strap or belt, a book or wood block at least 15 mm thick, and a short
length of the filament you print with. (No calipers? Part A waits for S-034, already the calipers line of
O-003.) About 2 hours of hands-on time after the prints. **Part B** uses parts
already on the one order (O-003), a third print (the end cap base), one small clip of 0.6 cm³ and a hacksaw for one
rail cut; nothing more is bought. **Part C** is a list for the first build: some steps while it is being assembled, the rest when the cart,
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
| **Tooth spacing** `s` | The next base's teeth are off *relative to that base* | Adds up along the wall: the last pocket of four columns sits behind four of them | **0.15 mm** a joint on built walls (2 of 24 stop, against 1 with no joint error); **0.75 mm** on a wall as drawn | **TH-J2d: within ±0.10 mm** |

All `[computed from assumed]`: the twin's walls built at the assumed print errors, touch noise 0.030 mm, 24 seeds,
every joint off the same way, `SET_POCKET_OFFSET`'s ±3.0 mm limit (`python3 lanes/qa/joint_split_sweep.py`; the
tooth-spacing column reproduces `test_calibration.py`'s `JOINT_STOPS`, 16 and 17 of 24 at ±0.45 mm; run again by T-0522). ADR-0027 allows
0.45 mm a joint for the two together `[assumed]`. At that figure a joint that is all tooth spacing stops calibration
on 16 or 17 of 24 four-column walls; one that is all base gap, on 3 to 5. So the two are read apart, from the same teeth,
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
| Backlash, track force, 1,000 passes, the stall at 0.8 A, where the striker and cap wall really are, the step under the top rail's joint | T-0155, T-0166, T-0177, T-0223 | Part C, TH-J2h, i, l |
| Is the bar's slot the one the clip, the keepers and the frame's snap are drawn for? Does the back sensor's clip snap in, hold and pinch out again? | T-0308 | Steps 3.10, 3.11, TH-J2m, n |
| Does the sensor wires' plug, its spare lead folded beside it, fit the pocket drawn in the post's foot? | T-0362, T-0309 | Steps 3.12, 4.13, TH-J2o, u |
| Do the three thin bars across that pocket print whole without a brim, and does a wire go behind them? | T-0309 | Step 4.13, TH-J2u |
| Do the joint frame's two pieces screw together and keep their length, and does a snap only 0.25 to 0.4 mm deep hold a rail end that is pulled? | T-0252, T-0332 | Steps 4.5 to 4.8, TH-J2i, p |
| How far does the cart go on from the wall-end switch's click to its hard stop? | T-0330 | Step 4.9, TH-J2q |
| Does a sensor plug left apart stop the machine? | T-0362 | Step 4.10, TH-J2r |
| Do the rack's teeth survive a jammed cart, when the track motor slips and strikes them about a thousand times? | T-0486, T-0515, T-0592 | Steps 3.5, 4.12, TH-J2t |
| Whether `REMAINDER_MM` 10 mm (the wall count's window) has room | T-0170 | Record: g + s against 2.39 mm a joint |

What it does not test: the bins on the bases (their fit is B-003's and the calibration's), the shelf between bins
(B-005), months of creep, or a joint made between a bin base and the tower or cap base (the same drawn joint;
first build).

## You need

| Item | ID | Printed or bought | Part | Notes |
| --- | --- | --- | --- | --- |
| Board base, one | P- not allocated (`bin_base_board`) | printed | A | The machine's own part, column 1 of the wall: 228 × 247 × 71.6 mm, 393.9 cm³ of solid model `[derived: cad/manifest.lock.json]`. It is **base A** below |
| Base, one | P- not allocated (`bin_base`) | printed | A | The machine's own part, column 2 of the wall: 228 × 247 × 71.6 mm, 390.3 cm³ of solid model `[derived: cad/manifest.lock.json]`. It is **base B** below. The joint between the two is the track rail's real seam (finding T-0187), so both become the machine's columns 1 and 2 if they pass |
| PLA filament, up to about 1 kg | — | owned | A | (393.9 + 390.3) cm³ × 1.24 g/cm³ `[assumed]` = 972 g if printed solid; walls and infill take less. Use the filament the machine will be printed in |
| Two 30 mm pieces of that filament (1.75 mm), cut side by side from one spool | — | owned | A | The **rods**: laid in two tooth gaps, the calipers measure over them. Any two identical round rods 1.5 to 2.0 mm will do `[assumed]` |
| Calipers that read 0.01 or 0.02 mm, with a depth rod | S-034 | owned, or bought | A, B, C | Already the calipers line of O-003 (C-08). Nothing new to order. Repeatability about ±0.02 mm `[assumed]` |
| Metric hex key, 2 mm | — | owned | A | In the assembly guide's tool list (`release/guide/ASSEMBLY.md`, "Tools you must own") |
| One sheet of printer paper | — | owned | A | A 0.1 mm feeler `[assumed: 80 g/m² paper]` |
| A strap, or a trouser belt, at least 1.5 m | — | owned | A | Pulls the two bases tight end to end, round the top band of their walls only (step 2.5) |
| A book or wood block, at least 15 mm thick and about 100 × 15 mm or more on its face | — | owned | A | The **pad**: stands between the strap and base B's right-hand face so the strap never touches the latch arm, pins or rail tongue that stand out of that face (up to 12 mm) |
| Kitchen scale reading to 1 g | — | owned | B, C | Up to 1.5 kg in Part C |
| Multimeter with a resistance range and a beep | — | owned | B, C | As B-002 |
| Joint contacts, Adafruit 5467, one pair | S-051 | bought (O-003) | B | One of the four pairs the machine uses |
| 2020 V-slot rail: one 216 mm add-on piece of the track rail, and the 543 mm piece or any offcut of 100 mm or more | S-023 | bought (O-003) | B | S-023 comes as two 1.5 m bars, cut by hand (BOM cut list, bar 2 = 216 + 216). Cut one 216 mm piece from bar 2 for step 3.4; the rest of the bar is the offcut. The right-hand piece in step 3.4 must be the 216 mm one: its right end has to reach base B's leaf |
| Fine-tooth hacksaw (24 or 32 teeth an inch) and a mitre box, a flat file | — | owned `[assumed]` | B | What cuts S-023 (finding T-0205 kept hand cutting and named these). Saw square in the mitre box, file the burr off; the cut end is the one that meets the other piece in step 3.4, so a crooked cut shows there as ends that do not touch |
| Pinion, KHK SS1-20A | S-044 | bought (O-003) | B, C | |
| Track motor, 17HS15-1504S1 | S-047 | bought (O-003) | B, C | In Part B only a handle for the pinion; not powered |
| Contact switch D2F-01FL-D, one | S-015 | bought (O-003) | B | One of the ten (two are spares) |
| End cap base with its striker leaf | P- not allocated (`bin_cap_base`) | printed | B | As T-0191 drew it, with its leaf re-drawn by T-0254 and its top corner cut by T-0305 (both merged; Part A's two prints did not change): 82 × 247 × 71.6 mm, 178.2 cm³ of solid model `[derived: cad/manifest.lock.json]`. Its **striker leaf** is a fin 1.8 mm thick standing 57 mm up from the floor of the trough, 8 mm wide up to 52 mm and 6.1 mm wide over that, where its front corner (the side away from the back wall) is cut away `[derived: cad/parts/bin_shell.py, LEAF_RELIEF, T-0305]`: that notch is meant. Print it from the current file. Its face 69.5 mm in from the cap's joint face and its back 7.7 mm in front of the inside of its end wall; on the end wall's inside, 21.4 mm in front of the leaf (y 199.6 to 207.6 against the leaf's 229 to 237) and 20 to 28 mm up, the 8 × 8 mm **stop face** stands 0.5 mm proud `[derived: probe of cad/parts/bin_shell.py PIECES, T-0276]` `[derived: cad/parts/bin_shell.py, STRIKER, STOP_FACE; read again off the built print file by T-0278]`. Used in steps 3.6, 3.8 and 3.9 |
| Back sensor's clip, one | P- not allocated (`bin_reed_holder`) | printed | B | The machine's own part, one of three: 35 × 7.2 × 6.9 mm, 0.57 cm³ `[derived: cad/manifest.lock.json]`. If it passes it goes into the machine |
| Cover reed sensor, one | S-042 | bought (O-003) | B | One of the ten, leads uncut. It has glass inside: slide it, never press or bend it. It goes back to the others |
| Plug lead, one | S-084 | bought (O-003) | B, C | One of the four, **not cut yet**: its own plug goes into its own socket in steps 3.12 and 4.13, and it is as good as new afterwards. Guide step 1.2 cuts three: keep this one whole, it is the spare |
| Joint frame and its strut, one of each | P-031 (`bin_frame`), P-033 (`bin_strut`) | printed | C | The machine's own, from the first build's set of three: 205 × 47 × 22 mm, 24.8 cm³, and 11 × 218.4 × 20 mm, 20.2 cm³; no supports `[derived: cad/manifest.lock.json; lanes/qa/supports.md]`. **Do not print a frame before step 3.12 is read.** Nothing else holds it: the plug's pocket in its foot is drawn. Then print this one alone; the other two wait for steps 4.13 and 4.5 to 4.7 |
| Socket head screw M2 × 5, two | F-007 | bought (O-003) | C | The strut's own two |
| Metric hex keys, 1.5, 2, 2.5 and 3 mm | — | owned | C | 1.5 mm turns F-007. All four are spacers in step 4.9. In the assembly guide's tool list |
| Feeler gauges, or strips of printer paper | — | owned | C | Laid beside a hex key in step 4.9 to make a thickness in between |
| Steel ruler, 300 mm | — | owned | B, C | In the assembly guide's tool list |
| A strong bag and water bottles, 1.5 kg together on the kitchen scale | — | owned | C | Step 4.7. The bag of the assembly guide's belt test, half as full |
| Metric hex keys, 4 mm and 5 mm, and a pencil | — | owned `[assumed]` | B | Gauges under the striker leaf in steps 3.8 (5 mm) and 3.9 (4 mm); the assembly guide's metric hex key set; the pencil pushes the leaf |
| The first build: cart on its rail, board flashed, firmware running | — | — | C | `release/guide/ASSEMBLY.md` and `SETUP.md` |

Print files: open the repository on GitHub → **Actions** → **cad** → the newest run on `main` → **Artifacts** →
`print-files`; `bin_base_board` and `bin_base` (and, for Part B, `bin_cap_base` and `bin_reed_holder`) are in it as `.3mf` and `.stl`. Or build them: `python3 cad/build.py`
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
- **The sensor's clip (Part B), the joint frame and its strut (Part C): nothing** `[derived: lanes/qa/supports.md]`.

Print time: `bin_base_board` 8 h 13 and 279 g, `bin_base` 8 h 00 and 275 g, each alone on its plate
`[derived: a slicer's figures, release/print/print-plan.md; nothing has been printed]`. Step 1.1 records the real figure.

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

Parts for this chapter: S-051, S-023, S-044, S-047, S-015; P- not allocated (`bin_cap_base`) for steps 3.6 to 3.9; P- not allocated (`bin_reed_holder`), S-042 and S-084 for steps 3.10 to 3.12. Tools: calipers S-034, steel ruler, multimeter, kitchen scale, 2 mm, 4 mm and 5 mm hex keys, a pencil, hacksaw and mitre box.

> Part B needs only parts already on O-003, the one order, the end cap base and one small clip. It runs when they arrive.
> Steps 3.10 to 3.12 need neither the bases nor the cap: do them first if you like. Step 3.12 says whether the
> pocket drawn in the joint frame's foot is big enough, so it comes before any frame is printed for the machine.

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
- **Check:** It meshes all the way and crosses the joint without catching, jumping a tooth or shaving plastic. Pass mark: **TH-J2f** (b). Then look along the teeth it rolled on, with a lamp from the side: no crack or white line at a tooth's root, no tooth leaning or chipped. Photograph them close up, to compare with step 4.12. Pass mark: **TH-J2t** (a).
- **If not:** Record where it caught and photograph the teeth there. A tooth marked by rolling alone is far weaker than the design takes it: stop, and `mech` and `cad` look at the tooth before the machine's bases are printed.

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

### Step 3.10 · Measure the slot of the rail offcut

- **Parts:** none (the offcut of S-023 from step 3.4)
- **Tools:** calipers S-034
- **Picture:** none needed
- **Way round:** at a sawn end with the burr filed off. The slot opens as a V at the bar's face and is narrowest just under it; behind the two **lips** it widens
- **Do:** On one slot, measure the mouth, the depth and the lip, each at three places.
- **Check:** Three figures, for each the mean of its three readings. **Mouth**, the inside jaws at the narrowest place: **5.9 to 6.3 mm**. **Depth**, the depth rod from the bar's face to the slot's floor, in the middle: **5.4 to 5.9 mm**. **Lip**, at the sawn end from the bar's face to the lip's hidden side: **at most 2.0 mm, and at least 3.5 mm less than the depth**. Drawn: 6.0, 5.5 and 1.8 `[mouth and depth verified on two other makers' bars: cad/bought/vslot2020.py; that S-023 is alike, and the lip, assumed]`. Pass mark: **TH-J2m**.
- **If not:** Write the figures down and go on with step 3.11: they say what `cad` changes before the clips, keepers and frames are printed.
  - *Mouth under 5.9:* the frame's snap would be bent past its limit (`SNAP_REACH`), and the clip has under 0.2 mm a side (`RH_HALF`). *Over 6.3:* the snap reaches under 0.25 mm behind a lip and the clip's barb under 0.45 (`SNAP_REACH`, `RH_BARB`).
  - *Depth under 5.4:* the clip meets the floor and stands out toward the back cover. *Over 5.9:* the sensor can sit more than 0.5 mm too far from its magnet; at 0.7 the weakest sensor is at its limit `[derived from assumed: lanes/elec/scripts/cover_sensor.py, finding T-0331]`. Both: `RH_DEEP`.
  - *Lip too thick:* no barb springs out behind it: the clip's (`RAIL_LIP`, from which its barbs are drawn), the frame snap's (`SNAP_SHELF`) and the rail saddles' alike.

### Step 3.11 · Press the clip into the slot and pinch it out, ten times

- **Parts:** 1 × back sensor's clip P- not allocated (`bin_reed_holder`), 1 × reed sensor S-042
- **Tools:** none
- **Picture:** none needed
- **Way round:** print the clip alone, as the print file has it, stock 0.20 mm PLA profile, no supports. Its flat side goes to the slot's floor and its four **ears** stand out of the slot, two at each end. First slide the sensor, bare end first, between the arms into the tunnel until it stops, and take it out again: no glue, and the clip goes into the slot empty
- **Do:** Press the clip straight into the offcut's slot until both ends click, and pinch it out by its ears, ten times.
- **Check:** (a) The sensor goes all the way into the tunnel by finger and does not fall out when the clip is tipped. (b) Each time both ends click, the clip's back lies just below the bar's face with only the ears and the ridge standing out, about 1.5 mm, and a light pull on the ears without pinching does not bring it out. (c) Each time it comes out by pinching one end and then the other, with no tool. (d) After the tenth, no arm is cracked, white at its root or left bent inward. Pass mark: **TH-J2n**, 10 of 10. Record too, once: press it in on the kitchen scale and read the push at the click (about 0.8 kg expected `[derived from assumed: finding T-0308]`).
- **If not:** Record the cycle and what you saw, and send step 3.10's three figures with it: `cad` changes one number and the clip is reprinted.
  - *The sensor does not go in, or falls out:* `REED_FIT` (0.1 mm all round).
  - *It does not click, or pulls out unpinched:* `RH_BARB` (0.6 mm) if the slot met its marks, or `RAIL_LIP` if the lip did not.
  - *It jams in the mouth:* `RH_HALF` (0.25 mm a side). *It stands out of the slot:* `RH_DEEP`.
  - *An arm cracks or stays bent:* `RH_ARM_T` (1.0 mm) thinner, or `RH_ENDS` longer. The design bends an arm 0.9 % `[derived: finding T-0308]`.
  - *The ears cannot be gripped:* `RH_PROUD` (1.5 mm; the back cover leaves 0.5 more).

### Step 3.12 · Measure one plug, joined, with its wires folded beside it

- **Parts:** 1 × plug lead S-084, uncut
- **Tools:** calipers S-034, steel ruler, paper, pencil, sticky tape
- **Picture:** none needed
- **Way round:** push the lead's own plug into its own socket until it stops, so the lead makes a ring. Hold the housings, never the wires
- **Do:** Measure the joined plug bare, then lay it on a drawing of the pocket with 60 mm of lead from each end folded beside it and measure that.
- **Check:**
  - *Bare:* the length of the two housings together (about 12 mm expected), their two widths across (about 4.25 and 3.3 mm) `[assumed: ICD-02 section 6, "The plug's room"]`, and the length over the wires where they turn straight back at both ends, bent by finger without a kink.
  - *The drawing:* on paper, a box **54 mm tall and 7.6 mm wide**. Across it, three bands, measured from its bottom line: **4.5 to 9.5 mm, 25 to 30 mm and 45 to 50 mm**. They are where the three bars cross the pocket `[derived from CAD: cad/parts/bin_shell.py, PLUG_BARS less PLUG_SOLE]`.
  - *Folded:* lay the housings upright between the two lower bands, thin way up. Fold 60 mm of the upper end's lead once (30 mm out, 30 mm back) up the box, and 60 mm of the lower end's once the same way, also upward, beside the housings: there is no room for it below them. The rest of the lead leaves the box at the top and at the bottom. At the bands lay the wires side by side, never more than two one on the other. Hold it down with strips of tape **between** the bands.
  - *Measure:* (a) at the housings **at most 3.7 mm thick**, and the whole **inside the box: 7.6 mm wide, 54 mm long**; (b) the folded lead at each of the three bands **at most 2.6 mm thick**. The pocket is 4.0 × 8.0 × 55.0 mm, and behind a bar only 2.8 mm deep `[derived from CAD: PLUG_POCKET, PLUG_BAR_T]`; the marks are that less what a print may close it by `[assumed]`. No housing may lie on a band: it does not go behind a bar. Pass mark: **TH-J2o** (a, b).
- **If not:** Record all eight figures, say **which of the two is too big, the housings or the folded lead**, and photograph the bundle beside the ruler. Until it is settled no frame is printed.
  - *The lead is too thick at a band, the housings are fine:* three wires lie on each other there. Fold it again, flatter, and measure once more. If it stays over 2.6 mm, the pocket's depth is right and the bars or the spare lead are not: `cad` makes the bars thinner (`PLUG_BAR_T`), or `elec` leaves less lead to fold (`PLUG_FREE` in `lanes/elec/scripts/cable_runs.py`).
  - *The housings are over 3.7 mm thick:* the costly one. The post is only 6 mm deep and nothing may stand in front of it, where the mast passes, so it means a thicker post or another plug: `cad` (`PLUG_POCKET`, `POST_T`) with `elec` (ICD-02 section 6).
  - *The housings are over 15.5 mm long:* they do not go between the two lower bars: `cad` moves a bar (`PLUG_BARS`).
  - *Too wide or too long, all else fine:* a wider or taller pocket (`cad`, `PLUG_POCKET`), or less spare lead than 60 mm (`elec`, `PLUG_FREE`).

**Chapter check.** The two bases latched with their contacts reading under 25 Ω, the rails lying flush across the
seam, and the pinion rolling over the joint; the striker leaf printed straight and whole after twenty stops; the slot's
three figures, the clip's ten and the plug's eight written down.

## 4. On the first build (Part C)

Parts for this chapter: the first build, with its own first joint frame (`bin_frame` P-031, `bin_strut` P-033), 2 × F-007, the two top rail pieces of S-023 and the plug lead S-084 that step 3.12 left whole. Tools: calipers S-034, steel ruler, kitchen scale, multimeter, hex keys 1.5, 2, 2.5 and 3 mm, feeler gauges or paper, a bag with 1.5 kg of water, a computer with the login to the Pi.

The steps are not done in the order of their numbers, because some places are shut in later. "Guide" is `release/guide/ASSEMBLY.md`:

| When | Steps | Why then |
| --- | --- | --- |
| Guide chapter 8, after "Press the short track rail piece in beside the long one" (8.5), adapter unplugged | 4.9 | The end cap base is open from above, the switch's wires are still free, and the cart can still be lifted out to set the switch again |
| Before guide chapter 24, with the first joint frame printed and no wire on it yet, **and before the other two frames are printed** | 4.13 first, then 4.5 to 4.7 | A piece that breaks costs one reprint and no soldering, and what is wrong with the first frame is not printed twice more |
| Guide chapter 26, after "Push the rail toward the lift tower until it stops" (26.3), before the lids | 4.8 | The rail hangs in the wall and is still in reach |
| Guide chapter 26, after "Stand a back cover behind each bin column" (26.12) | 4.11 | Every lid is on, which is what the step tries, and nothing has power yet |
| When `SETUP.md` has the machine running | 4.1 to 4.4, 4.10 | They need the firmware |
| Straight after 4.4, before the app calibrates the wall | 4.12 | It ends in a slipped motor on purpose, and the app calibrates again after one |

**How to send Klipper a command** (steps 4.3, 4.4, 4.10 and 4.12). There is no screen for it: you type it at the login to the Pi, the one of `release/guide/SETUP.md` step 3.2
(`ssh cards@card-catalog.local`). A command in capitals (`HOME`, `MEASURE_WALL`) goes through `gc`, and `said` shows what Klipper answered. Paste these lines once after each login:

```
gc() { curl -s -G http://127.0.0.1:7125/printer/gcode/script --data-urlencode "script=$1"; echo; }
said() { curl -s "http://127.0.0.1:7125/server/gcode_store?count=${1:-10}" | python3 -c 'import json, sys; print(*(m["message"] for m in json.load(sys.stdin)["result"]["gcode_store"]), sep="\n")'; }
```

`gc "HOME"` waits until the machine is done and prints only `{"result":"ok"}`, or a long line that starts with `{"error":` and has the reason in it (`E_COVER_OPEN`, say). Then `said` prints the last
ten lines, yours and Klipper's; `said 30` prints thirty. Klipper's start with `//`. **A mistyped command is answered `ok` too, and nothing happens: `said` then shows `Unknown command`.** So paste, do not
retype, and look at `said` after every command whose result you write down. Where a step gives several commands, each is a `gc` of its own.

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
- **Tools:** the login to the Pi
- **Picture:** none needed
- **Do:** At the login, send `HOME` once and then `MEASURE_WALL` five times. Then type `said 30` and copy the five lines that start with `// MEASURE_WALL travel`.
- **Check:** Each line reads like `// MEASURE_WALL travel 654.00 mm: 3 columns`. Five counts that agree with the columns built; the remainder in each within ±10 mm, its spread across the five **≤ 0.5 mm**. The **remainder** is the travel less the drawn one: 438 mm for two columns, 654 for three, 870 for four `[derived: simulation/klipper/config/machine.cfg, MEASURE_WALL]`. The cart moves 0.5 mm at a time there, so the line does not say how far past the click it stopped: step 4.9 measures what room there is. Pass mark: **TH-J2l** (a).
- **If not:** Copy the line that starts with `{"error":` for `fw`: `E_WALL_COUNT` and what follows it say what did not fit. `E_NOT_HOMED`: send `HOME` and begin again.

### Step 4.4 · Run the cart across the joints 1,000 times

- **Parts:** none
- **Tools:** the login to the Pi, a computer that does not go to sleep for an hour
- **Picture:** none needed
- **Warning:** The cart runs fast for about 55 minutes with three columns, 36 with two, 74 with four `[derived: finding T-0620, timed on the simulated board]`. Every cover on, no card on the cup, hands out. Be ready to pull the 24 V plug.
- **Do:** At the login, stop the app's service with `sudo systemctl stop card-catalog`, so that nobody starts a job meanwhile. Then type `python3 ~/magic-slot/lanes/fw/joint_passes.py --passes 1000` and wait until it prints `log:`. It homes, counts the wall, runs the cart over every joint, end to end, at 200 mm/s and 1,000 mm/s², and counts the wall again; after every 100 passes it homes and prints a line. When it has ended, `sudo systemctl start card-catalog`, hands out: the machine finds home.
- **To stop it early:** **Ctrl-C stops the cart at once**, as **Stop now** in the app does, and so does a login that is cut off. Then send `FIRMWARE_RESTART`, wait ten seconds, and send `HOME`. The passes made count: the last line, also kept in the file `joint-passes-<date>-<time>.txt` in the folder you were in, says how many. Run the rest with a smaller number after `--passes`.
- **Check:** The line before `log:` says `1000 passes` and `no error, no slip`. The last `MEASURE_WALL` line is within 0.5 mm of step 4.3's mean. Pull the 24 V plug and look at the rack by each joint with a lamp: no white dust and no shaved teeth. Pass mark: **TH-J2l** (b).
- **If not:** A line that starts with `STOPPED:` says why it ended; copy it for `fw`, with what `said 30` shows. `the track motor slipped`: the cart was held somewhere in those passes; look there for a tooth, a rail step or a cable in its way before you run it again. `E_COVER_OPEN`: a cover or a column's joint opened while the cart ran. `the machine is set to`: send what the line says and start again.

### Step 4.5 · Press the two top rail pieces onto the first joint frame

- **Parts:** 1 × joint frame P-031 (`bin_frame`); the top rail's 543 mm and 216 mm pieces S-023
- **Tools:** calipers S-034
- **Picture:** none needed
- **Way round:** as guide steps "Press two joint frames onto the long rail piece" (25.4) and "Press the short rail piece up into the second frame" (25.6) have it, but with the frame bare: no strut, no wire, no keeper. The long piece lies along the table's back edge, the frame's post hangs down behind it, and the frame's middle stands over the joint of the two pieces
- **Do:** Press the frame's rib into the top slot of both rail pieces, their ends touching under its middle, until it clicks in each.
- **Check:** It seats with no tool, and both ends are held: lift the frame and both pieces come with it. The step between the two pieces' **undersides**, where the mast cap's roller runs, read with the depth rod as in step 3.4, is **≤ 0.20 mm** `[assumed: ADR-0027, T-0252]`. Then **carry the joint once as the guide has you carry it**: lift the two pieces, one hand on each, walk a step and set them down, three times. Did the joint open, or the two ends slide apart? The guide's steps 24.6 and "Lower the rail and its three frames onto the wall" (25.2) rest on it holding `[assumed]`. Pass mark: **TH-J2i** for the step and the fit; the carrying: record only.
- **If not:** If it does not click, or a leg cracks or turns white going in, see step 4.7's list. If the joint opens when carried, `docs` has the rail joined on the wall instead.

### Step 4.6 · Screw the strut onto the frame

- **Parts:** 1 × strut P-033 (`bin_strut`), 2 × socket head screw M2 × 5 (F-007)
- **Tools:** 1.5 mm hex key, steel ruler
- **Picture:** none needed
- **Way round:** the frame still on its rail. The strut's rear end laps over the frame's plate, its ridge down in the groove; its two hook tabs point down at the front
- **Do:** Drop the strut into its place on the frame and drive both screws, from above, until their heads lie on it.
- **Check:** (a) The strut drops in without force and does not rock. (b) Both screws bite and come up snug. Take them out and drive them again, three times in all, which is more than a wall that grows to four columns ever asks: they still come up snug. (c) **Tab to rail**, across both prints and their joint: with the ruler along the strut's underside, from the rear face of a tab to the front face of the rail, **204.6 mm within 0.5** `[derived: cad/parts/bin_shell.py, SLOT_Y, GUIDE_Y, RAIL]`. It is the "tab to rib" length of 214.6 mm less half the rail's 20 mm; 0.5 mm is what the fit allows `[assumed: finding T-0252]`. Read it to half a millimetre. Pass mark: **TH-J2p** (a).
- **If not:**
  - *The strut does not drop in, or rocks:* `cad` opens or closes the joint (`JOINT_FIT`, 0.2 mm; `JOINT_RIDGE`). Do not file the ridge's front face: the mast's push goes through it.
  - *A thread strips or a screw only turns:* the 3 mm of plastic under it is too little. `cad` puts an M2 nut (F-009) under the plate or draws a longer lap (`JOINT_SCREWS`, `JOINT_Z`; ADR-0027 Amendment 4, "Revisit if"). Do not run a wall on one screw: without them the cup can shift by about 0.2 mm `[derived from assumed: finding T-0332]`.
  - *The length is out:* measure each print alone to see which one is out: the frame is 205.0 × 47.0 mm and the strut 218.4 mm long as drawn `[derived: cad/manifest.lock.json]`. A print that shrinks 0.23 % or more is scaled in the slicer; a joint that sits apart goes to `cad` (`JOINT_FIT`, `JOINT_BACK`).

### Step 4.7 · Hang 1.5 kg on each of the two rail ends

- **Parts:** none
- **Tools:** a strong bag with 1.5 kg of water bottles, weighed on the kitchen scale; a loop of string or strap; calipers S-034
- **Picture:** none needed
- **Way round:** the rail along the table's back edge as in step 4.5, the string round one rail piece about 10 mm from the joint, the bag hanging behind the table a hand's width over the floor. Hold the frame's plate with one hand in front of the rail and one behind it; the rail's far ends stay on the table
- **Warning:** Keep your feet from under the bag: if the snap lets go, it drops.
- **Do:** Lift the frame until the bag hangs from the snap alone, hold it for a minute, and do the same on the other rail end.
- **Check:** Each end stays on for the minute. Afterwards no leg is cracked, white or bent, and each end still clicks when it is pulled off and pressed on once more. Record how far each end stood away from the plate under the load, by paper or calipers: 0.2 mm is the snap's own room `[derived: cad/parts/bin_shell.py, SNAP_SHELF]`. **Why 1.5 kg:** in the wall one frame's snap carries about 0.72 kg on its two ends together: 0.10 of rail, 0.17 of lids and 0.45 of whatever is put on top `[assumed: lanes/mech/section_check.py, block "T-0332"]`; this is twice that, on one end. Pass mark: **TH-J2p** (b).
- **If not:** Record which end, how long it held and what the legs look like, with step 3.10's mouth for this bar.
  - *A rail end pulled off, legs whole:* the barb is too shallow, 0.4 mm behind each lip of a 6.0 mm slot and 0.25 of a 6.3 mm one. `cad` makes `SNAP_REACH` (3.4 mm) longer, by as much as the strain limit leaves (0.06 mm at a 6.0 mm mouth, 0.21 at 6.3 `[derived: finding T-0331]`), or adds a screw into the rail.
  - *A leg cracked or white:* it is bent too far or too stiff: `SNAP_T` (0.9 mm) thinner, which is one print line less, or the leg longer (`SNAP_ROOT`); or this filament stretches less than the 2.9 % assumed. Do not make the barb deeper as well.
  - *Both:* the snap is the wrong fastener here: a screw into the rail, `cad`.

### Step 4.8 · Read the top rail's joint in the wall

- **Parts:** none
- **Tools:** calipers S-034
- **Picture:** none needed
- **Do:** Under the second frame, read the step between the two rail pieces' undersides with the depth rod, from behind.
- **Check:** The step is **≤ 0.20 mm**, as on the table in step 4.5; the rail and its frames went on with no tool; and each rail end, pulled down with a finger, stays up under the plate. Pass mark: **TH-J2i**.
- **If not:** Record what the rail met on the way down. A step that was not there on the table comes from two posts of unequal height, or a post that does not stand on its base: `cad`.

### Step 4.9 · Measure how far the cart goes on after the wall-end switch clicks

- **Parts:** none
- **Tools:** hex keys 1.5, 2, 2.5 and 3 mm; feeler gauges, or strips of printer paper (0.1 mm); calipers S-034; multimeter
- **Picture:** none needed
- **Way round:** done in guide chapter 8, after step 8.5, the adapter unplugged. The track motor's right side comes to the end wall of the end cap base; from above you look down into the gap between them. A **pack** is a hex key's long arm held upright in that gap, near the front of the motor, with feelers or paper laid against its flat. The meter beeps on the two bare ends of the pair `W14`: the beep stops when the switch has clicked
- **Warning:** Push the cart slowly, one hand low on the mast. Keep the pack off the thin leaf behind the motor.
- **Do:** Push the cart gently right against thicker and thicker packs, and find the thickest one with which the beep still stops.
- **Check:** Measure that pack with the calipers: **P_trip**, the gap at the click, to 0.1 mm (about 1.4 to 3.3 mm expected). Take the pack out and push the cart gently on until it stops: the thickest pack that now goes in is **P_stop** (0.5 mm drawn). **P_trip − P_stop** is how far the cart goes on from the click to the hard stop: **0.94 to 2.8 mm** `[derived from assumed: finding T-0330]`: 2.5 mm as the switch is set, less what the leaf bends before the click. Three times each. Pass mark: **TH-J2q**.
- **If not:** Set the switch again before you build on: once the bins stand over it, no key reaches its screws. Lift the rail and the cart out, read D and set the switch as in guide steps 2.5, 3.7 and 3.8, and read this step again.
  - *Under 0.94:* the click comes too late. `MEASURE_WALL` stops up to 0.5 mm after it and is allowed 0.74 `[derived from assumed: ICD-01 section 6]`; with less room the cart runs onto its stop, the motor loses steps and the count is wrong. The switch must slide toward the end cap, by the shortfall. If a second setting reads the same, the leaf bends more than the design's 1.36 mm: `mech`, with step 3.8's k.
  - *Over 2.8:* the click comes too early, and at the stop the leaf presses the lever harder than the 1.02 N it is allowed `[derived from assumed: ICD-01 section 6]`: the lever may bend for good. The switch must slide away from the end cap, by the excess.
  - *P_stop under 0.3 mm:* the motor meets the wall before the mount meets the stop: look at the stop face for a missing layer, and at whether the motor lies flat on its mount: `cad`.

### Step 4.10 · Pull one post's plug apart and read the cover loop

- **Parts:** none
- **Tools:** the login to the Pi
- **Picture:** none needed
- **Way round:** from behind, at any bin column: its back cover off, the plug in the pocket at the post's foot, where guide step "Lay each joined plug and its wires into the pocket in the post's foot" (26.11) put it. Reach round the post on the side of the lift tower, slip the wires out from behind the bars at their free ends and lift the plug out. Hold both housings, never the wires
- **Warning:** When the last cover goes on with every plug joined, the machine may move at once. Hands out before you close it.
- **Do:** Pull the plug apart, put the back cover on again so that every cover is on, and at the login send `QUERY_BUTTON BUTTON=cover_loop`. Then type `said`.
- **Check:** Before you begin, with every plug joined and every cover on, the last line is `// cover_loop: RELEASED`. With the plug apart and every cover on it is **`// cover_loop: PRESSED`**: the loop is open, and no motor command starts: `HOME` is answered with `E_COVER_OPEN` (`docs/interfaces/ICD-03-motion.md` section 4). Join the plug, lay it back into its pocket as guide step 26.11 says, and close the cover: `RELEASED` again. Do it at each of the three posts. Pass mark: **TH-J2r**, 3 of 3. Record only: could your fingers reach round the post and work the wires in and out at all three posts, and did a bar break?
- **If not:** *`RELEASED` with a plug apart:* that column's two wires touch each other somewhere between the plug and the joint contacts, and the machine cannot see that column's lid or back cover. **Do not run it.** Look at the two joints beside the contact and at the taped ones, then `elec`. *`PRESSED` before you begin:* a cover, a sensor or another plug is open: put that right first.

### Step 4.11 · Take both struts beside column 2 off and see whether the rail stays

- **Parts:** none
- **Tools:** 1.5 mm and 3 mm hex keys, steel ruler
- **Picture:** none needed
- **Way round:** column 2 is the second from the lift tower. Its two struts stand left and right of it. The **plate** is the flat piece on top of a post, over the rail
- **Warning:** Nothing is plugged in. Leave every lid but column 2's on: the lids beside it are what should hold the rail. Keep a hand under the rail while the screws come out.
- **Do:** Open column 2 as the user manual's steps 19.2 to 19.7 have it, leave step 19.8's tape out, and let the rail go.
- **Check:** (a) The rail stays up for one minute with nobody touching it. (b) From behind, hold the ruler upright, flat against the back of the upper bin, so that it stands up past the plate beside it. Push the rail forward with a fingertip and slide the 3 mm hex key between ruler and plate: it passes, at both posts. With a ruler 1 mm thick that is **at least 4.0 mm** from bin to plate; 6.0 is drawn and about 5 expected `[derived from assumed: lanes/mech/rail_open.py]`. Write down how thick your ruler is, and roughly how far each plate moved. Pass mark: **TH-J2s**. Then put the struts, the sensor, the lid and the back cover back (steps 21.6 to 21.10).
- **If not:**
  - *The key does not pass, but the rail stays:* the fits of the lids are looser than taken. Press the lids beside it down at the front and try once more. Still not: try it with the tape of step 19.8, the posts pushed back first. If the key passes then, the tape is needed and `docs` says so in step 19.8.
  - *The rail falls or sinks, or tape does not help:* the lids do not hold it. Put the struts back before anything else. `cad` draws a prop that stands under the rail, and nobody opens column 2 until there is one.

### Step 4.12 · Let the track motor slip against its stop, and look at the teeth

- **Parts:** none
- **Tools:** the login to the Pi, a lamp, a phone's camera
- **Picture:** none needed
- **Way round:** the cart runs right until its motor's mount stands on the hard stop in the end cap. The pinion is then on the end cap's own short rack, about 57 mm past the last joint `[derived: section_check.py]`: if a tooth breaks, the end cap base is the smallest base to print again
- **Warning:** This is the worst jam the design knows, made on purpose. The motor rattles loudly for about half a minute: that is the test. Every cover on, no card on the cup. To stop it early, pull the 24 V plug.
- **Do:** For a wall of three columns, at the login send these one after the other: `HOME`, `MEASURE_WALL`, `FORCE_MOVE STEPPER=stepper_x DISTANCE=2000 VELOCITY=40 ACCEL=1000`, `HOME`, `MEASURE_WALL`. Then type `said 30` and copy what it shows.
- **Check:** (a) The second `MEASURE_WALL` counts the same columns, within 0.5 mm of the first. (b) Pull the 24 V plug, take the last column's back cover off and light the end cap's rack from the side: no tooth is broken, cracked, white at its root or leaning, beside step 3.5's photograph. If you cannot see the teeth there, photograph them with the phone held in. Pass mark: **TH-J2t** (b). `HOME` says `track motor slipped`: it should, and the app will ask for a new calibration.
- **If not:** Do not use the machine with a broken tooth: the cart jumps there. Photograph it, count the teeth hurt, and write down which way they lean. `mech` and `cad` make the tooth stronger (a coarser tooth and its pinion; the roots are rounded since T-0561) before the end cap base is printed again. *Only the count or the 0.5 mm is off:* run `HOME` and `MEASURE_WALL` once more and copy both lines for `fw`.

**Chapter check.** A wall of the built width that counts itself the same five times running and after 1,000 passes,
with its backlash inside 0.20 to 0.70 mm at every place read; a top rail whose joint
held 1.5 kg an end, which stays up with both struts beside column 2 off; a rack whose teeth are whole after half a minute of slipping; and a wall-end switch that clicks 0.94 to 2.8 mm before the cart stops.

### Step 4.13 · Look at the first frame's three bars and lay the plug behind them

- **Parts:** 1 × joint frame P-031 (`bin_frame`), the first one printed, bare; 1 × plug lead S-084, the one step 3.12 left whole
- **Tools:** steel ruler, 1.5 mm hex key, a sharp knife
- **Picture:** none needed
- **Way round:** done **before step 4.5**, and before the other two frames are printed. Lay the frame on its back, so that the pocket at the post's foot opens upward with the foot toward you. The three bars cross the pocket; each is fixed at its right end and free at its left, where the frame stood on the print plate
- **Warning:** A bar is 1.2 mm thick. Lay the wires in with your fingers, and do not lever a bar up.
- **Do:** Look at the three bars, slip one of the lead's wires behind each from its free end, then take it out and lay the whole joined plug in, folded as in step 3.12.
- **Check:** (a) **The bars:** all three are there, whole, with no split between layers, and straight. The short arm of the 1.5 mm key passes between each free end and the lip behind it (1.8 mm drawn `[derived from CAD: cad/parts/bin_shell.py, PLUG_LIP, PLUG_BAR_T]`), and the ruler's edge, laid along the post's front over the bars, touches the post above and below them. (b) **A wire:** goes behind each bar from its free end by finger, and the bar springs back. (c) **The plug:** it goes in between the two lower bars, 60 mm of lead from each end goes behind the bars beside it, and the ruler laid along the front again touches the post all the way: no housing and no wire stands out. Pass mark: **TH-J2u** (a, b, c).
- **If not:** Record which bar and photograph it. The other two frames wait.
  - *The gap at a free end is too narrow:* look for a rim where the first layers spread on the plate. Trim it with the knife, try again and write down that you did: if all three need it, `cad` opens the gap (`PLUG_LIP`).
  - *A bar is missing, leans or has split:* it came loose from the plate or broke. Print this frame once more with a brim (*Outer brim only*), which the frame has room for on the plate, and cut the brim off. If the bars then stand, `cad` gives the frame its brim in the print plan (`BRIM` in `cad/print_set.py`); if not, thicker bars (`PLUG_BAR_T`), which leaves less than 2.8 mm behind them, so step 3.12's figure (b) goes with the report. The frame with the bad bar still serves steps 4.5 to 4.7.
  - *The plug or the lead stands out, though step 3.12 passed:* fold the lead flatter once. Then measure the printed pocket, its depth beside a bar (4.0 mm drawn) and behind one (2.8): `cad` gets both figures.

## Record

Every threshold is proposed by T-0230 (TH-J2m to TH-J2r by T-0331, TH-J2s by T-0509, TH-J2t by T-0515, TH-J2u by T-0574) and `[assumed]`; `lanes/qa/thresholds.md` rows TH-J2a to TH-J2u are where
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
| **s = M_P − (M_A + M_B) / 2**: the tooth spacing across the joint (2.6) | **TH-J2d: within ±0.10 mm** (starts to stop at 0.15; 0.75 on a wall as drawn) | |
| Step across the seam: floor by the depth rod; tip line, does the single and the folded sheet enter on either side (2.7) | **TH-J2e**: floor ≤ 0.20 mm; the folded sheet (0.2 mm) enters on neither side | |
| Holds a firm pull without the key (2.8); parts with the key (2.9); 20 of 20, no mark (2.10) | **TH-J2b** | |
| g20 = M_L20 − M_P (2.11) | **TH-J2c: ≤ 0.30 mm** | |
| g + s, against the 2.39 mm a joint that breaks the wall count at four columns (`REMAINDER_MM` 10 mm, T-0170) | record only | |
| 5467 half seats dry and stays tipped; body, flange and nose sizes (3.1) | **TH-J2j (a)** | |
| Six pins through the joint (3.2); pins 1 and 6 over 20 cycles, halves stay seated (3.3) | **TH-J2j (b, c): each < 25 Ω**; 20 of 20 | |
| Rail step at the seam; do the ends touch (3.4) | **TH-J2i: ≤ 0.20 mm**; ends: record only | |
| Pinion across the joint, 10 of 10 (3.5) | **TH-J2f (b)** | |
| The teeth it rolled on: crack, white root, lean, chip; photo (3.5) | **TH-J2t (a)**: none | |
| Cap base printed; striker leaf's gap to the end wall at root and free end (3.6) | **TH-J2k (d)**: within 0.3 mm of each other, no split layer | |
| D2F lever force at the click (3.7) | **TH-J2k (a): ≤ 25 g** | |
| Striker leaf k; force ÷ k (3.8); twenty pushes onto the 4 mm key (3.9) | **TH-J2k (b): ≤ 1.36 mm**; (c) no crack, still straight | |
| The rail's slot: mouth, depth, lip (3.10) | **TH-J2m**: mouth 5.9 to 6.3 mm; depth 5.4 to 5.9; lip ≤ 2.0 and ≤ depth − 3.5 | |
| Sensor's clip: sensor slides in; clicks, holds a light pull, pinches out, no cracked arm (3.11) | **TH-J2n**: 10 of 10 | |
| Push at the clip's click, on the scale (3.11) | record only (0.8 kg expected) | |
| Plug joined: length, two widths, length over the turned wires (3.12) | record only (12, 4.25, 3.3 mm expected) | |
| Plug with 60 mm of lead an end folded beside it: thick at the housings, wide, long (3.12) | **TH-J2o (a): ≤ 3.7 × 7.6 × 54 mm** | |
| The folded lead alone at the three bands: the thickest of the three, and which band (3.12) | **TH-J2o (b): ≤ 2.6 mm** | |
| Backlash over columns 1 and 2 and their joint (4.1) | **TH-J2h: 0.20 to 0.70 mm** | |
| Drag force (4.2) | record only (3 N assumed) | |
| `MEASURE_WALL` ×5: the five lines; counts, remainders (4.3) | **TH-J2l (a)**: counts right, spread ≤ 0.5 mm | |
| After 1,000 passes (4.4) | **TH-J2l (b)**: no error, within 0.5 mm, no wear | |
| First frame's three bars: whole, upright, 1.5 mm key passes at each free end, none stands out in front (4.13) | **TH-J2u (a)**: 3 of 3 | |
| A 28 AWG wire goes behind each bar from its free end (4.13) | **TH-J2u (b)**: 3 of 3 | |
| Joined plug between the two lower bars, lead folded behind all three: the ruler touches the post all the way (4.13) | **TH-J2u (c)**: yes | |
| Free ends trimmed with a knife? Frame printed again with a brim? (4.13) | record only | |
| Top rail: goes on with no tool; the step under its joint, on the table and in the wall (4.5, 4.8) | **TH-J2i: ≤ 0.20 mm** | |
| Two rail pieces on one snap, lifted by both and set down, three times: did the joint open, and how far (4.5) | record only: if it opens, `docs` has the rail joined on the wall instead | |
| Strut drops in, its two screws come up snug three times; tab to rail, drawn 204.6 mm (4.6) | **TH-J2p (a)**: snug 3 of 3; within 0.5 mm | |
| 1.5 kg on each rail end for a minute; legs whole after it (4.7) | **TH-J2p (b)**: both ends hold, no crack | |
| How far each end stood off the plate under the 1.5 kg (4.7) | record only (0.2 mm drawn) | |
| P_trip, P_stop and **P_trip − P_stop** (4.9) | **TH-J2q: 0.94 to 2.8 mm** | |
| Cover loop with one plug apart and every cover on, at each of the three posts (4.10) | **TH-J2r**: `PRESSED`, 3 of 3 | |
| Fingers reach round the post into the pocket, at each of the three posts; a bar broken (4.10) | record only | |
| Both struts beside column 2 off, no tape: does the rail stay one minute; does the 3 mm key pass behind the ruler at both posts; the ruler's thickness (4.11) | **TH-J2s**: stays; ≥ 4.0 mm from bin to plate | |
| Track motor slipped on the hard stop for half a minute: the two `MEASURE_WALL` lines; the end cap's teeth, photo (4.12) | **TH-J2t (b)**: same count, within 0.5 mm; no tooth broken, cracked, white or leaning | |

Why these lines:

- **TH-J2c, 0.30 mm; TH-J2d, ±0.10 mm.** Just inside where the twin's calibration starts to stop more four-column
  walls than it does with perfect joints (0.35 and 0.15 mm, table above). The two halves are read apart because
  ADR-0027's 0.45 mm for both together is 16 or 17 of 24 stopped walls if it is all tooth spacing and 3 to 5 if it is all
  gap. At three columns the base gap's mark sits right at the edge rather than inside it: base gap starts to stop
  at 0.30 mm (2 of 24, from 0), tooth spacing at 0.15 mm (2 of 24) `[computed from assumed: --columns 3]`, so a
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

- **TH-J2m, the slot.** Mouth: at 5.9 mm the frame's snap leg is bent to 1.69 % of the 1.74 allowed, and 6.3 is the
  makers' own upper limit, where it still reaches 0.25 mm behind a lip `[derived: cad/parts/bin_shell.py, snap_leg_strain()]`. Depth: the
  clip stands 5.4 mm deep; in a 5.9 mm slot the sensor may sit 0.5 mm low and its magnet still has 1.08 times what the weakest
  sensor needs, at 6.1 mm 1.00 times `[derived from assumed: cover_sensor.py]`. Lip: every barb is drawn for 2.0 mm or less.
- **TH-J2o, 3.7 × 7.6 × 54 mm, and 2.6 mm at a bar.** The pocket as drawn, 4.0 × 8.0 × 55.0 mm, less 0.3, 0.4 and 1.0 mm for the print and the fingers `[assumed]`. A bar is 1.2 mm thick and
  stands inside the pocket's front, so 2.8 mm is open behind it `[derived from CAD: cad/parts/bin_shell.py, PLUG_POCKET, PLUG_BAR_T]`, less 0.2 `[assumed]`: two wires of 1.2 mm one on the other, never three, and no housing.
- **TH-J2u, three bars of three.** One bar missing lets a wire out to where the mast passes, 2 mm in front of the post. The 1.5 mm key stands for a wire of 1.2 mm with a little room; 1.8 mm is drawn `[derived from CAD: PLUG_LIP, PLUG_BAR_T]`.
- **TH-J2p, 1.5 kg and three times.** Twice what one frame's snap carries in the wall, on one end; and one screwing more than the
  two a wall growing from two columns to four can ask of a strut `[assumed]`.
- **TH-J2q, 0.94 to 2.8 mm.** 2.5 less 0.20 late and 1.36 of leaf is 0.94; 2.5 and 0.28 early is 2.78 `[derived from assumed: finding
  T-0330]`. The packs read it to about ±0.1 mm `[assumed]`, so a reading within 0.1 of either end is taken once more.
- **TH-J2t, whole teeth.** By the arithmetic, the corner at the tooth's root counted, the root carries about 11 MPa under the motor's steady push and up to 43 at each
  slip; printed PLA is taken to bear 10 for good, 40 once and about 16 a thousand times over `[derived from assumed: finding T-0592]`. So all three are over
  their limits in the harshest case, the last by far. The arithmetic assumes that nothing gives but the tooth and the motor's shaft, so a tooth may still hold:
  only a try says which. The marks stay as they are: they ask whether the tooth is whole, not what it carried. `DISTANCE=2000`: about 660 mm to
  the stop at three columns, then about 1,070 slips, as many as one `HOME` that never finds its switch. Other widths: 1,780 at two columns, 2,220 at four.

## Results (Tyler fills in)

Date, numbers, photos if useful, anything that surprised you.
