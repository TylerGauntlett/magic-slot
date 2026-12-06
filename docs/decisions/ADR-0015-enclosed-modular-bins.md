# ADR-0015: Enclosed, stackable bin modules with the track and retriever inside

Status: Accepted as direction (Tyler, 2026-12-04); the details below are Proposed and belong to the lanes
Lanes affected: mech, cad, elec, vision, sim, fw, app, bom, docs
Tier: **headline**. Changes the form of the machine (mech report, decision 3; cad report) and how ADR-0003 and
ADR-0013 are realised. ADR-0001 (stacked pockets, one suction picker) is unchanged.

> **Realised on 2026-12-04 by [ADR-0016](ADR-0016-bin-module-mechanics.md)** (mechanics, T-0064) and finding
> [`lanes/cad/findings/T-0065.md`](../../lanes/cad/findings/T-0065.md) (the drawn bin). Tyler's five requirements
> below stand unchanged. Several details of the concept turned out not to be buildable as written; each carries a
> note "*[2026-12-04, ADR-0016: …]*" or "*[2026-12-04, T-0065: …]*" beside it (added by T-0066). Where a note and
> the older sentence disagree, the note is current.
>
> **Amended 2026-12-05 by [ADR-0027](ADR-0027-wall-grows-by-columns.md)** (Tyler's override O-5, T-0155): the wall
> grows sideways only, one 1 × 2 column at a time, from a 2 × 2 starter. The concept's sentence "Each bin carries its
> own length of X rail; a wall's rail is the bins' segments joined" **is back in force per column**: every column
> carries its own length of both rails, and ADR-0016's note (1) beside it ("one bought rail per wall") no longer
> holds. The base module's contents are budgeted in ADR-0027 section 5. Stacking a third level is out of scope.

## What Tyler asked for (2026-12-04, on seeing the first 3D demo)

> "the whole machine does not seem to be enclosed. i am envisioning a sleek modular system in which the bins are
> shaped like large tissue boxes stack upon eachother. the track and retreiver should be fully integrated in the box
> system."
>
> "I am also envisioning the abilitly to place a stack of cards (maybe like 100) on top and that becomes the feed
> into the machine. similarly, there can be retireved pile"

These four points are requirements, not judgment calls:

1. **Enclosed.** No exposed rail, mast or arm. From outside the machine is closed boxes.
2. **The module is a bin shaped like a large tissue box**, and bins stack on each other (and sit side by side).
3. **Track and retriever are part of the bin system**, not a frame the bins are placed against.
4. **Feed and retrieved piles on top.** A stack of about 100 cards placed on top of the machine is the feed; retrieved
   cards collect in a pile on top.

## Concept shown in the demo (all dimensions [assumed]; judgment calls, cheapest to change now)

- **Bin** = today's block (3 × 2 pockets, 216 × 194 × 90 mm) plus a **50 mm service corridor** along its back, in one
  closed shell: 216 × 244 × 90 mm, inside the A1's 250 mm. The bin above is each bin's roof; the top row gets a lid.
  *[2026-12-04, ADR-0016: a bin is **100 mm** tall, not 90, so the beam, its guide and the reach belt have a 15 mm
  band above the pocket walls. Two levels with base and lid are 273 mm.]*
  *[2026-12-04, T-0065: the shell is not one piece. Because the corridor must stay open from bin to bin, a bin
  cannot carry its own rear wall: the printed bin ends at the back of the pockets (197 mm deep) and the rear wall is
  a **separate back panel**, 3 mm thick, one per bin, held by a tongue on the base below, a groove in the lid above
  and the panels beside it (C-13). Lid and base span the full depth, drawn at 250 mm against the 244 mm here;
  T-0067 settles which.]*
- **Lift tower and end cap.** *[2026-12-04, ADR-0016: added. A floorless module 120 mm wide at the left end of the
  wall, where the retriever changes level, parks and homes, and a 50 mm cap at the right end. The MVP is
  818 × 244 × 273 mm outside `[derived from assumed]`. The retriever's moving parts are wider than a column of
  pockets, so both ends need a module whatever else is chosen (C-10).]*
- **Corridor.** Open from bin to bin sideways and vertically (no floor in the corridor), so the corridors of a wall
  form one enclosed shaft. Each bin carries its own length of X rail; a wall's rail is the bins' segments joined.
  The mast rides that rail and grows by one segment per level. The arm reaches from the corridor into the 49.2 mm
  headroom above the pockets (finding T-0057) and retracts into the corridor to change level.
  *[2026-12-04, ADR-0016: three statements replaced. (1) **No rail per bin**: one bought 2020 rail per wall lies in
  the **base module** under the rear pockets, and a second one under the lid guides the mast top; bins carry no rail
  features. (2) **The mast is one piece** per wall height, not a segment per level; adding a level means a longer
  column and screw. (3) **Nothing retracts into the corridor**: a rigid arm would need about 185 mm there and the
  corridor is 47 mm clear, and a held card (63.5 mm) cannot pass through it either. The reach is a **fixed beam**
  over the pockets with the head running along it, and levels are changed in the lift tower. The corridor holds only
  the mast, the two riding motors, the tube and the cables. Headroom is 59.2 mm at the 100 mm level.]*
- **Feed and retrieved piles.** (Superseded by addendum 2.) Three pockets in the top front row sit under openings in the lid: feed, retrieved,
  reject. A 100-card stack (30.5 mm) fits the 37.8 mm pocket. Their tops are about 52 mm below the lid.
- **Trays.** *[2026-12-04, T-0065 and ADR-0016: added; see addendum 2 for the choice. A tray that slides out a full
  pocket depth has left its pocket entirely, so it hangs on **two runners under the tray whose 60 mm tails stay
  inside the bay** (T-0065); ADR-0016 specifies them as a two-stage runner. A pile on a tray therefore sits higher
  than in a plain pocket, which calibration must carry as an offset: 1.8 mm in the drawn part (C-27), 6 mm by
  ADR-0016's stack-up (3 floor + 4 runner + 2 tray against a 3 mm floor). The two have not been reconciled.]*
- **Photo station** (ADR-0013, same idea): the position behind the feed pocket has no floor and the camera sits in
  the bin below, looking up, 110 mm from the card. Still two positions lost: 29 storage pockets.
  *[2026-12-04, ADR-0016: the foot of the lift tower is a second candidate place and would give both positions
  back. Not decided: conflict 4 in `docs/interfaces/README.md`, T-0088.]*
- **Base module** under the wall, same footprint: pump, valve, controller, supply. Pi beside the camera or in the base.
  *[2026-12-04, ADR-0016: the base, 70 mm high `[assumed]`, also holds the track rail, its cart and belt, and a
  trough for the lift motor. Nobody has yet shown that all of it fits: T-0089.]*
- Front of each bin: a window, tissue-box style, onto its front row.

## Addendum 1 (superseded by addendum 2): feed and retrieved caddies (Tyler, 2026-12-04)

Tyler: "it doesn't seem reasonable to reach inside the machine to get the cards", asking for something like pushing
the cards up or a caddy that lifts. Options compared in chat (plain caddy, powered platform per well, retriever-raised
caddy, front drawer); he chose the recommendation:

- **MVP: lift-out caddies.** The feed, retrieved and reject piles each sit in a removable tray whose handle ends at the
  lid. You load a caddy outside the machine and lower it in; you take the retrieved pile out by its handle. No motor,
  nothing new that can jam. This is now requirement 5: **the user never reaches inside the machine.**
- **Upgrade, shaped in from the start: the retriever raises the caddy.** The arm hooks a lip on the caddy's rear and
  lifts with the existing lift axis; a detent holds it. Limits, both [assumed]: the stroke is at most about 45 mm,
  because the arm works inside the 49.2 mm headroom under the lid, so the handle ends up 45 mm proud of the lid and a
  full pile's top about 15 mm under it, not above it; and the arm would carry roughly 200 g or more (100 cards plus
  the caddy) at full reach, where it is designed for one card. Unproven until a bench step measures it.
- Rejected for the MVP: a powered platform per well (a motor, driver and end-stops each; the board has one spare
  driver) and a front drawer (same seating problem as a caddy, and not "on top").
- The one hard requirement the caddy adds: it must seat within the placing tolerance (about ±0.7 mm, finding T-0057)
  every time it is put back.

## Addendum 2: front eject trays replace the lid caddies (Tyler, 2026-12-04)

Tyler asked for a more polished input/output, perhaps something that hangs off the edge. Options compared in chat
(front eject tray, side dock, output chute, the lid caddies); he chose the front tray. **This supersedes the caddy
addendum above and the lid openings**; requirement 4 becomes "feed and retrieved piles are presented outside the
machine", requirement 5 (never reach inside) stands.

- **Trays.** The feed, retrieved and reject piles each sit on a tray in a front pocket of one bin (the input/output
  bin). A tray slides one pocket depth (97 mm) out through the front face, so the whole pile hangs off the front edge,
  open on top. Shut, its face is flush with the bin front.
- **The lid is unbroken**, so the input/output bin can sit at any level and more bins can stack on it.
- **MVP: manual.** Press the tray face; a push-latch pops it; pull it out. Push it shut to start.
  *[2026-12-04, ADR-0016: the latch is a printed hook under spring load, not a bought push-latch (C-21). Pressing
  the lower part of the tray face lifts the hook and two springs pop the tray about 18 mm.]*
- **Upgrade: the retriever ejects it.** The arm gets behind a tab on the tray's rear (taller than the 37.8 mm pocket
  wall) and pushes along its own reach axis: a sliding push, not a lift. Unverified, both [assumed]: reach to the
  front face needs about 194 mm of the arm's "about 200" mm travel (ADR-0003), and the push force past a latch with a
  full pile is unmeasured.
  *[2026-12-04, ADR-0016: replaced. **The retriever does not push the tray out.** A pusher low enough to catch a
  tab would hit the tab or the pocket walls when travelling with a card; a tab tall enough blocks the card. Instead
  a finger beside the cup **presses the hook's release** by lowering the lift 1.5 mm with no card held, and the
  springs present the tray 18 mm proud; a hand pulls it the rest of the way (C-12). Unproven until bench step 26.]*
