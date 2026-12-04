# Lane report — `cad`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

Written by R-20261204-0805-worker-cad (T-0032). Decisions 1 and 2 rest on T-0065, merged as pull request #45.

> **Changed since this report was written (R-20261204-0814-synth, 2026-12-04).** ADR-0016 (mechanics, T-0064)
> merged the same day and changes what is described below:
> - **A level is 100 mm, not 90.** The bins on `main` are already 101.6 mm tall as printed; the MVP wall is about
>   273 mm high, not 253.
> - **The wall gains a 120 mm lift tower at its left end and a 50 mm cap at its right**: about 818 mm wide, not 648.
>   These close the corridor's open ends. They are not drawn yet.
> - Bin sides are to be open above the pocket walls, and the track moves into the base.
>
> Task T-0067 draws these and rewrites decisions 1 and 2. Until it merges, read the sizes below as the earlier design.

## Summary

This lane turns the machine into printable parts, written as code and built by CI into print files that are rejected
if they would not fit the A1. The toolchain is chosen and running, a tolerance test print is waiting on the bench
(B-003), the card pocket's mouth is fitted, and the enclosed bin of ADR-0015 is drawn as eight pieces. **Nothing has
been printed**: every fit in every part is `[assumed]`. Look first at decision 1: the bin you asked for could not
keep its own rear wall, so the back of the machine is a row of separate panels.

## Headline decisions

### 1. Overall form of the finished machine

Chosen: closed, stackable bins on a base, under an unbroken lid, with the track and retriever in a corridor behind the
pockets (your direction, ADR-0015). Side view of one column, front on the left:

```
        ┌───────────────────────────────┐  lid: one flat plate, 216 × 250 mm
        ├──────────────────────┐        │
 trays ◀┤  input/output bin    │corridor│◀ back panel (separate piece)
        ├──────────────────────┤ 50 mm  │
 window ┤  storage bin         │        │◀ back panel
        ├──────────────────────┴────────┤
        │  base: pump, valve, boards    │  70 mm
        └───────────────────────────────┘
          197 mm bin body       250 mm overall
```

