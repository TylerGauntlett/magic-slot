"""What the planner models predicted for a retrieval, beside what the end-to-end run took (T-0045).

Two predictions, both from lane `app`'s planner models and imported, not copied:

* **T-0019 moves** (`software/planner_sim/sim.py`): the ordering model. Loaded with the wall the twin really holds,
  it plans the same request with its `restore` dig (the dig the service's reference `retrieve` uses) and counts card
  moves. It groups all wanted cards of one pocket into one dig; the service's reference job does not, so a decklist
  can differ in moves as well as time.
* **T-0062 seconds** (`software/planner_sim/decks.py: DeckWall.move`, priced by `simulation/twin/movetime.card_move_s`):
  the planner's clock. Two figures: the moves T-0019 would make, and the moves the service actually made (read back
  from the catalog's `move_log`), each priced from where the head stood. The second isolates what the service adds per
  move (a second touch when a height disagrees, confirmations, retries, faults) from what the plan costs.

Every figure is computed from `[assumed]` limits, waits and fault rates (`simulation/twin/params.py`, `machine.cfg`).
"""
from __future__ import annotations

from harness import P, World  # noqa: F401  (sets sys.path)

import decks  # noqa: E402
import sim  # noqa: E402



class Snapshot:
    """The wall and the head before a retrieval, so the predictions start from the same state as the run."""

    def __init__(self, world: World):
        self.world = world
        self.stacks = {pid: [c.uid for c in p.stack] for pid, p in world.twin.pockets.items()}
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

    def t0062_seconds_for_plan(self, uids: list[int]) -> float:
        """T-0062's clock for T-0019's restore plan of the same request (pockets cheapest first, scratch nearest)."""
        world = self.world
        wall = decks.DeckWall(roles=dict(P.ENCLOSED_ROLES), wall=world.wall)
        for pid in wall.spots:
            wall.spots[pid].stack = [(u, "") for u in self.stacks.get(pid, [])]
            for u in self.stacks.get(pid, []):
                wall.where[u] = pid
        if self.head in wall.spots:
            wall.head = wall.spots[self.head].pos
        before = wall.clock_s
        wall.retrieve(set(uids), dig="restore")
        assert {u for u, _ in wall.spots[wall.out].stack} >= set(uids)
        return wall.clock_s - before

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
