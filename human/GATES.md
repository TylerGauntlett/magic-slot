# Gates

Tyler decides these. An agent ticks one only on his explicit say-so. Ticking a gate opens the next phase's tasks.

- [x] **G0** — architecture approved 2026-12-01 (`docs/REQUIREMENTS.md`, `docs/ARCHITECTURE.md`)
- [ ] **G1** — all lane architecture records approved; bench parts order approved
- [ ] **G2** — interfaces frozen
- [ ] **G3** — bench proof accepted
- [ ] **G4** — MVP works end to end
- [ ] **G5** — release

## Lane architecture records

A lane is not complete until its record is ticked here. Agents tick one only on Tyler's explicit say-so.

- [ ] **L-sys** — `lanes/sys/RECORD.md`
- [ ] **L-mech** — `lanes/mech/RECORD.md`
- [ ] **L-cad** — `lanes/cad/RECORD.md`
- [ ] **L-elec** — `lanes/elec/RECORD.md`
- [ ] **L-fw** — `lanes/fw/RECORD.md`
- [ ] **L-sim** — `lanes/sim/RECORD.md`
- [ ] **L-vision** — `lanes/vision/RECORD.md`
- [ ] **L-app** — `lanes/app/RECORD.md`
- [ ] **L-bom** — `lanes/bom/RECORD.md`
- [ ] **L-docs** — `lanes/docs/RECORD.md`
- [ ] **L-qa** — `lanes/qa/RECORD.md`

## G0 decisions (Tyler, 2026-12-01)

1. **MVP scope: the 3 × 2 wall.** A single block would need a redesign to prove modularity, so the MVP
   and the released guide cover the default 3-wide × 2-high wall.
2. **Retrieval speed:** minutes per card is acceptable for the MVP; revisit on bench data.
3. **Concept:** stacked-pocket wall with one suction picker (spec v0.3) approved as the baseline.
4. **Budget:** no ceiling; choose reasonably cheap parts where possible.
5. **Autonomy:** the entire repo is agent-owned.
