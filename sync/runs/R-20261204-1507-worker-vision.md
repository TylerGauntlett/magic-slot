# R-20261204-1507-worker-vision — T-0073 (vision)

- Task: make the printing decision honest. PR #61 (continues #54, which the synthesizer closed as stale; same branch).
- Result: `recog.printed_line` derives what each printing prints; a printing is certain only when the whole line was
  read and no look-alike printing could print it. Expected conditions: confident-and-wrong printings 110 → 0 of 1,200;
  review rate 34.3 % → 51.5 %; candidate list held the true printing 605 of 605. Run https://github.com/TylerGauntlett/magic-slot/actions/runs/47361482695.
- `Result` now carries `name_confident`, `candidates`, `outcome` (ICD-06 words). 17 tests.
- Surprising: the first CI run still had one wrong printing — `ulst` is renumbered by Scryfall (prints `072/096 UND`).
  Added to `RENUMBERED_SETS`; said so in the finding. Other such sets may exist: proposed an audit task.
- Surprising: "universesbeyond" is a `promo_types` value on 11,885 ordinary printings.
- Why #54 went stale: the session was suspended while waiting for the 18-minute CI run and resumed 6 h later.
- Workflow change: `vision-real` gains an `annotate` step with its own cache key (bump `LINES_KEY` when the rule changes).
- Skipped at an approval prompt: nothing. `actions/caches` API is not reachable from a session (403); not needed.
