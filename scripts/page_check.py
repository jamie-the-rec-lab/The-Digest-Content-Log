#!/usr/bin/env python3
"""
Is the edition built right? Step 4 of the run, again after every fix, and once
more on the public copy before proposing. Replaces final_check.py,
publish_check.py and check_duplicates.py.

    python3 scripts/page_check.py _state/edition.json
    python3 scripts/page_check.py _state/edition.json --public _state/public.html --links

It works on the edition data, not on HTML, so a change to the page's markup
cannot blind it. Findings go to _state/review/scripts-page.json in the common
format (docs/REVIEW.md). Exit 0 when there is no "must", 1 when there is one,
2 when the edition cannot be read. A field of the wrong type (a list where a
name belongs) is an M2 finding like any other, never a crash.

"must" (blocks the edition):
  M2  the data is the wrong shape: a missing field, a section label reworded or
      out of order, an entry with no bullets or more than three, more than five
      opening points, more than three picks, more than six points and picks
      together (the limits are in scripts/digestlib.py; picks are optional),
      a pick or opening point whose item is not on the page, the AI point not
      opening "And in the world of AI,", a version number that does not follow
      digest/version.txt. An opening point's optional "kind": a value that is
      not news, listen, read or try; more than three news points; two listen,
      two read or two try points; and, on a page with no picks where any point
      has a kind, a point without one
  E6  a label at the start of a bullet ("Try this:"), an em or en dash, a banned
      word or tic (the list is read from docs/STYLE.md)
  M5  an entry dated outside the 8 week window that ends on the run date, or
      already in digest/featured-log.tsv. Keys are matched exactly: a library
      path as written, a web address with its query string and anchor kept, so
      a second release on the same page under another anchor is a new item
  M6  an entry older than the newest one already featured from the same source
  E3  a pick, or an opening point whose kind is listen, read or try, that
      opens a sign-up page or an email-only issue; an entry linked to a sign-up
      page with no meta line saying so
  M4  a Gmail link where readers would see it (the entry's `url`, or anywhere
      in the --public file)
  M3  with --links: a link that is gone (404 or 410). One polite GET each.
      YouTube links are not requested: YouTube bot-checks cloud machines, and
      an episode's link is compared with its library file's header instead.

"should" (for the editor and reviewers to weigh, never blocks):
  E4  the same figure more than twice on the page, or in the opening and a pick
  E8  a bullet over 60 words, an entry over 140, an opening over 220
  S2  a bullet that opens on a bare pronoun ("This", "He", "She", "It", "They")
      or on "The piece" or "The podcast". "This episode", "The show" and the
      like (episode, show, issue, report, newsletter) mean the piece the bullet
      sits under and are allowed
  R3  two bullets that open on the same three words
  E6  a bullet that opens like a label; a spaced hyphen used as a dash
  E7  a "Jamie says" line is set: confirm the words are his
  M5  a launch or news title close to one featured in the last 8 weeks
  M2  a date or link that differs from the source file's header; an entry in a
      section its kind does not belong in; an episode number left in a title
  M3  with --links: a link that could not be verified (a bot check, a timeout)

It deliberately does not count commas or sentences, does not ask for freshest
first, does not ask for a market word in every bullet, and does not mind a name
written out in every bullet. Those checks made pages flatter. Order and rhythm
are the editor's call.
"""

import argparse
import datetime
import difflib
import html as htmllib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import digestlib as dl
import quote_check as qc
import runlog

OUT = os.path.join(dl.REVIEW_DIR, "scripts-page.json")

# The home of this list is docs/STYLE.md, between <!-- BANNED-LIST --> and
# <!-- /BANNED-LIST -->. This copy is only used when that file has no list.
BUILT_IN_BANNED = [
    "delve", "leverage", "harness", "landscape", "dive deep", "seamless", "unlock", "empower",
    "robust", "crucial", "pivotal", "realm", "tapestry", "testament", "navigate", "foster",
    "it's worth noting", "it is worth noting",
    "quietly", "leans into", "a reckoning", "stacking up", "hollowing out", "a rare bit of",
    "game-changing", "game changing", "revolutionary", "cutting-edge", "next-generation",
    "supercharge", "powerful new"]

LABELS = ["try this", "try it", "try", "good to know", "take away", "takeaway", "the takeaway",
          "key takeaway", "worth knowing", "why it matters", "what to do", "do this", "tip",
          "top tip", "pro tip", "action", "bottom line", "tl;dr", "note", "nb", "in short",
          "the upshot", "one to try", "worth a look"]
PRONOUNS = {"he", "she", "it", "they", "we", "his", "her", "their", "its", "him", "them",
            "this", "that", "these", "those"}
# "This episode" and "The report" mean the piece the bullet sits under, which is
# allowed. "The piece" and "The podcast" are still a pointer out of the bullet.
PIECE_NOUNS = {"episode", "show", "issue", "report", "newsletter"}
OUTSIDE_NOUNS = {"piece", "podcast"}
# The spec's six kinds plus the two older section three kinds scripts/build_page.py
# still prints ("· event", "· essay").
ITEM_KINDS = tuple(dl.KINDS) + tuple(k for k in ("event", "essay") if k not in dl.KINDS)
SECTION_KINDS = {i: tuple(k) + (("event", "essay") if i == 2 else ()) for i, k in dl.SECTION_KINDS.items()}
BULLET_WORDS, ENTRY_WORDS, OPENING_WORDS = 60, 140, 220      # advisory only (E8, "should")
STOP = {"the", "a", "an", "and", "or", "of", "for", "to", "in", "on", "with", "your", "you",
        "is", "are", "how", "why", "what", "open", "beta", "new", "2026", "2025", "2027"}


