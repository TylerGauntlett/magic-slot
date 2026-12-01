# ADR-0004: Code-CAD toolchain and build pipeline

Status: Accepted (synthesizer review, 2026-12-01; incremental)
Lanes affected: cad, mech, sim, sys
Tier: incremental (synthesizer accepts). It changes no headline decision in `lanes/cad/RECORD.md`.

## Context

Every printed part must be text in git that an agent can write without a screen, that CI can turn into print
files, and that is rejected automatically if it will not fit the Bambu Lab A1 (design limit 250 mm per axis,
`CLAUDE.md`). Task T-0012 named four candidates. Each was run headless in an agent session on 2026-12-01
(x86_64 Linux, Python 3.13, 2 cores, no display) on the same test part: a one-pocket card tray with filleted
corners, a pocket and four holes. "This session" below means run R-20261201-2023-worker; the scripts and raw
output are summarised in `lanes/cad/findings/T-0012.md`.

## Options

| Option | For | Against | Cost |
| --- | --- | --- | --- |
| **build123d 0.13.0** (Python, OpenCascade kernel) | `pip install` works in an agent session and in CI [measured: this session; CI run 46738931602]. Exports STEP, STL and 3MF; the STEP read back with identical volume, the 3MF read back as one manifold body [measured: this session]. Binary STL is byte-identical between two local builds and between this session and GitHub's runner [measured: this session; CI run 46738931602]. Has joints (rigid, linear, revolute and others) and boolean intersection, so travel sweeps and interference checks are a few lines of Python [measured: this session]. Plain Python: named constants, functions, loops, tests. | Young: 0.x, 15 releases on PyPI [verified: https://pypi.org/pypi/build123d/json, 2026-12-01], so the API can still move; we pin the version. Import takes 2–6 s [measured: this session]. No motion study or URDF export of its own. | Free (Apache-2.0). 890 MB installed [measured: this session] |
| CadQuery 2.8.0 (Python, same kernel) | Same kernel, same export formats, same geometry: identical bounding box and volume to build123d on the test part [measured: this session]. Older project with more examples in the wild. Has a constraint solver for assemblies. | Install took 4 min against 2 min 11 s and 1.7 GB against 890 MB [measured: this session]. Fluent "select a face, then work on it" chains (`.faces(">Z").workplane()…`) depend on selector strings that silently pick a different face when geometry changes, which is the kind of error an agent cannot see without a screen [assumed: judgement from writing both versions of the test part]. | Free (Apache-2.0) |
| OpenSCAD (own language, mesh output) | Smallest (11 MB as WebAssembly) and fastest (0.1 s for the test part); STL output byte-identical between runs [measured: this session]. Very widely documented. | **No STEP export**: asking for `.step` fails [measured: this session], so no exact geometry for `mech`, `sim` or anyone opening the part in another CAD tool. Curves are facets set by `$fn`. No fillet operation; the test part's rounded corners had to be rebuilt as an offset 2D outline. No way to ask a model its own size from inside the language, so the size check has to parse the mesh afterwards. The native program could not be installed in the agent session (not in the package index); only an unofficial WebAssembly build of a 2025-01-19 development snapshot ran, and its 3MF export crashed [measured: this session]. | Free (GPL) |
| SolidCraft 0.53.0 (Rust CAD application with CLI, MCP server and Python driver) | On paper it covers what the others lack: its Python bindings expose commands for joints, joint drive and limits, interference (static and over a motion study), dynamic simulation, STL / STEP / 3MF export and **URDF export** [measured: static read of the `solidcraft` 0.53.0 wheel from PyPI, this session — 1,117 command methods; nothing was executed]. | **Not run**: the engine is a 100–250 MB binary downloaded from the project's GitHub releases [verified: https://pypi.org/project/solidcraft/ package description, 2026-12-01], and this session's GitHub access is limited to this repository, so the download was not attempted. Very fast-moving: five releases in the four days 27–30 Nov 2026 [verified: https://pypi.org/pypi/solidcraft/json, 2026-12-01], so a pinned version ages quickly and file formats may shift. A design is a document driven by commands, not source code; whether that document is diff-friendly text and rebuilds identically is untested. Depends on a new, in-house geometry kernel that a third-party write-up describes as still under development [verified: https://smartscope.blog/en/blog/solidcraft-try-free-open-source-3d-cad-your-2026/, 2026-12-01]. | Free (MIT or Apache-2.0) |

## Decision

Printed parts are written in **build123d, pinned to 0.13.0** (`cad/requirements.txt`). One Python file per part in
`cad/parts/`, each defining `build()` that returns one solid in print orientation. `cad/build.py` builds every
part to STEP, STL and 3MF, and fails if any part is invalid, is not sitting on Z = 0, exceeds 250 mm on any axis,
or differs from the recorded geometry in `cad/manifest.lock.json`. The GitHub Actions job `cad` runs the build and
its tests on every pull request that touches `cad/`. Assemblies, clearance sweeps and interference checks are also
done in build123d until SolidCraft has actually been run; SolidCraft stays a candidate for the `sim` lane's
motion study and URDF export only, and is not on the path to print files.

## Consequences

- `cad/` is the only place printed geometry is defined. Dimensions shared with other lanes should come from one
  place (ICD-01) and be imported by part files, not retyped.
- Changing geometry means the lock file changes in the same pull request, so reviewers always see that a part's
  size or volume moved. Upgrading build123d or its kernel will change mesh hashes and needs a pull request of its own.
- The size check uses the axis-aligned box of the part as modelled. A long part that would only fit diagonally on
  the bed is rejected; that is deliberate (simple rule, no surprises at the printer).
- The check proves a part fits the build volume. It says nothing about supports, overhangs, print time or
  tolerances: those need a slicer step and bench prints (proposed as next tasks).
- STEP and 3MF files carry timestamps and ids, so only the STL hash is used to detect changes.
- Revisit if: build123d 0.13 cannot model something `mech` needs (gear teeth, rack profile) without heavy
  workarounds; or SolidCraft, once run, proves stable enough to replace hand-written assembly checks.
- ADR-0007 cites SolidCraft at `github.com/bherbruck/solidcraft`. The PyPI package and the third-party write-up both
  point to `github.com/tangency-labs/solidcraft` instead; ADR-0007 should be corrected or the difference explained.
