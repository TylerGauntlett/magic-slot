"""The machine's own photos (ICD-04 section 2f, ICD-05 3.14; T-0454): `photos.py`, and `GET /photos/{card_id}` over HTTP.

As in `test_jobs.py`: a running service on the twin and the simulated camera. What a photo shows is asked of recognition's own hash,
against the picture the card really has (`shows`), and which card that is of the twin (`truth`).
"""
import shutil
import sqlite3
from collections import namedtuple

import cv2
import numpy as np
import pytest

import catalog_read
import photos
import station
from test_corrections import filed, rows
from test_jobs import Held, ask, ended, ready, start
from test_reverify_job import check, piled
from test_serve import running  # noqa: F401  (`running` is a fixture)

FILES = "SELECT card_id, file FROM service_photo"


def got(r, url):
    code, kind, body = r.get(url)
    assert (code, kind) == (200, "image/jpeg") and body[:3] == b"\xff\xd8\xff", (code, body[:80])
    return body


def shows(r, jpeg):
    """The printings the picture may be, by the hash of the whole of it: it is cut to the card and the right way up, or this is nobody."""
    recog, index = station._recog(), r.thread.machine.station.index
    picture = cv2.resize(cv2.imdecode(np.frombuffer(jpeg, np.uint8), cv2.IMREAD_COLOR), (recog.CANON_W, recog.CANON_H), interpolation=cv2.INTER_AREA)
    distances = recog.hamming(recog.hash_card(picture), index.hashes)
    assert distances.min() < 40, distances
    name = index.records[int(np.argmin(distances))]["name"]
    return {x["id"] for x in index.records if x["name"] == name}


def truth(r):
    """{card_id: the printing that lies there}."""
    return {card: r.hw.motion.pockets[p].stack[at].printing for card, p, at in rows(r, "SELECT card_id, pocket_id, position FROM placement")}


def on_disk(r):
    folder = r.service.folder / photos.FOLDER
    return {f.name for f in folder.iterdir()} if folder.exists() else set()


def urls(r):
    return {i["card_id"]: i["photo_url"] for i in ask(r, "GET", "/review", schema="ReviewQueue")["items"] if "photo_url" in i}


def test_every_card_filed_has_its_own_photo_wherever_it_is_listed(running):
    r, items = filed(running)
    lies, of = truth(r), urls(r)
    assert set(of) == {i["card_id"] for i in items} == set(lies)
    for card, url in of.items():
        assert lies[card] in shows(r, got(r, url)), card
        copy = next(c for c in ask(r, "GET", f"/printings/{next(i['guess'] for i in items if i['card_id'] == card)}/copies", schema="CopyList")["copies"]
                    if c["card_id"] == card)
        assert copy["photo_url"] == url
    big = cv2.imdecode(np.frombuffer(got(r, url), np.uint8), cv2.IMREAD_COLOR).shape
    assert big[0] > big[1] and big[0] <= photos.LONG_SIDE and len(on_disk(r)) == 3
    for card in ("999", "0", "-1", "x", "9" * 40, "1.jpg", "%2e%2e"):
        assert ask(r, "GET", f"/photos/{card}", want=404)["error"] == "not_found"


def test_a_browser_may_keep_a_photo_only_under_the_address_that_names_it(running):
    import http.client
    r, _ = filed(running)
    url = next(iter(urls(r).values()))
    for path, kept in ((url, True), (url.partition("?")[0], False), (url + "0", False)):
        c = http.client.HTTPConnection("127.0.0.1", r.port, timeout=20)
        c.request("GET", path)
        answer = c.getresponse()
        assert answer.status == 200 and ("immutable" in answer.getheader("cache-control")) == kept, path
        answer.read()
        c.close()


def test_a_check_of_a_pocket_replaces_the_photos_of_its_cards(running):
    r, pocket, item = piled(running)
    before = urls(r)
    with Held(r, "carrying") as held:                             # one card in: until the floor every card keeps the photo it had
        going = check(r, item)
        assert held.there.wait(20)
        assert urls(r) == before
        held.go()
        ended(r, going)
    after, lies = urls(r), truth(r)
    assert set(after) == set(before) == set(lies) and not set(after.values()) & set(before.values())
    assert all(lies[card] in shows(r, got(r, url)) for card, url in after.items())
    assert on_disk(r) == {file for _, file in rows(r, FILES)} and len(on_disk(r)) == 3
    card = next(iter(before))
    assert got(r, before[card]) == got(r, after[card])            # a page that still has the old address gets the newest


