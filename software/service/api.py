"""ICD-04 over HTTP: the routes the service answers today: `/status` and `/guide/{path}` (T-0341), `/jobs…` and `/stop`
(T-0352), `/jobs/estimate` (T-0360), corrections and exports (T-0441), write-offs, photos and `/settings` (T-0454), `/attention…` and `/pockets/{pocket_id}/suspect` (T-0359), what only reads the catalog (`catalog_read.py`, T-0351), and
`/events` (`events.py`, T-0376).

**Threads.** The machine works on a thread of its own (`serve.MachineThread`), because one of its commands can take
minutes. Each request here runs on a thread of the server's pool: the handlers are plain functions, which Starlette
runs there. A request never waits for the machine and never uses its database connection. It reads

- the catalog through a read-only connection of its own (`catalog_file.reading`), one snapshot for the whole answer;
- the machine's own fields (`state`, `fault`, …), each read once and never written;
- the firmware's and the switches' present values through `motion.Link`, reads only (`hardware.py` says what a real
  client owes for that).

A request that must *do* something gives it to the machine's thread (`MachineThread.call`), except Stop now, which is made
to cut in (`MachineThread.stop_now`), and what a person says
about one pocket or one card, or sets for the screen, which the request writes itself (`attention.py`, `corrections.py`, `preferences.py`).
`/events` holds no thread of the pool: its pages are the event loop's, and one thread reads for all of them (`events.py`).

**Whose requests** (`OwnPages`, ICD-04 section 1). There is no password, so the service answers only a browser that has *this
machine's* page open. Another web page can send requests here too, in two ways: straight to this address, where the browser
names that page in `Origin`; or under a name of its own that it points at this address (DNS rebinding), where `Host` is that
name. Both headers are checked on every request. A program that is not a browser can write what it likes in them: this is
no lock against somebody on the home network.

The library is Starlette on uvicorn, from Debian's packages on the Pi (`requirements.txt` has the versions and why).
`FileResponse` is not used: 0.46.1 as published has a slow path for a crafted `Range` header (CVE-2025-62727), and the
guide's pages are small enough to be read whole.
"""
from __future__ import annotations

import ipaddress
import re
import socket
from pathlib import Path
from concurrent.futures import TimeoutError as NotYet

from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException
from starlette.middleware import Middleware
from starlette.requests import ClientDisconnect, Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

import attention
import card_data
import catalog_read
import corrections
import events
import export
import jobs
import motion  # noqa: F401  puts the twin's folder on the path, where `params` is
import params as P  # noqa: E402
import photos
import preferences
import retrieval
from catalog_file import reading, writing

BASE = "/api/v1"                                 # ICD-04 section 1
VERSION = "0.1.0-draft"                          # ICD-04 `version.service`: `openapi.yaml`'s until there is a release; a test holds them equal
APP_VERSION = "0.1.0-draft"                      # `version.app`: `software/app/web` (the playground's app, 2026-12-24)
# The web app's own three files, served at the machine's address beside the API. Small enough to be read whole, as the guide's are.
APP_DIR = Path(__file__).resolve().parents[1] / "app" / "web"
APP_FILES = {"": ("index.html", "text/html; charset=utf-8"), "app.js": ("app.js", "text/javascript; charset=utf-8"),
             "app.css": ("app.css", "text/css; charset=utf-8")}
HTTP_STATUS = {"invalid": 400, "not_found": 404, "guide_not_installed": 404, "wrong_address": 403,      # ICD-04 section 1's
               **dict.fromkeys(("busy", "tray_open", "cover_open", "needs_attention", "machine_fault", "wall_full",      # table
                                "wall_changing", "reject_tray_full", "retrieved_tray_full", "camera_uncalibrated",
                                "no_card_data", "wall_uncalibrated"), 409)}
BODY_MAX = 256 * 1024                            # [assumed] bytes; the longest body is a pasted decklist (ICD-04 2e)
START_WAIT_S = 2.0                               # [assumed] what a start waits for a machine's thread that turns out to be busy
JOBS_LISTED, JOBS_MAX = 20, 100                  # ICD-04 `GET /jobs`, `?limit=`
# The endings a home network gives its machines' names. None can be bought, so no stranger's page can have such a name.
HOME_ENDINGS = ("local", "lan", "home", "internal", "home.arpa")
A_NUMBER = "[1-9][0-9]*"                         # as a name service writes the one it adds to a name that is taken

