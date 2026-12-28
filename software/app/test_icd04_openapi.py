"""ICD-04 and software/app/openapi.yaml state the same contract (T-0219).

The document is what people read; the OpenAPI file is what code is built and tested against. This test fails when
an endpoint, a query parameter, a field of a request or an answer, an error code (or its HTTP status), an endpoint's
list of errors, or an enumerated value (fault causes, attention kinds and choices, how a job ended, job kinds) is in
one and not the other, and when one field name has two JSON types anywhere in the file. Since T-0261 it also reads
each object block as a tree: every quoted vocabulary (`state: "idle" | ...`) must equal the file's `enum` for that
field, and the reverse, and a field's `?` must agree with the file's `required`, at every depth. It checks names,
types, vocabularies and presence, not meaning.

How the document is read (ICD-04, "How objects are written"): objects are fenced `Name = {...}` blocks; the endpoint
table of section 2 gives method and path, request, answer and errors; a table cell names an object in backticks
(`Status`) or writes one in place (`{field, field?}`); quoted values are a field's vocabulary and are not fields.

Standard library, pytest and PyYAML.
"""
from __future__ import annotations

import copy
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
ICD = ROOT / "docs/interfaces/ICD-04-service-api.md"
SPEC = Path(__file__).parent / "openapi.yaml"

# One field name, two types, on purpose: `wall.column_states[].capacity` is a column's cards (a number) and
# `wall.capacity` the wall's totals (an object), as software/service/wall.py returns them (T-0170).
TYPE_EXCEPTIONS = {"capacity"}

METHOD_PATH = re.compile(r"`(GET|POST|PUT|PATCH|DELETE) (/[^`?]*)`")
KEY = re.compile(r"(?:^|(?<=[{,]))\s*([a-z_][a-z0-9_]*)\??\s*(?=[:,}]|$)", re.M)
NAME = re.compile(r"\b([A-Z][A-Za-z]+)\b")


# ---- reading the document -------------------------------------------------------------------------------------

def section(text: str, start: str, end: str) -> str:
    return text.split(start, 1)[1].split(end, 1)[0]


def cells(line: str) -> list[str]:
    """A markdown table row's cells; a `|` inside backticks is text, not a cell edge."""
    out, cur, tick = [], "", False
    for ch in line.strip().strip("|"):
        if ch == "`":
            tick = not tick
        if ch == "|" and not tick:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    out.append(cur.strip())
    return out


def table(text: str) -> list[list[str]]:
    """Every row of the markdown tables in `text`, header and rule rows left out."""
    lines = [l for l in text.splitlines() if l.strip().startswith("|")]
    rule = [set("".join(cells(l))) <= set("-: ") for l in lines] + [False]
    return [cells(l) for i, l in enumerate(lines) if not rule[i] and not rule[i + 1]]   # a header sits on a rule


def keys(fragment: str) -> set[str]:
    """Field names in an object written as `{a, b?, c: {d}, e: [F]}`; quoted vocabularies are skipped."""
    bare = re.sub(r'"[^"]*"', "", fragment)
    return set(KEY.findall(bare))


def braces(text: str) -> list[str]:
    """Each `{...}` written inside backticks, outermost only."""
    found = []
    for span in re.findall(r"`([^`]*)`", text):
        depth, start = 0, None
        for i, ch in enumerate(span):
            if ch == "{":
                if depth == 0:
                    start = i
                depth += 1
            elif ch == "}" and depth:
                depth -= 1
                if depth == 0:
                    found.append(span[start:i + 1])
    return found


def objects(text: str) -> dict[str, str]:
    """Every `Name = {...}` in the document's fenced blocks, by name."""
    out: dict[str, str] = {}
    for block in re.findall(r"^```\n(.*?)^```", text, re.M | re.S):
        for m in re.finditer(r"^([A-Z][A-Za-z]+)\s*=\s*", block, re.M):
            i, depth = m.end(), 0
            for j in range(i, len(block)):
                depth += block[j] == "{"
                depth -= block[j] == "}"
                if depth == 0:
                    out[m.group(1)] = block[i:j + 1]
                    break
    return out


def icd_fields(fragment: str, objs: dict[str, str], seen: frozenset = frozenset()) -> set[str]:
    """The field names in a fragment, and in every object it names, all the way down."""
    out = set()
    for b in braces(fragment if "`" in fragment else f"`{fragment}`"):
        out |= keys(b)
    for name in NAME.findall(fragment):
        if name in objs and name not in seen:
            out |= icd_fields(objs[name], objs, seen | {name})
    return out


