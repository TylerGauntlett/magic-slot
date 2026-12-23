# ADR-0007: Simulation stack

Status: Decided by the sim report (`lanes/sim/RECORD.md` decision 1, T-0046): it says which rows stand and which are left out. This file is the starting proposal it was decided from (noted by T-0096)
Lanes affected: all
Tier: incremental. The headline version goes in `lanes/sim/RECORD.md` for Tyler.
Note 2026-12-23 (T-0173): SolidCraft's source is github.com/tangency-labs/solidcraft, not the address cited in the table
[verified: https://pypi.org/pypi/solidcraft/json, 2026-12-23]. It was run in CI (T-0056): it works, and it is not adopted
(`lanes/cad/findings/T-0056.md`). Assemblies stay in build123d.

## Context

Agents cannot touch hardware, and Tyler's bench time is the bottleneck. A simulated machine lets lanes
integrate continuously and reserves bench tests for what only physics can answer.

Probed in an agent session on 2026-12-01 [measured: this session]: x86_64 Linux, Python 3.13, 2 cores, 7 GB RAM;
`pip install build123d mujoco` works (build123d 0.13.0, MuJoCo 4.1.0; boolean intersection and a physics step both ran);
the Docker client is installed but **no Docker daemon is running**; GitHub (clone, release downloads) is reachable;
QEMU, OpenSCAD, Blender, slicers and KiCad are not installed.

## Proposed layers

| Layer | Question it answers | Candidate tool | Runs in agent session | Runs in CI |
| --- | --- | --- | --- | --- |
| Geometry and assembly | Do parts fit the A1, fit each other, and clear each other across full travel? | Code-CAD (build123d) for parts; **SolidCraft** CLI/MCP as a candidate for assemblies, joints, motion studies and interference checks [verified: https://github.com/bherbruck/solidcraft README, 2026-12-01 — "early but usable for simple parts", 0.x] | yes (pip) / to be tested (SolidCraft) *[2026-12-06, T-0056: run in CI, works, not adopted]* | yes |
| Printability | Print time, filament, supports per part | A slicer CLI (to be chosen) | to be tested | yes |
| Motion controller | Does the real Klipper config and every macro load and run? | Klipper batch mode, and Klipper against a simulated MCU [verified: https://www.klipper3d.org/Debugging.html, 2026-12-01]; `virtual-klipper-printer` container with Moonraker for CI [verified: https://github.com/mainsail-crew/virtual-klipper-printer, 2026-12-01] | native build only (no Docker) | yes (container) |
| Machine twin | Given motion commands, where is every card? | Custom Python model of pockets, picker, cup, switches, with fault injection (double pick, missed pick, jam) at configurable rates | yes | yes |
| Rigid-body dynamics | Axis timing, loads, lift drop on power loss | MuJoCo, fed from CAD (URDF export is a SolidCraft feature to test) | yes (pip) | yes |
| Camera | What does the camera see? | Synthetic renders of Scryfall images with perspective, blur, glare, exposure; later replaced by real B-001 photos | yes | yes |
| Service on the Pi | Does the software install and run on Pi OS? | Service runs natively behind hardware adapters (camera, motion); arm64 container build and test under emulation in GitHub Actions. No full Pi board emulation: camera and GPIO would be faked anyway. | adapters only | yes |
| End to end | Intake N cards, retrieve a decklist: does the catalog match the twin? | pytest suite driving the real service against all of the above | yes | yes |

## What simulation will not be trusted for

Suction seal, card-to-card friction and static cling, curled cards, printed tolerances, rack backlash, lighting on
real card stock. For these the twin uses parameters measured in B-001, B-002 and B-003, and until those exist
its rates are `[assumed]`. A passing simulation is required before a bench request; it is never a replacement for one.

## Consequences

- Every lane's deliverable needs a simulated counterpart at its ICD boundary (hence hardware adapters in `app`, `vision`, `fw`).
- Bench results become twin parameters, so the twin gets more truthful with each test.
- SolidCraft is young; if it fails the headless evaluation in T-0012, assemblies stay in build123d and nothing else changes.
