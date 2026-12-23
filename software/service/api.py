"""ICD-04 over HTTP: the routes the service answers today, `GET /status` and `GET /guide/{path}` (T-0341).

**Threads.** The machine works on a thread of its own (`serve.MachineThread`), because one of its commands can take
minutes. Each request here runs on a thread of the server's pool: the handlers are plain functions, which Starlette
runs there. A request never waits for the machine and never uses its database connection. It reads

- the catalog through a read-only connection of its own (`catalog_file.reading`), one snapshot for the whole answer;
- the machine's own fields (`state`, `fault`, …), each read once and never written;
- the firmware's and the switches' present values through `motion.Link`, reads only (`hardware.py` says what a real
  client owes for that).

A request that must *do* something gives it to the machine's thread (`MachineThread.call`), except Stop now, which is made
to cut in. Neither has a route yet.

The library is Starlette on uvicorn, from Debian's packages on the Pi (`requirements.txt` has the versions and why).
`FileResponse` is not used: 0.46.1 as published has a slow path for a crafted `Range` header (CVE-2025-62727), and the
guide's pages are small enough to be read whole.
"""
from __future__ import annotations

from starlette.applications import Starlette
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

import card_data
import motion  # noqa: F401  puts the twin's folder on the path, where `params` is
import params as P  # noqa: E402
from catalog_file import reading

BASE = "/api/v1"                                 # ICD-04 section 1
VERSION = "0.1.0-draft"                          # ICD-04 `version.service`: `openapi.yaml`'s until there is a release; a test holds them equal
APP_VERSION = ""                                 # `version.app`: there is no web app yet
SCREEN_DIM_AFTER_S = 300                         # [assumed, ADR-0025] ICD-04 `Settings`' default; nothing stores another yet
HTTP_STATUS = {"not_found": 404, "guide_not_installed": 404}         # ICD-04 section 1's table, the codes these routes answer

# STATE_MACHINE.md section 4's states as ICD-04 2a names them. `IDLE` is `running` under a job, between two of its cycles;
# `WALL` (a count, a check or a calibration) with no job is start-up's, or follows the covers closing: `starting`.
CYCLE = ("TO_SRC", "GRIP", "CARRY", "STATION", "TO_DST", "CONFIRM")
STATES = {"BOOT": "starting", "RECOVER": "starting", "WALL": "starting", "IDLE": "idle", "TRAY_OPEN": "tray_open",
          "JAMMED": "waiting_for_person", "LOOSE": "waiting_for_person", "COVER": "waiting_for_person", "FAULT": "fault",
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


def _attention(machine, db, state: str, suspect: int) -> int:
    """How many ICD-04 2b items are open, from what each kind is opened by. A tray opened under a held card is not in the
    machine yet."""
    asked = [state in ("JAMMED", "LOOSE", "FAULT"),              # `jam`, `loose_card`, `fault`
             machine.cover_item is not None,                     # `cover_open`
             machine.tray_item is not None,                      # `retrieved_tray_not_empty`
             machine.parked,                                     # `add_column`
             _one(db, "SELECT COUNT(*) FROM column_state WHERE state = 'absent'") > 0]                       # `column_missing`
    return sum(asked) + suspect                                  # `suspect_pocket`, one each


def status(machine, data: card_data.CardData, db) -> dict:
    """ICD-04 `Status`. `db` is the request's own connection. Changes nothing, and asks nothing of the machine's thread."""
    state, in_job = machine.state, machine._jobs > 0             # once: the machine's thread moves on meanwhile
    shown = (UNDER_A_JOB if in_job else {}).get(state, STATES[state])
    if state == "WALL" and machine.looking:                      # not start-up: the retrieved tray was just pushed in (T-0342)
        shown = "running"
    elif state == "IDLE" and machine.tray_item is not None:
        shown = "waiting_for_person"
    fault = machine.fault if state == "FAULT" else None          # `Machine._fault` writes the cause before the state
    suspect = _one(db, "SELECT COUNT(*) FROM pocket_state WHERE state = 'suspect'")
    out = {
        "state": shown,
        "job": None,                                             # jobs come with `POST /jobs`: none has an id to show yet
        "last_job": None,
        "counts": {
            "stored": _one(db, "SELECT COUNT(*) FROM placement p JOIN pocket k USING (pocket_id) WHERE k.role IN ('storage', 'scratch')"),
            "checked_out": _one(db, "SELECT COUNT(*) FROM checkout"),
            "missing": _one(db, "SELECT COUNT(*) FROM missing"),
            "review": _one(db, "SELECT COUNT(*) FROM review_queue"),
            "attention": _attention(machine, db, state, suspect),
        },
        "trays": _trays(machine, db, in_job),
        "covers": {k: v for k, v in machine.covers().items() if k == "closed" or v is not None},
        "pockets": {"storage": _one(db, "SELECT COUNT(*) FROM pocket JOIN pocket_state s USING (pocket_id) "
                                        "WHERE role = 'storage' AND s.state != 'absent'"),
                    "suspect": suspect},
        "wall": machine.wall_status(db),
        "camera": machine.station.status(db),
        "card_data": data.status(),
        "screen_dim_after_s": SCREEN_DIM_AFTER_S,
        "version": {"service": VERSION, "app": APP_VERSION, "index": data.tag},
    }
    if fault:
        out["fault_cause"] = fault
    return out


# ---- the routes --------------------------------------------------------------------------------------------------------

def error(code: str, message: str) -> JSONResponse:
    """ICD-04 `Error`, with the code's HTTP status."""
    return JSONResponse({"error": code, "message": message}, HTTP_STATUS[code])


def _unknown(request: Request, exc: HTTPException) -> Response:
    """No route: `not_found`, as an id that does not exist. The app never asks for one."""
    return error("not_found", "There is no such address.")


def build(machine_thread, data: card_data.CardData, guide: card_data.Guide, catalog_path) -> Starlette:
    """The application. `machine_thread.machine` is set before the server listens (`serve.py`)."""

    def get_status(request: Request) -> Response:
        with reading(catalog_path) as db:
            return JSONResponse(status(machine_thread.machine, data, db), headers={"Cache-Control": "no-store"})

    def get_guide(request: Request) -> Response:
        try:
            file, media = guide.page(request.path_params["path"])
            body = file.read_bytes()
        except card_data.GuideError as err:
            return error(err.code, str(err))
        except FileNotFoundError:                                # the install swapped the folder between the two lines
            return error("not_found", "There is no such page in the guide.")
        return Response(body, media_type=media, headers={"Cache-Control": "no-cache"})       # new pages show at once

    return Starlette(routes=[
        Route(f"{BASE}/status", get_status, methods=["GET"]),
        Route(f"{BASE}/guide/{{path:path}}", get_guide, methods=["GET"]),
    ], exception_handlers={404: _unknown})
