# Inbox — `sys`

The synthesizer routes other lanes' findings here. Newest first.

- from T-0018: `docs/interfaces/` has its first ICD (ICD-05, Draft); T-0023 drafts the others around it → see `docs/interfaces/ICD-05-catalog-schema.md`
- from T-0015: ICD-03 should define fixed error strings and state that raw G-code is not part of the interface; axis naming X = track, Y = reach, Z = lift belongs in ICD-01; the architecture's "pick and place as macros" becomes "sequenced by the service" → see `lanes/fw/findings/T-0015.md`
- from T-0014: `docs/ARCHITECTURE.md` says "5 V buck for the Pi"; ADR-0005 proposes the official USB-C supply on its own plug (Q-005 asks Tyler) → see `docs/decisions/ADR-0005-controller-and-power.md`
- from T-0012: ADR-0007 gives SolidCraft's repository as `bherbruck/solidcraft`; the published package points to `tangency-labs/solidcraft`. Correct or explain → see `lanes/cad/findings/T-0012.md`
- from T-0011: `docs/ARCHITECTURE.md` Track and Lift rows and two risk rows change if the mech record (ADR-0003: belt on a bought rail, leadscrew lift) is approved → see `docs/decisions/ADR-0003-axes.md`
- from T-0010: `docs/ARCHITECTURE.md` pick-head row lacks peel posts, stack-height detection and the pump in the plinth → see `docs/decisions/ADR-0002-pick-head.md`
- from T-0001: fold into T-0002: retry the Magic Sorter FAQ and STL repository to close claims C-09, C-12 and C-20 → see `docs/evidence-audit.md`
