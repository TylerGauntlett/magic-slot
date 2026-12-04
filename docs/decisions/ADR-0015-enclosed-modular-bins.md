# ADR-0015: Enclosed, stackable bin modules with the track and retriever inside

Status: Accepted as direction (Tyler, 2026-12-04); the details below are Proposed and belong to the lanes
Lanes affected: mech, cad, elec, vision, sim, fw, app, bom, docs
Tier: **headline**. Changes the form of the machine (mech report, decision 3; cad report) and how ADR-0003 and
ADR-0013 are realised. ADR-0001 (stacked pockets, one suction picker) is unchanged.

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
- **Corridor.** Open from bin to bin sideways and vertically (no floor in the corridor), so the corridors of a wall
  form one enclosed shaft. Each bin carries its own length of X rail; a wall's rail is the bins' segments joined.
  The mast rides that rail and grows by one segment per level. The arm reaches from the corridor into the 49.2 mm
  headroom above the pockets (finding T-0057) and retracts into the corridor to change level.
- **Feed and retrieved piles.** (Superseded by addendum 2.) Three pockets in the top front row sit under openings in the lid: feed, retrieved,
  reject. A 100-card stack (30.5 mm) fits the 37.8 mm pocket. Their tops are about 52 mm below the lid.
- **Photo station** (ADR-0013, same idea): the position behind the feed pocket has no floor and the camera sits in
  the bin below, looking up, 110 mm from the card. Still two positions lost: 29 storage pockets.
- **Base module** under the wall, same footprint: pump, valve, controller, supply. Pi beside the camera or in the base.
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
- **Upgrade: the retriever ejects it.** The arm gets behind a tab on the tray's rear (taller than the 37.8 mm pocket
  wall) and pushes along its own reach axis: a sliding push, not a lift. Unverified, both [assumed]: reach to the
  front face needs about 194 mm of the arm's "about 200" mm travel (ADR-0003), and the push force past a latch with a
  full pile is unmeasured.
- Rails locate a tray in every direction but the slide; a detent and a seated switch cover that one. It must re-seat
  within the placing tolerance (about ±0.7 mm, finding T-0057) and must not droop into the bin below when extended.
- Not chosen: side dock (the head would travel over trays the user can touch; worth revisiting later as a bulk
  feeder for several hundred cards), output chute (unsleeved cards sliding face-down; does nothing for the feed).

## Open design questions (each is a task, not a question for Tyler)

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
