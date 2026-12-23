#!/usr/bin/env python3
"""
Shared helpers for the digest scripts. Not run on its own.

One home for the things several scripts need, so they cannot drift apart:

  * where things live (ROOT, STATE, LIBRARY and friends)
  * reading config/sources.yaml and config/config.yaml without a YAML package
    (the cloud image only guarantees the standard library and bs4)
  * the fixed names: the four section labels, the item kinds, the reviewers
  * dates: the run date, the 8 week window
  * the edition data (_state/edition.json): loading it, walking its text,
    reading and writing one line by its place ("sections[0].items[2].bullets[1]")
  * blind pairs: two lines shown as A and B so a judge cannot tell which is
    which, and the verdicts that come back
  * the common findings format every check and reviewer writes
  * the featured log and the run log
  * the gates: the rules that say an item can never go on a page (outside the
    window, already featured, older than the newest item featured from its
    source), shared by the page check and the clearing of handovers

Usage from another script in this folder:

    import digestlib as dl
    sources = dl.load_sources()
    for show in dl.shows(sources): ...
"""

import datetime
import hashlib
import json
import os
import random
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "_state")
LIBRARY = os.path.join(ROOT, "library")
EVIDENCE = os.path.join(STATE, "evidence")
ITEMS_DIR = os.path.join(EVIDENCE, "items")
TSV_DIR = os.path.join(EVIDENCE, "tsv")
REVIEW_DIR = os.path.join(STATE, "review")
EDITION = os.path.join(STATE, "edition.json")
RUN_FILE = os.path.join(STATE, "run.json")
RUN_LOG = os.path.join(STATE, "RUN_LOG.tsv")

SECTIONS = ["Recruiting Podcasts", "Recruiting Newsletters",
            "Recruiting reports, product updates, and more", "AI & Tech Picks"]
KINDS = ("podcast", "tech", "newsletter", "report", "launch", "news")
# Which kinds belong in which section (index into SECTIONS).
SECTION_KINDS = {0: ("podcast",), 1: ("newsletter",), 2: ("report", "launch", "news"),
                 3: ("tech", "news")}
PICK_LABELS = ("Listen", "Read", "Try")
REVIEWERS = ("fact-checker", "cold-reader", "standalone-reviewer", "standards-reviewer")
COLLECTIONS = ("podcasts", "tech", "newsletters", "reports", "news", "adhoc")
SEVERITIES = ("blocked", "degraded", "noted", "decision")
AI_OPENER = "And in the world of AI,"
# The top of the page: how many opening points, how many picks, and how many of
# the two together. The AI point is counted apart. Picks are optional.
MAX_POINTS = 5
MAX_PICKS = 3
MAX_TOP = 6
# An opening point may say what kind it is. The kind is never printed. On a page
# with no picks the points do the picks' job, so every point then carries one.
POINT_KINDS = ("news", "listen", "read", "try")
MAX_NEWS_POINTS = 3                  # and at most one each of listen, read and try


# ------------------------------------------------------------------ yaml ---

class ConfigError(ValueError):
    """A config file could not be read. The message names the file and line."""


def _strip_comment(line):
    """Drop a trailing comment. A '#' only starts one at the start of the line
    or after whitespace, and never inside a quoted value. A quote mark only
    opens a quoted value where a value can start (after "key: ", "- ", "[" or
    ","), so the apostrophe in `name: Lenny's Podcast  # note` is just a letter."""
    quote = None
    for i, ch in enumerate(line):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "'\"":
            before = line[:i].rstrip()
            if not before or before[-1] in ":-[,":
                quote = ch
        elif ch == "#" and (i == 0 or line[i - 1] in " \t"):
            return line[:i]
    return line


def _scalar(text):
    t = text.strip()
    if len(t) >= 2 and t[0] == t[-1] and t[0] in "'\"":
        return t[1:-1]
    if t.startswith("[") and t.endswith("]"):
        inner, parts, cur, quote = t[1:-1], [], "", None
        for ch in inner:
            if quote:
                cur += ch
                if ch == quote:
                    quote = None
            elif ch in "'\"":
                quote = ch
                cur += ch
            elif ch == ",":
                parts.append(cur)
                cur = ""
            else:
                cur += ch
        if cur.strip():
            parts.append(cur)
        return [_scalar(p) for p in parts]
    if re.fullmatch(r"-?\d+", t):
        return int(t)
    if t in ("true", "True"):
        return True
    if t in ("false", "False"):
        return False
    if t in ("null", "~"):
        return None
    return t