- Rails locate a tray in every direction but the slide; a detent and a seated switch cover that one. It must re-seat
  within the placing tolerance (about ±0.7 mm, finding T-0057) and must not droop into the bin below when extended.
  *[2026-12-04, ADR-0016: there is no separate detent; the hook is the datum, with a design target of ±0.3 mm
  against the ±0.7 mm requirement, and one seated switch per tray wired in series. Droop fully out with 100 cards is
  estimated at 0.93 mm against 1.5 mm allowed `[derived from assumed]`. `lanes/qa/thresholds.md` asks for ±0.25 mm
  and 1.0 mm; T-0090 reconciles the two.]*
- Not chosen: side dock (the head would travel over trays the user can touch; worth revisiting later as a bulk
  feeder for several hundred cards), output chute (unsleeved cards sliding face-down; does nothing for the feed).

## Open design questions (each is a task, not a question for Tyler)

*[2026-12-04: all six are answered. The first four by ADR-0016, in its table "The open questions of ADR-0015,
decided"; the shell split, registration, lid and base by finding T-0065; the twin's layout stays with T-0063.
The list is kept as written for the record.]*

- Rail per bin: printed segments, or a bought rail captured inside the corridor? ADR-0003 chose one bought 2020
  rail across the wall; inside a 50 mm corridor that may not fit, and joints between segments must not catch (T-0064).
