#!/usr/bin/env python3
"""
Collect what the gather helpers wrote. Step 2c of the run, and again after
step 8.

    python3 scripts/collect_evidence.py

It does four things, in this order, and can be run as often as needed (a second
run changes nothing a first run got right):

1. Merges the helpers' TSV side files (_state/evidence/tsv/<collection>--*.tsv)
   into each collection's episode_summaries.tsv. A path already there is
   replaced by the newer line, never duplicated.
2. Rebuilds every collection's INDEX.md.
3. Validates every handover in _state/evidence/items/ against docs/READING.md:
   the required fields, the kind, the dates, the id, a quote for every point,
   and that each quote, the running time and any start time really are in the
   source file. A handover that passes is stamped `"collected": "<run date>"`
   and `"first_collected"`, the day it was first accepted. A handover that fails
   is moved to _state/evidence/rejected/ with the reasons written into it, and
   logged: it cannot reach the editor, and it cannot fail again next week. The
   helper that wrote it can be resumed once to write it again.
   A handover from an earlier run is carried over while its item can still
   run: it is checked like any other, restamped with today's date and marked
   `"carried": true`, so the editor sees it again without anyone reading the
   source twice. One whose item can never run is deleted and listed, with the
   reason:
     already featured                                  by a settled edition
     outside the window                                dated before it opened
     older than the newest item featured from <source> a dated series never
                                                       goes backwards
   These are the rules scripts/page_check.py blocks a page on (codes M5 and
   M6). Both scripts take them from scripts/digestlib.py, so a handover is
   never kept for an item the page check would refuse, and never cleared for
   one it would let through. Only the rows of settled editions count here: the
   items of an edition still waiting for review keep their handovers. A
   handover written or rewritten in this run is never deleted.
4. Writes _state/run-report.json: the date, new items per source, the index
   totals and warnings, sources with nothing new, the handovers, what each
   gather helper logged, files still without a summary block, and problems.
   For the editor it sorts the accepted handovers into three lists:
     handovers_new      written or rewritten in this run, and able to run:
                        {file, id, kind, source, title, date}. The editor
                        reads these files in full.
     handovers_carried  from earlier weeks, and still able to run: {file, id,
                        kind, source, title, date, send_to_a_friend, why,
                        dropped_before}. "why" is the handover's own. For an
                        item the editor left out of the last edition,
                        "dropped_before" is the reason it gave: the "why" for
                        that id in the "dropped" list of the newest edition
                        data file in digest/published/ from before this run
                        (named in "handovers_dropped_from"). null when the id
                        is not in that list, or there is no data file.
     handovers_cleared  deleted because the item can never run: {file, id,
                        kind, source, title, date, why, detail}. It holds
                        everything cleared since the run was opened, by
                        preflight.py (which records its own in _state/run.json)
                        and by every collect of the day. "cleared_handovers"
                        is the same list under its older name.
   A handover kept on file that the editor cannot use is in none of the three,
   and is listed under "handovers_set_aside" with its "why": one that says
   could_not_read, or one written in this run for an item that is outside the
   window or can never run (it is cleared next week; deleting it today would
   send its source back to a reader).

A bad source never stops the edition. A rejected handover, an unread episode
or a gather helper that logged nothing is printed with what to do about it
once, and recorded in the run report, but the exit is still 0. Exit 1 only when
nothing at all could be collected (no fetch today, no gather row, no usable
handover). Exit 2 when config/sources.yaml cannot be read.

Optional inputs, used only when they carry today's date in a "date" field:
_state/evidence/sweep.json (the launch sweep, copied in as "launch_sweep") and
_state/evidence/reports.json (a "reports" list of {name, extraction} and a
"to_grab" list, which is also written out as _state/to-grab.md).
"""

import argparse
import contextlib
import datetime
import glob
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_index
import digestlib as dl
import quote_check as qc
import runlog

KIND_COLLECTION = {"podcast": "podcasts", "tech": "tech", "newsletter": "newsletters",
                   "report": "reports", "launch": "news", "news": "news",
                   "event": "reports", "essay": "reports"}
# The six kinds of docs/READING.md, plus the two older section three kinds that
# scripts/build_page.py still prints.
HANDOVER_KINDS = tuple(dl.KINDS) + tuple(k for k in ("event", "essay") if k not in dl.KINDS)
LINK_OPENS = ("video", "article", "PDF", "sign-up page", "email only")
WHO_SOURCES = ("description", "spoken intro (unverified)", "byline")
FRIEND = ("yes", "maybe", "no")
SUMMARISED = ("podcasts", "tech", "adhoc")      # collections whose files carry a summary block
GATHER_ROWS = ("newsletters", "reports", "launch sweep", "AI news")


# ------------------------------------------------------------------- tsv ---