# STATE_MACHINE.md section 4's states as ICD-04 2a names them. `IDLE` is `running` under a job, between two of its cycles;
# `WALL` (a count, a check or a calibration) with no job is start-up's, or follows the covers closing: `starting`.
CYCLE = ("TO_SRC", "GRIP", "CARRY", "STATION", "TO_DST", "CONFIRM")
STATES = {"BOOT": "starting", "RECOVER": "starting", "WALL": "starting", "IDLE": "idle", "TRAY_OPEN": "tray_open",
          "JAMMED": "waiting_for_person", "LOOSE": "waiting_for_person", "COVER": "waiting_for_person",
          "TRAY_HELD": "waiting_for_person", "FAULT": "fault",
          **dict.fromkeys(CYCLE, "running")}
UNDER_A_JOB = {"IDLE": "running", "WALL": "running"}


# ---- GET /status (ICD-04 section 2a) -----------------------------------------------------------------------------------

def _one(db, sql: str, *args) -> int:
    return db.execute(sql, args).fetchone()[0]


def _seated(machine, pocket: int) -> bool:
    try:
        return bool(machine.twin.tray_seated(pocket))
    except motion.LinkError:                                     # the switch did not answer: what the machine last knew
        return pocket not in machine.trays_open


def _trays(machine, db, in_job: bool) -> list[dict]:
    out = []
    for tray, pocket in (("feed", machine.input), ("retrieved", machine.output), ("reject", machine.reject)):
        capacity = _one(db, "SELECT capacity FROM pocket WHERE pocket_id = ?", pocket)
        filed = _one(db, "SELECT COUNT(*) FROM placement WHERE pocket_id = ?", pocket)
        height = db.execute("SELECT height_mm FROM service_pocket_height WHERE pocket_id = ?", (pocket,)).fetchone()
        estimate = None if height is None else max(0, round(height[0] / P.CARD_THICKNESS_MM))
        cards = filed if estimate is None else estimate
        seated = _seated(machine, pocket)
        if not seated:
            state = "open"
        elif tray == "feed":                                     # its cards are not in the catalog: untouched, it may hold some
            state = "empty" if estimate == 0 else "holding"
        elif not cards:
            state = "empty"
        else:
            state = "holding" if in_job else "ready_to_empty"
        out.append({"tray": tray, "pocket_id": pocket, "seated": seated, "cards_estimate": estimate,
                    "full": cards >= capacity, "state": state})
    return out


def status(machine, data: card_data.CardData, db, items: list | None = None) -> dict:
    """ICD-04 `Status`. `db` is the request's own connection; `items`: `attention.items`, if the caller has them. Changes nothing, and
    asks nothing of the machine's thread."""
    state, parked = machine.state, machine.parked                # once: the machine's thread moves on meanwhile
    job = jobs.open_job(db, machine)
    in_job = job is not None or machine._jobs > 0                # the second: a check the service started by itself
    shown = (UNDER_A_JOB if in_job else {}).get(state, STATES[state])
    if state == "WALL" and machine.looking is not None:          # not start-up: a tray was just pushed in (T-0342)
        shown = "running"
    elif state == "IDLE" and (parked or (job is not None and jobs.waits_for_tray(machine, job["kind"]) if in_job else machine.tray_items)):
        # another job goes on beside a tray's question; a retrieval, or an intake, waits for its answer (T-0360, T-0382)
        shown = "waiting_for_person"
    fault = machine.fault if state == "FAULT" else None          # `Machine._fault` writes the cause before the state
    suspect = _one(db, "SELECT COUNT(*) FROM pocket_state WHERE state = 'suspect'")
    out = {
        "state": shown,
        "job": job,
        "last_job": jobs.last_job(db),
        "counts": {
            "stored": _one(db, "SELECT COUNT(*) FROM placement p JOIN pocket k USING (pocket_id) WHERE k.role IN ('storage', 'scratch')"),
            "checked_out": _one(db, "SELECT COUNT(*) FROM checkout"),
            "missing": _one(db, "SELECT COUNT(*) FROM missing"),
            "review": _one(db, "SELECT COUNT(*) FROM review_queue"),
            "attention": len(attention.items(machine, db) if items is None else items),
        },
        "trays": _trays(machine, db, in_job),
        "covers": {k: v for k, v in machine.covers().items() if k == "closed" or v is not None},
        "pockets": {"storage": _one(db, "SELECT COUNT(*) FROM pocket JOIN pocket_state s USING (pocket_id) "
                                        "WHERE role = 'storage' AND s.state != 'absent'"),
                    "suspect": suspect},
        "wall": machine.wall_status(db),
        "camera": machine.station.status(db),
        "card_data": data.status(),
        "screen_dim_after_s": preferences.dim_after_s(db),
        "version": {"service": VERSION, "app": APP_VERSION, "index": data.tag},
    }
    if fault:
        out["fault_cause"] = fault
        if words := machine.fault_message:                       # written before the state too
            out["fault_message"] = words
    return out


