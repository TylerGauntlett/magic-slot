#!/usr/bin/env python3
"""Check the guides in release/guide/ against release/guide/STYLE.md (T-0021, T-0115).

    python3 lanes/docs/check_guides.py            # draft rules
    python3 lanes/docs/check_guides.py --release  # also: no [assumed], no OPEN, no unallocated part
    python3 -m pytest lanes/docs -q               # the checker's own tests (test_check_guides.py)

Rules checked (STYLE.md marks each with a tick):
  * a guide whose status line says Skeleton holds headings and comments only, and every heading below the title is
    followed by a `<!-- source: ... -->` comment;
  * every `### Step n.n · Title` has the fields its guide requires, in STYLE.md's order, each at most once;
  * the title starts with an imperative verb from VERBS (add a verb there when a new one is needed);
  * **Do** is one sentence of at most DO_WORDS words, with no "then";
  * every item under **Parts** carries an ID (`S-`, `P-` or `F-` and three digits) or the marker `S- not allocated`,
    `P- not allocated` or `F- not allocated`; markers are counted;
  * every S- and F- ID anywhere in a guide (a step's Tools or Do, a table, an OPEN) is a row of release/bom/bom.csv (T-0292);
  * **Picture** is `none needed` or `required (<reason>) — `img/<letter>-<step>.png``, followed by
    `, not rendered yet` until the file exists;
  * `OPEN` inside a field has the form `` `OPEN`: <what> → <task> ``; a chapter-level gap is `> OPEN: <what> → <task>`;
  * in a guide with numbered chapters (`## 6. Title`), step n.m sits in chapter n, steps are numbered in order, a
    chapter has at most MAX_STEPS steps, and a chapter with steps opens with its parts and tools (assembly) and ends
    with `**Chapter check.**` or a `> OPEN:` after its last step;
  * every "step n.n" the guide mentions exists in it, every number of a list included ("steps 1.2, 1.3 and 1.4");
    a Warning's "until step n.n" names a later step;
  * a chapter or step number that stands beside another guide's name ("chapters 19 to 21 of the user manual", "the setup
    guide's step 3.5", "SETUP.md chapter 4") exists in the guide it names, not in the one it stands in (T-0549);
  * a range of steps is written with "to": a dash between two step numbers, or "repeat" before a step number, is an
    error (T-0206);
  * a repeat line has exactly the form `Do steps 7.1 to 7.4 twice more for <what>.` (or `and`, `once more`, `<n> more
    times`) and names earlier steps;
  * the assembly guide's table of printed pieces agrees with the drawn machine (demo/cad_positions.json) both ways
    (T-0206, T-0257): a row's count differs, a row names no drawn piece, or a drawn printed piece has no row; and its
    `**In all**` row is the sum of the rows. Here these are warnings in draft mode and errors with --release; the test
    test_parts_table_agrees_with_the_drawn_wall fails on them in CI (`guide pages`), and the pull request that changes
    the pieces corrects the row, whatever its lane (T-0370, meta/PROTOCOL.md "Checks that must be green");
  * that table has its `**In all**` row: an error in draft mode too, since only this lane can delete it (T-0292);
  * each chapter's parts list agrees with the sum of its steps, and the user manual's table of a column with the steps that
    use it; what cannot be compared is printed (parts_sums.py, T-0615);
  * STYLE.md contains at least one well-formed step (the worked example).
With --release: no assumption tag (`[assumed`, `[derived from assumed`, any `[... assumed ...]`), no `OPEN` and no
unallocated part anywhere in the three guides, and no skeleton.
Exit status 1 on any error. Standard library only.
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUIDE = ROOT / "release" / "guide"
ORDER = ["Parts", "Tools", "Screen", "Picture", "Way round", "Warning", "Do", "Check", "If not"]
REQUIRED = {
    "ASSEMBLY.md": ["Parts", "Tools", "Picture", "Do", "Check", "If not"],
    "SETUP.md": ["Tools", "Picture", "Do", "Check", "If not"],
    "USER_MANUAL.md": ["Screen", "Picture", "Do", "Check", "If not"],
    "STYLE.md": ["Parts", "Tools", "Picture", "Do", "Check", "If not"],
}
LETTER = {"ASSEMBLY.md": "A", "SETUP.md": "S", "USER_MANUAL.md": "U", "STYLE.md": "A"}
GUIDES = ["ASSEMBLY.md", "SETUP.md", "USER_MANUAL.md"]  # STYLE.md is checked for its example only
DO_WORDS = 25    # STYLE.md "Words": sentences under about 25 words; enforced on Do (T-0115)
MAX_STEPS = 12   # STYLE.md rule 4 [assumed; a limit chosen in T-0021]
VERBS = {
    "add", "align", "answer", "ask", "attach", "bolt", "check", "clamp", "choose", "clean", "clip", "close", "confirm", "connect", "copy", "download", "drill", "eject", "empty", "erase",
    "feed", "file", "fill", "find", "fit", "flash", "fold", "glue", "hold", "insert", "label", "lay", "lead", "lift", "load", "look",
    "lower", "make", "mark", "measure", "mount", "open", "peel", "pick", "place", "plug", "press", "print", "pull", "push",
    "put", "read", "remove", "return", "route", "run", "save", "screw", "seat", "set", "slide", "solder", "stand", "start", "strip",
    "switch", "take", "tap", "thread", "tighten", "turn", "type", "unload", "unplug", "wait", "wipe", "write",
    "cut", "shrink", "tape", "wrap", "join", "stick", "tie",
}
STEP = re.compile(r"^### Step (\d+)\.(\d+)([a-z]?) · (.+)$")
FIELD = re.compile(r"^- \*\*(.+?):\*\* ?(.*)$")
CHAPTER = re.compile(r"^## (\d+)\. ")
ID = re.compile(r"\b[SPF]-\d{3}[a-z]?\b")
MARKER = re.compile(r"\b([SPF])- not allocated\b")
FIELD_OPEN = re.compile(r"`OPEN`: \S.* → \S")
CHAPTER_OPEN = re.compile(r"^> OPEN: \S.* → \S")
PICTURE = re.compile(r"^required \((.+)\) — `img/([ASU])-(\d+\.\d+[a-z]?)\.png`(, not rendered yet)?$")
NUM = r"\d+\.\d+[a-z]?"
# "step 6.2", "steps 1.2, 1.3 and 1.4", "steps 7.1 to 7.4", "steps 7.1-7.4": every number of the list (T-0206)
STEP_REF = re.compile(rf"\b[Ss]teps? ({NUM}(?:(?:,? (?:and|or|to) |, ?| ?[-–] ?){NUM})*)")
STEP_NUM = re.compile(NUM)
DASH_RANGE = re.compile(rf"\b({NUM}) ?[-–] ?({NUM})\b")
REPEAT_WORD = re.compile(rf"\b[Rr]epeat(?:s|ed|ing)?\b[^.]*?\b{NUM}\b")
# The release rule's assumption tags: the same pattern lanes/qa/release_checks.py counts (T-0206)
ASSUMED = re.compile(r"\[[^\]\n]*\bassumed\b", re.I)
POSITIONS = ROOT / "demo" / "cad_positions.json"
TABLE_HEAD = re.compile(r"^\| Piece \| File name \| How many \|")
TABLE_ROW = re.compile(r"^\| [^|]+ \| `(\w+)` \| (\d+) \|")
TABLE_TOTAL = re.compile(r"^\| \*\*In all\*\* \|[^|]*\| \*\*(\d+)\*\* \|")
# A number of another guide (T-0549), in the three ways the guides write it: "chapter 7 of the setup guide"; "the assembly
# guide's chapter 1", "user manual, chapters 12 and 13", "SETUP.md chapter 4"; "as the assembly guide says at the end of its chapter 3"
BOOKS = {"assembly guide": "ASSEMBLY.md", "setup guide": "SETUP.md", "user manual": "USER_MANUAL.md", "user guide": "USER_MANUAL.md"}
BOOK = r"(?P<book>(?:assembly|setup|user)\s+guide|user\s+manual|(?:ASSEMBLY|SETUP|USER_MANUAL)\.md)"
PLACE = rf"\b(?:chapters?|steps?)\s+(?P<nums>\d+(?:\.\d+[a-z]?)?(?:(?:,?\s+(?:and|or|to)\s+|,\s+)\d+(?:\.\d+[a-z]?)?)*)"
CROSS = [re.compile(p, re.I) for p in (
    rf"{PLACE},?\s+(?:of|in)\s+(?:the\s+)?{BOOK}",
    rf"\b{BOOK}(?:'s|,)?\s+{PLACE}",
    rf"\b{BOOK}[^.;:|]{{0,60}}?\bits\s+{PLACE}")]
REPEAT = re.compile(r"^Do steps? (\d+\.\d+[a-z]?)(?: (?:and|to) (\d+\.\d+[a-z]?))? (once more|twice more|\w+ more times) for .+\.$")


def bom_ids():
    with open(ROOT / "release" / "bom" / "bom.csv", newline="") as f:
        return {row["id"] for row in csv.DictReader(f)}


def key(num):
    """Sort key for a step number such as '8.3' or '2.3a'."""
    m = re.match(r"(\d+)\.(\d+)([a-z]?)$", num)
    return (int(m.group(1)), int(m.group(2)), m.group(3))


def split_items(text):
    """Split a Parts line at commas that are not inside parentheses or backticks."""
    items, depth, tick, cur = [], 0, False, ""
    for ch in text:
        if ch == "`":
            tick = not tick
        elif ch == "(" and not tick:
            depth += 1
        elif ch == ")" and not tick:
            depth -= 1
        if ch == "," and depth == 0 and not tick:
            items.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        items.append(cur.strip())
    return items


def check_skeleton(name, lines, errors):
    status_seen = False
    for i, line in enumerate(lines, 1):
        s = line.strip()
        if not s or s.startswith("#") or (s.startswith("<!--") and s.endswith("-->")):
            continue
        if s.startswith("Status: Skeleton") and not status_seen:
            status_seen = True
            continue
        errors.append(f"{name}:{i}: a skeleton holds headings and comments only: {s[:60]!r}")
    for i, line in enumerate(lines):
        if line.startswith("##"):
            nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
            if not nxt.startswith("<!-- source:"):
                errors.append(f"{name}:{i + 1}: heading without a source comment: {line.strip()!r}")


def steps(lines):
    """Yield dicts: line, num, chap, title, fields [(field, text)], end (index of the line after the step)."""
    cur = None
    for i, line in enumerate(lines, 1):
        m = STEP.match(line)
        # A step is its heading and field lines; a line indented under a field (a command in its own code block,
        # indented 8 spaces as Markdown nests a code block in a list item: STYLE.md "Words") continues it (T-0267).
        cont = line.startswith("        ") and line.strip()
        ends = cur and (m or (line.strip() and not FIELD.match(line) and not cont))
        if ends:
            cur["end"] = i - 1
            yield cur
            cur = None
        if m:
            cur = {"line": i, "num": f"{m.group(1)}.{m.group(2)}{m.group(3)}", "chap": int(m.group(1)),
                   "title": m.group(4), "fields": []}
        elif cur:
            f = FIELD.match(line)
            if f:
                cur["fields"].append((f.group(1), f.group(2)))
            elif line.startswith("        ") and line.strip() and cur["fields"]:
                cur.setdefault("blocks", []).append((cur["fields"][-1][0], line.strip()))
    if cur:
        cur["end"] = len(lines)
        yield cur


def check_fields(name, st, ids, release, errors, warnings, counts):
    where = f"{name}:{st['line']}: step {st['num']}"
    fields = st["fields"]
    names = [f for f, _ in fields]
    first = re.split(r"[\s,]", st["title"], maxsplit=1)[0]
    if first.lower() not in VERBS or not first[0].isupper():
        errors.append(f"{where}: title must start with an imperative verb, capitalised ({first!r} is not in VERBS)")
    for req in REQUIRED[name]:
        if req not in names:
            errors.append(f"{where}: missing field {req}")
    for f in set(names):
        if f not in ORDER:
            errors.append(f"{where}: unknown field {f}")
        elif names.count(f) > 1:
            errors.append(f"{where}: field {f} appears more than once (one action per step)")
    known = [f for f in names if f in ORDER]
    if known != sorted(known, key=ORDER.index):
        errors.append(f"{where}: fields out of order; expected {', '.join(ORDER)}")
    for f, text in fields:
        if not text.strip():
            errors.append(f"{where}: field {f} is empty")
            continue
        if f == "Do":
            words = len(text.split())
            if words > DO_WORDS:
                errors.append(f"{where}: Do has {words} words; at most {DO_WORDS} (move the way round to Way round)")
            if re.search(r"\bthen\b", text, re.I):
                errors.append(f"{where}: Do says 'then': that is two steps")
            if re.search(r"[.!?] +\S", text.strip()):
                errors.append(f"{where}: Do is more than one sentence")
        if f == "Parts" and text.strip() != "none":
            for item in split_items(text):
                if not ID.search(item) and not MARKER.search(item):
                    errors.append(f"{where}: part without an ID or a 'not allocated' marker: {item!r}")
            for kind in MARKER.findall(text):
                counts[kind] += 1
                (errors if release else warnings).append(f"{where}: {kind}- not allocated (a part without an ID)")
        if f == "Picture" and text.strip() != "none needed":
            m = PICTURE.match(text.strip())
            if not m:
                errors.append(f"{where}: Picture must be 'none needed' or "
                              "'required (<reason>) — `img/<letter>-<step>.png`[, not rendered yet]'")
            else:
                if m.group(2) != LETTER[name] or (name != "STYLE.md" and m.group(3) != st["num"]):
                    errors.append(f"{where}: picture file must be img/{LETTER[name]}-{st['num']}.png")
                exists = (GUIDE / "img" / f"{m.group(2)}-{m.group(3)}.png").exists()
                if not exists and not m.group(4):
                    errors.append(f"{where}: picture file does not exist: add ', not rendered yet'")
                if exists and m.group(4):
                    errors.append(f"{where}: picture exists: drop ', not rendered yet'")
        if "OPEN" in text and not FIELD_OPEN.search(text):
            errors.append(f"{where}: {f}: write an open point as `OPEN`: <what> → <task>")


def spread(text):
    """The numbers of a list: "19 to 21" gives 19, 20 and 21; "4.1 to 4.4" the four; "4, 9 and 10" the three."""
    out = re.findall(r"\d+(?:\.\d+)?[a-z]?", text)
    for a, b in re.findall(r"(\d+(?:\.\d+)?) to (\d+(?:\.\d+)?)(?![\d.]*[a-z])", " ".join(text.split())):
        head, first = a.rpartition(".")[::2]
        if head == b.rpartition(".")[0]:
            out += [f"{head}.{n}" if head else str(n) for n in range(int(first) + 1, int(b.rpartition(".")[2]))]
    return sorted(set(out), key=lambda n: key(n) if "." in n else (int(n), -1, ""))


def headings(guide, number):
    """The headings `number` leads to in the guide's text; none when it has no such chapter or step."""
    if "." in number:
        return re.findall(rf"^### Step {re.escape(number)} · (.+)$", guide, re.M)
    chapter = re.search(rf"^## {number}\. .*?(?=^## |\Z)", guide, re.M | re.S)
    return re.findall(r"^###? (?!Step )(.+)$", chapter.group(), re.M) if chapter else []


