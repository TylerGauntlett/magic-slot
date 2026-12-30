"""What a person says a card is, and the two export files, over HTTP (ICD-04 sections 2 and 2.1; T-0441): `corrections.py`, `export.py`.

As in `test_serve.py` every test asks a running service through a socket, on the twin and the simulated camera, and every answer is
held to `openapi.yaml`, a field it does not list failing too.
"""
import csv
import io
import re
import time
from dataclasses import replace

import pytest

import api
import decklist
import export
from test_catalog_read import mixed, write
from test_jobs import JSON, Held, ask, ended, ready, start
from test_serve import running, storage  # noqa: F401  (`running` is a fixture)

SAYS = "SELECT scryfall_id, source, printing_sure, confidence FROM ident_log WHERE card_id = ? ORDER BY seq"


def rows(r, sql, *args):
    return r.do(lambda m: m.db.execute(sql, args).fetchall())


def records(r):
    return {x["id"]: x for x in r.thread.machine.station.index.records}


def filed(running):
    """Three cards filed by the camera, each `name_only` (no OCR here), and the queue that asks for their printings."""
    r = ready(running)
    assert ended(r, start(r, kind="intake"))["done"] == 3
    queue = ask(r, "GET", "/review", schema="ReviewQueue")
    assert queue["count"] == 3 and all(len(i["candidates"]) > 1 for i in queue["items"])        # the stand-ins have reprints
    return r, queue["items"]


def test_a_review_is_confirmed_a_page_at_a_time_and_all_or_none(running):
    r, (a, b, c) = filed(running)
    log = "SELECT COUNT(*) FROM ident_log"
    before, moves = rows(r, log), rows(r, "SELECT COUNT(*) FROM move_log")
    pick = {"card_id": a["card_id"], "scryfall_id": a["candidates"][1]}              # not the best guess
    for answers, want, code in (([pick, {"card_id": b["card_id"], "scryfall_id": "no such printing"}], 400, "invalid"),
                                ([pick, {"card_id": 999, "scryfall_id": b["guess"]}], 404, "not_found"), ([pick, pick], 400, "invalid"),
                                ([], 400, "invalid"), ([{"card_id": True, "scryfall_id": b["guess"]}], 400, "invalid"),
                                ([{"card_id": 10 ** 30, "scryfall_id": b["guess"]}], 400, "invalid"), ([{"card_id": a["card_id"]}], 400, "invalid"),
                                ("x", 400, "invalid"), ([7], 400, "invalid")):
        assert ask(r, "POST", "/review", {"answers": answers}, want=want)["error"] == code, answers
    assert rows(r, log) == before
    assert ask(r, "POST", "/review", {"answers": [pick, {"card_id": b["card_id"], "scryfall_id": b["guess"]}]}, "ReviewCount") == {"count": 1}
    assert r.status()["counts"]["review"] == 1 and [i["card_id"] for i in ask(r, "GET", "/review")["items"]] == [c["card_id"]]
    first, last = rows(r, SAYS, a["card_id"])
    assert first[:3] == (a["guess"], "vision", 0) and last == (a["candidates"][1], "user", 1, None)          # nothing overwritten
    assert ask(r, "POST", "/review", {"answers": [pick]}, want=404)["error"] == "not_found"                  # a second tap
    assert rows(r, "SELECT COUNT(*) FROM move_log") == moves


def test_a_card_is_corrected_to_another_name_and_found_under_it(running):
    r, (a, *_) = filed(running)
    index = records(r)
    name = index[a["guess"]]["name"]
    other = next(x for x in index.values() if x["name"] != name)
    path = f"/cards/{a['card_id']}/identity"
    for body, want, code in (({}, 400, "invalid"), ({"scryfall_id": 5}, 400, "invalid"), ([], 400, "invalid"), ({"scryfall_id": "nope"}, 400, "invalid")):
        assert ask(r, "POST", path, body, want=want)["error"] == code
    for card in ("999", "0", "-1", "x", "9" * 40):
        assert ask(r, "POST", f"/cards/{card}/identity", {"scryfall_id": other["id"]}, want=404)["error"] == "not_found"
    got = ask(r, "POST", path, {"scryfall_id": other["id"]}, "Identity")
    assert got == {"card_id": a["card_id"], "scryfall_id": other["id"], "name": other["name"], "printing_sure": True, "source": "user"}
    copies = ask(r, "GET", f"/printings/{other['id']}/copies", schema="CopyList")["copies"]
    assert {c["card_id"]: c["outcome"] for c in copies}[a["card_id"]] == "user"
    assert ask(r, "GET", "/review")["count"] == 2
    again = ask(r, "POST", path, {"scryfall_id": a["guess"]}, "Identity")            # a sure one can be corrected too (R4)
    assert again["name"] == name and len(rows(r, SAYS, a["card_id"])) == 3


