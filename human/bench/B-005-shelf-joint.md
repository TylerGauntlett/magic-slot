# B-005: Shelf joint — does the front lintel carry a full upper bin?

Requested by: T-0095; a note on a `shelf_lower` printed before 2026-12-22 by T-0239 · Status: requested

**Nothing to buy.** One print of about 8 to 13 hours (overnight), 200 cards you do not mind lending for a week,
calipers, and five readings spread over seven days. About 30 minutes of hands-on time in all.

## Why

Since ADR-0016 the retriever's beam sweeps every bin above its pocket walls, so a bin cannot carry the one above on
its sides. What carries it is a **shelf**: the upper bin stands on a 16 mm hollow lintel across the front of the bin
below, is held down by three printed wedge clips, and (ADR-0016 Amendment 1) a 3 mm web on each land between front
pockets stiffens the thin neck under the lintel. Everything the upper bin weighs acts about 90 mm behind that strip,
so it tips backward on it with about 1.5 N m when full `[derived from assumed: lanes/mech/section_check.py]`.

What the arithmetic already says (`lanes/mech/section_check.py`, `cad/parts/bin_shell.py`, findings T-0067 and T-0093),
all `[derived from assumed]` PLA at 3,000 MPa and simple beam bending of the neck alone:

| | Without webs | With webs (the design) |
| --- | --- | --- |
| Back edge of a full upper bin hangs | 0.40 mm | 0.07 mm |
| The same after months of creep (modulus halved) | 0.81 mm | 0.15 mm |
| Rear row sinks as the bin goes from empty to full | 0.215 mm | 0.039 mm |

The room under the back edge is 1.9 mm (`LID_CLEARANCE_MM` in `simulation/twin/params.py`), and the machine calls a
pocket suspect when a stack is half a card (0.15 mm) away from where it expects it. Without the webs the rear row
fails that check as the bin fills; with them it passes with room to spare. The CAD checks show the pieces fit, close
and stay out of the retriever's path.

What none of it can show, and this test does:

- whether the neck and the webs are as stiff as printed as the arithmetic assumes: the neck is loaded across its layers, and a 3 mm web on a 2.1 mm land may not bond well;
- how much the joint gives at the clip: a wedge that seats a little further under load, a clip that stretches, the faces bedding in;
- how PLA from this printer creeps under a constant load for a week;
- whether a 197 mm long printed bin lies flat enough that its back edge sits where the drawing says.

The result decides whether six bins can be printed as drawn, or whether the joint changes first (thicker neck,
wider webs, a stiffer clip, PETG). It is far cheaper to learn it from one column than from six bins.

### What is printed, and why one column is enough

The test pieces are the **first pocket column of two real storage bins**, cut from the bin's own CAD along the land
between the first and second column (`cad/coupons/_shelf.py`): the lower one with its lintel, half the web on that
land and its clip slot; the upper one from its floor to the top of its pocket walls, with the matching grooves and
clip slot underneath. That third of a bin holds one whole clip and half a web; the middle third holds a whole web,
so this is the **softest** third, and it should read about 1.26 times what a whole bin does `[derived from assumed:
the stiffness split in section_check.py]`. A pass here is a pass for the bin.

The load is **real cards in the real pockets**: with 100 cards in each of its two pockets the upper piece tips on
the joint with 0.499 N m, against 0.500 N m for one third of a full bin; empty, 0.148 against 0.150
`[derived: python3 cad/coupons/_shelf.py, bin volume from CAD, PLA 1.24 g/cm³ assumed, 1.814 g a card verified in
ADR-0003]`. So no weights, levers or clamps are needed.

Expected readings on this coupon (the column is 1.26 times softer than the bin): back edge about 0.09 mm full, about
0.19 mm after a week; rear row about 0.05 mm between empty and full `[derived from assumed]`. If the webs do nothing,
expect about 0.40 mm and 0.215 mm instead: the pass lines below sit between the two.

## You need

