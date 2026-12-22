# B-003: Tolerance coupon — what clearances does this A1 actually hold?

Requested by: T-0013 · Status: requested

**This one can be run now.** It needs no order: only the printer, filament and calipers. About two hours of
printing and about 40 minutes of measuring. Two small ladders joined it on 2026-12-22 (TC-08 and TC-09, T-0312); the other
seven files did not change, so if those are already printed, print just the two ladders (under half an hour `[assumed]`)
and do steps 23 to 25.

## Why

Every clearance in the part files so far is a guess: card pocket fit, pin-and-hole joints between blocks, screw
holes, and the tooth mesh of the fallback rack. ADR-0003 also quotes owner reports that the A1 prints about
0.4 % off size, which nobody has confirmed. This print replaces those guesses with numbers from Tyler's own
printer and filament, so the pick-rig parts (B-002) and the storage block are drawn right the first time.

What the result decides:

- the clearance constants every later part uses (pocket, pin hole, screw hole, slot);
- whether part files need a scale correction per axis;
- whether the spec pocket (64.5 × 89.5 mm) is safe for real cards, and so whether T-0057 has room for its lead-in;
- which machine parts need supports: how wide a bridge, how long a one-sided shelf and how flat a slope print clean without
  them. Today's limits (60 mm, 6 mm, 45°) are `[assumed]`, and `lanes/qa/supports.md` rests on them;
- a first look at whether a printed rack meshes at all. It does **not** approve the rack: ADR-0003 says a rack
  needs its own bench first.

## You need

