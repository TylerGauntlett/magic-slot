"""`GET /events` over a socket (ICD-04 2g; T-0376): `events.py`.

As in `test_jobs.py` a running service on the twin is asked, and every event is held to `openapi.yaml`, a field it does not list
failing too. `Listener` is a page: it reads the stream on a thread of its own and keeps what the page would show.
"""
import json
import os
import signal
import socket
import subprocess
import sys
import threading
import time

import api
import attention
import events
import serve
from test_attention import answer, closes, one
from test_jobs import Held, ask, ended, ready, start, waiting
from test_serve import running, storage, validate  # noqa: F401  (`running` is a fixture)

SCHEMAS = {"status": "Status", "job_progress": "Job", "attention": "AttentionItem", "review": "ReviewCount"}
GET = f"GET {api.BASE}/events HTTP/1.1\r\nHost: localhost\r\n"


class Listener:
    def __init__(self, port, more=""):
        self.sock = socket.create_connection(("127.0.0.1", port), timeout=60)
        self.sock.sendall(f"{GET}{more}\r\n".encode())
        self.file = self.sock.makefile("rb")
        self.code = int(self.file.readline().split()[1])
        self.headers = dict(line.decode().strip().lower().split(": ", 1) for line in iter(self.file.readline, b"\r\n"))
        self.got, self.clean, self.news = [], None, threading.Condition()       # [(when, name, data)]; clean: how the stream ended
        self.thread = threading.Thread(target=self._read, daemon=True)
        self.thread.start()

    def _read(self):
        text, clean = b"", False
        try:
            while size := int(self.file.readline() or b"-1", 16):
                if size < 0:
                    break
                text += self.file.read(size)
                self.file.readline()
                *whole, text = text.split(b"\n\n")
                with self.news:
                    self.got += [(time.monotonic(), *self._event(e.decode())) for e in whole if not e.startswith(b"retry: ")]
                    self.news.notify_all()
            else:
                clean = text == b""                              # the last chunk of a whole answer, after a whole event
        except (OSError, ValueError):
            pass
        with self.news:
            self.clean = clean
            self.news.notify_all()

    @staticmethod
    def _event(text):
        name, data = text.split("\n")                            # one line of data
        assert name.startswith("event: ") and data.startswith("data: "), text
        return name[7:], json.loads(data[6:])

    def of(self, name):
        with self.news:
            return [data for _, n, data in self.got if n == name]

    def until(self, what, seconds=20):
        """What `what()` gives, as soon as it is true."""
        with self.news:
            assert self.news.wait_for(what, seconds), [(n, d) for _, n, d in self.got[-6:]]
            return what()

    def item(self, kind, closed=False, seconds=20):
        return self.until(lambda: next((d for _, n, d in self.got if n == "attention" and d["kind"] == kind and ("closed_at" in d) == closed), None), seconds)

    def picture(self):
        """What a page that follows ICD-04 2g shows now."""
        items, out = {}, {}
        for _, name, data in list(self.got):
            if name != "attention":
                out[name] = data
            elif "closed_at" in data:
                items.pop(data["id"], None)
            else:
                items[data["id"]] = data
        return {**out, "attention": items}

    def close(self):
        self.sock.shutdown(socket.SHUT_RDWR)
        self.sock.close()
        self.thread.join(5)


def page(r, **kw):
    p = Listener(r.port, **kw)
    assert (p.code, p.headers["content-type"], p.headers["cache-control"]) == (200, "text/event-stream", "no-store")
    p.until(lambda: any(n == "status" for _, n, _ in p.got))
    return p


def checked(p):
    for _, name, data in p.got:
        validate(data, SCHEMAS[name])
    return p


def same_as_asked(r, p, seconds=5):
    """The page ends up with what the plain routes say."""
    end = time.monotonic() + seconds
    while True:
        asked = {"status": r.status(), "attention": {i["id"]: i for i in ask(r, "GET", "/attention", schema="AttentionList")["items"]}}
        shown = p.picture()
        if {k: shown[k] for k in asked} == asked and shown["review"] == {"count": asked["status"]["counts"]["review"]}:
            return shown
        assert time.monotonic() < end, (shown, asked)
        time.sleep(0.05)


