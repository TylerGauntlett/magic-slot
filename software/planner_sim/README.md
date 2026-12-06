# planner_sim — retrieval-time simulator

A small model of the card wall as ordered stacks, used to estimate how long retrievals take before
any hardware exists (task T-0019). It counts card moves; time is moves × seconds per move.

| File | What |
| --- | --- |
| `sim.py` | The model: pockets, three placement policies, two dig strategies, batch retrieval |
| `test_sim.py` | Tests (`python3 -m pytest software/planner_sim`) |
| `experiments.py` | Runs the scenarios and prints `RESULTS.md` |
| `RESULTS.md` | Generated output (move counts only since T-0062); regenerate with `python3 software/planner_sim/experiments.py > software/planner_sim/RESULTS.md` |
| `decks.py` | T-0062: the enclosed wall with places and a clock (`simulation/twin/movetime.py`), copy choice, station checks, scratch roles, filing order |
| `decks/` | Three real decklists, each with the page it was read from |
| `experiments_decks.py`, `DECKS.md` | Deck pulls priced move by move; regenerate with `python3 software/planner_sim/experiments_decks.py > software/planner_sim/DECKS.md` |
| `test_decks.py` | Tests of the deck planner |

Placement policies (where an incoming card goes):

- `sequential` — fill one pocket completely before starting the next.
- `balanced` — always the shortest pocket, so all stacks stay the same height.
- `returns-pocket` — new cards balanced; cards coming back from a deck go to a few pockets kept for returns.

Dig strategies (what happens to the cards on top of the one you want):

- `restore` — park them on a scratch pocket, then put them back. 2 moves per card in the way.
- `relocate` — move them once to another storage pocket and leave them there. 1 move per card in the way.

Limits of `sim.py`: no places, so no times; no failed picks; every card is unique. `decks.py` lifts the first and the
last: it prices each move with the twin's clock and chooses among copies (finding T-0062). Neither is evidence for
anything physical: every speed and wait is `[assumed]`. Readings: `lanes/app/findings/T-0019.md`, `T-0062.md`.