def test_a_correction_is_taken_in_the_middle_of_a_cards_move(running):
    """The wanted card is on the cup when a person says it is another printing. The answer waits for nothing, the move ends, and the
    machine goes on by what the catalog says now: the job delivers no card that is not the one asked for, and no card is lost."""
    r, (a, *_) = filed(running)
    twin = r.hw.motion
    with Held(r, "carrying") as held:
        job = start(r, kind="retrieve", wanted=[{"scryfall_id": a["guess"], "count": 1}])
        assert held.there.wait(20)
        t0 = time.monotonic()
        for i in ask(r, "GET", "/review")["items"]:
            ask(r, "POST", f"/cards/{i['card_id']}/identity", {"scryfall_id": i["candidates"][1]}, "Identity")
        assert time.monotonic() - t0 < 5
        held.go()
        got = ended(r, job)
    assert got["state"] == "finished" and {x["scryfall_id"] for x in got["results"]} <= {a["guess"]}
    assert rows(r, SAYS, a["card_id"])[-1][:2] == (a["candidates"][1], "user")
    held_by = dict(rows(r, "SELECT pocket_id, COUNT(*) FROM placement GROUP BY pocket_id"))
    assert held_by == {p: len(x.stack) for p, x in twin.pockets.items() if x.stack} and sum(held_by.values()) == 3


def test_a_card_the_camera_could_not_read_is_named_and_one_that_left_is_no_card(running):
    r = running(cards=True)
    c, *_ = write(r, mixed)
    printing = next(iter(records(r)))
    assert ask(r, "POST", "/review", {"answers": [{"card_id": c["unread"], "scryfall_id": printing}]}, "ReviewCount")["count"] == 4
    item = next(i for i in ask(r, "GET", "/review", schema="ReviewQueue")["items"] if i["card_id"] == c["unread"])
    assert item["outcome"] == "exact" and "feed it in again" in item["reason"]        # it still lies on the reject tray
    for card in ("in_deck_unread", "lost_unread", "delivered"):
        assert ask(r, "POST", f"/cards/{c[card]}/identity", {"scryfall_id": printing}, "Identity")["card_id"] == c[card]
    ask(r, "POST", f"/cards/{c['written_off']}/identity", {"scryfall_id": printing}, want=404)


def test_without_card_data_nothing_can_be_named(running):
    r = running()
    c, *_ = write(r, mixed)
    for method, path, body in (("POST", f"/cards/{c['stored']}/identity", {"scryfall_id": "bolt-sta"}), ("GET", "/printings?q=bolt", None),
                               ("POST", "/review", {"answers": [{"card_id": c["guess"], "scryfall_id": "bolt-sta"}]})):
        assert ask(r, method, path, body, want=409)["error"] == "no_card_data"
    assert r.get(api.BASE + "/export/moxfield.csv")[0] == 200                          # the files need none


def test_every_printing_of_the_card_data_can_be_found(running):
    r = running(cards=True)
    index = records(r)
    r.until(lambda s: s["state"] == "idle")
    find = lambda q: ask(r, "GET", "/printings?q=" + q.replace(" ", "%20"), schema="PrintingList")
    for x in index.values():
        got = find(x["name"].upper())
        assert got["count"] == sum(y["name"] == x["name"] for y in index.values()) and x["id"] in {p["scryfall_id"] for p in got["rows"]}
        exact = find(f"{x['name']} {x['set'].upper()} {x['collector_number']}")["rows"]
        assert [p["scryfall_id"] for p in exact] == [x["id"]] and exact[0]["name"] == x["name"]
    assert find("no card is called this") == {"count": 0, "rows": []}
    assert find(next(iter(index.values()))["collector_number"])["count"] == 0          # a number alone names nothing
    for path in ("/printings", "/printings?q=", "/printings?q=%20", "/printings?q=a&q=b"):
        assert ask(r, "GET", path, want=400)["error"] == "invalid"


class Cards:
    """A station of made-up card data."""

    def __init__(self, *cards):
        from station import _recog
        self.index = _recog().Index([dict(zip(("id", "name", "set", "collector_number"), c)) for c in cards], [[0] * 32] * len(cards))

    def spelled(self):
        return [(decklist.plain(n), n) for n in self.index.by_name]

    def printing(self, i):
        row = self.index.records[self.index.row_of[i]]
        return row["name"], row["set"], row["collector_number"]


def test_the_name_asked_for_comes_first_and_a_long_list_is_cut_and_counted():
    import corrections
    many = Cards(("dj", "Bolt Bend", "war", "115"), ("lb", "Lightning Bolt", "m10", "146"), ("b", "Bolt", "x", "2"), ("ice", "Fire // Ice", "apc", "128"),
                 ("ice", "Fire // Ice", "apc", "128"), ("jotun", "Jötun Grunt", "csp", "8"), *((f"f{n}", "Forest", "lea", str(n)) for n in range(1, 81)))
    ids = lambda q: [p["scryfall_id"] for p in corrections.find_printings(many, [q])["rows"]]
    assert ids("bolt") == ["b", "dj", "lb"] and ids("BOLT m10") == ["lb"] and ids("fire ice") == ["ice"] and ids("jotun") == ["jotun"]
    got = corrections.find_printings(many, ["forest"])
    assert got["count"] == 80 and [p["collector_number"] for p in got["rows"]] == [str(n) for n in range(1, 51)]
    assert ids("forest 80") == ["f80"]


