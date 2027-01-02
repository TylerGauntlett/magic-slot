#!/usr/bin/env python3
"""Compare each "Parts for this chapter" list with the sum of its steps' **Parts** (T-0615).

    python3 lanes/docs/parts_sums.py      # every difference, and everything that could not be compared
    (check_guides.py runs it too; test_parts_sums.py holds it)

ASSEMBLY.md: a chapter's opening line against the chapter's steps, a repeat line ("Do steps 23.1 to 23.4 twice more …")
counted in. A difference is: another count; a part a step picks up and the list leaves out; a part the list names and no
step picks up; a list without a number where the steps have one. USER_MANUAL.md has no such lines but one table, "What is
in the column", for the two chapters that fit a column and the three that make it up (COLUMN): it is compared by ID.
SETUP.md has neither a list nor a **Parts** field.

How a name is matched: a step's part belongs to the list entry whose every word it has ("4 × socket head screw M3 × 8" to
"4 screws M3 × 8"), and of several to the one with the most words; failing that, to the one that has every word of it ("red
18 AWG wire" to "red and black 18 AWG wire"). Text in brackets and from the first CUT word on is left out. ALSO gives
the plain names the lists use for a part whose step calls it something else.

What cannot be compared is printed, never passed over: a part without a number on both sides (wire, tape, glue: by name
only), and a part the list names "from chapter n" or "for the chapter check" that no step's **Parts** has. REASONS holds
the differences that are right, each with both counts, so that one that moves or goes away fails too.
It reads **Parts** alone: a count said in a step's title or its **Do**, or a part no step lists, is not seen.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_guides as cg  # noqa: E402

LIST = "Parts for this chapter:"
WORDS = {w: n for n, w in enumerate("one two three four five six seven eight nine ten eleven twelve".split(), 1)}
TIMES = {"once more": 1, "twice more": 2}
CUT = re.compile(r"\s(?:with|from|whose|that|marked|coated)\s")
COUNT = re.compile(rf"^(?:the )?(\d+|{'|'.join(WORDS)}) (?:× )?(?!(?:AWG|V|mm)\b)")
NEXT = re.compile(rf",? and (?=(?:the |\d+ |(?:{'|'.join(WORDS)}) ))")
LATER = re.compile(r"\bfrom chapters? \d|for the chapter check")
LABEL = re.compile(r"^(?:and )?(?:from chapter \d+|each with its magnets|all with their wires and contacts from chapter \d+)$")   # not a part
ALSO = {"S-088": "thread locker", "S-073": "glue", "S-041": "cover magnet", "S-054": "small bearing", "S-056": "long flat cable"}
REASONS = {  # (chapter, name in the list): (sum of the steps, count in the list, why both are right)
    (23, "assembly prop"): (3, 1, "a tool: steps 23.1 to 23.4 are done three times with the one prop"),
    (23, "input/output bin"): (3, 1, "the two repeats of step 23.2 set the two bins, not this one again"),
    (23, "bins"): (0, 2, "the two bins that the repeats of step 23.2 set"),
}
COLUMN = ("12", (16, 17, 18), (12, 13))  # the chapter with the table; those that make a column up; those that fit it
COLUMN_BY_NAME = {"S-023": "step 18.2 cuts both pieces from one length of rail", "S-077": "a length of wire"}


def words(name):
    """The words of a part's name, singular, a size such as "M3 × 8" as one word."""
    name = re.sub(r"\([^()]*\)|`", " ", name).replace("'s", "").lower()
    name = re.sub(r"(?<=\d)(?<!-\d\d) × (?=\d)", "x", name)
    out = set()
    for w in re.findall(r"[a-z0-9#][a-z0-9#./-]*", name):
        w = {"feet": "foot", "lens": "lens"}.get(w, re.sub(r"(ch|sh|x)es$|(?<=[^s])s$", r"\1", w))
        out.add(w)
    return frozenset(out - {"the", "a", "an", "of", "and", "x"})


def plain(item):
    """A list entry or a step's part without its number, brackets and what follows a CUT word."""
    item = CUT.split(re.sub(r" ?\([^()]*\)", "", COUNT.sub("", item)) + " ")[0]
    return re.sub(r"^(?:the|×) ", "", item).strip()


def number(item):
    """How many the list entry says; "the cart" is one, "sensor wire" and "the wires" none."""
    m = COUNT.match(item)
    if m:
        return WORDS.get(m.group(1)) or int(m.group(1))
    return 1 if item.startswith("the ") and not item.startswith("the rest ") and not re.search(r"[^s]s$", plain(item)) else None


