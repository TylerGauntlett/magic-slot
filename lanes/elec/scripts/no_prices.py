#!/usr/bin/env python3
"""ICD-02 and elec's lane report quote no price, no stock count and no shop: `release/bom/bom.csv` alone does (T-0543).

    python3 lanes/elec/scripts/no_prices.py              check both pages; print what decision 1's parts cost today
    python3 lanes/elec/scripts/no_prices.py --self-test  also plant a price, a count, a shop and an unknown id, and require each to be named

A price in a document nobody re-reads is wrong within weeks: ICD-02 still had S-051 at $7.95 with five in stock at one shop when
the register bought it at $13.00 from another. So both pages name a part by its register id (`S-nnn`, `F-nnn`), and this check fails on

* an amount of money, or words that count or judge stock;
* the name of a shop in the register's `vendor` column, unless that shop's name is also the part's maker (BRANDS);
* a register id that has no row.

Not read: web addresses (a shop's page may be the source of a size), and in the report the dated status notes (lines that begin
with `>`), which say what was true on their day. ICD-02 has no such exception: its change log is read too.
Known limit: a shop the register does not buy from is not recognised by name, only by a price or a count beside it.
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ICD = ROOT / "docs" / "interfaces" / "ICD-02-electrical.md"
RECORD = ROOT / "lanes" / "elec" / "RECORD.md"
REGISTER = ROOT / "release" / "bom" / "bom.csv"

MONEY = re.compile(r"[$£€]\s?\d|\b(?:USD|GBP|EUR|Rs)\s?\d|\b\d[\d.,]*\s?(?:USD|GBP|EUR|dollars|pounds|euros)\b|\bR\d+\.\d\d\b")
STOCK = re.compile(r"\b(?:in|out of|active|no)[ -]stock\b|\bback ?order|\bstock of\b|\b\d[\d,]* (?:units? |pieces )?(?:left|available|(?:can|could) ship)\b", re.I)
ID = re.compile(r"\b[SF]-\d{3}\b")
URL = re.compile(r"https?://[^\s\])|]+")
# Shops in the register that also make, or put their own name on, parts these pages name
BRANDS = {"Adafruit", "SparkFun", "StepperOnline", "igus", "Pololu"}
# Money that is a limit and not anybody's price
ALLOWED = ("costing more than about $240 in total",)
REVIEW_ABOVE = 240.0


def register():
    with REGISTER.open(newline="", encoding="utf-8") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def shops(rows):
    """The register's shops by the name before any bracket ("eBay (Parts Express)" is eBay), without the brands."""
    return sorted({re.sub(r"\s*\(.*", "", r["vendor"]).strip() for r in rows.values()} - BRANDS - {""})


def problems(name, text, rows, skip_notes=False):
    shop = re.compile(r"\b(?:" + "|".join(map(re.escape, shops(rows))) + r")\b", re.I)
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        if skip_notes and line.startswith(">"):
            continue
        for limit in ALLOWED:
            line = line.replace(limit, "")
        line = URL.sub("", line)
        for what, pattern in (("a price", MONEY), ("a stock note", STOCK), ("a shop", shop)):
            for m in pattern.finditer(line):
                out.append(f"{name}:{n}: {what}, \"{line[max(0, m.start() - 25):m.end() + 25].strip()}\": name the register id instead")
        out += [f"{name}:{n}: {i} has no row in release/bom/bom.csv" for i in ID.findall(line) if i not in rows]
    return out


def decision_1(text, rows):
    """The register rows in the third column of the report's parts table, and what they add up to."""
    table = re.search(r"^\| Job \| Part \| Register row \| Tag \|\n\| .*\n((?:\|.*\n)+)", text, re.M)
    if not table:
        raise SystemExit("no_prices: lanes/elec/RECORD.md has no table `| Job | Part | Register row | Tag |`")
    ids = [i for row in table.group(1).splitlines() for i in ID.findall(row.split("|")[3])]
    if not ids:
        raise SystemExit("no_prices: decision 1's table names no register row")
    return ids, sum(float(rows[i]["line_total_usd"]) for i in ids if i in rows)


def self_test(rows):
    pages = (("ICD-02", ICD.read_text(encoding="utf-8"), False), ("RECORD", RECORD.read_text(encoding="utf-8"), True))
    plants = ["$7.95", "£14", "R55.26 at 1", "13 USD", "5 in stock", "out of stock", "1,351 could ship", "4 left", "on back order", "S-999"]
    plants += shops(rows)
    for name, text, notes in pages:
        clean = problems(name, text, rows, notes)
        for plant in plants:
            if len(problems(name, f"{text}\n| Joint contact | {plant} |\n", rows, notes)) <= len(clean):
                raise SystemExit(f"no_prices --self-test: {plant!r} planted in {name} went unnoticed")
        for fine in ("the shortest stock length", "Klipper's stock config", "Adafruit 5467 (S-051)", "[verified: https://www.digikey.com/x, 2026-12-06]"):
            if len(problems(name, f"{text}\n{fine}\n", rows, notes)) != len(clean):
                raise SystemExit(f"no_prices --self-test: {fine!r} in {name} was taken for a price, a count or a shop")
    note = "\n> **Status note.** $35.95, 5 in stock at Mouser\n"
    if len(problems("RECORD", pages[1][1] + note, rows, True)) != len(problems("RECORD", pages[1][1], rows, True)):
        raise SystemExit("no_prices --self-test: a dated status note was read")
    if len(problems("ICD-02", pages[0][1] + note, rows)) <= len(problems("ICD-02", pages[0][1], rows)):
        raise SystemExit("no_prices --self-test: a quoted line in ICD-02 was skipped")
    return len(plants) * len(pages)


def main(argv):
    rows = register()
    record = RECORD.read_text(encoding="utf-8")
    bad = problems("docs/interfaces/ICD-02-electrical.md", ICD.read_text(encoding="utf-8"), rows)
    bad += problems("lanes/elec/RECORD.md", record, rows, skip_notes=True)
    if bad:
        print("Prices, stock and shops belong in release/bom/bom.csv:\n  " + "\n  ".join(bad))
        return 1
    print("no_prices: ICD-02 and elec's report quote no price, stock count or shop, and every register id they name has a row")
    ids, total = decision_1(record, rows)
    print(f"no_prices: decision 1's parts ({', '.join(ids)}) cost ${total:.2f} in the register today; "
          f"the report's limit for a new look is ${REVIEW_ABOVE:.0f}: {'passed' if total > REVIEW_ABOVE else 'not passed'} (a note, never a failure)")
    if "--self-test" in argv:
        print(f"no_prices --self-test: {self_test(rows)} planted prices, counts, shops and ids, every one caught")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