def cross_refs(name, text):
    """[(guide, numbers, start, end)] for the numbers that `text`, the guide `name`, gives of another guide; the place is
    that of the numbers. A number beside the guide's own name is its own and is left out."""
    found = {}
    for form in CROSS:
        for m in form.finditer(text):
            if "\n\n" in m.group():
                continue
            book = " ".join(m.group("book").split())
            guide = BOOKS.get(book.lower(), book.upper().replace(".MD", ".md"))
            found.setdefault(m.span("nums"), (guide, spread(m.group("nums"))))
    return [(guide, nums, *at) for at, (guide, nums) in sorted(found.items()) if guide != name]


def check_cross_refs(name, text, guides):
    """Every number `name` gives of another guide leads somewhere in that guide's text (`guides`: name -> text)."""
    return [f"{name}:{text.count(chr(10), 0, start) + 1}: names {'step' if '.' in n else 'chapter'} {n} of {guide}, which does not exist"
            for guide, nums, start, _ in cross_refs(name, text) for n in nums if not headings(guides[guide], n)]


def check_structure(name, lines, sts, errors):
    """Chapters, numbering, chapter checks, cross-references and repeat lines (guides with numbered chapters)."""
    nums = {s["num"] for s in sts}
    chapters = []  # (line index, number, end index)
    for i, line in enumerate(lines):
        m = CHAPTER.match(line)
        if m:
            chapters.append([i, int(m.group(1)), len(lines)])
        elif line.startswith("## ") and chapters and chapters[-1][2] == len(lines):
            chapters[-1][2] = i
    for c in range(len(chapters) - 1):
        chapters[c][2] = min(chapters[c][2], chapters[c + 1][0])
    for start, chap, end in chapters:
        inside = [s for s in sts if start < s["line"] - 1 < end]
        for s in inside:
            if s["chap"] != chap:
                errors.append(f"{name}:{s['line']}: step {s['num']} sits in chapter {chap}")
        plain = [s for s in inside if not s["num"][-1].isalpha()]
        for n, s in enumerate(plain, 1):
            if s["num"] != f"{chap}.{n}":
                errors.append(f"{name}:{s['line']}: step {s['num']} out of sequence; expected {chap}.{n}")
                break
        if len(inside) > MAX_STEPS:
            errors.append(f"{name}:{start + 1}: chapter {chap} has {len(inside)} steps; at most {MAX_STEPS}")
        if not inside:
            continue
        head = lines[start:inside[0]["line"] - 1]
        if name == "ASSEMBLY.md" and not any(l.startswith("Parts for this chapter:") for l in head):
            errors.append(f"{name}:{start + 1}: chapter {chap} must open with 'Parts for this chapter: … Tools: …'")
        tail = lines[inside[-1]["end"]:end]
        if not any(l.startswith("**Chapter check.**") or l.startswith("> OPEN:") for l in tail):
            errors.append(f"{name}:{start + 1}: chapter {chap} has steps but no '**Chapter check.**' "
                          "(or a '> OPEN:') after its last step")
    elsewhere = [(a, b) for _, _, a, b in cross_refs(name, "\n".join(lines))]     # looked up there: check_cross_refs()
    begin = 0
    for i, line in enumerate(lines, 1):
        here, begin = begin, begin + len(line) + 1
        if STEP.match(line):
            continue
        for m in STEP_REF.finditer(line):
            if any(a <= here + m.start(1) < b for a, b in elsewhere):
                continue
            for ref in STEP_NUM.findall(m.group(1)):
                if ref not in nums:
                    errors.append(f"{name}:{i}: mentions step {ref}, which does not exist")
        for m in DASH_RANGE.finditer(line):
            said_step = re.search(r"\b(?:[Ss]teps?|[Rr]epeat\w*)\b[^.]*$", line[:m.start()])
            if said_step or (m.group(1) in nums and m.group(2) in nums):
                errors.append(f"{name}:{i}: write a range of steps as 'steps {m.group(1)} to {m.group(2)}', not with a dash")
        if REPEAT_WORD.search(line):
            errors.append(f"{name}:{i}: a repeat is written 'Do steps 7.1 to 7.4 once more for <what>.' (STYLE.md rule 8)")
        s = line.strip()
        if s.startswith("> OPEN") and not CHAPTER_OPEN.match(s):
            errors.append(f"{name}:{i}: write a chapter-level gap as '> OPEN: <what> → <task>'")
        if s.startswith("Do step"):
            m = REPEAT.match(s)
            if not m:
                errors.append(f"{name}:{i}: a repeat line reads 'Do steps 7.1 to 7.4 once more for <what>.'")
            else:
                before = [x["num"] for x in sts if x["line"] < i]
                for ref in (m.group(1), m.group(2)):
                    if ref and ref not in before:
                        errors.append(f"{name}:{i}: a repeat line may name only earlier steps ({ref})")
    for s in sts:
        for f, text in s["fields"]:
            if f == "Warning":
                for ref in re.findall(r"until step (\d+\.\d+[a-z]?)", text):
                    if ref in nums and key(ref) <= key(s["num"]):
                        errors.append(f"{name}:{s['line']}: step {s['num']}: Warning names step {ref}, "
                                      "which is not later")


