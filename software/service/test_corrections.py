"""What a person says a card is, and the two export files, over HTTP (ICD-04 sections 2 and 2.1; T-0441): `corrections.py`, `export.py`.

As in `test_serve.py` every test asks a running service through a socket, on the twin and the simulated camera, and every answer is
held to `openapi.yaml`, a field it does not list failing too.
"""
import csv
import io
import time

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
