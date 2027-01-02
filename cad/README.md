# `cad/` — printed parts as code

Every printed part of Card Catalog is a small Python program here. Nothing is drawn by hand: the print files are
built from these sources, and CI rejects any part that would not fit the printer. Tool choice and reasons:
`docs/decisions/ADR-0004-cad-toolchain.md`.

## Layout

| Path | What |
| --- | --- |
| `parts/*.py` | One file per printed part. Files starting with `_` are shared helpers, not parts |
| `coupons/*.py` | Test prints that measure the printer, not machine parts. Same rules as parts; own lock file `coupons/manifest.lock.json`. Built into `out/coupons/` |
| `bought/*.py` | Models of bought parts as they really are, from their datasheets (ADR-0026). Not printed, so `build.py` does not build them; `assembly.py` gives the manifest's bought parts these shapes |
| `build.py` | Builds every part, checks it, writes print files, then the blueprint files below and runs the assembly's checks |
| `assembly.py` | Where every instance of every part sits in the MVP wall, stated once. Writes `out/blueprint/assembly.json` and one web mesh per drawn part (`out/blueprint/meshes/*.glb`) for the 3D demo (ADR-0017). `--check` fails on two static parts sharing volume or a pocket that is not where the twin says |
| `print_set.py` | The print plan `release/print/print-plan.md`: which filament, how many, on which plate, what waits. `--write` after any change to a part; `--pack` lays the print files out as the plan says (CI's artifact `print-set`) |
| `print_slice.py`, `sliced.json` | Grams and minutes of every piece and plate from Bambu Studio, run by the workflow `print slice` (started by hand); a piece changed since keeps a scaled figure, marked ~ |
| `manifest.lock.json` | Recorded size, volume and mesh fingerprint of every part. Committed |
| `out/` | Build output: `<part>.step`, `<part>.stl`, `<part>.3mf`, `manifest.json`. Not committed |
| `tests/` | Tests of the pipeline itself, including a deliberately oversize part |
| `requirements.txt` | Pinned tool versions |

## Build

```sh
pip install -r cad/requirements.txt pytest   # about 2 minutes, about 900 MB
python3 cad/build.py                          # builds cad/parts into cad/out, then the blueprint and all of its checks
python3 -m pytest cad/tests -q                # checks the pipeline and the assembly (about 15 minutes)
CAD_BUILD_OUT=cad/out python3 -m pytest cad/tests/test_build.py -q   # the pipeline's tests alone, on the build just made (T-0316)
python3 cad/build.py --keep-solids /tmp/solids && CAD_BUILD_OUT=cad/out CAD_BUILD_SOLIDS=/tmp/solids python3 -m pytest cad/tests -q   # all, as CI does: only what compares two builds builds again (T-0598)
python3 cad/assembly.py --check               # blueprint files and their checks only, without the print files
python3 cad/build.py --parts cad/coupons --out cad/out/coupons --lock cad/coupons/manifest.lock.json   # test coupons
```

No display, GPU or Docker is needed. In an agent session, install into a virtual environment
(`python3 -m venv .venv && .venv/bin/pip install …`).

## Writing a part

```python
# cad/parts/my_part.py
from build123d import Align, Box

LENGTH = 120.0  # mm; say where each number comes from, with an evidence tag

def build():
    return Box(LENGTH, 20, 10, align=(Align.CENTER, Align.CENTER, Align.MIN))
```

Rules, all enforced by `build.py`:

1. The file defines `build()` and it returns **one valid solid**.
2. The part is modelled **the way it prints**: Z up, lowest face on Z = 0.
3. The part is **at most 250 mm on each of X, Y and Z** as modelled. Split larger parts into pieces.
4. Its geometry matches `manifest.lock.json`. After an intended change run
   `python3 cad/build.py --update-lock` and commit the lock file with the part, so the review shows what moved.
   Then `python3 lanes/qa/overhang_scan.py --write --stl cad/out` and `python3 cad/print_set.py --write`; CI fails when either page is stale.
5. A new part gets a place on a plate (`PLATES` in `print_set.py`) and a line in `lanes/bom/build_bom.py`; a bench part the machine does not hold also goes into `NOT_IN_THE_WALL` (`assembly.py`) and `not_machine_parts` (`demo/blueprint.json`). A part that must not be printed
   before something is known gets a row in `WAITS`; whoever settles it takes the row out.

A design of several pieces that must fit each other keeps its geometry and its fit checks in one file and adds a
one-line part file per extra piece (see `parts/bin_shell.py` and `parts/bin_*.py`); `build()` may raise if a check fails.

Keep units in millimetres, dimensions as named constants at the top of the file, and no randomness or
dates in geometry: the same source must always give the same part.

## What CI does

`.github/workflows/cad.yml` runs on every pull request that touches `cad/`: installs the pinned tools, runs
`build.py` (which runs the retriever's clearance checks, by building `parts/retriever_envelope.py`, and then the
assembly's checks: **no two static instances share volume, every pocket is where the twin says, every part file has a
row in the manifest, the meshes total under 10 MB**), runs the tests (which build all parts once more and compare the two), proves once more that the oversize fixture is rejected, and attaches the print
files to the run as the `print-files` artifact (and, laid out by filament with the plan, as `print-set`) and the demo's meshes and manifest as the `blueprint` artifact.

## The assembly manifest

`assembly.json` lists parts (printed or bought; `designed` with a mesh, or `placeholder` with only a box), instances
(part, module, position, rotation, which axes carry it), the four axes, the 36 grid positions, and totals. A part
that ADR-0016 names but nobody has drawn is a placeholder; one with no drawn seat has `"position_mm": null` and is
listed without being placed. When you draw a part, add it to `assembly.py` in the same pull request and delete its
placeholder row: the demo draws only what the manifest holds. **This is enforced**: every file in `parts/` must give the
manifest a part (through its `print_file` or its `source`), or be named in `NOT_IN_THE_WALL` in `assembly.py` with the
reason it is not in the wall (today the pocket study and the sample tray). `build.py` fails otherwise.

The retriever is the envelopes of `parts/retriever_envelope.py` (T-0068), registered by `RETRIEVER` in `assembly.py`
under the ids the blueprint already used: 19 solids at the reference pose, each with the axes that carry it (cart `X`;
lift carriage, motor and beam `X Z`; head `X Z Y`), `fidelity: designed` because their places are checked at every
position the machine uses, and `"envelope"` naming the box they come from. An envelope is the box a real part must
stay inside, not its shape: its mesh is see-through amber. When a part is drawn (the head, T-0060) or a bought one
modelled (ADR-0026), it replaces its envelope. If `retriever_envelope.py` gains or loses an envelope, `assembly.py`
refuses to build until `RETRIEVER` names it. After any change here, run `python3 demo/cad_sync.py` and commit
`demo/cad_positions.json` (the demo workflow fails while it is stale). Frame and mesh convention are at the top of
`assembly.py` and repeated in the manifest.

## Bought parts (ADR-0026)

A bought part is drawn as it really is: `bought/vslot2020.py` is the 2020 V-slot section, `bought/nema17.py` the
17HS19-2004S1 stepper as two bodies (frame and shaft). Every dimension is a constant with its evidence tag; what no
page states is `[assumed]` and named. `bought.dress()` (called by `assembly.py`) puts a model into the box the
manifest already states for the part and fails if it does not fill it, so **a model never moves a part**. The part
gains a `model` block; a shaft's instance gains `turns` (which axis turns it, and how many millimetres per turn,
read from `simulation/klipper/config/machine.cfg`). `fidelity` keeps its meaning: it says whether the part's seat is
drawn and checked, not whether its shape is real. The rails are `designed`, so the interference check runs on
their real section against the printed seats; the lift and reach motors and the mast
are seated at the retriever's envelopes (T-0112); the track motor stays `placeholder` until T-0089 seats it.

**Every bought part names its row of the parts register in `model.bom_id`, and only there** (T-0453): `cad/tests/test_bought_rows.py`
fails without it, and the order point (`meta/order_point.py`, OP-4 and OP-8) reads nothing else. Stock the builder cuts, a cable along
its route and the gantry plate are drawn where their seat is, under `parts/`; `bought.drawn_model()` gives those their block.
A bought part whose size is known but which nothing holds yet is a `placeholder` with a model (the lens's film). Parts full of small
holes are meshed coarser (`COARSE_TOL` in `assembly.py`), or the page passes its 3 MB.

To add a model: write `bought/<model>.py` from the datasheet, name the manifest parts it dresses in
`bought/__init__.py`, add its sizes to `tests/test_bought.py`. To use one in a printed part's fit check, import it:
`from bought import nema17`.

## What this does not check yet

Overhangs, supports, print time, filament use and fit tolerances. Those need a slicer step and real test
prints; see the proposed next tasks in `lanes/cad/findings/T-0012.md`.
