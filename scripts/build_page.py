#!/usr/bin/env python3
"""
Build the digest page from the edition data.

    python3 scripts/build_page.py _state/edition.json [--text] [--check] [--out-dir DIR]

Checks the edition data first. Any problem is printed and the script exits 1
without writing anything (exit 2 if the file cannot be read at all, as the
check scripts do). Otherwise it fills digest/template.html and writes:

    digest/builds/<monday>.html   Jamie's copy: Gmail permalinks where an item has a private_url
    _state/public.html            the copy for the site: public links only

    _state/page.txt               the words of the page in reading order, nothing else

and prints the paths. It also removes any earlier build from digest/builds/,
which holds the current edition only. The edition date (the Monday after the
run), the page title, display names, brand credits, the "· report" style
markers, item dates, section counts and section order all come from the data
and config/sources.yaml, so none of them is ever typed.

    --text       the review step: write ONLY _state/page.txt (the cold reader's
                 input) and touch nothing else, so it is safe before the
                 edition has passed review
    --check      check the data only, write nothing
    --out-dir    write all outputs into DIR instead (tests), leave the repo alone

The top of the page holds up to five opening points and up to three picks, six
of the two together at most. Picks are optional: an edition with none builds
with no "Standout content" heading. The AI point is counted apart. An opening
point may carry a "kind" (news, listen, read or try). It is accepted and never
printed: the page is the same with or without it. scripts/page_check.py checks it.

The fixed names (section labels, pick labels, kinds), those three limits, the
config readers and the date rules come from scripts/digestlib.py, the one home
the other scripts share. Other scripts import from here: load_edition, check, build_view,
source_names, record_event, pick_title.
"""

import argparse
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import digestlib as dl

ROOT = dl.ROOT

SECTION_LABELS = list(dl.SECTIONS)
PICK_LABELS = list(dl.PICK_LABELS)
AI_OPENER = dl.AI_OPENER
# The wording printed on the page that is not in the template.
OPENING_LABEL = "This week in the world of recruiting"
TOPICS_LABEL = "What's being talked about this week"
# The word printed after a source's name in a topic, unless the name already says it.
FORMATS = {"podcast": "podcast", "tech": "podcast", "newsletter": "newsletter", "report": "report",
           "launch": "launch", "news": "news", "event": "event", "essay": "essay"}
PICKS_HEADING = "Standout content from this week"
JAMIE_LABEL = "Jamie says"

# The spec's six kinds, plus the two older section three types the page still knows.
KINDS = list(dl.KINDS) + [k for k in ("event", "essay") if k not in dl.KINDS]
MARKER_KINDS = ["report", "launch", "news", "event", "essay"]   # printed as "Source · kind"
BRAND_KINDS = ["podcast", "tech"]                               # shows carry a brand credit
# Where each kind normally sits. A mismatch is reported, not refused.
SECTION_KINDS = {SECTION_LABELS[i]: list(k) for i, k in dl.SECTION_KINDS.items()}
SECTION_KINDS[SECTION_LABELS[2]] += ["event", "essay"]
# The top of the page: opening points, picks, and the two together (picks are optional).
MAX_POINTS, MAX_PICKS, MAX_TOP = dl.MAX_POINTS, dl.MAX_PICKS, dl.MAX_TOP
MAX_BULLETS = 3
SLOTS = ["TITLE_DATE", "VERSION", "EDITION_DATE", "OPENING", "JAMIE_SAYS", "PICKS", "SECTIONS"]
TRACKING = re.compile(r"[?&](utm_[a-z]+|mc_cid|mc_eid|fbclid|gclid|igshid|_hsenc|_hsmi|mkt_tok)=", re.I)
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


# ---- dates and names ----------------------------------------------------------
def short_date(d):
    """21 Dec 2026"""
    return f"{d.day:02d} {MONTHS[d.month - 1][:3]} {d.year}"