def check_text(name, text, ids, release=False):
    """Check one file's text. Returns (errors, warnings, number of steps, counts of unallocated markers)."""
    errors, warnings, counts = [], [], {"S": 0, "P": 0, "F": 0}
    lines = text.splitlines()
    skeleton = any(l.startswith("Status: Skeleton") for l in lines[:6])
    if skeleton:
        check_skeleton(name, lines, errors)
        if release:
            errors.append(f"{name}: still a skeleton")
    sts = list(steps(lines))
    for i, line in enumerate(lines, 1):
        at = next((f"step {s['num']}: " for s in sts if s["line"] <= i <= s["end"]), "")
        for pid in ID.findall(line):
            if pid[0] in "SF" and pid not in ids:
                errors.append(f"{name}:{i}: {at}{pid} is not in release/bom/bom.csv")
    for st in sts:
        check_fields(name, st, ids, release, errors, warnings, counts)
    if name != "STYLE.md":
        check_structure(name, lines, sts, errors)
        if release:
            for i, line in enumerate(lines, 1):
                if ASSUMED.search(line) or re.search(r"\bOPEN\b", line):
                    errors.append(f"{name}:{i}: a released guide carries no [assumed] and no OPEN")
    if name == "STYLE.md" and not sts:
        errors.append("STYLE.md: no worked example step found")
    return errors, warnings, len(sts), counts, skeleton