def test_photos_follow_the_cards_when_the_floor_says_which_reading_was_which(running):
    """`_rematch` answers which card each reading was after all: here two are told apart the other way round."""
    r, pocket, item = piled(running)
    seen = {}

    def swapped(m):
        real = m._rematch

        def rematch(start, job):
            real(start, job)
            a, b, c = [x["card"] for x in m.reads]
            seen.update({b: m.reads[0]["photo"], a: m.reads[1]["photo"], c: m.reads[2]["photo"]})
            return {a: b, b: a}
        m._rematch = rematch
    r.do(swapped)
    ended(r, check(r, item))
    assert dict(rows(r, FILES)) == seen and None not in seen.values() and on_disk(r) == set(seen.values())


def test_a_card_a_check_could_not_read_keeps_its_name_and_shows_the_picture_that_said_nothing(running):
    """T-0532, through the service: the middle card of three comes back as `none`. It is listed for review under its own `card_id`, with the new
    picture and why, the job says where it went and misses no card, and a person can say that it is another one."""
    r, pocket, item = piled(running)
    before, seen = urls(r), []
    top, middle, bottom = [c for c, in rows(r, f"SELECT card_id FROM placement WHERE pocket_id = {pocket} ORDER BY position DESC")]

    def deaf(m):
        real = m.station.identify

        def identify():
            seen.append(real())
            return {**seen[-1], "outcome": "none", "id": None, "name": None, "candidates": [], "reason": "no card found"} if len(seen) == 2 else seen[-1]
        m.station.identify = identify
    r.do(deaf)
    done = ended(r, check(r, item))
    assert len(seen) == 3 and done["state"] == "finished" and "message" not in done, done
    assert {x["card_id"]: x["placed"] for x in done["results"]} == {top: "pocket", middle: "reject_tray", bottom: "pocket"}
    of_it = lambda: next(i for i in ask(r, "GET", "/review", schema="ReviewQueue")["items"] if i["card_id"] == middle)
    after = urls(r)
    assert of_it()["reason"] == catalog_read.UNREAD and of_it()["guess"] and of_it()["photo_url"] == after[middle] != before[middle]
    assert set(after) == {top, middle, bottom} and on_disk(r) == {file for _, file in rows(r, FILES)} and rows(r, "SELECT * FROM missing") == []
    ask(r, "POST", f"/cards/{middle}/identity", {"scryfall_id": of_it()["guess"]}, "Identity")
    assert of_it()["outcome"] == "exact" and of_it()["reason"] == catalog_read.why("exact", 0, None)


def test_a_check_that_stops_before_the_floor_leaves_the_photos_as_they_were(running):
    r, pocket, item = piled(running)
    before = urls(r)
    with Held(r, "carrying") as held:
        going = check(r, item)
        assert held.there.wait(20)
        ask(r, "POST", f"/jobs/{going}/cancel", schema="Job", want=202)
        held.go()
        ended(r, going)
    assert urls(r) == before and {got(r, u)[:3] for u in before.values()} == {b"\xff\xd8\xff"}
    read = [p for p, in rows(r, "SELECT photo FROM service_reverify_read")]
    assert read and set(read) < on_disk(r)                        # kept with its reading: the check goes on from there
    ended(r, check(r, next(i for i in ask(r, "GET", "/attention")["items"] if i.get("where", {}).get("pocket_id") == pocket)))
    assert set(read) <= {f for _, f in rows(r, FILES)} == on_disk(r) and not set(urls(r).values()) & set(before.values())


# ---- a power cut -------------------------------------------------------------------------------------------------------

def test_a_power_cut_with_the_card_on_the_cup_keeps_the_photo_and_leaves_no_file_over(running, tmp_path):
    r = ready(running)
    held = Held(r, "at_dst_down")
    start(r, kind="intake")
    assert held.there.wait(30)
    after = tmp_path / "after"
    after.mkdir()
    for part in tmp_path.iterdir():
        if part.is_file() and part.name != "service.lock":
            shutil.copy(part, after)
        elif part.name in ("index", photos.FOLDER):
            shutil.copytree(part, after / part.name)
    (after / photos.FOLDER / "0123456789abcdef.jpg").write_bytes(b"written, and the power went before its row")
    r.hw.motion.power_loss()
    twin = r.hw.motion
    again = running(after, before=lambda hw: (setattr(hw, "motion", twin), setattr(hw, "camera_settings", r.hw.camera_settings)))
    again.until(lambda s: s["state"] == "idle")
    (card, url), = urls(again).items()
    assert truth(again)[card] in shows(again, got(again, url)) and on_disk(again) == {rows(again, FILES)[0][1]}
    held.free.set()