def feed(r):
    return r.service.app.state.events


# ---- what is sent -----------------------------------------------------------------------------------------------------------------

def test_an_intake_with_a_jam_is_told_from_its_start_to_its_end(running):
    r = ready(running)
    p = page(r)
    assert [n for _, n, _ in p.got] == ["review", "status"] and p.got[-1][2]["state"] == "idle"
    r.hw.motion.force_next("jam")
    going = start(r, kind="intake")
    item = p.item("jam")
    assert item == one(r, "jam")
    p.until(lambda: any(n == "job_progress" and d["state"] == "waiting_for_person" for _, n, d in p.got))
    r.hw.motion.clear_jam(item["where"]["pocket_id"], "top")
    closed = answer(r, item, "pushed_in")
    assert p.item("jam", closed=True) == {**item, "closed_at": p.item("jam", closed=True)["closed_at"]} and closed["closed_at"]
    last = ended(r, going)
    p.until(lambda: any(n == "job_progress" and "ended_at" in d for _, n, d in p.got))
    same_as_asked(r, checked(p))
    assert [(i["id"], "closed_at" in i) for i in p.of("attention")] == [(item["id"], False), (item["id"], True)]     # one each
    told = p.of("job_progress")
    assert {j["job_id"] for j in told} == {going} and told[-1] == last and "waiting_for_person" in [j["state"] for j in told]
    assert [j["done"] for j in told] == sorted(j["done"] for j in told) and told[-1]["done"] == 3
    assert p.of("review")[-1]["count"] == 3                       # no OCR here: every card is `name_only`
    assert len([j for j in told if "ended_at" in j]) == 1
    p.close()


def test_a_page_hears_within_about_a_second_and_nothing_when_nothing_changes(running):
    r = ready(running)
    p = page(r)
    before = len(p.got)
    time.sleep(1.5)
    assert len(p.got) == before
    began = time.monotonic()
    ask(r, "POST", f"/pockets/{r.do(lambda m: storage(m.db))[0]}/suspect", {}, "PocketRow")
    item = p.item("suspect_pocket")
    late = next(t for t, n, _ in p.got if n == "attention") - began
    print(f"\nan item was told {late:.2f} s after it opened")
    assert late < 1.5                                             # LOOK_S + SETTLE_S, and what a loaded runner adds
    closes(r, item, "pocket_is_right")
    p.item("suspect_pocket", closed=True)
    checked(p).close()


def test_an_item_that_changes_while_it_is_open_is_sent_again(running):
    r = ready(running)
    p = page(r)
    pocket = r.do(lambda m: storage(m.db))[0]
    ask(r, "POST", f"/pockets/{pocket}/suspect", {}, "PocketRow")
    first = p.item("suspect_pocket")

    def put(m):
        m.db.execute("INSERT INTO card (card_id, created_at) VALUES (900, 't')")
        m.db.execute("INSERT INTO placement (card_id, pocket_id, position) VALUES (900, ?, 0)", (pocket,))
        m.db.commit()
    r.do(put)
    p.until(lambda: len([d for _, n, d in p.got if n == "attention"]) == 2)
    second = p.of("attention")[1]
    assert second["id"] == first["id"] and (first["detail"]["cards"], second["detail"]["cards"]) == (0, 1) and "closed_at" not in second
    checked(p).close()