# ---- the routes --------------------------------------------------------------------------------------------------------

def error(code: str, message: str, detail: dict | None = None) -> JSONResponse:
    """ICD-04 `Error`, with the code's HTTP status."""
    return JSONResponse({"error": code, "message": message, **({"detail": detail} if detail else {})}, HTTP_STATUS[code])


FRESH = {"Cache-Control": "no-store"}


def _unknown(request: Request, exc: HTTPException) -> Response:
    """No route: `not_found`, as an id that does not exist. The app never asks for one."""
    return error("not_found", "There is no such address.")


# ---- whose requests are answered (T-0352) --------------------------------------------------------------------------------

def own_names(more=()) -> re.Pattern:
    """The names a browser may have reached this machine by, besides its numbers, for `fullmatch`: `localhost` (its own screen),
    the Pi's host name alone and with `HOME_ENDINGS`, and what `serve.py --name` adds, as it is written. Never
    `<host name>.<anything>`: a stranger can own that.

    The host name also with `-<number>`: what the network's name service calls the machine when its name is taken (T-0388).
    Avahi counts on from a number that is there, so `cards-2` becomes `cards-3`, not `cards-2-2`. The endings are the same,
    and they are what keeps strangers out."""
    host = socket.gethostname().split(".")[0].lower()
    counted = re.fullmatch(f"(.+)-{A_NUMBER}", host)
    hosts = [re.escape(host) + f"(-{A_NUMBER})?", *([re.escape(counted[1]) + f"-{A_NUMBER}"] if counted else [])]
    return re.compile(f"({'|'.join(hosts)})(\\.({'|'.join(map(re.escape, HOME_ENDINGS))}))?|"
                      + "|".join(re.escape(n.lower().rstrip(".")) for n in ("localhost", *more)))


def _address(host: str) -> tuple[str, int] | None:
    """`Host` as (name or number, port), in one spelling; None if it is not one."""
    if host.startswith("["):                                     # [IPv6]:port
        name, bracket, port = host[1:].partition("]")
        if not bracket or (port and not port.startswith(":")):
            return None
        port = port[1:] if port else "80"
    else:
        name, colon, port = host.partition(":")
        port = port if colon else "80"
    if not name or not port.isascii() or not port.isdigit() or int(port) > 65535:
        return None
    return name.lower().removesuffix("."), int(port)


def _is_number(name: str) -> bool:
    try:
        ipaddress.ip_address(name)
    except ValueError:
        return False
    return True


def own_page(hosts: list[str], origins: list[str], names: re.Pattern) -> bool:
    """Whether a request with these `Host` and `Origin` headers comes from this machine's own page, or from no page.

    `Host`: exactly one, a known name, or **any number** (IPv4 or IPv6): a page can only be moved to this address under a
    *name*, so a number in `Host` was typed, or stood in a link, and then `Origin` tells. The port is not compared: a stranger's
    page gains nothing by it. `Origin`: none (typed, or a plain link or picture, which moves nothing), or exactly the address
    in `Host`: `null`, `https` and another port are other pages."""
    if len(hosts) != 1 or len(origins) > 1:
        return False
    host = _address(hosts[0])
    if host is None or not (names.fullmatch(host[0]) or _is_number(host[0])):
        return False
    if not origins:
        return True
    scheme, _, where = origins[0].partition("://")
    return scheme == "http" and _address(where) == host


class OwnPages:
    """The check, around every route. A `POST` that carries a body of another type than JSON is refused here as well: that is
    what a form on another page sends, also from a browser too old to send `Origin` with it."""

    def __init__(self, app, names: re.Pattern):
        self.app, self.names = app, names

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":                              # a WebSocket: there is none
            return
        request = Request(scope)
        if not own_page(request.headers.getlist("host"), request.headers.getlist("origin"), self.names):
            answer = error("wrong_address", "Open the app at the machine's own address.")
        elif request.method not in ("GET", "HEAD") and not _json_or_nothing(request):
            answer = error("invalid", "The request must be application/json.")
        else:
            await self.app(scope, receive, send)
            return
        await answer(scope, receive, send)


