# Inbox — `qa`

The synthesizer routes other lanes' findings here. Newest first.

- from T-0018: `ident_log` keeps vision results and user corrections side by side, so recognition accuracy can be measured from the database → see `docs/interfaces/ICD-05-catalog-schema.md`
- from T-0016: B-001 carries provisional thresholds (A1–A7, B1–B5) for T-0020 to confirm or replace → see `human/bench/B-001-recognition-bench.md`
- from T-0015: Klipper's `PROBE_ACCURACY` gives the touch-repeatability statistic B-002 asks for → see `lanes/fw/findings/T-0015.md`
- from T-0012: the `cad` workflow is a model for T-0003; the 250 mm limit is now a tested CI rule → see `lanes/cad/findings/T-0012.md`
- from T-0011: thresholds to adopt: place error within ±0.75 mm in X and Y; no lift sink when unpowered → see `docs/decisions/ADR-0003-axes.md`
- from T-0010: B-002 carries provisional pass thresholds and ADR-0002 five roller-feeder triggers for T-0020 to confirm; 500 clean cycles only bound the failure rate below about 0.6 % → see `docs/decisions/ADR-0002-pick-head.md`
- from T-0019: set the acceptable pick-failure rate in T-0020 from a 2,000-move deck pull, not from single retrievals → see `lanes/app/findings/T-0019.md`