def test_an_item_seen_in_one_look_only_is_not_announced():
    """The machine writes its fields and the catalog one after the other: a look between the two is not believed."""
    a, b = ({"id": n, "kind": n} for n in "ab")
    looks = [[], [], [a], [], [], [b], [b], [b], [a, b], [b], [], []]
    base = {"job": None, "counts": {"review": 0}}
    p, sent, done = Fake(), [], threading.Event()

    def look(after):
        if len(looks) == 1:
            done.set()
        return events.Look(base, looks.pop(0) if len(looks) > 1 else looks[0], [], 0)
    f = events.Feed(look)
    f._to = lambda page, what, *batch: sent.extend(k for k, _ in batch[0])
    was, events.LOOK_S, events.SETTLE_S = (events.LOOK_S, events.SETTLE_S), 0.001, 0.001
    try:
        f.join(p)
        assert done.wait(5)
        time.sleep(0.05)
        f.leave(p)
    finally:
        events.LOOK_S, events.SETTLE_S = was
    assert sent == [("review", None), ("status", None), ("attention", "b"), ("attention", "b")]


class Fake:
    """A page, for `Feed` alone."""
    put = end = None


def test_every_job_that_ended_is_told_also_two_between_two_looks(running, monkeypatch):
    monkeypatch.setattr(events, "LOOK_S", 0.3)
    r = running(cards=True)
    r.until(lambda s: s["state"] == "idle")
    p = page(r)

    def two(m):
        for n in (1, 2):
            m.db.execute("INSERT INTO service_job (seq, job_id, kind, request, state, started_at, ended_at) VALUES (?, ?, 'intake', '{}', "
                         "'finished', '2026-01-01T00:00:00+00:00', '2026-01-01T00:00:01+00:00')", (n, f"job-{n}"))
        m.db.commit()
    r.do(two)
    p.until(lambda: len([1 for _, n, _ in p.got if n == "job_progress"]) == 2)
    assert [j["job_id"] for j in checked(p).of("job_progress")] == ["job-1", "job-2"]
    p.close()


def test_a_quiet_stream_beats(running, monkeypatch):
    monkeypatch.setattr(events, "BEAT_S", 0.6)
    r = ready(running)
    p = page(r)
    p.until(lambda: len(p.got) >= 5, 10)
    assert {n for _, n, _ in p.got[2:]} == {"status"} and p.got[-1][2] == r.status()
    p.close()


# ---- the machine's thread -----------------------------------------------------------------------------------------------------------

def test_with_a_card_in_mid_move_pages_are_told_and_the_machine_waits_for_no_look(running, monkeypatch):
    """Both ways round. The machine's thread is held with a card on the cup: pages connect, and hear of an item. Then the look is
    held, with its catalog snapshot open: the machine files every card and ends its job meanwhile."""
    r = ready(running)
    calls, real_call = [], r.thread.call
    pages = [page(r)]
    with Held(r, "carrying") as held:
        going = start(r, kind="intake")
        assert held.there.wait(20)
        monkeypatch.setattr(r.thread, "call", lambda fn: calls.append(fn) or real_call(fn))
        pages += [page(r) for _ in range(4)]                      # no answer of the machine's thread is needed
        with api.reading(r.service.catalog_path) as db:
            pocket = storage(db)[-1]
        ask(r, "POST", f"/pockets/{pocket}/suspect", {}, "PocketRow")
        items = [p.item("suspect_pocket") for p in pages]
        assert all(i == items[0] for i in items) and r.thread.machine.state == "CARRY"
        assert calls == []

        stuck, free, real = threading.Event(), threading.Event(), feed(r).look

        def look(after):
            with api.reading(r.service.catalog_path) as db:       # an open snapshot too
                db.execute("SELECT COUNT(*) FROM move_log").fetchone()
                stuck.set()
                assert free.wait(60)
            return real(after)
        monkeypatch.setattr(feed(r), "look", look)
        assert stuck.wait(5)
        held.go()
        last = ended(r, going)
    assert (last["state"], last["done"]) == ("finished", 3) and calls == []
    assert not any("ended_at" in j for p in pages for j in p.of("job_progress"))
    free.set()
    for p in pages:
        p.until(lambda: any(n == "job_progress" and "ended_at" in d for _, n, d in p.got))
        same_as_asked(r, checked(p))
        p.close()