# ---- the exports -------------------------------------------------------------------------------------------------------

def file(r, path):
    code, kind, body = r.get(api.BASE + path)
    assert code == 200, body
    return kind, body.decode("utf-8")


def test_the_two_files_hold_every_card_that_is_owned_and_state_no_guess(running):
    r = running()
    _, decks, *_ = write(r, mixed)
    kind, text = file(r, "/export/moxfield.csv")
    got = list(csv.DictReader(io.StringIO(text, newline="")))
    assert kind == "text/csv; charset=utf-8" and tuple(got[0]) == export.COLUMNS
    assert {(x["Condition"], x["Language"], x["Foil"]) for x in got} == {("Near Mint", "English", "")}
    # `mixed`: missing, written off and never read cards are not there; the two best guesses are one row by name
    assert [(x["Count"], x["Name"], x["Edition"], x["Collector Number"], x["Scryfall ID"]) for x in got] == [
        ("1", "100%_Real", "unk", "9", "odd"), ("1", "Lightning Bolt", "2x2", "117", "bolt-2x2"), ("4", "Lightning Bolt", "m10", "146", "bolt-m10"),
        ("2", "Lightning Bolt", "", "", ""), ("2", "Lim-Dûl's Vault", "all", "107", "limdul")]
    kind, text = file(r, "/export/decklist.txt")
    assert kind == "text/plain; charset=utf-8" and text.splitlines() == [
        "1 100%_Real (UNK) 9", "1 Lightning Bolt (2X2) 117", "4 Lightning Bolt (M10) 146", "2 Lightning Bolt", "2 Lim-Dûl's Vault (ALL) 107"]
    names = decklist.Names(["100%_Real", "Lightning Bolt", "Lim-Dûl's Vault"])
    assert decklist.read(text, names) == ([("100%_Real", 1), ("Lightning Bolt", 7), ("Lim-Dûl's Vault", 2)], None)        # 2e reads it back
    stored = r.status()["counts"]
    assert sum(int(x["Count"]) for x in got) == 10 and stored["checked_out"] == 3
    one = f"?deck_id={decks['Atraxa']}"
    assert file(r, "/export/decklist.txt" + one)[1] == "1 Lightning Bolt (M10) 146\n"
    assert len(file(r, "/export/moxfield.csv" + one)[1].splitlines()) == 2
    for bad in ("999", "x", "", str(decks["Returned"]), f"{decks['Atraxa']}&deck_id={decks['Atraxa']}"):
        for path in ("moxfield.csv", "decklist.txt"):
            assert ask(r, "GET", f"/export/{path}?deck_id={bad}", want=404)["error"] == "not_found"


def test_an_empty_catalog_exports_an_empty_file(running):
    r = running()
    assert file(r, "/export/moxfield.csv")[1] == ",".join(export.COLUMNS) + "\r\n" and file(r, "/export/decklist.txt")[1] == ""


@pytest.mark.parametrize("name, called", [("Atraxa, Praetors' Voice", "atraxa-praetors-voice"), ("Jötun", "jotun"), ('a"\r\nX: y', "a-x-y"), ("竜", None), ("x" * 200, "x" * 60)])
def test_a_file_is_called_after_its_deck_in_plain_letters(running, name, called):
    import http.client
    r = running()

    def lent(rows, m):
        rows.printing("p", "Wear, \"Tear\"", "dgm", "135")
        deck = m.db.execute("INSERT INTO deck (name) VALUES (?)", (name,)).lastrowid
        card = rows.card("p", storage(m.db)[0])
        rows.move(card, "checkout", m.output, None, "taken", deck)
        return deck
    deck = write(r, lent)
    c = http.client.HTTPConnection("127.0.0.1", r.port, timeout=20)
    c.request("GET", f"{api.BASE}/export/moxfield.csv?deck_id={deck}")
    got = c.getresponse()
    body = got.read().decode()
    assert got.getheader("content-disposition") == f'attachment; filename="{called or f"deck-{deck}"}.csv"' and got.getheader("x") is None
    assert next(csv.DictReader(io.StringIO(body, newline="")))["Name"] == 'Wear, "Tear"'
    c.close()


# ---- a corrected card read again (ICD-05 3.4, T-0446) --------------------------------------------------------------------
# The machine alone, on the twin: `true` is what lies in a pocket, `scripted` what the camera says of it, best guess first.

import catalog  # noqa: E402
import catalog_read  # noqa: E402
from pickplace import Machine, T  # noqa: E402
from test_pickplace import A, B, C, INPUT, identity, scripted, setup  # noqa: E402


def say(m, card, printing):
    with m.db:
        m._printing_row(printing)
        m.db.execute("INSERT INTO ident_log (ts, card_id, scryfall_id, source, printing_sure) VALUES ('t', ?, ?, 'user', 1)", (card, printing))


def fed(true, reads, pocket=A):
    """Cards fed in one by one, first one at the bottom of `pocket`, each read as `reads` has it."""
    twin, m = setup(list(reversed(true)))
    scripted(twin, reads)
    return twin, m, [m.intake(pocket)["card_id"] for _ in true]


