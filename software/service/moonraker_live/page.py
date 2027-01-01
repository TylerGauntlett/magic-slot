"""Taking a bench page apart, for the tests that run what it has a person type (`first_build.py`, `pick_rig.py`)."""
from __future__ import annotations

import re

ANSWER = '{"result":"ok"}'                  # what Moonraker prints


def note(*what, sep=" ") -> None:
    print("   ", sep.join(str(w) for w in what), flush=True)


def part(page: str, heading: str) -> str:
    """The text under the one heading that starts so, up to the next heading of its depth or above."""
    found = re.findall(rf"(?ms)^(?={re.escape(heading)}\b)(#+) [^\n]*\n(.*?)(?=^#{{1,{heading.index(' ')}}} |\Z)", page)
    assert len(found) == 1, f"{len(found)} headings {heading!r} on the page"
    return found[0][1]


def block(text: str) -> str:
    found = re.findall(r"(?ms)^```\n(.*?)^```$", text)
    assert len(found) == 1, f"{len(found)} code blocks where one was expected"
    return found[0]


def bullet(text: str, name: str) -> str:
    found = re.findall(rf"(?m)^- \*\*{re.escape(name)}\*\*(.*)$", text)
    assert len(found) == 1, f"{len(found)} bullets {name!r}"
    return found[0]
