# ICD-05 — Catalog schema

Status: **Draft** (T-0018, 2026-12-01; pocket check log added by T-0050, ADR-0012). Frozen at G2. Owner: `app`.
Boundary: the SQLite database on the Pi, as read and written by the service (planner, intake, API)
and read by the simulation twin and the export tools.

## 1. What this defines

The machine stores cards in pockets as ordered stacks and never sorts them (ADR-0001). The catalog is
therefore two things: an **append-only log** of what happened, and a **current-state table** that is
nothing more than the log replayed. If they ever disagree, the log wins and the state is rebuilt.

| Entity | Table | Kind |
| --- | --- | --- |
| Printing (Scryfall identifiers) | `printing` | Reference data, reloaded from Scryfall bulk data |
| Pocket | `pocket` | Configuration, written at setup and when blocks are added |
| Deck (checkout target) | `deck` | User data |
| Card instance | `card` | One row per physical card, created at first intake |
| Move log | `move_log` | **Append-only source of truth** for where cards are |
| Identification log | `ident_log` | **Append-only source of truth** for what each card is |
| Pocket check log | `pocket_check_log` | **Append-only source of truth** for whether a pocket's recorded stack can be trusted |
| Ordered position | `placement` | Derived: replay of `move_log` |
| Checkout | `checkout` (view) | Derived: cards whose last move was a checkout |
| Pocket state | `pocket_state` (view) | Derived: `ok` or `suspect`, from the latest `pocket_check_log` row |

Requirements covered: R2 (always know where each card is), R3 (planner reads `placement`), R4 (search,
fix misidentified cards, Moxfield export), R5 (printing and count only), and the "checked out to a deck" want.

## 2. Schema

SQLite, `PRAGMA foreign_keys = ON`, journal mode WAL. Timestamps are UTC ISO-8601 text. This block is
the normative DDL; it was executed as written when this draft was checked (see finding T-0018).

