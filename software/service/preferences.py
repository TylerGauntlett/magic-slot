"""`GET` and `PUT /settings` (ICD-04; ADR-0025; T-0454): the machine screen's one setting, kept in the catalog (`service_settings`, ICD-05 3.15).

A request writes it itself (`catalog_file.writing`): the machine never reads it. No row is the default, so a default that changes later
reaches every machine whose owner never chose.
"""
from __future__ import annotations

import json

from jobs import Refused
from wall import now

DIM_AFTER_S = 300                                # [assumed, ADR-0025]
DIM_LEAST_S, DIM_MOST_S = 30, 3600               # [assumed] ICD-04 `PUT /settings`


def dim_after_s(db) -> int:
    row = db.execute("SELECT screen_dim_after_s FROM service_settings").fetchone()
    return DIM_AFTER_S if row is None else row[0]


def settings(db) -> dict:
    """ICD-04 `Settings`."""
    return {"screen_dim_after_s": dim_after_s(db)}


def parse(body: bytes) -> int:
    try:
        asked = json.loads(body)
    except (ValueError, RecursionError):
        raise Refused("invalid", "The request is not JSON.") from None
    seconds = asked.get("screen_dim_after_s") if isinstance(asked, dict) else None
    if type(seconds) is not int or not DIM_LEAST_S <= seconds <= DIM_MOST_S:      # `True` is an int to Python
        raise Refused("invalid", f"The screen can dim after {DIM_LEAST_S} to {DIM_MOST_S} seconds, in whole seconds.")
    return seconds


def keep(db, seconds: int) -> None:
    """`db`: `catalog_file.writing`."""
    db.execute("INSERT OR REPLACE INTO service_settings (one, screen_dim_after_s, ts) VALUES (1, ?, ?)", (seconds, now()))
