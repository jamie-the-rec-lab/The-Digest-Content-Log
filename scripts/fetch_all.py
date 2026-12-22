#!/usr/bin/env python3
"""
Fetch every podcast and tech show in config/sources.yaml. Step 1 of the run.

    python3 scripts/fetch_all.py              fetch everything
    python3 scripts/fetch_all.py --dry-run    list what it would call, fetch nothing
    python3 scripts/fetch_all.py --only "Brainfood" [--only "How I AI"]

For each show it runs scripts/fetch_transcripts.py once per address in config
(a show with a Videos tab and a Live tab has two), with that show's cutoff and
destination, and pauses a few seconds between shows so the supplier is never
hammered. Then:

  * a show whose listing was full and held nothing already saved is run again
    at the feed's ceiling of 15, because there may be more behind the first ten
  * a show whose listing failed, or which had a transcript fail, for a reason
    that waiting might fix (a timeout, a server error, an unreachable host) is
    parked and tried once more at the end: two tries in all, never more.
    Anything still failing is left for next week. A rate limit, a key or plan
    problem, a missing feed, an episode with no captions and anything
    unavailable for good are never tried again.

It prints one table and writes it to _state/fetch-summary.json: per show, how
many episodes were saved (with their file paths), already held, skipped as
duplicates, failed and pending. Problems go to _state/RUN_LOG.tsv. Running it
again the same day adds to that day's summary; it never forgets what an earlier
pass saved.

It ends with the reading lists, also in the summary:
  read_now    episodes for digest-reader helpers now: today's new episodes
              dated inside the 8 week window, plus any episode in the window
              that could still be featured (not featured, and not older than
              the newest one already featured from its show) and has no summary
              block or no handover. An episode whose handover is already in
              _state/evidence/items/ (carried over, or marked could_not_read)
              is never listed, nor is one whose handover was rejected.
  read_later  today's new episodes dated outside the window, read once the
              edition is proposed
  hand_to_gatherers
              newsletter issues and reports in the window that could still be
              featured and have no handover. Their gather helper can write one
              from the library file. Normally empty; it matters in the week
              after an edition is closed without merging.

Exit 0 when the fetch ran, even if some shows failed (a failed fetch never
stops the run). Exit 1 when no show at all could be listed. Exit 2 when
config/sources.yaml cannot be read.
"""

import argparse
import datetime
import glob
import json
import re
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import digestlib as dl
import fetch_transcripts as ft
import runlog

SUMMARY = os.path.join(dl.STATE, "fetch-summary.json")
PAUSE_BETWEEN_SHOWS = 5      # seconds
SWEEP_WAIT = 60              # seconds before the parked shows are tried again


def one_pass(show, url, limit):
    """Run the fetcher for one address, each request made once: the sweep at
    the end is the second try. Returns (result dict, problem or None)."""
    try:
        res = ft.fetch_show(url, show["name"], show["destination"], show["cutoff"], str(limit),
                            attempts=1)
        return res, None
    except ft.DestinationError as e:
        return None, ("refused", str(e))
    except ft.ListingError as e:
        return None, ("listing failed" if ft.listing_worth_retrying(e) else "listing refused", str(e))
    except Exception as e:                      # one show must never stop the others
        runlog.record("fetch", source=show["name"], outcome="crashed", detail=repr(e)[:200])
        return None, ("crashed", repr(e))


def fetch_show(show, pause):
    """All addresses of one show, with the rerun at the ceiling. Returns the
    show's entry for the summary plus the addresses to park for the sweep."""
    entry = {"name": show["name"], "collection": show["collection"], "status": "ok",
             "saved": 0, "skipped": 0, "duplicates": 0, "failed": 0, "pending": 0,
             "saved_files": [], "teaser_files": [], "duplicate_detail": [],
             "failed_detail": [], "pending_detail": [], "reran_at_ceiling": False,
             "swept": False, "more_beyond_feed": False, "notes": []}
    parked = []
    for n, url in enumerate(show["urls"]):
        if n:
            time.sleep(pause)
        res, problem = one_pass(show, url, ft.SCAN_LIMIT)
        if res and res["hit_limit"] and res["scan_limit"] < ft.SCAN_CEILING:
            print(f"{show['name']}: nothing in the first {res['scan_limit']} was already held, "
                  f"running again at the ceiling of {ft.SCAN_CEILING}")
            entry["reran_at_ceiling"] = True
            time.sleep(pause)
            again, problem2 = one_pass(show, url, ft.SCAN_CEILING)
            if again:
                again["saved"] = res["saved"] + again["saved"]
                again["teasers"] = res["teasers"] + again["teasers"]
                again["duplicates"] = res["duplicates"] + again["duplicates"]
                again["skipped"] = 0        # the second pass re-counts what the first one saved
                res = again
            else:
                problem = problem2
        absorb(entry, url, res, problem, first=True)
        if problem and problem[0] in ("listing failed", "crashed"):
            parked.append(url)
        elif res and any(f.get("retry") for f in res["failed"]):
            parked.append(url)
    return entry, parked


