#!/usr/bin/env python3
"""ICD-02 and the lane reports of elec, vision, mech and sys quote no price, stock count or shop: `release/bom/bom.csv` alone does (T-0543, T-0593, T-0621).

    python3 lanes/elec/scripts/no_prices.py              check the pages; print what decision 1 costs today where a report sets itself a limit
    python3 lanes/elec/scripts/no_prices.py --self-test  also plant a price, a count, a shop and an unknown id, and require each to be named

A price in a document nobody re-reads is wrong within weeks: ICD-02 still had S-051 at $7.95 with five in stock at one shop when
the register bought it at $13.00 from another. So these pages name a part by its register id (`S-nnn`, `F-nnn`), and this check fails on

* an amount of money, or words that count or judge stock;
* the name of a shop in the register's `vendor` column, unless that shop's name is also the part's maker (BRANDS);
* a register id that has no row.

Not read: web addresses (a shop's page may be the source of a size), and in a report the dated status notes (lines that begin
with `>`), which say what was true on their day. ICD-02 has no such exception: its change log is read too.
Known limit: a shop the register does not buy from is not recognised by name, only by a price or a count beside it.
"""
import csv
import re
import sys
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
ICD = ROOT / "docs" / "interfaces" / "ICD-02-electrical.md"
REGISTER = ROOT / "release" / "bom" / "bom.csv"


class Report(NamedTuple):
    """A lane report. The other fields are for one that sets itself a cost past which it asks Tyler for a new look; the rest give the path alone."""
    path: str
    rows: re.Pattern | None = None  # where decision 1 lists its register rows; group 1: the text that holds the ids
    where: str = ""                 # the same place in words, for the error
    limit: float = 0.0
    allowed: str = ""               # the report's own words for that limit: money, and not anybody's price


REPORTS = (
    Report("lanes/elec/RECORD.md", re.compile(r"^\| Job \| Part \| Register row \| Tag \|\n\| .*\n((?:\|.*\n)+)", re.M),
           "table `| Job | Part | Register row | Tag |`", 240.0, "costing more than about $240 in total"),
    Report("lanes/vision/RECORD.md", re.compile(r"^\| Register rows \|([^|]*)\|", re.M),
           "table row `| Register rows | ... |`", 50.0, "A cost for camera and lights beyond about $50"),
    Report("lanes/mech/RECORD.md"),
    Report("lanes/sys/RECORD.md"),
)

MONEY = re.compile(r"[$£€]\s?\d|\b(?:USD|GBP|EUR|Rs)\s?\d|\b\d[\d.,]*\s?(?:USD|GBP|EUR|dollars|pounds|euros)\b|\bR\d+\.\d\d\b")
STOCK = re.compile(r"\b(?:in|out of|active|no)[ -]stock\b|\bback ?order|\bstock of\b|(?<![\w-])\d(?:[\d,]*\d)? (?:units? |pieces )?(?:left|available|(?:can|could) ship)\b", re.I)
ID = re.compile(r"\b[SF]-\d{3}\b")
URL = re.compile(r"https?://[^\s\])|]+")
# Shops in the register that also make, or put their own name on, parts these pages name
BRANDS = {"Adafruit", "SparkFun", "StepperOnline", "igus", "Pololu"}


def register():
    with REGISTER.open(newline="", encoding="utf-8") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def shops(rows):
    """The register's shops by the name before any bracket ("eBay (Parts Express)" is eBay), without the brands."""
    return sorted({re.sub(r"\s*\(.*", "", r["vendor"]).strip() for r in rows.values()} - BRANDS - {""})


