# Gates

Tyler ticks these. Agents never do. Ticking a gate opens the next phase's tasks.

- [ ] **G0** — architecture approved (`docs/REQUIREMENTS.md`, `docs/ARCHITECTURE.md`)
- [ ] **G1** — lane concepts approved; bench parts order approved
- [ ] **G2** — interfaces frozen
- [ ] **G3** — bench proof accepted
- [ ] **G4** — MVP works end to end
- [ ] **G5** — release

## G0 packet — what to decide

1. **MVP scope.** Recommended: the MVP and the released guide cover the single-block machine
   (about 400 cards nominal), built with the final joints so it becomes block one of the wall;
   the 3 × 3 wall for 4,000 cards is an expansion guide afterwards. Alternative: hold the release
   until the 3 × 2 default wall is built. Answer:
2. **"Reasonably fast" retrieval.** The spec plans on several minutes per single card and a long
   unattended job for a full decklist. Is that acceptable for the MVP, with speed revisited on bench data? Answer:
3. **Concept.** Approve the stacked-pocket wall with one suction picker (spec v0.3) as the baseline? Answer:
4. **Budget ceiling for bench parts** (recognition bench + pick rig), so G1 can propose an order inside it. Answer:
5. **Autonomy.** OK for the synthesizer to merge agent PRs that touch no human-owned file? Answer:
