# B-003: Tolerance coupon — what clearances does this A1 actually hold?

Requested by: T-0013 · Status: requested

**This one can be run now.** It needs no order: only the printer, filament and calipers. About two hours of
printing and about 40 minutes of measuring. Two small ladders joined it on 2026-12-22 (TC-08 and TC-09, T-0312); the other
seven files did not change, so if those are already printed, print just the two ladders (under half an hour `[assumed]`)
and do steps 23 to 25. On 2027-01-02 a strength test of the track rack's teeth joined it (TC-10 and TC-11, T-0599): a plate of its own,
and steps 26 to 34, which you can do on another day. Do them **before the parts order**: they can change one bought part.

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
- whether one tooth of the track's printed rack holds the push and the single worst blow of a jammed cart (steps 26 to 34). By
  calculation both are just over the limit `[derived from assumed: lanes/mech/section_check.py, block "T-0515"]`. If a tooth fails here, the
  rack gets coarser teeth and the bought pinion (S-044) changes with it, which is cheap only before the order;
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
| Three rack teeth on a piece of the base's floor, with an arm to hang them by; **two copies** | TC-10 | printed | `rack_teeth` · 55.2 × 46.6 × 21.2 mm |
| Hook that carries the weight on one tooth's tip | TC-11 | printed | `tooth_hook` · 45.0 × 47.9 × 10.8 mm |
| For steps 26 to 34: a bucket that holds 16 litres (a 5 gallon one does) with a sound handle; water; a scale (kitchen or bathroom); about 2 m of cord 4 to 5 mm thick; a strong broom handle or bar and two tables of the same height; a folded towel; safety glasses; a lamp | — | owned | No bucket that big: fill a bag or box with anything heavy, such as full filament spools or cans |
| PLA filament for TC-10 and TC-11, at most 80 g | — | owned | 64.6 cm³ for the three pieces `[measured: cad/coupons/manifest.lock.json]` × 1.24 g/cm³ `[assumed]` if printed solid; less with infill. Best from the spool the bases will be printed from: the result counts for that filament |
| PLA filament, about 65 g | — | owned | 50.9 cm³ of solid model `[measured: cad/coupons/manifest.lock.json]` × 1.24 g/cm³ `[assumed]` = 63 g if printed solid; less with infill |
| Calipers that read 0.01 or 0.02 mm, 150 mm long | — | owned? | **If you do not own a pair, say so** (see the finding's question). A ruler is not enough for this test. Nothing is ordered from this page. |
| 20 unsleeved cards you do not care about: some new, some well played, one foil if you have one | — | owned | |
| One M3 screw and one M5 screw, any length | — | owned, optional | Skip those two rows if you have none |

Print files: after this request is merged, open the repository on GitHub → **Actions** → **cad** → the newest
run on `main` → **Artifacts** → `print-files`. The eleven files are in its `coupons/` folder, as `.3mf` and
`.stl`; leave out the three `shelf_` files there, which belong to B-005. Or build them yourself: `python3 cad/build.py --parts cad/coupons --out cad/out/coupons --lock cad/coupons/manifest.lock.json`
(setup in `cad/README.md`).

Print time: about 1.6 to 2.5 hours `[assumed]` — 50.9 cm³ at an average of 6 to 10 mm³/s plus 10 minutes of
start-up. That can pass two hours, so step 3 says what to leave off: without TC-05 to TC-07 (15.7 cm³) it is about 1.1 to
1.8 hours `[assumed: the same rates]`. It has **not been sliced**; no slicer runs in an agent session. Step 3 records the
real figure.

## Steps

Print:

1. In Bambu Studio, import the nine files TC-01 to TC-09 onto one plate. All nine fit side by side in about 207 × 197 mm, 3 mm apart, with small ones inside the corner of the L `[derived from the part sizes above]`.
2. **Move parts by dragging only. Do not rotate any part and do not use auto-arrange with rotation.** The test
   compares the printer's X and Y directions, so each part must stay turned the way it was imported.
3. Use the stock profile: 0.4 mm nozzle, 0.20 mm layer height, PLA, no supports, no brim, default everything
   else `[assumed: these are the defaults]`. Slice, and write down the time and filament the slicer predicts.
   If it predicts more than two hours, remove TC-05, TC-06 and TC-07 from the plate and print those three afterwards.
   **Keep supports off** even if the slicer warns about overhangs or floating parts: the two ladders are there to show what
   happens without them. Some of their longest rungs are expected to fail.
4. Print. Write down the real print time, the filament brand and colour, and which build plate was used.
5. Let the parts cool on the plate, then remove them. Do not sand, trim or clean up anything except loose strings,
   and leave even those on TC-08 and TC-09.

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

Overhangs (TC-08, TC-09). A rung **passes** if its underside is whole, with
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

Optional, only if you have PETG: repeat steps 1 to 25 in PETG and record a second set of results.

Rack teeth (TC-10, TC-11). A weight hung on the tip of one tooth stands for the track motor's pinion pushing on it when the cart is jammed.
**A weight that hangs is not a blow.** The heavy one pulls as hard as the pinion does at the peak of the worst blow, but it comes on slowly and
stays a minute, where a blow is over in a few thousandths of a second and comes again about a thousand times. So this test asks whether the tooth
is strong enough **once**.

26. Put two `rack_teeth` and one `tooth_hook` on a plate of their own, lying as they open. Same profile as step 3, and **leave walls and infill
    alone**: the bases print with these settings, and the teeth must be made the same way. No supports, no brim. About 1 to 2 hours `[assumed]`.
27. Look at the three teeth of each `rack_teeth` with a lamp from the side and photograph them. The **top tooth** is the one next to the arm
    with the hole; only that one gets the weight. Close the calipers over the tips of the three teeth, from the top tooth's outer corner to the
    bottom tooth's (design 7.10 mm), and write it down for each copy.
28. Lay the bar across the two tables, tape it so it cannot roll, and tie a loop of doubled cord to it. Tie a second loop to the bucket's handle. Put the
    towel on the floor under it. **Try the cords first, without the printed pieces:** tie the two loops together, fill the bucket to the heavy
    weight of step 32 and let it hang for a minute. Then empty it. The bucket's bottom must hang **no more than 5 cm (2 in) above the towel**; shorten or
    lengthen the cord until it does.
29. **Keep safe:** a tooth may snap without warning. Wear the glasses, keep hands and feet out from under the bucket, keep your face away from the
    pieces while the weight hangs, and keep children and pets out. Look closely only after the weight is off.
30. Put the upper loop through the hole in the arm of the first `rack_teeth`, and the bucket's loop through the hole in the hook. Hang the hook's short
    nose on the upper side of the top tooth, with the hook's flat side **level with the open ends of the teeth** (the side away from the
    floor they stand on). The hook's back must not press on the other teeth. Nothing else touches either piece. They find the right angle by themselves.

    ![How the two pieces hang: the hook's nose on the top tooth, both cords on one upright line](../../cad/coupons/rack_teeth.svg)

31. **The steady push: 4.0 kg (8.8 lb).** Weigh bucket, water, cord and hook together; a litre of water is 1 kg. Not less than 4.0 and at most 4.2 kg.
    Lower it onto the tooth by hand, without a jerk, and let it hang **10 minutes**. Take it off and do step 33.
32. **The worst blow's force: 16.1 kg (35.5 lb).** Only if the tooth passed step 31. Hang the bucket again as it was and pour in the rest slowly from a jug,
    about 12 litres. Not less than 16.1 and at most 16.6 kg. Let it hang **1 minute** from the last of the water. Put a box under the bucket to take the
    weight off, and do step 33.
33. After each weight, compare the top tooth with the other two under the lamp: any crack, any white line at its root, any lean? Measure over the tips
    again as in step 27. A small dent where the hook sat is no failure. If a tooth breaks while you pour, weigh what was in the bucket.
    If the arm, the hook or a cord gives way instead, that is no result: print that piece again with 100 % infill, and never more infill in the teeth.
34. Repeat steps 30 to 33 with the second copy. If the two differ, the worse one counts.

## Record

Design sizes are as modelled `[measured: cad/coupons/*.py]`. Thresholds are provisional `[assumed]`; nothing here
blocks the project by failing, it only changes the numbers later parts use. One row can change a bought part: the rack's teeth.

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
| TC-10 over the three tips before any weight, copies 1 and 2 (design 7.10 mm) | record only | |
| TC-10, **4.0 kg for 10 minutes**, copies 1 and 2: whole, cracked, white, leaning or broken; mm over the tips | no crack, no white line, no lean to be seen, and at most 0.10 mm shorter over the tips than before | |
| TC-10, **16.1 kg for 1 minute**, copies 1 and 2: the same; if it broke, at how many kg | the same | |
| Filament brand and colour of TC-10; room temperature | record only | |
| PETG repeat, if done: all rows again | record only | |

**Where the two weights come from.** `python3 cad/coupons/_rack_teeth.py` works them out from `lanes/mech/section_check.py`, and a test fails if this page
says anything else. At a jam the pinion pushes with 34 N (3.4 kg) and, at the worst blow, with 136 N (13.9 kg) along the wall `[derived from assumed]`. The
cords pull at 25° to the rack instead of the pinion's 20°, so that the hook bears on the tooth's very tip; that takes 15 % more weight for the same
strain at the root. The 10 minutes are about 18 times as long as one failed move pushes (33 s). The 0.10 mm is `[assumed]`: about three times what
calipers repeat to on a print.

**What the rack teeth's result means.**

| Result | What follows |
| --- | --- |
| Both copies hold both weights | The tooth and the pinion S-044 stay as they are. **It says nothing about a thousand blows**: that row is far over its limit by calculation, and only B-006 step 4.12 (TH-J2t) on the first build tries it |
| A tooth fails at 4.0 kg | A jam's ordinary push is too much. A coarser tooth (module 1.5 takes a third off the strain) and the pinion that fits it, **before the parts order**: a task for `mech` and `cad`. No base is printed for the machine until then |
| A tooth holds 4.0 kg and fails at or before 16.1 kg | One hard jam could take a tooth off. The same change, before the order. The weight it broke at says how hard a jam it does stand, so write it down |
| The order is already placed | Record it all the same; `mech` then weighs a new pinion against what TH-J2t shows |

It also leaves out: a warm room (PLA is weaker in the 35 °C the design allows), teeth that have worn, and another filament than the one printed.

## Results (Tyler fills in)

Date, numbers, photos if useful, anything that surprised you.