# ------------------------------------------------------------ banned list ---

def _entries(block):
    out = []
    for line in block.splitlines():
        line = re.sub(r"^\s*(?:[-*+]\s+|\d+\.\s+)", "", line.strip())
        line = re.sub(r"^\*\*[^*]*\*\*:?\s*", "", line)            # a "**Words:**" label
        for part in re.split(r"[,\n]", line):
            p = dl.straighten(part).strip().strip("\"'`.;").strip()
            p = re.sub(r"^and\s+", "", p)
            if p and not p.startswith("#"):
                out.append(p.lower())
    return out


def load_banned(root=None):
    """(entries, where they came from). Reads the delimited block in
    docs/STYLE.md; failing that the "**Banned words:**" and "**Banned tics:**"
    lines; failing that the built-in copy."""
    path = os.path.join(root or dl.ROOT, "docs", "STYLE.md")
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        return list(BUILT_IN_BANNED), "built-in copy (docs/STYLE.md not found)"
    m = re.search(r"<!--\s*BANNED-LIST\b.*?-->(.*?)<!--\s*/BANNED-LIST\s*-->", text, re.S | re.I)
    if m:
        got = _entries(m.group(1))
        if got:
            return sorted(set(got)), "docs/STYLE.md, the BANNED-LIST block"
    got = []
    for para in re.findall(r"^\*\*Banned (?:words|tics)[^*]*\*\*:?(.*?)(?:\n\s*\n|\Z)", text, re.S | re.M | re.I):
        para = dl.straighten(para)
        quoted = re.findall(r'"([^"]+)"', para)
        got += [q.strip().strip(".").lower() for q in quoted if not re.search(r"\b[XY]\b", q)]
        bare = re.sub(r'"[^"]*"', " ", para)
        for part in bare.split(","):
            p = re.sub(r"^(?:and|the)\s+", "", part.strip().strip(".").strip())
            if re.fullmatch(r"[a-z][a-z' -]{1,30}", p) and len(p.split()) <= 3 and \
                    not re.search(r"\b(?:filler|like|seesaw|and)\b", p):
                got.append(p)
    if got:
        return sorted(set(got)), "docs/STYLE.md, the Banned words and Banned tics lines"
    return list(BUILT_IN_BANNED), "built-in copy (no list found in docs/STYLE.md)"


def banned_pattern(entry):
    """A regex for one banned entry. A single word also matches its plain
    endings (leverage, leverages, leveraged, leveraging)."""
    e = entry.strip().lower()
    if " " in e or "-" in e or "'" in e:
        # "game-changing" also catches "game changing", and the other way round
        body = r"[\s-]+".join(re.escape(part) for part in re.split(r"[\s-]+", e) if part)
        return re.compile(r"(?<![A-Za-z])" + body + r"(?![A-Za-z])", re.I)
    if e.endswith("e"):
        body = re.escape(e[:-1]) + r"(?:e|es|ed|ing)"
    elif e.endswith("y"):
        body = re.escape(e[:-1]) + r"(?:y|ies)"
    else:
        body = re.escape(e) + r"(?:s|es|ed|ing|ly)?"
    return re.compile(r"(?<![A-Za-z])" + body + r"(?![A-Za-z])", re.I)


def find_banned(text, patterns):
    """Banned entries used in a line of our own prose. Words inside quotation
    marks are the speaker's, not ours, and a capitalised word in mid-sentence is
    a name (Harness, Sarah Foster)."""
    t = dl.straighten(text)
    prose = re.sub(r'"[^"]*"', lambda m: " " * len(m.group(0)), t)
    hits = []
    for entry, pat in patterns:
        for m in pat.finditer(prose):
            word = m.group(0)
            before = prose[:m.start()].rstrip()
            sentence_start = not before or before[-1] in ".!?:"
            if " " not in entry and word[0].isupper() and not sentence_start:
                continue
            hits.append((entry, word))
            break
    return hits


# ------------------------------------------------------------------ links ---