def test_many_pages_cost_what_one_does_and_none_costs_nothing(running, monkeypatch):
    r = ready(running)
    looks, real = [], feed(r).look
    monkeypatch.setattr(feed(r), "look", lambda after: looks.append(1) or real(after))
    time.sleep(1)
    assert looks == [] and feed(r)._thread is None
    pages = [page(r) for _ in range(12)]
    time.sleep(0.5)
    looks.clear()
    time.sleep(3)
    assert 2 <= len(looks) <= 3 / events.LOOK_S + 1
    for p in pages:
        p.close()
    end = time.monotonic() + 5
    while feed(r)._thread is not None:                            # a page that has gone is noticed at once
        assert time.monotonic() < end
        time.sleep(0.02)


# ---- pages that come late, come back, stop reading ---------------------------------------------------------------------------------------

def test_a_page_that_comes_late_or_again_has_the_whole_picture(running):
    r = ready(running)
    early = page(r)
    r.hw.motion.force_next("jam")
    going = start(r, kind="intake")
    waiting(r, going)
    jam = early.item("jam")
    late = page(r)                                               # in the middle of it
    assert [n for _, n, _ in late.got] == ["attention", "job_progress", "review", "status"]     # `status` last: now it has everything
    assert same_as_asked(r, checked(late)) == same_as_asked(r, early) and late.picture()["job_progress"]["job_id"] == going
    late.close()
    r.hw.motion.clear_jam(jam["where"]["pocket_id"], "top")
    closes(r, jam, "pushed_in")
    ended(r, going)
    again = page(r)                                              # what it missed is in no event: the picture has no such item
    assert again.of("attention") == [] and [n for _, n, _ in again.got] == ["review", "status"]
    assert again.of("status")[0]["last_job"]["job_id"] == going and same_as_asked(r, again) and same_as_asked(r, early)
    early.close()
    again.close()


def test_a_page_that_stops_reading_holds_up_nobody_and_then_has_the_newest(running, monkeypatch):
    r = ready(running)
    real = api.status
    monkeypatch.setattr(api, "status", lambda *a: {**real(*a), "fault_message": f"{time.monotonic()} " + "x" * 300_000})      # fills the buffers
    monkeypatch.setattr(events, "LOOK_S", 0.02)
    asleep = socket.create_connection(("127.0.0.1", r.port), timeout=20)
    asleep.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 65536)
    asleep.sendall(f"{GET}\r\n".encode())
    reads = page(r)
    end = time.monotonic() + 20
    while not (box := [p.box for p in feed(r)._pages if p.box]) or len(reads.got) < 60:                                     # it is stuck
        assert time.monotonic() < end
        time.sleep(0.05)
    assert ended(r, start(r, kind="intake"))["done"] == 3
    reads.until(lambda: any(n == "job_progress" and "ended_at" in d for _, n, d in reads.got))
    assert {k for k, _ in box[0]} <= {"status", "job_progress", "review"} and len(box[0]) <= 3       # one of each, the newest
    monkeypatch.setattr(api, "status", real)
    reads.until(lambda: "fault_message" not in reads.of("status")[-1])
    text = b""
    while b'"ended_at"' not in text or b"fault_message" in text.rsplit(b"event: status", 1)[1]:                             # it reads again
        text += asleep.recv(1 << 20)
    asleep.close()
    reads.close()


def test_a_page_that_never_reads_again_is_dropped(monkeypatch):
    """Its box is bounded: past BOX_MAX objects the stream ends, and the page gets the whole picture when it comes back."""
    import asyncio
    monkeypatch.setattr(events, "BOX_MAX", 5)

    async def run():
        f = events.Feed(lambda after: events.Look({"job": None, "counts": {"review": 0}}, [], [], 0))
        p, sent, read = events.Page(f), [], asyncio.Event()

        async def send(message):
            sent.append(message)
            if len(sent) == 3:                                   # the first picture: the page reads no further
                await read.wait()

        async def receive():
            await asyncio.Event().wait()
        going = asyncio.create_task(p({}, receive, send))
        while len(sent) < 3:
            await asyncio.sleep(0.01)
        p.put([(("attention", str(n)), b"x") for n in range(6)])
        assert p.over and not p.box
        read.set()
        await asyncio.wait_for(going, 5)
        assert sent[-1] == {"type": "http.response.body", "body": b"", "more_body": False} and p not in f._pages
    asyncio.run(run())


