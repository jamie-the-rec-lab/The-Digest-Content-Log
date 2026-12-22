#!/usr/bin/env python3
"""
Are the page's quotes and figures really in the sources? Step 4 of the run,
before any reviewer is started, and again after every fix.

    python3 scripts/quote_check.py _state/edition.json [--out FILE] [--round N]

For every entry on the page it opens that entry's `source_file` and checks:

  * every string in quotation marks (double or single) in the who line, the
    meta line and the bullets, and in any opening point or pick that points at
    the entry, appears word for word in the source. Curly and straight quotes,
    spacing, capitals and punctuation are not held against it, because captions
    have no reliable punctuation. An ellipsis or a [bracketed] insertion splits
    a quote into parts, and each part must be there, in order.
  * every figure appears in the source in some written form: percentages,
    money, counts of three digits or more ("704,000", "50k", "100M"), timecodes
    ("11:44") and lengths of time ("36 min", "1 hr 40"). "18%" is satisfied by
    "18 percent" or "eighteen per cent"; "$30,000" by "30k" or "thirty thousand".
    An amount the source gives in one currency and the page in another
    ("$50,000" where the source says "\u00a350,000") is a "must".
    A running time must agree with the file's Duration line to the minute. A
    timecode must be one the file carries: a paragraph's own, or one from the
    episode description.

The summary block at the top of a library file is our own writing, not the
source, so it is left out of the comparison.

Findings go to _state/review/scripts-quotes.json in the common format
(docs/REVIEW.md), with code M1 (M2 only when the edition's data is the wrong
shape, e.g. an id that is a list). "must" means the words or the number are
not in the source at all. "should" means the number is there but not in the
form the page gives it (the page says 34%, the source only has a bare 34).

Exit 0 when there is no "must", exit 1 when there is one, exit 2 when the
edition cannot be read.
"""

import argparse
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import digestlib as dl
import runlog

OUT = os.path.join(dl.REVIEW_DIR, "scripts-quotes.json")

# ---------------------------------------------------------------- numbers ---

UNITS = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
         "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
         "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
         "nineteen": 19}
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
        "eighty": 80, "ninety": 90}
SCALES = {"hundred": 100, "thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000,
          "trillion": 1_000_000_000_000}
SUFFIX = {"k": 1_000, "m": 1_000_000, "mn": 1_000_000, "mm": 1_000_000, "bn": 1_000_000_000,
          "b": 1_000_000_000, "thousand": 1_000, "grand": 1_000, "million": 1_000_000,
          "billion": 1_000_000_000, "trillion": 1_000_000_000_000}
CURRENCY_WORDS = {"pound": "\u00a3", "pounds": "\u00a3", "quid": "\u00a3", "gbp": "\u00a3", "sterling": "\u00a3",
                  "dollar": "$", "dollars": "$", "bucks": "$", "usd": "$",
                  "euro": "\u20ac", "euros": "\u20ac", "eur": "\u20ac"}
CURRENCY_NAMES = {"\u00a3": "pounds", "$": "dollars", "\u20ac": "euros"}
PERCENT_WORDS = r"(?:%|percent\b|per cent\b|percentage\b|pct\b)"
MINUTE_WORDS = r"(?:min\b|mins\b|minute\b|minutes\b)"
HOUR_WORDS = r"(?:hr\b|hrs\b|hour\b|hours\b)"


def _num(text):
    return round(float(text.replace(",", "")), 4)


def _word_numbers(words):
    """Yield (value, index after the number) for every spelled-out number in a
    list of lower-case words: "three hundred and ninety six", "seventy thousand",
    "a hundred"."""
    i, n = 0, len(words)
    while i < n:
        w = words[i]
        starts = w in UNITS or w in TENS or (w == "a" and i + 1 < n and words[i + 1] in SCALES)
        if not starts:
            i += 1
            continue
        total, current, j, used = 0, 0, i, False
        while j < n:
            x = words[j]
            if x in UNITS:
                current += UNITS[x]
            elif x in TENS:
                current += TENS[x]
            elif x == "a" and not used and j + 1 < n and words[j + 1] in SCALES:
                current = 1
            elif x == "hundred":
                current = (current or 1) * 100
            elif x in SCALES:
                total += (current or 1) * SCALES[x]
                current = 0
            elif x == "and" and used and j + 1 < n and (words[j + 1] in UNITS or words[j + 1] in TENS):
                pass
            else:
                break
            used = True
            j += 1
        if used:
            yield float(total + current), j
        i = max(j, i + 1)