- Mast in segments versus one mast per wall height; how the top guide closes (T-0064).
- Is 50 mm enough for mast, carriage, retracted head, tube and cables? (T-0064)
- Tray rails, detent, push-latch and seated switch; droop when extended; whether the arm can reach and push a loaded
  tray, with a bench step added to B-002 to measure it (T-0064). Tray and input/output bin front geometry (T-0065).
- Shell split for printing, how bins register and latch, lid and base (T-0065).
- The twin's default layout and the photo step (T-0063, updated).

## Consequences

- The demo (`demo/`) shows this concept from 2026-12-04, with Closed / X-ray / Shell-off views.
- `simulation/twin/params.py` gains the enclosure values and the top-fed role layout (`ENCLOSED_ROLES`); the twin's
  own defaults move to it in T-0063.
- The mech and cad lane reports must describe this form. ADR-0003's X-rail choice is reopened by T-0064.
  *[2026-12-04, ADR-0016: closed. ADR-0003's one bought rail stands; it moved into the base.]*
- *[2026-12-04, findings T-0059 and T-0023: requirement 5 ("the user never reaches inside") holds in normal use
  only. Two fault states need a hand inside, a card jammed in a pocket mouth and a card dropped in the corridor, and
  no drawing gives access yet. T-0070 (ADR-0018) decides how.]*