def _split_key(content):
    """'key: value' -> (key, value or None). None when this is not a mapping line."""
    m = re.match(r"^([^\s:#'\"\[\]{}][^:]*?):(?:\s+(.*)|\s*)$", content)
    if not m:
        return None
    return m.group(1).strip(), (m.group(2) if m.group(2) is not None else "")


def parse_yaml(text, name="config"):
    """Read the small subset of YAML the two config files use: nested mappings,
    lists of mappings or plain values, [inline, lists], quoted strings and
    comments. Anything else raises ConfigError naming the line, so a config
    edit that this reader cannot follow stops the run at the pre-flight check
    instead of being half read."""
    rows = []
    for n, raw in enumerate(text.splitlines(), 1):
        if "\t" in raw[:len(raw) - len(raw.lstrip())]:
            raise ConfigError(f"{name} line {n}: tab used for indentation")
        line = _strip_comment(raw).rstrip()
        if line.strip():
            rows.append([len(line) - len(line.lstrip(" ")), line.strip(), n])

    def node(i, indent):
        if rows[i][1].startswith("- ") or rows[i][1] == "-":
            return sequence(i, indent)
        return mapping(i, indent)

    def mapping(i, indent):
        out = {}
        while i < len(rows) and rows[i][0] == indent and not rows[i][1].startswith("- "):
            kv = _split_key(rows[i][1])
            if kv is None:
                raise ConfigError(f"{name} line {rows[i][2]}: expected 'key: value', "
                                  f"got {rows[i][1]!r}")
            key, val = kv
            if key in out:
                raise ConfigError(f"{name} line {rows[i][2]}: key {key!r} given twice")
            i += 1
            if val != "":
                out[key] = _scalar(val)
            elif i < len(rows) and rows[i][0] > indent:
                out[key], i = node(i, rows[i][0])
            elif i < len(rows) and rows[i][0] == indent and rows[i][1].startswith("- "):
                out[key], i = sequence(i, indent)      # list written level with its key
            else:
                out[key] = None
        if i < len(rows) and rows[i][0] > indent:
            raise ConfigError(f"{name} line {rows[i][2]}: unexpected indentation")
        return out, i

    def sequence(i, indent):
        out = []
        while i < len(rows) and rows[i][0] == indent and (rows[i][1].startswith("- ")
                                                         or rows[i][1] == "-"):
            body = rows[i][1][1:].strip()
            if body and _split_key(body) is not None and not body.startswith(("'", '"', "[")):
                # "- name: X" opens a mapping whose keys sit two columns in.
                rows[i] = [indent + 2, body, rows[i][2]]
                item, i = mapping(i, indent + 2)
                out.append(item)
            elif body:
                out.append(_scalar(body))
                i += 1
            else:
                i += 1
                if i < len(rows) and rows[i][0] > indent:
                    item, i = node(i, rows[i][0])
                    out.append(item)
                else:
                    out.append(None)
        return out, i

    if not rows:
        return {}
    data, i = node(0, rows[0][0])
    if i != len(rows):
        raise ConfigError(f"{name} line {rows[i][2]}: could not place this line "
                          f"({rows[i][1]!r}); check its indentation")
    return data


def _load(rel, root=None):
    path = os.path.join(root or ROOT, rel)
    try:
        text = open(path, encoding="utf-8").read()
    except OSError as e:
        raise ConfigError(f"{rel}: cannot be read ({e})")
    data = parse_yaml(text, rel)
    if not isinstance(data, dict):
        raise ConfigError(f"{rel}: expected a mapping at the top level")
    return data


def load_sources(root=None):
    return _load("config/sources.yaml", root)


def load_config(root=None):
    return _load("config/config.yaml", root)


