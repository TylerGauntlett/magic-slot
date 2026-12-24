"""The decklist reader (ICD-04 section 2e; T-0360), and how a card's name is compared everywhere: search, a wanted name, a list.

`read(text, names)` takes the pasted text as it is and gives the cards wanted, by name, and the deck's name if the text has
one. It refuses the whole text (`Unreadable`) if one line cannot be read, naming every such line. `names` is `Names`: what may
stand on a line. Nothing here knows the machine or the catalog's tables.
"""
from __future__ import annotations

import functools
import re
import unicodedata
from typing import Iterable

COUNT_MAX = 9999                                 # [assumed] more than any wall holds; a longer number is a slip of the finger
LINES_TOLD = 100                                 # [assumed] unreadable lines named in one answer: beyond that it is not a decklist
TEXT_TOLD = 200                                  # characters of each

# Letters that do not come apart into a plain letter and an accent, and the quotes a phone types for ' and ".
_PLAIN = str.maketrans({"æ": "ae", "œ": "oe", "ø": "o", "ł": "l", "đ": "d", "ð": "d", "þ": "th", "’": "'", "‘": "'", "“": '"', "”": '"'})

_UNWANTED = ("maybeboard", "considering", "tokens")
_HEADING = re.compile(rf"(deck|main|sideboard|commander|companion|about|{'|'.join(_UNWANTED)})\s*:?", re.IGNORECASE)
_COUNTED = re.compile(r"(\d+)\s*[xX]?\s+(\S.*)")
# What may follow a name, one at a time from the end: `(SET) 123` or `(SET)`; `[SET]` or a site's `[Category]`; `*F*`; `#tag`.
_AFTER = re.compile(r"\s+(?:\(\w{2,6}\)(?:\s+\S+)?|\[[^\[\]]*\](?:\s+\S+)?|\*\w\*|#\S+)$")


def plain(text: str) -> str:
    """`text` as it is compared in a search: no case, no accents, a phone's quotes as the card data's. `Lim-Dûl` is `lim-dul`."""
    apart = unicodedata.normalize("NFKD", text.casefold())
    return "".join(c for c in apart if not unicodedata.combining(c)).translate(_PLAIN)


@functools.lru_cache(maxsize=8192)
def key(name: str) -> str:
    """What two spellings of one card's name share: `plain`, one space between words, and `A // B` however the slashes stand."""
    return " ".join(re.sub(r"\s*/+\s*", " // ", plain(name)).split())


class Names:
    """The names a line may carry: each card's whole name, and a double-faced card's front face where no card has that name."""

    def __init__(self, names: Iterable[str], *more: Names):
        self._more = more                                        # asked in turn when these do not have it
        self._whole: dict[str, str] = {}
        front: dict[str, str] = {}
        for name in names:
            k = key(name)
            self._whole.setdefault(k, name)
            if " // " in k:
                front.setdefault(k.partition(" // ")[0], name)
        self._front = front

    def find(self, text: str) -> str | None:
        k = key(text)
        return self._whole.get(k) or self._front.get(k) or next(filter(None, (names.find(text) for names in self._more)), None)


class Unreadable(ValueError):
    """`lines`: ICD-04's `detail.lines`, `[{line, text, why}]`, line numbers from 1."""

    def __init__(self, lines: list[dict]):
        super().__init__("Some lines of the list could not be read.")
        self.lines = lines


def _spellings(text: str) -> list[str]:
    """`text`, then without each thing that may follow a name, one more off each time. The longest that is a card is the card:
    `Hazmat Suit (Used)` is one, `Shock (M19) 156` is not."""
    out = [text]
    while cut := _AFTER.search(out[-1]):
        out.append(out[-1][:cut.start()].rstrip())
    return out


def _line(text: str, names: Names, strict: bool) -> tuple[int, str]:
    """(count, name). Raises `ValueError` with why not. `strict`: a name must be one of `names`."""
    counted = _COUNTED.fullmatch(text)
    whole = next((n for t in _spellings(text) if (n := names.find(t))), None)
    if whole:                                                    # first: `1996 World Champion` is a card, not 1,996 of them
        return 1, whole
    count, rest = (int(counted[1]) if len(counted[1]) <= 6 else COUNT_MAX + 1, counted[2]) if counted else (1, text)
    if not 1 <= count <= COUNT_MAX:
        raise ValueError(f"The number of copies must be from 1 to {COUNT_MAX}.")
    spelled = _spellings(rest)
    name = next((n for t in spelled if (n := names.find(t))), None)
    if name is None:
        if strict or not re.search(r"\w", spelled[-1]):
            raise ValueError("No card has this name.")
        name = spelled[-1]
    return count, name


def read(text: str, names: Names, strict: bool = True) -> tuple[list[tuple[str, int]], str | None]:
    """([(name, count)] with each name once, in the order they first stand; the deck's name or None). `strict` False: there is no
    card data, so a name nobody knows is taken as it is written."""
    wanted: dict[str, list] = {}
    deck, section, bad = None, "", []
    for number, line in enumerate(text.lstrip("\ufeff").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith(("//", "#")):
            continue
        if heading := _HEADING.fullmatch(line):
            section = heading[1].lower()
            continue
        if section in _UNWANTED:
            continue
        if section == "about" and (said := re.fullmatch(r"name(?:\s+(.*))?", line, re.IGNORECASE)):
            deck = said[1] or deck
            continue
        try:
            count, name = _line(line, names, strict)
        except ValueError as why:
            bad.append({"line": number, "text": line[:TEXT_TOLD], "why": str(why)})
            continue
        wanted.setdefault(key(name), [name, 0])[1] += count
    if bad:
        raise Unreadable(bad[:LINES_TOLD])
    return [(name, count) for name, count in wanted.values()], deck
