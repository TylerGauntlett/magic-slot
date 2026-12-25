"""What the machine holds, over HTTP (ICD-04 sections 2 and 2.1; T-0351): `catalog_read.py` and its routes.

As in `test_serve.py` every test asks a running service through a socket, and every answer is held to `openapi.yaml`, a field it
does not list failing too. Most catalogs here are written as rows, as the service would write them, because no job over HTTP
checks out into a deck or loses a card yet.
"""
import random
import statistics
import time
from urllib.parse import quote

import pytest

import calibration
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
    assert got["/cards?q=a"] == {"rows": []} and got["/decks"] == {"decks": [], "missing_cards": [], "printing_list": []}
    assert got["/review"] == {"count": 0, "items": [], "printing_list": []}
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
                 "/review?candidates=3", "/review?candidates=02", "/review?outcome=none&outcome=none", "/review?candidates=2%27"):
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
        assert [i["card_id"] for i in part["items"]] == [c[k] for k in cards] and part["count"] == 4, query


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
    for n in range(PRINTINGS):
        rows.printing(f"p{n}", names[n % NAMES], f"s{n % 90}", str(n % 300))
    cards = []
    for n in range(CARDS):
        first = rng.randrange(PRINTINGS)
        cards.append(rows.card(f"p{first}", have[n % len(have)], [f"p{(first + k) % PRINTINGS}" for k in range(3)] if n % 2 else ()))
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
    assert r.status()["counts"]["stored"] == CARDS
    took = {}
    for path, schema in {f"/cards?q={quote(names[0][:6])}": "SearchResult", **SCHEMAS}.items():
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
