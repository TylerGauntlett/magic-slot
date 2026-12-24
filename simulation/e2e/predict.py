"""What was predicted for a retrieval, beside what the end-to-end run took (T-0045; the job's own planner since T-0389).

* **The estimate** (`software/service/retrieval.py`, what `POST /jobs/estimate` answers): the planner the job itself uses, played
  to the end as if nothing went wrong. Its `moves` and `seconds` are what the app shows a person.
* **T-0062's plan** (`software/planner_sim/decks.py`, lane `app`'s planner study): the same rules written a second time, on
  the same wall and the same list: which copies (`choose`), then the `relocate` dig. A planner that got worse than the study
  shows here. It differs in which two pockets are kept for returned decks and in the pocket a delivery comes from first.
* **The same moves, priced** (`DeckWall.move`, `simulation/twin/movetime.card_move_s`): the moves the service really made, read
  back from the catalog's `move_log`, from where the head stood. The run minus this is what the service adds per move (a second
  touch when a height disagrees, confirmations, retries, a `HOME`); this minus the estimate is what the changed plan costs.
* **T-0019's moves** (`software/planner_sim/sim.py`, `restore` dig): for one card, what the reference `Machine.retrieve` makes.

Every figure is computed from `[assumed]` limits, waits and fault rates (`simulation/twin/params.py`, `machine.cfg`).
"""
from __future__ import annotations

from harness import P, World  # noqa: F401  (sets sys.path)

import decks  # noqa: E402
import sim  # noqa: E402


class Snapshot:
    """The wall and the head before a retrieval, so the predictions start from the same state as the run. `deck` ({name:
    count}): the list that will be asked for."""

    def __init__(self, world: World, deck=None):
        self.world = world
        self.deck, self.told = deck, world.estimate(deck) if deck else None
        self.stacks = {pid: [c.uid for c in p.stack] for pid, p in world.twin.pockets.items()}
        self.names = {c.uid: c.printing for p in world.twin.pockets.values() for c in p.stack}
        self.head = world.twin.at
        self.clock_s = world.twin.clock_s
        self.seq = world.m.db.execute("SELECT COALESCE(MAX(seq), 0) FROM move_log").fetchone()[0]

    def t0019_moves(self, uids: list[int]) -> int:
        """T-0019's move count for delivering the cards `uids` (twin card ids), restore dig, 2 scratch pockets."""
        storage = self.world.storage
        wall = sim.Wall(pockets=len(storage), depth=P.POCKET_CAPACITY, placement="sequential")
        for i, pid in enumerate(storage):
            wall.stacks[i] = list(self.stacks.get(pid, []))
            for u in wall.stacks[i]:
                wall.where[u] = i
        return wall.retrieve(list(uids), dig="restore")

    def t0062_plan(self) -> tuple[int, float]:
        """T-0062's plan for the list, from the same wall and head: (moves, seconds)."""
        wall = decks.DeckWall(roles=dict(P.ENCLOSED_ROLES), wall=self.world.wall)
        for pid in wall.spots:
            wall.spots[pid].stack = [(u, self.names[u]) for u in self.stacks.get(pid, [])]
            for u in self.stacks.get(pid, []):
                wall.where[u] = pid
        if self.head in wall.spots:
            wall.head = wall.spots[self.head].pos
        wall.retrieve(wall.choose(self.deck), dig="relocate")
        return wall.moves, wall.clock_s

    def row(self, **about) -> dict:
        """A line of `report.table`: the run since the snapshot beside the predictions."""
        moves, seconds = self.t0062_plan()
        return dict(about, cards=self.told["cards"], moves=len(self.service_moves()), told_moves=self.told["moves"], sim_s=self.simulated_seconds(),
                    told_s=self.told["seconds"], same_moves_s=self.t0062_seconds_for_moves(), plan_moves=moves, plan_s=seconds)

    def service_moves(self) -> list[tuple[int, int]]:
        """(from, to) of every card move the service logged since the snapshot (corrections are bookkeeping)."""
        return self.world.m.db.execute(
            "SELECT from_pocket, to_pocket FROM move_log WHERE seq > ? AND kind != 'correction' ORDER BY seq",
            (self.seq,)).fetchall()

    def t0062_seconds_for_moves(self) -> float:
        """T-0062's clock for exactly the moves the service made, from the same starting wall and head."""
        world = self.world
        wall = decks.DeckWall(roles=dict(P.ENCLOSED_ROLES), wall=world.wall)
        for pid in wall.spots:
            wall.spots[pid].stack = [(u, "") for u in self.stacks.get(pid, [])]
        if self.head in wall.spots:
            wall.head = wall.spots[self.head].pos
        for src, dst in self.service_moves():
            if src is None or dst is None:
                continue
            if not wall.spots[src].stack:                            # a double moved two cards in one logged move
                wall.spots[src].stack.append((-1, ""))
            wall.move(src, dst)
        return wall.clock_s

    def simulated_seconds(self) -> float:
        return self.world.twin.clock_s - self.clock_s
