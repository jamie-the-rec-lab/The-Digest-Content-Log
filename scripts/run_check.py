#!/usr/bin/env python3
"""
Did the run actually do what a run does?

Every other check looks at the page. This looks at the RUN: the state the repo
should be in once each step has happened. It catches a step quietly not
happening, which no check of the page ever will, because an edition built from
last week's material looks perfectly fine.

    python3 scripts/run_check.py --pre    before building and proposing (step 6)
    python3 scripts/run_check.py          at the end, after archive reading (step 8)

It never trusts a file's modification time: on a machine that cloned the repo
today every file is dated today. It reads the dates written inside the files.

What it checks:
  * the run was opened today (_state/run.json, written by preflight.py)
  * the fetch ran today and covered every show in config (_state/fetch-summary.json)
  * the collect ran today, no handover was refused, every handover file present
    was collected today (one carried over from an earlier week is restamped by
    the collect, so it counts), and each gather helper logged its "ran:" row
  * every index was rebuilt today, with no warnings
  * every episode saved today has its summary block; before proposing, only
    those dated in the window must have one (and a handover), the rest are
    read at step 8
  * unless last week's edition is still waiting, so none is due: the edition is
    dated today, both check scripts passed on the edition exactly as it now
    stands, and each of the four reviewers has a findings file with no "must"
    left open (a "must" in a reviewer's last round is open unless the editor's
    answer to that round was to cut the line)
  * without --pre: the edition was recorded. The public copy and links were
    checked, digest/version.txt holds the version, the archive copies exist,
    _state/pending-review.json names it, and every item on the page has its
    row in digest/featured-log.tsv

Exit 0 clean, exit 1 if something did not happen. It changes no file.
"""

import argparse
import datetime
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import digestlib as dl
import runlog