def check_link(url, timeout=15):
    """One polite GET. Returns ('ok' | 'dead' | 'unverified', detail)."""
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "TheRecLab-digest/1.0 (weekly link check)", "Accept": "*/*"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            r.read(256)
            return ("ok", f"HTTP {r.status}") if r.status < 400 else ("unverified", f"HTTP {r.status}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 410):
            return "dead", f"HTTP {e.code}"
        why = "a bot check or a login wall" if e.code in (401, 403, 405, 429, 999) else "the server's own error"
        return "unverified", f"HTTP {e.code}, likely {why}"
    except Exception as e:
        return "unverified", f"{type(e).__name__}: {str(e)[:80]}"


# ----------------------------------------------------------------- checks ---

class Checker:
    def __init__(self, edition, root=None, rnd=1):
        self.ed = edition
        self.root = root or dl.ROOT
        self.rnd = rnd
        self.findings = []

    def add(self, code, severity, where, line, problem, evidence="", fix=""):
        self.findings.append(dl.finding("P%d" % ((self.rnd - 1) * 100 + len(self.findings) + 1), where,
                                        line if isinstance(line, str) else json.dumps(line, ensure_ascii=False)[:300],
                                        code, severity, problem, evidence, fix))

    # -- shape ---------------------------------------------------------
    def schema(self):
        ed, add = self.ed, self.add
        if not isinstance(ed.get("version"), int) or isinstance(ed.get("version"), bool):
            add("M2", "must", "version", str(ed.get("version")), "version must be a whole number")
        self.run_date = dl.parse_date(ed.get("run_date"))
        if not self.run_date:
            add("M2", "must", "run_date", str(ed.get("run_date")), "run_date must be a date, YYYY-MM-DD")
        op = ed.get("opening")
        if op is None:
            op = {"points": []}               # no opening at all: the page builds without one
        elif not isinstance(op, dict):
            add("M2", "must", "opening", str(op)[:80],
                "opening must be null or an object with lead, points and ai_point")
            op = {"points": []}
        if op.get("lead") is not None and not (isinstance(op.get("lead"), str) and op["lead"].strip()):
            add("M2", "must", "opening.lead", str(op.get("lead")), "lead must be a sentence or null")
        points = op.get("points")
        if points is None:
            points = []
        if isinstance(ed.get("version"), int) and ed["version"] >= dl.TOPICS_FROM:
            self.topics(op, points)
        if not isinstance(points, list):
            add("M2", "must", "opening.points", str(points)[:80], "points must be a list (it may be empty)")
            points = []
        if len(points) > dl.MAX_POINTS:
            add("M2", "must", "opening.points", "%d points" % len(points),
                f"the opening has more than {dl.MAX_POINTS} points", fix=f"keep the best {dl.MAX_POINTS}")
        for i, p in enumerate(points):
            w = f"opening.points[{i}]"
            if not isinstance(p, dict):
                add("M2", "must", w, str(p)[:80], "a point must be an object with lead, text and item")
                continue
            for key in ("lead", "text"):
                if not (isinstance(p.get(key), str) and p[key].strip()):
                    add("M2", "must", f"{w}.{key}", str(p.get(key)), f"a point needs its {key}")
            if "items" not in p and not (isinstance(p.get("item"), str) and p["item"].strip()):
                add("M2", "must", f"{w}.item", str(p.get("item")), "a point must name the entry it links to")
            if p.get("kind") is not None and p.get("kind") not in dl.POINT_KINDS:
                add("M2", "must", f"{w}.kind", str(p.get("kind"))[:80],
                    "a point's kind must be one of " + ", ".join(dl.POINT_KINDS) + ", or left out")
        ai = op.get("ai_point")
        if ai is not None:
            if not isinstance(ai, dict) or not (isinstance(ai.get("text"), str) and ai["text"].strip()):
                add("M2", "must", "opening.ai_point", str(ai)[:80], "ai_point must be null or an object with text and item")
            else:
                if not dl.straighten(ai["text"]).lstrip().startswith(dl.AI_OPENER):
                    add("M2", "must", "opening.ai_point.text", ai["text"],
                        f"the AI point must open \"{dl.AI_OPENER}\"", fix=f"open the sentence with \"{dl.AI_OPENER}\"")
                if ai.get("item") is None:
                    add("M2", "should", "opening.ai_point.item", "null",
                        "the AI point has no entry to link to")
        js = ed.get("jamie_says")
        if js is not None and not (isinstance(js, str) and js.strip()):
            add("M2", "must", "jamie_says", str(js)[:80], "jamie_says must be null or his line as text")
        elif isinstance(js, str):
            add("E7", "should", "jamie_says", js, "a \"Jamie says\" line is set",
                fix="confirm these are his own words, supplied by him for this edition; otherwise set it to null")
        picks = ed.get("picks")
        if not isinstance(picks, list):
            add("M2", "must", "picks", str(picks)[:80], "picks must be a list (it may be empty)")
            picks = []
        if len(picks) > dl.MAX_PICKS:
            add("M2", "must", "picks", "%d picks" % len(picks), f"more than {dl.MAX_PICKS} picks",
                fix="keep at most one each of Listen, Read and Try")
        if len(points) <= dl.MAX_POINTS and len(picks) <= dl.MAX_PICKS and len(points) + len(picks) > dl.MAX_TOP:
            add("M2", "must", "picks", "%d points and %d picks" % (len(points), len(picks)),
                f"the top of the page has more than {dl.MAX_TOP} points and picks together",
                fix=f"cut a point or a pick: at most {dl.MAX_TOP} together, and picks are optional")
        seen = set()
        for i, p in enumerate(picks):
            w = f"picks[{i}]"
            if not isinstance(p, dict):
                add("M2", "must", w, str(p)[:80], "a pick must be an object with label, item and why")
                continue
            if p.get("label") not in dl.PICK_LABELS:
                add("M2", "must", f"{w}.label", str(p.get("label")), "a pick's label must be Listen, Read or Try")
            elif p["label"] in seen:
                add("M2", "must", f"{w}.label", p["label"], f"two picks are labelled {p['label']}")
            if isinstance(p.get("label"), str):
                seen.add(p["label"])
            if not (isinstance(p.get("why"), str) and p["why"].strip()):
                add("M2", "must", f"{w}.why", str(p.get("why")), "a pick needs its why")
            if not (isinstance(p.get("item"), str) and p["item"].strip()):
                add("M2", "must", f"{w}.item", str(p.get("item")), "a pick must name the entry it points at")
        kinds = [p.get("kind") for p in points if isinstance(p, dict)]
        if any(k is not None for k in kinds):
            if not picks:
                for i, p in enumerate(points):
                    if isinstance(p, dict) and p.get("kind") is None:
                        add("M2", "must", f"opening.points[{i}].kind", "none",
                            "this point has no kind, on a page with no picks where other points have one",
                            fix="give every point its kind: " + ", ".join(dl.POINT_KINDS))
            if kinds.count("news") > dl.MAX_NEWS_POINTS:
                add("M2", "must", "opening.points", "%d news points" % kinds.count("news"),
                    f"more than {dl.MAX_NEWS_POINTS} news points", fix=f"keep the best {dl.MAX_NEWS_POINTS}")
            for k in dl.POINT_KINDS:
                if k != "news" and kinds.count(k) > 1:
                    add("M2", "must", "opening.points", "%d %s points" % (kinds.count(k), k),
                        f"more than one {k} point", fix=f"keep one {k} point")
        self.sections()
        if not isinstance(ed.get("dropped", []), list):
            add("M2", "should", "dropped", str(ed.get("dropped"))[:80], "dropped should be a list of {id, title, why}")

    def topics(self, op, points):
        """The top of the page from dl.TOPICS_FROM on: topics only, each linking
        to two or more entries, with no figure or quote to get wrong."""
        add = self.add
        if op.get("lead") or op.get("ai_point"):
            add("M2", "must", "opening", "", "the top of the page holds topics only: no lead sentence, no AI point",
                fix="set lead and ai_point to null")
        if not isinstance(points, list) or not points:
            return
        if not dl.MIN_TOPICS <= len(points) <= dl.MAX_TOPICS:
            add("M2", "must", "opening.points", "%d topics" % len(points),
                f"the page takes {dl.MIN_TOPICS} or {dl.MAX_TOPICS} topics, or none",
                fix="keep the best three; with fewer than two, set opening to null")
        on_page = {i.get("id") for _, _, _, i in dl.iter_items(self.ed)}
        for i, p in enumerate(points):
            if not isinstance(p, dict):
                continue
            w, ids = f"opening.points[{i}]", p.get("items")
            if not isinstance(ids, list) or not all(isinstance(x, str) for x in ids) or len(set(ids)) < 2:
                add("M2", "must", f"{w}.items", str(ids)[:80], "a topic links to two or more different entries",
                    fix="a subject only one entry is about is not a topic: cut it")
            else:
                for x in ids:
                    if x not in on_page:
                        add("M2", "must", f"{w}.items", x, "this is not an entry on the page",
                            fix="name an entry that is on the page")
            line = " ".join(x for x in (p.get("lead"), p.get("text")) if isinstance(x, str))
            if re.search(r'[0-9"\u201c\u201d%]', line):
                add("M2", "must", w, line, "a topic has a figure or a quote in it",
                    fix="say what is being discussed, and leave figures and quotes to the entry")

    def sections(self):
        ed, add = self.ed, self.add
        secs = ed.get("sections")
        if not isinstance(secs, list) or not secs:
            add("M2", "must", "sections", str(secs)[:80], "sections must be a list with at least one section")
            return
        labels = [s.get("label") if isinstance(s, dict) else None for s in secs]
        for i, l in enumerate(labels):
            if l not in dl.SECTIONS:
                near = difflib.get_close_matches(str(l), dl.SECTIONS, 1, 0.5)
                add("M2", "must", f"sections[{i}].label", str(l), "section label is not one of the four fixed labels",
                    fix=("use exactly: " + near[0]) if near else "use one of: " + " | ".join(dl.SECTIONS))
        known = [l for l in labels if l in dl.SECTIONS]
        if len(set(known)) != len(known):
            add("M2", "must", "sections", " | ".join(map(str, labels)), "a section appears twice")
        elif known != [l for l in dl.SECTIONS if l in known]:
            add("M2", "must", "sections", " | ".join(known), "sections are out of order",
                fix="order: " + " | ".join(dl.SECTIONS))
        ids = {}
        for si, sec in enumerate(secs):
            if not isinstance(sec, dict) or not isinstance(sec.get("items"), list):
                add("M2", "must", f"sections[{si}].items", "", "a section needs an items list")
                continue
            for ii, item in enumerate(sec["items"]):
                w = f"sections[{si}].items[{ii}]"
                if not isinstance(item, dict):
                    add("M2", "must", w, str(item)[:80], "an entry must be an object")
                    continue
                self.item_shape(si, w, item, labels[si])
                iid = item.get("id")
                if not isinstance(iid, str):
                    continue                  # item_shape has already said so
                if iid in ids:
                    add("M2", "must", f"{w}.id", str(iid), f"the same item is on the page twice (also at {ids[iid]})",
                        fix="cut one of them")
                else:
                    ids[iid] = w

    def item_shape(self, si, w, item, label):
        add = self.add
        for key in ("id", "source", "title", "url", "source_file"):
            if not (isinstance(item.get(key), str) and item[key].strip()):
                add("M2", "must", f"{w}.{key}", str(item.get(key)), f"an entry needs its {key}")
        if item.get("kind") not in ITEM_KINDS:
            add("M2", "must", f"{w}.kind", str(item.get("kind")), "kind must be one of " + ", ".join(ITEM_KINDS))
        elif label in dl.SECTIONS and item["kind"] not in SECTION_KINDS[dl.SECTIONS.index(label)]:
            add("M2", "should", f"{w}.kind", item["kind"],
                f"a {item['kind']} entry sits in \"{label}\"", fix="move it to the section its kind belongs in, if this was not meant")
        if not dl.parse_date(item.get("date")) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(item.get("date"))):
            add("M2", "must", f"{w}.date", str(item.get("date")), "date must be YYYY-MM-DD")
        if isinstance(item.get("url"), str) and not re.match(r"https?://", item["url"]):
            add("M2", "must", f"{w}.url", item["url"], "url must be a web address")
        for key in ("who", "meta", "private_url"):
            if item.get(key) is not None and not (isinstance(item[key], str) and item[key].strip()):
                add("M2", "must", f"{w}.{key}", str(item.get(key)), f"{key} must be text or null")
        b = item.get("bullets")
        if not isinstance(b, list) or not (1 <= len(b) <= 3) or \
                any(not (isinstance(x, str) and x.strip()) for x in b):
            n = len(b) if isinstance(b, list) else 0
            add("M2", "must", f"{w}.bullets", "%d bullets" % n, "an entry has one to three bullets, each a sentence or more",
                fix="cut to the best three" if n > 3 else "write at least one bullet, or drop the entry")
        if isinstance(item.get("source_file"), str) and item["source_file"].strip():
            full = os.path.join(self.root, item["source_file"])
            if not os.path.isfile(full):
                add("M2", "must", f"{w}.source_file", item["source_file"], "the source file does not exist",
                    fix="point at the library file this entry was written from")
            else:
                self.against_header(w, item, open(full, encoding="utf-8").read())
        if isinstance(item.get("title"), str) and re.search(r"\b(?:Ep|EP|Episode)\s*\.?\s*#?\d+\s*[:\-|]", item["title"]):
            add("M2", "should", f"{w}.title", item["title"], "an episode number is left in the title",
                fix="give the clean title, without the episode number")

    def against_header(self, w, item, text):
        """The entry's date and link against what the library file's header says."""
        body = text.split("<!--/SUMMARY-->", 1)[-1][:3000]
        m = re.search(r"^- \*\*Date:\*\*\s*(\d{4}-\d{2}-\d{2})", body, re.M)
        if m and dl.parse_date(item.get("date")) and m.group(1) != item["date"]:
            self.add("M2", "should", f"{w}.date", item["date"],
                     f"the date differs from the source file's header ({m.group(1)})",
                     fix="use the date in the source file, unless the entry is deliberately dated by another source")
        m = re.search(r"^- \*\*URL:\*\*\s*(\S+)", body, re.M)
        if m and item.get("kind") in ("podcast", "tech") and isinstance(item.get("url"), str) \
                and dl.norm_url(m.group(1)) != dl.norm_url(item["url"]) \
                and m.group(1).split("v=")[-1][:11] != item["url"].split("v=")[-1][:11]:
            self.add("M2", "should", f"{w}.url", item["url"],
                     f"the link differs from the source file's header ({m.group(1)})",
                     fix="link to the episode the source file was fetched from")
        iid = item.get("id")
        if isinstance(iid, str) and not re.match(r"https?://", iid) and isinstance(item.get("source_file"), str) \
                and not item["source_file"].replace("\\", "/").endswith("/" + iid):
            self.add("M2", "should", f"{w}.id", iid, "the id is not the library path of the source file",
                     evidence=item["source_file"],
                     fix="for a library item the id is 'Folder/file.md', the same key the featured log uses")

    # -- references, picks and links ------------------------------------
    def references(self, sources, handovers):
        ed, add = self.ed, self.add
        on_page = {item["id"]: (w, item) for _, _, w, item in dl.iter_items(ed) if isinstance(item.get("id"), str)}
        signups = dl.signup_pages(sources) if sources else {}
        op = ed.get("opening") if isinstance(ed.get("opening"), dict) else {}

        def opens_the_piece(w, line, item_id, what, fix):
            """E3: a pick, or a point doing a pick's job, must open the piece itself."""
            url = on_page[item_id][1].get("url")
            url = url if isinstance(url, str) else ""
            name = signups.get(dl.norm_url(url))
            opens = (handovers.get(item_id) or {}).get("link_opens")
            if name:
                add("E3", "must", w, line, f"this {what}'s link is the sign-up page for {name}, not the piece",
                    evidence=url, fix=fix)
            elif opens in ("sign-up page", "email only"):
                add("E3", "must", w, line, f"the handover says this {what}'s link opens: {opens}",
                    evidence=url, fix=fix)

        for i, p in enumerate(op.get("points") or []):
            if isinstance(p, dict) and isinstance(p.get("item"), str) and p["item"] not in on_page:
                add("M2", "must", f"opening.points[{i}].item", p["item"], "this point's item is not an entry on the page",
                    fix="point at an entry that is on the page, or cut the point")
            elif isinstance(p, dict) and isinstance(p.get("item"), str) and p.get("kind") in ("listen", "read", "try"):
                opens_the_piece(f"opening.points[{i}]", dl.line_at(ed, f"opening.points[{i}]") or "", p["item"],
                                f"{p['kind']} point",
                                "point at something the reader can open, or cut the point")
        ai = op.get("ai_point")
        if isinstance(ai, dict) and isinstance(ai.get("item"), str) and ai["item"] not in on_page:
            add("M2", "must", "opening.ai_point.item", ai["item"], "the AI point's item is not an entry on the page",
                fix="point at an entry that is on the page")
        for i, p in enumerate(ed.get("picks") or []):
            if not isinstance(p, dict) or not isinstance(p.get("item"), str):
                continue
            w = f"picks[{i}]"
            if p["item"] not in on_page:
                add("M2", "must", f"{w}.item", p["item"], "this pick's item is not an entry on the page",
                    fix="pick an entry that is on the page, or drop the pick")
                continue
            opens_the_piece(w, p.get("why") or "", p["item"], "pick",
                            "pick something the reader can open, or drop this pick")
        for iid, (w, item) in on_page.items():
            url = item.get("url") if isinstance(item.get("url"), str) else ""
            if "mail.google.com" in url.lower():
                add("M4", "must", f"{w}.url", url, "a Gmail link where readers would see it",
                    fix="put the public link in url and the Gmail link in private_url")
            name = signups.get(dl.norm_url(url))
            meta = item["meta"].lower() if isinstance(item.get("meta"), str) else ""
            if name and not re.search(r"sign[- ]?up|subscribe|email[- ]only|by email", meta):
                add("E3", "must", f"{w}.url", url,
                    f"this entry links to the sign-up page for {name} and the page does not say so",
                    fix="link to the issue itself, or say in the meta line that the issue went out by email "
                        "and the link opens the sign-up page")

    # -- the words -------------------------------------------------------
    def words(self, banned, banned_from):
        add = self.add
        patterns = [(b, banned_pattern(b)) for b in banned]
        label_re = re.compile(r"^\W*(%s)\s*:" % "|".join(re.escape(l) for l in sorted(LABELS, key=len, reverse=True)), re.I)
        loose_label = re.compile(r"^\W*([A-Z][\w'-]*(?:\s+[\w'-]+){0,2})\s*:\s")
        openers = {}
        for where, text, item_id, role in dl.iter_texts(self.ed):
            if re.search(r"[\u2013\u2014]", text):
                add("E6", "must", where, text, "an em or en dash", fix="use a comma or a full stop, or reshape the sentence")
            elif role in ("bullet", "point", "ai_point", "pick", "lead") and re.search(r"\s-\s", text):
                add("E6", "should", where, text, "a spaced hyphen used as a dash",
                    fix="use a comma or a full stop, or reshape the sentence")
            for entry, word in find_banned(text, patterns):
                add("E6", "must", where, text, f"banned word or tic: \"{word}\"",
                    evidence=f"listed as \"{entry}\" in {banned_from}", fix="say it plainly, the way you would out loud")
            n = dl.word_count(text)
            if role == "bullet":
                m = label_re.match(text)
                if m:
                    add("E6", "must", where, text, f"the bullet starts with a label (\"{m.group(1)}:\")",
                        fix="write it as a natural sentence with no label")
                elif loose_label.match(text):
                    add("E6", "should", where, text, "the bullet opens like a label (a few words, then a colon)",
                        fix="if that is a label, write the bullet as a natural sentence instead")
                if n > BULLET_WORDS:
                    add("E8", "should", where, text, f"the bullet is {n} words (over {BULLET_WORDS})",
                        fix="check nothing in it could be cut or moved to another bullet")
                opens = re.findall(r"[A-Za-z']+", text)[:2]
                w0, w1 = ([w.lower() for w in opens] + ["", ""])[:2]
                the_piece = w0 in ("this", "the") and w1 in PIECE_NOUNS
                if not the_piece and (w0 in PRONOUNS or (w0 == "the" and w1 in OUTSIDE_NOUNS)):
                    add("S2", "should", where, text,
                        f"the bullet opens on \"{' '.join(opens) if w0 == 'the' else opens[0]}\"",
                        fix="for the standalone reviewer: fine if the bullet itself names who or what it means")
                key = " ".join(w.lower() for w in re.findall(r"[A-Za-z0-9']+", text)[:3])
                if len(key.split()) == 3:
                    openers.setdefault(key, []).append((where, text, item_id))
        for key, hits in openers.items():
            if len(hits) > 1:
                same = len({str(h[2]) for h in hits}) == 1
                add("R3", "should", hits[1][0], hits[1][1],
                    f"{len(hits)} bullets open on the same three words (\"{key}\")"
                    + (", in the same entry" if same else ", in different entries"),
                    evidence="also at " + ", ".join(h[0] for h in hits if h[0] != hits[1][0]),
                    fix="open one of them differently, if it reads as a tic")
        for where, text in ((w + ".title", i.get("title")) for _, _, w, i in dl.iter_items(self.ed)):
            if isinstance(text, str) and re.search(r"[\u2013\u2014]", text):
                add("E6", "must", where, text, "an em or en dash in a title",
                    fix="replace the dash with a comma or a colon")
        op = self.ed.get("opening") if isinstance(self.ed.get("opening"), dict) else {}
        total = sum(dl.word_count(t) for w, t, _, r in dl.iter_texts(self.ed) if r in ("lead", "point", "ai_point"))
        if total > OPENING_WORDS:
            add("E8", "should", "opening", "", f"the opening is {total} words (over {OPENING_WORDS})",
                fix="drop the weakest point; never squeeze a line to fit")
        for i, p in enumerate(op.get("points") or []):
            lead = p.get("lead") if isinstance(p, dict) else None
            if isinstance(lead, str) and (lead.rstrip().endswith(":") or dl.word_count(lead) < 4):
                add("E6", "should", f"opening.points[{i}].lead", lead,
                    "the bold lead reads like a label, not a claim", fix="make it a sentence that says something")

    def entries(self):
        add = self.add
        for _, _, w, item in dl.iter_items(self.ed):
            bullets = [b for b in (item.get("bullets") or []) if isinstance(b, str)]
            n = sum(dl.word_count(b) for b in bullets)
            if n > ENTRY_WORDS:
                add("E8", "should", w, item.get("title", ""), f"the entry is {n} words (over {ENTRY_WORDS})",
                    fix="check for a bullet that could be cut with no loss")

    def figures(self):
        add = self.add
        seen, in_opening, in_picks = {}, {}, {}
        for where, text, item_id, role in dl.iter_texts(self.ed):
            for fig in qc.extract_figures(text, role):
                if fig["kind"] not in ("percent", "money", "count"):
                    continue
                key = (fig["kind"], fig["value"])
                seen.setdefault(key, []).append((where, fig["shown"]))
                if role in ("lead", "point", "ai_point"):
                    in_opening.setdefault(key, (where, fig["shown"]))
                if role == "pick":
                    in_picks.setdefault(key, (where, fig["shown"]))
        for key, hits in seen.items():
            places = sorted({h[0] for h in hits})
            if len(places) > 2:
                add("E4", "should", places[-1], hits[0][1],
                    f"the figure {hits[0][1]} appears {len(places)} times on the page",
                    evidence=", ".join(places), fix="a figure may appear once outside its own entry; cut the others")
        for key in set(in_opening) & set(in_picks):
            add("E4", "should", in_picks[key][0], in_picks[key][1],
                f"the figure {in_picks[key][1]} is in the opening and in a pick",
                evidence=in_opening[key][0], fix="give the pick something the opening does not already say")

    # -- gates -----------------------------------------------------------
    def gates(self):
        add, ed = self.add, self.ed
        log = dl.read_featured_log(self.root)
        run_iso = self.run_date.isoformat() if self.run_date else None
        try:
            current = int(open(os.path.join(self.root, "digest", "version.txt"), encoding="utf-8").read().strip())
        except (OSError, ValueError):
            current = None
        v = ed.get("version")
        # This edition's own rows: logged on its run date, for items on this
        # page, under its version. Rows a different edition logged the same day
        # (a second run after a merge) are not its own: they are featured.
        page_keys = {dl.featured_key(i["id"]) for _, _, _, i in dl.iter_items(ed) if isinstance(i.get("id"), str)}
        todays = [r for r in log if r["date"] == run_iso and dl.featured_key(r["item_id"]) in page_keys]
        recorded = bool(todays) and isinstance(v, int) and v == current
        own = todays if recorded else []
        earlier = [r for r in log if not any(r is o for o in own)]
        if not log:
            add("M5", "must", "digest/featured-log.tsv", "", "the featured log is empty or missing, so nothing "
                "stops an item repeating", fix="stop: do not propose. Restore the log from git history first")
        if isinstance(v, int) and not isinstance(v, bool) and current is not None and not recorded \
                and v != current + 1:
            add("M2", "must", "version", str(v),
                f"version should be {current + 1}: digest/version.txt says {current} and this edition is "
                "not recorded yet" + (" (the featured log has no row for its items on its run date)"
                                      if v == current else ""),
                fix=f"set version to {current + 1}")
        if not self.run_date:
            return
        days = dl.window_days(self.root)
        start = self.run_date - datetime.timedelta(days=days)
        featured = {}
        for r in earlier:
            featured.setdefault(dl.featured_key(r["item_id"]), r)
        newest = {}
        for r in earlier:
            m = re.match(r"([^/]+)/(\d{4}-\d{2}-\d{2})-", r["item_id"])
            if m and not re.match(r"https?:", r["item_id"]):
                if m.group(2) > newest.get(m.group(1), ("", None))[0]:
                    newest[m.group(1)] = (m.group(2), r)
        recent_cut = (self.run_date - datetime.timedelta(days=days)).isoformat()
        recent_titles = [r for r in earlier if r["date"] >= recent_cut]
        for _, _, w, item in dl.iter_items(ed):
            d = dl.parse_date(item.get("date"))
            title = item["title"] if isinstance(item.get("title"), str) else ""
            if d:
                if d > self.run_date:
                    add("M5", "must", f"{w}.date", item["date"], f"dated after the run date ({self.run_date})",
                        fix="check the date; an item cannot be from a day that has not happened")
                elif d < start:
                    add("M5", "must", f"{w}.date", item["date"],
                        f"outside the {days // 7} week window ({start} to {self.run_date})", fix="cut the entry")
            iid = item.get("id")
            if not isinstance(iid, str):
                continue
            hit = featured.get(dl.featured_key(iid)) or \
                (featured.get(dl.featured_key(item["url"])) if isinstance(item.get("url"), str) and item["url"] else None)
            if hit:
                add("M5", "must", f"{w}.id", iid, f"already featured on {hit['date']} (\"{hit['title']}\")",
                    fix="cut the entry")
                continue
            m = re.match(r"([^/]+)/", iid)
            if m and not re.match(r"https?:", iid) and d and m.group(1) in newest:
                last_date, row = newest[m.group(1)]
                if item["date"] < last_date:
                    add("M6", "must", f"{w}.date", item["date"],
                        f"older than the newest item already featured from {m.group(1)} "
                        f"({last_date}, \"{row['title']}\", featured {row['date']})",
                        fix="cut the entry: a dated series never goes backwards")
            if re.match(r"https?:", iid) and title:
                n = _title_key(title)
                for r in recent_titles:
                    o = _title_key(r["title"])
                    if not n or not o:
                        continue
                    ratio = difflib.SequenceMatcher(None, n, o).ratio()
                    short, long_ = sorted((n, o), key=len)
                    inside = len(short.split()) >= 2 and f" {short} " in f" {long_} "
                    if ratio >= 0.72 or inside:
                        add("M5", "should", f"{w}.title", title,
                            f"close to \"{r['title']}\" ({r['source']}), featured {r['date']} under another link",
                            evidence=r["item_id"], fix="check this is not the same release linked from a different page")
                        break

    # -- the public copy and the links -------------------------------------
    def public(self, path, do_links):
        add = self.add
        urls = {}
        for _, _, w, item in dl.iter_items(self.ed):
            if isinstance(item.get("url"), str) and re.match(r"https?://", item["url"]):
                urls.setdefault(item["url"], f"{w}.url")
        if path:
            try:
                page = open(path, encoding="utf-8").read()
            except OSError as e:
                add("M2", "must", path, "", f"the public copy cannot be read: {e}")
                page = ""
            for m in sorted(set(re.findall(r"(?i)https?://mail\.google\.com[^\"'\s<>]*", page))):
                add("M4", "must", path, m, "a Gmail link in the public copy",
                    fix="rebuild with scripts/build_page.py; the public copy takes each entry's url, never private_url")
            for href in re.findall(r'(?i)href="(https?://[^"]+)"', page):
                href = htmllib.unescape(href)
                if "mail.google.com" not in href.lower():
                    urls.setdefault(href, path)
        if not do_links:
            return
        checked, self.links_skipped = 0, 0
        for url, where in urls.items():
            if "mail.google.com" in url.lower():
                continue
            if re.match(r"(?i)https?://(?:www\.|m\.)?(?:youtube\.com|youtu\.be)/", url):
                # YouTube bot-checks cloud machines, and this job never fetches from
                # it. An episode's link is compared with its library file instead.
                self.links_skipped += 1
                continue
            if checked:
                time.sleep(1.0)
            checked += 1
            state, detail = check_link(url)
            if state == "dead":
                add("M3", "must", where, url, f"dead link ({detail})",
                    fix="find the page's current address, or cut the entry")
            elif state == "unverified":
                add("M3", "should", where, url, f"could not verify this link ({detail})",
                    fix="not counted as dead; open it by hand if the entry leans on it")
        self.links_checked = checked


