# ADR-0026: Bought parts are drawn as they really are — models built from datasheets, placed by cad's manifest, moved only by the twin

Status: Proposed (T-0127, 2026-12-05; carries out Tyler's override O-4 of 2026-12-05, which overrides call C-110)
Lanes affected: `demo` (writes the models, draws them), `cad` (places them), `bom` (chooses the part a model is of),
`mech`, `elec` (seats and mounts), `fw` (travel per motor turn), `sim` (the state that moves them)
Tier: headline for lane `demo` (its report's decision 1 is rewritten); the detail below it is incremental

## Context

The blueprint drew its 57 bought parts as plain coloured boxes and cylinders, on purpose (C-110): a realistic motor
on a mount nobody has designed "would read as finished". Tyler overrode that after looking at the page:

> "All components should be a visually similar and functional to real life as possible. This is a integration env
> that shows the real dimensions of the pieces and the functionality"

The box had a second cost that only showed once the page drew cad's real printed pieces around it (T-0080): a box
hides exactly the features that collide. A NEMA 17 "42 × 42 × 48" box has no shaft; the real one carries 24 mm of
shaft out of one face, and where that shaft goes is the first thing an integration picture has to show.

What stands: no Blender and no physics engine (ADR-0017 decisions 4 and 5, read as standing in C-140); a part's
position is stated once, in cad's manifest (ADR-0021 decision 4); every number carries an evidence tag; every
release asset is reproducible from source in this repository.

## Options

| Option | For | Against | Cost |
| --- | --- | --- | --- |
| **A. Models written as code in `cad/`, from datasheet dimensions** | Reproducible from this repository alone; every dimension has a tag and a source line; we choose the detail, so the meshes stay small (a motor is 22 kB); no licence question, because a dimension is a fact and the model is ours; the same solid goes through cad's interference check; a moving sub-part (a shaft) is a separate body by construction | A model per part family has to be written (about 40 lines each so far); where the datasheet is silent the model is `[assumed]` there, and says so | One session per two or three families |
| B. The makers' STEP files, fetched and converted in CI | The maker's own outline, including what no drawing states | Most of the 57 parts have no maker's file (the pump, the valve, the springs, the AliExpress and eBay parts); a file found for one is rarely for the exact part number; the pages read state no terms for their files (Alux, Systéal: "all rights reserved" or nothing), and publishing a mesh made from one on GitHub Pages is redistribution; the build then depends on other people's URLs staying up, which breaks "reproducible from source"; a maker's motor arrives as one solid with threads and lettering, megabytes of it, and nothing in it turns | A fetch-and-convert job, a licence check per file, a cache, and hand work per file to split out what moves |
| C. A mix by family | Uses a maker's file where one exists | Two pipelines and two sets of rules for one page; the licence question stays for half the parts | Both of the above |

## Decision

**Option A, for every bought part.** A maker's CAD file is a reference to measure against, never the thing drawn.

1. **Method.** Each bought part is a small build123d program in `cad/bought/<model>.py`, built from the dimensions
   its maker publishes. Each dimension is a named constant with its tag: `[verified: <url>, <date>]` with the page's
   words, or `[assumed]` with the reason. Nothing is recalled: a figure no page read gives is `[assumed]`, and where the
   pages read are another maker's than the register's part (the 2020 V-slot section is drawn from Alux's and Systeal's
   drawings, not from S-023's seller; corrected by T-0134), the model says so and that the bought part matches is
   `[assumed]`. The file states what it leaves out because no page
   read gives it. Where a maker offers a STEP file, a CI job may fetch it to measure a dimension the pages do not
   state (ladder rung 2); the file itself is neither committed nor published.
2. **How much detail.** A model has the part's real outline at real size, every feature that meets another part
   (a shaft, a pilot ring, mounting holes, a slot, a connector's face, a lever), and one body for each thing that
   moves on its own. It has no threads, knurls, lettering, fillets under 0.5 mm or insides. The test is: could you
   check a mount against it, and would you recognise the part on the table.
3. **Two questions are kept apart: what a part looks like, and how settled its place is.** Until now a box did both
   jobs. From here on a bought part with a model is always drawn as that model. How settled its place is stays
   where ADR-0017 decision 3 put it: the manifest's `fidelity` (`designed` once cad has drawn and checked its seat,
   `placeholder` while the place is only an ADR's box), the page's Fidelity view, the part's click card ("Place: not
   designed yet") and the Conflicts list. The amber hatched box now means one thing only: nobody knows this part's
   shape yet.
4. **Placed by cad's manifest; a model never moves a part.** `cad/assembly.py` calls `bought.dress()`, which gives a
   manifest part its model in the box the manifest already states and fails if the model does not fill that box.
   The part gains a `model` block (name, source file, register row, evidence, envelope, colour) and a mesh; the page
   draws it like any other mesh. If anything else also states the part's place, the manifest's model is drawn and
   the difference is listed as a conflict: there is no falling back to a box. A bought part that no lane has placed
   yet (26 of them, in `demo/components.json`) is drawn as its model at the concept place that file gives it, with
   the same Fidelity and Conflicts treatment, until cad places it. (Not built yet: the first family
   that needs it brings it, finding T-0127.)
5. **Functional means: it moves when the twin says so, by a ratio a lane owns, and by nothing else.** A moving
   body's motion on the page is a function of the twin's state in the current frame (`pose`, `down`, `pump`, `lit`,
   `slide`, `held`) and of constants read from the lane that owns them. If the twin has no state for a motion, the
   part does not move, and the missing state is a task for `sim`, not an animation for `demo`.

   | Kind of part | What it does in the replay | Driven by |
   | --- | --- | --- |
   | Stepper motor | Its shaft turns | Travel on its axis ÷ `rotation_distance` of its stepper in `machine.cfg` (done, T-0127) |
   | Pulley, coupler, leadscrew | Turn with the shaft they are fixed to | The same angle as that shaft |
   | Belt | Runs round its pulleys; the strand clamped to the cart or head keeps pace with it | Travel on the axis |
   | Leadscrew nut, carriage plates | Slide (already: they ride an axis) | `moves_with` in the manifest |
   | V-wheel | Rolls on its rail | Travel ÷ (π × the wheel's rolling diameter) |
   | Rail, mast, bracket, board, power brick, connector | Nothing: fixed to what carries them | — |
   | Cable chain, moving tube and wire loops | The loop rolls: one end fixed, one end on the moving part | Travel on the axis |
   | Micro switch | Its lever is drawn pressed while the twin reads it closed | Home position reached, cup contact (`down`), tray seated (`slide` = 0) |
   | Spring | Shortens and lengthens with what loads it | Plunger travel (`down`), tray `slide` |
   | Suction cup | Bellows shorten on contact; a card hangs from it while held | `down`, `held` |
   | Pump, valve | Shown running or open (a colour change on the part and its tube) | `pump` |
   | Vacuum sensor | Shows the reading the twin gives the controller | The twin's vacuum reading |
   | Light strips | Lit | `lit` (done before this ADR) |
   | Camera | Marks the moment of the photo | The `photo` frame |
   | Screen (O-2, after ADR-0025) | Shows what the service would show in this frame | The service state the replay already carries |
   | Magnetic covers (O-1, after ADR-0018) | Lift off in the Shell-off and Exploded views only | A view, not the replay |

6. **Size budget.** One bought part's mesh: at most 60 kB. All bought parts' meshes: at most 1.5 MB. The page, meshes
   inlined: at most 3 MB (it is 0.63 MB with the first family; cad's 10 MB cap on the `blueprint` artifact stands).
   `demo/build.py --check` fails over any of the three. The page writes a mesh's triangle indices in 16 bits when it has
   fewer than 65,536 vertices (T-0270); the mesh files stay 32-bit, and the three limits are unchanged.
7. **Who owns what.** `bom` decides which catalogue part a register row is. `demo` writes and keeps the model of
   that part in `cad/bought/` and what the page does with it. `cad` owns where the part sits (`assembly.py`) and
   the seat it sits on, and may call any model from its own parts. `fw` owns the travel per motor turn. A lane that
   changes a bought part tells `demo` through its finding; the model follows the register, never the other way.
8. **Licence.** The models are original work written from published dimensions and carry this repository's terms.
   No maker's CAD file, mesh, drawing or photograph is committed or published. A dimension read from a maker's page
   is cited with its URL and date.

## Consequences

- `cad/` has a third folder: `parts/` (printed), `coupons/` (test prints), `bought/` (models of what is bought).
  `cad/build.py` does not build `bought/`: nothing there is printed, and a rail is longer than 250 mm.
- The manifest's schema stays 1 and gains two optional fields: `parts[*].model` and `instances[*].turns`
  (`with` an axis, `mm_per_turn`, `about` a direction, `through_mm` a point). A reader that ignores them draws what
  it drew before, plus the meshes.
- `placeholder` no longer implies "no mesh". Two tests said so and were changed (`cad/tests/test_assembly.py`,
  `demo/tests/test_assembly_page.py`).
- The static interference check now runs on the real rail section against the printed seats. It passes, with the
  seat's rib 0.1 mm clear of each side of a 6.0 mm slot (the seats were drawn for 6.2).
- A real outline shows what a box hid. The first family already did (finding T-0127): none of the three motors has a
  drawn place for its shaft, pulley or coupler.
- The remaining families are listed in finding T-0127 with the source of each one's dimensions and a proposed task.
- **Judgment call.** Option A against B or C. To switch a family to a maker's file later: add a fetch-and-convert job
  and swap that family's `build()`; the manifest, the page and the tests do not change, because they read meshes.
  What would make us revisit: a part whose shape cannot be written from its drawing in a session (a populated
  control board comes closest; it is planned as an outline, its holes and its connectors as blocks), or Tyler
  wanting more surface detail than decision 2 gives.
