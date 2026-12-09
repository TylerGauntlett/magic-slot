# O-002: lift axis, motors and rails — folded into the one order

**Status: PARTS LIST — not ordered; Tyler orders once, at the order point.** Every line of O-002 is now a line of
**O-003, the one order: [`order-03-one-order.md`](order-03-one-order.md)**, generated from the register by
`lanes/bom/build_bom.py` (T-0120, ADR-0023). The B-002 stage 2 lines are in its bench subset (marked ⚑ there).

O-002 was written by T-0086 (run R-20261205-0239-worker) and extended by T-0136 and T-0143. Tyler's words on ordering,
which apply to it, are recorded in [`order-01-bench.md`](order-01-bench.md) and quoted in the one order. Its last full
version is in git history (`git log -- human/orders/order-02-lift-axis.md`).

## What changed when O-002 was folded into O-003 (T-0120, 2026-12-09)

- Every O-002 line keeps its ID, seller, price and read date; only the order name changed (`build_bom.py --changes`).
- **S-026 is one motor, not three** (T-0166 gave the track its own motor S-047 and ADR-0016 Amendment 3 the reach its
  own S-048); this page listed three until now.
- S-025 flexible coupler 1 → 2 (+$4.95): one cheap spare for the part a stalled lift cracks `[assumed]`.
- The screen and its wiring (S-043, S-056 to S-059, F-006), listed here by T-0143, and the machine rows T-0102 added
  with no order (S-041, S-044 to S-055) are all in O-003.
- The checks this page asked for at the order point (S-024 "Unavailable", S-020 "On Demand", S-023 end-of-life) are
  under "Re-read before ordering" in O-003.
