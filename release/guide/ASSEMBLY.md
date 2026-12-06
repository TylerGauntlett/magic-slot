# Assembly guide

Status: Draft (T-0106, 2026-12-04). Chapters 1, 6, 7, 8 and 12 are written from the drawn shell (`cad/parts/bin_shell.py`); nothing has been printed, so every fit is `[assumed]`. The other chapters are open. Steps follow `STYLE.md`. The chapter order is a first proposal.

## Before you start
<!-- source: STYLE.md (reader, directions, how to read a step); release/MANIFEST.md "How the pieces combine" steps 1-3 -->

This guide takes you from a pile of printed and bought parts to a closed machine that has never been switched on.

**Directions.** *Front* is the side the trays slide out of. *Left* is the lift tower's end. *Top* is the lid. You
stand at the front.

**Space.** The finished machine is 818 mm wide, 247 mm deep and 273 mm tall `[measured: python3 cad/parts/bin_shell.py, finding T-0067]`.
Build it on a flat table where it can stay.

### What you need on the table
<!-- source: release/bom/bom.csv, release/print/print-plan.md (does not exist yet) -->

> OPEN: the full list comes from the print plan, which does not exist, and printed pieces have no `P-` IDs yet → `cad` (proposed in finding T-0106)

Printed pieces used by the chapters written so far, by the name of their file in `cad/parts/`
`[measured: cad/manifest.lock.json, counts from wall_assembly()]`:

| Piece | File name | How many | Looks like |
| --- | --- | --- | --- |
| Base | `bin_base` | 3 | An open tub as wide as a bin, with two small pedestals near the back |
| Lift tower base | `bin_tower_base` | 1 | A narrower tub, 120 mm wide, one pedestal |
| End cap base | `bin_cap_base` | 1 | The narrowest tub, 50 mm wide |
| Base key | `bin_key` | 8 | A bow-tie the size of a fingertip |
| Bin | `bin_shell` | 5 | Six pockets, and a long window opening in its tall front wall |
| Input/output bin | `bin_shell_io` | 1 | Like a bin, but its front has three openings for trays and no window |
| Lift tower segment | `bin_tower` | 2 | Three walls in a U, 120 mm wide, no floor |
| End cap segment | `bin_cap` | 2 | Three walls in a U, 50 mm wide, no floor |
| Back panel | `bin_back` | 6 | A flat plate as wide as a bin |
| Clip | `bin_clip` | 9 | A tiny tapered bow-tie, smaller than a base key |
| Window pane | `bin_window` | 5 | A thin strip with round ends |
| Lid | `bin_lid` | 3 | A flat plate with two small seats underneath, near the back |
| Lift tower lid | `bin_tower_lid` | 1 | A narrower lid, one seat |
| End cap lid | `bin_cap_lid` | 1 | The narrowest lid, one seat |

### Tools
<!-- source: gathered from the Tools line of every step -->

The chapters written so far need no tools.

### How to read a step
<!-- source: STYLE.md -->

Each step is one action. **Parts** lists what you pick up for it. **Do** says where, then what. **Check** says how
you can tell it went right. **If not** says what to do when it did not. Do not go on past a failed check.

## 1. Bases and keys
<!-- source: lanes/cad/findings/T-0067.md, Impacts, docs: "bases and keys" first; pieces bin_base, bin_tower_base, bin_cap_base, bin_key -->

Parts for this chapter: 3 bases, 1 lift tower base, 1 end cap base, 8 base keys. Tools: none.

### Step 1.1 · Set the three bases side by side

- **Parts:** 3 × base (`bin_base`, P- not allocated)
- **Tools:** none
- **Picture:** required (which edge is the back) — `img/A-1.1.png`, not rendered yet
- **Do:** In the middle of the table, set the three bases in a row, open side up, each with its two pedestals toward the back and its sides touching the next base.
- **Check:** The front walls make one straight line. At the back, the side walls are cut away, so you can see along one open channel through all three bases.
- **If not:** If a side wall blocks the channel, that base is back to front. Turn it round.

### Step 1.2 · Add the lift tower base at the left end

- **Parts:** 1 × lift tower base (`bin_tower_base`, P- not allocated)
- **Tools:** none
- **Picture:** required (the side with the cut-away wall faces the bases) — `img/A-1.2.png`, not rendered yet
- **Do:** At the left end of the row, set the lift tower base against the first base, open side up, with its one whole side wall on the outside.
- **Check:** The channel along the back now runs into the lift tower base and stops at its outer wall. Its pedestal stands in line with the others.
- **If not:** If the whole side wall is against the first base, you are holding the end cap base or have it turned round. The lift tower base is the wider of the two end pieces.