def joined(part):
    """"1 camera bin and 2 bins" is two entries; an "and" in brackets ("543 and 216 mm") joins nothing."""
    out, at = [], 0
    for m in NEXT.finditer(part):
        if part.count("(", 0, m.start()) == part.count(")", 0, m.start()):
            out.append(part[at:m.start()])
            at = m.end()
    return out + [part[at:]]


def entries(line):
    """The entries of a chapter's list: [(text, name, words, count)]; "none" gives none."""
    text = line[len(LIST):].split(" Tools:")[0].strip().rstrip(".")
    out = []
    for part in cg.split_items(re.sub(r"[;:] ", ", ", text)):
        for item in joined(re.sub(r"^and ", "", part)):
            if item != "none" and not LABEL.match(item):
                out.append((item, plain(item), words(plain(item)), number(item)))
    return out


def step_parts(text):
    """The parts of a step: [(text, words, count or None, IDs)]. "its thread locker (S-088) dry since …" is on the part before it."""
    out = []
    for item in cg.split_items(text) if text.strip() != "none" else []:
        if re.match(r"(?:its|the screws?'s?) ", item):
            continue
        m = re.match(r"(\d+) × ", item)
        ids = cg.ID.findall(item)
        also = " ".join(ALSO.get(i, "") for i in ids)
        out.append((item, words(plain(item)) | words(also), int(m.group(1)) if m else None, ids))
    return out


def owner(part, listed):
    """Index of the list entry a step's part belongs to; None when none fits, or two fit equally well."""
    for fits in ([i for i, e in enumerate(listed) if e[2] and e[2] <= part], [i for i, e in enumerate(listed) if part and part <= e[2]]):
        best = [i for i in fits if len(listed[i][2]) == max(len(listed[j][2]) for j in fits)]
        if best:
            return best[0] if len(best) == 1 else None
    return None


def repeats(lines, a, b):
    """[(first step, last step, times more)] of the repeat lines between two lines."""
    out = []
    for line in lines[a:b]:
        m = cg.REPEAT.match(line.strip())
        if m:
            more = m.group(3).split()[0]
            times = TIMES.get(m.group(3)) or WORDS.get(more) or int(more)
            out.append((cg.key(m.group(1)), cg.key(m.group(2) or m.group(1)), times))
    return out


def compare(text, reasons=REASONS):
    """The assembly guide's lists against its steps: (differences, what was not compared, how many counts were)."""
    wrong, unread, compared, used = [], [], 0, set()
    lines = text.splitlines()
    sts = list(cg.steps(lines))
    heads = [i for i, line in enumerate(lines) if line.startswith("## ")] + [len(lines)]
    for a, b in zip(heads, heads[1:]):
        m = cg.CHAPTER.match(lines[a])
        if not m:
            continue
        chap, where = int(m.group(1)), f"ASSEMBLY.md: chapter {m.group(1)}"
        inside = [s for s in sts if a < s["line"] - 1 < b]
        at = next((i for i in range(a, b) if lines[i].startswith(LIST)), None)
        if at is None or not inside:
            unread.append(f"{where}: no steps, so no parts list" if not inside else f"{where}: no '{LIST}' line")
            continue
        end = next((i for i in range(at, b) if not lines[i].strip()), b)
        listed = entries(" ".join(line.strip() for line in lines[at:end]))
        sums, seen, loose = [0] * len(listed), [[] for _ in listed], set()
        again = repeats(lines, a, b)
        for s in inside:
            times = 1 + sum(n for lo, hi, n in again if lo <= cg.key(s["num"]) <= hi)
            for item, name, n, _ in step_parts(dict(s["fields"]).get("Parts", "none")):
                i = owner(name, listed)
                if i is None:
                    wrong.append(f"{where}: step {s['num']} picks up {item!r}, which fits no entry of the chapter's list, or two alike")
                    continue
                seen[i].append(s["num"])
                if n is None:
                    loose.add(i) if not item.startswith("the rest of") else None
                else:
                    sums[i] += n * times
        for i, (item, name, _, n) in enumerate(listed):
            reason = reasons.get((chap, name))
            if reason:
                used.add((chap, name))
                if (sums[i], n) != reason[:2]:
                    wrong.append(f"{where}: {name}: the steps add up to {sums[i]} and the list says {n}; REASONS has {reason[0]} and {reason[1]}")
                else:
                    unread.append(f"{where}: {name}: the steps add up to {sums[i]}, the list says {n}: {reason[2]}")
            elif not seen[i]:
                if LATER.search(item):
                    unread.append(f"{where}: {item!r}: no step's Parts has it")
                elif item.startswith("the "):
                    unread.append(f"{where}: {item!r}: already on the machine or the table, no step's Parts has it")
                else:
                    wrong.append(f"{where}: {name}: the list has it ({item!r}), and no step's Parts does")
            elif n is None and not sums[i]:
                unread.append(f"{where}: {name}: no number in the list or the steps, compared by name only")
            elif i in loose:
                unread.append(f"{where}: {name}: a step gives no number (steps {', '.join(seen[i])}), the list says {n}")
            elif n != sums[i]:
                wrong.append(f"{where}: {name}: the list says {n if n is not None else 'no number'}, "
                             f"steps {', '.join(seen[i])} add up to {sums[i]}")
            else:
                compared += 1
    wrong += [f"REASONS names chapter {c}'s {n!r}, which the chapter's list does not have" for c, n in reasons if (c, n) not in used]
    return wrong, unread, compared