def read_icd(text: str) -> dict:
    objs = objects(text)
    endpoints = {}
    for row in table(section(text, "### 2. Endpoints", "### 2.1")):
        if len(row) < 5:
            continue
        found = METHOD_PATH.findall(row[0])
        assert len(found) == 1, f"one endpoint a row: {row[0]}"
        method, path = found[0]
        req, resp, errs = row[2], row[3], row[4]
        status = re.search(r"`(\d{3})`", resp)
        endpoints[(method.lower(), path)] = {
            "request": (set() if req == "—" else icd_fields(req, objs)),
            "query": set(re.findall(r"[?&]([a-z_]+)=", req)),
            "status": status.group(1) if status else None,
            "response": icd_fields(resp, objs),
            "errors": set(re.findall(r"`([a-z_]+)`", re.sub(r"\([^)]*\)", "", errs))),   # asides in brackets
        }
    errors = {}
    for row in table(section(text, "### 1. Conventions", "### 2. Endpoints")):
        if len(row) == 4 and re.fullmatch(r"`[a-z_]+`", row[0]):
            errors[row[0].strip("`")] = int(row[1])
    def first_col(start, end):
        return {r[0].strip("`") for r in table(section(text, start, end)) if re.fullmatch(r"`[a-z_]+`", r[0])}
    b_rows = [r for r in table(section(text, "### 2b.", "### 2c.")) if re.fullmatch(r"`[a-z_]+`", r[0])]
    choices = set()
    for r in b_rows:
        choices |= set(re.findall(r"`([a-z_]+)`", re.sub(r"`\{[^`]*\}`", "", r[2])))
    detail = set()
    for r in b_rows:
        for b in braces(r[4]):
            detail |= keys(b)
    kinds_21 = {r[0].strip("`") for r in table(section(text, "### 2.1", "### 2a."))
                if re.fullmatch(r"`[a-z_]+`", r[0])}
    return {
        "objects": objs,
        "endpoints": endpoints,
        "errors": errors,
        "fault_causes": first_col("### 2c.", "### 2d."),
        "attention_kinds": {r[0].strip("`") for r in b_rows},
        "choices": choices,
        "detail": detail,
        "stopped_because": first_col("**`stopped_because`**", "### 2e."),
        "job_kinds": kinds_21,
    }


def split_top(text: str, sep: str = ",") -> list[str]:
    """`text` cut at `sep` where no bracket, brace or quote is open."""
    out, cur, depth, quote = [], "", 0, False
    for ch in text:
        if ch == '"':
            quote = not quote
        elif not quote and ch in "{[":
            depth += 1
        elif not quote and ch in "}]":
            depth -= 1
        if ch == sep and depth == 0 and not quote:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return [p.strip() for p in out if p.strip()]


def shape(fragment: str) -> dict:
    """An object written `{a, b?, c: "x" | "y", d: {e}, f: [{g}], h: Name}` as a tree, field by field:
    `{name: {"optional": bool, "vocab": set | None, "object": tree | None, "ref": Name | None}}` (T-0261)."""
    body = fragment.strip()
    assert body.startswith("{") and body.endswith("}"), fragment
    out = {}
    for part in split_top(body[1:-1]):
        name, _, kind = part.partition(":")
        name, kind = name.strip(), kind.strip()
        field = {"optional": name.endswith("?"), "vocab": None, "object": None, "ref": None}
        name = name.rstrip("?")
        inner = kind[1:-1].strip() if kind.startswith("[") and kind.endswith("]") else kind
        if inner.startswith('"'):
            field["vocab"] = set(re.findall(r'"([^"]*)"', inner))
        elif inner.startswith("{") and inner != "{...}":         # `{...}`: an object of any fields
            field["object"] = shape(inner)
        elif re.fullmatch(r"[A-Z][A-Za-z]+", inner):
            field["ref"] = inner
        out[name] = field
    return out


# ---- reading the OpenAPI file ---------------------------------------------------------------------------------

def resolve(spec: dict, node: dict) -> dict:
    while isinstance(node, dict) and "$ref" in node:
        ref = node["$ref"].removeprefix("#/").split("/")
        node = spec
        for part in ref:
            node = node[part]
    return node