def drawn_counts(path=POSITIONS):
    """Printed pieces of the drawn machine by file name, from demo/cad_positions.json; {} if it is not there.
    The two keeper instances (`bin_keeper_top`, `bin_keeper_back`) are one printed piece, `bin_keeper`; the two peel posts are one too. A placeholder
    (`fidelity: placeholder`, no box: the release finger, an upgrade off the MVP) is not a piece anyone prints (T-0257)."""
    if not path.exists():
        return {}
    counts = {}
    for inst in json.loads(path.read_text())["instances"].values():
        if inst.get("kind") != "printed" or inst.get("fidelity") == "placeholder":
            continue
        part = re.sub(r"^(bin_keeper|peel_post_2_5)_\w+$", r"\1", inst["part"])
        counts[part] = counts.get(part, 0) + 1
    return counts


def parts_table(text):
    """The assembly guide's printed-pieces table: ({file name: (line, count)}, (line, stated total) or None)."""
    rows, total, inside = {}, None, False
    for i, line in enumerate(text.splitlines(), 1):
        if TABLE_HEAD.match(line):
            inside = True
            continue
        if inside and not line.startswith("|"):
            break
        if not inside:
            continue
        m = TABLE_ROW.match(line)
        if m:
            rows[m.group(1)] = (i, int(m.group(2)))
        t = TABLE_TOTAL.match(line)
        if t:
            total = (i, int(t.group(1)))
    return rows, total