def out(twin, m, card, kind="checkout"):
    """`card`, on top of its pocket, leaves: lent to a deck or, as a `correction`, lost."""
    pocket, = m.db.execute("SELECT pocket_id FROM placement WHERE card_id = ?", (card,)).fetchone()
    assert m._top(pocket) == card
    with m.db:
        m._move(card, kind, pocket, None, "taken" if kind == "checkout" else "dropped")
    catalog.rebuild_placement(m.db)
    return twin.pockets[pocket].stack.pop().printing


def feed(twin, m, true, read, pocket=B):
    twin.load(INPUT, [true])
    scripted(twin, [read])
    return m.intake(pocket)["card_id"]


def check(twin, m, reads, pocket=A):
    m._mark(pocket, "user")
    scripted(twin, reads)
    assert m.reverify(pocket) == len(reads)


def count(m, table):
    return m.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def cards_in(m):
    """Cards of the catalog that were not removed."""
    return m.db.execute("SELECT COUNT(*) FROM card WHERE card_id NOT IN (SELECT card_id FROM move_log WHERE kind = 'remove')").fetchone()[0]


# how the camera took the card, what the person said, how the camera takes it the next time
AGAIN = [(["x"], "p", ["x"]), (["x"], "p", ["x", "y"]), (["x", "y"], "p", ["x", "y"]), (["x", "y"], "p", ["x"]), (["x", "y"], "p", ["y", "x"]), (["x", "y"], "p", ["y", "z"]),
         (["x", "x2"], "x2", ["x"]), (["x", "x2"], "x2", ["x", "x2"]), (["x", "x2"], "x3", ["x", "x2"]), (["x", "x2"], "x3", ["x"])]


@pytest.mark.parametrize("first, said, again", AGAIN)
def test_a_corrected_card_misread_as_before_stays_that_card(first, said, again):
    """In its pocket's check, twice over, and fed in again after it was lent and after it was lost."""
    twin, m, (card,) = fed([said], [first])
    say(m, card, said)
    kept = lambda: identity(m, card)[:2] == (said, "exact") and count(m, "card") == 1 and count(m, "missing") == count(m, "checkout") == 0 \
        and catalog.diff(twin, m.db) == {} and count(m, "review_queue") == 0
    for _ in range(2):
        check(twin, m, [again])
        assert kept()
    for kind, pocket in (("checkout", B), ("correction", C)):
        assert feed(twin, m, out(twin, m, card, kind), again, pocket) == card
        assert kept() and m.db.execute("SELECT source FROM ident_log ORDER BY seq DESC").fetchone()[0] == "user"


@pytest.mark.parametrize("read", [["x"], ["x", "y"]])
def test_a_real_copy_of_the_misread_printing_is_a_new_card_while_the_corrected_one_is_in_the_machine(read):
    twin, m, (card,) = fed(["p"], [["x"]])
    say(m, card, "p")
    new = feed(twin, m, "x", read)
    assert new != card and count(m, "card") == 2 and identity(m, new)[0] == "x" and identity(m, card)[:2] == ("p", "exact")
    # both lent: the real `x` is asked for first, whichever was lent first, and the corrected card is found by what is left
    out(twin, m, card), out(twin, m, new)
    assert feed(twin, m, "x", read) == new and feed(twin, m, "p", ["x"], C) == card
    assert count(m, "card") == 2 and count(m, "checkout") == 0 and identity(m, card)[:2] == ("p", "exact")


def test_a_sure_reading_of_a_printing_that_was_only_a_candidate_is_another_card():
    """A person confirmed the best guess `x` of `x`, `y`, and the card is lent. An exact `y` fed in is a new card; in the card's own
    pocket the same reading is the confirmed card."""
    twin, m, (card,) = fed(["x"], [["x", "y"]])
    say(m, card, "x")
    check(twin, m, [["y"]])
    assert count(m, "card") == 1 and count(m, "missing") == 0 and identity(m, card)[:2] == ("x", "exact")
    out(twin, m, card)
    new = feed(twin, m, "y", ["y"])
    assert new != card and count(m, "checkout") == 1 and identity(m, new)[:2] == ("y", "exact")


def test_a_corrected_card_in_the_checked_pocket_comes_before_a_lost_card_of_the_printing_read():
    twin, m, (card, lost) = fed(["p", "x"], [["x"], ["x"]])
    say(m, card, "p")
    out(twin, m, lost, "correction")
    check(twin, m, [["x"]])
    assert [c for c, in m.db.execute("SELECT card_id FROM missing")] == [lost] and catalog.diff(twin, m.db) == {} and count(m, "card") == 2


@pytest.mark.parametrize("reads", [[["x"], ["x"]], [["x"], ["x", "y"]], [["x", "y"], ["x"]]])
@pytest.mark.parametrize("bottom", [0, 1])
def test_a_corrected_card_beside_a_real_copy_keeps_its_place(reads, bottom):
    """`p`, misread as `x`, and a real `x` in one pocket: the stack's order says which is which."""
    twin, m, cards = fed([["p", "x"], ["x", "p"]][bottom], [["x"], ["x"]])
    say(m, cards[bottom], "p")
    check(twin, m, reads)
    assert catalog.diff(twin, m.db) == {} and count(m, "card") == 2 and count(m, "missing") == 0