### Step 1.3 · Add the end cap base at the right end

- **Parts:** 1 × end cap base (`bin_cap_base`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Do:** At the right end of the row, set the end cap base against the last base, open side up, with its whole side wall on the outside.
- **Check:** The channel along the back is closed at both ends and open all the way between them.
- **If not:** Turn the end cap base round so its cut-away side faces the row.

### Step 1.4 · Press two keys into each of the four joints

- **Parts:** 8 × base key (`bin_key`, P- not allocated)
- **Tools:** none
- **Picture:** required (two recesses per joint; where they are) — `img/A-1.4.png`, not rendered yet
- **Do:** Along the top edge of each joint between two bases, press one key into each of the two bow-tie recesses that cross the joint, by thumb.
- **Check:** Each key sits level with the top edge or just below it: a fingernail drawn across does not catch. No base slides away from its neighbour.
- **If not:** A key that stands proud will lift the bin that goes on top. Take it out and look for strings of plastic in the recess. Do not hammer it. `[assumed remedy; no key has been printed]`

**Chapter check.** Push the left end of the row along the table: all five pieces move as one. Look along the back
channel from the left: the eight pedestals stand in one line.

## 2. Track rail
<!-- source: T-0067: "track rail onto the saddles"; ADR-0016 (rail in the base) -->

> OPEN: not written. The base's pedestals are drawn to take the rail, but the rail's part number and slot sizes are not verified → T-0077

## 3. Inside the base: control board, Pi, pump and valve
<!-- source: docs/ARCHITECTURE.md section 1 (base module) and section 3 (vacuum, control electronics). Mounts are not drawn; whether it fits is T-0089 -->

> OPEN: no mounts are drawn → T-0089, T-0087

## 4. Retriever: cart, mast and lift
<!-- source: docs/ARCHITECTURE.md "The retriever" (track cart, one-piece mast, leadscrew lift); T-0068 draws it -->

> OPEN: the retriever is drawn only as boxes (T-0068), not as parts → `mech`, `cad` (no task yet)

## 5. Retriever: beam and pick head
<!-- source: docs/ARCHITECTURE.md "The retriever" (fixed beam, reach axis, cup on a sprung plunger, contact switch); ADR-0002 -->

> OPEN: not drawn → T-0055, T-0060

## 6. Bottom level: bins, lift tower and end cap
<!-- source: T-0067: "bottom bins and tower and cap segments" -->

Parts for this chapter: 3 bins, 1 lift tower segment, 1 end cap segment. Tools: none.

Keep the input/output bin, the one with three tray openings, for chapter 8. It can only go on the top level.

### Step 6.1 · Set a bin on each of the three bases

- **Parts:** 3 × bin (`bin_shell`, P- not allocated)
- **Tools:** none
- **Picture:** required (window to the front; grooves over the two tongues) — `img/A-6.1.png`, not rendered yet
- **Do:** On each base, lower a bin, pockets up and window to the front, so the two short grooves under its front wall drop over the two tongues on the base's front wall.
- **Check:** The front of each bin is flush with the front of its base. A bin does not slide left or right, and does not rock when you press down on its middle.
- **If not:** If it slides, the grooves have missed the tongues: lift the bin and set it down again a little further back or forward. If it rocks, look for a base key standing proud (step 1.4).

### Step 6.2 · Stand a lift tower segment on the lift tower base

- **Parts:** 1 × lift tower segment (`bin_tower`, P- not allocated)
- **Tools:** none
- **Picture:** required (which edge is up; open side toward the bins) — `img/A-6.2.png`, not rendered yet
- **Do:** On the lift tower base, stand a lift tower segment with its open side toward the bins and its grooved edge down, over the tongues on the base's three walls.
- **Check:** Tongues show along the segment's top edge. Its front wall is flush with the front of the first bin, and its outer wall is flush with the outside of the base.
- **If not:** If the top edge shows grooves instead of tongues, the segment is upside down. Turn it over.

### Step 6.3 · Stand an end cap segment on the end cap base

- **Parts:** 1 × end cap segment (`bin_cap`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Do:** On the end cap base, stand an end cap segment with its open side toward the bins and its grooved edge down, over the tongues on the base.
- **Check:** Tongues show along its top edge. Its front wall is flush with the front of the last bin.
- **If not:** Turn it over, as in step 6.2.

**Chapter check.** From the front you see one flat face from the lift tower to the end cap, with three windows.
From above, the space behind the bins is open from one end wall to the other.

## 7. Back panels
<!-- source: T-0067: "back panels"; lanes/docs/INBOX.md line from T-0064 and T-0065 -->

Parts for this chapter: 3 back panels. Tools: none.

### Step 7.1 · Stand a back panel behind each bottom bin

- **Parts:** 3 × back panel (`bin_back`, P- not allocated)
- **Tools:** none
- **Picture:** required (grooved edge down, on the base's rear wall) — `img/A-7.1.png`, not rendered yet
- **Warning:** Until the panel above and the lid are on, only two tongues hold a back panel upright. A knock tips it into the machine or off the table.
- **Do:** On the rear wall of each base, stand a back panel with its grooved edge down, so the two grooves drop over the two tongues.
- **Check:** Each panel stands upright by itself with tongues along its top edge. The three panels and the rear walls of the lift tower and end cap segments make one flat back.
- **If not:** If a panel leans or lifts out when touched, the fit is too loose to build on. `OPEN`: no panel has been printed → B-003 measures the fit

**Chapter check.** The bottom level is closed on four sides and open on top.

## 8. Upper level: bins and clips
<!-- source: T-0067: "upper bins, three clips each"; the input/output bin goes on the top level -->

Parts for this chapter: 1 input/output bin, 2 bins, 9 clips, 1 lift tower segment, 1 end cap segment, 3 back
panels. Tools: none.

An upper bin stands only on a strip along the front of the bin below. Until its three clips are in, it tips
backward if you let go. Finish one bin, with its clips, before you pick up the next.

### Step 8.1 · Set the input/output bin on the left-hand bin

- **Parts:** 1 × input/output bin (`bin_shell_io`, P- not allocated)
- **Tools:** none
- **Picture:** required (which bin; grooves over the tongues on the bin below) — `img/A-8.1.png`, not rendered yet
- **Warning:** Keep one hand on the bin until step 8.2 is done. Let go and it tips backward into the machine.
- **Do:** On the bin next to the lift tower, lower the input/output bin, tray openings to the front, so the grooves under its front wall drop over the two tongues on top of the lower bin's front wall.
- **Check:** With your hand still on it, the two front faces are flush and the upper bin does not slide left or right.
- **If not:** Lift it and set it down again until the grooves find the tongues.

### Step 8.2 · Push three clips into the joint under the input/output bin

- **Parts:** 3 × clip (`bin_clip`, P- not allocated)
- **Tools:** none
- **Picture:** required (three small bow-tie slots across the joint; narrow end goes in first) — `img/A-8.2.png`, not rendered yet
- **Do:** On the front face, where the input/output bin meets the bin below, push a clip narrow end first into each of the three bow-tie slots that cross the joint, by thumb, until it stops.
- **Check:** Each clip stops a little inside the front face `[assumed: about 1 mm; no clip has been printed]`. Take your hand away: the bin stays. Press down on its back edge: the front does not lift.
- **If not:** `OPEN`: whether this joint carries a full bin is not known → T-0093, T-0095 (bench request B-005)

### Step 8.3 · Set a bin on one of the two remaining lower bins

- **Parts:** 1 × bin (`bin_shell`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Warning:** Keep one hand on the bin until step 8.4 is done.
- **Do:** On a lower bin that has nothing on it yet, lower a bin, window to the front, so its grooves drop over the two tongues on top of the lower bin's front wall.
- **Check:** With your hand still on it, the two front faces are flush and the upper bin does not slide left or right.
- **If not:** Lift it and set it down again until the grooves find the tongues.

### Step 8.4 · Push three clips into the joint under that bin

- **Parts:** 3 × clip (`bin_clip`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Do:** On the front face, where the bin you are holding meets the bin below, push a clip narrow end first into each of the three slots that cross the joint, by thumb, until it stops.
- **Check:** As in step 8.2: the clips stop a little inside the face, the bin stays when you let go, and its front does not lift when you press its back edge.
- **If not:** `OPEN`: as step 8.2 → T-0093, T-0095

Do steps 8.3 and 8.4 once more for the last bin.

### Step 8.5 · Stand the second lift tower segment on the first

- **Parts:** 1 × lift tower segment (`bin_tower`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Do:** On top of the lift tower segment already in place, stand the second one the same way round, grooved edge down over the tongues.
- **Check:** The two segments make one flat outer wall, and tongues show along the top.
- **If not:** Turn it over, as in step 6.2.

### Step 8.6 · Stand the second end cap segment on the first

- **Parts:** 1 × end cap segment (`bin_cap`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Do:** On top of the end cap segment already in place, stand the second one the same way round, grooved edge down over the tongues.
- **Check:** The two segments make one flat outer wall, and tongues show along the top.
- **If not:** Turn it over, as in step 6.2.

### Step 8.7 · Stand a back panel on each bottom back panel

- **Parts:** 3 × back panel (`bin_back`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Warning:** These panels are as loose as the ones below them until the lid is on.
- **Do:** On top of each bottom back panel, stand a second panel with its grooved edge down over the two tongues.
- **Check:** The back of the machine is one flat wall, two panels high, with tongues along its top edge.
- **If not:** `OPEN`: as step 7.1 → B-003

**Chapter check.** Front, back and both ends are closed to the full height, and the top is open. The top edge
shows tongues all the way round. No upper bin moves when you press down on its back edge.

## 9. Photo station: camera and lights
<!-- source: ADR-0013, docs/ARCHITECTURE.md section 3. Position not settled (T-0088) -->

> OPEN: position not settled, not drawn → T-0088, T-0061

## 10. Trays and tray switches
<!-- source: ADR-0015 addendum 2; docs/ARCHITECTURE.md (three trays, seated switches); switches T-0071 -->

> OPEN: the tray is drawn; its latch, release and switch are not → T-0069, T-0071

## 11. Cables and tube
<!-- source: lanes/elec/RECORD.md decision 3 (wiring rules); wiring design is T-0087 -->

> OPEN: not designed → T-0087

## 12. Window panes, lids and top guide rail
<!-- source: T-0067: "panels, lids with the top rail"; piece bin_window -->

Parts for this chapter: 5 window panes, 3 lids, 1 lift tower lid, 1 end cap lid, 1 top guide rail. Tools: none.

> OPEN: what holds a window pane in its recess. The recess and the pane are drawn with 0.2 mm of room all round `[assumed]`, so a pane does not stay in by itself; the drawing's notes say "glued" and name no glue → `cad` (proposed in finding T-0106). No step is written for the panes.

### Step 12.1 · Lay the five lid pieces upside down in a row

- **Parts:** 3 × lid (`bin_lid`, P- not allocated), 1 × lift tower lid (`bin_tower_lid`, P- not allocated), 1 × end cap lid (`bin_cap_lid`, P- not allocated)
- **Tools:** none
- **Picture:** required (order and which way round, seen upside down) — `img/A-12.1.png`, not rendered yet
- **Do:** On the table in front of the machine, lay the lid pieces upside down, edges touching, in the order they sit on the machine: lift tower lid at the left, three lids, end cap lid at the right, all with their seats along the same long edge.
- **Check:** The eight seats stand in one straight line. The row is as long as the machine.
- **If not:** If a seat is out of line, that piece is turned end for end. Turn it.

### Step 12.2 · Press the top guide rail into the eight seats

- **Parts:** 1 × top guide rail (2020 profile, S- not allocated)
- **Tools:** none
- **Picture:** required (one slot of the rail over the seats; the snap) — `img/A-12.2.png`, not rendered yet
- **Do:** Along the line of seats, lay the top guide rail with one slot over the seats and press it down at each seat in turn until it snaps.
- **Check:** At every seat the rail sits down on the lid with no gap, and lifting the rail by hand lifts the lid pieces with it.
- **If not:** `OPEN`: the rail's slot is drawn 6.2 mm wide with 1.8 mm lips `[assumed]`, and the rail's part number and length are not chosen → T-0077

> OPEN: turning the lids and rail over as one piece and lowering them onto the machine. ADR-0016 has the lid pieces and the rail lifted on and off together, with a follower on top of the mast entering the rail's lower slot. Nothing joins one lid piece to the next except the rail's snaps, and the follower is not drawn, so the step cannot be written or checked → `mech`, `cad` (proposed in finding T-0106)

> OPEN: the chapter check waits for the step above.

## 13. Check before first power
<!-- source: STYLE.md rule 4 (a check closes each chapter); hands over to SETUP.md -->

> OPEN: written last, from the chapter checks.

## Growing the machine
<!-- source: requirement R10; lanes/docs/INBOX.md line from T-0064 and T-0065 -->

### Adding a bin sideways
<!-- source: docs/decisions/ADR-0016-bin-module-mechanics.md, "Growing the wall" -->

> OPEN: needs chapters 2, 4 and 12 first.

### Adding a level
<!-- source: docs/decisions/ADR-0016-bin-module-mechanics.md, "Growing the wall" -->

> OPEN: needs chapters 4 and 12 first.