class Source:
    """A library file prepared for comparison."""

    def __init__(self, path, text):
        self.path = path
        # Our own summary block is not the source.
        body = re.sub(r"<!--SUMMARY-->.*?<!--/SUMMARY-->", " ", text, flags=re.S)
        self.duration = None
        m = re.search(r"^- \*\*Duration:\*\*\s*([\d:]+)", body, re.M)
        if m:
            self.duration = _seconds(m.group(1))
        # Timecodes the file carries: paragraph markers and anything like 11:44 in the text.
        self.timecodes = {_seconds(t) for t in re.findall(r"\*\*\[(\d{1,2}:\d{2}(?::\d{2})?)\]\(", body)}
        self.timecodes |= {_seconds(t) for t in re.findall(r"(?<![\d:])(\d{1,2}:\d{2}(?::\d{2})?)(?![\d:])", body)}
        clean = re.sub(r"\*\*\[\d{1,2}:\d{2}(?::\d{2})?\]\([^)]*\)\*\*", " ", body)   # paragraph markers
        clean = re.sub(r"\[([^\]]*)\]\((?:https?://|mailto:)[^)]*\)", r"\1", clean)     # links keep their text
        clean = html.unescape(clean).replace("*", "").replace("`", "")
        self.norm = _norm(clean)
        self.loose = _loose(clean)
        self.values, self.percents, self.minutes = set(), set(), set()
        self.money = {}                 # {amount: {currency signs the source gives it in}}
        self._read_numbers()

    def _read_numbers(self):
        # Digits that are not figures must not vouch for one: web addresses,
        # dates and timecodes are taken out before the numbers are read.
        months = ("jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|"
                  "sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?")
        t = re.sub(r"https?://\S+", " ", self.norm)
        for m in re.finditer(r"([\u00a3$\u20ac])\s?(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?"
                             r"(?:\s?(k|m|mn|mm|bn|b)\b|\s(thousand|grand|million|billion|trillion)\b)?", t):
            v = _num(m.group(2) + (m.group(3) or ""))
            for value in {v, round(v * SUFFIX.get(m.group(4) or m.group(5) or "", 1), 4)}:
                self.money.setdefault(value, set()).add(m.group(1))
        for m in re.finditer(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(?:\s?(k|m|mn|mm|bn|b)\b|"
                             r"\s(thousand|grand|million|billion|trillion)\b)?\s(%s)\b" % "|".join(CURRENCY_WORDS), t):
            v = _num(m.group(1) + (m.group(2) or ""))
            for value in {v, round(v * SUFFIX.get(m.group(3) or m.group(4) or "", 1), 4)}:
                self.money.setdefault(value, set()).add(CURRENCY_WORDS[m.group(5)])
        t = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " ", t)
        t = re.sub(r"(?<![\d:])\d{1,2}:\d{2}(?::\d{2})?(?![\d:])", " ", t)
        t = re.sub(r"\b\d{1,2}(?:st|nd|rd|th)?\s+(?:of\s+)?(?:%s)\b" % months, " ", t)
        t = re.sub(r"\b(?:%s)\s+\d{1,2}(?:st|nd|rd|th)?\b(?!\s?%%)" % months, " ", t)
        for m in re.finditer(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?", t):
            v = _num(m.group(1) + (m.group(2) or ""))
            self.values.add(v)
            rest = t[m.end():m.end() + 24]
            suf = re.match(r"\s?(k|m|mn|mm|bn|b)\b|\s?\+?\s(thousand|grand|million|billion|trillion)\b", rest)
            if suf:
                self.values.add(round(v * SUFFIX[suf.group(1) or suf.group(2)], 4))
            if re.match(r"\s?" + PERCENT_WORDS, rest) and not re.match(r"\s?percentage[\s-]points?", rest):
                self.percents.add(v)                   # "13 percentage points" is not 13%
            if re.match(r"[\s-]?" + MINUTE_WORDS, rest):
                self.minutes.add(v)
            if re.match(r"[\s-]?" + HOUR_WORDS, rest):
                self.minutes.add(round(v * 60, 4))
        # "34 to 35%": the first number is a percentage too
        for m in re.finditer(r"(\d+(?:\.\d+)?)\s?(?:to|and|or|-|\u2013|\u2014)\s?\d+(?:\.\d+)?\s?" + PERCENT_WORDS, t):
            self.percents.add(_num(m.group(1)))
        words = self.loose.split()
        for v, j in _word_numbers(words):
            self.values.add(round(v, 4))
            nxt = words[j] if j < len(words) else ""
            if nxt in CURRENCY_WORDS:
                self.money.setdefault(round(v, 4), set()).add(CURRENCY_WORDS[nxt])
            nxt2 = " ".join(words[j:j + 2])
            if (nxt in ("percent", "pct") or nxt2 == "per cent") or \
                    (nxt == "percentage" and not nxt2.startswith("percentage point")):
                self.percents.add(round(v, 4))
            if nxt in ("min", "mins", "minute", "minutes"):
                self.minutes.add(round(v, 4))
            if nxt in ("hr", "hrs", "hour", "hours"):
                self.minutes.add(round(v * 60, 4))


def _seconds(hms):
    n = 0
    for part in hms.split(":"):
        n = n * 60 + int(part)
    return n


def _norm(text):
    """Lower case, straight quotes, single spaces. Punctuation kept."""
    return re.sub(r"\s+", " ", dl.straighten(text)).strip().lower()


def _loose(text):
    """Words only: lower case, no punctuation, apostrophes closed up, % spelled
    out, so a quote is judged on its words and not on how captions punctuate."""
    t = dl.straighten(text).lower()
    t = t.replace("%", " percent ").replace("per cent", "percent").replace("&", " and ")
    t = t.replace("'", "")
    t = re.sub(r"[^a-z0-9\u00c0-\u024f]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


# ----------------------------------------------------------------- quotes ---

def extract_quotes(text):
    """Every quoted string in a line of page text, double quotes first, then
    single quotes that are not apostrophes. Returns (quotes, unbalanced)."""
    t = dl.straighten(text).replace("\u00ab", '"').replace("\u00bb", '"')
    doubles = re.findall(r'"([^"]+)"', t)
    unbalanced = t.count('"') % 2 == 1
    rest = re.sub(r'"[^"]*"', " ", t)
    # An apostrophe that opens a decade or a clipped word ('90s, 'em, 'til) is
    # not an opening quotation mark.
    singles = re.findall(r"(?:^|(?<=[\s(\[{,;:]))'(?!\d0s\b|em\b|til\b|cause\b|tis\b|twas\b|n'\s)"
                         r"(\S(?:.*?\S)?)'(?=$|[\s.,;:!?)\]}])", rest)
    return [q.strip() for q in doubles + singles if q.strip()], unbalanced


def _parts(quote):
    """A quote split where the writer marked a cut or an insertion."""
    pieces = re.split(r"\.{3,}|\u2026|\[[^\]]*\]", quote)
    return [p.strip(" \t.,;:!?") for p in pieces if p.strip(" \t.,;:!?")]


def find_quote(quote, source):
    """(found, how). how is 'exact', 'words' (same words, different punctuation
    or capitals) or None."""
    parts = _parts(quote)
    if not parts:
        return True, "empty"
    for how, hay, prep in (("exact", source.norm, _norm), ("words", source.loose, _loose)):
        pos, ok = 0, True
        for p in parts:
            needle = prep(p)
            if not needle:
                continue
            at = hay.find(needle, pos)
            if at < 0 and how == "words":
                at = hay.find(needle)          # parts quoted out of order still count as present
            if at < 0:
                ok = False
                break
            pos = at + len(needle)
        if ok:
            return True, how
    return False, None


def nearest(quote, source):
    """The longest run of the quote's words that the source does contain, with
    a little of what surrounds it there, to show the editor what was said."""
    words = _loose(quote).split()
    for n in range(len(words), 2, -1):
        for i in range(0, len(words) - n + 1):
            run = " ".join(words[i:i + n])
            at = source.loose.find(run)
            if at >= 0:
                lo, hi = max(0, at - 60), min(len(source.loose), at + len(run) + 60)
                share = n / max(1, len(words))
                return (f"{n} of its {len(words)} words run together in the source: "
                        f"\"...{source.loose[lo:hi]}...\"", share)
    return "none of its wording was found in the source", 0.0


# ---------------------------------------------------------------- figures ---

RUNNING_AFTER = r"\s*(?:long|episode|show|listen|watch|read|video|podcast|film|talk|session|webinar|recording)"
RUNNING_BEFORE = r"(?:episode|show|video|podcast|recording|webinar|runs|run|lasts|running time|length)[^.]{0,25}$"


def extract_figures(text, role):
    """Every checkable figure in a line of page text, as dicts with kind
    (percent, money, count, timecode, minutes), the text as shown and its value."""
    t = dl.straighten(text)
    out, taken = [], []

    def free(m):
        return not any(m.start() < b and m.end() > a for a, b in taken)

    def add(m, kind, value, **more):
        taken.append((m.start(), m.end()))
        out.append(dict(kind=kind, shown=m.group(0).strip(), value=round(value, 4), **more))

    for m in re.finditer(r"(?<![\d:])(\d{1,2}):(\d{2})(?::(\d{2}))?(?![\d:])", t):
        add(m, "timecode", _seconds(m.group(0)))
    first_minutes = True
    for m in re.finditer(r"\b(\d+)\s?(?:hr|hrs|hour|hours)\b(?:\s?(?:and\s)?(\d{1,2})(?:\s?(?:min|mins|minutes?))?\b)?"
                         r"|\b(\d+)[\s-]?(?:min|mins|minute|minutes)\b", t, re.I):
        if not free(m):
            continue
        mins = int(m.group(1)) * 60 + int(m.group(2) or 0) if m.group(1) else int(m.group(3))
        before, after = t[max(0, m.start() - 40):m.start()], t[m.end():m.end() + 20]
        running = (role == "meta" and first_minutes) or bool(re.match(RUNNING_AFTER, after, re.I)) \
            or bool(re.search(RUNNING_BEFORE, before, re.I))
        first_minutes = False
        add(m, "minutes", mins, running=running)
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s?%|(\d+(?:\.\d+)?)\s(?:percent|per cent)\b", t, re.I):
        if free(m):
            add(m, "percent", _num(m.group(1) or m.group(2)))
    for m in re.finditer(r"[\u00a3$\u20ac]\s?(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(?:\s?(k|m|mn|bn|b)\b|\s(thousand|million|billion|trillion)\b)?", t, re.I):
        if free(m):
            mult = SUFFIX.get((m.group(3) or m.group(4) or "").lower(), 1)
            add(m, "money", _num(m.group(1) + (m.group(2) or "")) * mult, currency=m.group(0)[0])
    for m in re.finditer(r"(?<![\w.,])(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(?:(k|m|mn|bn)\b|\s(thousand|million|billion|trillion)\b)", t, re.I):
        if free(m):
            mult = SUFFIX.get((m.group(3) or m.group(4) or "").lower(), 1)
            add(m, "count", _num(m.group(1) + (m.group(2) or "")) * mult)
    for m in re.finditer(r"(?<![\w.,])(\d{1,3}(?:,\d{3})+|\d{3,})(?![\w]|[.,]\d)", t):
        if not free(m):
            continue
        raw = m.group(1)
        if "," not in raw and len(raw) == 4 and 1900 <= int(raw) <= 2099:
            continue                                   # a year
        add(m, "count", _num(raw))
    return out


def check_figure(fig, source):
    """(ok, severity or None, problem)."""
    v, kind = fig["value"], fig["kind"]
    if kind == "timecode":
        if v in source.timecodes:
            return True, None, ""
        return False, "must", ("timecode %s is not one the source file carries (not a paragraph's "
                               "timecode and not in the episode description)" % fig["shown"])
    if kind == "minutes":
        dur = source.duration
        if fig.get("running"):
            if dur is not None:
                if abs(dur / 60.0 - v) <= 1.0:
                    return True, None, ""
                return False, "must", ("running time \"%s\" does not match the file's Duration line "
                                       "(%d:%02d:%02d)" % (fig["shown"], dur // 3600, dur % 3600 // 60, dur % 60))
            if v in source.minutes:
                return True, None, ""
            return False, "must", ("length \"%s\" is not stated in the source, and the file has no "
                                   "Duration line" % fig["shown"])
        if v in source.minutes:
            return True, None, ""
        if dur is not None and v * 60 <= dur + 60:
            return True, None, ""                      # a position inside the recording
        if dur is None and any(tc // 60 == v for tc in source.timecodes):
            return True, None, ""
        return False, "must", ("\"%s\" is not said in the source%s" % (
            fig["shown"], "" if dur is None else " and is past the end of the recording"))
    if kind == "percent":
        if v in source.percents:
            return True, None, ""
        if v in source.values:
            return False, "should", ("the source has the number %s but not as a percentage: check "
                                     "the page has not turned a count or a score into a share" % fig["shown"].rstrip("% "))
        return False, "must", "figure %s is not in the source in any written form" % fig["shown"]
    if kind == "money" and v in source.values:
        said, cur = source.money.get(v, set()), fig.get("currency")
        if cur and said and cur not in said:
            return False, "must", ("the page gives %s in %s, and the source gives that amount in %s: "
                                   "the currency was changed" % (
                                       fig["shown"], CURRENCY_NAMES.get(cur, cur),
                                       " and ".join(sorted(CURRENCY_NAMES.get(c, c) for c in said))))
    if v in source.values:
        return True, None, ""
    return False, "must", ("figure %s is not in the source in any written form: check it was not "
                           "rounded, converted or carried over from another item" % fig["shown"])


# ------------------------------------------------------------------- main ---

def load_source(rel_path, root, cache):
    if not isinstance(rel_path, str):
        return None
    if rel_path in cache:
        return cache[rel_path]
    src = None
    if isinstance(rel_path, str) and rel_path:
        full = rel_path if os.path.isabs(rel_path) else os.path.join(root, rel_path)
        try:
            src = Source(rel_path, open(full, encoding="utf-8").read())
        except OSError:
            src = None
    cache[rel_path] = src
    return src


def review_round(out_path):
    """Which round of the review this is: one more than the number of
    response-r<n>.json files the editor has written beside the findings file."""
    folder = os.path.dirname(os.path.abspath(out_path))
    try:
        done = [n for n in os.listdir(folder) if re.fullmatch(r"response-r\d+\.json", n)]
    except OSError:
        done = []
    return len(done) + 1


def check_edition(edition, root=None, rnd=1):
    """Return (findings, stats) for an edition dict. Finding ids carry the
    round (Q1, Q2 in round 1; Q101 in round 2) so none is reused later.

    Edition data is written by a model. A value of the wrong type (a list
    where an id belongs) comes back as an M2 finding, never as a crash that
    would leave the previous findings file standing."""
    findings = []
    stats = {"quotes": 0, "figures": 0, "exact": 0, "by_words": 0, "lines": 0, "items": 0}
    try:
        _check(edition, root or dl.ROOT, rnd, findings, stats)
    except Exception as e:                    # noqa: BLE001 - deliberate: see above
        findings.append(dl.finding(
            "Q%d" % ((rnd - 1) * 100 + len(findings) + 1), "edition", "", "M2", "must",
            "the quote check could not finish on this edition (%s: %s), so its quotes and figures are "
            "not all checked" % (type(e).__name__, str(e)[:120]), "",
            "a field holds the wrong kind of value (a list or a number where text belongs). Mend the "
            "edition's shape, then run the check again"))
    return findings, stats


def _check(edition, root, rnd, findings, stats):
    cache = {}
    by_id = {}
    for _, _, where, item in dl.iter_items(edition):
        if isinstance(item.get("id"), str):
            by_id[item["id"]] = (where, item)
        else:
            findings.append(dl.finding(
                "Q%d" % ((rnd - 1) * 100 + len(findings) + 1), where + ".id", str(item.get("id"))[:120],
                "M2", "must", "this entry's id is not text, so nothing in the entry can be checked against "
                "its source", "", "set id to the library path or web address of the item"))
    stats["items"] = len(by_id)

    def new(where, line, severity, problem, evidence, fix):
        findings.append(dl.finding("Q%d" % ((rnd - 1) * 100 + len(findings) + 1), where, line,
                                   "M1", severity, problem, evidence, fix))

    missing = set()
    for where, text, item_id, role in dl.iter_texts(edition):
        stats["lines"] += 1
        if item_id is None and role == "lead":
            sources = [s for s in (load_source(i.get("source_file"), root, cache)
                                   for _, i in by_id.values()) if s]
            label = "any source on the page"
        elif isinstance(item_id, str) and item_id in by_id:
            w, item = by_id[item_id]
            s = load_source(item.get("source_file"), root, cache)
            if s is None:
                if item_id not in missing:
                    missing.add(item_id)
                    new(w + ".source_file", str(item.get("source_file")), "must",
                        "the source file cannot be opened, so nothing in this entry can be checked",
                        "", "set source_file to the library file this entry was written from")
                continue
            sources, label = [s], item.get("source_file")
        else:
            continue                 # points at nothing on the page: page_check.py reports that
        quotes, unbalanced = extract_quotes(text)
        if unbalanced:
            new(where, text, "should", "an odd number of quotation marks, so one quote has no end",
                "", "close the quotation, or remove the stray mark")
        for q in quotes:
            stats["quotes"] += 1
            hit = None
            for s in sources:
                ok, how = find_quote(q, s)
                if ok:
                    hit = how
                    break
            if hit:
                stats["exact" if hit in ("exact", "empty") else "by_words"] += 1
                continue
            near, _ = max((nearest(q, s) for s in sources), key=lambda x: x[1])
            new(where, text, "must",
                "quote not found word for word in %s: \"%s\"" % (label, q), near,
                "use the source's exact words, or take the quotation marks off and say who said it")
        for fig in extract_figures(text, role):
            stats["figures"] += 1
            results = [check_figure(fig, s) for s in sources]
            if any(r[0] for r in results):
                continue
            order = {"should": 0, "must": 1}
            ok, sev, problem = min(results, key=lambda r: order.get(r[1], 2))
            new(where, text, sev, problem + (" (%s)" % label if len(sources) == 1 else ""),
                "", "give the figure as the source writes it, or cut it")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("edition", nargs="?", default=dl.EDITION)
    ap.add_argument("--out", default=OUT, help="findings file (default %(default)s)")
    ap.add_argument("--round", type=int, default=None, dest="rnd",
                    help="review round (default: worked out from the response files present)")
    ap.add_argument("--root", default=dl.ROOT, help="repo root that source_file paths start from")
    a = ap.parse_args()
    try:
        edition = dl.load_json(a.edition)
        if not isinstance(edition, dict):
            raise ValueError("the top level is not an object")
    except (OSError, ValueError) as e:
        print(f"Quote check: cannot read {a.edition}: {e}")
        sys.exit(2)
    rnd = a.rnd or review_round(a.out)
    findings, stats = check_edition(edition, a.root, rnd)
    dl.write_findings(a.out, "scripts-quotes", findings, a.edition, edition, rnd,
                      extra={"stats": stats})
    musts = [f for f in findings if dl.is_must(f["severity"])]
    if a.out == OUT and a.root == dl.ROOT:      # a test run elsewhere leaves no trace in the run record
        runlog.record("quote_check", quotes=stats["quotes"], figures=stats["figures"],
                      must=len(musts), should=len(findings) - len(musts))
    print(f"Checked {stats['quotes']} quotes and {stats['figures']} figures in {stats['lines']} "
          f"lines across {stats['items']} entries ({stats['exact']} quotes matched exactly, "
          f"{stats['by_words']} on their words alone).")
    dl.print_findings("Quote check", findings)
    print(f"Findings written to {os.path.relpath(a.out, dl.ROOT) if a.out.startswith(dl.ROOT) else a.out}.")
    sys.exit(1 if musts else 0)


if __name__ == "__main__":
    main()