@pytest.mark.parametrize("reads", [[["q"], ["p"]], [["q", "p"], ["p"]], [["q"], ["p", "q"]]])
def test_two_corrected_cards_that_are_each_others_old_misreading_keep_their_places(reads):
    """T-0451, found by the soak: `q` was read `p` and `p` read `q`, a person named both, and the camera says the same again. Each
    reading is the other card's printing now, but every card of the pocket was read, so the stack's order says which is which."""
    twin, m, cards = fed(["q", "p"], [reads[1], reads[0]])
    say(m, cards[0], "q"), say(m, cards[1], "p")
    check(twin, m, reads)
    assert catalog.replay(m.db)[A] == cards and catalog.diff(twin, m.db) == {} and count(m, "card") == 2 and count(m, "missing") == 0


NONE = []                                                         # `scripted`: the camera reads nothing


@pytest.mark.parametrize("stops", [False, True])
def test_two_corrected_cards_keep_their_places_under_a_card_that_could_not_be_read(stops):
    """T-0499: as above, with a third card on top that comes back as `none`. Its reading is kept for its place, so the two below it are
    not one place off; also when the service starts again after it. The unread card has its own row, on the reject tray (T-0532)."""
    twin, m, cards = fed(["q", "p", "z"], [["p"], ["q"], ["z"]])
    say(m, cards[0], "q"), say(m, cards[1], "p")
    m._mark(A, "user")
    scripted(twin, [NONE, ["q"], ["p"]])
    if stops:
        m.reverify_begin(A, *m.scratch[:2])
        assert m.reverify_one() == 1
        assert m.db.execute("SELECT step, scryfall_id FROM service_reverify_read").fetchall() == [("new", None)]
        m = Machine(twin, m.db)
    assert m.reverify(A) == 3 - stops
    assert catalog.replay(m.db)[A] == cards[:2] and catalog.replay(m.db)[m.reject] == [cards[2]] and identity(m, cards[2])[:2] == ("z", "exact")
    assert count(m, "missing") == 0 and count(m, "card") == 4 and identity(m, 4)[1] == "none" and cards_in(m) == 3
    assert count(m, "service_reverify_read") == 0 and m.suspect == set()


def test_a_card_is_settled_beside_one_that_could_not_be_read_at_its_own_place():
    """T-0499: two unsettled `x` or `y`, a card between them read as `none`. Every card of the pocket was read, so the order is evidence.
    With the `none` a stray on top, and the card between them taken away unseen, it is none: nothing is settled."""
    for stray in (False, True):
        twin, m, (low, mid, top) = fed(["x", "z", "y"], [["x", "y"], ["z"], ["y", "x"]])
        if stray:
            del twin.pockets[A].stack[1]
            twin.load(A, ["s"])
        check(twin, m, [NONE, ["y"], ["x"]] if stray else [["y"], NONE, ["x"]])
        assert [identity(m, c)[1] for c in (low, top)] == ["name_only" if stray else "exact"] * 2, stray
        assert catalog.replay(m.db)[A] == [low, top] and [c for c, in m.db.execute("SELECT card_id FROM missing")] == [mid] * stray


def test_an_exact_card_that_takes_an_unsettled_copys_reading_settles_nobody_as_the_wrong_printing():
    """T-0532, seed 27 of the physical soak at 50 %. From the top: a `y` and an `x`, both filed `x` or `y`, and a sure `y`. This time the first two are
    read surely and the last one is not. The sure `y` has the first claim to the reading `y`, so the card on top was left with the reading `x` of
    the one below it and was settled as an `x`, for good. The places alone say otherwise, so nothing is settled."""
    twin, m, (low, mid, top) = fed(["y", "x", "y"], [["y"], ["x", "y"], ["x", "y"]])
    check(twin, m, [["y"], ["x"], ["y", "x"]])
    assert [identity(m, c)[1] for c in (low, mid, top)] == ["exact", "name_only", "name_only"] and count(m, "missing") == 0


# ---- a card read as `none` gets its own row back at the floor (T-0532) ----

def missing(m):
    return [c for c, in m.db.execute("SELECT card_id FROM missing ORDER BY card_id")]


def reviewed(m):
    """{card: (outcome, reason)} as the Review screen has it."""
    return {i["card_id"]: (i["outcome"], i["reason"]) for i in catalog_read.review(m.db, [], [])["items"]}