# ---- the end, and whose requests -----------------------------------------------------------------------------------------------------

def test_the_streams_end_as_whole_answers_when_the_service_stops(running):
    r = ready(running)
    pages = [page(r) for _ in range(3)]
    began = time.monotonic()
    r.server.should_exit = True
    r.serving.join(20)
    assert not r.serving.is_alive() and time.monotonic() - began < serve.STREAMS_S - 1       # not by the cut-off
    for p in pages:
        p.thread.join(5)
        assert p.clean is True
        checked(p)


def test_a_signal_ends_the_program_with_a_page_open_and_one_that_does_not_read(tmp_path):
    log = open(tmp_path / "log", "w+")
    sleepy = "import sys, api, events, serve; real = api.status; events.LOOK_S = 0.02; n = [0]\n" \
             "def status(*a): n[0] += 1; return {**real(*a), 'fault_message': str(n) + 'x' * 300_000}\n" \
             "api.status = status; sys.exit(serve.main())"
    p = subprocess.Popen([sys.executable, "-c", sleepy, "--hardware", "twin", "--folder", str(tmp_path / "f"), "--host", "127.0.0.1", "--port", "0"],
                         stderr=log, cwd=os.path.dirname(serve.__file__))
    try:
        end = time.monotonic() + 30
        while "listening on" not in (text := (tmp_path / "log").read_text()):
            assert p.poll() is None and time.monotonic() < end, text
            time.sleep(0.05)
        port = int(text.split("listening on http://127.0.0.1:")[1].split("/")[0])
        asleep = socket.create_connection(("127.0.0.1", port))
        asleep.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 65536)
        asleep.sendall(f"{GET}\r\n".encode())
        reads = Listener(port)
        reads.until(lambda: len(reads.got) > 60)
        began = time.monotonic()
        p.send_signal(signal.SIGTERM)
        reads.thread.join(20)
        assert reads.clean is True and time.monotonic() - began < serve.STREAMS_S - 1
        code = p.wait(serve.STREAMS_S + serve.STOP_S)
        assert code == 0, (tmp_path / "log").read_text()[-3000:]
        print(f"\nstopped in {time.monotonic() - began:.1f} s with a page that does not read")
        asleep.close()
    finally:
        p.kill()
        log.close()


def test_another_page_s_request_is_refused_and_a_head_ends(running):
    r = ready(running, calibrated=False)
    for more in ("Origin: http://evil.example\r\n", "Origin: null\r\n"):
        code, _, body = r.get(f"{api.BASE}/events", headers=dict([more.strip().split(": ")]))
        assert code == 403 and json.loads(body)["error"] == "wrong_address"
    code, _, body = r.get(f"{api.BASE}/events", headers={"Host": "evil.example"})
    assert code == 403
    assert feed(r)._thread is None
    code, kind, body = r.get(f"{api.BASE}/events", method="HEAD")
    assert (code, kind, body) == (200, "text/event-stream", b"") and feed(r)._thread is None
    own = page(r, more="Origin: http://localhost\r\n")
    own.close()
    assert r.get(f"{api.BASE}/events", method="POST", headers={"Content-Type": "application/json"})[0] == 405


def test_a_look_that_fails_is_made_again(running, monkeypatch):
    r = ready(running)
    p = page(r)
    real, failed = attention.items, threading.Event()

    def broken(m, db):
        failed.set()
        raise OSError("disk")
    monkeypatch.setattr(attention, "items", broken)
    assert failed.wait(5)
    monkeypatch.setattr(attention, "items", real)
    pocket = r.do(lambda m: storage(m.db))[0]
    ask(r, "POST", f"/pockets/{pocket}/suspect", {}, "PocketRow")
    assert p.item("suspect_pocket")["where"]["pocket_id"] == pocket
    p.close()
