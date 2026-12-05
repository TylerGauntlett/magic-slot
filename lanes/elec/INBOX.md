# Inbox — `elec`

The synthesizer routes other lanes' findings here. Newest first.

- from T-0072: ICD-02's lift switch is now "on the beam" (homes upward, one switch, one input) → see ADR-0020
- from T-0035: T-0088 gets the station's constraints (125 mm depth, 143 × 82 mm view, about 130 mm width); the light wiring belongs to T-0087, not T-0052 → see `lanes/vision/RECORD.md`
- from T-0084: eight rows of ICD-02 carry no evidence tag and show as "concept" on the blueprint panel → see `lanes/sim/findings/T-0084.md`
- from T-0021: the guide's "no soldering" sentence waits on T-0087 → see `release/guide/STYLE.md`
- from Tyler (2026-12-04, human-assist): he owns a Freenove RFID starter kit; if its parts list confirms a breadboard power module, that is a candidate 5 V bench source for the light strip and comparison pump (T-0052). The Pi is a 4 GB board in a CanaKit case with a fan → see `human/orders/order-01-bench.md` "Tyler's notes"
- from T-0022 (T-0052): confirm the board's USB connector, Mini-B or Micro-B, before a cable is bought; choose the 5 V bench source for the light strip and the comparison pump and valve; GST90A24-P1M is active stock (1,351 at Mouser), so the "discontinued" worry in ADR-0005 and your report can go; the board is $35.95 at ZYLtech, not $44.99 → see `lanes/bom/findings/T-0022.md`
- from T-0023: **you own ICD-02**. Confirm or move the tray loop (Pi GPIO 17 `[assumed]`, conflict 5; T-0071); T-0052 fills the lights regulator; decide the photo-station position with `vision` (conflict 4, T-0088) → see `docs/interfaces/ICD-02-electrical.md`
- from ADR-0017 (Tyler, 2026-12-04): **the demo is the project's blueprint**: direction and outcome for every lane. A headline decision is not done until the blueprint shows it. Boards, supply, pump and cable loops need a placeholder or a part in the CAD assembly so the blueprint shows them (T-0079) → see `docs/decisions/ADR-0017-demo-is-the-blueprint.md`
- from T-0059: three tray seated switches need inputs; they are not in ADR-0005's pin count (T-0071) → see `lanes/app/findings/T-0059.md`
- from T-0064: one "trays seated" input (three switches in series) is ADR-0016's proposal, which cannot tell the service *which* tray is open; track motor sits in the tower's base; three cable loops (T-0071) → see `docs/decisions/ADR-0016-bin-module-mechanics.md`
- from T-0065: the base has side ports (40 × 40 mm corridor, 74 × 20 mm cables) but no barrel-jack hole and no board mounts; say where they go → see `lanes/cad/findings/T-0065.md`
- from ADR-0015 (Tyler, 2026-12-04): the machine is **enclosed, stackable tissue-box bins** with the track and retriever inside a back corridor, and **feed / retrieved piles under openings on top**. Electronics live in a base module of the same footprint; cables and tube run inside the corridor (T-0052, T-0033) → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0014 (2026-12-04): judgment call C-05 — **two wall plugs** (24 V adapter for the machine, official supply for the Pi); no mains wiring or soldered regulator for the Pi → see `human/REVIEW.md`
- from T-0002: RK-18 is retired by T-0053 only once ADR-0013 is approved in the record; → see `lanes/sys/findings/T-0002.md`
- from T-0017: nothing changes. → see `lanes/vision/findings/T-0017.md`
- from T-0050: the lights are a 5 V load fed from the 24 V rail through a step-down regulator and switched by FAN1; → see `lanes/sys/findings/T-0050.md`
- from T-0054: the switch's stated minimum load is 1 mA at 5 V. → see `lanes/mech/findings/T-0054.md`
- from T-0057: the camera and arm now have 49.2 mm of pocket headroom, 7.3 mm less than assumed. → see `lanes/cad/findings/T-0057.md`
- from T-0016: lights are proposed as a 5 V high-CRI strip (about 0.32 A), but ADR-0005 budgets lights on a switched 24 V output: contradiction, settled in T-0050. The camera flat cable is 150–200 mm against about 0.6 m of carriage travel: T-0053 → see `docs/decisions/ADR-0006-camera.md`
- from T-0015: Klipper has no vacuum-sensor support, so the sensor wires to the Pi's I2C pins, not to the board's spare inputs as ADR-0005 suggests; needs three endstop inputs, one probe input, two switched outputs → see `lanes/fw/findings/T-0015.md`
- from T-0011: three ordinary NEMA 17 motors, no geared lift motor or brake unless the lift-hold bench check fails; plan a moving cable for about 576 mm of X travel → see `docs/decisions/ADR-0003-axes.md`
- from T-0010: two switched 24 V outputs (pump, valve); pump and valve currents are unpublished and measured in B-002 step 3, so keep margin; the optional comparison arm needs a 5–6 V source that is not the Pi's rail → see `docs/decisions/ADR-0002-pick-head.md`
- from T-0001: open items O-07 (board output ratings, power budget) and O-08 (camera cable from a moving carriage) → see `docs/evidence-audit.md`
- from T-0066: ADR-0005 still calls the 24 V adapter discontinued; it is active. Add a one-line dated note (added to T-0052). RK-18 now points at T-0088 → see `lanes/sys/findings/T-0066.md`
- from T-0037: the 24 V to 5 V regulator, the USB cable and the cable chain have no register row (T-0052, T-0087) → see `lanes/bom/findings/T-0037.md`
- from T-0067: no mounts are drawn yet for boards, track motor or barrel jack; cad needs their envelopes. The cable port is 60 × 20 mm, in front of the trough → see `lanes/cad/findings/T-0067.md`
- from T-0063: the twin gives one seated signal per tray; ICD-02's single loop cannot say which tray is out (conflict 5, T-0071) → see `lanes/sim/findings/T-0063.md`
- from T-0034: 1.0 A per motor is taken from ICD-02; a shorter idle timeout (600 s `[assumed]`) is the cheap lever if T-0089 finds the base runs warm. Your report line 223 says O-001 carries one motor: it does not (added to T-0052) → see `lanes/fw/findings/T-0034.md`
- from T-0103: the base layout drawn (Pi front-left, board beside it, pump and valve right) is a proposal for T-0089 and T-0087; nothing fixed may enter the trough behind the bins because the lift motor sweeps it; the Z home switch, lights regulator and connectors are open; DC jack drawn in the end cap's back wall → see `lanes/demo/findings/T-0103.md`
- from T-0090: B-002 stage 1 measures pump and valve current straight off the adapter; the 5 V source for the bench light strip is still open; RK-20 has its bench step (T-0052) → see `lanes/qa/findings/T-0090.md`
- from T-0038: the guides' no-solder promise rests on your three doubtful parts (T-0087) → see `lanes/docs/RECORD.md`
- from T-0093: a lift stalled on a stack (failed cup switch) gives 139 N at the cup on 59 N cm and screw efficiency 0.3 `[assumed]`: set and justify a lift motor current limit with `fw` (T-0052) → see `lanes/mech/findings/T-0093.md`
- from T-0080: the base electronics are bought parts in `components.json` and no longer rows of the panel's part table → see `lanes/demo/findings/T-0080.md`
- from Tyler's override O-2 (2026-12-05): a screen on the machine; its power and connection to the Pi follow ADR-0025 (T-0125). O-1: whether a removed cover must be sensed is T-0070's call → see `human/REVIEW.md` section 0
- from T-0110: the X home switch moved off cad's track motor placeholder to the rear of the rail (Y 186, Z −20); the base layout is unchanged → see `lanes/demo/findings/T-0110.md`
- from T-0127: the lights regulator is not chosen and stays an envelope until you name it; wire gauges (T-0087) hold up the wires' models → see `lanes/demo/findings/T-0127.md`
