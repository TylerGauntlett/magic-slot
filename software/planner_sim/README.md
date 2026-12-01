# planner_sim — retrieval-time simulator

A small model of the card wall as ordered stacks, used to estimate how long retrievals take before
any hardware exists (task T-0019). It counts card moves; time is moves × seconds per move.

| File | What |
| --- | --- |
| `sim.py` | The model: pockets, three placement policies, two dig strategies, batch retrieval |
| `test_sim.py` | Tests (`python3 -m pytest software/planner_sim`) |
| `experiments.py` | Runs the scenarios and prints `RESULTS.md` |
| `RESULTS.md` | Generated output; regenerate with `python3 software/planner_sim/experiments.py > software/planner_sim/RESULTS.md` |

Placement policies (where an incoming card goes):

- `sequential` — fill one pocket completely before starting the next.
- `balanced` — always the shortest pocket, so all stacks stay the same height.
- `returns-pocket` — new cards balanced; cards coming back from a deck go to a few pockets kept for returns.

Dig strategies (what happens to the cards on top of the one you want):

- `restore` — park them on a scratch pocket, then put them back. 2 moves per card in the way.
- `relocate` — move them once to another storage pocket and leave them there. 1 move per card in the way.

Limits: every move costs the same time regardless of distance; no failed picks; every card is unique
(no choosing the easiest of several copies). It is not evidence for anything physical.
The reading of the results is in `lanes/app/findings/T-0019.md`.