def spec_fields(spec: dict, node, seen: frozenset = frozenset()) -> set[str]:
    """Every property name under a schema, through $ref, items and oneOf/anyOf/allOf."""
    if not isinstance(node, dict):
        return set()
    if "$ref" in node:
        if node["$ref"] in seen:
            return set()
        return spec_fields(spec, resolve(spec, node), seen | {node["$ref"]})
    out = set()
    for name, prop in (node.get("properties") or {}).items():
        out.add(name)
        out |= spec_fields(spec, prop, seen)
    if "items" in node:
        out |= spec_fields(spec, node["items"], seen)
    for k in ("oneOf", "anyOf", "allOf"):
        for sub in node.get(k, []):
            out |= spec_fields(spec, sub, seen)
    return out


def body_schema(spec: dict, body: dict | None):
    if not body:
        return None
    content = resolve(spec, body).get("content") or {}
    return next(iter(content.values()), {}).get("schema") if content else None


def read_spec(spec: dict) -> dict:
    endpoints = {}
    for path, item in spec["paths"].items():
        for method, op in item.items():
            if method == "parameters":
                continue
            params = [resolve(spec, p) for p in item.get("parameters", []) + op.get("parameters", [])]
            ok = sorted(c for c in op["responses"] if c.startswith("2"))
            assert len(ok) == 1, f"{method} {path}: one success answer"
            endpoints[(method, path)] = {
                "request": spec_fields(spec, body_schema(spec, op.get("requestBody"))),
                "query": {p["name"] for p in params if p["in"] == "query"},
                "status": ok[0],
                "response": spec_fields(spec, body_schema(spec, op["responses"][ok[0]])),
                "errors": set(op.get("x-errors", [])),
                "error_statuses": {c for c in op["responses"] if c[0] in "45"},
            }
    schemas = spec["components"]["schemas"]
    return {
        "endpoints": endpoints,
        "objects": {n: s for n, s in schemas.items() if s.get("type") == "object"},
        "errors": spec["components"]["x-error-codes"],
        "error_enum": set(schemas["Error"]["properties"]["error"]["enum"]),
        "fault_causes": set(schemas["FaultCause"]["enum"]),
        "attention_kinds": set(schemas["AttentionItem"]["properties"]["kind"]["enum"]),
        "choices": set(schemas["AttentionItem"]["properties"]["choices"]["items"]["enum"]),
        "detail": set(schemas["AttentionDetail"]["properties"]),
        "stopped_because": set(schemas["Job"]["properties"]["stopped_because"]["enum"]),
        "job_kinds": set(schemas["JobRequest"]["properties"]["kind"]["enum"]),
    }


def json_type(spec: dict, prop: dict) -> str:
    prop = resolve(spec, prop)
    for k in ("oneOf", "anyOf"):
        if k in prop:
            types = {json_type(spec, s) for s in prop[k]} - {"null"}
            return "|".join(sorted(types))
    t = prop.get("type", "object" if "properties" in prop else "?")
    if isinstance(t, list):
        t = "|".join(sorted(set(t) - {"null"}))
    return t


def field_types(spec: dict) -> dict[str, set[str]]:
    seen: dict[str, set[str]] = {}

    def walk(node):
        node = resolve(spec, node) if isinstance(node, dict) else node
        if not isinstance(node, dict):
            return
        for name, prop in (node.get("properties") or {}).items():
            seen.setdefault(name, set()).add(json_type(spec, prop))
            walk(prop)
        if "items" in node:
            walk(node["items"])
        for k in ("oneOf", "anyOf", "allOf"):
            for sub in node.get(k, []):
                if "$ref" not in sub:
                    walk(sub)

    for schema in spec["components"]["schemas"].values():
        walk(schema)
    return seen


# ---- the comparison -------------------------------------------------------------------------------------------

