# Lane `demo` — The blueprint (high-fidelity 3D demo)

## Scope

The 3D demo at the top of the README is the project's blueprint (ADR-0017): what the whole machine looks like, what it
does step by step, how every piece fits with every other, and how settled each piece is. This lane owns it and raises
its fidelity until it shows **the full build**, not just the printed shell and the retriever's motion:

- everything that works today (the twin replay of filing and retrieval, the enclosed bins, trays, tower, cap, base);
- every bought and electrical part the build needs, in place: stepper motors, belts, pulleys and idlers, the
  leadscrew and its nut, rails and gantry wheels, couplers, the control board, the Pi and its camera, the light,
  pump, valve, vacuum sensor, suction cup and tubing, switches, the power adapter, mains cord and DC jack, and the
  wire and tube runs through the cable loops;
- views that show lanes how their pieces meet: parts by category, an exploded view, click-to-identify (BOM id,
  owning lane, source file, fidelity).

Owns `demo/` and `simulation/blueprint/` (collision checks). Consumes `simulation/twin/` (lane `sim`), `cad/` meshes
and the assembly manifest (lane `cad`), `release/bom/bom.csv` (lane `bom`), and the placement decisions of `mech`
and `elec`.

## Key questions for F1

- Which parts of the full build are still not shown, and who owns placing each?
- Does every BOM line with a physical presence appear in the blueprint (checked in CI)?
- Is every move the replay shows possible without collision, at a time the firmware limits allow?

## Working agreements

- Read `INBOX.md` before starting any task in this lane.
- **Show, don't decide.** This lane does not choose parts (elec, mech, bom) or design mounts (cad). Where nobody has
  placed a part yet, place it on best judgement as a *concept* placeholder, record the judgment call, and send it to
  the owning lane's inbox; the owning lane's decision replaces it.
- **Never a plausible fake.** Off-the-shelf parts are drawn at their real envelope from a looked-up datasheet
  (evidence-tagged) and clearly marked as bought parts; anything not designed yet is a labelled placeholder.
- Positions are stated once: in `cad/`'s assembly manifest once T-0079 lands, in `demo/components.json` until then.
- No physics engine and no Blender for the contract (ADR-0017). Regenerate the README pictures when the look changes.