def _json_or_nothing(request: Request) -> bool:
    kinds = request.headers.getlist("content-type")
    return not kinds or (len(kinds) == 1 and kinds[0].partition(";")[0].strip().lower() == "application/json")


def build(machine_thread, data: card_data.CardData, guide: card_data.Guide, catalog_path, names=()) -> Starlette:
    """The application. `machine_thread.machine` is set before the server listens (`serve.py`). `names`: `own_names`."""

    def answered(fn):
        """A handler whose `jobs.Refused` is its `Error` answer."""
        def handler(asked) -> Response:
            try:
                return fn(asked)
            except jobs.Refused as why:
                return error(why.code, why.message, why.detail)
        return handler

    def resolved(asked: dict) -> dict:
        with reading(catalog_path) as db:
            return jobs.resolve(asked, db, machine_thread.machine.station)

    def estimate(body: bytes) -> Response:
        asked = jobs.parse(body)
        if asked["kind"] != "retrieve":
            raise jobs.Refused("invalid", "Only a retrieval has an estimate.")
        asked = resolved(asked)
        with reading(catalog_path) as db:
            return JSONResponse(retrieval.estimate(db, asked["wanted"], attention.REVERIFY_S_PER_CARD), headers=FRESH)

    async def post_estimate(request: Request) -> Response:
        return await posted(request, estimate)

    def start(asked: dict) -> str:
        """The new job's id. The answer never waits for a cycle: what can be refused is refused from here; the machine's
        thread then decides again, alone, so two requests at once start one job."""
        def look():
            with reading(catalog_path) as db:
                why = jobs.refusal(machine_thread.machine, db, asked, machine_thread.started_up.is_set())
            if why:
                raise why
        look()
        wanted = machine_thread.call(lambda m: machine_thread.jobs.start(asked, True))
        try:
            return wanted.result(START_WAIT_S)
        except NotYet:                                           # something began between the look and the call
            if not wanted.cancel():
                return wanted.result()                           # it is this job's turn after all
            look()
            raise jobs.Refused("busy", "The machine is busy.", job=None) from None

    async def posted(request: Request, handle) -> Response:
        """The answer of `handle(body)`, which runs on the pool; its `jobs.Refused` is an `Error`."""
        body = bytearray()
        try:
            async for part in request.stream():
                body += part
                if len(body) > BODY_MAX:
                    return error("invalid", "The request is too long.")
        except ClientDisconnect:                                 # nobody is left to answer, and nothing was started
            return Response(status_code=400)
        if "content-type" not in request.headers:                # `OwnPages` refuses a wrong one; here there must be one
            return error("invalid", "The request must be application/json.")

        return await run_in_threadpool(answered(handle), bytes(body))

    async def post_job(request: Request) -> Response:
        return await posted(request, lambda body: JSONResponse({"job_id": start(resolved(jobs.parse(body)))}, 201))

    def list_jobs(request: Request) -> Response:
        limit = request.query_params.get("limit", str(JOBS_LISTED))
        if not (limit.isascii() and limit.isdigit() and len(limit) <= 3 and 1 <= int(limit) <= JOBS_MAX):
            raise jobs.Refused("invalid", f"`limit` must be a whole number from 1 to {JOBS_MAX}.")
        with reading(catalog_path) as db:
            return JSONResponse({"jobs": jobs.newest(db, machine_thread.machine, int(limit))}, headers=FRESH)

    def one_job(request: Request, code: int = 200) -> Response:
        with reading(catalog_path) as db:
            job = jobs.get(db, machine_thread.machine, request.path_params["job_id"])
        if job is None:
            raise jobs.Refused("not_found", "There is no such job.")
        return JSONResponse(job, code, headers=FRESH)

    def cancel_job(request: Request) -> Response:
        if not machine_thread.cancel(request.path_params["job_id"]):
            raise jobs.Refused("not_found", "That job is not running.")
        return one_job(request, 202)

    def stop(request: Request) -> Response:
        machine_thread.stop_now()
        return Response(status_code=202)

    def list_attention(request: Request) -> Response:
        with reading(catalog_path) as db:
            return JSONResponse({"items": attention.items(machine_thread.machine, db)}, headers=FRESH)

    async def post_answer(request: Request) -> Response:
        return await posted(request, lambda body: give_answer(request.path_params["id"], attention.parse(body)))

    def give_answer(item_id: str, asked: dict) -> Response:
        """`202` with the item: with `closed_at` if the answer has closed it by now, without while the machine is still at it."""
        machine = machine_thread.machine
        stops = machine.stops                                    # first: Stop now pressed from here on wins
        with reading(catalog_path) as db:
            item = attention.look(machine, db, item_id, asked, machine_thread.started_up.is_set())
        if asked["choice"] == "pocket_is_right":
            with writing(catalog_path) as db:
                attention.pocket_is_right(db, item)
        else:
            try:
                machine_thread.call(lambda m: attention.carry_out(m, machine_thread.jobs, item_id, asked, stops)).result(attention.ANSWER_WAIT_S)
            except NotYet:                                       # it goes on without us; the list says how it ends
                pass
        with reading(catalog_path) as db:
            left = attention.find(machine, db, item_id)
        return JSONResponse(left or {**item, "closed_at": jobs.now()}, 202, headers=FRESH)

    def doubt_pocket(request: Request) -> Response:
        pocket = request.path_params["pocket_id"]
        if not (pocket.isascii() and pocket.isdigit() and len(pocket) <= 4):
            raise jobs.Refused("not_found", "There is no such pocket.")
        with writing(catalog_path) as db:
            attention.doubt(db, int(pocket))
        with reading(catalog_path) as db:
            return JSONResponse(attention.pocket_row(db, int(pocket)), headers=FRESH)

    async def post_identity(request: Request) -> Response:
        def handle(body):
            printing, station = corrections.parse_identity(body), machine_thread.machine.station
            corrections.need_card_data(station)
            with writing(catalog_path) as db:
                said = corrections.correct(db, station, request.path_params["card_id"], printing)
            return JSONResponse(said, headers=FRESH)             # committed by now
        return await posted(request, handle)

    async def post_review(request: Request) -> Response:
        def handle(body):
            answers, station = corrections.parse_answers(body), machine_thread.machine.station
            corrections.need_card_data(station)
            with writing(catalog_path) as db:
                left = corrections.confirm(db, station, answers)
            return JSONResponse(left, headers=FRESH)
        return await posted(request, handle)

    def write_off(request: Request) -> Response:
        with writing(catalog_path) as db:
            said, photo = corrections.write_off(db, request.path_params["card_id"])
        machine_thread.machine.station.photos.delete(photo)      # committed by now
        return JSONResponse(said, headers=FRESH)

    def get_photo(request: Request) -> Response:
        card, asked = catalog_read.number(request.path_params["card_id"]), request.query_params.get("v")
        for _ in range(2):                                       # a newer one may take its place between the two lines
            with reading(catalog_path) as db:
                file = photos.file_of(db, card)
            try:
                body = None if file is None else machine_thread.machine.station.photos.read(file)
            except FileNotFoundError:
                continue
            if body is not None:                                 # an address that names this picture never means another
                keep = {"Cache-Control": "private, max-age=31536000, immutable"} if f"{asked}.jpg" == file else FRESH
                return Response(body, media_type="image/jpeg", headers=keep)
            break
        raise jobs.Refused("not_found", "There is no photo of that card.")

    async def put_settings(request: Request) -> Response:
        def handle(body):
            seconds = preferences.parse(body)
            with writing(catalog_path) as db:
                preferences.keep(db, seconds)
            return JSONResponse({"screen_dim_after_s": seconds}, headers=FRESH)
        return await posted(request, handle)

    def get_printings(request: Request) -> Response:
        return JSONResponse(corrections.find_printings(machine_thread.machine.station, request.query_params.getlist("q")), headers=FRESH)

    def exported(written, ending: str, media: str):
        """A route that answers with a file, which a browser saves under the name it is given here."""
        def handler(request: Request) -> Response:
            with reading(catalog_path) as db:
                rows, called = export.owned(db, request.query_params.getlist("deck_id"))
            return Response(written(rows), media_type=media, headers={**FRESH, "Content-Disposition": f'attachment; filename="{called}{ending}"'})
        return answered(handler)

    def reads(answer):
        """A route that only reads the catalog: `answer(db, request)`, from a connection of this request's own (T-0351)."""
        def handler(request: Request) -> Response:
            with reading(catalog_path) as db:
                return JSONResponse(answer(db, request), headers=FRESH)
        return answered(handler)

    many = lambda request, name: request.query_params.getlist(name)
    catalog_routes = {
        "/cards": lambda db, r: catalog_read.search(db, many(r, "q"), many(r, "limit"), many(r, "after")),
        "/printings/{scryfall_id}/copies": lambda db, r: catalog_read.copies(db, r.path_params["scryfall_id"]),
        "/decks": lambda db, r: catalog_read.decks(db),
        "/decks/{deck_id}": lambda db, r: catalog_read.deck(db, r.path_params["deck_id"]),
        "/review": lambda db, r: catalog_read.review(db, *(many(r, name) for name in ("outcome", "candidates", "limit", "after"))),
        "/settings": lambda db, r: preferences.settings(db),
        "/pockets": lambda db, r: catalog_read.pockets(db),
        "/calibration": lambda db, r: catalog_read.calibration(db, machine_thread.machine.station.status(db)),
    }

    def get_status(request: Request) -> Response:
        with reading(catalog_path) as db:
            return JSONResponse(status(machine_thread.machine, data, db), headers=FRESH)

    def look(after: int | None) -> events.Look:
        """For `/events`, on its thread: one picture of everything it tells of."""
        machine = machine_thread.machine
        with reading(catalog_path) as db:
            items = attention.items(machine, db)
            return events.Look(status(machine, data, db, items), items, *jobs.ended_after(db, machine, after))

    feed = events.Feed(look)

    async def get_events(request: Request):
        return Response(headers=events.HEADERS) if request.method == "HEAD" else events.Page(feed)

    def get_guide(request: Request) -> Response:
        try:
            file, media = guide.page(request.path_params["path"])
            body = file.read_bytes()
        except card_data.GuideError as err:
            return error(err.code, str(err))
        except FileNotFoundError:                                # the install swapped the folder between the two lines
            return error("not_found", "There is no such page in the guide.")
        return Response(body, media_type=media, headers={"Cache-Control": "no-cache"})       # new pages show at once

    def get_app(request: Request) -> Response:
        """`/`, `/app.js`, `/app.css`: the app (ICD-04 section 1: "served by the Raspberry Pi with the app")."""
        found = APP_FILES.get(request.path_params.get("file", ""))
        try:
            body = (APP_DIR / found[0]).read_bytes() if found else None
        except OSError:                                          # an install without the app's files
            body = None
        if body is None:
            return error("not_found", "There is no such address.")
        return Response(body, media_type=found[1], headers={"Cache-Control": "no-cache"})

    app = Starlette(routes=[
        Route("/", get_app, methods=["GET"]),
        Route("/{file}", get_app, methods=["GET"]),
        Route(f"{BASE}/status", get_status, methods=["GET"]),
        Route(f"{BASE}/events", get_events, methods=["GET"]),
        Route(f"{BASE}/guide/{{path:path}}", get_guide, methods=["GET"]),
        Route(f"{BASE}/jobs", post_job, methods=["POST"]),
        Route(f"{BASE}/jobs", answered(list_jobs), methods=["GET"]),
        Route(f"{BASE}/jobs/estimate", post_estimate, methods=["POST"]),
        Route(f"{BASE}/jobs/{{job_id}}", answered(one_job), methods=["GET"]),
        Route(f"{BASE}/jobs/{{job_id}}/cancel", answered(cancel_job), methods=["POST"]),
        Route(f"{BASE}/attention", answered(list_attention), methods=["GET"]),
        Route(f"{BASE}/attention/{{id}}", post_answer, methods=["POST"]),
        Route(f"{BASE}/pockets/{{pocket_id}}/suspect", answered(doubt_pocket), methods=["POST"]),
        Route(f"{BASE}/cards/{{card_id}}/identity", post_identity, methods=["POST"]),
        Route(f"{BASE}/cards/{{card_id}}/write_off", answered(write_off), methods=["POST"]),
        Route(f"{BASE}/photos/{{card_id}}", answered(get_photo), methods=["GET"]),
        Route(f"{BASE}/settings", put_settings, methods=["PUT"]),
        Route(f"{BASE}/review", post_review, methods=["POST"]),
        Route(f"{BASE}/printings", answered(get_printings), methods=["GET"]),
        Route(f"{BASE}/export/moxfield.csv", exported(export.moxfield, ".csv", "text/csv"), methods=["GET"]),
        Route(f"{BASE}/export/decklist.txt", exported(export.decklist, ".txt", "text/plain"), methods=["GET"]),
        Route(f"{BASE}/stop", stop, methods=["POST"]),
        *(Route(BASE + path, reads(answer), methods=["GET"]) for path, answer in catalog_routes.items()),
    ], exception_handlers={404: _unknown}, middleware=[Middleware(OwnPages, names=own_names(names))])
    app.state.events = feed                                      # `serve.Server` ends it
    return app