def merge_tsv(root, problems):
    """Fold the side files into each collection's episode_summaries.tsv."""
    stats = {"side_files": 0, "added": 0, "updated": 0, "unchanged": 0, "refused": 0}
    fresh = {}
    for path in sorted(glob.glob(os.path.join(root, "_state", "evidence", "tsv", "*.tsv"))):
        name = os.path.basename(path)
        coll = name.split("--")[0]
        stats["side_files"] += 1
        if coll not in dl.COLLECTIONS:
            problems.append({"source": name, "severity": "degraded",
                             "what": f"side file name must start with a collection and two hyphens "
                                     f"({', '.join(dl.COLLECTIONS)}); nothing was merged from it"})
            continue
        for n, line in enumerate(open(path, encoding="utf-8").read().splitlines(), 1):
            line = re.sub(r"^\d+\t", "", line).strip()
            if not line:
                continue
            parts = [p.strip() for p in line.split("|||")]
            rel = re.sub(r"^(?:library/%s/)?(?:transcripts/)" % coll, "", parts[0])
            if len(parts) != 4 or not all(parts[:2]):
                stats["refused"] += 1
                problems.append({"source": f"{name} line {n}", "severity": "degraded",
                                 "what": "a TSV line needs four fields separated by |||: "
                                         "Folder/file.md, summary, company, tags"})
                continue
            if not os.path.isfile(os.path.join(root, "library", coll, "transcripts", rel)):
                stats["refused"] += 1
                problems.append({"source": f"{name} line {n}", "severity": "degraded",
                                 "what": f"the TSV line points at {rel}, which is not a file in "
                                         f"library/{coll}/transcripts/"})
                continue
            fresh.setdefault(coll, {})[rel] = "|||".join([rel] + parts[1:])
    for coll, rows in fresh.items():
        tsv = os.path.join(root, "library", coll, "episode_summaries.tsv")
        lines = open(tsv, encoding="utf-8").read().splitlines() if os.path.exists(tsv) else []
        at = {}
        for i, line in enumerate(lines):
            key = re.sub(r"^\d+\t", "", line).split("|||")[0].strip()
            if key:
                at[key] = i                       # the last line for a path is the one to replace
        changed = False
        for rel, row in rows.items():
            if rel in at:
                if lines[at[rel]] == row:
                    stats["unchanged"] += 1
                else:
                    lines[at[rel]] = row
                    stats["updated"] += 1
                    changed = True
            else:
                lines.append(row)
                at[rel] = len(lines) - 1
                stats["added"] += 1
                changed = True
        if changed:
            with open(tsv, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
    return stats


# ------------------------------------------------------------- handovers ---

def _text(v):
    return isinstance(v, str) and bool(v.strip())


def settled_featured(root, run_date):
    """The featured-log rows that are settled, as the gates leftover_reason()
    reads (digestlib.featured_gates): rows dated before this run, and not part
    of an edition still waiting to be reconciled (_state/pending-review.json).
    Those rows may yet be undone, so the items on that page, and the older
    items of its sources, keep their handovers until its pull request is
    merged."""
    pending = None
    try:
        pending = json.load(open(os.path.join(root, "_state", "pending-review.json"), encoding="utf-8"))
    except (OSError, ValueError):
        pass
    waiting = pending.get("run_date") if isinstance(pending, dict) else None
    return dl.featured_gates([r for r in dl.read_featured_log(root)
                              if r["date"] < run_date.isoformat() and r["date"] != waiting])


def leftover_reason(h, run_date, days, settled):
    """Why a handover's item can never run, as (why, detail), or None when it
    still can. `settled` is what settled_featured() returned. One rule, used
    by preflight.py when it opens a run and by this script every time it
    collects, and the same gates scripts/page_check.py blocks a page on
    (digestlib.item_gates). `why` is one of:

        already featured
        outside the window
        older than the newest item featured from <source>
        it cannot be read            (not a handover at all)
        it has no usable date

    A handover that says could_not_read is kept like any other, so the same
    unreadable file is not handed out every week."""
    if not isinstance(h, dict) or not _text(h.get("id")):
        return "it cannot be read", ""
    failed = {g["gate"]: g for g in dl.item_gates(h["id"], h.get("date"), h.get("url"), run_date, days, settled)}
    g = failed.get("featured")
    if g:
        return dl.gate_why(g), f"featured on {g['row']['date']}"
    if not dl.parse_date(h.get("date")):
        return "it has no usable date", ""
    g = failed.get("window")
    if g:
        return dl.gate_why(g), f"dated {h.get('date')}, before the {days // 7} week window opened on {g['start']}"
    g = failed.get("older")
    if g:
        return dl.gate_why(g), (f"dated {h.get('date')}; \"{g['row']['title']}\" ({g['newest']}) "
                                f"was featured on {g['row']['date']}")
    return None


def brief(h, rel, **more):
    """One handover as a line of the run report: where it is and what it is."""
    h = h if isinstance(h, dict) else {}
    return dict({"file": rel, "id": h.get("id"), "kind": h.get("kind"), "source": h.get("source"),
                 "title": h.get("title"), "date": h.get("date")}, **more)


def clear_leftovers(root, run_date, days):
    """Delete the handovers of earlier runs whose items can never run. Returns
    one entry for each, as the run report lists them under handovers_cleared:
    {file, id, kind, source, title, date, why, detail}. Handovers written or
    collected today are never touched."""
    settled = settled_featured(root, run_date)
    cleared = []
    for path in sorted(glob.glob(os.path.join(root, "_state", "evidence", "items", "*.json"))):
        try:
            h = json.load(open(path, encoding="utf-8"))
        except (OSError, ValueError):
            continue                         # a broken file written today is the helper's to mend
        if not isinstance(h, dict) or h.get("collected") in (None, run_date.isoformat()):
            continue
        reason = leftover_reason(h, run_date, days, settled)
        if reason:
            os.remove(path)
            cleared.append(brief(h, os.path.relpath(path, root), why=reason[0], detail=reason[1]))
    return cleared


def cleared_so_far(root, run_iso, now):
    """Everything cleared since today's run was opened: what preflight.py
    cleared (it records its own in _state/run.json), what an earlier collect
    today cleared (from the run report it wrote), then `now`, what this
    collect cleared. The files are gone, so a second collect could not find
    them again, and a clearing would drop out of the run report the moment it
    had happened. A file that has since been written again is left out."""
    earlier = []
    run = dl.read_run(root)
    if run.get("run_date") == run_iso and isinstance(run.get("handovers_cleared"), list):
        earlier += run["handovers_cleared"]
    try:
        last = json.load(open(os.path.join(root, "_state", "run-report.json"), encoding="utf-8"))
    except (OSError, ValueError):
        last = None
    if isinstance(last, dict) and last.get("date") == run_iso and isinstance(last.get("handovers_cleared"), list):
        earlier += last["handovers_cleared"]
    out, seen = [], set()
    for c in earlier + list(now):
        if not isinstance(c, dict) or not isinstance(c.get("file"), str) or c["file"] in seen:
            continue
        seen.add(c["file"])
        if c in now or not os.path.exists(os.path.join(root, c["file"])):
            out.append(c)
    return out


def dropped_last_time(root, run_date):
    """What the editor left out of the last edition, and why: ({featured key of
    the item's id: its "why"}, the data file read, repo-relative). The newest
    edition data file in digest/published/ is the one with the highest version
    in its name. One recorded in this run is passed over: its "dropped" list is
    this week's, not last time's. ({}, None) when there is no data file, as for
    Version 13 and earlier."""
    found = []
    for path in glob.glob(os.path.join(root, "digest", "published", "*.json")):
        m = re.search(r"-v(\d+)\.json$", os.path.basename(path))
        if m:
            found.append((int(m.group(1)), os.path.basename(path), path))
    for _, _, path in sorted(found, reverse=True):
        try:
            ed = json.load(open(path, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(ed, dict):
            continue
        made = dl.parse_date(ed.get("run_date"))
        if made and made >= run_date:
            continue
        out = {}
        for d in ed.get("dropped") if isinstance(ed.get("dropped"), list) else []:
            if isinstance(d, dict) and _text(d.get("id")):
                out.setdefault(dl.featured_key(d["id"]), dl.even(d.get("why")) or None)
        return out, os.path.relpath(path, root)
    return {}, None


def for_the_editor(root, run_date, days, good):
    """Sort the accepted handovers for the editor: (new, carried, set aside,
    the edition data file the drop reasons came from), as the run report lists
    them. See the top of this file."""
    settled = settled_featured(root, run_date)
    dropped, dropped_from = dropped_last_time(root, run_date)
    new, carried, aside = [], [], []
    for g in good:
        try:
            h = json.load(open(os.path.join(root, g["file"]), encoding="utf-8"))
        except (OSError, ValueError):
            h = {}
        h = dict(h if isinstance(h, dict) else {}, **{k: g.get(k) for k in ("id", "kind", "source", "title", "date")})
        reason = leftover_reason(h, run_date, days, settled)
        if g.get("could_not_read"):
            aside.append(brief(h, g["file"], why="could not be read"))
        elif reason or g.get("in_window") is False:
            aside.append(brief(h, g["file"], why=reason[0] if reason else "outside the window"))
        elif g.get("carried"):
            carried.append(brief(h, g["file"], send_to_a_friend=h.get("send_to_a_friend"), why=h.get("why"),
                                 dropped_before=dropped.get(dl.featured_key(g["id"]))))
        else:
            new.append(brief(h, g["file"]))
    return new, carried, aside, dropped_from


def validate_handover(h, root, run_date, days, sources_cache):
    """Return (errors, warnings), each a list of (field, message)."""
    errors, warnings = [], []
    err = lambda field, msg: errors.append((field, msg))
    if not isinstance(h, dict):
        return [("(file)", "the file must hold one JSON object")], warnings
    for key in ("id", "source", "title"):
        if not _text(h.get(key)):
            err(key, "missing or empty")
    kind = h.get("kind")
    if kind not in HANDOVER_KINDS:
        err("kind", "must be one of " + ", ".join(HANDOVER_KINDS))
    cnr = h.get("could_not_read")
    if cnr is not None and not _text(cnr):
        err("could_not_read", "must be null, or the reason the source could not be read")
    if _text(cnr):
        return errors, warnings                   # nothing else can be asked of an unread source

    # dates
    d = dl.parse_date(h.get("date")) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(h.get("date"))) else None
    if not d:
        err("date", "must be the item's date as YYYY-MM-DD")
    elif d > run_date:
        err("date", f"{h['date']} is after the run date {run_date}")
    if not isinstance(h.get("in_window"), bool):
        err("in_window", "must be true or false")
    elif d and d <= run_date:
        start = run_date - datetime.timedelta(days=days)
        inside = d >= start
        if inside != h["in_window"]:
            err("in_window", f"says {str(h['in_window']).lower()}, but {h['date']} is "
                             f"{'inside' if inside else 'outside'} the window {start} to {run_date}")

    # links and the source file
    if not (_text(h.get("url")) and re.match(r"https?://", h["url"])):
        err("url", "must be the web address readers open")
    if h.get("private_url") is not None and not (_text(h["private_url"]) and re.match(r"https?://", h["private_url"])):
        err("private_url", "must be null or a web address")
    src = None
    sf = h.get("source_file")
    if not _text(sf):
        err("source_file", "missing: the library file this was read from")
    elif not os.path.isfile(os.path.join(root, sf)):
        err("source_file", f"{sf} does not exist")
    else:
        if sf not in sources_cache:
            sources_cache[sf] = qc.Source(sf, open(os.path.join(root, sf), encoding="utf-8").read())
        src = sources_cache[sf]
        norm_sf = sf.replace("\\", "/")
        if not norm_sf.startswith("library/"):
            warnings.append(("source_file", "is not under library/, so it is not part of the archive"))
        elif kind in KIND_COLLECTION and not norm_sf.startswith(f"library/{KIND_COLLECTION[kind]}/transcripts/") \
                and not norm_sf.startswith("library/adhoc/transcripts/"):
            warnings.append(("source_file", f"a {kind} item is expected under "
                                            f"library/{KIND_COLLECTION[kind]}/transcripts/"))
        iid = h.get("id")
        if _text(iid):
            if re.match(r"https?://", iid):
                if kind not in ("launch", "news", "event", "essay"):
                    err("id", "only a launch or news item is keyed by a web address; for this kind "
                              "the id is the library path 'Folder/file.md'")
            elif not norm_sf.endswith("/transcripts/" + iid):
                err("id", f"must be the library path of source_file, 'Folder/file.md' "
                          f"(here: {norm_sf.split('/transcripts/')[-1]})")

    # what it is
    for key in ("what_it_is", "for_whom", "why"):
        if not _text(h.get(key)):
            err(key, "missing or empty")
    who = h.get("who")
    if who is not None and not _text(who):
        err("who", "must be text or null")
    if _text(who) and h.get("who_source") not in WHO_SOURCES:
        err("who_source", "must be one of: " + ", ".join(WHO_SOURCES))
    for key in ("interest", "running_time", "where_to_start", "market"):
        if h.get(key) is not None and not _text(h[key]):
            err(key, "must be text or null")
    if h.get("link_opens") not in LINK_OPENS:
        err("link_opens", "must be one of: " + ", ".join(LINK_OPENS))
    if h.get("send_to_a_friend") not in FRIEND:
        err("send_to_a_friend", "must be yes, maybe or no")
    for key in ("announces", "cautions"):
        v = h.get(key)
        if not isinstance(v, list) or any(not _text(x) for x in v):
            err(key, "must be a list of text (an empty list is fine)")
    db = h.get("draft_bullets")
    if not isinstance(db, list) or not (1 <= len(db) <= 3) or any(not _text(x) for x in db):
        err("draft_bullets", "must be one to three bullets")

    # evidence: a quote for every point, and every quote in the source
    quotes = []
    pts = h.get("points")
    if not isinstance(pts, list) or not pts:
        err("points", "must list at least one point with its quote")
    else:
        for i, p in enumerate(pts):
            if not isinstance(p, dict) or not _text(p.get("point")):
                err(f"points[{i}].point", "missing or empty")
            if not isinstance(p, dict) or not _text(p.get("quote")):
                err(f"points[{i}].quote", "every point needs its verbatim quote")
            else:
                quotes.append((f"points[{i}].quote", p["quote"]))
    for key, need in (("best_moment", ("text", "quote")), ("takeaway", ("text", "quote"))):
        v = h.get(key)
        if v is None:
            continue
        if not isinstance(v, dict) or any(not _text(v.get(k)) for k in need):
            err(key, "must be null, or an object with " + " and ".join(need))
        else:
            quotes.append((f"{key}.quote", v["quote"]))
    if src:
        for field, q in quotes:
            found, _ = qc.find_quote(q, src)
            if not found:
                err(field, "not found word for word in the source file (%s). Quote: \"%s\""
                    % (qc.nearest(q, src)[0], q[:140]))
        if _text(h.get("running_time")):
            for fig in qc.extract_figures(h["running_time"], "meta"):
                ok, _, problem = qc.check_figure(fig, src)
                if not ok:
                    err("running_time", problem)
        if _text(h.get("where_to_start")):
            for fig in qc.extract_figures(h["where_to_start"], "bullet"):
                if fig["kind"] == "timecode":
                    ok, _, problem = qc.check_figure(fig, src)
                    if not ok:
                        err("where_to_start", problem)
    return errors, warnings


def reject(root, path, errors, iso, h=None, move=True):
    """Move a handover that failed its checks to _state/evidence/rejected/,
    with the reasons, so it cannot reach the editor and cannot fail again next
    week. Returns the entry for the run report."""
    rel = os.path.relpath(path, root)
    entry = {"file": rel, "errors": [{"field": f, "message": m} for f, m in errors],
             "id": h.get("id") if isinstance(h, dict) else None,
             "source_file": h.get("source_file") if isinstance(h, dict) else None}
    if not move:
        return entry
    dest_dir = os.path.join(root, "_state", "evidence", "rejected")
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, os.path.basename(path))
    if isinstance(h, dict):
        with open(dest, "w", encoding="utf-8") as f:
            json.dump(dict(h, rejected={"on": iso, "errors": entry["errors"]}), f, indent=1, ensure_ascii=False)
            f.write("\n")
        os.remove(path)
    else:                                         # not JSON at all: keep it as it is, reasons beside it
        os.replace(path, dest)
        with open(dest + ".reason.txt", "w", encoding="utf-8") as f:
            f.write(f"Rejected on {iso}.\n" + "\n".join(f"{e['field']}: {e['message']}" for e in entry["errors"]) + "\n")
    entry["moved_to"] = os.path.relpath(dest, root)
    return entry


def rejected_earlier_today(root, iso, already):
    """Handovers an earlier collect moved aside today. Step 8 runs collect a
    second time: it must go on reporting them, or a rejection would drop out
    of the run report, and so out of the message to Jamie, the moment the file
    had been moved."""
    out = []
    for path in sorted(glob.glob(os.path.join(root, "_state", "evidence", "rejected", "*.json"))):
        was = os.path.join("_state", "evidence", "items", os.path.basename(path))
        if was in already:
            continue
        try:
            h = json.load(open(path, encoding="utf-8"))
        except (OSError, ValueError):
            h = None
        if isinstance(h, dict):
            mark = h.get("rejected") if isinstance(h.get("rejected"), dict) else {}
            if mark.get("on") != iso:
                continue
            errors = [e for e in mark.get("errors") or [] if isinstance(e, dict)]
        else:
            try:
                lines = open(path + ".reason.txt", encoding="utf-8").read().splitlines()
            except OSError:
                continue
            if not lines or lines[0].strip() != f"Rejected on {iso}.":
                continue
            errors = [{"field": l.split(": ", 1)[0], "message": l.split(": ", 1)[-1]} for l in lines[1:] if l.strip()]
        out.append({"file": was, "errors": errors, "id": h.get("id") if isinstance(h, dict) else None,
                    "source_file": h.get("source_file") if isinstance(h, dict) else None,
                    "moved_to": os.path.relpath(path, root), "earlier_today": True})
    return out


def collect_handovers(root, run_date, days, stamp=True):
    """Validate every handover file. Returns (good, refused, notes). A file
    that fails is moved to _state/evidence/rejected/ (when `stamp` is on)."""
    good, refused, notes, seen, cache = [], [], [], {}, {}
    iso = run_date.isoformat()
    for path in sorted(glob.glob(os.path.join(root, "_state", "evidence", "items", "*.json"))):
        rel = os.path.relpath(path, root)
        try:
            raw = open(path, encoding="utf-8").read()
            h = json.loads(raw)
        except (OSError, ValueError) as e:
            refused.append(reject(root, path, [("(file)", f"not valid JSON: {e}")], iso, move=stamp))
            continue
        earlier = isinstance(h, dict) and h.get("collected") not in (None, iso)
        if earlier and isinstance(h.get("in_window"), bool):
            h["in_window"] = True            # carried: clear_leftovers kept it because it still is
        errors, warnings = validate_handover(h, root, run_date, days, cache)
        if isinstance(h, dict) and _text(h.get("id")):
            if h["id"] in seen:
                errors.append(("id", f"the same id is in {seen[h['id']]}: one item, one handover"))
            else:
                seen[h["id"]] = rel
        prefix = os.path.basename(path).split("--")[0]
        if isinstance(h, dict) and h.get("kind") in dl.KINDS and prefix != h["kind"]:
            warnings.append(("(file name)", f"should start with its kind, \"{h['kind']}--\""))
        for field, msg in warnings:
            notes.append(f"{rel}: {field}: {msg}")
        if errors:
            refused.append(reject(root, path, errors, iso, h, move=stamp))
            continue
        first = h.get("first_collected") or h.get("collected") or iso
        stamped = dict(h, collected=iso, first_collected=first, carried=first != iso)
        if stamp and stamped != json.loads(raw):
            with open(path, "w", encoding="utf-8") as f:
                json.dump(stamped, f, indent=1, ensure_ascii=False)
                f.write("\n")
        h = stamped
        good.append({"file": rel, "id": h["id"], "kind": h["kind"], "source": h["source"],
                     "title": h["title"], "date": h.get("date"), "in_window": h.get("in_window"),
                     "carried": h["carried"], "first_collected": h["first_collected"],
                     "source_file": h.get("source_file"), "send_to_a_friend": h.get("send_to_a_friend"),
                     "link_opens": h.get("link_opens"), "could_not_read": h.get("could_not_read")})
    return good, refused, notes


# ------------------------------------------------------------ new items ---

def file_date(path, text=None):
    """An item's date: the header's Date line, else the date its file name starts with."""
    if text is None:
        try:
            text = open(path, encoding="utf-8").read(6000)
        except OSError:
            text = ""
    m = re.search(r"^- \*\*Date:\*\*\s*(\d{4}-\d{2}-\d{2})", text.split("<!--/SUMMARY-->", 1)[-1], re.M)
    if m:
        return m.group(1)
    m = re.match(r"(\d{4}-\d{2}-\d{2})-", os.path.basename(path))
    return m.group(1) if m else None


def fetched_today(root, coll, run_iso):
    """Library files in a collection whose header says they were fetched on the
    run date: {source folder: [repo-relative paths]}. The date is read from
    inside the file, so this works on a machine that cloned the repo today."""
    out = {}
    base = os.path.join(root, "library", coll, "transcripts")
    for path in sorted(glob.glob(os.path.join(glob.escape(base), "*", "*.md"))):
        folder = os.path.basename(os.path.dirname(path))
        if folder.startswith("_"):
            continue
        try:
            head = open(path, encoding="utf-8").read(6000)
        except OSError:
            continue
        if re.search(r"^\s*[-*]?\s*\*\*Fetched:?\*\*:?\s*%s\b" % re.escape(run_iso),
                     head.split("<!--/SUMMARY-->", 1)[-1], re.M):
            out.setdefault(folder, []).append(os.path.relpath(path, root))
    return out


def has_block(root, rel):
    try:
        return "<!--SUMMARY-->" in open(os.path.join(root, rel), encoding="utf-8").read(4000)
    except OSError:
        return False


def read_optional(root, name, run_iso, notes):
    path = os.path.join(root, "_state", "evidence", name)
    if not os.path.exists(path):
        return None
    try:
        data = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError) as e:
        notes.append(f"_state/evidence/{name} could not be read ({e}); ignored")
        return None
    if not isinstance(data, dict) or data.get("date") != run_iso:
        notes.append(f"_state/evidence/{name} is not dated {run_iso} (it says "
                     f"{data.get('date') if isinstance(data, dict) else 'nothing'}); ignored as left over")
        return None
    return data