def problems(name, text, rows, report=None):
    """What `text` should have left to the register. A `report` may state its own limit, and its dated notes are not read."""
    shop = re.compile(r"\b(?:" + "|".join(map(re.escape, shops(rows))) + r")\b", re.I)
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        if report:
            if line.startswith(">"):
                continue
            if report.allowed:
                line = line.replace(report.allowed, "")
        line = URL.sub("", line)
        for what, pattern in (("a price", MONEY), ("a stock note", STOCK), ("a shop", shop)):
            for m in pattern.finditer(line):
                out.append(f"{name}:{n}: {what}, \"{line[max(0, m.start() - 25):m.end() + 25].strip()}\": name the register id instead")
        out += [f"{name}:{n}: {i} has no row in release/bom/bom.csv" for i in ID.findall(line) if i not in rows]
    return out


def decision_1(report, text, rows):
    """The register rows the report's decision 1 names, and what they add up to."""
    found = report.rows.search(text)
    if not found:
        raise SystemExit(f"no_prices: {report.path} has no {report.where}")
    listed = found.group(1)
    if listed.startswith("|"):  # a whole table: its third column alone
        listed = "\n".join(row.split("|")[3] for row in listed.splitlines())
    ids = ID.findall(listed)
    if not ids:
        raise SystemExit(f"no_prices: {report.path}'s {report.where} names no register row")
    return ids, sum(float(rows[i]["line_total_usd"]) for i in ids if i in rows)


def self_test(rows, pages):
    plants = ["$7.95", "£14", "R55.26 at 1", "13 USD", "5 in stock", "out of stock", "1,351 could ship", "4 left", "on back order", "S-999"]
    plants += shops(rows)
    note = "\n> **Status note.** $35.95, 5 in stock at Mouser\n"
    for name, text, report in pages:
        def count(added):
            return len(problems(name, text + added, rows, report))

        clean = count("")
        for plant in plants:
            if count(f"\n| Joint contact | {plant} |\n") <= clean:
                raise SystemExit(f"no_prices --self-test: {plant!r} planted in {name} went unnoticed")
        for fine in ("the shortest stock length", "Klipper's stock config", "Adafruit 5467 (S-051)", "as T-0113 left them", "(decision 1, left out)", "[verified: https://www.digikey.com/x, 2026-12-06]"):
            if count(f"\n{fine}\n") != clean:
                raise SystemExit(f"no_prices --self-test: {fine!r} in {name} was taken for a price, a count or a shop")
        if report and count(note) != clean:
            raise SystemExit(f"no_prices --self-test: a dated status note in {name} was read")
        if not report and count(note) <= clean:
            raise SystemExit(f"no_prices --self-test: a quoted line in {name} was skipped")
        for other in (r for r in REPORTS if r.allowed):  # each report's limit is its own: in any other page it is a price
            if (count(f"\n{other.allowed}\n") == clean) != (other is report):
                raise SystemExit(f"no_prices --self-test: {other.allowed!r} in {name} was judged wrongly")
    return len(plants) * len(pages)


def main(argv):
    rows = register()
    pages = [(str(ICD.relative_to(ROOT)), ICD.read_text(encoding="utf-8"), None)]
    pages += [(r.path, (ROOT / r.path).read_text(encoding="utf-8"), r) for r in REPORTS]
    bad = [p for name, text, report in pages for p in problems(name, text, rows, report)]
    if bad:
        print("Prices, stock and shops belong in release/bom/bom.csv:\n  " + "\n  ".join(bad))
        return 1
    print("no_prices: ICD-02 and the lane reports of " + ", ".join(r.path.split("/")[1] for r in REPORTS) +
          " quote no price, stock count or shop, and every register id they name has a row")
    for name, text, report in pages:
        if report and report.rows:
            ids, total = decision_1(report, text, rows)
            print(f"no_prices: {name}: decision 1's parts ({', '.join(ids)}) cost ${total:.2f} in the register today; the report's limit "
                  f"for a new look is ${report.limit:.0f}: {'passed' if total > report.limit else 'not passed'} (a note, never a failure)")
    if "--self-test" in argv:
        print(f"no_prices --self-test: {self_test(rows, pages)} planted prices, counts, shops and ids, every one caught")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