@pytest.mark.parametrize("at", [0, 1, 2])                         # from the top
@pytest.mark.parametrize("filed", [["z"], ["z", "w"], "named"])
def test_the_one_card_that_could_not_be_read_keeps_its_own_row(at, filed):
    true, first = ["x", "y"], [["x"], ["y"]]
    true.insert(2 - at, "z"), first.insert(2 - at, ["w"] if filed == "named" else filed)
    twin, m, cards = fed(true, first)
    mine = cards[2 - at]
    if filed == "named":
        say(m, mine, "z")
    twin.load(m.reject, ["old"])                                  # one an intake could not read lies on the tray already
    with m.db:
        m._move(m._new_card(None, None), "intake", None, m.reject, "reject")
    catalog.rebuild_placement(m.db)
    m._set_height(m.reject, T)
    was = identity(m, mine)
    reads = [[p] for p in reversed(true)]
    reads[at] = NONE
    check(twin, m, reads)
    assert catalog.replay(m.db)[m.reject] == [4, mine] and missing(m) == [] and cards_in(m) == 4 and catalog.diff(twin, m.db).keys() <= {m.reject}
    assert identity(m, mine) == was                               # what was known of it still is
    assert [k for k, in m.db.execute("SELECT kind FROM move_log WHERE card_id = 5 ORDER BY seq")] == ["intake", "remove"] and identity(m, 5)[1] == "none"
    assert reviewed(m)[mine] == (was[1], catalog_read.UNREAD) and catalog_read.UNREAD != reviewed(m)[4][1]
    say(m, mine, "z")                                             # a person looked: from then on it is a card like any other on this tray
    assert reviewed(m)[mine] == ("exact", catalog_read.why("exact", 0, None))
    assert Machine(twin, m.db).state == "IDLE"


def test_the_only_card_of_a_pocket_that_could_not_be_read_keeps_its_row():
    """No reading is left for the match at all."""
    twin, m, (card,) = fed(["x"], [["x"]])
    check(twin, m, [NONE])
    assert catalog.replay(m.db)[m.reject] == [card] and missing(m) == [] and cards_in(m) == 1 and A not in m.suspect


def test_two_cards_that_could_not_be_read_are_told_apart_by_nobody():
    twin, m, cards = fed(["x", "y", "z"], [["x"], ["y"], ["z"]])
    check(twin, m, [NONE, ["y"], NONE])
    assert missing(m) == [cards[0], cards[2]] and catalog.replay(m.db)[m.reject] == [4, 5] and catalog.replay(m.db)[A] == [cards[1]]


def test_an_unread_card_at_another_place_or_beside_a_card_too_many_is_nobodys():
    """A stray on top of the pile, and the card under it taken away unseen: the one `none` is not where that card lay. And with a card
    nobody cataloged at the bottom the places prove nothing, although the one `none` is where the missing one lay."""
    twin, m, (low, mid, top) = fed(["x", "z", "y"], [["x"], ["z"], ["y"]])
    del twin.pockets[A].stack[1]
    twin.load(A, ["s"])
    check(twin, m, [NONE, ["y"], ["x"]])
    assert missing(m) == [mid] and catalog.replay(m.db)[m.reject] == [4] and catalog.replay(m.db)[A] == [low, top]

    twin, m, (low, top) = fed(["x", "z"], [["x"], ["z"]])
    twin.pockets[A].stack.insert(0, replace(twin.pockets[A].stack[0], uid=99, printing="w"))
    check(twin, m, [NONE, ["x"], ["w"]])
    assert missing(m) == [top] and catalog.replay(m.db)[m.reject] == [3] and catalog.replay(m.db)[A] == [4, low]


@pytest.mark.parametrize("meanwhile", ["named", "taken"])
def test_an_unread_card_a_person_named_or_took_during_the_check_stays_as_they_left_it(meanwhile):
    twin, m, (low, top) = fed(["x", "z"], [["x"], ["z"]])
    m._mark(A, "user")
    scripted(twin, [NONE, ["x"]])
    m.reverify_begin(A, *m.scratch[:2])
    assert m.reverify_one() == 1
    if meanwhile == "named":
        say(m, 3, "z")
    else:
        twin.pockets[m.reject].stack.clear()
        with m.db:
            m._move(3, "remove", m.reject, None, "taken")
        catalog.rebuild_placement(m.db)
        m._set_height(m.reject, 0.0)
    assert m.reverify_one() == 1 and m.reverify_one() == 0
    assert missing(m) == [top] and catalog.replay(m.db).get(m.reject, []) == ([3] if meanwhile == "named" else [])


def test_a_stray_that_cannot_be_read_in_the_place_of_a_card_taken_unseen_goes_by_that_cards_name_until_a_person_looks():
    """The one case it gets wrong: somebody took `z` out and put `s` exactly where it lay, and `s` cannot be read. The catalog says that `z` lies
    on the reject tray. The review list says that nothing was read there, and the person's answer makes the row the card's."""
    twin, m, (low, mid, top) = fed(["x", "z", "y"], [["x"], ["z"], ["y"]])
    card = twin.pockets[A].stack[1]
    twin.pockets[A].stack[1] = replace(card, uid=99, printing="s")
    check(twin, m, [["y"], NONE, ["x"]])
    assert catalog.replay(m.db)[m.reject] == [mid] and identity(m, mid)[0] == "z" and missing(m) == [] and cards_in(m) == 3 == twin.count()
    assert reviewed(m) == {mid: ("exact", catalog_read.UNREAD)}
    say(m, mid, "s")
    assert catalog.diff(twin, m.db) == {} and reviewed(m)[mid][1] != catalog_read.UNREAD


