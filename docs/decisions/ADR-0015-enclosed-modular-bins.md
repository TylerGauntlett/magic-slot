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
- **Feed and retrieved piles.** Three pockets in the top front row sit under openings in the lid: feed, retrieved,
  reject. A 100-card stack (30.5 mm) fits the 37.8 mm pocket. Their tops are about 52 mm below the lid.
- **Photo station** (ADR-0013, same idea): the position behind the feed pocket has no floor and the camera sits in
  the bin below, looking up, 110 mm from the card. Still two positions lost: 29 storage pockets.
- **Base module** under the wall, same footprint: pump, valve, controller, supply. Pi beside the camera or in the base.
- Front of each bin: a window, tissue-box style, onto its front row.

## Open design questions (each is a task, not a question for Tyler)

- Rail per bin: printed segments, or a bought rail captured inside the corridor? ADR-0003 chose one bought 2020
  rail across the wall; inside a 50 mm corridor that may not fit, and joints between segments must not catch (T-0064).
- Mast in segments versus one mast per wall height; how the top guide closes (T-0064).
- Is 50 mm enough for mast, carriage, retracted head, tube and cables? (T-0064)
- Should the feed pile sit higher (a raised floor or a lift) so it reads as "on top"? (T-0064)
- Shell split for printing, how bins register and latch, lid and base (T-0065).
- The twin's default layout and the photo step (T-0063, updated).

## Consequences

- The demo (`demo/`) shows this concept from 2026-12-04, with Closed / X-ray / Shell-off views.
- `simulation/twin/params.py` gains the enclosure values and the top-fed role layout (`ENCLOSED_ROLES`); the twin's
  own defaults move to it in T-0063.
- The mech and cad lane reports must describe this form. ADR-0003's X-rail choice is reopened by T-0064.
