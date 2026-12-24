"""`GET /events` (ICD-04 section 2g; T-0376): an open page is told what changed, instead of asking again and again.

**The machine's thread knows nothing of this.** Nobody tells the feed that something happened: while at least one page listens, one
thread (`Feed`) looks at the machine every `LOOK_S`, exactly as a request for `/status` and `/attention` does (`api.py`, "Threads":
reads only, a catalog connection of its own), and sends what differs from the look before. So a card in mid-move waits for no page,
nothing in `pickplace.py` has to remember to report itself, and ten pages cost the machine what one costs. With no page there is no thread.

**A look must hold still.** An item is read from the machine's fields and from the catalog, which the machine writes one after the
other: a look between the two could find the doubted pocket of a jam whose prompt is not there yet. `/attention` may show that for a
moment; a stream would announce it and take it back. So a look with other items than were last sent counts only once the next look,
`SETTLE_S` later, finds the same ones.

**A page that stops reading** costs one box: every event holds its object whole, so of each object only the newest is kept until the page
reads again. The boxes are the event loop's; the thread hands it each batch and waits for nobody.
"""
from __future__ import annotations

import asyncio
import json
import logging
import threading
import time
from typing import Callable, NamedTuple

from pickplace import now

LOOK_S = 0.5                                     # [assumed] between two looks: what a page is late by at most, with SETTLE_S
SETTLE_S = 0.1                                   # [assumed] before the second look that a change of the open items needs
BEAT_S = 15.0                                    # [assumed] `status` is sent again after so long without a change (ICD-04 2g)
RETRY_MS = 2000                                  # [assumed] what a browser waits before it connects again
BOX_MAX = 200                                    # [assumed] objects kept for a page that does not read; then its stream ends

log = logging.getLogger("card-catalog")
HEADERS = {"content-type": "text/event-stream", "cache-control": "no-store"}


class Look(NamedTuple):
    status: dict                                 # ICD-04 `Status`; the running job and the review count are in it
    items: list                                  # `AttentionItem`s, open
    ended: list                                  # `Job`s that ended since the job numbered `after`
    last: int                                    # the number of the newest ended job: the next look's `after`


def _event(name: str, key, data: dict) -> tuple:
    return (name, key), f"event: {name}\ndata: {json.dumps(data)}\n\n".encode()


def _review(status: dict) -> dict:
    return {"count": status["counts"]["review"]}


def whole(look: Look) -> list[tuple]:
    """What a page gets first. `status` is last, so a page that has it has everything."""
    job = look.status["job"]
    return [*(_event("attention", i["id"], i) for i in look.items), *([_event("job_progress", job["job_id"], job)] if job else []),
            _event("review", None, _review(look.status)), _event("status", None, look.status)]


def changes(old: Look, new: Look) -> list[tuple]:
    before, after = ({i["id"]: i for i in look.items} for look in (old, new))
    out = [_event("attention", i, {**item, "closed_at": now()}) for i, item in before.items() if i not in after]
    out += [_event("attention", i, item) for i, item in after.items() if before.get(i) != item]
    out += [_event("job_progress", job["job_id"], job) for job in new.ended]
    job = new.status["job"]
    if job and job != old.status["job"]:
        out.append(_event("job_progress", job["job_id"], job))
    if _review(new.status) != _review(old.status):
        out.append(_event("review", None, _review(new.status)))
    if new.status != old.status:
        out.append(_event("status", None, new.status))
    return out