```sql
-- Reference data: one row per Scryfall card object ("printing").
CREATE TABLE printing (
  scryfall_id      TEXT PRIMARY KEY,          -- Scryfall `id` (UUID)
  oracle_id        TEXT NOT NULL,             -- Scryfall `oracle_id`; see 3.1 for reversible cards
  name             TEXT NOT NULL,             -- Scryfall `name`; faces joined with " // "
  set_code         TEXT NOT NULL,             -- Scryfall `set`
  set_name         TEXT NOT NULL,
  collector_number TEXT NOT NULL,             -- text: may contain letters or symbols
  lang             TEXT NOT NULL,
  layout           TEXT NOT NULL,
  released_at      TEXT NOT NULL
);
CREATE INDEX printing_name   ON printing (name COLLATE NOCASE);
CREATE INDEX printing_oracle ON printing (oracle_id);
CREATE INDEX printing_set    ON printing (set_code, collector_number);

-- Configuration: every pocket the picker can reach.
CREATE TABLE pocket (
  pocket_id  INTEGER PRIMARY KEY,
  label      TEXT NOT NULL UNIQUE,            -- human name; physical address comes from ICD-01
  role       TEXT NOT NULL CHECK (role IN ('storage','input','output','reject','scratch')),
  capacity   INTEGER NOT NULL CHECK (capacity > 0),
  enabled    INTEGER NOT NULL DEFAULT 1 CHECK (enabled IN (0,1))
);

CREATE TABLE deck (
  deck_id  INTEGER PRIMARY KEY,
  name     TEXT NOT NULL UNIQUE
);

-- One row per physical card. Identity and location are NOT stored here; they are derived.
CREATE TABLE card (
  card_id     INTEGER PRIMARY KEY,
  created_at  TEXT NOT NULL
);

-- Append-only. One row per completed card movement.
CREATE TABLE move_log (
  seq          INTEGER PRIMARY KEY AUTOINCREMENT,
  ts           TEXT NOT NULL,
  card_id      INTEGER NOT NULL REFERENCES card (card_id),
  kind         TEXT NOT NULL CHECK (kind IN ('intake','transfer','checkout','remove','correction')),
  from_pocket  INTEGER REFERENCES pocket (pocket_id),   -- NULL = card was outside the machine
  to_pocket    INTEGER REFERENCES pocket (pocket_id),   -- NULL = card leaves the machine
  to_position  INTEGER,                                 -- corrections only; NULL = on top
  reason       TEXT,                                    -- 'file','dig','deliver','reject','restore',... (statistics only)
  job_id       TEXT,                                    -- groups the moves of one request
  deck_id      INTEGER REFERENCES deck (deck_id),       -- checkouts only
  CHECK (from_pocket IS NOT NULL OR to_pocket IS NOT NULL),
  CHECK ((kind = 'intake')   = (from_pocket IS NULL)  OR kind = 'correction'),
  CHECK ((kind IN ('checkout','remove')) = (to_pocket IS NULL) OR kind = 'correction'),
  CHECK (to_position IS NULL OR kind = 'correction'),
  CHECK (deck_id IS NULL OR kind = 'checkout')
);
CREATE INDEX move_log_card ON move_log (card_id, seq);
CREATE TRIGGER move_log_no_update BEFORE UPDATE ON move_log
  BEGIN SELECT RAISE(ABORT, 'move_log is append-only'); END;
CREATE TRIGGER move_log_no_delete BEFORE DELETE ON move_log
  BEGIN SELECT RAISE(ABORT, 'move_log is append-only'); END;

-- Append-only. One row each time a card's identity is set or changed.
CREATE TABLE ident_log (
  seq          INTEGER PRIMARY KEY AUTOINCREMENT,
  ts           TEXT NOT NULL,
  card_id      INTEGER NOT NULL REFERENCES card (card_id),
  scryfall_id  TEXT REFERENCES printing (scryfall_id),  -- NULL = could not identify
  source       TEXT NOT NULL CHECK (source IN ('vision','user')),
  confidence   REAL,                                    -- from ICD-06; NULL for user entries
  image_ref    TEXT                                     -- capture this was based on, if kept
);
CREATE INDEX ident_log_card ON ident_log (card_id, seq);
CREATE TRIGGER ident_log_no_update BEFORE UPDATE ON ident_log
  BEGIN SELECT RAISE(ABORT, 'ident_log is append-only'); END;
CREATE TRIGGER ident_log_no_delete BEFORE DELETE ON ident_log
  BEGIN SELECT RAISE(ABORT, 'ident_log is append-only'); END;

-- Append-only. One row each time the machine stops, or resumes, trusting what it has recorded about a pocket.
CREATE TABLE pocket_check_log (
  seq        INTEGER PRIMARY KEY AUTOINCREMENT,
  ts         TEXT NOT NULL,
  pocket_id  INTEGER NOT NULL REFERENCES pocket (pocket_id),
  event      TEXT NOT NULL CHECK (event IN ('suspect','verified')),
  cause      TEXT NOT NULL,                             -- see 3.6: 'height_mismatch','fault','user','reverify'
  job_id     TEXT                                       -- the request during which it happened, if any
);
CREATE INDEX pocket_check_log_pocket ON pocket_check_log (pocket_id, seq);
CREATE TRIGGER pocket_check_log_no_update BEFORE UPDATE ON pocket_check_log
  BEGIN SELECT RAISE(ABORT, 'pocket_check_log is append-only'); END;
CREATE TRIGGER pocket_check_log_no_delete BEFORE DELETE ON pocket_check_log
  BEGIN SELECT RAISE(ABORT, 'pocket_check_log is append-only'); END;

-- Derived state: where every card inside the machine is. position 0 is the bottom of the stack.
CREATE TABLE placement (
  card_id    INTEGER PRIMARY KEY REFERENCES card (card_id),
  pocket_id  INTEGER NOT NULL REFERENCES pocket (pocket_id),
  position   INTEGER NOT NULL CHECK (position >= 0),
  UNIQUE (pocket_id, position)
);

-- Derived: current identity of each card (latest ident_log row; a user entry is just a later row).
CREATE VIEW card_identity AS
SELECT i.card_id, i.scryfall_id, i.source, i.confidence
FROM ident_log i
WHERE i.seq = (SELECT MAX(seq) FROM ident_log WHERE card_id = i.card_id);

-- Derived: cards currently checked out, and to which deck.
CREATE VIEW checkout AS
SELECT m.card_id, m.deck_id, m.seq AS out_seq, m.ts AS out_ts
FROM move_log m
WHERE m.kind = 'checkout'
  AND m.seq = (SELECT MAX(seq) FROM move_log WHERE card_id = m.card_id);

-- Derived: cards the review queue must show (R4 "fix misidentified cards").
CREATE VIEW review_queue AS
SELECT p.card_id, p.pocket_id, ci.scryfall_id, ci.confidence
FROM placement p
JOIN pocket k ON k.pocket_id = p.pocket_id
LEFT JOIN card_identity ci ON ci.card_id = p.card_id
WHERE ci.scryfall_id IS NULL OR k.role = 'reject';

-- Derived: whether each pocket's recorded stack can be trusted. A pocket with no check rows is 'ok'.
CREATE VIEW pocket_state AS
SELECT k.pocket_id,
       CASE WHEN c.event = 'suspect' THEN 'suspect' ELSE 'ok' END AS state,
       c.cause, c.ts AS since
FROM pocket k
LEFT JOIN pocket_check_log c
  ON c.seq = (SELECT MAX(seq) FROM pocket_check_log WHERE pocket_id = k.pocket_id);
```