def absorb(entry, url, res, problem, first):
    """Fold one pass into the show's entry. Saved files and duplicates add up
    across passes; failed and pending always reflect the latest pass."""
    per_url = entry.setdefault("_urls", {})
    if problem:
        per_url[url] = {"problem": problem, "failed": [], "pending": [], "hit": False}
    else:
        for p in res["saved"]:
            if p not in entry["saved_files"]:
                entry["saved_files"].append(p)
        for p in res["teasers"]:
            if p not in entry["teaser_files"]:
                entry["teaser_files"].append(p)
        seen = {d["id"] for d in entry["duplicate_detail"]}
        entry["duplicate_detail"] += [d for d in res["duplicates"] if d["id"] not in seen]
        if first:
            entry["skipped"] += res["skipped"]
        per_url[url] = {"problem": None, "failed": res["failed"], "pending": res["pending"],
                        "hit": res["hit_limit"], "empty": res["outcome"] == "listed_empty"}
    # rebuild the latest-pass fields from every address
    entry["failed_detail"] = [f for u in per_url.values() for f in u["failed"]]
    entry["pending_detail"] = [p for u in per_url.values() for p in u["pending"]]
    problems = [u["problem"] for u in per_url.values() if u["problem"]]
    entry["more_beyond_feed"] = any(u.get("hit") for u in per_url.values())
    if problems:
        kinds = sorted({p[0] for p in problems})
        entry["status"] = " and ".join(kinds) + (" (one address of %d)" % len(per_url)
                                                 if len(problems) < len(per_url) else "")
        entry["notes"] = [p[1][:200] for p in problems]
    elif per_url and all(u.get("empty") for u in per_url.values()):
        entry["status"] = "feed empty"
        entry["notes"] = ["the feed read cleanly and listed nothing: likely a renamed or private channel"]
    else:
        entry["status"] = "ok"
        entry["notes"] = []
    for key, detail in (("saved", "saved_files"), ("duplicates", "duplicate_detail"),
                        ("failed", "failed_detail"), ("pending", "pending_detail")):
        entry[key] = len(entry[detail])