class Page:
    """One open stream, an ASGI answer. Everything here runs on the event loop."""

    def __init__(self, feed: "Feed"):
        self.feed, self.box, self.over = feed, {}, False

    async def __call__(self, scope, receive, send) -> None:
        self.loop, self.news = asyncio.get_running_loop(), asyncio.Event()
        self.feed.join(self)

        async def gone():
            while (await receive())["type"] != "http.disconnect":
                pass
        parts = [asyncio.create_task(self._write(send)), asyncio.create_task(gone())]
        try:
            await asyncio.wait(parts, return_when=asyncio.FIRST_COMPLETED)
        finally:
            self.feed.leave(self)
            for part in parts:
                part.cancel()
            await asyncio.gather(*parts, return_exceptions=True)

    async def _write(self, send) -> None:
        async def body(text: bytes, more: bool = True):
            await send({"type": "http.response.body", "body": text, "more_body": more})
        await send({"type": "http.response.start", "status": 200, "headers": [(k.encode(), v.encode()) for k, v in HEADERS.items()]})
        await body(f"retry: {RETRY_MS}\n\n".encode())
        while not self.over:
            await self.news.wait()
            self.news.clear()
            text = b"".join(self.box.values())
            self.box.clear()
            if text:
                await body(text)                                 # waits while the page does not read
        await body(b"", more=False)

    def put(self, batch: list[tuple]) -> None:
        if self.over:
            return
        for key, text in batch:
            self.box.pop(key, None)                              # the newer one goes to the end: the order stays that of the changes
            self.box[key] = text
        if len(self.box) > BOX_MAX:                              # it gets the whole picture when it connects again
            self.box.clear()
            self.over = True
        self.news.set()

    def end(self) -> None:
        self.over = True
        self.news.set()


class Feed:
    """The pages and the thread that looks for them. `look(after)` is a `Look`; `after` None: no job has ended since."""

    def __init__(self, look: Callable[[int | None], Look]):
        self.look = look
        self._pages: list[Page] = []                             # have had the whole picture
        self._new: list[Page] = []                               # have not
        self._over = self._poked = False
        self._thread: threading.Thread | None = None
        self._changed = threading.Condition()                    # over the five above

    # ---- from the event loop ----

    def join(self, page: Page) -> None:
        with self._changed:
            if self._over:
                page.end()
                return
            self._new.append(page)
            self._poke()
            if self._thread is None:
                self._thread = threading.Thread(target=self._run, name="events", daemon=True)
                self._thread.start()

    def leave(self, page: Page) -> None:
        with self._changed:
            for pages in (self._pages, self._new):
                if page in pages:
                    pages.remove(page)
            self._poke()

    def end(self) -> None:
        """The service stops: every stream ends as a whole answer does, and none begins."""
        with self._changed:
            self._over = True
            for page in (*self._pages, *self._new):
                self._to(page, page.end)
            self._poke()

    def _poke(self) -> None:
        self._poked = True
        self._changed.notify()

    @staticmethod
    def _to(page: Page, what, *args) -> None:
        try:
            page.loop.call_soon_threadsafe(what, *args)
        except RuntimeError:                                     # the loop has closed: the service has stopped
            pass

    # ---- the thread ----

    def _run(self) -> None:
        sent: Look | None = None
        seen = None                                              # the items of the look before
        at, failing = 0.0, False                                 # when something was last sent
        while True:
            with self._changed:
                if self._over or not (self._pages or self._new):
                    self._thread = None                          # the next page starts another, which knows nothing yet
                    return
                self._poked = False
            wait = LOOK_S
            try:
                look = self.look(sent and sent.last)
                ids = [i["id"] for i in look.items]
                if ids == seen or sent and ids == [i["id"] for i in sent.items]:
                    batch = changes(sent, look) if sent else []
                    if not batch and time.monotonic() - at >= BEAT_S:
                        batch = [_event("status", None, look.status)]
                    self._send(batch, look)
                    sent, at = look, time.monotonic() if batch else at
                else:
                    wait = SETTLE_S
                seen, failing = ids, False
            except (Exception, asyncio.CancelledError):  # noqa: BLE001  a read of the machine or the catalog failed: look again
                if not failing:
                    log.exception("the event stream could not look at the machine")
                failing = True
            with self._changed:
                if not self._poked:
                    self._changed.wait(wait)

    def _send(self, batch: list[tuple], look: Look) -> None:
        with self._changed:
            if batch:
                for page in self._pages:
                    self._to(page, page.put, batch)
            if self._new:
                first = whole(look)
                for page in self._new:
                    self._to(page, page.put, first)
                self._pages += self._new
                self._new = []