| Item | ID | Printed or bought | Notes |
| --- | --- | --- | --- |
| Lower bin column: pocket block, front wall, lintel, web, two measuring pads | SJ-01 | printed | `shelf_lower` · 81 × 200 × 101.6 mm · 153.7 cm³ of solid model `[measured: python3 cad/coupons/_shelf.py]` |
| Upper bin column: floor and pocket walls, two measuring pads | SJ-02 | printed | `shelf_upper` · 81 × 200 × 40.8 mm · 127.3 cm³ |
| Wedge clip, the machine's own (`bin_clip`) | SJ-03 | printed | `shelf_clip` · 5.5 × 5.4 × 3.9 mm. **Print three**; the joint uses one, the others are spares (they are small and easy to lose) |
| PLA filament, at most about 350 g | — | owned | 281 cm³ × 1.24 g/cm³ `[assumed]` = 349 g if printed solid; thin walls print nearly solid. **Use the filament the bins will be printed in** if you know it |
| Calipers that read 0.01 or 0.02 mm, with inside jaws and a depth rod | — | owned? | The readings are hundredths of a millimetre; a ruler cannot do this test. **If you do not own a pair, this waits for S-034**, which is already the optional calipers line in O-001 (C-08). Nothing new to order |
| 200 Magic cards, unsleeved, any you will not need for a week | — | owned | 100 per pocket. Bulk commons are ideal |
| One sheet of ordinary printer paper | — | owned | A 0.1 mm feeler `[assumed: 80 g/m² paper]` |
| A flat, level, firm table where the pieces can stay a week | — | owned | Glass, stone or a solid worktop; not a sagging shelf. Away from sun and heaters |
| A kitchen scale | — | owned, optional | Only to weigh the two 100-card stacks (step 13); skip if you have none |

Print files: after this request is merged, open the repository on GitHub → **Actions** → **cad** → the newest run on
`main` → **Artifacts** → `print-files`. The three files are in its `coupons/` folder as `.3mf` and `.stl`. Or build
them yourself: `python3 cad/build.py --parts cad/coupons --out cad/out/coupons --lock cad/coupons/manifest.lock.json`
(setup in `cad/README.md`).

