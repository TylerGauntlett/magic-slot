"""A reference controller: the smallest thing that drives the twin and keeps an ICD-05 catalog.

It exists so the twin can be tested end to end before the real service does (the `app` lane owns
that; finding T-0015 says the service, not the firmware, sequences each pick). It uses only the
signals a real controller has: touch height, vacuum, the camera's reading, and motion errors.

Checks it makes, each of which can be switched off to see what the fault does unchecked:
- vacuum after every pick (ADR-0002 D6): an empty cup is retried, then reported;
- stack height at every touch (ADR-0002 D3): a pocket whose height is not what the last touch plus the
  catalogued moves predict is marked **suspect**;
- an optional camera check of every card in transit against the catalog;
- the tray switches before every job: a tray that is not seated stops the job (`tray_open`).

In a layout with a photo station every look at a card is a trip there: GOTO_STATION, LIGHTS on, picture, LIGHTS off.
It stays the naive baseline: `software/service/pickplace.py` (lane `app`) is the real state machine.
"""
from __future__ import annotations

from datetime import datetime, timezone

import catalog
import params as P


# A touch above this is not a stack: halfway between a full pocket (100 x 0.305 = 30.5 mm) and the mouth of a storage
# pocket (37.8 mm). A tray's mouth is 1.8 mm lower (36.0 mm) and still above it.
IN_MOUTH_MM = (P.POCKET_CAPACITY * P.CARD_THICKNESS_MM + P.POCKET_MOUTH_MM) / 2      # 34.15 mm, derived from [assumed]


class Fault(Exception):
    """The controller stopped a job. `kind` is one of: missed, jam, empty, mismatch, tray_open."""

    def __init__(self, kind: str, pocket_id: int, detail: str = ""):
        super().__init__(f"{kind} at pocket {pocket_id}" + (f": {detail}" if detail else ""))
        self.kind, self.pocket_id = kind, pocket_id