def differences(icd_text: str, spec: dict) -> list[str]:
    """Every way the two disagree, as sentences; empty when they state the same contract."""
    d, s, out = read_icd(icd_text), read_spec(spec), []

    def both(what, a, b):
        if a - b:
            out.append(f"{what}: in ICD-04 only: {sorted(a - b)}")
        if b - a:
            out.append(f"{what}: in openapi.yaml only: {sorted(b - a)}")

    both("endpoints", {f"{m.upper()} {p}" for m, p in d["endpoints"]}, {f"{m.upper()} {p}" for m, p in s["endpoints"]})
    for key in sorted(set(d["endpoints"]) & set(s["endpoints"])):
        a, b, name = d["endpoints"][key], s["endpoints"][key], f"{key[0].upper()} {key[1]}"
        for part in ("request", "query", "response", "errors"):
            both(f"{name} {part}", a[part], b[part])
        if a["status"] != b["status"]:
            out.append(f"{name}: success status {a['status']} in ICD-04, {b['status']} in openapi.yaml")
        for code in b["errors"]:
            if code in s["errors"] and str(s["errors"][code]) not in b["error_statuses"]:
                out.append(f"{name}: may answer {code} but has no {s['errors'][code]} response")
        extra = b["error_statuses"] - {str(s["errors"].get(c)) for c in b["errors"]}
        if extra:
            out.append(f"{name}: error responses {sorted(extra)} that none of its codes uses")

    both("objects", set(d["objects"]), set(s["objects"]))
    for name in sorted(set(d["objects"]) & set(s["objects"])):
        both(f"object {name}", icd_fields(d["objects"][name], d["objects"]),
             spec_fields(spec, {"$ref": f"#/components/schemas/{name}"}))

    both("error codes", set(d["errors"]), set(s["errors"]))
    both("error codes (Error.error enum)", set(d["errors"]), s["error_enum"])
    for code in set(d["errors"]) & set(s["errors"]):
        if d["errors"][code] != s["errors"][code]:
            out.append(f"error {code}: HTTP {d['errors'][code]} in ICD-04, {s['errors'][code]} in openapi.yaml")
    for part in ("fault_causes", "attention_kinds", "choices", "detail", "stopped_because", "job_kinds"):
        both(part, d[part], s[part])

    for name, types in sorted(field_types(spec).items()):
        if len(types) > 1 and name not in TYPE_EXCEPTIONS:
            out.append(f"field {name} has {len(types)} types: {sorted(types)}")
    out += shapes(d["objects"], spec)
    return out


# Fields whose vocabulary ICD-04 states in a table rather than in quotes (the table is compared above), or as a
# separately named enum (`FaultCause`, section 2c). Their enum is not looked for in the object's block.
VOCAB_IN_A_TABLE = {("AttentionItem", "kind"), ("AttentionItem", "choices"), ("Job", "stopped_because"),
                    ("Error", "error")}


def enum_of(spec: dict, prop: dict) -> tuple[set | None, bool]:
    """The enum a property holds (through $ref, an array's items and a nullable oneOf), and whether it is a named
    enum schema such as `FaultCause` rather than one written in place."""
    named = isinstance(prop, dict) and "$ref" in prop
    prop = resolve(spec, prop)
    if prop.get("type") == "array" and "items" in prop:
        named = named or "$ref" in prop["items"]
        prop = resolve(spec, prop["items"])
    for k in ("oneOf", "anyOf"):
        if k in prop:
            subs = [s for s in prop[k] if resolve(spec, s).get("type") != "null"]
            if len(subs) == 1:
                return enum_of(spec, subs[0])
    vocab = prop.get("enum")
    return (set(vocab) - {None} if vocab is not None else None), named


def object_of(spec: dict, prop: dict) -> dict | None:
    """The object schema a property holds in place (an object, a list of them, or one of them or null)."""
    prop = resolve(spec, prop) if "$ref" not in prop else None
    if prop is None:
        return None
    if prop.get("type") == "array":
        item = prop.get("items", {})
        return None if "$ref" in item else object_of(spec, item)
    for k in ("oneOf", "anyOf"):
        if k in prop:
            subs = [s for s in prop[k] if s.get("type") != "null" and "$ref" not in s]
            return object_of(spec, subs[0]) if len(subs) == 1 else None
    return prop if "properties" in prop else None