## 3. Rules

### 3.1 Scryfall identifiers

- A printing is keyed by Scryfall's card `id`, described by Scryfall as "a unique ID for this card in
  Scryfall's database" [verified: https://scryfall.com/docs/api/cards, 2026-12-01]. This is the level R1 asks for ("exact printing").
- `oracle_id` groups all printings of the same card; Scryfall documents it as consistent across
  reprints [verified: https://scryfall.com/docs/api/cards, 2026-12-01]. Search and decklist retrieval ("any Lightning Bolt") use it.
- Scryfall omits top-level `oracle_id` for the `reversible_card` layout and puts it on each face
  [verified: https://scryfall.com/docs/api/cards, 2026-12-01]. The loader stores the first face's `oracle_id` for those rows.
- `collector_number` is text; Scryfall notes it can contain letters or symbols [verified: https://scryfall.com/docs/api/cards, 2026-12-01].
- Scryfall does not state that (`set`, `collector_number`, `lang`) is unique, so this schema does not
  declare it unique [verified: https://scryfall.com/docs/api/cards, 2026-12-01].
- `printing` is loaded from the **Default Cards** bulk file (every card in English, or its printed
  language if it exists in only one), listed at 420 MB uncompressed; the **All Cards** file with every
  language is listed at 2.01 GB [verified: https://www.scryfall.com/docs/api/bulk-data, 2026-12-01].
  Default Cards is the proposed source because R5 excludes language tracking. Consequence: a
  non-English card is catalogued as its English printing.
- Reloading `printing` is an upsert. A printing that a later bulk file no longer contains is kept, never
  deleted, because `ident_log` refers to it. Scryfall's docs do not say whether a card `id` can change or
  be merged [verified: https://www.scryfall.com/docs/api/bulk-data, 2026-12-01]; that `id`s are stable enough to use as a permanent key is [assumed].
- Foil, condition and language are deliberately absent (R5).

### 3.2 Pockets

- `pocket_id` is the key every other lane uses for a pocket. Its physical address (block, column, row,
  coordinates) belongs to ICD-01; its motion target belongs to ICD-03. This ICD only requires that the
  mapping is one-to-one.
- `capacity` is in cards. The planning value is 100 per pocket [assumed] (ARCHITECTURE v0); it is a
  per-row setting, not a constant, so bench results can change it without a schema change.
- Roles follow ARCHITECTURE v0: one `input`, one `output`, one `reject`, two `scratch`, the rest
  `storage` [assumed]. The schema does not fix these counts.
- The **input pocket holds uncatalogued cards**. A card gets a `card` row and its first `move_log` row
  only when it has been lifted, photographed and placed somewhere. `placement` never contains the input pocket.

### 3.3 Move log and replay

A `move_log` row is written only after the motion layer confirms the card was placed, in the same
database transaction that updates `placement`. Replay rule, applied to rows in `seq` order starting
from an empty `placement`:

1. If `from_pocket` is not NULL: delete the card's `placement` row and close the gap (cards above it move down one).
2. If `to_pocket` is not NULL: insert the card at `to_position`, or on top if that is NULL (cards at or above it move up one).

For every kind except `correction`, the card must be the top card of `from_pocket` at step 1, because the
picker can only take the top card. A replay that finds otherwise reports a corrupt log instead of guessing.

| Kind | from → to | Meaning |
| --- | --- | --- |
| `intake` | outside → pocket | First filing, or return of a checked-out card (same `card_id`, see 3.5) |
| `transfer` | pocket → pocket | Any machine move: dig, restore, deliver to output |
| `checkout` | pocket → outside | User took the card from the output pocket; `deck_id` optional |
| `remove` | pocket → outside | Card left the collection for good |
| `correction` | any → any | A person fixed the catalog to match reality (jam, double pick, hand-moved card). May take a card from the middle of a stack and may insert at `to_position` |

Reference replay (Python, standard library only). `placement` after this runs must equal `placement`
before it; the service runs this comparison at startup and the simulation twin runs it after every test.

```python
import sqlite3

def replay(db: sqlite3.Connection) -> dict[int, list[int]]:
    """Rebuild every pocket's stack (bottom first) from move_log alone."""
    stacks: dict[int, list[int]] = {}
    for seq, card, kind, src, dst, pos in db.execute(
        "SELECT seq, card_id, kind, from_pocket, to_pocket, to_position FROM move_log ORDER BY seq"
    ):
        if src is not None:
            stack = stacks.get(src, [])
            if card not in stack:
                raise ValueError(f"seq {seq}: card {card} is not in pocket {src}")
            if kind != "correction" and stack[-1] != card:
                raise ValueError(f"seq {seq}: card {card} is not on top of pocket {src}")
            stack.remove(card)
        elif any(card in s for s in stacks.values()):
            raise ValueError(f"seq {seq}: card {card} is already inside the machine")
        if dst is not None:
            stack = stacks.setdefault(dst, [])
            stack.insert(len(stack) if pos is None else pos, card)
    return stacks

def rebuild_placement(db: sqlite3.Connection) -> None:
    stacks = replay(db)
    with db:
        db.execute("DELETE FROM placement")
        db.executemany(
            "INSERT INTO placement (card_id, pocket_id, position) VALUES (?, ?, ?)",
            [(c, p, i) for p, stack in stacks.items() for i, c in enumerate(stack)],
        )
```

Not covered by this draft: what is recorded while a card is in the air (picked but not yet placed) and
how the service recovers from a power cut at that moment. It depends on ICD-03 error codes; proposed as a next task.

### 3.4 Identification

- Every recognition result is appended to `ident_log`, including failures (`scryfall_id` NULL).
  `confidence` is whatever ICD-06 defines; the threshold that sends a card to the reject pocket belongs to `vision`/`qa`, not this schema.
- A user fixing a misidentified card appends a row with `source = 'user'`. Nothing is overwritten, so the
  history of what the machine believed is kept for measuring recognition accuracy.

### 3.5 Checkout and return

- Delivering a card to the output pocket is a `transfer`. When the user confirms they took the cards,
  each becomes a `checkout` row (optionally with a deck). Until then the card is still "in the machine".
- R5 tracks printing and count only, so two copies of the same printing are interchangeable. When a
  card comes back through intake and is identified, the service closes the **oldest open checkout of
  that printing** by reusing its `card_id` for the `intake` row. If no checkout of that printing is open, it is a new card.
- A deck's contents are the `checkout` view filtered by `deck_id`. No separate table is needed.

### 3.6 Suspect pockets

Added by ADR-0012 for two cases the pick head and firmware decisions create: a double pick found late by the
stack-height check (ADR-0002, D3), and a fault that drops a card in mid-move (finding T-0015, gap 5).

- A pocket is `suspect` when the service has evidence that its real stack may differ from `placement`.
  The service appends a `suspect` row; nothing in `move_log` or `placement` is changed at that moment.
- Which pockets, by `cause`:
  - `height_mismatch`: the touch height at a pocket disagrees with the height `placement` predicts. Mark that
    pocket **and** the pocket that received the last card taken from it, because a second card may have
    travelled with that one.
  - `fault`: the firmware faulted or power was lost with a card on the cup. Mark the pocket the card came
    from and the pocket it was going to.
  - `user`: a person says a pocket was disturbed by hand.
- While a pocket is `suspect` the planner must not take a card from it, dig through it, or file a card onto
  it. Cards in it still appear in search, shown as not retrievable until the pocket is checked.
- Only two things clear the state, each by appending a `verified` row: a re-verify (`cause = 'reverify'`), in
  which the machine or a person goes through the pocket and every difference found is written to `move_log` as a
  `correction`; or a person confirming the pocket is right (`cause = 'user'`).
- The size of a height difference that counts as a mismatch is a threshold owned by `qa` (T-0020) and measured
  in B-002, not part of this schema. The re-verify procedure itself belongs to the service design, not this ICD.

## 4. Example queries

All of these were executed against the DDL above with test data (see finding T-0018).

**Search by name** — what the search screen needs: each printing owned, how many are in the machine, how many are out.

```sql
SELECT pr.name, pr.set_code, pr.collector_number, pr.scryfall_id,
       COUNT(pl.card_id)  AS in_machine,
       COUNT(co.card_id)  AS checked_out
FROM card_identity ci
JOIN printing pr       ON pr.scryfall_id = ci.scryfall_id
LEFT JOIN placement pl ON pl.card_id = ci.card_id
LEFT JOIN checkout co  ON co.card_id = ci.card_id
WHERE pr.name LIKE '%' || :q || '%'
  AND (pl.card_id IS NOT NULL OR co.card_id IS NOT NULL)
GROUP BY pr.scryfall_id
ORDER BY pr.name, pr.released_at;
```

**Find copies to retrieve** — what the planner needs: every copy of a card (any printing), cheapest first.
`cards_above` is the number of cards that must be dug out first.

```sql
SELECT pl.card_id, pl.pocket_id, pr.set_code, pr.collector_number,
       (SELECT COUNT(*) FROM placement x
         WHERE x.pocket_id = pl.pocket_id AND x.position > pl.position) AS cards_above
FROM placement pl
JOIN pocket k          ON k.pocket_id = pl.pocket_id AND k.role = 'storage'
JOIN card_identity ci  ON ci.card_id = pl.card_id
JOIN printing pr       ON pr.scryfall_id = ci.scryfall_id
WHERE pr.oracle_id = :oracle_id
ORDER BY cards_above;
```

**One pocket, top first** — for the calibration and review screens.

```sql
SELECT pl.position, pl.card_id, pr.name, pr.set_code, pr.collector_number
FROM placement pl
LEFT JOIN card_identity ci ON ci.card_id = pl.card_id
LEFT JOIN printing pr      ON pr.scryfall_id = ci.scryfall_id
WHERE pl.pocket_id = :pocket_id
ORDER BY pl.position DESC;
```

**Moxfield export** — one row per printing with its count. `:include_checked_out` = 1 exports the whole
collection (the normal case: a card in a deck is still owned); 0 exports only what is in the machine.

```sql
SELECT COUNT(*)            AS "Count",
       pr.name             AS "Name",
       pr.set_code         AS "Edition",
       pr.collector_number AS "Collector Number",
       pr.scryfall_id      AS scryfall_id
FROM card_identity ci
JOIN printing pr       ON pr.scryfall_id = ci.scryfall_id
LEFT JOIN placement pl ON pl.card_id = ci.card_id
LEFT JOIN checkout co  ON co.card_id = ci.card_id
WHERE pl.card_id IS NOT NULL
   OR (:include_checked_out = 1 AND co.card_id IS NOT NULL)
GROUP BY pr.scryfall_id
ORDER BY pr.name, pr.set_code, pr.collector_number;
```

The query returns everything Moxfield needs to pin a printing (count, name, set code, collector number).
**The exact CSV header Moxfield's collection import expects is not verified.** No official specification
was found; the column names above are [assumed]. Third-party descriptions disagree with each other
(one lists "Count, Name, Set Code, Collector Number, Condition, Language, Foil, Tags, Last Modified"
[verified: https://scrytics.com/blog/mtg-collection-import-export, 2026-12-01]; a converter script
targets a different header through Moxfield's deckstats import option
[verified: https://gist.github.com/Mikulas/e25265acd261662e7e0ec1b308e8c85f, 2026-12-01]). The exporter
task must copy the header from a real Moxfield export file. That is a formatting step on top of this
query and does not change the schema. Cards with no identity are left out of the export and stay in the review queue.

## 5. What other lanes can rely on, and what may still change

Stable for the rest of F1/F2 unless an ADR says otherwise:

- Log-is-truth: `move_log` and `ident_log` are append-only; `placement` is their replay.
- `pocket_id` and `card_id` are integers and never reused; `scryfall_id` is the printing key.
- Position 0 is the bottom of a pocket; the top card is the highest position.
- A pocket is `ok` or `suspect` (`pocket_state`); a suspect pocket is not picked from or filed onto.

Open until G2:

- In-flight moves and crash recovery (needs ICD-03). Section 3.6 records which pockets a fault makes suspect; what is written while a card is in the air is still open.
- The re-verify procedure and the `cause` vocabulary of `pocket_check_log`, once the service's pick-and-place state machine is designed.
- Whether `image_ref` captures are kept, and for how long (needs ICD-06 and a storage budget).
- Full-text search (SQLite FTS5) instead of `LIKE`, if `LIKE` proves slow on the Pi; not measured yet.
- Pocket address columns, once ICD-01 defines the coordinate system.