def item_date(s):
    """'2026-12-18' to '18 Dec 2026'; '2026-12' (month only) to 'Dec 2026'; else None."""
    if isinstance(s, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", s.strip()) and dl.parse_date(s):
        return short_date(dl.parse_date(s))
    m = re.fullmatch(r"(\d{4})-(\d{2})", str(s or "").strip())
    if m and 1 <= int(m.group(2)) <= 12:
        return f"{MONTHS[int(m.group(2)) - 1][:3]} {m.group(1)}"
    return None


def source_names(sources):
    """config/sources.yaml as {library name: {"display", "brand"}}: every entry
    with a name, whichever list it sits in (shows, titles, vendors)."""
    out = {}
    for block in sources.values():
        if not isinstance(block, dict):
            continue
        for entries in block.values():
            if not isinstance(entries, list):
                continue
            for e in entries:
                if isinstance(e, dict) and e.get("name"):
                    name = str(e["name"])
                    out.setdefault(name, {"display": str(e.get("display") or name),
                                          "brand": str(e.get("brand") or "")})
    return out


def record_event(root, kind, **fields):
    """Record what a script did in the run-events.jsonl of the repo it worked
    on. For the real repo that goes through runlog.py; for a copy elsewhere
    (tests, --root) the same line goes to that copy, never to the real record."""
    try:
        if os.path.realpath(root) == os.path.realpath(ROOT):
            import runlog
            runlog.record(kind, **fields)
            return
        import datetime
        row = {"at": datetime.datetime.now().isoformat(timespec="seconds"), "kind": kind}
        row.update(fields)
        os.makedirs(os.path.join(root, "_state"), exist_ok=True)
        with open(os.path.join(root, "_state", "run-events.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
    except Exception:
        pass          # recording must never break the run


# ---- reading and checking the edition data -----------------------------------
class EditionUnreadable(Exception):
    """The edition file is missing or is not one JSON object (exit 2, as the checks do)."""


def load_edition(path):
    try:
        with open(path, encoding="utf-8") as f:
            ed = json.load(f)
    except OSError as e:
        raise EditionUnreadable(f"cannot read {path}: {e}")
    except json.JSONDecodeError as e:
        raise EditionUnreadable(f"{path} is not valid JSON: {e}")
    if not isinstance(ed, dict):
        raise EditionUnreadable(f"{path} must hold one JSON object")
    return ed


def is_gmail(url):
    return isinstance(url, str) and "mail.google.com" in url.lower()


def clean(s):
    """One line of text: runs of white space closed up, ends trimmed."""
    return " ".join(str(s).split()) if isinstance(s, str) else s


def _text(v, where, errors, required=True):
    """A text field. Returns the cleaned string, or None when absent."""
    if v is None or (isinstance(v, str) and not v.strip()):
        if required:
            errors.append(f"{where}: missing")
        return None
    if not isinstance(v, str):
        errors.append(f"{where}: must be text, found {type(v).__name__}")
        return None
    if "{{" in v or "}}" in v:
        errors.append(f"{where}: an unfilled placeholder ('{{{{' or '}}}}') is in the text")
    return clean(v)


def check(ed, sources=None):
    """Check the edition data against the format. Returns (errors, warnings)."""
    errors, warnings = [], []
    if sources is None:
        sources = source_names(dl.load_sources())
    displays = {v["display"]: k for k, v in sources.items() if v["display"] != k}

    known = {"version", "run_date", "opening", "jamie_says", "picks", "sections", "dropped"}
    for k in ed:
        if k not in known:
            warnings.append(f"'{k}' is not a field of the edition format and is ignored")

    v = ed.get("version")
    if not isinstance(v, int) or isinstance(v, bool) or v < 1:
        errors.append(f"version: must be a whole number, 1 or more, found {v!r}")
    rd = ed.get("run_date")
    if not (isinstance(rd, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", rd) and dl.parse_date(rd)):
        errors.append(f"run_date: must be YYYY-MM-DD, found {ed.get('run_date')!r}")

    # sections and items
    secs = ed.get("sections")
    ids = {}
    if not isinstance(secs, list) or not secs:
        errors.append("sections: must be a list with at least one section")
        secs = []
    seen_labels = set()
    for si, sec in enumerate(secs):
        w = f"sections[{si}]"
        if not isinstance(sec, dict):
            errors.append(f"{w}: must be an object with a label and items")
            continue
        label = sec.get("label")
        if label not in SECTION_LABELS:
            errors.append(f"{w}.label: unknown section label {label!r}. The four are: "
                          + " | ".join(SECTION_LABELS))
        elif label in seen_labels:
            errors.append(f"{w}.label: section {label!r} appears twice")
        seen_labels.add(label)
        items = sec.get("items")
        if not isinstance(items, list):
            errors.append(f"{w}.items: must be a list (an empty list drops the section)")
            continue
        for ii, it in enumerate(items):
            wi = f"{w}.items[{ii}]"
            if not isinstance(it, dict):
                errors.append(f"{wi}: must be an object")
                continue
            iid = _text(it.get("id"), f"{wi}.id", errors)
            if iid:
                if iid in ids:
                    errors.append(f"{wi}.id: {iid!r} is already on the page at {ids[iid]}")
                ids.setdefault(iid, wi)
            kind = it.get("kind")
            if kind not in KINDS:
                errors.append(f"{wi}.kind: unknown kind {kind!r}. Use one of: " + ", ".join(KINDS))
            elif label in SECTION_KINDS and kind not in SECTION_KINDS[label]:
                warnings.append(f"{wi}: kind '{kind}' is unusual in section '{label}'")
            source = _text(it.get("source"), f"{wi}.source", errors)
            if source:
                if source in displays:
                    errors.append(f"{wi}.source: {source!r} is the name shown on the page. Write the "
                                  f"library name {displays[source]!r}; the page name is added by the build")
                elif kind in ("podcast", "tech", "newsletter") and source not in sources:
                    warnings.append(f"{wi}.source: {source!r} is not in config/sources.yaml, so it gets "
                                    "no display name or brand credit")
                if iid and not re.match(r"https?://", iid) and not iid.startswith(source + "/"):
                    warnings.append(f"{wi}.id: library ids normally start with the source folder "
                                    f"('{source}/')")
            _text(it.get("title"), f"{wi}.title", errors)
            if not item_date(it.get("date")):
                errors.append(f"{wi}.date: must be YYYY-MM-DD (or YYYY-MM when only the month is "
                              f"known), found {it.get('date')!r}")
            url = it.get("url")
            if not isinstance(url, str) or not re.match(r"https?://\S+$", url.strip()):
                errors.append(f"{wi}.url: missing or not a web address, found {url!r}")
            elif is_gmail(url):
                errors.append(f"{wi}.url: a Gmail link only works for Jamie. Put the public link in "
                              "url and the Gmail permalink in private_url")
            elif TRACKING.search(url):
                errors.append(f"{wi}.url: carries a tracking parameter "
                              f"({TRACKING.search(url).group(1)}). Use the clean address")
            pu = it.get("private_url")
            if pu is not None and not (isinstance(pu, str)
                                       and pu.lower().startswith("https://mail.google.com/")):
                errors.append(f"{wi}.private_url: must be null or a Gmail permalink "
                              f"(https://mail.google.com/...), found {pu!r}")
            _text(it.get("who"), f"{wi}.who", errors, required=False)
            _text(it.get("meta"), f"{wi}.meta", errors, required=False)
            bullets = it.get("bullets")
            if not isinstance(bullets, list) or not bullets:
                errors.append(f"{wi}.bullets: needs one to {MAX_BULLETS} bullets")
            else:
                if len(bullets) > MAX_BULLETS:
                    errors.append(f"{wi}.bullets: {len(bullets)} bullets, the most is {MAX_BULLETS}")
                for bi, b in enumerate(bullets):
                    _text(b, f"{wi}.bullets[{bi}]", errors)
    if secs and not ids and not errors:
        errors.append("sections: there are no items, so there is no page to build")

    def on_page(ref, where):
        if not isinstance(ref, str) or not ref.strip():
            errors.append(f"{where}: missing. It must be the id of an item on the page")
        elif ref not in ids:
            errors.append(f"{where}: {ref!r} is not the id of an item on the page")

    # opening
    op = ed.get("opening")
    if op is not None and not isinstance(op, dict):
        errors.append("opening: must be an object or null")
    elif op:
        _text(op.get("lead"), "opening.lead", errors, required=False)
        pts = op.get("points") or []
        if not isinstance(pts, list):
            errors.append("opening.points: must be a list")
            pts = []
        if len(pts) > MAX_POINTS:
            errors.append(f"opening.points: {len(pts)} points, the most is {MAX_POINTS} "
                          "(the AI point goes in opening.ai_point)")
        for pi, p in enumerate(pts):
            w = f"opening.points[{pi}]"
            if not isinstance(p, dict):
                errors.append(f"{w}: must be an object with lead, text and item")
                continue
            _text(p.get("lead"), f"{w}.lead", errors)
            _text(p.get("text"), f"{w}.text", errors)
            if "items" in p:                         # a topic, from dl.TOPICS_FROM on
                if not isinstance(p["items"], list) or not p["items"]:
                    errors.append(f"{w}.items: must be a list of item ids")
                else:
                    for x in p["items"]:
                        on_page(x, f"{w}.items")
            else:
                on_page(p.get("item"), f"{w}.item")
        ai = op.get("ai_point")
        if ai is not None:
            if not isinstance(ai, dict):
                errors.append("opening.ai_point: must be an object with text and item, or null")
            else:
                t = _text(ai.get("text"), "opening.ai_point.text", errors)
                if t and not t.startswith(AI_OPENER):
                    errors.append(f"opening.ai_point.text: must open with '{AI_OPENER}'")
                elif t and not t[len(AI_OPENER):].strip():
                    errors.append("opening.ai_point.text: nothing follows the opening words")
                if ai.get("item") is not None:       # null: the point prints with no link
                    on_page(ai.get("item"), "opening.ai_point.item")

    js = ed.get("jamie_says")
    if js is not None and not (isinstance(js, str) and js.strip()):
        errors.append("jamie_says: must be null, or Jamie's own words as text")
    elif isinstance(js, str) and ("{{" in js or "}}" in js):
        errors.append("jamie_says: an unfilled placeholder is in the text")

    # picks
    picks = ed.get("picks") or []
    if not isinstance(picks, list):
        errors.append("picks: must be a list")
        picks = []
    if len(picks) > MAX_PICKS:
        errors.append(f"picks: {len(picks)} picks, the most is {MAX_PICKS}")
    n_points = len(op.get("points") or []) if isinstance(op, dict) and isinstance(op.get("points") or [], list) else 0
    if n_points <= MAX_POINTS and len(picks) <= MAX_PICKS and n_points + len(picks) > MAX_TOP:
        errors.append(f"picks: {n_points} opening points and {len(picks)} picks, the most is {MAX_TOP} "
                      "together. Cut a point or a pick (picks are optional)")
    seen, picked = set(), {}
    for pi, p in enumerate(picks):
        w = f"picks[{pi}]"
        if not isinstance(p, dict):
            errors.append(f"{w}: must be an object with label, item and why")
            continue
        lab = p.get("label")
        if lab not in PICK_LABELS:
            errors.append(f"{w}.label: unknown pick label {lab!r}. Use one of: " + ", ".join(PICK_LABELS))
        elif lab in seen:
            errors.append(f"{w}.label: there are two '{lab}' picks")
        seen.add(lab)
        on_page(p.get("item"), f"{w}.item")
        if p.get("item") in picked:
            errors.append(f"{w}.item: the same item is already the '{picked[p['item']]}' pick")
        picked.setdefault(p.get("item"), lab)
        _text(p.get("why"), f"{w}.why", errors)

    dr = ed.get("dropped")
    if dr is not None and not isinstance(dr, list):
        errors.append("dropped: must be a list (it is kept for the record and never printed)")
    return errors, warnings


# ---- the page as plain data, with everything derived filled in ---------------
def build_view(ed, sources=None):
    """Turn checked edition data into what the page shows. Call check() first."""
    if sources is None:
        sources = source_names(dl.load_sources())
    run = dl.parse_date(ed["run_date"])
    monday = dl.monday_for(run)
    items = {}
    sections = []
    for label in SECTION_LABELS:                      # fixed order, whatever the data's order
        for sec in ed["sections"]:
            if sec["label"] != label or not sec["items"]:
                continue                              # an empty section is dropped
            out = []
            for it in sec["items"]:
                src = clean(it["source"])
                conf = sources.get(src, {})
                kind = it["kind"]
                view = {
                    "id": clean(it["id"]), "kind": kind, "source": src,
                    "display": conf.get("display", src),
                    "brand": conf.get("brand", "") if kind in BRAND_KINDS else "",
                    "marker": kind if kind in MARKER_KINDS else "",
                    "date": item_date(it["date"]),
                    "title": clean(it["title"]),
                    "url": it["url"].strip(),
                    "private_url": (it.get("private_url") or "").strip() or None,
                    "who": clean(it.get("who")) or None,
                    "meta": clean(it.get("meta")) or None,
                    "bullets": [clean(b) for b in it["bullets"]],
                }
                view["source_line"] = (view["display"]
                                       + (" " + view["brand"] if view["brand"] else "")
                                       + (" · " + view["marker"] if view["marker"] else ""))
                items[view["id"]] = view
                out.append(view)
            sections.append({"label": label, "items": out})

    op = ed.get("opening") or {}
    # "kind" is carried for the record (scripts/record_edition.py) and never printed.
    points = [{"lead": clean(p["lead"]), "text": clean(p["text"]),
               "item": None if "items" in p else items[p["item"]],
               "items": [items[x] for x in p.get("items") or []],
               "kind": p.get("kind") if p.get("kind") in dl.POINT_KINDS else None}
              for p in (op.get("points") or [])]
    ai = op.get("ai_point")
    if ai:
        points.append({"lead": AI_OPENER, "text": clean(ai["text"])[len(AI_OPENER):].strip(),
                       "item": items[ai["item"]] if ai.get("item") else None, "ai": True})
    picks = sorted(ed.get("picks") or [], key=lambda p: PICK_LABELS.index(p["label"]))
    js = ed.get("jamie_says")
    return {
        "version": ed["version"], "run_date": run, "monday": monday,
        "edition_date": dl.ordinal_date(monday), "title_date": short_date(monday),
        "edition_line": f"Version {ed['version']} ({dl.ordinal_date(monday)})",
        "lead": clean(op.get("lead")) or None,
        "points": points,
        # Jamie's words are printed as he wrote them: a blank line starts a new paragraph.
        "jamie_says": [clean(p) for p in re.split(r"\n\s*\n", js) if p.strip()] if js else [],
        "picks": [{"label": p["label"], "item": items[p["item"]], "why": clean(p["why"])}
                  for p in picks],
        "sections": sections,
        "items": items,
    }


# ---- HTML --------------------------------------------------------------------
def esc(s):
    """Text for the page: & < > made safe, quotation marks left as written."""
    return html.escape(s or "", quote=False)


def attr(s):
    return html.escape(s or "", quote=True)


def _link(view, private):
    return attr(view["private_url"] if private and view["private_url"] else view["url"])


def _a(view, private, inner, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<a{c} href="{_link(view, private)}" target="_blank" rel="noopener">{inner}</a>'


def opening_label(v):
    return TOPICS_LABEL if any(p.get("items") for p in v["points"]) else OPENING_LABEL


def source_note(item):
    """" (podcast)" after a source's name in a topic, or nothing when the name says it."""
    word = FORMATS.get(item["kind"], "")
    return f" ({word})" if word and word not in item["display"].lower() else ""


def html_opening(v, private):
    if not v["lead"] and not v["points"]:
        return ""
    L = [f'    <p class="brief-label">{esc(opening_label(v))}</p>']
    if v["lead"]:
        solo = "" if v["points"] else " solo"
        L.append(f'    <p class="brief-lead{solo}">{esc(v["lead"])}</p>')
    if v["points"]:
        L.append('    <div class="brief-pts" role="list">')
        for p in v["points"]:
            cls = "brief-pt brief-ai" if p.get("ai") else "brief-pt"
            inner = f'<strong>{esc(p["lead"])}</strong> {esc(p["text"])}'
            if p["item"]:
                inner = _a(p["item"], private, inner)
            if p.get("items"):
                inner += ' <span class="brief-src">' + ", ".join(
                    _a(i, private, esc(i["display"])) + esc(source_note(i)) for i in p["items"]) + '</span>'
            L.append(f'      <p class="{cls}" role="listitem">{inner}</p>')
        L.append('    </div>')
    return "\n".join(L) + "\n"


def html_jamie(v):
    if not v["jamie_says"]:
        return ""
    L = ['    <div class="jamie">', f'      <p class="jamie-label">{esc(JAMIE_LABEL)}</p>']
    L += [f'      <p class="jamie-text">{esc(p)}</p>' for p in v["jamie_says"]]
    L.append('    </div>')
    return "\n".join(L) + "\n"


def pick_title(item):
    return f'{item["display"]}, {item["title"]}'


def html_picks(v, private):
    if not v["picks"]:
        return ""
    L = [f'    <h2 class="sh">{esc(PICKS_HEADING)}</h2>', '    <ul class="picks">']
    for p in v["picks"]:
        L.append(f'      <li><span class="pick">{esc(p["label"])}</span><span class="body">'
                 f'{_a(p["item"], private, esc(pick_title(p["item"])))}'
                 f'<span class="why">{esc(p["why"])}</span></span></li>')
    L.append('    </ul>')
    return "\n".join(L) + "\n"


def html_item(it, private, last):
    src = esc(it["display"])
    if it["brand"]:
        src += f' <span class="brand">{esc(it["brand"])}</span>'
    if it["marker"]:
        src += f' · {esc(it["marker"])}'
    L = [f'    <article class="item{" last" if last else ""}">',
         f'      <div class="chead"><span class="src">{src}</span>'
         f'<span class="cdate">{esc(it["date"])}</span></div>',
         f'      {_a(it, private, esc(it["title"]), "ttl")}']
    if it["who"]:
        L.append(f'      <div class="guest">{esc(it["who"])}</div>')
    if it["meta"]:
        L.append(f'      <div class="meta">{esc(it["meta"])}</div>')
    L.append('      <ul class="pts">' + "".join(f"<li>{esc(b)}</li>" for b in it["bullets"]) + "</ul>")
    L.append('    </article>')
    return "\n".join(L)


def html_sections(v, private):
    out = []
    for sec in v["sections"]:
        n = len(sec["items"])
        L = ['  <section>', '    <details open>',
             f'    <summary class="sec"><span class="lbl">{esc(sec["label"])}</span>'
             f'<span class="cnt">{n}</span><span class="chev" aria-hidden="true">›</span></summary>',
             '    <div class="sbody">']
        L += [html_item(it, private, i == n - 1) for i, it in enumerate(sec["items"])]
        L += ['  </div>', '    </details>', '  </section>']
        out.append("\n".join(L))
    return "\n\n".join(out) + "\n"


def read_template(root=ROOT):
    path = os.path.join(root, "digest", "template.html")
    try:
        t = open(path, encoding="utf-8").read()
    except OSError as e:
        raise SystemExit(f"build_page: cannot read the template: {e}")
    bad = [s for s in SLOTS if t.count("{{%s}}" % s) != 1]
    stray = sorted(set(re.findall(r"\{\{(.*?)\}\}", t)) - set(SLOTS))
    if bad or stray:
        raise SystemExit("build_page: digest/template.html is not the template this script fills"
                         + (f" (slot missing or repeated: {', '.join(bad)})" if bad else "")
                         + (f" (unknown slot: {', '.join(stray)})" if stray else "")
                         + ". Restore it from digest/template.backup.html.")
    return t


def render_html(v, template, private):
    blocks = {
        "TITLE_DATE": esc(v["title_date"]), "VERSION": str(v["version"]),
        "EDITION_DATE": esc(v["edition_date"]),
        "OPENING": html_opening(v, private), "JAMIE_SAYS": html_jamie(v),
        "PICKS": html_picks(v, private), "SECTIONS": html_sections(v, private),
    }
    # Block slots sit alone on a line: the whole line is replaced, so an empty
    # block leaves no gap. One pass, so text from the data is never re-read as a slot.
    out = re.sub(r"(?m)^[ \t]*\{\{(OPENING|JAMIE_SAYS|PICKS|SECTIONS)\}\}[ \t]*\n",
                 lambda m: blocks[m.group(1)], template)
    return re.sub(r"\{\{(TITLE_DATE|VERSION|EDITION_DATE)\}\}", lambda m: blocks[m.group(1)], out)


# ---- the words only ----------------------------------------------------------
def render_text(v):
    L = ["TheRecLab Weekly Digest", v["edition_line"], ""]
    if v["lead"] or v["points"]:
        L += [opening_label(v).upper(), ""]
        if v["lead"]:
            L += [v["lead"], ""]
        L += [f'* {p["lead"]} {p["text"]}' + (" [" + ", ".join(i["display"] + source_note(i) for i in p["items"]) + "]"
                                              if p.get("items") else "") for p in v["points"]]
        L.append("")
    if v["jamie_says"]:
        L += [JAMIE_LABEL.upper(), ""] + v["jamie_says"] + [""]
    if v["picks"]:
        L += [PICKS_HEADING.upper(), ""]
        for p in v["picks"]:
            L += [f'{p["label"]}: {pick_title(p["item"])}', p["why"], ""]
    for sec in v["sections"]:
        L += [f'{sec["label"].upper()} ({len(sec["items"])})', ""]
        for it in sec["items"]:
            L.append(f'{it["source_line"]} · {it["date"]}')
            L.append(it["title"])
            if it["who"]:
                L.append(it["who"])
            if it["meta"]:
                L.append(it["meta"])
            L += [f"* {b}" for b in it["bullets"]]
            L.append("")
    return "\n".join(L).rstrip("\n") + "\n"


# ---- command line --------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the digest page from the edition data.")
    ap.add_argument("edition", help="the edition data, normally _state/edition.json")
    ap.add_argument("--text", action="store_true",
                    help="write only page.txt, the words of the page (for the review step)")
    ap.add_argument("--check", action="store_true", help="check the data and write nothing")
    ap.add_argument("--out-dir", help="write the outputs here instead of the repo (tests)")
    a = ap.parse_args(argv)

    try:
        ed = load_edition(a.edition)
    except EditionUnreadable as e:
        print(f"build_page: {e}", file=sys.stderr)
        return 2
    try:
        sources = source_names(dl.load_sources())
    except dl.ConfigError as e:
        print(f"build_page: {e}", file=sys.stderr)
        return 1
    errors, warnings = check(ed, sources)
    for w in warnings:
        print(f"note: {w}", file=sys.stderr)
    if errors:
        print(f"build_page: {len(errors)} problem(s) in {a.edition}. Nothing was written.",
              file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    v = build_view(ed, sources)
    n_items = sum(len(s["items"]) for s in v["sections"])
    if a.check:
        print(f"build_page: the edition data is valid. {v['edition_line']}, {n_items} items, "
              f"{len(v['picks'])} picks.")
        return 0

    iso = v["monday"].isoformat()
    if a.out_dir:
        os.makedirs(a.out_dir, exist_ok=True)
        build_path = os.path.join(a.out_dir, f"{iso}.html")
        public_path = os.path.join(a.out_dir, "public.html")
        text_path = os.path.join(a.out_dir, "page.txt")
    else:
        os.makedirs(os.path.join(ROOT, "_state"), exist_ok=True)
        build_path = os.path.join(ROOT, "digest", "builds", f"{iso}.html")
        public_path = os.path.join(ROOT, "_state", "public.html")
        text_path = os.path.join(ROOT, "_state", "page.txt")
    shown = (lambda p: p) if a.out_dir else (lambda p: os.path.relpath(p, ROOT))
    summary = (f"{v['edition_line']}: {n_items} items in {len(v['sections'])} sections, "
               f"{len(v['picks'])} picks")

    if a.text:                                   # the review step: the words, and nothing else touched
        with open(text_path, "w", encoding="utf-8") as f:
            f.write(render_text(v))
        print(summary)
        print(f"text:   {shown(text_path)}")
        return 0

    template = read_template()
    private_html = render_html(v, template, private=True)
    public_html = render_html(v, template, private=False)
    for name, page in (("build", private_html), ("public", public_html)):
        if "{{" in page:
            print(f"build_page: an unfilled slot is left in the {name} page. Nothing was written.",
                  file=sys.stderr)
            return 1
    if is_gmail(public_html):
        print("build_page: a Gmail link is in the public page. Nothing was written.", file=sys.stderr)
        return 1

    if not a.out_dir:
        builds = os.path.dirname(build_path)
        os.makedirs(builds, exist_ok=True)
        # digest/builds/ holds the current edition only. Git history keeps the rest.
        for old in sorted(os.listdir(builds)):
            if old.endswith(".html") and old != f"{iso}.html":
                os.remove(os.path.join(builds, old))
                print(f"removed the earlier build digest/builds/{old}")
    for path, content in ((build_path, private_html), (public_path, public_html),
                          (text_path, render_text(v))):
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    print(summary)
    print(f"build:  {shown(build_path)}")
    print(f"public: {shown(public_path)}")
    print(f"text:   {shown(text_path)}")
    if not a.out_dir:
        record_event(ROOT, "build", version=v["version"], edition_date=v["edition_date"],
                     items=n_items, picks=len(v["picks"]),
                     sections={s["label"]: len(s["items"]) for s in v["sections"]},
                     build=shown(build_path), public=shown(public_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