def compare_shape(where: str, tree: dict, schema: dict, spec: dict, top: str) -> list[str]:
    """One object of the document against its schema: each quoted vocabulary against the enum, each `?` against
    `required`, and the same for every object written in place inside it (T-0261)."""
    out, props, required = [], schema.get("properties") or {}, set(schema.get("required") or [])
    for name, field in sorted(tree.items()):
        if name not in props:
            continue                                         # a missing field is the field comparison's to report
        vocab, named = enum_of(spec, props[name])
        if field["vocab"] is not None or vocab is not None:
            if (top, name) in VOCAB_IN_A_TABLE or named:
                pass
            elif field["vocab"] is None:
                out.append(f"vocabulary {where}.{name}: an enum in openapi.yaml only: {sorted(vocab)}")
            elif vocab is None:
                out.append(f"vocabulary {where}.{name}: quoted in ICD-04 only: {sorted(field['vocab'])}")
            elif field["vocab"] != vocab:
                out.append(f"vocabulary {where}.{name}: in ICD-04 only {sorted(field['vocab'] - vocab)}, "
                           f"in openapi.yaml only {sorted(vocab - field['vocab'])}")
        if field["optional"] and name in required:
            out.append(f"required {where}.{name}: `?` in ICD-04, required in openapi.yaml")
        if not field["optional"] and name not in required:
            out.append(f"required {where}.{name}: no `?` in ICD-04, not required in openapi.yaml")
        if field["object"] is not None:
            inner = object_of(spec, props[name])
            if inner is None:
                out.append(f"object {where}.{name}: written in place in ICD-04, not an object in openapi.yaml")
            else:
                out += compare_shape(f"{where}.{name}", field["object"], inner, spec, top)
    return out


def shapes(objs: dict[str, str], spec: dict) -> list[str]:
    schemas, out = spec["components"]["schemas"], []
    for name in sorted(objs):
        if name in schemas:
            out += compare_shape(name, shape(objs[name]), schemas[name], spec, name)
    return out


@pytest.fixture(scope="module")
def icd_text() -> str:
    return ICD.read_text()


@pytest.fixture(scope="module")
def spec() -> dict:
    return yaml.safe_load(SPEC.read_text())


def test_the_document_and_the_file_state_the_same_contract(icd_text, spec):
    problems = differences(icd_text, spec)
    assert not problems, "ICD-04 and software/app/openapi.yaml disagree:\n  " + "\n  ".join(problems)


def test_the_reading_finds_the_whole_contract(icd_text, spec):
    """Guards the reader itself: if a table or block stops being read, the comparison would pass on nothing."""
    d = read_icd(icd_text)
    assert len(d["endpoints"]) >= 26
    assert len(d["objects"]) >= 30
    assert len(d["errors"]) == 16 and d["errors"]["cover_open"] == 409
    assert len(d["fault_causes"]) == 9 and len(d["attention_kinds"]) == 11 and len(d["stopped_because"]) == 15
    assert {"level", "row", "k", "column"} <= icd_fields(d["objects"]["Where"], d["objects"])
    assert d["endpoints"][("post", "/jobs")]["errors"] >= {"busy", "cover_open", "wall_full"}
    assert d["endpoints"][("get", "/review")]["query"] == {"outcome", "candidates", "limit", "after"}


def test_the_reading_finds_every_quoted_vocabulary_and_every_optional_mark(icd_text):
    """Guards the tree reader (T-0261): the blocks' vocabularies and `?` marks are found, nested ones included."""
    objs = read_icd(icd_text)["objects"]
    status = shape(objs["Status"])
    assert status["state"]["vocab"] == {"starting", "idle", "running", "waiting_for_person", "tray_open", "fault"}
    assert status["fault_cause"]["optional"] and not status["state"]["optional"]
    assert status["covers"]["object"]["opened_at"]["optional"]
    wall = shape(objs["Wall"])["column_states"]["object"]
    assert wall["state"]["vocab"] == {"ready", "uncalibrated", "absent"}
    assert shape(objs["AttentionDetail"])["steps"]["vocab"] == {"cap", "base", "bins", "frame", "lid"}
    assert shape(objs["JobRequest"])["wanted"]["object"]["count"]["optional"] is False
    assert shape(objs["Copy"])["place"]["vocab"] and shape(objs["JobRequest"])["what"]["vocab"] == {"full", "bin", "camera"}
    vocabs = sum(1 for o in objs.values() for f in shape(o).values() if f["vocab"])
    assert vocabs >= 15, vocabs


def test_level_and_row_are_integers_wherever_they_appear(spec):
    types = field_types(spec)
    assert types["level"] == {"integer"} and types["row"] == {"integer"}