def compare_column(text):
    """The user manual's table of a column against its steps, by ID or file name. A part the chapters that make a column up
    have is counted there; the chapters that fit it pick the same one up again, made up, so they count only for the rest."""
    wrong, unread, compared = [], [], 0
    chapter = re.search(rf"^## {COLUMN[0]}\. .*?(?=^## )", text, re.M | re.S)
    rows = re.findall(r"^\| ([^|]+) \| ([^|]+) \| (\d[^|]*) \|$", chapter.group(), re.M) if chapter else []
    table = {}
    for name, ids, many in rows:
        for pid in re.findall(r"`(\w+)`", ids) or cg.ID.findall(ids):
            table[pid] = (name, int(re.match(r"\d+", many).group()))
    if not table:
        return [f"USER_MANUAL.md: chapter {COLUMN[0]} has no table of what is in a column"], [], 0
    sums = [{}, {}]
    for s in cg.steps(text.splitlines()):
        group = next((g for g in (0, 1) if s["chap"] in COLUMN[g + 1]), None)
        for item in cg.split_items(dict(s["fields"]).get("Parts", "none")) if group is not None else []:
            n = re.match(r"(\d+) × ", item)
            if item == "none" or re.search(r"from step \d", item):     # the same one, put back
                continue
            for pid in re.findall(r"`(\w+)`", item) or cg.ID.findall(item):
                if n:
                    sums[group][pid] = sums[group].get(pid, 0) + int(n.group(1))
                elif pid in table and pid not in COLUMN_BY_NAME:
                    wrong.append(f"USER_MANUAL.md: step {s['num']}: {pid} without a number; the table has {table[pid][1]}")
    for pid, (name, many) in table.items():
        got = sums[0].get(pid) or sums[1].get(pid, 0)
        if pid in COLUMN_BY_NAME:
            unread.append(f"USER_MANUAL.md: chapter {COLUMN[0]}'s table: {name} ({pid}): not compared, {COLUMN_BY_NAME[pid]}")
        elif got != many:
            wrong.append(f"USER_MANUAL.md: chapter {COLUMN[0]}'s table: {name} ({pid}): the table says {many}, the steps add up to {got}")
        else:
            compared += 1
    for pid in sorted((set(sums[0]) | set(sums[1])) - set(table) - {"bin_prop"}):     # the prop is a tool, named under the table
        wrong.append(f"USER_MANUAL.md: the steps for a column pick up {pid}, and chapter {COLUMN[0]}'s table has no row for it")
    return wrong, unread, compared


def check(guides):
    """All guides (name -> text): (differences, what was not compared, how many counts were)."""
    a, b = compare(guides["ASSEMBLY.md"]), compare_column(guides["USER_MANUAL.md"])
    unread = a[1] + b[1]
    wrong = a[0] + b[0]
    if any(f == "Parts" for s in cg.steps(guides["SETUP.md"].splitlines()) for f, _ in s["fields"]):
        wrong.append("SETUP.md: a step has a Parts field, and nothing compares it")
    else:
        unread.append("SETUP.md: no step has a Parts field: nothing to compare")
    return wrong, unread, a[2] + b[2]


def main():
    wrong, unread, compared = check({n: (cg.GUIDE / n).read_text() for n in cg.GUIDES})
    print(f"parts lists: {compared} counts agree with their steps; {len(unread)} entries not compared by count:")
    for line in unread:
        print("  ", line)
    for line in wrong:
        print("ERROR:", line)
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