**Already printed `shelf_lower`?** Its lintel gained a small slot for a cover's hook on 2026-12-22 (T-0251). A piece printed before that has no slot and **still counts: do not print it again**. It is a little
stiffer than the bin will be, at most 1.165 times `[derived from assumed: finding T-0287]`, so three pass lines are stricter for it: **0.257 mm** in place of 0.30 (TH-J1a), **0.086** in place of 0.10 (TH-J1b and TH-J1c's swing) and
**0.429** in place of 0.50 (TH-J1c). Write "no slot" beside the results. On 2026-12-26 one edge's slope
under both pieces became smaller, 1.0 mm in place of 4.7 over a 3 mm wide strip near the back (T-0465): it adds 0.03 cm³ `[measured in CAD]`, too little to show in a reading, so pieces printed before that count too.

Print time: about **8 to 13 hours** `[assumed]`: 281 cm³ at an average of 6 to 10 mm³/s plus start-up. It has
**not been sliced**; no slicer runs in an agent session. Step 3 records the real figure.

Which piece is which: SJ-01 is the tall one (101.6 mm), with a hollow beam along one short end at the top. SJ-02 is
the low one. Both have two small square pads sticking out of one long side: the **middle pad** is at the rear-row
centre (145.5 mm behind the pocket block's front), the **back pad** at the back edge (192 mm).

## Steps

Print:

1. In Bambu Studio, import `shelf_lower`, `shelf_upper` and `shelf_clip`; add two more copies of the clip. Place
   SJ-01 and SJ-02 side by side; they fit in about 170 × 200 mm `[derived from the part sizes above]`. Move them by
   dragging only; **do not rotate or flip either one**: both print standing on their underside, exactly as a bin
   prints, so the layers run the way they will in the machine.
2. Use the stock profile: 0.4 mm nozzle, 0.20 mm layers, PLA, **no supports** (the lintel's underside and the pads'
   undersides are 45°), no brim, everything else default `[assumed: these are the defaults]`.
3. Slice. Write down the time and filament the slicer predicts. If the plate is too long to run unattended in one go,
   print SJ-01 and SJ-02 on two plates; record that.
4. Print. Write down the real time, the filament brand and colour, and the build plate.
5. Let the parts cool on the plate, then remove them. Do not sand, trim or clean up anything except loose strings.

The pieces alone (this gives the gap the joint would have if nothing bent):

6. Stand SJ-01 on the table on its underside. Press down on each corner in turn. Write down whether it **sits
   flat** or **rocks**. If it rocks, try another spot on the table or another table; record what you used.
7. **Lintel height.** Rest the end of the calipers flat on top of the hollow beam (the lintel), near the end away
   from the clip slot, with the depth rod hanging down in front of the front wall. Run the rod down to the table and
   read. Do it three times, lifting the calipers off between readings. This is **H_L**.
8. **Pad heights.** The same on top of SJ-01's middle pad, the rod running down past the pad's outer edge to the
   table: three readings, **H_M**. Then the back pad: **H_B**.
9. Lay SJ-02 on the table on its underside (pockets up). Press its corners; write down **sits flat** or **rocks**,
   and whether the two pads touch the table.

Put the joint together:

10. Leave SJ-01 where it stood in step 6. Lower SJ-02 onto it, pockets up, so that its front face is flush with
    SJ-01's front face and the groove in its underside sits over the short tongue on top of the lintel. The pads of
    both pieces are on the same side. It now rests on the lintel and leans back; hold its back end up lightly by hand.
11. Push the clip, narrow end first, into the bow-tie slot that now spans the joint on the front face, until it
    stops with a firm thumb push. Let go of SJ-02. Measure how far the clip's front face sits behind the front face of
    the pieces (depth rod; nominal 1.0 mm `[measured: cad/parts/bin_shell.py, CLIP_RECESS]`). This is **C0**.
12. **How to read a gap** (used from here on): put the inside jaws of the calipers between SJ-01's pad and SJ-02's pad
    above it, open them gently until both jaws just touch, **do not push**, read, take the calipers out. Three readings
    each time; write down all three. Do not lean on the pieces or the table while reading. (The calipers' push lifts
    SJ-02 a little: a light, steady touch keeps it the same every time, and the results below are mostly differences.)

Load it:

13. **Empty.** Read the middle gap and the back gap: **E_M**, **E_B**.
14. **Front pocket full.** Square up 100 cards and lower them into SJ-02's front pocket (the one nearer the clip).
    Read both gaps: **F_M**, **F_B**. If you have a kitchen scale, weigh the 100 cards first and write it down.
15. **Both full.** 100 cards into the rear pocket. Read both gaps: **B_M**, **B_B**.
16. While it is full, slide the edge of the sheet of paper along the joint line on the front face, next to the clip.
    Write down whether it **enters the joint** anywhere, and where.
17. **Back to empty.** Take the cards out, rear pocket first. Read both gaps again: **E2_M**, **E2_B**.

Leave it for a week:

18. Put both stacks back (front, then rear). Read both gaps: **D0_M**, **D0_B**. Write down the date, time and room
    temperature if you know it. Leave everything as it is for seven days; do not move the pieces.
19. After about one day: read both gaps (**D1_M**, **D1_B**).
20. After seven days: read both gaps (**D7_M**, **D7_B**). Then take all the cards out and read again (**E7_M**,
    **E7_B**), put them back and read again (**B7_M**, **B7_B**).
21. Measure the clip's recess again (**C7**), as in step 11.
22. Take the joint apart: pull the clip out (pliers if needed), lift SJ-02 off. Look closely at the strip of SJ-01 just
    below the lintel on the front, at the web inside the front corner of the pocket, at the clip and its slots. Write
    down any **crack, white stress mark, or layer that has split**, with a photo if you can.

Optional, only if you have PETG: repeat the whole test in PETG and record a second set of results.

## Record

Every threshold is proposed by T-0095 and `[assumed]`; `lanes/qa/thresholds.md` row TH-J1 is where qa adopts or
changes them. Use the average of the three readings in each row. A fail means the joint is redesigned before six
bins are printed, not that the number is relaxed.

Working: **G_M = H_L − H_M** and **G_B = H_L − H_B** are the gaps with nothing bending (design 59.19 mm
`[derived: 100 − 40.81, cad/parts/bin_shell.py]`).

| Measurement | Pass threshold | Result |
| --- | --- | --- |
| Slicer estimate: time, filament (g); one plate or two | record only | |
| Real print time; filament brand, colour; build plate | record only | |
| Anything that failed, lifted, warped, strung or needed cleaning | none | |
| SJ-01 sits flat or rocks (step 6); SJ-02 sits flat or rocks, pads touch (step 9) | record only | |
| H_L, H_M, H_B (three readings each) | record only | |
| G_M, G_B | record only (expect 59.19 ± 0.3) | |
| C0: clip recess when pushed home | record only (design 1.0 mm) | |
| E_M, E_B (empty) | record only | |
| F_M, F_B (front pocket full); weight of the 100 cards if weighed | record only | |
| B_M, B_B (both full); weight of the second 100 if weighed | record only | |
| **TH-J1a: back edge, full: G_B − B_B** | **under 0.30 mm** (0.257 without the slot) | |
| **TH-J1b: rear row, empty to full: E_M − B_M** | **under 0.10 mm** (0.086 without the slot) | |
| Paper enters the front joint line when full (step 16) | no | |
| E2_M, E2_B: back to where it started after unloading | within 0.03 mm of E_M, E_B `[assumed: the calipers' repeatability]` | |
| D0, D1, D7 (middle, back) | record only | |
| **TH-J1c (creep): back edge after a week full: G_B − D7_B** | **under 0.50 mm** (0.429 without the slot) | |
| **TH-J1c (creep): rear row, empty to full after a week: E7_M − B7_M** | **under 0.10 mm** (0.086 without the slot) | |
| C7, and C7 − C0: did the clip creep out or in | record only; a clip that moved more than 0.3 mm is noted | |
| Cracks, white marks, split layers (step 22) | none | |
| PETG repeat, if done: all rows again | record only | |

Why these lines:

- **TH-J1a, 0.30 mm.** The room under the back edge is 1.9 mm. 0.30 mm leaves more than 1.5 mm for creep, print
  error and the lift's tolerance, and it separates the two designs: the shelf with working webs is expected at about
  0.09 mm on this coupon, the shelf without them at about 0.40 mm. (mech's proposed line, finding T-0093.)
- **TH-J1b, 0.10 mm.** The service calls a pocket suspect when a stack is half a card (0.15 mm) from where it expects
  it (`simulation/twin/controller.py`, `HEIGHT_CHECK` in `section_check.py`). How full an upper bin is must not use up
  that margin: 0.10 mm leaves 0.05 mm for touch noise and the level table. Expected about 0.05 mm with webs, 0.215 mm
  without.
- **TH-J1c, 0.50 mm after a week; the same 0.10 mm swing.** A slow settle under a constant load is tolerable: the
  level table is re-taken in calibration (T-0098). A settle that eats a quarter of the room, or an empty-to-full swing
  that grows as the plastic creeps, is not. Expected about 0.19 mm.
- The coupon is the softest third of a bin and reads about 1.26 times what a whole bin does, so the same lines are
  stricter here than in the machine. A near miss here is worth a second look by `mech`, not an automatic redesign.

What it does not test: a bin standing on a bin for months (a week is the start of that curve), heat (a warm room or
sun softens PLA), the top guide rail's push on the shelf (about 2 N, finding T-0093), a crash of the lift onto a stack
(about 20 N m, far beyond any shelf: that is a firmware current limit, not a joint), or the input/output bin, which
is always on top and carries nothing.

## Results (Tyler fills in)

Date, numbers, photos if useful, anything that surprised you.