def extraction_of(root, rel):
    """complete, partial or None, from a report file's Extraction line."""
    try:
        head = open(os.path.join(root, rel), encoding="utf-8").read(6000)
    except OSError:
        return None
    m = re.search(r"^- \*\*Extraction:\*\*\s*([A-Za-z]+)", head, re.M)
    if not m:
        return None
    word = m.group(1).lower()
    return {"full": "complete"}.get(word, word) if word in ("full", "complete", "partial", "blocked") else None


# ------------------------------------------------------------------ main ---

def collect(root, run_date, rebuild=True, stamp=True, quiet=False):
    run_iso = run_date.isoformat()
    days = dl.window_days(root)
    start = run_date - datetime.timedelta(days=days)
    problems, notes = [], []
    sources = dl.load_sources(root)
    names = dl.source_names(sources)

    # 1. side files
    tsv = merge_tsv(root, problems)

    # 2. indexes
    index = {}
    if rebuild:
        for coll in dl.COLLECTIONS:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                r = build_index.build(coll, base=os.path.join(root, "library"),
                                      record=os.path.realpath(root) == os.path.realpath(dl.ROOT))
            index[coll] = {"items": r["items"], "missing": len(r["missing"]), "blocks": r["blocks"],
                           "warnings": r["warnings"], "missing_files": r["missing"][:40]}
            for w in r["warnings"]:
                problems.append({"source": f"{coll} index", "severity": "degraded", "what": w})

    # 3. handovers: drop what earlier runs left that can no longer be used, then check the rest
    cleared = cleared_so_far(root, run_iso, clear_leftovers(root, run_date, days) if stamp else [])
    good, refused, hnotes = collect_handovers(root, run_date, days, stamp)
    new, carried, aside, dropped_from = for_the_editor(root, run_date, days, good)
    refused += rejected_earlier_today(root, run_date.isoformat(), {r["file"] for r in refused})
    notes += hnotes
    by_file = {h["source_file"]: h for h in good if h.get("source_file")}
    for h in good:                                # a handover may point at a file it could not read
        if h.get("could_not_read") and h.get("id") and not h.get("source_file"):
            for coll in dl.COLLECTIONS:
                guess = f"library/{coll}/transcripts/{h['id']}"
                if os.path.isfile(os.path.join(root, guess)):
                    by_file[guess] = h
    refused_files = {r["source_file"] for r in refused if r.get("source_file")}
    for r in refused:                             # logged here, so a rejection is never silent
        if stamp and not r.get("earlier_today"):
            dl.log_row(os.path.basename(r["file"]), "Handover rejected and left out of this week's "
                       "evidence: " + "; ".join(f"{e['field']}: {e['message']}" for e in r["errors"])[:400]
                       + (f" Moved to {r['moved_to']}." if r.get("moved_to") else ""),
                       severity="degraded", phase="2c collect", date=run_iso, root=root)

    # 4. what is new
    fetch = {}
    try:
        fetch = json.load(open(os.path.join(root, "_state", "fetch-summary.json"), encoding="utf-8"))
    except (OSError, ValueError):
        problems.append({"source": "fetch", "severity": "blocked",
                         "what": "_state/fetch-summary.json is missing or unreadable: "
                                 "scripts/fetch_all.py has not run"})
    if fetch and fetch.get("date") != run_iso:
        problems.append({"source": "fetch", "severity": "blocked",
                         "what": f"_state/fetch-summary.json is dated {fetch.get('date')}, not {run_iso}: "
                                 f"scripts/fetch_all.py has not run today"})
        fetch = {}
    collections = {c: {n: 0 for n in names.get(c, [])} for c in ("podcasts", "tech", "newsletters")}
    collections.update({"reports": {}, "news": {}})
    new_files = {c: [] for c in collections}
    for show in fetch.get("shows", []):
        coll = show.get("collection")
        kept = [p for p in show.get("saved_files", []) if os.path.isfile(os.path.join(root, p))]
        if coll in collections:
            collections[coll][show.get("name")] = len(kept)
            new_files[coll] += kept
    for coll in ("newsletters", "reports", "news"):
        for folder, paths in fetched_today(root, coll, run_iso).items():
            collections[coll][folder] = len(paths)
            new_files[coll] += paths
    featured = {r["item_id"] for r in dl.read_featured_log(root)}

    # files that still need a reader
    unsummarised = {"in_window": [], "archive": []}
    no_handover = []
    # today's new episodes, plus any in-window episode an earlier run saved and
    # never read (scripts/fetch_all.py lists those under read_now)
    to_read = list(new_files["podcasts"]) + list(new_files["tech"])
    to_read += [p for p in (fetch.get("read_now") or []) if p not in to_read
                and os.path.isfile(os.path.join(root, p))]
    for p in to_read:
        d = file_date(os.path.join(root, p))
        inside = bool(d) and start.isoformat() <= d <= run_iso
        unreadable = bool((by_file.get(p) or {}).get("could_not_read"))
        if not has_block(root, p) and not unreadable:
            unsummarised["in_window" if inside else "archive"].append(p)
        if inside and p not in by_file and p not in refused_files:
            no_handover.append(p)
    for coll in ("newsletters", "reports", "news"):
        for p in new_files[coll]:
            d = file_date(os.path.join(root, p))
            iid = p.replace("\\", "/").split("/transcripts/")[-1]
            if d and start.isoformat() <= d <= run_iso and p not in by_file \
                    and p not in refused_files and iid not in featured:
                notes.append(f"{p}: fetched today and dated in the window, but no handover points "
                             f"at it, so the editor will not see it")
    adhoc_missing = (index.get("adhoc") or {}).get("missing_files", [])
    for rel in adhoc_missing:
        unsummarised["in_window"].append(f"library/adhoc/transcripts/{rel}")

    # what the gather helpers logged
    gather = {}
    rows = dl.read_run_log(root, run_iso)
    for name in GATHER_ROWS:
        hit = [r for r in rows if r["source"].strip().lower() == name.lower()
               and r["what"].strip().lower().startswith("ran")]
        gather[name] = hit[-1]["what"] if hit else None
        if not hit:
            problems.append({"source": name, "severity": "degraded",
                             "what": f"no \"ran:\" row in the run log for {name} today. That job did "
                                     f"not run, or did not finish. It is not the same as a quiet week"})
    sweep = read_optional(root, "sweep.json", run_iso, notes)
    rep_in = read_optional(root, "reports.json", run_iso, notes)

    # reports: complete, partial, blocked
    reports = []
    if rep_in and isinstance(rep_in.get("reports"), list):
        for r in rep_in["reports"]:
            if isinstance(r, dict) and r.get("name"):
                word = str(r.get("extraction", "")).lower()
                reports.append({"name": r["name"], "extraction": {"full": "complete"}.get(word, word),
                                "url": r.get("url"), "path": r.get("path"), "reason": r.get("reason")})
    else:
        for p in new_files["reports"]:
            h = by_file.get(p)
            reports.append({"name": (h or {}).get("title") or os.path.basename(p)[11:-3].replace("-", " "),
                            "source": os.path.basename(os.path.dirname(p)),
                            "extraction": extraction_of(root, p) or "not stated", "path": p})
    counts = {w: sum(1 for r in reports if r["extraction"] == w) for w in ("complete", "partial", "blocked")}
    m = re.search(r"(\d+)\s+blocked", gather.get("reports") or "")
    if m and int(m.group(1)) > counts["blocked"]:
        counts["blocked"] = int(m.group(1))       # a blocked report leaves no file, only the log row
    to_grab = rep_in.get("to_grab") if rep_in and isinstance(rep_in.get("to_grab"), list) else None
    if to_grab is not None:
        lines = [f"# Reports to fetch by hand ({run_iso})", "",
                 "Written by scripts/collect_evidence.py from the reports helper's list. "
                 "Drop a file in library/reports/_inbox/ and the next run takes it in.", ""]
        for g in to_grab:
            if isinstance(g, dict) and g.get("name"):
                lines.append(f"- {g['name']}" + (f": {g['url']}" if g.get("url") else "")
                             + (f" ({g['reason']})" if g.get("reason") else ""))
        with open(os.path.join(root, "_state", "to-grab.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

    for r in refused:
        problems.append({"source": r["file"], "severity": "degraded",
                         "what": "handover rejected: " + "; ".join(
                             f"{e['field']}: {e['message']}" for e in r["errors"])[:600]})
    for p in unsummarised["in_window"]:
        problems.append({"source": p, "severity": "degraded",
                         "what": "saved this run, dated in the window, and has no summary block"})
    for p in no_handover:
        problems.append({"source": p, "severity": "degraded",
                         "what": "saved this run, dated in the window, and has no handover, so the "
                                 "editor will not see it"})
    for p in fetch.get("problems", []) if fetch else []:
        problems.append({"source": p.get("source", "fetch"), "severity": p.get("severity", "degraded"),
                         "what": p.get("what", "")})

    nothing_new = sorted(n for c in ("podcasts", "tech", "newsletters")
                         for n, v in collections[c].items() if not v)
    run = dl.read_run(root)
    report = {
        "date": run_iso,
        "collected_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "run_opened": run.get("run_date"),
        "window": {"from": start.isoformat(), "to": run_iso},
        "collections": collections,
        "new_files": new_files,
        "handovers": good,
        "refused_handovers": refused,
        "handovers_new": new,
        "handovers_carried": carried,
        "handovers_cleared": cleared,
        "handovers_set_aside": aside,
        "handovers_dropped_from": dropped_from,
        "cleared_handovers": cleared,                 # the same list, under its older name
        "index": {c: {k: v for k, v in d.items() if k != "missing_files"} for c, d in index.items()},
        "sources_with_nothing_new": nothing_new,
        "unsummarised": unsummarised,
        "no_handover": no_handover,
        "tsv": tsv,
        "fetch_ran": bool(fetch),
        "gather_log": gather,
        "launches_swept": bool(gather.get("launch sweep") or sweep),
        "launch_sweep": sweep,
        "reports": reports,
        "report_counts": counts,
        "to_grab": len(to_grab) if to_grab is not None else None,
        "notes": notes,
        "problems": problems,
    }
    path = os.path.join(root, "_state", "run-report.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return report


def show(report):
    """Print what was collected and what the main thread should do about it.
    Returns the number of things to act on."""
    c = report["collections"]
    total = lambda d: sum(d.values())
    print(f"Collected for {report['date']} (window {report['window']['from']} to {report['window']['to']}).")
    t = report["tsv"]
    print(f"  TSV side files: {t['side_files']} read, {t['added']} lines added, {t['updated']} updated, "
          f"{t['unchanged']} already there, {t['refused']} refused.")
    if report["index"]:
        print("  Indexes: " + ", ".join(
            f"{k} {v['items']}" + (f" ({v['missing']} with no index line)" if v["missing"] else "")
            for k, v in report["index"].items()) + ".")
    print(f"  New this run: podcasts {total(c['podcasts'])}, tech {total(c['tech'])}, newsletters "
          f"{total(c['newsletters'])}, reports {total(c['reports'])}, launches and news {total(c['news'])}.")
    inw = sum(1 for h in report["handovers"] if h.get("in_window"))
    carried = sum(1 for h in report["handovers"] if h.get("carried"))
    print(f"  Handovers: {len(report['handovers'])} accepted ({inw} in the window, {carried} carried "
          f"over from earlier weeks), {len(report['refused_handovers'])} rejected.")
    new, old = report.get("handovers_new") or [], report.get("handovers_carried") or []
    gone, aside = report.get("handovers_cleared") or [], report.get("handovers_set_aside") or []
    again = sum(1 for h in old if h.get("dropped_before"))
    print(f"  New handovers: {len(new)}, written this run (handovers_new in the run report). "
          f"The editor reads each in full.")
    print(f"  Carried handovers: {len(old)}, from earlier weeks and still able to run (handovers_carried)"
          + (f"; the editor left {again} of them out last time" if again else "")
          + ". The editor reads one line each.")
    # by reason, not by file: the list is in the run report, and preflight printed its own
    whys = [re.sub(r"(featured from) .*", r"\1 the same source", str(c.get("why"))) for c in gone]
    print(f"  Cleared handovers: {len(gone)}, deleted because the item can never run (handovers_cleared)"
          + (": " + ", ".join(f"{whys.count(w)} {w}" for w in dict.fromkeys(whys)) if gone else "") + ".")
    if aside:
        print(f"  Set aside: {len(aside)} kept on file but not for the editor (handovers_set_aside): "
              + "; ".join(f"{os.path.basename(h['file'])} ({h['why']})" for h in aside[:6])
              + (f"; and {len(aside) - 6} more" if len(aside) > 6 else "") + ".")
    for name, text in report["gather_log"].items():
        print(f"  {name}: {text if text else 'NO ROW LOGGED TODAY'}")
    if report["unsummarised"]["archive"]:
        print(f"  Archive reading still to do (step 8): {len(report['unsummarised']['archive'])} file(s) "
              f"outside the window with no summary block:")
        for p in report["unsummarised"]["archive"]:
            print(f"    {p}")
    for n in report["notes"]:
        print(f"  note: {n}")
    todo = 0
    for r in report["refused_handovers"]:
        todo += 1
        print(f"\nREJECTED {r['file']}" + (f"\n  moved to {r['moved_to']}, and logged" if r.get("moved_to") else ""))
        for e in r["errors"]:
            print(f"  {e['field']}: {e['message']}")
        print("  Resume the helper that wrote it, once, with the lines above: it writes the handover again "
              "under the same name in _state/evidence/items/. Never mend a handover yourself. If it is "
              "rejected again, leave it: the item is out of this week's edition and the report says so.")
    for p in report["unsummarised"]["in_window"]:
        todo += 1
        print(f"\nNO SUMMARY {p}\n  Dated in the window and unread. Give it to a new digest-reader. If it "
              f"cannot be read, its handover says so in could_not_read, or log it:\n"
              f"  python3 scripts/log_decision.py --problem \"{os.path.basename(p)}\" \"<why it could not be read>\"")
    for p in report["no_handover"]:
        if p in report["unsummarised"]["in_window"]:
            continue
        todo += 1
        print(f"\nNO HANDOVER {p}\n  Dated in the window, but no handover points at it, so the editor will "
              f"not see it. Give it to a new digest-reader, or log why not:\n"
              f"  python3 scripts/log_decision.py --problem \"{os.path.basename(p)}\" \"<why>\"")
    for name, text in report["gather_log"].items():
        if not text:
            todo += 1
            print(f"\nNO ROW from {name}\n  That helper did not finish. Start it once more. If it fails "
                  f"again, log it and go on without it:\n"
                  f"  python3 scripts/log_decision.py --problem \"{name}\" \"<what went wrong>\"")
    if not report.get("fetch_ran"):
        todo += 1
        print("\nNO FETCH TODAY\n  _state/fetch-summary.json is missing or from another day. Run "
              "python3 scripts/fetch_all.py, then this again.")
    others = [p for p in report["problems"] if not p["what"].startswith(("handover rejected", "saved this run"))
              and "\"ran:\" row" not in p["what"] and p.get("source") != "fetch"]
    if others:
        print("\nProblems recorded in _state/run-report.json:")
        for p in others:
            print(f"  [{p['severity']}] {p['source']}: {p['what'][:220]}")
    print("\nWritten to _state/run-report.json." + ("" if todo else " Nothing rejected, nothing unread.")
          + (" None of the above stops the edition: act on each once, then go on." if todo else ""))
    return todo


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--date", default=None, help="override today, YYYY-MM-DD (tests)")
    ap.add_argument("--root", default=dl.ROOT, help="repo root (tests)")
    ap.add_argument("--no-index", action="store_true", help="skip rebuilding the indexes")
    a = ap.parse_args()
    run_date = dl.today(a.date)
    try:
        report = collect(a.root, run_date, rebuild=not a.no_index)
    except dl.ConfigError as e:
        print(f"collect_evidence: {e}")
        sys.exit(2)
    show(report)
    if os.path.realpath(a.root) == os.path.realpath(dl.ROOT) and not a.date:
        runlog.record("collect", handovers=len(report["handovers"]), refused=len(report["refused_handovers"]),
                      unsummarised=len(report["unsummarised"]["in_window"]),
                      archive_unread=len(report["unsummarised"]["archive"]),
                      no_handover=len(report["no_handover"]))
    # A bad source never stops the edition, so a rejected handover or an unread
    # file is not a failure here. Only having nothing at all to collect is.
    nothing = not report.get("fetch_ran") and not report["handovers"] \
        and not any(report["gather_log"].values())
    if nothing:
        print("\nNothing at all could be collected: no fetch today, no gather helper logged a row and "
              "there is no usable handover. The gathering steps have not run.")
    sys.exit(1 if nothing else 0)


if __name__ == "__main__":
    main()