| Item | ID | Printed or bought | Notes |
| --- | --- | --- | --- |
| Scale L: two 100 mm arms and a 20 mm tower | TC-01 | printed | `scale_l` · 100 × 100 × 20 mm |
| Pocket gauge: three bottomless card pockets in one frame | TC-02 | printed | `pocket_gauge` · 200 × 93.5 × 5 mm |
| Fit plate: graded holes and slots | TC-03 | printed | `fit_plate` · 66 × 39 × 13 mm |
| Fit pins: one handle with a standing pin, a lying pin and a tongue | TC-04 | printed | `fit_pins` · 56 × 10 × 17 mm |
| Mesh jig: fence and three posts | TC-05 | printed | `mesh_jig` · 104 × 42 × 8.2 mm |
| Rack, 20 teeth | TC-06 | printed | `mesh_rack` · 94.2 × 9.4 × 6 mm |
| Pinion, 18 teeth | TC-07 | printed | `mesh_pinion` · 30 mm across × 6 mm |
| Bridge ladder: seven bars across two stepped legs, 20 to 70 mm | TC-08 | printed | `bridge_ladder` · 84 × 33 × 9.2 mm |
| Ledge ladder: a wall with eight shelves behind and seven slopes in front | TC-09 | printed | `ledge_ladder` · 58.5 × 22 × 12 mm |
| PLA filament, about 65 g | — | owned | 50.9 cm³ of solid model `[measured: cad/coupons/manifest.lock.json]` × 1.24 g/cm³ `[assumed]` = 63 g if printed solid; less with infill |
| Calipers that read 0.01 or 0.02 mm, 150 mm long | — | owned? | **If you do not own a pair, say so** (see the finding's question). A ruler is not enough for this test. Nothing is ordered from this page. |
| 20 unsleeved cards you do not care about: some new, some well played, one foil if you have one | — | owned | |
| One M3 screw and one M5 screw, any length | — | owned, optional | Skip those two rows if you have none |

Print files: after this request is merged, open the repository on GitHub → **Actions** → **cad** → the newest
run on `main` → **Artifacts** → `print-files`. The nine files are in its `coupons/` folder, as `.3mf` and
`.stl`; leave out the three `shelf_` files there, which belong to B-005. Or build them yourself: `python3 cad/build.py --parts cad/coupons --out cad/out/coupons --lock cad/coupons/manifest.lock.json`
(setup in `cad/README.md`).

Print time: about 1.6 to 2.5 hours `[assumed]` — 50.9 cm³ at an average of 6 to 10 mm³/s plus 10 minutes of
start-up. That can pass two hours, so step 3 says what to leave off: without TC-05 to TC-07 (15.7 cm³) it is about 1.1 to
1.8 hours `[assumed: the same rates]`. It has **not been sliced**; no slicer runs in an agent session. Step 3 records the
real figure.

## Steps

Print:

1. In Bambu Studio, import all nine files onto one plate. All nine fit side by side in about 207 × 198 mm, with the small ones inside the corner of the L, `[derived from the part sizes above]`.
2. **Move parts by dragging only. Do not rotate any part and do not use auto-arrange with rotation.** The test
   compares the printer's X and Y directions, so each part must stay turned the way it was imported.
3. Use the stock profile: 0.4 mm nozzle, 0.20 mm layer height, PLA, no supports, no brim, default everything
   else `[assumed: these are the defaults]`. Slice, and write down the time and filament the slicer predicts.
   If it predicts more than two hours, remove TC-05, TC-06 and TC-07 from the plate and print those three afterwards.
   **Keep supports off** even if the slicer warns about overhangs or floating parts: the two ladders are there to show what
   happens without them. Some of their longest rungs are expected to fail.
4. Print. Write down the real print time, the filament brand and colour, and which build plate was used.
5. Let the parts cool on the plate, then remove them. Do not sand, trim or clean up anything except loose strings.

Scale L (TC-01). The arm with **one** notch near its end ran along X; the arm with **two** notches ran along Y.

6. Measure the full outside length of the one-notch arm, end face to end face, with the jaws on the upper half of
   the 3 mm thickness (the first layers are squashed wider). Then the same for the two-notch arm.
7. Measure the width of each arm near its middle, and the height of the tower from the table.

Pocket gauge (TC-02). Pockets are marked by 1, 2 or 3 notches in the wall.

8. With the calipers' inside jaws, measure each pocket's opening: short way and long way, mid-wall, upper half.
9. Measure one card: width and length. (B-004, a separate request being written, measures cards properly.)
10. Lay the frame on a flat table. For each pocket, hold a single card level just above it and let go. Do this
    with five different cards. Write down the worst case: **drops flat**, **needs a nudge**, or **does not go in**.
11. Square up a stack of 15 cards and lower it into each pocket. Write down: **drops in**, **needs wiggling**, or **jams**.

Fit plate and pins (TC-03, TC-04). Every row starts at position 1 next to the cut-off corner and grows by 0.1 mm
per position to position 6.

12. Measure the standing pin's diameter twice, at right angles. Measure the lying pin across its width, and from its
    flat to its top. Measure the thickness of the tongue.
13. Standing pin into the front row of holes, from the top face. Write down the first position where it goes in
    with a firm push of the thumb (**push fit**) and the first where it falls through under its own weight (**free fit**).
14. The same with the lying pin in the front row.
15. The same with each pin in the row of holes through the upright wall.
16. The same with the tongue in the row of slots.
17. If you have an M3 screw: the first hole in the second row it passes through without turning. If you have an M5
    screw: the same in the front row.

Rack mesh (TC-05, TC-06, TC-07). Stations are marked by 1, 2 or 3 notches in the rear edge of the jig.

18. Measure the rack's full length, end to end.
19. Put the pinion on post 1. If it will not go on, write that down and stop here.
20. Lay the rack on the jig, flat, back against the fence, teeth into the pinion. Push the rack along its whole
    length. Write down: **binds**, **rolls smoothly**, or **rolls and rattles**.
21. Hold the pinion still with a fingertip and try to slide the rack back and forth. Write down the play:
    **none**, **just felt**, or **clearly visible**.
22. Repeat steps 19–21 on posts 2 and 3.

Overhangs (TC-08, TC-09). Do not pull off loose strands: they are the result. A rung **passes** if its underside is whole, with
no strand hanging free, and the calipers read no more than 0.5 mm over the design thickness `[assumed: a droop no machine
part would notice]`. For each ladder, start at the easiest rung and write down the **last one that passes before the first
that fails**, even if a harder one looks good.

23. Bridge ladder. Hold it with its shortest bar towards you; the bars span 20, 30, 40, 50, 60, 65 and 70 mm. Close the
    calipers' outside jaws on the middle of each bar, one jaw above and one below, reaching in from the short-bar side (design
    1.20 mm thick, so up to 1.70 passes).
