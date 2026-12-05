# Inbox — `bom`

The synthesizer routes other lanes' findings here. Newest first.

- from T-0021: tools the builder must buy need `S-` IDs and fasteners need IDs before an assembly step may name them → see `lanes/docs/findings/T-0021.md`
- from T-0068: the retriever envelope uses typical sizes for the T8 nut, coupler, V-wheel, pulley and shaft, all `[assumed]`, no lookup made; the pulley and shaft decide a clearance. T-0077 verifies them → see `lanes/cad/findings/T-0068.md`
- from T-0072: `human/bench/B-002-pick-rig.md` line 80 puts the lift's home switch at the bottom; ADR-0020 puts it on the beam at the top (T-0090 corrects the request) → see `docs/decisions/` ADR-0020
- from T-0084: the blueprint panel's cost figure includes optional rows of `bom.csv` → see `lanes/sim/findings/T-0084.md`
- from Tyler (2026-12-04, human-assist): he owns a CanaKit Pi 4 4 GB starter kit and a Freenove RFID starter kit. S-001, S-028 and S-029 are struck from O-001; mark them owned in `build_bom.py` (the register still lists them `if-not-owned`) → see `human/orders/order-01-bench.md` "Tyler's notes"
- from T-0023: a 2020 rail of about 750 mm is unverified (conflict 2, T-0077); three tray switches would use the spares of the S-015 switches, and O-001 buys only two → see `docs/interfaces/README.md`
- from T-0033: unpriced lines the elec report names: barrel-plug adapter (S-033 is in O-001), USB cable, cable chain, light regulator, labels; the Pi supply has a cheaper verified listing ($8.74, finding T-0053) → see `lanes/elec/findings/T-0033.md`
- from T-0022 (your own): `build_bom.py --check` is not wired into a workflow; nine parcels for $320 of parts wants a consolidation pass before the MVP order → see `lanes/bom/findings/T-0022.md`
- from ADR-0017 (Tyler, 2026-12-04): **the demo is the project's blueprint**: direction and outcome for every lane. A headline decision is not done until the blueprint shows it. Bought parts appear in the blueprint from the assembly manifest; keep part IDs identical to the BOM → see `docs/decisions/ADR-0017-demo-is-the-blueprint.md`
- from T-0064: rails (2020 at 750 mm), a 240 mm column, a T8 screw near 182 mm, a 10 mm cable chain and three more D2F switches need prices and stock by lookup; the PU tube's rated bend radius needs its datasheet (T-0077) → see `docs/decisions/ADR-0016-bin-module-mechanics.md`
- from T-0065: one new item, the window pane (clear PETG print or 1.5 mm clear sheet), five per MVP wall; first print list: 5 storage bins, 1 input/output bin, 3 trays, 6 back panels, 3 lids, 3 bases, 4 keys → see `lanes/cad/findings/T-0065.md`
- from ADR-0015 (Tyler, 2026-12-04): the machine is **enclosed, stackable tissue-box bins** with the track and retriever inside a back corridor, and **feed / retrieved piles under openings on top**. Rail and mast parts may change with T-0064; keep O-001 to bench parts only → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0014 (2026-12-04): judgment calls C-02 ship to the **US, 120 V, Type A plug**; C-03 **include** the comparison arm as an optional line; C-05 **two wall plugs**; C-08 add **digital calipers** (optional line) to the order. T-0022 names its order proposal **O-001** and lists it in `human/REVIEW.md` → see `human/REVIEW.md`
- from T-0002: RK-26 collects the supply problems T-0022 has to solve; → see `lanes/sys/findings/T-0002.md`
- from T-0013: calipers are needed for B-003 and B-004. → see `lanes/cad/findings/T-0013.md`
- from T-0017: nothing changes. → see `lanes/vision/findings/T-0017.md`
- from T-0050: bought parts are `S-nnn`, not `B-nnn`; → see `lanes/sys/findings/T-0050.md`
- from T-0051: nothing to order. → see `lanes/mech/findings/T-0051.md`
- from T-0053: nothing to add for the recommended option. → see `lanes/elec/findings/T-0053.md`
- from T-0054: add M-01a, M-01b, M-01c (£31.62, UK supplier already used for three vacuum items). → see `lanes/mech/findings/T-0054.md`
- from synthesizer: ID clash to fix in T-0050: B-001 labels bought items P-01 to P-09 although `P-xxx` means printed, B-002 uses V-xx/M-xx/E-xx, and `B-xxx` is both the bench-request prefix and this lane's bought-part prefix → see `lanes/bom/LANE.md`
- from T-0016: bench order proposal needs both camera modules, a 5 V high-CRI LED strip (check its cut interval first) and a USB supply; one shop was sold out of the standard module → see `human/bench/B-001-recognition-bench.md`
- from T-0014: four verified lines (board, 3 motors, 24 V adapter, Pi supply; $120.65) plus four unpriced accessories; the GST90A24-P1M adapter is discontinued-but-stocked and needs a named substitute → see `docs/decisions/ADR-0005-controller-and-power.md`
- from T-0011: add 700 mm and 500 mm 2020 V-slot, V-wheel carriages, GT2 belt and pulleys, 400 mm T8 screws in 8 mm and 2 mm lead, anti-backlash nut; belt, idler, nut and 2 mm screw prices were not verified → see `docs/decisions/ADR-0003-axes.md`
- from T-0010: B-002 vacuum parts V-01 to V-10 with verified prices; the V-10 splitter is unsourced until pump ports are measured; suppliers are split US/UK and should be re-sourced for Tyler's country once Q-002 is answered (assume US and tag it until then) → see `human/bench/B-002-pick-rig.md`
- from T-0001: no price in the project was verified before today; the spec's US$110–160 estimate was for one block, not the 3 × 2 MVP → see `docs/evidence-audit.md`
- from T-0067: verify the 2020 slot width (6.2 mm) and lip (1.8 mm) the rail seats assume (added to T-0077). Nine printed clips, no fasteners in the shell. About 7.1 kg of PLA if printed solid `[assumed]`; real mass needs the slicer → see `lanes/cad/findings/T-0067.md`
- from T-0066: RK-26 now retires through T-0077 then T-0086 → see `lanes/sys/findings/T-0066.md`
- from T-0030: the MVP (stage 3) order is not started and must not be placed before B-002 passes → see `lanes/sys/findings/T-0030.md`
- from T-0037: (own lane) the register still lists S-001, S-028 and S-029 as if-not-owned though Tyler owns them (added to T-0086); the machine roll-up is T-0102 → see `lanes/bom/findings/T-0037.md`
- from T-0103: the blueprint draws 8 springs S-016, 2 gantry kits S-024 and 7 switches against 2, 1 and 2 in the register, and there are no rows for motors, mast, screw, rails, belts, pulleys, idlers, chain, regulator, USB cable or beam. **A new register row now needs an entry or exclusion in `demo/components.json` or the `demo` check goes red** (T-0086) → see `lanes/demo/findings/T-0103.md`
- from T-0090: B-002 stage 2 names S-020, S-023, S-026 and F-001 with no register row; S-019 retired; no 5 V lead in O-001; S-035 probably not needed (T-0077, T-0086) → see `lanes/qa/findings/T-0090.md`
- from T-0079 and T-0106: rails are drawn 808 mm, not about 750; the top guide rail and track rail need `S-` IDs and a verified slot (T-0077) → see `lanes/cad/findings/T-0079.md`
- from Tyler (R-20261204-2310-human-assist): (from Tyler's decision of 2026-12-04, not T-0082) he places one order, after the design is integration tested and the plans are final: O-002 is written as a parts list, never as a request for approval; see T-0119, T-0120 and the amended T-0086 → see `human/orders/order-01-bench.md`
- from T-0093: the 2020 rail's second moment (6,900 mm⁴) is `[assumed]`; the top guide rail's stiffness breaks below 1,900 mm⁴: look it up with the rail's other dimensions (T-0077) → see `lanes/mech/findings/T-0093.md`
