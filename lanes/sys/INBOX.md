# Inbox — `sys`

The synthesizer routes other lanes' findings here. Newest first.

- from T-0020: RK-24 is answered as far as paper can; RK-12 has a pass number; the G4 packet can take TH-S1 to TH-S5 → see `lanes/qa/thresholds.md` section 8
- from T-0022: RK-26: supplier split, adapter lifecycle and the splitter are resolved; lead time (Opulo, about 2 weeks) and the unpriced lift-axis parts remain. **ADR-0012 has S-015 = spring, S-016 = switch; B-002 and the register have them the other way**: swap ADR-0012's two rows (T-0066) → see `lanes/bom/findings/T-0022.md`
- from T-0023: 14 cross-lane conflicts are listed with owners; `docs/ARCHITECTURE.md` no longer describes the machine (conflict 14, T-0066); T-0030 (your report) is now ready → see `docs/interfaces/README.md`
- from T-0033: ICD-02 must carry the trays-shut input and the sensor-to-Pi connection; the guide and firmware both read the wiring table from it → see `lanes/elec/findings/T-0033.md`
- from T-0075: put the per-pocket floor offset (trays 1.8 mm) in ICD-01 or ICD-03 → see `lanes/app/findings/T-0075.md`
- from ADR-0017 (Tyler, 2026-12-04): **the demo is the project's blueprint**: direction and outcome for every lane. A headline decision is not done until the blueprint shows it. Shared numbers shown in the blueprint must each have one owning lane (T-0084 fails the build otherwise) → see `docs/decisions/ADR-0017-demo-is-the-blueprint.md`
- from T-0058: **RK-14 is confirmed, not retired** (wrong printing reported confident for 9.2 % of real images); RK-17 can be closed; ICD-06 needs a result shape "name certain, printing one of these ids" (T-0066, and T-0023 for the ICD) → see `lanes/vision/findings/T-0058.md`
- from T-0059: ICD-03 needs `LIFT`, `GOTO_STATION` and fixed error strings that say whether the firmware shut down or only refused a command; the double-pick risk's mitigation is now repair at the place → see `lanes/app/findings/T-0059.md`
- from T-0064: ADR-0003 and ADR-0015 need pointers to ADR-0016; `docs/ARCHITECTURE.md` describes neither the lift tower nor the fixed beam (T-0066) → see `docs/decisions/ADR-0016-bin-module-mechanics.md`
- from T-0065: ADR-0015's concept section should record the separate back panel and the tray runners (T-0066) → see `lanes/cad/findings/T-0065.md`
- from synthesizer: ADR-0016 gives the wall depth as 244 mm; the drawn lid and base are 250 mm (3 + 194 + 50 + 3). T-0067 settles it; use its number in the ICD for the envelope → see `lanes/cad/findings/T-0065.md`
- from ADR-0014 (2026-12-04): questions no longer exist; contradictions are settled by a `sys` decision, recorded as a judgment call where it is a matter of preference → see `docs/decisions/ADR-0014-autonomous-lanes.md`
- from T-0002: no document keeps a pocket and capacity budget while three open changes each remove pockets (RK-25); → see `lanes/sys/findings/T-0002.md`
- from T-0003: the synthesizer's review step should say "do not merge unless the `validate task board` check is green". → see `lanes/qa/findings/T-0003.md`
- from T-0013: this PR edits two files outside the task's outputs: `.github/workflows/cad.yml` (one step, so CI builds the coupons and puts them in the `print-files` artifact — the o… → see `lanes/cad/findings/T-0013.md`
- from T-0017: for ICD-06, the confidence number is a ranking aid, not a probability; → see `lanes/vision/findings/T-0017.md`
- from T-0040: agent sessions cannot fetch third-party GitHub repositories (same limit as Q-004 for SolidCraft). → see `lanes/sim/findings/T-0040.md`
- from T-0041: the risk "double picks corrupt the catalog" should say that the damage spreads through later moves, and that the mitigation is three rules plus a re-verify operation,… → see `lanes/sim/findings/T-0041.md`
- from T-0051: T-0050 lists the 63 × 88 versus 63.5 × 88.9 contradiction. → see `lanes/mech/findings/T-0051.md`
- from T-0053: `docs/ARCHITECTURE.md` camera row and the "identify every card in transit" mitigation change if this is approved; → see `lanes/elec/findings/T-0053.md`
- from T-0054: nothing new, but note ADR-0003's ±0.75 mm budget adds up to 0.6 mm with no line for the card shifting on the cup or scattering on release. → see `lanes/mech/findings/T-0054.md`
- from T-0018: `docs/interfaces/` has its first ICD (ICD-05, Draft); T-0023 drafts the others around it → see `docs/interfaces/ICD-05-catalog-schema.md`
- from T-0015: ICD-03 should define fixed error strings and state that raw G-code is not part of the interface; axis naming X = track, Y = reach, Z = lift belongs in ICD-01; the architecture's "pick and place as macros" becomes "sequenced by the service" → see `lanes/fw/findings/T-0015.md`
- from T-0014: `docs/ARCHITECTURE.md` says "5 V buck for the Pi"; ADR-0005 proposes the official USB-C supply on its own plug (Q-005 asks Tyler) → see `docs/decisions/ADR-0005-controller-and-power.md`
- from T-0012: ADR-0007 gives SolidCraft's repository as `bherbruck/solidcraft`; the published package points to `tangency-labs/solidcraft`. Correct or explain → see `lanes/cad/findings/T-0012.md`
- from T-0011: `docs/ARCHITECTURE.md` Track and Lift rows and two risk rows change if the mech record (ADR-0003: belt on a bought rail, leadscrew lift) is approved → see `docs/decisions/ADR-0003-axes.md`
- from T-0010: `docs/ARCHITECTURE.md` pick-head row lacks peel posts, stack-height detection and the pump in the plinth → see `docs/decisions/ADR-0002-pick-head.md`
- from T-0001: fold into T-0002: retry the Magic Sorter FAQ and STL repository to close claims C-09, C-12 and C-20 → see `docs/evidence-audit.md`
- from ADR-0011: remote view from outside the home is new scope, a Want only if Tyler says yes to Q-007; `docs/REQUIREMENTS.md` is unchanged until then → see `docs/decisions/ADR-0011-remote-access-and-interop.md`
- from T-0019: add "first pull of a 100-card deck takes about 6 hours" to the risk register (T-0002) next to "Retrieval too slow", and say whether ADR-0001 option D (feeder per pocket) needs a paper study before G1; Q-008 asks Tyler whether overnight is acceptable → see `lanes/app/findings/T-0019.md`
- from T-0067: ICD-01 needs the front face at −3 mm, bin body 216 × 197 × 100, module 216 × 247 × 100 and MVP 818 × 247 × 273 (mech does it in T-0094); `docs/ARCHITECTURE.md` v1 quotes 244 mm (T-0097) → see `lanes/cad/findings/T-0067.md`
- from T-0073: ICD-06 section 3 is implemented, but `candidates` is a list of bare ids with the best guess first, not the objects ICD-06 line 47 describes; RK-14 can move to mitigated in the sample (T-0097) → see `lanes/vision/findings/T-0073.md`
- from T-0063: conflicts 1 and 3 are closed on the twin side; conflict 9 has data favouring one scratch pocket per level (a three-card dig takes 84 s against 125 s) → see `lanes/sim/findings/T-0063.md`
- from T-0037: the project has no cost for the finished machine; quote "at least about $380, incomplete", not the spec's $110–160 (T-0097) → see `lanes/bom/findings/T-0037.md`
- from T-0034: ICD-03's Verification section says 53 tests; the service has 60 and the twin 82 after T-0063 (T-0096) → see `lanes/fw/findings/T-0034.md`
- from T-0066: (own lane) the sys report's "architecture still describes the old machine" and "27 risks" lines are stale (T-0096); three risks and the T-0002 audit corrections are still to add (T-0097) → see `lanes/sys/findings/T-0066.md`