def read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def events_for(root, iso):
    """Run events recorded on the run date. Read straight from the file so a
    test can point at a copy."""
    out = []
    try:
        for line in open(os.path.join(root, "_state", "run-events.jsonl"), encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if str(e.get("at", "")).startswith(iso):
                out.append(e)
    except OSError:
        pass
    return out


def review_state(root):
    """What the review folder says. Returns a dict:
    {reviewers: {name: {rounds, findings, must, should, open_must: [ids]}},
     missing: [names], rounds, responses: {fixed, cut, declined},
     unanswered: [ids], scripts: {name: {pass, must, should, sha256, public, links}}}"""
    rdir = os.path.join(root, "_state", "review")
    responses, counts = {}, {"fixed": 0, "cut": 0, "declined": 0}
    for path in glob.glob(os.path.join(rdir, "response-r*.json")):
        m = re.search(r"response-r(\d+)\.json$", path)
        data = read_json(path)
        rows = data if isinstance(data, list) else (data or {}).get("responses") or []
        for r in rows:
            if isinstance(r, dict) and r.get("id"):
                responses.setdefault(int(m.group(1)), {})[r["id"]] = r.get("action")
                if r.get("action") in counts:
                    counts[r["action"]] += 1
    reviewers, missing, rounds, unanswered = {}, [], 0, []
    for name in dl.REVIEWERS:
        files = {}
        for path in glob.glob(os.path.join(rdir, f"{name}-r*.json")):
            m = re.search(r"-r(\d+)\.json$", path)
            data = read_json(path)
            if m and isinstance(data, dict):
                files[int(m.group(1))] = data
        if not files:
            missing.append(name)
            continue
        last = max(files)
        rounds = max(rounds, last)
        found = {}
        for rnd in sorted(files):
            for f in files[rnd].get("findings") or []:
                if not isinstance(f, dict):
                    continue
                found[f.get("id") or f"{name}:{rnd}:{len(found)}"] = f.get("severity")
                if rnd in responses and f.get("id") not in responses[rnd] and f.get("severity") == "must":
                    unanswered.append(f.get("id"))
        open_must = [f.get("id") or "?" for f in files[last].get("findings") or []
                     if isinstance(f, dict) and f.get("severity") == "must"
                     and responses.get(last, {}).get(f.get("id")) != "cut"]
        reviewers[name] = {"rounds": last, "findings": len(found),
                           "must": sum(1 for s in found.values() if s == "must"),
                           "should": sum(1 for s in found.values() if s != "must"),
                           "open_must": open_must}
    scripts = {}
    for key in ("scripts-quotes", "scripts-page"):
        data = read_json(os.path.join(rdir, key + ".json"))
        if isinstance(data, dict):
            fs = [f for f in data.get("findings") or [] if isinstance(f, dict)]
            musts = [f for f in fs if f.get("severity") == "must"]
            scripts[key] = {"pass": not musts, "must": len(musts), "should": len(fs) - len(musts),
                            "sha256": (data.get("edition") or {}).get("sha256"),
                            "public": data.get("public"), "links": bool(data.get("links_checked"))}
    return {"reviewers": reviewers, "missing": missing, "rounds": rounds, "responses": counts,
            "unanswered": unanswered, "scripts": scripts}


def edition_due(root, iso, events):
    """(due, why not). No new edition is due when last week's is still waiting
    for Jamie, when reconcile could not tell, or when the run recorded that it
    proposed nothing."""
    rec = [e for e in events if e.get("kind") == "reconcile"]
    if rec and rec[-1].get("outcome") in ("open", "cannot_tell"):
        return False, ("last week's edition is still waiting for review" if rec[-1]["outcome"] == "open"
                       else "reconcile.py could not tell what happened to last week's edition")
    pub = read_json(os.path.join(root, "_state", "publish-report.json")) or {}
    if pub.get("date") == iso and pub.get("proposed") is False:
        waiting = pub.get("awaiting_previous")
        if isinstance(waiting, dict):
            return False, f"Version {waiting.get('version', '?')} is still waiting for review"
        return False, "the run recorded that nothing was proposed: " + str(
            pub.get("blocked_by") or pub.get("why") or pub.get("not_proposed") or "no reason given")
    return True, ""


def check(root, today, pre):
    bad, note = [], []
    iso = today.isoformat()
    days = dl.window_days(root)
    start = (today - datetime.timedelta(days=days)).isoformat()
    events = events_for(root, iso)

    # --- the run was opened today -----------------------------------------
    run = dl.read_run(root)
    if run.get("run_date") != iso:
        bad.append(("run not opened", f"_state/run.json says {run.get('run_date') or 'nothing'}, not {iso}: "
                    f"preflight.py did not open today's run, so last week's working files may still be here"))
    if not events:
        bad.append(("nothing recorded", "no script recorded an event dated today in _state/run-events.jsonl"))

    # --- the fetch ---------------------------------------------------------
    fetch = read_json(os.path.join(root, "_state", "fetch-summary.json"))
    saved = []
    if not isinstance(fetch, dict) or fetch.get("date") != iso:
        bad.append(("fetch did not run", f"_state/fetch-summary.json is "
                    f"{'missing' if not isinstance(fetch, dict) else 'dated ' + str(fetch.get('date'))}: "
                    f"run scripts/fetch_all.py"))
    else:
        try:
            wanted = [s["name"] for s in dl.shows(dl.load_sources(root))]
        except dl.ConfigError as e:
            wanted = []
            bad.append(("config", str(e)))
        have = {s.get("name"): s for s in fetch.get("shows", [])}
        absent = [n for n in wanted if n not in have]
        if absent:
            bad.append(("shows not fetched", ", ".join(absent) + ": in config but not in today's fetch summary"))
        failed = [n for n, s in have.items() if s.get("status") not in ("ok", "feed empty")]
        if failed:
            note.append("could not be fetched this week (already logged): " + ", ".join(failed))
        for s in fetch.get("shows", []):
            saved += [p for p in s.get("saved_files", []) if os.path.isfile(os.path.join(root, p))]
        # in-window episodes an earlier run saved and never read are due today too
        saved += [p for p in fetch.get("read_now") or [] if p not in saved
                  and os.path.isfile(os.path.join(root, p))]

    # --- the collect -------------------------------------------------------
    report = read_json(os.path.join(root, "_state", "run-report.json"))
    handover_files = sorted(glob.glob(os.path.join(root, "_state", "evidence", "items", "*.json")))
    by_source = {}
    if not isinstance(report, dict) or report.get("date") != iso:
        bad.append(("collect did not run", f"_state/run-report.json is "
                    f"{'missing' if not isinstance(report, dict) else 'dated ' + str(report.get('date'))}: "
                    f"run scripts/collect_evidence.py"))
        report = {}
    else:
        for r in report.get("refused_handovers") or []:
            bad.append(("handover refused", f"{r.get('file')}: " + "; ".join(
                f"{e.get('field')}: {e.get('message')}" for e in r.get("errors", []))[:300]))
        listed = {h.get("file") for h in report.get("handovers") or []} | \
                 {r.get("file") for r in report.get("refused_handovers") or []}
        for name, text in (report.get("gather_log") or {}).items():
            if not text:
                bad.append(("gather step missing", f"{name}: no \"ran:\" row in the run log today, so that "
                            f"job did not run or did not finish"))
        for coll, data in (report.get("index") or {}).items():
            for w in (data or {}).get("warnings") or []:
                bad.append(("index warning", f"{coll}: {w}"))
        for path in handover_files:
            rel = os.path.relpath(path, root)
            if rel not in listed:
                bad.append(("handover not collected", f"{rel} was written after the last collect: "
                            f"run scripts/collect_evidence.py again"))
    stale = carried = 0
    for path in handover_files:
        h = read_json(path)
        if not isinstance(h, dict):
            continue
        if h.get("collected") != iso:
            stale += 1
            bad.append(("handover not collected today", f"{os.path.relpath(path, root)} carries collected="
                        f"{h.get('collected')!r}, not {iso}: run scripts/collect_evidence.py, which "
                        f"carries it over or clears it"))
        carried += bool(h.get("carried"))
        if h.get("source_file"):
            by_source[h["source_file"]] = h
    if handover_files and not stale:
        note.append(f"{len(handover_files)} handovers, all collected today"
                    + (f" ({carried} carried over from earlier weeks)" if carried else ""))

    # --- every index rebuilt today -----------------------------------------
    rebuilt = {e.get("collection") for e in events if e.get("kind") == "index"}
    not_rebuilt = [c for c in dl.COLLECTIONS if c not in rebuilt]
    if not_rebuilt:
        bad.append(("index not rebuilt", ", ".join(not_rebuilt) + ": no index event dated today "
                    "(scripts/collect_evidence.py rebuilds all six)"))

    # --- everything saved today was read ------------------------------------
    unread_now, unread_archive, no_handover = [], [], []
    for p in saved:
        m = re.match(r"(\d{4}-\d{2}-\d{2})-", os.path.basename(p))
        inside = bool(m) and start <= m.group(1) <= iso
        try:
            has = "<!--SUMMARY-->" in open(os.path.join(root, p), encoding="utf-8").read(4000)
        except OSError:
            has = False
        if not has:
            (unread_now if inside else unread_archive).append(p)
        if inside and p not in by_source:
            no_handover.append(p)
    if unread_now:
        bad.append(("saved but not summarised", f"{len(unread_now)} episode(s) saved today and dated in the "
                    f"window have no summary block, e.g. {unread_now[0]}"))
    if no_handover:
        bad.append(("saved but no handover", f"{len(no_handover)} episode(s) saved today and dated in the "
                    f"window have no handover, so the editor cannot see them, e.g. {no_handover[0]}"))
    if unread_archive:
        msg = (f"{len(unread_archive)} episode(s) saved today, dated outside the window, have no summary "
               f"block yet, e.g. {unread_archive[0]}")
        if pre:
            note.append(msg + " (read at step 8)")
        else:
            bad.append(("archive reading not finished", msg + ". Step 8 did not finish: log it"))
    if saved and not unread_now and not unread_archive:
        note.append(f"{len(saved)} episodes saved today, all summarised")

    # --- the edition ---------------------------------------------------------
    due, why = edition_due(root, iso, events)
    if not due:
        note.append(f"no new edition is due: {why}")
        return bad, note
    if not [e for e in events if e.get("kind") == "reconcile"]:
        pending = read_json(os.path.join(root, "_state", "pending-review.json"))
        if isinstance(pending, dict) and pending.get("run_date") != iso:
            bad.append(("reconcile did not run", f"_state/pending-review.json still names Version "
                        f"{pending.get('version')} from {pending.get('run_date')}, and no reconcile event is "
                        f"recorded today: run scripts/reconcile.py before anything is proposed"))
    ed_path = os.path.join(root, "_state", "edition.json")
    edition = read_json(ed_path)
    if not isinstance(edition, dict):
        bad.append(("no edition", "_state/edition.json is missing or unreadable"))
        return bad, note
    if edition.get("run_date") != iso:
        bad.append(("edition not from today", f"_state/edition.json has run_date {edition.get('run_date')}, "
                    f"not {iso}: it is an earlier week's"))
    sha = dl.file_hash(ed_path)
    review = review_state(root)
    for key, script in (("scripts-quotes", "quote_check.py"), ("scripts-page", "page_check.py")):
        s = review["scripts"].get(key)
        if not s:
            bad.append(("check not run", f"_state/review/{key}.json is missing: run scripts/{script}"))
        elif s["sha256"] != sha:
            bad.append(("check out of date", f"scripts/{script} last ran on a different version of the "
                        f"edition: run it again on _state/edition.json as it now stands"))
        elif not s["pass"]:
            bad.append(("check failed", f"scripts/{script} has {s['must']} \"must\" finding(s) open"))
    for name in review["missing"]:
        bad.append(("review missing", f"no findings file from the {name} in _state/review/"))
    for name, r in review["reviewers"].items():
        if r["open_must"]:
            bad.append(("must still open", f"{name}, round {r['rounds']}: " + ", ".join(map(str, r["open_must"]))
                        + " not cut and not cleared by a later round"))
    if review["reviewers"] and not review["missing"] and not any(r["open_must"] for r in review["reviewers"].values()):
        total = sum(r["findings"] for r in review["reviewers"].values())
        note.append(f"four reviewers, {review['rounds']} round(s), {total} finding(s), no \"must\" open")

    if pre:
        return bad, note

    # --- the edition was recorded ---------------------------------------------
    v = edition.get("version")
    page = review["scripts"].get("scripts-page") or {}
    if page and page.get("sha256") == sha and not (page.get("public") and page.get("links")):
        bad.append(("public copy not checked", "the last page_check.py run did not include --public and "
                    "--links, so the page readers get and its links were never checked"))
    pub = read_json(os.path.join(root, "_state", "publish-report.json")) or {}
    if pub.get("date") != iso or not pub.get("proposed"):
        bad.append(("not recorded", f"_state/publish-report.json does not record an edition proposed today "
                    f"(date {pub.get('date')}, proposed {pub.get('proposed')}): run scripts/record_edition.py"))
    elif pub.get("version") != v:
        bad.append(("version mismatch", f"the record is for Version {pub.get('version')}, the edition is Version {v}"))
    try:
        vt = int(open(os.path.join(root, "digest", "version.txt"), encoding="utf-8").read().strip())
        if vt != v:
            bad.append(("version not written", f"digest/version.txt says {vt}, the edition is Version {v}"))
    except (OSError, ValueError) as e:
        bad.append(("version file", str(e)))
    archives = [pub.get("archive")] if pub.get("archive") else \
        [os.path.relpath(p, root) for p in glob.glob(os.path.join(root, "digest", "published", f"*-v{v}.html"))]
    if not archives or not all(os.path.isfile(os.path.join(root, a)) for a in archives):
        bad.append(("no archive copy", f"no digest/published/<monday>-v{v}.html for this edition"))
    for key in ("archive_data", "build"):
        if pub.get(key) and not os.path.isfile(os.path.join(root, pub[key])):
            bad.append(("file missing", f"{pub[key]} is named in the record but is not there"))
    pending = read_json(os.path.join(root, "_state", "pending-review.json"))
    if not isinstance(pending, dict) or pending.get("version") != v or pending.get("run_date") != iso:
        bad.append(("pending review not written", "_state/pending-review.json does not name this edition, so "
                    "next week's run could not settle it"))
    logged = {r["item_id"] for r in dl.read_featured_log(root) if r["date"] == iso}
    ids = [item.get("id") for _, _, _, item in dl.iter_items(edition)]
    absent = [i for i in ids if i not in logged]
    if absent:
        bad.append(("items not logged as featured", f"{len(absent)} of {len(ids)} items have no row dated {iso} "
                    f"in digest/featured-log.tsv, so they could repeat: {absent[0]}"))
    else:
        note.append(f"Version {v} recorded: {len(ids)} items logged as featured")
    if pub.get("proposed") and pub.get("preview_built") is not True:
        note.append("the preview has not been confirmed as built (docs/PUBLISH.md section 4)")
    return bad, note


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--pre", action="store_true", help="before building and proposing")
    ap.add_argument("--date", default=None, help="override today, YYYY-MM-DD (tests)")
    ap.add_argument("--root", default=dl.ROOT, help="repo root (tests)")
    a = ap.parse_args()
    today = dl.today(a.date)
    bad, note = check(a.root, today, a.pre)
    for n in note:
        print("  " + n)
    if os.path.realpath(a.root) == os.path.realpath(dl.ROOT) and not a.date:
        runlog.record("run_check", pre=a.pre, failed=len(bad), what=[k for k, _ in bad])
    if not bad:
        print("Run check: clean. " + ("Everything before proposing has happened."
                                      if a.pre else "The run did everything a run should."))
        sys.exit(0)
    print(f"\nRun check: {len(bad)} thing(s) did not happen.\n")
    for kind, detail in bad:
        print(f"  [{kind}]\n    {detail}\n")
    sys.exit(1)


if __name__ == "__main__":
    main()
