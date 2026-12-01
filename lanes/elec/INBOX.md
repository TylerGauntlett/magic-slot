# Inbox — `elec`

The synthesizer routes other lanes' findings here. Newest first.

- from T-0016: lights are proposed as a 5 V high-CRI strip (about 0.32 A), but ADR-0005 budgets lights on a switched 24 V output: contradiction, settled in T-0050. The camera flat cable is 150–200 mm against about 0.6 m of carriage travel: T-0053 → see `docs/decisions/ADR-0006-camera.md`
- from T-0015: Klipper has no vacuum-sensor support, so the sensor wires to the Pi's I2C pins, not to the board's spare inputs as ADR-0005 suggests; needs three endstop inputs, one probe input, two switched outputs → see `lanes/fw/findings/T-0015.md`
- from T-0011: three ordinary NEMA 17 motors, no geared lift motor or brake unless the lift-hold bench check fails; plan a moving cable for about 576 mm of X travel → see `docs/decisions/ADR-0003-axes.md`
- from T-0010: two switched 24 V outputs (pump, valve); pump and valve currents are unpublished and measured in B-002 step 3, so keep margin; the optional comparison arm needs a 5–6 V source that is not the Pi's rail → see `docs/decisions/ADR-0002-pick-head.md`
- from T-0001: open items O-07 (board output ratings, power budget) and O-08 (camera cable from a moving carriage) → see `docs/evidence-audit.md`