def _title_key(t):
    t = htmllib.unescape(t or "").lower()
    t = re.sub(r"\(.*?\)", " ", t)
    t = re.sub(r"[^a-z0-9 ]", " ", t)
    return " ".join(w for w in t.split() if w not in STOP and len(w) > 2)


def load_handovers(root=None):
    out = {}
    d = os.path.join(root or dl.ROOT, "_state", "evidence", "items")
    if os.path.isdir(d):
        for name in sorted(os.listdir(d)):
            if name.endswith(".json"):
                try:
                    h = dl.load_json(os.path.join(d, name))
                    if isinstance(h, dict) and isinstance(h.get("id"), str):
                        out[h["id"]] = h
                except (OSError, ValueError):
                    pass
    return out


def check_edition(edition, root=None, public=None, links=False, rnd=1):
    """Return (findings, notes) for an edition dict. Finding ids carry the
    round (P1, P2 in round 1; P101 in round 2) so none is reused later."""
    root = root or dl.ROOT
    c = Checker(edition, root, rnd)
    notes = []

    def step(name, fn, *args):
        """Run one group of checks. Edition data is written by a model, so a
        value of the wrong type must come back as a finding, not as a crash
        that leaves the last findings file standing."""
        try:
            fn(*args)
        except Exception as e:                # noqa: BLE001 - deliberate: see above
            c.add("M2", "must", "edition", "", f"the {name} check could not finish on this edition "
                  f"({type(e).__name__}: {str(e)[:120]})",
                  fix="a field holds the wrong kind of value (a list or a number where text belongs, or "
                      "the other way round). Mend the edition's shape, then run the check again")

    step("shape", c.schema)
    try:
        sources = dl.load_sources(root)
    except dl.ConfigError as e:
        sources = None
        c.add("E3", "should", "config/sources.yaml", "", f"the sign-up page check was skipped: {e}")
    step("picks and links", c.references, sources, load_handovers(root))
    banned, banned_from = load_banned(root)
    notes.append(f"banned list: {len(banned)} entries from {banned_from}")
    step("wording", c.words, banned, banned_from)
    step("entry length", c.entries)
    step("repeated figures", c.figures)
    step("window and featured log", c.gates)
    step("public copy and links", c.public, public, links)
    if links:
        notes.append(f"links: {getattr(c, 'links_checked', 0)} requested, one GET each"
                     + (f"; {c.links_skipped} YouTube links not requested (checked against their "
                        f"library files instead)" if getattr(c, "links_skipped", 0) else ""))
    return c.findings, notes


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("edition", nargs="?", default=dl.EDITION)
    ap.add_argument("--public", metavar="HTML", help="the public copy about to be proposed")
    ap.add_argument("--links", action="store_true", help="request every link once")
    ap.add_argument("--out", default=OUT, help="findings file (default %(default)s)")
    ap.add_argument("--round", type=int, default=None, dest="rnd",
                    help="review round (default: worked out from the response files present)")
    ap.add_argument("--root", default=dl.ROOT, help="repo root (tests)")
    a = ap.parse_args()
    try:
        edition = dl.load_json(a.edition)
        if not isinstance(edition, dict):
            raise ValueError("the top level is not an object")
    except (OSError, ValueError) as e:
        print(f"Page check: cannot read {a.edition}: {e}")
        sys.exit(2)
    rnd = a.rnd or qc.review_round(a.out)
    findings, notes = check_edition(edition, a.root, a.public, a.links, rnd)
    n_items = sum(1 for _ in dl.iter_items(edition))
    dl.write_findings(a.out, "scripts-page", findings, a.edition, edition, rnd,
                      extra={"notes": notes, "public": a.public, "links_checked": bool(a.links)})
    musts = [f for f in findings if dl.is_must(f["severity"])]
    if a.out == OUT and a.root == dl.ROOT:      # a test run elsewhere leaves no trace in the run record
        runlog.record("page_check", items=n_items, must=len(musts), should=len(findings) - len(musts),
                      public=bool(a.public), links=bool(a.links))
    print(f"Checked {n_items} entries" + (", the public copy" if a.public else "")
          + (" and the links" if a.links else "") + ". " + "; ".join(notes) + ".")
    dl.print_findings("Page check", findings)
    print(f"Findings written to {os.path.relpath(a.out, dl.ROOT) if a.out.startswith(dl.ROOT) else a.out}.")
    sys.exit(1 if musts else 0)


if __name__ == "__main__":
    main()