@pytest.mark.parametrize("mutate, expect", [
    (lambda t, s: (t.replace("| `GET /settings` |", "| `GET /settingz` |"), s), "endpoints"),
    (lambda t, s: (t, s["paths"].pop("/pockets") and s), "endpoints"),
    (lambda t, s: (t.replace("seated, cards_estimate, full,", "seated, cards_estimate,"), s), "object Tray"),
    (lambda t, s: (t, s["components"]["schemas"]["Job"]["properties"].pop("feed_estimate") and s), "object Job"),
    (lambda t, s: (t, s["paths"]["/jobs"]["post"]["x-errors"].remove("cover_open") or s), "POST /jobs errors"),
    (lambda t, s: (t.replace("| `cover_open` | 409 |", "| `cover_open` | 423 |"), s), "error cover_open"),
    (lambda t, s: (t, s["components"]["x-error-codes"].pop("wall_changing") and s), "error codes"),
    (lambda t, s: (t, s["components"]["schemas"]["FaultCause"]["enum"].remove("stopped") or s), "fault_causes"),
    (lambda t, s: (t.replace("`?limit=`", "`?count=`"), s), "GET /jobs query"),
    (lambda t, s: (t, s["components"]["schemas"]["Where"]["properties"].update(level={"type": "string"}) or s),
     "field level has 2 types"),
    (lambda t, s: (t.replace("| `{absent, cards, ask_which}`", "| `{absent, cards}`"), s), "detail"),
    # T-0261: vocabularies and `?` against enum and required, at any depth
    (lambda t, s: (t, s["components"]["schemas"]["Status"]["properties"]["state"]["enum"].append("paused") or s),
     "vocabulary Status.state"),
    (lambda t, s: (t.replace('"waiting_for_person" | "tray_open" | "fault",', '"waiting_for_person" | "fault",'), s),
     "vocabulary Status.state"),
    (lambda t, s: (t, s["components"]["schemas"]["Copy"]["properties"]["place"]["enum"].remove("missing") or s),
     "vocabulary Copy.place"),
    (lambda t, s: (t, s["components"]["schemas"]["JobRequest"]["properties"]["kind"]["enum"].append("sort") or s),
     "vocabulary JobRequest.kind"),
    (lambda t, s: (t, s["components"]["schemas"]["Wall"]["properties"]["column_states"]["items"]["properties"]["state"]
                   ["enum"].remove("absent") or s), "vocabulary Wall.column_states.state"),
    (lambda t, s: (t.replace("tray?: \"feed\" | \"retrieved\" | \"reject\"", "tray?"), s), "vocabulary AttentionDetail.tray"),
    (lambda t, s: (t, s["components"]["schemas"]["Job"]["required"].remove("done") or s), "required Job.done"),
    (lambda t, s: (t.replace("started_at, ended_at?, done,", "started_at, ended_at, done,"), s), "required Job.ended_at"),
    (lambda t, s: (t, s["components"]["schemas"]["Status"]["properties"]["counts"]["required"].remove("review") or s),
     "required Status.counts.review"),
])
def test_a_difference_of_each_kind_fails(icd_text, spec, mutate, expect):
    text, changed = mutate(icd_text, copy.deepcopy(spec))
    assert text != icd_text or changed != spec, "the mutation changed nothing"
    problems = differences(text, changed)
    assert any(p.startswith(expect) for p in problems), problems


def test_the_app_holds_stop_now_as_long_as_the_document_says():
    """ICD-04's `POST /stop` row is the one place that sets the hold (T-0302); the app's timer and label follow it."""
    row = next(line for line in ICD.read_text().splitlines() if line.startswith("| `POST /stop` |"))
    seconds = re.search(r"a press held for \*\*(\d+(?:\.\d+)?) s\*\*", row).group(1)
    app = (Path(__file__).parent / "web/app.js").read_text()
    button = app.split("function holdButton(")[1].split("\n  }\n")[0]
    assert re.search(r"setTimeout\(\(\) => \{ up\(\); fire\(b\); \}, (\d+)\)", button).group(1) == str(round(float(seconds) * 1000))
    assert f'"hold {seconds} s"' in button


def test_the_prompt_for_a_failed_home_is_the_same_in_the_document_the_app_and_the_wireframe(icd_text):
    """`home_failed` (T-0467): the one fault a person ends by moving the retriever by hand, so the order of the words matters.
    The manual says the same at more length and is not held here."""
    here = Path(__file__).parent
    app = re.search(r'^    home_failed: "([^"]+)"', (here / "web/app.js").read_text(), re.M).group(1)
    row = next(line for line in icd_text.splitlines() if line.startswith("| `home_failed` |"))
    assert f'"{app}"' in row
    assert app in (here / "wireframes.html").read_text()
    order = ["lid and take out", "10 cm below the rim", "until the arm stops against the bin", "back a quarter turn", "slide the post", "Put the lid back"]
    at = [app.find(words) for words in order]
    assert -1 not in at and at == sorted(at)


