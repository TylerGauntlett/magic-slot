"""What the machine holds, over HTTP (ICD-04 sections 2 and 2.1; T-0351): `catalog_read.py` and its routes.

As in `test_serve.py` every test asks a running service through a socket, and every answer is held to `openapi.yaml`, a field it
does not list failing too. Most catalogs here are written as rows, as the service would write them, because no job over HTTP
checks out into a deck or loses a card yet.
"""
import ast
import random
import re
import statistics
import time
from pathlib import Path
from urllib.parse import quote

import pytest

import calibration
import catalog_read
import pickplace
import wall
from test_jobs import ask, ended, ready, start
from test_serve import running, storage  # noqa: F401  (`running` is a fixture)

AT = "2026-12-0{}T10:00:00+00:00"
SCHEMAS = {"/cards?q=a": "SearchResult", "/decks": "DeckList", "/review": "ReviewQueue", "/pockets": "PocketList",
           "/calibration": "CalibrationRecord"}


class Rows:
    """Writes a catalog on the machine's thread, by its own connection."""

    def __init__(self, db):
        self.db = db

    def printing(self, printing, name, code="tst", number="1"):
        self.db.execute("INSERT INTO printing VALUES (?, ?, ?, ?, '', ?, '', '', '')", (printing, f"name:{name}", name, code, number))

    def move(self, card, kind, src, dst, reason=None, deck=None, at=1):
        self.db.execute("INSERT INTO move_log (ts, card_id, kind, from_pocket, to_pocket, reason, deck_id) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (AT.format(at), card, kind, src, dst, reason, deck))
        self.db.execute("DELETE FROM placement WHERE card_id = ?", (card,))
        if dst is not None:
            self.db.execute("INSERT INTO placement SELECT ?, ?, COALESCE(MAX(position) + 1, 0) FROM placement WHERE pocket_id = ?", (card, dst, dst))

    def ident(self, card, printing, candidates=(), source="vision"):
        seq = self.db.execute("INSERT INTO ident_log (ts, card_id, scryfall_id, source, printing_sure) VALUES (?, ?, ?, ?, ?)",
                              (AT.format(1), card, printing, source, 0 if candidates else 1)).lastrowid
        self.db.executemany("INSERT INTO ident_candidate VALUES (?, ?, ?)", [(seq, n, p) for n, p in enumerate(candidates)])

    def card(self, printing, pocket, candidates=()):
        card = self.db.execute("INSERT INTO card (created_at) VALUES (?)", (AT.format(1),)).lastrowid
        self.ident(card, printing, candidates)
        self.move(card, "intake", None, pocket)
        return card


def write(r, fn):
    def on_its_thread(m):
        with m.db:
            return fn(Rows(m.db), m)
    r.until(lambda s: s["state"] == "idle")
    return r.do(on_its_thread)


def mixed(rows, m):
    """Cards stored, doubted, out in a deck and with none, missing, delivered, and in review. Returns their ids by name."""
    a, b, *_ = storage(m.db)
    for args in (("bolt-m10", "Lightning Bolt", "m10", "146"), ("bolt-2x2", "Lightning Bolt", "2x2", "117"), ("bolt-sta", "Lightning Bolt", "sta", "42"),
                 ("limdul", "Lim-Dûl's Vault", "all", "107"), ("odd", "100%_Real", "unk", "9")):
        rows.printing(*args)
    decks = {name: m.db.execute("INSERT INTO deck (name) VALUES (?)", (name,)).lastrowid for name in ("Atraxa", "Returned", "aggro")}
    c = {"stored": rows.card("bolt-m10", a), "doubted": rows.card("bolt-m10", b), "guess": rows.card("bolt-2x2", a, ("bolt-2x2", "bolt-sta")),
         "three": rows.card("bolt-sta", a, ("bolt-sta", "bolt-m10", "bolt-2x2")), "unread": rows.card(None, m.reject),
         "obstructed": rows.card("odd", m.reject), "delivered": rows.card("limdul", m.output), "in_deck": rows.card("bolt-m10", a),
         "in_deck_unread": rows.card(None, a), "in_no_deck": rows.card("bolt-2x2", a), "lost": rows.card("limdul", b),
         "lost_unread": rows.card(None, b), "returned": rows.card("bolt-m10", a), "written_off": rows.card("odd", a), "named": rows.card(None, a)}
    rows.ident(c["named"], "limdul", source="user")
    for card, deck, at in (("in_deck", "Atraxa", 3), ("in_deck_unread", "Atraxa", 2), ("in_no_deck", None, 4), ("returned", "Returned", 2)):
        rows.move(c[card], "checkout", m.output, None, "taken", decks.get(deck), at)
    rows.move(c["returned"], "intake", None, a, at=5)
    rows.move(c["lost"], "correction", b, None, "missing", at=5)
    rows.move(c["lost_unread"], "correction", b, None, "missing", at=6)
    rows.move(c["written_off"], "correction", a, None, "missing", at=6)
    rows.move(c["written_off"], "remove", None, None, "written_off", at=7)
    m.db.execute("INSERT INTO pocket_check_log (ts, pocket_id, event, cause) VALUES (?, ?, 'suspect', 'user')", (AT.format(7), b))
    return c, decks, a, b


def by(rows, key):
    return {row[key]: row for row in rows}


def test_an_empty_catalog(running):
    r = running(before=lambda hw: hw.motion.offsets.clear())          # and a machine that was never calibrated (T-0426)
    r.until(lambda s: s["state"] == "idle")
    got = {path: ask(r, "GET", path, schema=schema) for path, schema in SCHEMAS.items()}
    assert got["/cards?q=a"] == {"count": 0, "rows": []} and got["/decks"] == {"decks": [], "missing_cards": [], "printing_list": []}
    assert got["/review"] == {"count": 0, "matching": 0, "items": [], "printing_list": []}
    pockets = got["/pockets"]["items"]
    assert [p["pocket_id"] for p in pockets] == sorted(r.hw.motion.pockets) and not any(p["count"] for p in pockets)
    assert {p["state"] for p in pockets} == {"ok"}
    cal = got["/calibration"]
    assert cal["r_eff"] is None and not cal["pocket_cal"] and cal["camera"] == {"calibrated": False, "why": "not_taken"}
    assert not {"calibrated_at", "last_stop"} & set(cal)
    for path in ("/printings/bolt/copies", "/decks/1"):
        assert ask(r, "GET", path, want=404)["error"] == "not_found"


def test_a_search_counts_every_copy_where_it_is(running):
    r = running()
    write(r, mixed)
    rows = ask(r, "GET", "/cards?q=lightning%20bo", schema="SearchResult")["rows"]
    assert [(x["set"], x["collector_number"]) for x in rows] == [("2x2", "117"), ("m10", "146"), ("sta", "42")]
    row = by(rows, "scryfall_id")
    where = lambda x: [x[k] for k in ("in_machine", "checked_out", "missing", "not_retrievable", "not_connected", "printing_sure", "printings_possible")]
    assert where(row["bolt-m10"]) == [3, 1, 0, 1, 0, True, 1]        # stored, doubted, returned; one out
    assert where(row["bolt-2x2"]) == [1, 1, 0, 0, 0, False, 2]       # one copy is a guess, the other is not
    assert where(row["bolt-sta"]) == [1, 0, 0, 0, 0, False, 3]
    vault, = ask(r, "GET", "/cards?q=vault", schema="SearchResult")["rows"]
    assert where(vault) == [2, 0, 1, 0, 0, True, 1] and vault["name"] == "Lim-Dûl's Vault"


@pytest.mark.parametrize("q, found", [
    ("LIM-DUL", 1), ("lim-dûl’s", 1), (" vault ", 1), ("%", 1), ("_", 1), ("100%_r", 1), ("l%t", 0), ("limdul", 0), ("'", 1), ("' OR 1=1 --", 0),
    ("'; DROP TABLE card; --", 0), ("\x00", 0), ("x" * 12000, 0), ("é" * 2000, 0), ("100", 1)])
def test_what_a_person_types_is_only_text(running, q, found):
    """The two long ones stay under the 16 kB of address that the web server reads before any route is asked."""
    r = running()
    write(r, mixed)
    assert len(ask(r, "GET", f"/cards?q={quote(q)}", schema="SearchResult")["rows"]) == found
    assert r.status()["counts"]["stored"] == 6


def test_a_wrong_or_missing_parameter_gets_the_error_the_contract_names(running):
    r = running()
    write(r, mixed)
    for path in ("/cards", "/cards?q=", "/cards?q=%20%20", "/cards?q=%CC%81", "/cards?q=a&q=b", "/review?outcome=exact", "/review?outcome=",
                 "/review?candidates=3", "/review?candidates=02", "/cards?q=a&limit=0", "/cards?q=a&limit=101", "/cards?q=a&limit=", "/cards?q=a&limit=1.0",
                 "/cards?q=a&limit=5&limit=5", "/cards?q=a&after=nothing", "/cards?q=a&after=", "/cards?q=a&after=odd&after=odd", "/review?limit=0",
                 "/review?limit=x", "/review?after=x", "/review?after=", "/review?after=-1", "/review?after=1&after=1", "/review?after=" + "9" * 40, "/review?outcome=none&outcome=none", "/review?candidates=2%27"):
        assert ask(r, "GET", path, want=400)["error"] == "invalid", path
    for path in ("/decks/0", "/decks/-1", "/decks/x", "/decks/1.0", "/decks/%C2%B2", "/decks/" + "9" * 18, "/decks/" + "9" * 40, "/decks/null",
                 "/printings/nothing/copies", "/printings/%27%20OR%201=1/copies", "/printings/%FF/copies", "/printings/%00/copies"):
        assert ask(r, "GET", path, want=404)["error"] == "not_found", path


def test_the_copies_of_a_printing_say_where_each_is(running):
    r = running()
    c, decks, a, b = write(r, mixed)
    got = ask(r, "GET", "/printings/bolt-m10/copies", schema="CopyList")["copies"]
    same = {"scryfall_id": "bolt-m10", "outcome": "exact"}
    assert got == [{"card_id": c["stored"], "place": "pocket", "pocket_id": a, **same}, {"card_id": c["doubted"], "place": "pocket", "pocket_id": b, **same},
                   {"card_id": c["returned"], "place": "pocket", "pocket_id": a, **same},
                   {"card_id": c["in_deck"], "place": "checked_out", "deck_id": decks["Atraxa"], **same}]
    vault = by(ask(r, "GET", "/printings/limdul/copies", schema="CopyList")["copies"], "card_id")
    assert vault[c["delivered"]]["place"] == "retrieved_tray" and vault[c["lost"]]["place"] == "missing" and vault[c["named"]]["outcome"] == "user"
    odd = ask(r, "GET", "/printings/odd/copies", schema="CopyList")["copies"]
    assert [(x["card_id"], x["place"]) for x in odd] == [(c["obstructed"], "reject_tray")]     # and not the one written off
    out = by(ask(r, "GET", "/printings/bolt-2x2/copies", schema="CopyList")["copies"], "card_id")
    assert out[c["guess"]]["outcome"] == "name_only" and out[c["in_no_deck"]]["place"] == "checked_out" and "deck_id" not in out[c["in_no_deck"]]


def test_the_decks_and_the_missing_cards(running):
    r = running()
    c, decks, a, b = write(r, mixed)
    got = ask(r, "GET", "/decks", schema="DeckList")
    assert got["decks"] == [{"deck_id": decks["Atraxa"], "name": "Atraxa", "cards": 2, "out_since": AT.format(2)},
                            {"deck_id": None, "name": "No deck", "cards": 1, "out_since": AT.format(4)}]
    assert got["missing_cards"] == [{"card_id": c["lost_unread"], "last_pocket": b, "lost_at": AT.format(6)},
                                    {"card_id": c["lost"], "scryfall_id": "limdul", "name": "Lim-Dûl's Vault", "last_pocket": b, "lost_at": AT.format(5)}]
    assert got["printing_list"] == [{"scryfall_id": "limdul", "name": "Lim-Dûl's Vault", "set": "all", "collector_number": "107"}]
    counts = r.status()["counts"]
    assert counts["checked_out"] == sum(d["cards"] for d in got["decks"]) and counts["missing"] == len(got["missing_cards"])
    deck = ask(r, "GET", f"/decks/{decks['Atraxa']}", schema="Deck")
    assert [(x["card_id"], x["outcome"], x["place"]) for x in deck["copies"]] == [(c["in_deck"], "exact", "checked_out"), (c["in_deck_unread"], "none", "checked_out")]
    assert deck["out_since"] == AT.format(2) and [p["set"] for p in deck["printing_list"]] == ["m10"]
    assert ask(r, "GET", f"/decks/{decks['Returned']}", want=404)["error"] == "not_found"


def test_the_review_queue_and_its_two_lanes(running):
    r = running()
    c, *_ = write(r, mixed)
    got = ask(r, "GET", "/review", schema="ReviewQueue")
    assert [i["card_id"] for i in got["items"]] == [c["guess"], c["three"], c["unread"], c["obstructed"]] and got["count"] == 4 == r.status()["counts"]["review"]
    item = by(got["items"], "card_id")
    assert item[c["guess"]] == {"card_id": c["guess"], "outcome": "name_only", "guess": "bolt-2x2", "candidates": ["bolt-2x2", "bolt-sta"],
                                "reason": "The name is certain. The printing is one of 2."}
    assert item[c["three"]]["candidates"] == ["bolt-sta", "bolt-m10", "bolt-2x2"]
    assert item[c["unread"]]["candidates"] == [] and "guess" not in item[c["unread"]]
    assert item[c["obstructed"]]["outcome"] == "exact" and "reject tray" in item[c["obstructed"]]["reason"]
    assert {p["scryfall_id"] for p in got["printing_list"]} == {"bolt-2x2", "bolt-sta", "bolt-m10", "odd"}
    for query, cards in (("outcome=name_only", ["guess", "three"]), ("outcome=none", ["unread"]), ("candidates=2", ["guess"]),
                         ("outcome=name_only&candidates=2", ["guess"]), ("outcome=none&candidates=2", [])):
        part = ask(r, "GET", f"/review?{query}", schema="ReviewQueue")
        assert [i["card_id"] for i in part["items"]] == [c[k] for k in cards] and part["count"] == 4 and part["matching"] == len(cards), query


# ---- pages (T-0383) --------------------------------------------------------------------------------------------------------

def pages(r, path, schema, key, limit, between=lambda n: None):
    """Every page of `path`, in turn; `between(n)` runs after page n. Returns (the rows' `key`s, the answers)."""
    got, after = [], ""
    while True:
        got.append(ask(r, "GET", f"{path}{'&' if '?' in path else '?'}limit={limit}{after}", schema=schema))
        between(len(got))
        if "next" not in got[-1]:
            return [row[key] for page in got for row in page["rows" if schema == "SearchResult" else "items"]], got
        after = "&after=" + quote(got[-1]["next"])


@pytest.mark.parametrize("limit", (1, 2, 3, 4, 100))
def test_the_pages_are_the_whole_list_cut_up(running, limit):
    """Five printings match `l`, two of the four in the queue have a filter's outcome: also when the last page is just full."""
    r = running()
    c, *_ = write(r, mixed)
    whole = [x["scryfall_id"] for x in ask(r, "GET", "/cards?q=l", schema="SearchResult")["rows"]]
    assert len(whole) == 5
    keys, got = pages(r, "/cards?q=l", "SearchResult", "scryfall_id", limit)
    assert keys == whole and {p["count"] for p in got} == {5} and len(got) == -(-5 // limit)
    keys, got = pages(r, "/review", "ReviewQueue", "card_id", limit)
    assert keys == [c[k] for k in ("guess", "three", "unread", "obstructed")] and {(p["count"], p["matching"]) for p in got} == {(4, 4)}
    for page in got:                                                  # each page names what it shows, and no more
        assert {p["scryfall_id"] for p in page["printing_list"]} == {x for i in page["items"] for x in (*i["candidates"], i.get("guess")) if x}
    keys, got = pages(r, "/review?outcome=name_only", "ReviewQueue", "card_id", limit)
    assert keys == [c["guess"], c["three"]] and {(p["count"], p["matching"]) for p in got} == {(4, 2)} and len(got) == -(-2 // limit)


@pytest.mark.parametrize("seed", range(4))
def test_a_card_filed_answered_or_taken_out_between_two_pages_loses_and_repeats_none(running, seed):
    """What was there throughout comes exactly once and in order, whatever happens on either side of the page's edge, to the row the page
    ended with too. Names differ in capitals only, and numbers have letters: the order has every tie the catalog can have."""
    r, rng = running(), random.Random(seed)
    names = ["Ash", "ash", "Ash Two", "Lim-Dûl's Hash", "Zash", "bash"]

    def fill(rows, m):
        a, *_ = storage(m.db)
        for n in range(24):
            rows.printing(f"p{n:02}", names[n % 6], ("aaa", "bbb")[n // 6 % 2], ("7", "7a", "10", "7")[n // 6])
        return a, [rows.card(f"p{n:02}", a, (f"p{n:02}", f"p{(n + 1) % 24:02}")) for n in range(24) if n % 4]
    a, cards = write(r, fill)
    search, queue = "/cards?q=ash", "/review?candidates=2"
    at_first = {search: {f"p{n:02}" for n in range(24) if n % 4}, queue: set(cards)}
    for path, schema, key in ((search, "SearchResult", "scryfall_id"), (queue, "ReviewQueue", "card_id")):
        there = set(at_first[path])
        gone = set()

        def between(n):
            def change(rows, m):
                new = rng.randrange(24)
                rows.card(f"p{new:02}", a, (f"p{new:02}", f"p{(new + 1) % 24:02}"))
                left = [x for (x,) in m.db.execute("SELECT card_id FROM placement ORDER BY card_id")]
                out = rng.choice(left)
                printing, = m.db.execute("SELECT scryfall_id FROM card_identity WHERE card_id = ?", (out,)).fetchone()
                if rng.random() < 0.5:
                    rows.move(out, "remove", a, None, "written_off")
                else:
                    rows.ident(out, "p01", source="user")                       # answered: out of the queue, and its printing has a copy fewer
                gone.update((out, printing))
            write(r, change)
        keys, got = pages(r, path, schema, key, 3, between)
        assert len(keys) == len(set(keys)) and there - gone <= set(keys)
        if path == queue:
            assert keys == sorted(keys)
        else:
            order = {p: n for n, (p,) in enumerate(r.do(lambda m: m.db.execute(
                "SELECT scryfall_id FROM printing ORDER BY name COLLATE NOCASE, set_code, CAST(collector_number AS INTEGER), collector_number, scryfall_id").fetchall()))}
            assert [order[k] for k in keys] == sorted(order[k] for k in keys)
        now = pages(r, path, schema, key, 100)[0]
        at_first[queue] = set(pages(r, queue, "ReviewQueue", "card_id", 100)[0])
        assert set(keys) <= set(now) | gone


# ---- why a card was not read (T-0383) ---------------------------------------------------------------------------------------

def test_every_reason_recognition_gives_has_words():
    """The reasons are read from `recog.py`'s own text: one added or reworded there fails here until `catalog_read.WORDS` has it. The few
    that go only with a printing that is certain are named, because Review never shows those."""
    source = (Path(__file__).resolve().parents[1] / "recognition" / "recog.py").read_text()
    decide = source[source.index("def decide("):source.index("class Vision")]
    said = set()
    for node in ast.walk(ast.parse("class _:\n    " + decide)):
        if isinstance(node, ast.Assign) and any(getattr(t, "id", getattr(t, "attr", "")) in ("why", "reason") or isinstance(t, ast.Tuple) for t in node.targets):
            for part in ast.walk(node.value):
                if isinstance(part, ast.JoinedStr):
                    said.add("".join(v.value if isinstance(v, ast.Constant) else "7" for v in part.values))
                elif isinstance(part, ast.Constant) and isinstance(part.value, str) and " " in part.value:
                    said.add(part.value)
    said = {s for s in said if not any(s != t and s in t for t in said)}         # the text parts of an f-string
    sure = {"only printing", "printing chosen by hash alone", "collector line read", "only printing; collector line partly read",
            "only printing; collector line not read"}
    unsure = {s for s in said if s not in sure}
    assert {"no card found", "nearest hash is 7 bits away", "another card is almost as close", "7 printings look alike (no OCR)"} <= unsure and len(unsure) >= 9
    unsure |= {re.search(r'^RECOGNITION_FAILED = "(.+?)"', source, re.M)[1] + ": ValueError: x", pickplace.NOT_PHOTOGRAPHED}
    plain = catalog_read.why("none", 0, None)
    for reason in unsure:
        assert sum(bool(re.match(begins, reason)) for begins, _ in catalog_read.WORDS) == 1, reason
        assert catalog_read.why("none", 0, reason).startswith(plain + " ")
    assert all(any(re.match(begins, reason) for reason in unsure) for begins, _ in catalog_read.WORDS)
    assert catalog_read.why("none", 0, "words nobody wrote yet") == plain


def test_the_reason_of_a_reading_is_kept_and_worded(running):
    r = ready(running)
    answers = [{"outcome": "none", "id": None, "confidence": 0.1, "candidates": [], "reason": "another card is almost as close"},
               None, None]
    real = r.do(lambda m: m.station.identify)
    seen = []

    def identify():
        seen.append(real())
        return answers[len(seen) - 1] or seen[-1]
    r.do(lambda m: setattr(m.station, "identify", identify))
    assert ended(r, start(r, kind="intake"))["done"] == 3
    kept = r.do(lambda m: m.db.execute("SELECT reason FROM ident_log ORDER BY seq").fetchall())
    assert kept == [("another card is almost as close",), (seen[1]["reason"],), (seen[2]["reason"],)] and seen[1]["reason"]
    unread, *others = ask(r, "GET", "/review", schema="ReviewQueue")["items"]
    assert unread["reason"] == "The machine could not read this card. It looks almost the same as another card, so the machine did not guess."
    for item, (reason,) in zip(others, kept[1:]):
        assert item["reason"] == catalog_read.why("name_only", len(item["candidates"]), reason) and len(item["reason"].split(". ")) > 2, item


def test_the_cards_out_with_no_deck_open_as_a_deck_does(running):
    r = running()
    c, *_ = write(r, mixed)
    row = ask(r, "GET", "/decks", schema="DeckList")["decks"][-1]
    got = ask(r, "GET", "/decks/none", schema="Deck")
    assert {k: got[k] for k in ("deck_id", "name", "out_since")} == {k: row[k] for k in ("deck_id", "name", "out_since")} and row["deck_id"] is None
    assert got["copies"] == [{"card_id": c["in_no_deck"], "outcome": "exact", "scryfall_id": "bolt-2x2", "place": "checked_out"}] and row["cards"] == 1
    assert [p["scryfall_id"] for p in got["printing_list"]] == ["bolt-2x2"]
    write(r, lambda rows, m: rows.move(c["in_no_deck"], "intake", None, storage(m.db)[0], at=8))
    assert ask(r, "GET", "/decks/none", want=404)["error"] == "not_found"


def test_the_wall_map_and_a_column_that_is_away_or_gone(running):
    r = running()
    c, _, a, b = write(r, mixed)
    last = max(r.do(lambda m: list(wall.states(m.db))))
    pocket = by(ask(r, "GET", "/pockets", schema="PocketList")["items"], "pocket_id")
    assert pocket[b]["state"] == "suspect" and pocket[b]["cause"] == "user" and pocket[a]["state"] == "ok" and "cause" not in pocket[a]
    assert sum(p["count"] for p in pocket.values()) == r.status()["wall"]["capacity"]["filed"] + 3        # and three on the trays

    far = wall.column_pockets(last)[0]
    write(r, lambda rows, m: (rows.card("limdul", far), wall._log(m.db, last, "absent")))
    pocket = by(ask(r, "GET", "/pockets", schema="PocketList")["items"], "pocket_id")
    assert pocket[far]["state"] == "absent" and pocket[far]["count"] >= 1
    vault, = ask(r, "GET", "/cards?q=vault", schema="SearchResult")["rows"]
    away = vault["not_connected"]
    assert away >= 1 and vault["in_machine"] == 3 and away + vault["not_retrievable"] <= 3
    write(r, lambda rows, m: wall._log(m.db, last, "added"))
    vault, = ask(r, "GET", "/cards?q=vault", schema="SearchResult")["rows"]
    assert vault["not_connected"] == away                             # back on the wall, and not to be picked from until it is calibrated
    write(r, lambda rows, m: wall._log(m.db, last, "gone"))
    left = {p["pocket_id"] for p in ask(r, "GET", "/pockets", schema="PocketList")["items"]}
    assert not left & set(wall.column_pockets(last)) and a in left


def test_the_calibration_record_and_the_last_one_that_stopped(running):
    r = ready(running)
    job = start(r, kind="calibrate", what="bin", column=0, level=0)
    assert ended(r, job)["state"] == "finished"
    got = ask(r, "GET", "/calibration", schema="CalibrationRecord")
    held = r.do(lambda m: m.calibration_record())
    cal = by(got["pocket_cal"], "pocket_id")
    assert got["r_eff"] == held["r_eff"] > 0 and {x["level"]: x["dz"] for x in got["level_cal"]} == held["level_dz"]
    assert {p: (x["dx"], x["dy"]) for p, x in cal.items() if x["dx"] is not None} == held["offsets"] and held["offsets"]
    assert {p: x["floor_z"] for p, x in cal.items() if x["floor_z"] is not None} == held["floors"]
    assert got["camera"] == r.status()["camera"] and got["camera"]["calibrated"] and got["calibrated_at"] and "last_stop" not in got

    def stops(m):
        m.calibrate = lambda pockets: (_ for _ in ()).throw(calibration.CalibrationStopped(25, "no wall found"))
    r.do(stops)
    job = start(r, kind="calibrate", what="bin", column=0, level=0)
    end = ended(r, job)
    stop = ask(r, "GET", "/calibration", schema="CalibrationRecord")["last_stop"]
    assert stop == {"job_id": job, "message": "pocket 25: no wall found", "pocket_id": 25, "stopped_at": end["ended_at"]} and end["message"] == stop["message"]

    row = lambda job, what, state, because=None, message=None: write(r, lambda rows, m: m.db.execute(
        "INSERT INTO service_job (job_id, kind, request, state, started_at, ended_at, stopped_because, message) VALUES (?, 'calibrate', ?, ?, ?, ?, ?, ?)",
        (job, f'{{"kind": "calibrate", "what": "{what}"}}', state, AT.format(8), AT.format(8), because, message)))
    asked = lambda: ask(r, "GET", "/calibration", schema="CalibrationRecord").get("last_stop", {}).get("job_id")
    row("camera-1", "camera", "finished")
    assert asked() == job                                             # the camera's says nothing about the wall
    row("camera-2", "camera", "failed", "calibration_stopped", "The feed tray ran out")
    assert asked() == "camera-2" and "pocket_id" not in ask(r, "GET", "/calibration", schema="CalibrationRecord")["last_stop"]
    row("camera-3", "camera", "finished")
    assert asked() == job
    row("wall-1", "full", "finished")
    assert asked() is None


def test_a_filed_card_is_found_by_its_name_and_a_catalog_of_ids_is_named_at_the_next_start(running, tmp_path):
    """From the camera to the search: the names, sets and numbers are the card data's. A catalog made before T-0351 has ids there."""
    r = ready(running)
    assert ended(r, start(r, kind="intake"))["done"] == 3
    queue = ask(r, "GET", "/review", schema="ReviewQueue")
    index = {x["id"]: x for x in r.thread.machine.station.index.records}
    assert len(queue["items"]) == 3 and queue["printing_list"]
    for p in queue["printing_list"]:
        about = index[p["scryfall_id"]]
        assert (p["name"], p["set"], p["collector_number"]) == (about["name"], about["set"], about["collector_number"]) and p["name"] != p["scryfall_id"]
    guess = queue["items"][0]["guess"]
    find = lambda r: by(ask(r, "GET", f"/cards?q={quote(index[guess]['name'].upper())}", schema="SearchResult")["rows"], "scryfall_id").get(guess)
    before = find(r)
    assert before["in_machine"] >= 1 and before["set"] == index[guess]["set"]
    write(r, lambda rows, m: m.db.execute("UPDATE printing SET name = scryfall_id, oracle_id = scryfall_id, set_code = 'twin', set_name = 'Twin', collector_number = '0'"))
    assert find(r) is None
    r.close()
    again = running(tmp_path, cards=True)
    again.until(lambda s: s["state"] == "idle")
    assert find(again) == before


# ---- how long a search takes ----------------------------------------------------------------------------------------------

CARDS, MOVES, NAMES, PRINTINGS = 4100, 100_000, 2000, 3500           # four columns' capacity (ICD-04 `wall.capacity`), and a long history


def full(rows, m):
    rng, db = random.Random(1), m.db
    have = storage(db)
    for column in range(max(wall.states(db)) + 1, 4):
        db.executemany("INSERT INTO pocket (pocket_id, label, role, capacity, column_no) VALUES (?, ?, 'storage', 100, ?)",
                       [(p, f"far-{p}", column) for p in wall.column_pockets(column)])
        wall._log(db, column, "present")
        have += wall.column_pockets(column)
    word = lambda: "".join(rng.choice("bcdfglmnprst") + rng.choice("aeiou") for _ in range(rng.randint(2, 4)))
    names = [f"{word()} {word()} {word()}".title() for _ in range(NAMES)]
    p = lambda n: f"{n:08}-0000-4000-8000-{n:012}"                    # as long as Scryfall's: the sizes below are mostly ids
    for n in range(PRINTINGS):
        rows.printing(p(n), names[n % NAMES], f"s{n % 90}", str(n % 300))
    cards = []
    for n in range(CARDS):
        first = rng.randrange(PRINTINGS)
        cards.append(rows.card(p(first), have[n % len(have)], [p((first + k) % PRINTINGS) for k in range(3)] if n % 2 else ()))
    where = dict(db.execute("SELECT card_id, pocket_id FROM placement"))
    history = []
    for n in range(MOVES):                                            # each card there and back, so `placement` stays right
        card = cards[n // 2 % CARDS]
        a, b = where[card], have[(n // 2 * 7) % len(have)]
        history.append((AT.format(2), card, "transfer", *((b, a) if n % 2 else (a, b)), "dig"))
    db.executemany("INSERT INTO move_log (ts, card_id, kind, from_pocket, to_pocket, reason) VALUES (?, ?, ?, ?, ?, ?)", history)
    return names


def test_how_long_the_catalog_takes_when_it_is_full(running, capsys):
    """Printed, for the workflow's log: this computer's figure, not a Pi's. The limit only catches a query gone quadratic."""
    r = running()
    names = write(r, full)
    everything = f"/cards?q={max('aeiou', key=lambda v: sum(v in n.lower() for n in names))}&limit=100"       # the letter most names have
    assert r.status()["counts"]["stored"] == CARDS
    took = {}
    for path, schema in {f"/cards?q={quote(names[0][:6])}": "SearchResult", everything: "SearchResult", "/review?limit=100": "ReviewQueue", **SCHEMAS}.items():
        times = []
        for _ in range(5):
            t = time.perf_counter()
            body = r.get("/api/v1" + path)[2]
            times.append(time.perf_counter() - t)
        ask(r, "GET", path, schema=schema)
        took[path.replace(names[0][:6].split()[0], "<6 letters>")] = (statistics.median(times), len(body))
    with capsys.disabled():
        print(f"\n[timing, this computer, not a Pi] {CARDS} cards, {MOVES} moves, median of 5:",
              "; ".join(f"GET {p} {1000 * t:.0f} ms, {size / 1000:.0f} kB" for p, (t, size) in took.items()))
    assert max(t for t, _ in took.values()) < 5
    asked = {path: ask(r, "GET", path) for path in (everything, "/review?limit=100")}
    assert len(asked[everything]["rows"]) == 100 < asked[everything]["count"] and len(asked["/review?limit=100"]["items"]) == 100 < asked["/review?limit=100"]["matching"]
    assert max(took[path][1] for path in asked) < 100_000             # the largest pages there are (T-0383), against the whole lists' 453 and 572 kB with ids of five letters