class Controller:
    def __init__(self, twin, db=None, *, pick_retries: int = 2, check_height: bool = True,
                 check_height_on_place: bool = True, verify_in_transit: bool = False, second_touch: bool = False):
        self.twin = twin
        self.db = db or catalog.new_db(twin.pockets.values())
        self.pick_retries = pick_retries                 # [assumed] retries before giving up on a pick
        self.check_height = check_height
        self.check_height_on_place = check_height_on_place
        self.verify_in_transit = verify_in_transit
        self.second_touch = second_touch                 # STATE_MACHINE.md section 1: a first disagreement is not believed (T-0104)
        self.checks = self.retouches = self.alarms = 0   # height checks made, second touches they cost, checks acted on
        self.suspect: set[int] = set()                   # pockets whose contents the catalog can no longer vouch for
        self.height: dict[int, float] = {}               # last measured height per pocket, adjusted for our own moves
        self.pending: dict | None = None                 # the move interrupted by a jam, logged once a person clears it
        self.picks = self.retries = 0
        role = lambda r: [p.pocket_id for p in twin.pockets.values() if p.role == r]
        self.input, self.output, self.scratch = role("input")[0], role("output")[0], role("scratch")
        twin.home()
        twin.measure_wall()        # ADR-0027 section 6: count after HOME, or machine.cfg holds every move to the starter (T-0245)

    # ---- jobs ----------------------------------------------------------------------------------

    def intake(self, dst: int) -> int:
        """File the top card of the input pocket into `dst`. Returns the new card_id."""
        self._trays_seated()
        self._pick(self.input)
        printing = self._look()                          # ICD-06 stands here; the twin's camera never misreads
        self._place(dst, kind="intake", src=None, card_id=None, printing=printing, reason="file")
        return self.db.execute("SELECT MAX(card_id) FROM card").fetchone()[0]

    def transfer(self, src: int, dst: int, reason: str = "transfer") -> int:
        """Move the top card of `src` to `dst`. Returns the card_id the catalog says it was."""
        row = self.db.execute(
            "SELECT card_id FROM placement WHERE pocket_id = ? ORDER BY position DESC LIMIT 1", (src,)).fetchone()
        if row is None:
            raise Fault("empty", src, "catalog has no card here")
        self._trays_seated()
        self._pick(src, expect_card=row[0])
        self._place(dst, kind="transfer", src=src, card_id=row[0], reason=reason)
        return row[0]

    def retrieve(self, card_id: int) -> int:
        """Deliver one card to the output pocket: dig the cards above it onto a scratch pocket, deliver,
        then put them back in their original order (the `restore` strategy of software/planner_sim).
        Returns the number of card moves."""
        row = self.db.execute("SELECT pocket_id, position FROM placement WHERE card_id = ?", (card_id,)).fetchone()
        if row is None:
            raise Fault("empty", 0, f"card {card_id} is not in the machine")
        src, position = row
        above = self.db.execute("SELECT COUNT(*) FROM placement WHERE pocket_id = ? AND position > ?", (src, position)).fetchone()[0]
        scratch = self.scratch[0]
        for _ in range(above):
            self.transfer(src, scratch, reason="dig")
        self.transfer(src, self.output, reason="deliver")
        for _ in range(above):
            self.transfer(scratch, src, reason="restore")
        return 2 * above + 1

    def present(self) -> None:
        """Offer the retrieved pile: press the output tray's latch release so it pops out for a hand to pull."""
        self.twin.tray_release(self.output)

    def sweep(self) -> None:
        """Touch every pocket once so the height check sees each of them (a re-verify pass)."""
        for pocket_id in self.twin.pockets:
            self.twin.goto_pocket(pocket_id)
            self._touch(pocket_id, carrying=0)
            self.twin.lift()

    def jam_cleared(self) -> None:
        """A person pushed the lodged card into the pocket (`twin.clear_jam(pocket, "top")`): log the move."""
        move, self.pending = self.pending, None
        self._log(**move)
        self.height.pop(move["dst"], None)               # unknown until the next touch

    # ---- steps ---------------------------------------------------------------------------------

    def _trays_seated(self) -> None:
        for pocket_id in self.twin.trays:
            if not self.twin.tray_seated(pocket_id):
                raise Fault("tray_open", pocket_id, "push the tray shut until it latches")

    def _look(self) -> str | None:
        """Take the card on the cup to the camera and read it. Without a station the camera sees it where it is."""
        t = self.twin
        if not t.layout.station:
            return t.visible_printing()
        t.goto_station()
        t.lights(True)
        seen = t.visible_printing()
        t.lights(False)
        return seen

    def _touch(self, pocket_id: int, carrying: int) -> float:
        measured = self.twin.touch()
        if measured > IN_MOUTH_MM:        # far above any legal stack: something is in the mouth
            return measured
        known = self.height.get(pocket_id)
        if known is None and pocket_id != self.input:    # never touched: all we have is the catalog's count
            count = self.db.execute("SELECT COUNT(*) FROM placement WHERE pocket_id = ?", (pocket_id,)).fetchone()[0]
            known = count * P.CARD_THICKNESS_MM
        expected = None if known is None else known + carrying * P.CARD_THICKNESS_MM
        check = self.check_height and (carrying == 0 or self.check_height_on_place)
        disagrees = lambda m: abs(m - expected) > P.CARD_THICKNESS_MM / 2
        if check and expected is not None:
            self.checks += 1
            if disagrees(measured) and self.second_touch:
                self.retouches += 1
                measured = self.twin.touch()             # ICD-03: backs off 3 mm and touches again, no LIFT; compared with the same stored touch
            if disagrees(measured):
                self.alarms += 1
                self.suspect.add(pocket_id)
        # Re-baseline on the measurement only when it was checked; otherwise an unchecked error would be absorbed.
        self.height[pocket_id] = measured if check or expected is None else expected
        return measured

    def _pick(self, src: int, expect_card: int | None = None) -> None:
        t = self.twin
        t.goto_pocket(src)
        for attempt in range(self.pick_retries + 1):
            self.picks += 1
            self.retries += attempt > 0
            height = self._touch(src, carrying=0)
            if height > IN_MOUTH_MM:
                t.lift()
                raise Fault("jam", src, "something is lodged in the mouth")
            if height < P.CARD_THICKNESS_MM / 2:
                t.lift()
                raise Fault("empty", src, "touched the pocket floor")
            t.grip()
            t.lift()
            if t.vacuum_ok():
                break
            t.release()
        else:
            raise Fault("missed", src, f"no vacuum after {self.pick_retries + 1} attempts")
        self.height[src] -= P.CARD_THICKNESS_MM
        if self.verify_in_transit and expect_card is not None:
            expected = self.db.execute("SELECT scryfall_id FROM card_identity WHERE card_id = ?", (expect_card,)).fetchone()[0]
            if self._look() != expected:
                self.suspect.add(src)

    def _place(self, dst: int, **move) -> None:
        t = self.twin
        t.goto_pocket(dst)
        height = self._touch(dst, carrying=1)
        t.release()
        t.lift()
        move["dst"] = dst
        if move.get("src") in self.suspect:              # a card out of a doubtful pocket makes its destination doubtful
            self.suspect.add(dst)
        if height > IN_MOUTH_MM:
            self.pending = move
            raise Fault("jam", dst, "the card did not go in; clear it by hand, then call jam_cleared()")
        self._log(**move)

    def _log(self, kind: str, src: int | None, dst: int, card_id: int | None, reason: str, printing: str | None = None) -> None:
        """One ICD-05 transaction: the move row, the identification if this is a new card, and placement."""
        now = datetime.now(timezone.utc).isoformat()
        with self.db:
            if card_id is None:
                card_id = self.db.execute("INSERT INTO card (created_at) VALUES (?)", (now,)).lastrowid
                self.db.execute(
                    "INSERT OR IGNORE INTO printing VALUES (?, ?, ?, 'twin', 'Twin', '0', 'en', 'normal', '2026-01-01')",
                    (printing, printing, printing))
                self.db.execute(
                    "INSERT INTO ident_log (ts, card_id, scryfall_id, source, confidence) VALUES (?, ?, ?, 'vision', 1.0)",
                    (now, card_id, printing))
            self.db.execute(
                "INSERT INTO move_log (ts, card_id, kind, from_pocket, to_pocket, reason) VALUES (?, ?, ?, ?, ?, ?)",
                (now, card_id, kind, src, dst, reason))
        catalog.rebuild_placement(self.db)