def test_a_card_made_because_another_reading_took_its_row_is_removed_at_the_floor():
    """T-0499, with no corrected card at all: `y`, sure when it was filed, is read `x` or `y` and takes the row of the `x` under it, whose
    own reading then makes a new card. The floor gives both their rows, and the new card was never one."""
    twin, m, cards = fed(["x", "y"], [["x"], ["y"]])
    check(twin, m, [["x", "y"], ["x"]])
    assert catalog.replay(m.db)[A] == cards and cards_in(m) == 2 and count(m, "card") == 3 and count(m, "missing") == 0
    assert m.db.execute("SELECT kind, reason FROM move_log WHERE card_id = 3 ORDER BY seq DESC").fetchone() == ("remove", "rematch")
    assert [identity(m, c)[:2] for c in cards] == [("x", "exact"), ("y", "exact")]
    twin.load(A, ["w"])                                           # a card nobody cataloged stays the new card it is
    check(twin, m, [["w"], ["x", "y"], ["x"]])
    assert catalog.diff(twin, m.db) == {} and cards_in(m) == 3 and count(m, "missing") == 0


def test_a_catalog_whose_readings_had_no_place_for_none_still_opens():
    """`service_reverify_read.scryfall_id` was NOT NULL before T-0499. A check that had stopped then goes on, its readings kept, and the next
    card read as `none` is kept too."""
    twin, m, cards = fed(["q", "p", "z", "w"], [["p"], ["q"], ["z"], ["w"]])
    say(m, cards[0], "q"), say(m, cards[1], "p")
    m._mark(A, "user")
    scripted(twin, [["w"], NONE, ["q"], ["p"]])
    m.reverify_begin(A, *m.scratch[:2])
    m.reverify_one()
    read = m.db.execute("SELECT * FROM service_reverify_read").fetchall()
    ddl, = m.db.execute("SELECT sql FROM sqlite_master WHERE name = 'service_reverify_read'").fetchone()
    old = re.sub(r"scryfall_id TEXT, .*", "scryfall_id TEXT NOT NULL,", ddl)
    assert old != ddl
    with m.db:
        m.db.execute("DROP TABLE service_reverify_read")
        m.db.execute(old)
        m.db.execute(f"INSERT INTO service_reverify_read VALUES ({','.join('?' * len(read[0]))})", read[0])
    m = Machine(twin, m.db)
    assert m.db.execute("SELECT * FROM service_reverify_read").fetchall() == read
    assert m.db.execute("SELECT sql FROM sqlite_master WHERE name = 'service_reverify_read'").fetchone()[0].split("(", 1)[1] == ddl.split("(", 1)[1]
    assert m.reverify(A) == 3 and catalog.replay(m.db)[A] == [*cards[:2], cards[3]]


def test_a_corrected_card_does_not_take_the_sure_reading_of_an_unsettled_card():
    """T-0451, found by the soak: `q`, read `p` or `q` first and named by a person, lies over a `p` read `q` or `p`. The `p` is read
    surely this time, which is what the camera once said of the `q` above it. It stays with the card it may be, in its place."""
    twin, m, cards = fed(["p", "q"], [["q", "p"], ["p", "q"]])
    say(m, cards[1], "q")
    check(twin, m, [["q", "p"], ["p"]])
    assert catalog.replay(m.db)[A] == cards and count(m, "card") == 2 and count(m, "missing") == 0


@pytest.mark.parametrize("stray", [["x"], ["x", "y"]])
def test_a_stray_read_as_the_old_misreading_does_not_take_the_corrected_cards_place(stray):
    """A real `x` nobody cataloged lies on the corrected card, which is read right this time. Card by card the stray takes the
    corrected card and the `p` makes a new one; the floor gives each its own."""
    twin, m, (card,) = fed(["p"], [["x"]])
    say(m, card, "p")
    twin.load(A, ["x"])
    check(twin, m, [stray, ["p"]])
    assert catalog.diff(twin, m.db) == {} and count(m, "card") == 2 and count(m, "missing") == 0
    new = 3 - card
    assert identity(m, card)[:2] == ("p", "exact") and identity(m, new)[:2] == ("x", "exact" if len(stray) == 1 else "name_only")


def test_a_card_made_for_a_reading_that_was_another_cards_is_removed():
    """The corrected card's reading `x`, `z` takes the `name_only` card under it, whose own `y` then makes a new card. At the floor
    each has its card, and the new one was never a card."""
    twin, m, (under, card) = fed(["y", "p"], [["x", "y"], ["x"]])
    say(m, card, "p")
    check(twin, m, [["x", "z"], ["y"]])
    assert cards_in(m) == 2 and count(m, "missing") == 0 and catalog.replay(m.db)[A] == [under, card]
    assert m.db.execute("SELECT kind, reason FROM move_log WHERE card_id NOT IN (?, ?) ORDER BY seq DESC", (under, card)).fetchone() == ("remove", "rematch")
    assert identity(m, card)[:2] == ("p", "exact") and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("both", ["fed", "found"])