def merge_previous(entries, today_iso):
    """Running twice in a day must not lose what the first pass saved."""
    try:
        old = json.load(open(SUMMARY, encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return entries
    if old.get("date") != today_iso or old.get("dry_run"):
        return entries
    by_name = {e["name"]: e for e in entries}
    out = []
    for prev in old.get("shows", []):
        cur = by_name.pop(prev.get("name"), None)
        if cur is None:
            out.append(prev)                     # not fetched this time (--only), keep as it was
            continue
        for key in ("saved_files", "teaser_files"):
            for p in prev.get(key, []):
                if p not in cur[key] and os.path.exists(os.path.join(dl.ROOT, p)):
                    cur[key].insert(0, p)
        seen = {d["id"] for d in cur["duplicate_detail"]}
        cur["duplicate_detail"] += [d for d in prev.get("duplicate_detail", []) if d["id"] not in seen]
        cur["saved"], cur["duplicates"] = len(cur["saved_files"]), len(cur["duplicate_detail"])
        cur["skipped"] = max(0, cur["skipped"] - len([p for p in prev.get("saved_files", [])
                                                      if p in cur["saved_files"]]))
        cur["reran_at_ceiling"] = cur["reran_at_ceiling"] or prev.get("reran_at_ceiling", False)
        out.append(cur)
    return out + list(by_name.values())


def reading_lists(entries, today, root=None):
    """(read_now, of which left by earlier runs, read_later, hand_to_gatherers):
    repo-relative paths of library files that still need a reader."""
    root = root or dl.ROOT
    iso = today.isoformat()
    start = (today - datetime.timedelta(days=dl.window_days(root))).isoformat()

    def unread(rel):
        try:
            return "<!--SUMMARY-->" not in open(os.path.join(root, rel), encoding="utf-8").read(4000)
        except OSError:
            return False

    def dated(rel):
        m = re.match(r"(\d{4}-\d{2}-\d{2})-", os.path.basename(rel))
        return m.group(1) if m else ""

    # files somebody has already dealt with: a handover exists, or one was rejected
    handled = set()
    for sub in ("items", "rejected"):
        for path in glob.glob(os.path.join(root, "_state", "evidence", sub, "*.json")):
            try:
                h = json.load(open(path, encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if isinstance(h, dict) and isinstance(h.get("source_file"), str):
                handled.add(h["source_file"].replace("\\", "/"))
    rows = dl.read_featured_log(root)
    featured = {r["item_id"] for r in rows}
    newest = {}                       # folder -> date of its newest featured item
    for r in rows:
        m = re.match(r"([^/]+)/(\d{4}-\d{2}-\d{2})-", r["item_id"])
        if m and not re.match(r"https?:", r["item_id"]) and m.group(2) > newest.get(m.group(1), ""):
            newest[m.group(1)] = m.group(2)

    def candidates(colls):
        """In the window, could still be featured, and nobody has dealt with it."""
        out = []
        for coll in colls:
            base = os.path.join(root, "library", coll, "transcripts")
            for path in sorted(glob.glob(os.path.join(glob.escape(base), "*", "*.md"))):
                rel = os.path.relpath(path, root).replace("\\", "/")
                folder = os.path.basename(os.path.dirname(path))
                d = dated(rel)
                if folder.startswith("_") or not (start <= d <= iso) or rel in handled:
                    continue
                if f"{folder}/{os.path.basename(path)}" in featured or d < newest.get(folder, ""):
                    continue
                out.append(rel)
        return out

    saved = [p for e in entries for p in e.get("saved_files", [])]
    now = [p for p in saved if start <= dated(p) <= iso and p not in handled]
    later = [p for p in saved if unread(p) and not (start <= dated(p) <= iso)]
    older = [p for p in candidates(("podcasts", "tech", "adhoc")) if p not in saved]
    return now + older, older, later, candidates(("newsletters", "reports"))


def table(entries):
    w = max([len(e["name"]) for e in entries] + [4])
    lines = [f"{'Show':<{w}}  saved  held  dupes  failed  pending  status",
             f"{'-' * w}  -----  ----  -----  ------  -------  ------"]
    for e in entries:
        extra = []
        if e["reran_at_ceiling"]:
            extra.append("reran at 15")
        if e["swept"]:
            extra.append("swept")
        if e["more_beyond_feed"]:
            extra.append("MORE MAY EXIST BEYOND THE FEED")
        lines.append(f"{e['name']:<{w}}  {e['saved']:>5}  {e['skipped']:>4}  {e['duplicates']:>5}  "
                     f"{e['failed']:>6}  {e['pending']:>7}  {e['status']}"
                     + (" (" + ", ".join(extra) + ")" if extra else ""))
    t = {k: sum(e[k] for e in entries) for k in ("saved", "skipped", "duplicates", "failed", "pending")}
    lines.append(f"{'-' * w}  -----  ----  -----  ------  -------")
    lines.append(f"{'Total':<{w}}  {t['saved']:>5}  {t['skipped']:>4}  {t['duplicates']:>5}  "
                 f"{t['failed']:>6}  {t['pending']:>7}")
    return "\n".join(lines), t


def log_problems(entries, today_iso):
    problems = []

    def add(source, what, severity):
        problems.append({"source": source, "what": what, "severity": severity})
        dl.log_row(source, what, severity=severity, phase="1 fetch", date=today_iso)

    for e in entries:
        if e["status"].startswith("refused"):
            add(e["name"], "The fetch was refused: its destination in config/sources.yaml is not "
                "one of the six library collections, so nothing was saved. " + "; ".join(e["notes"]),
                "blocked")
        elif e["status"] != "ok" and e["status"] != "feed empty":
            add(e["name"], f"Could not be fetched this run ({e['status']}), after one more try at "
                f"the end. It is tried again next week. " + "; ".join(e["notes"]), "degraded")
        elif e["status"] == "feed empty":
            add(e["name"], "The feed read cleanly and listed nothing. Likely a renamed or private "
                "channel: check its address in config/sources.yaml.", "degraded")
        if e["failed"]:
            gone = [f for f in e["failed_detail"] if f.get("permanent")]
            add(e["name"], "%d episode(s) had no transcript from TranscriptAPI%s: %s. %s"
                % (e["failed"], " (%d unavailable for good)" % len(gone) if gone else "",
                   "; ".join(f"{f['title'][:60]} ({f['id']}: {f['detail'][:60]})"
                             for f in e["failed_detail"][:4]),
                   "Tried again next week, inside the 8 week window."), "degraded")
        if e["pending"]:
            add(e["name"], "%d episode(s) released in the last day had no captions yet, picked up "
                "next week: %s" % (e["pending"], "; ".join(p["title"][:60] for p in e["pending_detail"][:4])),
                "noted")
        if e["more_beyond_feed"]:
            add(e["name"], "Nothing in the feed's newest %d episodes was already held, so older "
                "episodes may be missing. The feed cannot go further back; a deeper backfill "
                "is a separate, deliberate job." % ft.SCAN_CEILING, "degraded")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dry-run", action="store_true", help="list the calls, fetch nothing")
    ap.add_argument("--only", action="append", default=[], metavar="SHOW",
                    help="fetch only this show (repeatable)")
    ap.add_argument("--pause", type=float, default=PAUSE_BETWEEN_SHOWS,
                    help="seconds between shows (default %(default)s)")
    ap.add_argument("--sweep-wait", type=float, default=SWEEP_WAIT,
                    help="seconds to wait before retrying parked shows (default %(default)s)")
    ap.add_argument("--date", default=None, help="override today, YYYY-MM-DD (tests)")
    a = ap.parse_args()

    try:
        shows = dl.shows(dl.load_sources())
    except dl.ConfigError as e:
        print(f"fetch_all: {e}")
        sys.exit(2)
    if a.only:
        unknown = [n for n in a.only if n not in [s["name"] for s in shows]]
        if unknown:
            print("fetch_all: not in config/sources.yaml: " + ", ".join(unknown))
            sys.exit(2)
        shows = [s for s in shows if s["name"] in a.only]

    if a.dry_run:
        print(f"Dry run. {len(shows)} shows, {sum(len(s['urls']) for s in shows)} addresses. "
              f"Nothing is fetched or written.\n")
        for s in shows:
            for url in s["urls"]:
                print(f'python3 scripts/fetch_transcripts.py "{url}" "{s["name"]}" '
                      f'{s["destination"]} {s["cutoff"] or "-"} {ft.SCAN_LIMIT}')
        print(f"\nThen: rerun at {ft.SCAN_CEILING} any show where nothing listed was already held, "
              f"and try each failed show once more at the end.")
        return

    today_iso = dl.today(a.date).isoformat()
    started = datetime.datetime.now().isoformat(timespec="seconds")
    entries, parked = [], []
    for i, show in enumerate(shows):
        if i:
            time.sleep(a.pause)
        if not show["urls"]:
            entries.append({"name": show["name"], "collection": show["collection"],
                            "status": "refused", "saved": 0, "skipped": 0, "duplicates": 0,
                            "failed": 0, "pending": 0, "saved_files": [], "teaser_files": [],
                            "duplicate_detail": [], "failed_detail": [], "pending_detail": [],
                            "reran_at_ceiling": False, "swept": False, "more_beyond_feed": False,
                            "notes": ["no url in config/sources.yaml"]})
            continue
        entry, urls = fetch_show(show, a.pause)
        entries.append(entry)
        parked += [(show, entry, u) for u in urls]

    if parked:
        print(f"\nSweep: {len(parked)} address(es) parked, trying each once more "
              f"after {a.sweep_wait:.0f}s.")
        time.sleep(a.sweep_wait)
        for n, (show, entry, url) in enumerate(parked):
            if n:
                time.sleep(a.pause)
            res, problem = one_pass(show, url, ft.SCAN_LIMIT)
            entry["swept"] = True
            absorb(entry, url, res, problem, first=False)

    for e in entries:
        e.pop("_urls", None)
    entries = merge_previous(entries, today_iso)
    text, totals = table(entries)
    problems = log_problems(entries, today_iso)
    read_now, older, read_later, gatherers = reading_lists(entries, dl.today(a.date))
    out = {"date": today_iso, "started": started,
           "finished": datetime.datetime.now().isoformat(timespec="seconds"),
           "shows": entries, "totals": totals, "problems": problems,
           "read_now": read_now, "read_now_left_by_earlier_runs": older, "read_later": read_later,
           "hand_to_gatherers": gatherers}
    os.makedirs(dl.STATE, exist_ok=True)
    with open(SUMMARY, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    runlog.record("fetch_all", shows=len(entries), **totals)
    print("\n" + text)
    print(f"\nRead now (step 2): {len(read_now)} episode(s) for digest-reader helpers"
          + (f", {len(older)} of them from earlier weeks: still in the window, never featured, "
             f"and with no summary block or no handover" if older else "") + ".")
    for p in read_now:
        print(f"  {p}")
    print(f"Read at step 8: {len(read_later)} new file(s) dated outside the window.")
    for p in read_later:
        print(f"  {p}")
    if gatherers:
        print(f"For the gather helpers (step 2b): {len(gatherers)} newsletter issue(s) and report(s) in "
              f"the window have no handover. Give each helper its paths: it writes the handover "
              f"from the library file, without fetching again.")
        for p in gatherers:
            print(f"  {p}")
    print(f"\nWritten to {os.path.relpath(SUMMARY, dl.ROOT)}."
          + (f" {len(problems)} problem(s) logged to _state/RUN_LOG.tsv." if problems else ""))
    if entries and all(e["status"] not in ("ok", "feed empty") for e in entries):
        print("No show could be fetched at all. Check the network before going on.")
        sys.exit(1)


if __name__ == "__main__":
    main()