| | Value | Tag |
| --- | --- | --- |
| Footprint of the MVP wall (3 bins wide) | 648 × 250 mm | [derived] 3 × 216; depth is 3 + 194 + 50 + 3 |
| Height of the MVP wall (2 bins high) | 253 mm: base 70, two bins of 90, lid 3 | [derived] from `simulation/twin/params.py`, all [assumed] |
| Largest printed piece | 216 × 250 × 71.6 mm (base) | [measured: `cad/build.py`, PR #45] |

Two things differ from the concept sketched in ADR-0015, both forced by geometry:

- **The rear wall is separate back panels, one per bin.** The mast travels the full width and stands the full height,
  so it sweeps the whole corridor; nothing can join a bin to a wall behind it. Base and lid hold the panels.
- **The corridor's two ends are still open.** An end cap is a proposed task; until it is drawn the machine is not
  closed at its left and right ends.

Why: it is what you asked for; the changes are the smallest that make it buildable. Evidence: finding T-0065,
assembly checks in `cad/parts/bin_shell.py`. Judgment call? The form is yours; the back panel is a judgment call.

### 2. Bin shape and how the wall grows

Chosen: one bin is a 3 × 2 block of card pockets, 216 mm wide, 197 mm deep, 90 mm per level, each pocket holding
100 cards. Two variants: the storage bin (front window) and one input/output bin (three pull-out trays for feed,
retrieved and reject piles).

| How it grows | Joint | Tag |
| --- | --- | --- |
| Upward | Tongues on a bin's top edge enter grooves under the next bin or the lid; a small bead snaps in as the latch. No screws | [assumed] fits; not printed |
| Sideways | Bins touch; neighbouring bases are tied by two printed bow-tie keys per seam. Pocket spacing stays 72 mm across bins | [assumed] |
| Corridor | Add a back panel behind each new bin; the lid goes on last and holds them | [assumed] |

The pocket inside is 64.9 × 90.3 mm for a 63.5 × 88.9 mm card, with a 2.5 mm funnel at its mouth; that fits the
72 × 97 mm spacing only while the gap around the card stays at or under 0.7 mm per side `[measured on the built
solid: finding T-0057]`. A tray slides 97 mm out of the front so the whole pile is outside the machine; it hangs on
two runners that reach into the pocket behind.

Why: one bin shape, no fasteners, and every piece fits the printer without splitting. Evidence: findings T-0057 and
T-0065. Judgment call? Yes: see the table below.

### 3. Materials, number of distinct printed parts, print time and filament

Chosen: **PLA** throughout, PETG only where heat matters (near motors and the camera, RK-11); that list is not yet
drawn up. Eight distinct printed pieces so far; the pick head (T-0060) and photo station (T-0061) will add more.

| Piece | Per MVP wall | Solid volume each |
| --- | --- | --- |
| Storage bin | 5 | 430 cm³ |
| Input/output bin | 1 | 366 cm³ |
| Tray | 3 | 35 cm³ |
| Back panel | 6 | 58 cm³ |
| Lid | 3 | 161 cm³ |
| Base | 3 | 349 cm³ |
| Base key | 4 | 0.4 cm³ |
| Window pane (clear) | 5 | 7 cm³ |

Volumes `[measured: cad/manifest.lock.json, PR #45]`. Total about 4.5 litres if printed solid, which would be 5.6 kg
of PLA at 1.24 g/cm³ `[derived]`; real prints use infill and will be well under that. **Print time and real filament
use are not known**: no slicer runs in CI yet. Six bins and three bases are fifteen-odd large prints, so expect days
of printing, not hours `[assumed]`.

Why: PLA is the A1's default and the easiest to print accurately. Evidence: `human/REVIEW.md` C-09; finding T-0065.
Judgment call? Yes (C-09).

## Free to change without re-approval

- Every clearance and fit: card-to-pocket gap, tongue and groove, snap bead, runner play, key fit.
- Wall thicknesses, rims, ribs, chamfers, where tongues and keys sit.
- Whether the stack latch is a snap bead, screws or gravity.
- The window's size and position, and whether its pane is printed or cut from sheet.
- Tray internals: runner section, tail length, tab height, how it latches.
- Ports and mounts inside the base; how pieces are split into files; print orientation and settings.
- Corridor depth, while lid and base stay printable in one piece (50 mm is the most that fits 250 mm).

## Would need re-approval

- The machine no longer being closed bins that stack, or anything left exposed.
- The feed, retrieved or reject pile no longer coming out to you at the front.
- A change in bin footprint or level height that Tyler would see: pockets per bin, cards per pocket, 216 × 250 × 90 mm.
- A lid that is no longer unbroken, or bins that need tools or fasteners to stack.
- A printed piece that needs a printer larger than the A1, or a main material other than PLA.
- More than about a dozen distinct printed pieces for the whole machine.

## Supporting ADRs and findings

- `docs/decisions/ADR-0004-cad-toolchain.md` — build123d 0.13.0, one file per part, size and geometry lock in CI.
- `docs/decisions/ADR-0015-enclosed-modular-bins.md` — the enclosed form, trays, unbroken lid.
- `lanes/cad/findings/T-0012.md` — toolchain trial.
- `lanes/cad/findings/T-0013.md` and `human/bench/B-003-tolerance-coupon.md` — tolerance test print.
- `lanes/cad/findings/T-0057.md` — pocket mouth.
- `lanes/cad/findings/T-0065.md` — bin, tray, back panel, lid, base (merged, PR #45).

## What is proven, and how

| Claim | How it was shown |
| --- | --- |
| Parts build from source into STEP, STL and 3MF with no screen, identically in a session and on GitHub | CI job `cad`; STL hashes match the lock (finding T-0012) |
| A part over 250 mm, or one whose shape changed without the lock, is rejected | `cad/tests/test_build.py`, run by CI |
| A 2.5 mm lead-in fits the 72 × 97 mm pitch at 0.7 mm clearance; a card 3.0 mm off centre still enters | Measured on the built solid (finding T-0057) |
| Every bin piece is at most 250 mm and one valid solid | CI job `cad` on PR #45 |
| Bins stacked and side by side do not overlap and leave the corridor open; trays line up with the twin's feed, retrieved and reject pockets; an open tray clears the bin below | Checks inside `cad/parts/bin_shell.py`, run on every build (PR #45) |

Not proven by any of this: that printed parts fit, slide, snap or stay stiff. Only a print can show that.

## Judgment calls

| Call | Chose | Alternative | Cost to switch |
| --- | --- | --- | --- |
| Filament (C-09) | PLA; PETG only where heat matters | All PETG | Reprint; no design change |
| Rear wall | Separate back panel per bin | One tall panel per column | One part; bins unchanged |
| Bin side walls | Solid and thin (1.05 mm); the arm backs out to change bin | Open between bins, with end panels | One cut and one new part; faster moves, a single bin no longer closed |
| Joining bins sideways | Keys between bases only | Wider bins with their own joints | Changes pocket positions; twin and demo follow |
| Stack latch | Snap bead, no hardware | Screws, or gravity alone | Small; decide after a test print |
| Tray pile height | 1.8 mm higher than a storage pocket | Thin the floor under trays to match | One constant |
| Window | One pane over three slots onto the front row | No window | One block of code |
| Card clearance | 0.7 mm per side | 1.0 mm, with a 2 mm deeper bin | One constant; see finding T-0057 |

The six bin calls are detailed in finding T-0065.

## Waiting on the physical world

- **B-003, tolerance coupon** — can be printed now with nothing to buy. Until it reports, every clearance is `[assumed]`
  (0.2 to 0.7 mm depending on the fit) and no scale correction is applied.
- **B-004, measure cards** — until it reports, parts use a 63.5 × 88.9 mm card `[assumed]`.
- No order is needed by this lane. Filament for the full wall will be an order line once a slicer gives real figures.

## Missing decisions (each is a proposed task, not a question)

- Print time, filament and supports per piece: add a slicer step to CI (proposed in finding T-0012).
- Corridor end caps and base port plugs (proposed in finding T-0065).
- A test print of the bin joints: tongue and bead, runner in tunnel, key, thin side wall (proposed in finding T-0065).
- Which pieces are PETG (RK-11): decide once the pick head and photo station are drawn.