def test_an_unsettled_card_is_not_settled_by_a_reading_that_may_be_a_corrected_cards(both):
    """A `name_only` `x` or `y` and a corrected card once read `x` are both lost, and an exact `x` turns up. It is taken for the first,
    which stays on Review; without the corrected card it would be settled."""
    for corrected in (True, False):
        twin, m, (unsure, card) = fed(["y", "p"], [["x", "y"], ["x"]])
        say(m, card, "p")
        gone = out(twin, m, card, "correction") if corrected else None
        if not corrected:
            m.retrieve(card)
        true = out(twin, m, unsure, "correction")
        if both == "fed":
            assert feed(twin, m, gone or true, ["x"]) == unsure
        else:
            twin.load(B, [gone or true])
            check(twin, m, [["x"]], B)
        assert identity(m, unsure)[1] == ("name_only" if corrected else "exact")
        assert count(m, "card") == 2


def test_a_card_named_by_a_person_during_the_check_is_kept():
    """The answer arrives between the card's photo and the floor (`corrections.py` waits for no job)."""
    twin, m, (card, other) = fed(["p", "q"], [["x"], ["q"]])
    m._mark(A, "user")
    scripted(twin, [["q"], ["x"]])
    m.reverify_begin(A, *m.scratch[:2])
    assert m.reverify_one() == m.reverify_one() == 1
    say(m, card, "p"), say(m, other, "r")
    assert m.reverify_one() == 0
    assert identity(m, card)[0] == "p" and identity(m, other)[0] == "r" and count(m, "card") == 2 and count(m, "missing") == 0
    assert Machine(twin, m.db).state == "IDLE"


@pytest.mark.parametrize("n", [1, 2])
def test_a_check_that_stopped_and_goes_on_still_tells_a_stray_from_the_corrected_card(n):
    """T-0306: the readings kept over a stop have their candidates and their step (`new`). A stray read as the corrected card was
    misread before takes its row, and the card's own reading makes a new one; the service restarts after `n` cards. The floor
    gives each its own again, the stray with both its candidates."""
    twin, m, (card,) = fed(["p"], [["x"]])
    say(m, card, "p")
    twin.load(A, ["x"])
    m._mark(A, "user")
    scripted(twin, [["x", "w"], ["p"]])
    m.reverify_begin(A, *m.scratch[:2])
    for _ in range(n):
        assert m.reverify_one() == 1
    m = Machine(twin, m.db)
    assert m.reverify(A) == 2 - n and m.suspect == set()
    assert identity(m, card)[0] == "p" and identity(m, 2)[:2] == ("x", "name_only")
    assert m.db.execute("SELECT scryfall_id FROM card_option WHERE card_id = 2 ORDER BY rank").fetchall() == [("x",), ("w",)]
    assert count(m, "card") == 2 and count(m, "missing") == 0


def test_a_card_named_twice_and_one_made_in_the_check_keep_the_persons_last_answer():
    """Named again to a printing no reading ever gave, and the check's own new card named before the floor: both answers stand."""
    twin, m, (card,) = fed(["p"], [["x"]])
    say(m, card, "p")
    twin.load(A, ["x"])
    m._mark(A, "user")
    scripted(twin, [["x"], ["p"]])
    m.reverify_begin(A, *m.scratch[:2])
    m.reverify_one(), m.reverify_one()
    say(m, 2, "r")                                                # the `p` made card 2, for the stray took card 1
    assert m.reverify_one() == 0 and identity(m, 2)[0] == "r" and identity(m, card)[0] == "p" and count(m, "card") == 2
    twin, m, (card,) = fed(["p"], [["x"]])
    say(m, card, "p")
    m._mark(A, "user")
    scripted(twin, [["p"]])
    m.reverify_begin(A, *m.scratch[:2])
    m.reverify_one()
    say(m, card, "r")
    assert m.reverify_one() == 0 and identity(m, card)[0] == "r" and count(m, "card") == 1 and count(m, "missing") == 0


def test_a_lost_corrected_card_comes_after_every_other_card_a_reading_can_be():
    twin, m, (card,) = fed(["p"], [["x", "y"]])
    say(m, card, "p")
    unsure = feed(twin, m, "x", ["z", "x"])                       # `name_only`, `z` first, truly `x`
    out(twin, m, card, "correction")
    check(twin, m, [["x"]], B)
    assert identity(m, unsure)[:2] == ("x", "exact") and [c for c, in m.db.execute("SELECT card_id FROM missing")] == [card]
    twin.load(C, ["y"])                                           # `y` was only a candidate: a sure one is another card
    check(twin, m, [["y"]], C)
    assert [c for c, in m.db.execute("SELECT card_id FROM missing")] == [card] and count(m, "card") == 3


def test_a_pair_is_told_apart_by_what_the_camera_said_not_by_an_answer_given_since():
    """A pocket read one card high, and before the card is seen again a person corrects it (`_one_or_two`). The same reading twice may
    be one card seen twice, whatever the person said."""
    _, m, (card,) = fed(["p"], [["x"]])
    ctx = {"src": A, "scryfall_id": "x", "candidates": None}
    m.resolve_base = 0.0
    before = [m._one_or_two(ctx, high * T) for high in (0.0, 0.6, 1.0)]
    say(m, card, "p")
    assert [m._one_or_two(ctx, high * T) for high in (0.0, 0.6, 1.0)] == before == [1, None, 2]