def test_a_catalog_without_its_photo_files_is_used_without_them(running, tmp_path):
    r, _ = filed(running)
    r.close()
    shutil.rmtree(tmp_path / photos.FOLDER)
    again = running(tmp_path)
    again.until(lambda s: s["state"] == "idle")
    assert urls(again) == {} and ask(again, "GET", "/review")["count"] == 3 and not rows(again, FILES)


def test_a_catalog_made_before_photos_gets_their_places(running, tmp_path):
    r, _ = filed(running)
    r.close()
    db = sqlite3.connect(tmp_path / "catalog.db")
    db.executescript("DROP TABLE service_photo; DROP TABLE service_settings; ALTER TABLE service_inflight DROP COLUMN photo; "
                     "ALTER TABLE service_reverify_read DROP COLUMN photo")
    db.close()
    again = running(tmp_path)
    again.until(lambda s: s["state"] == "idle")
    assert urls(again) == {} and on_disk(again) == set() and ask(again, "GET", "/settings", schema="Settings") == {"screen_dim_after_s": 300}
    for table in ("service_inflight", "service_reverify_read"):
        assert "photo" in {c[1] for c in rows(again, f"PRAGMA table_info({table})")}


# ---- photos are never worth stopping for ------------------------------------------------------------------------------------

def test_with_little_space_left_only_cards_for_review_keep_a_photo(running, monkeypatch):
    space = namedtuple("usage", "total used free")
    monkeypatch.setattr(photos.shutil, "disk_usage", lambda path: space(32 * 10 ** 9, 31 * 10 ** 9, photos.FREE_MIN - 1))
    r = ready(running)

    def surely(m):                                                # the second card is read for certain
        real, n = m.station.identify, []

        def identify():
            n.append(1)
            said = real()
            return {**said, "outcome": "exact", "candidates": [said["id"]]} if len(n) == 2 else said
        m.station.identify = identify
    r.do(surely)
    assert ended(r, start(r, kind="intake"))["done"] == 3
    cards = [c for c, in rows(r, "SELECT card_id FROM card ORDER BY card_id")]
    assert sorted(urls(r)) == [cards[0], cards[2]] == [c for c, _ in rows(r, FILES)] and len(on_disk(r)) == 2


@pytest.mark.parametrize("fault", ["folder", "picture"])
def test_a_photo_that_cannot_be_kept_stops_nothing(running, tmp_path, monkeypatch, fault):
    if fault == "folder":
        (tmp_path / photos.FOLDER).write_text("a file where the folder should be")
    else:
        monkeypatch.setattr(photos, "cut", lambda *a: 1 / 0)
    r = ready(running)
    assert ended(r, start(r, kind="intake"))["done"] == 3
    assert urls(r) == {} and r.status()["counts"]["review"] == 3 and r.status()["state"] == "idle"


def taken(running, monkeypatch):
    """What `photos.cut` was given for the first card of an intake, the function itself, and the printing of that card."""
    r = ready(running)
    real, given = photos.cut, []
    monkeypatch.setattr(photos, "cut", lambda *a: (given.append(a), real(*a))[1])
    ended(r, start(r, kind="intake"))
    return r, given[0], real, truth(r)[1]


def size(jpeg):
    return cv2.imdecode(np.frombuffer(jpeg, np.uint8), cv2.IMREAD_COLOR).shape[:2]


def test_a_picture_with_no_card_in_it_is_kept_whole_and_an_unnamed_card_as_it_hangs(running, monkeypatch):
    r, (recog, index, picture, cal, _), cut, _ = taken(running, monkeypatch)
    nobody = {"id": None, "name": None, "outcome": "none"}
    x, y, w, h = cal.window
    bare = np.full_like(picture, 90)
    bare[y:y + h, x:x + w] = cal.empty
    whole = size(cut(recog, index, bare, cal, nobody))
    assert max(whole) == photos.LONG_SIDE and whole[1] / whole[0] == pytest.approx(cal.frame[1] / cal.frame[0], rel=0.01)
    tall, wide = size(cut(recog, index, picture, cal, nobody))
    assert tall / wide == pytest.approx(88.9 / 63.5, rel=0.06)


def test_a_card_fed_in_upside_down_has_its_photo_the_right_way_up(running, monkeypatch):
    r, (recog, index, picture, cal, _), cut, lies = taken(running, monkeypatch)
    x, y, w, h = cal.window
    turned = picture.copy()
    turned[y:y + h, x:x + w] = picture[y:y + h, x:x + w][::-1, ::-1]
    for one in (picture, turned):
        said = index.identify(one, False, station=cal).record()
        assert said["outcome"] != "none" and lies in shows(r, cut(recog, index, one, cal, said))