def shows(sources):
    """Every YouTube show in config, podcasts first then tech, as
    {collection, name, urls, cutoff, destination, display, brand}."""
    out = []
    for coll in ("podcasts", "tech"):
        block = sources.get(coll) or {}
        dest = block.get("destination") or f"{coll}/transcripts"
        for s in block.get("shows") or []:
            urls = s.get("url") or []
            if isinstance(urls, str):
                urls = [urls]
            cutoff = s.get("cutoff")
            out.append({"collection": coll, "name": s.get("name"), "urls": list(urls),
                        "cutoff": str(cutoff) if cutoff not in (None, "") else None,
                        "destination": dest, "display": s.get("display"),
                        "brand": s.get("brand")})
    return out


def newsletters(sources):
    return (sources.get("newsletters") or {}).get("titles") or []


def source_names(sources):
    """{collection: [library names]} for the recurring sources in config."""
    return {"podcasts": [s["name"] for s in shows(sources) if s["collection"] == "podcasts"],
            "tech": [s["name"] for s in shows(sources) if s["collection"] == "tech"],
            "newsletters": [t.get("name") for t in newsletters(sources)]}


def norm_url(u):
    """A URL reduced to what identifies the page: no scheme, no www, no query
    string, no trailing slash, lower-case host."""
    u = u.strip() if isinstance(u, str) else ""
    u = re.sub(r"^https?://", "", u, flags=re.I)
    u = re.sub(r"^www\.", "", u, flags=re.I)
    u = u.split("#")[0].split("?")[0].rstrip("/")
    host, _, path = u.partition("/")
    return host.lower() + ("/" + path if path else "")


def featured_key(item_id):
    """The form in which a featured-log key is compared. A library path is
    compared exactly as written. A web address is compared after lower-casing
    its scheme and host and dropping one trailing slash, and nothing else: the
    query string and the fragment stay, because two releases on one page are
    told apart by their anchors."""
    if not isinstance(item_id, str):
        return ""
    t = item_id.strip()
    m = re.match(r"(?i)^(https?)://([^/?#]*)(.*)$", t)
    if not m:
        return t
    rest = m.group(3)
    if rest.endswith("/"):
        rest = rest[:-1]
    return f"{m.group(1).lower()}://{m.group(2).lower()}{rest}"


def is_must(severity):
    """Severities are written by models as well as scripts: "MUST" is a must."""
    return isinstance(severity, str) and severity.strip().lower() == "must"


def signup_pages(sources):
    """{normalised url: newsletter name} for every sign-up page in config."""
    out = {}
    for t in newsletters(sources):
        if t.get("subscribe"):
            out[norm_url(t["subscribe"])] = t.get("name", "?")
    return out


# ----------------------------------------------------------------- dates ---

def today(override=None, follow_run=True):
    """The run date. A --date argument or DIGEST_TODAY (tests) wins over the
    clock. A run that was opened yesterday, less than 18 hours ago, keeps its
    own date, so one that crosses midnight does not fail its own checks.
    preflight.py, which decides the run date, asks for the clock alone."""
    v = override or os.environ.get("DIGEST_TODAY")
    if v:
        return datetime.date.fromisoformat(v)
    now = datetime.datetime.now()
    if follow_run:
        run = read_run()
        try:
            opened = datetime.datetime.fromisoformat(run.get("opened_at", ""))
            run_date = datetime.date.fromisoformat(run.get("run_date", ""))
            if run_date == now.date() - datetime.timedelta(days=1) and \
                    datetime.timedelta(0) <= now - opened < datetime.timedelta(hours=18):
                return run_date
        except (TypeError, ValueError):
            pass
    return now.date()


def parse_date(s):
    try:
        return datetime.date.fromisoformat(str(s)[:10])
    except (ValueError, TypeError):
        return None


def monday_for(run_date):
    """The edition date: the first Monday on or after the run date. A Sunday
    run is dated the next day; a run that slipped to Monday keeps that Monday."""
    return run_date + datetime.timedelta(days=(7 - run_date.weekday()) % 7)


def ordinal_date(d):
    """21st December 2026"""
    n = d.day
    suf = "th" if 11 <= n % 100 <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suf} {d.strftime('%B %Y')}"