def check_table_total(text):
    """The printed-pieces table without its 'In all' row, which nothing else would miss (T-0257's review, T-0292)."""
    rows, total = parts_table(text)
    return ["ASSEMBLY.md: the printed-pieces table has no '**In all**' row"] if rows and total is None else []


def check_parts_table(text, drawn):
    """Where the assembly guide's printed-pieces table and the drawn machine disagree, both ways (T-0206, T-0257)."""
    out = []
    rows, total = parts_table(text)
    if not rows:
        return ["ASSEMBLY.md: no printed-pieces table ('| Piece | File name | How many |')"]
    if total and total[1] != sum(n for _, n in rows.values()):
        out.append(f"ASSEMBLY.md:{total[0]}: the table's 'In all' says {total[1]}; its rows add up to "
                   f"{sum(n for _, n in rows.values())}")
    if not drawn:
        return out
    for name, (i, n) in rows.items():
        if name not in drawn:
            out.append(f"ASSEMBLY.md:{i}: the table lists `{name}`, which the drawn machine does not have "
                       "(demo/cad_positions.json)")
        elif drawn[name] != n:
            out.append(f"ASSEMBLY.md:{i}: the table lists {n} × `{name}`; the drawn machine has {drawn[name]} "
                       "(demo/cad_positions.json)")
    for name in sorted(set(drawn) - set(rows)):
        out.append(f"ASSEMBLY.md: the drawn machine has {drawn[name]} × `{name}` (demo/cad_positions.json), "
                   "and the table has no row for it")
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    release = "--release" in argv
    errors, warnings, ids = [], [], bom_ids()
    guides = {name: (GUIDE / name).read_text() for name in GUIDES if (GUIDE / name).exists()}
    if len(guides) == len(GUIDES):
        for name in GUIDES:
            errors += check_cross_refs(name, guides[name], guides)
        import parts_sums     # here, not at the top: it imports this file
        wrong, unread, compared = parts_sums.check(guides)
        errors += wrong
        print(f"parts lists: {compared} counts agree with their steps; {len(unread)} entries not compared by count:")
        for line in unread:
            print("  ", line)
    for name in GUIDES + ["STYLE.md"]:
        path = GUIDE / name
        if not path.exists():
            errors.append(f"{name}: missing")
            continue
        e, w, n, counts, skeleton = check_text(name, path.read_text(), ids, release and name != "STYLE.md")
        errors += e
        warnings += w
        if name == "ASSEMBLY.md":
            table = check_parts_table(path.read_text(), drawn_counts())
            (errors if release else warnings).extend(table)
            errors += check_table_total(path.read_text())
        marks = ", ".join(f"{v} × {k}- not allocated" for k, v in counts.items() if v)
        print(f"{name}: {'skeleton, ' if skeleton else ''}{n} step(s){'; ' + marks if marks else ''}")
    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("ERROR:", e)
    print("ok" if not errors else f"{len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