24. Ledge ladder, the side with flat shelves: they stick out 2, 3, 4, 5, 6, 7, 8 and 10 mm. Measure each one's thickness at its
    outer tip (design 2.00 mm, so up to 2.50 passes).
25. Ledge ladder, the other side: the undersides lean 40, 45, 50, 55, 60, 65 and 70 degrees from upright, the deepest wedge
    first. No measuring: look at each underside and run a fingertip along it. It passes if its lines lie tight together, with
    no loops, gaps or curled-up edge.

Optional, only if you have PETG: repeat the whole test in PETG and record a second set of results.

## Record

Design sizes are as modelled `[measured: cad/coupons/*.py]`. Thresholds are provisional `[assumed]`; nothing here
blocks the project by failing, it only changes the numbers later parts use.

| Measurement | Pass threshold | Result |
| --- | --- | --- |
| Slicer estimate: time, filament (g) | under 2 h | |
| Real print time; filament brand, colour; build plate | record only | |
| Anything that failed, lifted, strung or needed cleaning | none | |
| TC-01 length along X (design 100.00 mm) | within ±0.20 mm; outside that, part files get an X scale factor | |
| TC-01 length along Y (design 100.00 mm) | within ±0.20 mm; outside that, a Y scale factor | |
| TC-01 arm widths: one-notch arm, two-notch arm (design 8.00 mm each) | record only | |
| TC-01 tower height (design 20.00 mm) | record only | |
| TC-02 pocket 1 opening (design 63.50 × 88.50 mm) | record only | |
| TC-02 pocket 2 opening (design 64.00 × 89.40 mm) | record only | |
| TC-02 pocket 3 opening (design 64.50 × 89.50 mm, the spec pocket) | record only | |
| One card: width × length (mm) | record only | |
| Single card into pockets 1 / 2 / 3: drops flat, needs a nudge, does not go in | pocket 3 drops flat; if not, the spec pocket is too tight | |
| Stack of 15 into pockets 1 / 2 / 3: drops in, needs wiggling, jams | pocket 3 drops in | |
| TC-04 standing pin diameter, two directions (design 5.00 mm) | record only | |
| TC-04 lying pin: width (design 5.00 mm), flat to top (design 4.60 mm) | record only | |
| TC-04 tongue thickness (design 4.00 mm) | record only | |
| Standing pin in vertical holes: push-fit position, free-fit position (1–6) | a free fit at position 6 or lower | |
| Lying pin in vertical holes: push-fit position, free-fit position | same | |
| Standing pin in wall holes: push-fit position, free-fit position | same | |
| Lying pin in wall holes: push-fit position, free-fit position | same | |
| Tongue in slots: push-fit position, free-fit position | same | |
| M3 screw: first position it passes (design 3.0–3.5 mm) | record only | |
| M5 screw: first position it passes (design 5.0–5.5 mm) | record only | |
| TC-06 rack length (design 94.25 mm) | record only | |
| Pinion goes onto the post (bore 5.30 mm on a 5.00 mm post) | yes | |
| Station 1 (no added clearance): binds / smooth / rattles; play none / just felt / clearly visible | record only | |
| Station 2 (+0.2 mm): the same | record only | |
| Station 3 (+0.4 mm): the same | record only | |
| TC-08: widest bar that passes, mm (20, 30, 40, 50, 60, 65, 70) | at least 60, which the bases rely on. Sets `BRIDGE_MM` in `lanes/qa/overhang_scan.py` (reading + 0.5) | |
| TC-08 thickness at mid-span of the 60, 65 and 70 mm bars (design 1.20 mm) | record only | |
| TC-09: longest shelf that passes, mm (2, 3, 4, 5, 6, 7, 8, 10) | at least 6, which the bases' pins and latch arm rely on. Sets `REACH_MM` (reading + 0.25) | |
| TC-09 thickness at the tip of the 6, 7 and 8 mm shelves (design 2.00 mm) | record only | |
| TC-09: flattest slope that passes, degrees from upright (40, 45, 50, 55, 60, 65, 70) | at least 45, the angle every sloped underside is drawn at. Sets `LIMIT_DEG` (the reading) | |
| PETG repeat, if done: all rows again | record only | |

## Results (Tyler fills in)

Date, numbers, photos if useful, anything that surprised you.