def window_days(root=None):
    try:
        weeks = int((load_config(root).get("digest") or {}).get("freshness_weeks") or 8)
    except (ConfigError, ValueError, TypeError):
        weeks = 8
    return weeks * 7


def read_run(root=None):
    """_state/run.json, written by preflight.py when it opens a run. {} if absent."""
    try:
        return json.load(open(os.path.join(root or ROOT, "_state", "run.json"), encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


# --------------------------------------------------------------- edition ---

def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def file_hash(path):
    try:
        return hashlib.sha256(open(path, "rb").read()).hexdigest()
    except OSError:
        return None


def iter_items(edition):
    """Yield (section index, item index, where, item) for every entry."""
    for si, sec in enumerate(edition.get("sections") or []):
        if not isinstance(sec, dict):
            continue
        for ii, item in enumerate(sec.get("items") or []):
            if isinstance(item, dict):
                yield si, ii, f"sections[{si}].items[{ii}]", item


def iter_texts(edition):
    """Yield (where, text, item id or None, role) for every piece of prose on
    the page. Roles: lead, point, ai_point, pick, who, meta, bullet."""
    op = edition.get("opening") or {}
    if isinstance(op, dict):
        if isinstance(op.get("lead"), str) and op["lead"].strip():
            yield "opening.lead", op["lead"], None, "lead"
        for i, p in enumerate(op.get("points") or []):
            if not isinstance(p, dict):
                continue
            text = " ".join(x for x in (p.get("lead"), p.get("text")) if isinstance(x, str) and x)
            if text:
                yield f"opening.points[{i}]", text, p.get("item"), "point"
        ai = op.get("ai_point")
        if isinstance(ai, dict) and isinstance(ai.get("text"), str) and ai["text"].strip():
            yield "opening.ai_point.text", ai["text"], ai.get("item"), "ai_point"
    for i, p in enumerate(edition.get("picks") or []):
        if isinstance(p, dict) and isinstance(p.get("why"), str) and p["why"].strip():
            yield f"picks[{i}].why", p["why"], p.get("item"), "pick"
    for si, ii, where, item in iter_items(edition):
        for key in ("who", "meta"):
            if isinstance(item.get(key), str) and item[key].strip():
                yield f"{where}.{key}", item[key], item.get("id"), key
        for bi, b in enumerate(item.get("bullets") or []):
            if isinstance(b, str) and b.strip():
                yield f"{where}.bullets[{bi}]", b, item.get("id"), "bullet"


def count_points(points):
    """Opening points as a count: {"count": n, "kinds": {"news": 3, "listen":
    1}}. "kinds" holds only the kinds some point carries, in the order of
    POINT_KINDS, so it is empty for a page whose points have none. Give it the
    list in opening.points: the AI point is not one of them."""
    points = [p for p in (points if isinstance(points, list) else []) if isinstance(p, dict)]
    kinds = [p.get("kind") for p in points]
    return {"count": len(points), "kinds": {k: kinds.count(k) for k in POINT_KINDS if k in kinds}}


def word_count(text):
    return len(re.findall(r"\S+", text or ""))


def straighten(text):
    """Curly quotes and apostrophes to straight ones, odd spaces to plain ones."""
    return (text or "").translate({0x2018: "'", 0x2019: "'", 0x201A: "'", 0x201B: "'",
                                   0x201C: '"', 0x201D: '"', 0x201E: '"', 0x201F: '"',
                                   0x00A0: " ", 0x2009: " ", 0x202F: " ", 0x2032: "'",
                                   0x2033: '"'})


def even(text):
    """A line with its white space evened out. "" when it is not text."""
    return " ".join(text.split()) if isinstance(text, str) else ""


# ---------------------------------------------------------------- places ---

def where_steps(where):
    """'sections[0].items[2].bullets[1]' as ['sections', 0, 'items', 2,
    'bullets', 1]. None when the text is not a place in the edition (the cold
    reader gives a title, the standalone reviewer a short id)."""
    w = where.strip() if isinstance(where, str) else ""
    if not re.fullmatch(r"[A-Za-z_]\w*(?:\[\d+\])*(?:\.[A-Za-z_]\w*(?:\[\d+\])*)*", w):
        return None
    return [int(n) if n else name for name, n in re.findall(r"([A-Za-z_]\w*)|\[(\d+)\]", w)]


def line_where(where):
    """A place as iter_texts() and scripts/changed_lines.py name the line
    there, so two ways of writing it compare equal: 'opening.points[1].text'
    and 'opening.points[1].lead' are the point 'opening.points[1]', 'picks[0]'
    is 'picks[0].why', 'opening.ai_point' is 'opening.ai_point.text'. Anything
    else comes back as it was given, ends trimmed."""
    w = where.strip() if isinstance(where, str) else ""
    w = re.sub(r"^(opening\.points\[\d+\])\.(?:lead|text)$", r"\1", w)
    w = re.sub(r"^(picks\[\d+\])$", r"\1.why", w)
    return "opening.ai_point.text" if w == "opening.ai_point" else w


def _place(edition, where):
    """(the list or object that holds the line, its key or index), or None."""
    steps = where_steps(line_where(where))
    if not steps:
        return None
    node = edition
    try:
        for step in steps[:-1]:
            node = node[step]
        node[steps[-1]]
    except (KeyError, IndexError, TypeError):
        return None
    return node, steps[-1]


def value_at(edition, where):
    """What the edition holds at a place: a line of text, or for an opening
    point the object with its lead, text and item. None when nothing is there."""
    got = _place(edition, where)
    return got[0][got[1]] if got else None


def line_at(edition, where):
    """The words a reader sees at a place, or None when no line is there. For
    an opening point that is its bold lead and its text together, as on the
    page, whichever of the three forms names it."""
    v = value_at(edition, where)
    if isinstance(v, dict):
        v = " ".join(x for x in (v.get("lead"), v.get("text")) if isinstance(x, str) and x)
    return v if isinstance(v, str) and v.strip() else None


def set_line(edition, where, text=None, parts=None):
    """Write a line at a place that already holds one. An opening point is two
    fields, so it takes parts={"lead": ..., "text": ...} instead of text.
    Returns True when the line was written, False when the place is not there
    or was given the wrong kind of value. Nothing else in the edition moves."""
    got = _place(edition, where)
    if not got:
        return False
    node, key = got
    if isinstance(node[key], dict):
        if not (isinstance(parts, dict) and all(isinstance(parts.get(k), str) and parts[k].strip()
                                                for k in ("lead", "text"))):
            return False
        node[key]["lead"], node[key]["text"] = parts["lead"], parts["text"]
        return True
    if not (isinstance(node[key], str) and isinstance(text, str) and text.strip()):
        return False
    node[key] = text
    return True


# ----------------------------------------------------------- blind pairs ---

def blind_pairs(pairs, seed):
    """Hide which line of each pair is which. `pairs` is a list of (first,
    second). Returns [(pair id, the letter the first line sits under, {"A":
    line, "B": line})]. Half the first lines go under A and half under B, in an
    order fixed by the seed, so a rerun gives the same answer and "A is usually
    the first" teaches a judge nothing."""
    rng = random.Random(str(seed))
    sides = ["A", "B"] * (len(pairs) // 2) + ([rng.choice("AB")] if len(pairs) % 2 else [])
    rng.shuffle(sides)
    width = max(2, len(str(len(pairs))))
    return [(f"P{i:0{width}d}", side,
             {"A": even(first if side == "A" else second), "B": even(second if side == "A" else first)})
            for i, (side, (first, second)) in enumerate(zip(sides, pairs), 1)]


def pairs_text(blind):
    """The judge's whole input: for each pair its id in brackets, then the two
    lines as "A: ..." and "B: ...", then a blank line. Nothing else."""
    return "".join(f"[{pid}]\nA: {lines['A']}\nB: {lines['B']}\n\n" for pid, _, lines in blind)


def pair_number(raw):
    """'P01', '[p1]' or 1 as the number 1. None when it is not a pair id."""
    m = re.fullmatch(r"\[?\s*P?\s*(\d+)\s*\]?", str(raw).strip(), re.I)
    return int(m.group(1)) if m else None


def read_verdicts(data):
    """A judge's file, {"round": N, "verdicts": [{"pair": "P01", "clearer":
    "A|B|same", "why": "..."}]}, as ({pair number: (verdict, why)}, [what could
    not be used]). A verdict is "A", "B" or "same", read whatever its capitals,
    brackets or white space. One that says anything else is kept as None, so the
    caller can report it. Raises ValueError when there is no verdicts list."""
    rows = data.get("verdicts") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        raise ValueError('it must be an object with a "verdicts" list')
    same = ("same", "neither", "equal", "tie", "both", "either", "no difference")
    out, odd = {}, []
    for n, row in enumerate(rows, 1):
        number = pair_number(row.get("pair")) if isinstance(row, dict) else None
        if number is None:
            odd.append(f"verdict {n} names no pair")
            continue
        if number in out:
            odd.append(f"P{number:02d} has two verdicts; the first is used")
            continue
        said = re.sub(r"[^a-z ]", "", str(row.get("clearer", "")).lower()).strip()
        m = re.fullmatch(r"(?:line |side |option )?([ab])", said)
        verdict = m.group(1).upper() if m else "same" if said in same else None
        out[number] = (verdict, even(row.get("why")) if isinstance(row.get("why"), str) else "")
    return out, odd


# -------------------------------------------------------------- findings ---

def finding(fid, where, line, code, severity, problem, evidence="", fix=""):
    return {"id": fid, "where": where, "line": line, "code": code, "severity": severity,
            "problem": problem, "evidence": evidence, "fix": fix}


def write_findings(path, reviewer, findings, edition_path=None, edition=None, rnd=1, extra=None):
    """Write a findings file in the common format (docs/REVIEW.md). Besides the
    agreed keys it records which edition was checked, by content hash, so
    run_check.py can tell a check of last week's page from a check of this one."""
    musts = [f for f in findings if is_must(f.get("severity"))]
    out = {"reviewer": reviewer, "round": rnd, "pass": not musts, "findings": findings,
           "checked_at": datetime.datetime.now().isoformat(timespec="seconds"),
           "edition": {"version": (edition or {}).get("version"),
                       "run_date": (edition or {}).get("run_date"),
                       "sha256": file_hash(edition_path) if edition_path else None}}
    if extra:
        out.update(extra)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return out


def print_findings(title, findings):
    musts = [f for f in findings if is_must(f.get("severity"))]
    shoulds = [f for f in findings if not is_must(f.get("severity"))]
    if not findings:
        print(f"{title}: clean.")
        return
    print(f"{title}: {len(musts)} must fix, {len(shoulds)} to consider.\n")
    for f in musts + shoulds:
        print(f"  [{f['severity']}] {f['code']} {f['id']}  {f['where']}")
        print(f"    {f['problem']}")
        if f.get("line"):
            print(f"    line: {f['line'][:160]}")
        if f.get("evidence"):
            print(f"    evidence: {f['evidence'][:200]}")
        if f.get("fix"):
            print(f"    fix: {f['fix'][:200]}")
        print()


# ------------------------------------------------------------------ logs ---

def read_featured_log(root=None):
    """Rows of digest/featured-log.tsv as {date, source, item_id, title}."""
    rows = []
    path = os.path.join(root or ROOT, "digest", "featured-log.tsv")
    try:
        lines = open(path, encoding="utf-8").read().splitlines()
    except OSError:
        return rows
    for line in lines:
        if not line.strip() or line.startswith("#"):
            continue
        p = line.split("\t")
        if len(p) < 3 or not parse_date(p[0]):
            continue
        rows.append({"date": p[0], "source": p[1], "item_id": p[2],
                     "title": p[3] if len(p) > 3 else ""})
    return rows


# ----------------------------------------------------------------- gates ---
# One home for the rules that say an item can never go on a page, so the check
# of the page (scripts/page_check.py, codes M5 and M6) and the clearing of
# handovers (scripts/collect_evidence.py) cannot disagree.

def featured_gates(rows):
    """What a list of featured-log rows rules out, in the form item_gates()
    reads: ({featured key: the first row that has it}, {source folder: (the
    date in the name of the newest library item featured from it, that row)}).
    The caller chooses the rows. page_check.py gives every row but the
    edition's own. collect_evidence.py gives only the rows of settled
    editions, so an edition still waiting for review costs nothing its
    handover."""
    featured, newest = {}, {}
    for r in rows:
        featured.setdefault(featured_key(r["item_id"]), r)
        m = re.match(r"([^/]+)/(\d{4}-\d{2}-\d{2})-", r["item_id"])
        if m and not re.match(r"https?:", r["item_id"]):
            if m.group(2) > newest.get(m.group(1), ("", None))[0]:
                newest[m.group(1)] = (m.group(2), r)
    return featured, newest


def item_gates(item_id, date, url, run_date, days, gates):
    """Every gate an item fails, in the order the page check reports them.
    `gates` is what featured_gates() returned. Each is a dict with "gate":

      future    dated after the run date
      window    dated before the window opened ("start" is the day it opened)
      featured  its id, or its link, is already in the featured log ("row").
                Keys are matched exactly (featured_key). Nothing is looked for
                after this one
      older     a library item older than the newest one featured from the
                same source ("source", "newest" its date, "row")

    An empty list means nothing here stops the item running."""
    featured, newest = gates
    out = []
    d = parse_date(date)
    if d and d > run_date:
        out.append({"gate": "future"})
    elif d and d < run_date - datetime.timedelta(days=days):
        out.append({"gate": "window", "start": run_date - datetime.timedelta(days=days)})
    if not isinstance(item_id, str):
        return out
    hit = featured.get(featured_key(item_id)) or \
        (featured.get(featured_key(url)) if isinstance(url, str) and url else None)
    if hit:
        out.append({"gate": "featured", "row": hit})
        return out
    m = re.match(r"([^/]+)/", item_id)
    if m and not re.match(r"https?:", item_id) and d and m.group(1) in newest:
        last_date, row = newest[m.group(1)]
        if d.isoformat() < last_date:
            out.append({"gate": "older", "source": m.group(1), "newest": last_date, "row": row})
    return out


def gate_why(gate):
    """A failed gate in a few words, as the run report gives it. None for
    "future": a wrong date can be mended, so it is not a reason an item can
    never run."""
    return {"featured": "already featured", "window": "outside the window",
            "older": f"older than the newest item featured from {gate.get('source')}"}.get(gate.get("gate"))


def log_row(source, what, severity="decision", phase="-", resolved=None, date=None, root=None):
    """Append one row to _state/RUN_LOG.tsv. Columns: date, phase, source, what
    happened, severity, resolved. A row already there for the same date, source
    and text is not written twice, so a script that is run again the same day
    does not double the log. Returns the row, or None if it was already there."""
    severity = str(severity).strip().lower()
    if severity not in SEVERITIES:
        raise ValueError(f"severity must be one of {', '.join(SEVERITIES)}")
    if resolved is None:
        resolved = "yes" if severity in ("decision", "noted") else "no"
    clean = lambda s: re.sub(r"\s+", " ", str(s)).strip()
    day = date or today().isoformat()
    row = "\t".join([day, clean(phase) or "-", clean(source) or "-",
                     clean(what), severity, clean(resolved)])
    path = os.path.join(root or ROOT, "_state", "RUN_LOG.tsv")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    existing = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    for line in existing.splitlines():
        p = line.split("\t")
        if len(p) >= 4 and p[0] == day and p[2] == (clean(source) or "-") and p[3] == clean(what):
            return None
    with open(path, "a", encoding="utf-8") as f:
        f.write(("\n" if existing and not existing.endswith("\n") else "") + row + "\n")
    return row


def read_run_log(root=None, date=None):
    """Rows of the run log as dicts, optionally only those for one date."""
    out = []
    try:
        lines = open(os.path.join(root or ROOT, "_state", "RUN_LOG.tsv"),
                     encoding="utf-8").read().splitlines()
    except OSError:
        return out
    for line in lines:
        if not line.strip() or line.startswith("#"):
            continue
        p = line.split("\t")
        if len(p) < 4:
            continue
        row = {"date": p[0], "phase": p[1], "source": p[2], "what": p[3],
               "severity": p[4] if len(p) > 4 else "", "resolved": p[5] if len(p) > 5 else ""}
        if date is None or row["date"] == date:
            out.append(row)
    return out