HERE = Path(__file__).parent


def app_words(name: str) -> dict[str, str]:
    """`const <name> = { key: "text", … }` of `app.js`; a name for a text defined before it is followed."""
    app = (HERE / "web/app.js").read_text(encoding="utf-8")
    body = re.search(rf"^  const {name} = \{{(.*?)\}};", app, re.M | re.S).group(1)
    named = dict(re.findall(r'^  const ([A-Z_]+) = "([^"]+)";', app, re.M))
    return {k: text or named[ref] for k, text, ref in re.findall(r'(?:^|[{,\s])(\w+): (?:"([^"]*)"|([A-Z_]+))(?=\s*(?:,|$))', body)}


def fault_causes(icd: str) -> dict[str, str]:
    """ICD-04 2c's table: each cause and its row."""
    rows = [line for line in section(icd, "### 2c.", "### 2d.").splitlines() if line.startswith("| `") and not line.startswith("| `cause`")]
    return {re.match(r"\| `(\w+)` \|", row).group(1): row for row in rows}


def missing_looks(icd: str) -> set[str]:
    return {c for c in fault_causes(icd) if not app_words("LOOK").get(c) or not app_words("FAULT").get(c)}


def test_every_fault_cause_says_what_happened_and_what_to_look_at(icd_text):
    """T-0463. A cause added to the document without words in the app fails; so do words the wireframes do not have."""
    assert len(fault_causes(icd_text)) >= 9 and missing_looks(icd_text) == set()
    assert set(app_words("LOOK")) == set(app_words("FAULT")) == set(fault_causes(icd_text))
    added = icd_text.replace("| `stopped` | A person", "| `lamp_failed` | The lamp | Look at it |\n| `stopped` | A person")
    assert missing_looks(added) == {"lamp_failed"}
    wireframes = (HERE / "wireframes.html").read_text(encoding="utf-8")
    assert [c for c, words in app_words("LOOK").items() if words not in wireframes] == []


@pytest.mark.parametrize("cause", ["link_lost", "shutdown"])
def test_a_silent_controller_asks_for_the_24_v_plug_first_and_the_usb_cable_last(icd_text, cause):
    """T-0300: neither end of the USB cable is in reach by hand, and pulling the 24 V plug drops a held card."""
    words = app_words("LOOK")[cause]
    assert f'"{words}"' in fault_causes(icd_text)[cause]
    order = ["24 V plug is in", "press the button", "If this comes back, pull that plug", "wait ten seconds", "put it back", "drops",
             "If it still comes back, the USB cable", "under column 2"]
    at = [words.find(w) for w in order]
    assert -1 not in at and at == sorted(at) and words.count("USB") == 1


def test_every_reason_to_calibrate_the_camera_has_the_wireframes_words(icd_text):
    """`camera.why` and `camera.changed` (ICD-04 2.1): a value added there without words in the app fails."""
    shape = re.search(r"^CameraCalibration = \{(.*?)\]\}", icd_text, re.M | re.S).group(1)
    why, changed = (set(re.findall(r'"(\w+)"', part)) for part in shape.split("changed?"))
    assert len(why) >= 4 and len(changed) >= 7
    assert set(app_words("CAMERA")) == why and set(app_words("CHANGED")) == changed
    wireframes = (HERE / "wireframes.html").read_text(encoding="utf-8")
    assert [w for w in (*app_words("CAMERA").values(), *app_words("CHANGED").values()) if w.rstrip(".") not in wireframes] == []


def test_a_dropped_card_is_looked_for_on_the_tray_and_in_its_bay():
    """T-0397: a tray that was out as the card fell (Stop now while the card was held over it) leaves it in the bay."""
    app = (HERE / "web/app.js").read_text(encoding="utf-8")
    words = re.search(r"to the \$\{tray\} tray\. ([^`]+)`", app).group(1)
    assert "on top of the cards" in words and "look in its bay" in words
    assert words in (HERE / "wireframes.html").read_text(encoding="utf-8")
