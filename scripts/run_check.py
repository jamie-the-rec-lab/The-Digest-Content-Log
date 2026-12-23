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

Every run writes its verdict to _state/run-check.json: pass or fail, the
reasons, the warnings and a hash of _state/edition.json. scripts/health_report.py
calls a run healthy only when that file says the final check passed on the
edition as it stands.

Three kinds of answer:
  failed    a step did not happen. Each line says what to do. Exit 1.
  warning   a source or a helper let the run down and that was dealt with: a
            rejected handover, an episode that could not be read, a gather
            helper or a reviewer that failed twice. A bad source never stops
            the edition, so these do not fail the check; they go in the report.
            What turns a failure into a warning is a row in today's run log
            that names the file or the job (scripts/log_decision.py --problem),
            so nothing is waved through in silence.
  note      for information.

What it checks:
  * the run was opened today (_state/run.json, written by preflight.py)
  * the fetch ran today and covered every show in config
  * the collect ran today and every handover file present was collected today
    (one carried over from an earlier week is restamped by the collect)
  * each gather helper logged its "ran:" row (warning if its failure is logged)
  * every index was rebuilt today, with no warnings
  * every episode due a reader has its summary block and its handover (warning
    if its handover says could_not_read, was rejected, or the gap is logged).
    Before proposing, episodes dated outside the window are left for step 8
  * unless no edition is due: the edition is dated today; both check scripts
    passed on the edition exactly as it now stands; the fact-checker has a
    findings file; so has each other reviewer (warning if the run log says it
    wrote no file); and no "must" is open
  * without --pre: the edition was recorded. The public copy and links were
    checked, digest/version.txt holds the version, the archive copies exist,
    _state/pending-review.json names it, and every item on the page has its
    row in digest/featured-log.tsv

When a "must" is closed (docs/REVIEW.md):
  * the editor's answer was "cut"; or
  * the answer was "fixed" and the same reviewer has written a later round
    without listing the finding again; or
  * the answer was "fixed", the finding is the fact-checker's or the standards
    reviewer's, the editor's new line is that reviewer's own "fix" word for
    word, and that line is on the page (the last round, when no reviewer runs
    again). Only those two have read the sources, so only their wording may
    go on the page unchecked. The cold reader and the standalone reviewer see
    no source: a "must" of theirs answered "fixed" with their own line, and
    not read again by a later round, stays open with the reason "the reviewer
    who wrote this line has not seen the sources: cut it". In the last round
    only "cut" closes it, or for the cold reader's R7 the line judge, below; or
  * the answer was "declined" and a later file from that reviewer names its id
    in "withdrawn". A finding the reviewer keeps is listed again under its old
    id, and is then judged by the answer to that later round; or
  * it is the cold reader's R7 ("a line the reader cannot say back"), the line
    judge found the line before the fix clearer, and that line is back: the
    finding's id is in a "closes" list in _state/review/restored-r<N>.json for
    the round it was answered in, and the edition still holds that restored
    text at that place. Reported as the warning "settled by the line judge",
    with the ids. If the line has been edited again since, it is not closed.

One "must" never blocks. In the last round a cold reader's "must"
(cold-reader-r3.json) blocks only when its "line" is the new text of a line
listed in _state/review/changed-r2.json, the lines the second fix changed. On
any other line it counts as a "should": two earlier cold readers passed that
line as it stands, and the last round can only cut. Those findings are reported
as the warning "late cold-reader finding, not blocking", with their ids. The
lines are compared with white space evened out, quotation marks straightened
and a leading bullet mark dropped, and a line quoted in part (20 characters or
more) counts as that line. A finding that gives no line blocks when its "where"
names the title of an entry with a line in that list. If changed-r2.json is
missing or unreadable, nothing is downgraded.

A "must" from the cold reader or from a script cannot be declined: it stays
open until it is fixed or cut. A findings file that says "pass": false but
lists no "must" counts as open. A file with no "findings" list is no file.
Severities and actions are read whatever their capitals ("MUST" is a must).

Exit 0 when nothing failed, exit 1 when something did.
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

RESULT = "run-check.json"
NO_WITHDRAWAL = ("cold-reader",)        # a fresh helper each round: it cannot rule on a decline
READ_THE_SOURCES = ("fact-checker", "standards-reviewer")   # only their wording may go on the page unchecked
UNSOURCED = "the reviewer who wrote this line has not seen the sources: cut it"
LAST_ROUND = 3                          # two fix rounds at most, then one last look that can only cut
LATE = "late cold-reader finding, not blocking"
SETTLED = "settled by the line judge"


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
            if isinstance(e, dict) and str(e.get("at", "")).startswith(iso):
                out.append(e)
    except OSError:
        pass
    return out


def logged_today(rows, *names, problems_only=True):
    """Is there a row in today's run log that names one of these? By default
    only a problem row counts (logged with --problem or --blocked)."""
    wanted = [n.lower() for n in names if n]
    for r in rows:
        if problems_only and str(r.get("severity", "")).strip().lower() not in ("degraded", "blocked"):
            continue
        text = (r.get("source", "") + " " + r.get("what", "")).lower()
        if any(n in text for n in wanted):
            return True
    return False


def squash(v):
    """A line with its white space evened out, or "" when it is not text."""
    return " ".join(v.split()) if isinstance(v, str) else ""


def page_strings(node, out=None):
    """Every string in the edition, white space evened out."""
    out = set() if out is None else out
    if isinstance(node, str):
        out.add(squash(node))
    elif isinstance(node, dict):
        for v in node.values():
            page_strings(v, out)
    elif isinstance(node, list):
        for v in node:
            page_strings(v, out)
    return out


def last_fix_lines(root):
    """The lines the second fix round changed, from changed-r<N>.json for the
    round before the last: (their new text, the titles of the entries they
    sit in). None when that list is missing or unreadable."""
    changed = read_json(os.path.join(root, "_state", "review", f"changed-r{LAST_ROUND - 1}.json"))
    if not isinstance(changed, list):
        return None
    edition = read_json(os.path.join(root, "_state", "edition.json"))
    titles = {i.get("id"): squash(i.get("title")).casefold() for _, _, _, i in dl.iter_items(edition)} \
        if isinstance(edition, dict) else {}
    rows = [c for c in changed if isinstance(c, dict) and squash(c.get("new"))]
    return ({squash(dl.straighten(c["new"])) for c in rows},
            {titles[c.get("item")] for c in rows if isinstance(c.get("item"), str) and titles.get(c.get("item"))})


def on_a_changed_line(finding, changed):
    """Is this finding about a line the last fix changed? `changed` is what
    last_fix_lines() returned."""
    lines, titles = changed
    line = re.sub(r"^[*\u2022-]\s+", "", squash(dl.straighten(finding.get("line") or "")
                                                  if isinstance(finding.get("line"), str) else ""))
    if line:
        return any(line == new or (len(line) >= 20 and line in new) or (len(new) >= 20 and new in line)
                   for new in lines)
    where = squash(finding.get("where")).casefold()
    return any(len(t) >= 8 and t in where for t in titles)


def judge_settled(rdir, rnd, fid, edition):
    """Did the line judge settle this finding? True when restored-r<round>.json
    lists its id under "closes" for a line it put back, and the edition still
    holds that line at that place (scripts/judge_lines.py)."""
    data = read_json(os.path.join(rdir, f"restored-r{rnd}.json"))
    rows = data.get("restored") if isinstance(data, dict) else None
    for r in rows if isinstance(rows, list) else []:
        if isinstance(r, dict) and isinstance(r.get("closes"), list) and fid in [str(x) for x in r["closes"]] \
                and squash(r.get("text")) and isinstance(edition, dict) \
                and squash(dl.line_at(edition, r.get("where"))) == squash(r.get("text")):
            return True
    return False


def review_state(root):
    """What the review folder says. Returns a dict:
    {reviewers: {name: {rounds, findings, must, should, open_must: [ids], open_why: {id: why}}},
     missing: [reviewers with no usable findings file], unusable: ["file: why"],
     rounds, responses: {fixed, cut, declined},
     scripts: {name: {pass, must, should, sha256, public, links}},
     late: [ids of the cold reader's last-round "must" findings that do not block],
     settled: [ids of the cold reader's R7 findings the line judge settled]}"""
    rdir = os.path.join(root, "_state", "review")
    responses, counts, new_lines = {}, {"fixed": 0, "cut": 0, "declined": 0}, {}
    edition = read_json(os.path.join(root, "_state", "edition.json"))
    on_page = page_strings(edition)
    changed, late, settled = last_fix_lines(root), [], []
    for path in glob.glob(os.path.join(rdir, "response-r*.json")):
        m = re.search(r"response-r(\d+)\.json$", path)
        data = read_json(path)
        rows = data if isinstance(data, list) else (data.get("responses") if isinstance(data, dict) else None)
        for r in rows or []:
            if isinstance(r, dict) and r.get("id"):
                action = str(r.get("action", "")).strip().lower()
                responses.setdefault(int(m.group(1)), {})[str(r["id"])] = action
                new_lines.setdefault(int(m.group(1)), {})[str(r["id"])] = squash(r.get("new"))
                if action in counts:
                    counts[action] += 1
    reviewers, missing, unusable, rounds = {}, [], [], 0
    for name in dl.REVIEWERS:
        files, says_failed, withdrawn = {}, {}, set()
        for path in sorted(glob.glob(os.path.join(rdir, f"{name}-r*.json"))):
            m = re.search(r"-r(\d+)\.json$", path)
            if not m:
                continue
            data = read_json(path)
            if not isinstance(data, dict) or not isinstance(data.get("findings"), list):
                unusable.append(os.path.basename(path) + ": " + (
                    "not readable as JSON" if not isinstance(data, dict) else "has no \"findings\" list"))
                continue
            rnd = int(m.group(1))
            files[rnd] = [f for f in data["findings"] if isinstance(f, dict)]
            says_failed[rnd] = data.get("pass") is False
            if name not in NO_WITHDRAWAL and isinstance(data.get("withdrawn"), list):
                withdrawn |= {str(w) for w in data["withdrawn"] if isinstance(w, (str, int))}
        if not files:
            missing.append(name)
            continue
        last = max(files)
        rounds = max(rounds, last)
        seen, fixes, codes = {}, {}, {}             # id -> (latest round it is listed in, is it a must)
        total = {}
        for rnd in sorted(files):
            for n, f in enumerate(files[rnd]):
                fid = str(f.get("id") or f"{name}-r{rnd}#{n + 1}")
                must = dl.is_must(f.get("severity"))
                if must and name == "cold-reader" and rnd == LAST_ROUND and changed is not None \
                        and not on_a_changed_line(f, changed):
                    must = False                    # a line two cold readers passed: a "should" now
                    late.append(fid)
                seen[fid] = (rnd, must)
                fixes[fid] = squash(f.get("fix"))
                codes[fid] = str(f.get("code") or "").strip().upper()
                total.setdefault(fid, must)
        open_must, why = [], {}
        for fid, (rnd, must) in seen.items():
            if not must or fid in withdrawn:
                continue
            action = responses.get(rnd, {}).get(fid)
            if action == "cut":
                continue
            if name == "cold-reader" and codes.get(fid) == "R7" and judge_settled(rdir, rnd, fid, edition):
                settled.append(fid)                 # the judge found the old line clearer, and it is back
                continue
            if action == "fixed" and any(r > rnd for r in files):
                continue          # the reviewer has been back since and did not list it again
            own_line = action == "fixed" and len(fixes.get(fid, "")) > 20 and \
                fixes[fid] == new_lines.get(rnd, {}).get(fid)
            if own_line and name in READ_THE_SOURCES and fixes[fid] in on_page:
                continue          # the line of a reviewer who has read the sources, word for word, and on the page
            open_must.append(fid)
            why[fid] = (f"answered \"fixed\" with the reviewer's own line, but {UNSOURCED}"
                        if own_line and name not in READ_THE_SOURCES
                        else "answered \"fixed\", but the reviewer has not checked it again" if action == "fixed"
                        else ("declined, and a \"must\" from the cold reader cannot be declined: fix it or cut it"
                              if name in NO_WITHDRAWAL else
                              "declined, and the reviewer has not withdrawn it") if action == "declined"
                        else "not answered")
        if says_failed.get(last) and not any(dl.is_must(f.get("severity")) for f in files[last]):   # as written, before any downgrade
            fid = f"{name}-r{last}"
            open_must.append(fid)
            why[fid] = "the file says \"pass\": false but lists no \"must\" finding that can be read"
        reviewers[name] = {"rounds": last, "findings": len(total),
                           "must": sum(1 for v in total.values() if v),
                           "should": sum(1 for v in total.values() if not v),
                           "open_must": open_must, "open_why": why}
    scripts = {}
    for key in ("scripts-quotes", "scripts-page"):
        data = read_json(os.path.join(rdir, key + ".json"))
        if isinstance(data, dict) and isinstance(data.get("findings"), list):
            fs = [f for f in data["findings"] if isinstance(f, dict)]
            musts = [f for f in fs if dl.is_must(f.get("severity"))]
            scripts[key] = {"pass": not musts, "must": len(musts), "should": len(fs) - len(musts),
                            "sha256": (data.get("edition") or {}).get("sha256"),
                            "public": data.get("public"), "links": bool(data.get("links_checked"))}
    return {"reviewers": reviewers, "missing": missing, "unusable": unusable, "rounds": rounds,
            "responses": counts, "scripts": scripts, "late": late, "settled": settled}


def edition_due(root, iso, events):
    """(due, why not). No new edition is due when last week's is still waiting
    for Jamie, when reconcile could not tell, or when the run recorded that it
    proposed nothing (a hard stop, or too thin a week to build one)."""
    rec = [e for e in events if e.get("kind") == "reconcile"]
    if rec and rec[-1].get("outcome") in ("open", "cannot_tell"):
        return False, ("last week's edition is still waiting for review" if rec[-1]["outcome"] == "open"
                       else "reconcile.py could not tell what happened to last week's edition")
    pub = read_json(os.path.join(root, "_state", "publish-report.json"))
    pub = pub if isinstance(pub, dict) else {}
    if pub.get("date") == iso and pub.get("proposed") is False:
        waiting = pub.get("awaiting_previous")
        if isinstance(waiting, dict):
            return False, f"Version {waiting.get('version', '?')} is still waiting for review"
        return False, "the run recorded that nothing was proposed: " + str(
            pub.get("blocked_by") or pub.get("why") or pub.get("not_proposed") or "no reason given")
    return True, ""


def check(root, today, pre):
    """Returns (failed, warnings, notes, edition hash). failed and warnings are
    lists of (what, detail); notes are lines of text."""
    bad, warn, note = [], [], []
    iso = today.isoformat()
    days = dl.window_days(root)
    start = (today - datetime.timedelta(days=days)).isoformat()
    events = events_for(root, iso)
    rows = dl.read_run_log(root, iso)
    LOG = "python3 scripts/log_decision.py --problem"

    # --- the run was opened today -----------------------------------------
    run = dl.read_run(root)
    if run.get("run_date") != iso:
        bad.append(("run not opened", f"_state/run.json says {run.get('run_date') or 'nothing'}, not {iso}: "
                    f"preflight.py did not open today's run, so last week's working files may still be here"))
    if not events:
        bad.append(("nothing recorded", "no script recorded an event dated today in _state/run-events.jsonl"))

    # --- the fetch ---------------------------------------------------------
    fetch = read_json(os.path.join(root, "_state", "fetch-summary.json"))
    due = []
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
        have = {s.get("name"): s for s in fetch.get("shows", []) if isinstance(s, dict)}
        absent = [n for n in wanted if n not in have]
        if absent:
            bad.append(("shows not fetched", ", ".join(absent) + ": in config but not in today's fetch summary"))
        failed = [n for n, s in have.items() if s.get("status") not in ("ok", "feed empty")]
        if failed:
            warn.append(("show not fetched", "could not be fetched this week (logged by fetch_all.py): "
                         + ", ".join(failed)))
        for s in have.values():
            due += [p for p in s.get("saved_files", []) if os.path.isfile(os.path.join(root, p))]
        # in-window episodes from earlier weeks that still needed a reader are due today too
        due += [p for p in fetch.get("read_now") or [] if p not in due
                and os.path.isfile(os.path.join(root, p))]

    # --- the collect -------------------------------------------------------
    report = read_json(os.path.join(root, "_state", "run-report.json"))
    handover_files = sorted(glob.glob(os.path.join(root, "_state", "evidence", "items", "*.json")))
    by_source, rejected_sources = {}, set()
    if not isinstance(report, dict) or report.get("date") != iso:
        bad.append(("collect did not run", f"_state/run-report.json is "
                    f"{'missing' if not isinstance(report, dict) else 'dated ' + str(report.get('date'))}: "
                    f"run scripts/collect_evidence.py"))
        report = {}
    else:
        for r in report.get("refused_handovers") or []:
            if not isinstance(r, dict):
                continue
            rejected_sources.add(r.get("source_file"))
            warn.append(("handover rejected", f"{r.get('file')}: left out of this week's evidence. " + "; ".join(
                f"{e.get('field')}: {e.get('message')}" for e in r.get("errors", []) if isinstance(e, dict))[:240]))
        listed = {h.get("file") for h in report.get("handovers") or [] if isinstance(h, dict)}
        for name, text in (report.get("gather_log") or {}).items():
            if text:
                continue
            if logged_today(rows, name):
                warn.append(("gather step failed", f"{name}: no \"ran:\" row today; its failure is logged, "
                             f"and the edition goes on without it"))
            else:
                bad.append(("gather step missing", f"{name}: no \"ran:\" row in the run log today, and nothing "
                            f"logged about why. Start that helper once more and run collect_evidence.py "
                            f"again. If it fails again: {LOG} \"{name}\" \"<what went wrong>\""))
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
        if isinstance(h.get("source_file"), str):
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

    # --- everything due a reader was read ------------------------------------
    unread_archive, unread = [], 0
    for p in due:
        name = os.path.basename(p)
        m = re.match(r"(\d{4}-\d{2}-\d{2})-", name)
        inside = bool(m) and start <= m.group(1) <= iso
        try:
            has = "<!--SUMMARY-->" in open(os.path.join(root, p), encoding="utf-8").read(4000)
        except OSError:
            has = False
        h = by_source.get(p)
        if h and h.get("could_not_read"):
            warn.append(("episode could not be read", f"{p}: its handover says so "
                         f"({str(h['could_not_read'])[:100]}). Left out of this week's edition"))
            continue
        if not inside:
            if not has:
                unread_archive.append(p)
            continue
        gaps = ([] if has else ["no summary block"]) + ([] if h else ["no handover, so the editor cannot see it"])
        if not gaps:
            continue
        if p in rejected_sources:
            warn.append(("episode left out", f"{p}: its handover was rejected ({', '.join(gaps)})"))
        elif logged_today(rows, name, name[:-3], p):
            warn.append(("episode left out", f"{p}: {', '.join(gaps)}; logged, and the edition goes on without it"))
        else:
            unread += 1
            bad.append(("episode not read", f"{p}: {', '.join(gaps)}. Give it to a digest-reader and run "
                        f"collect_evidence.py again. If it cannot be read: {LOG} \"{name}\" \"<why>\""))
    if unread_archive:
        msg = (f"{len(unread_archive)} episode(s) saved today, dated outside the window, have no summary "
               f"block yet, e.g. {unread_archive[0]}")
        if pre:
            note.append(msg + " (read at step 8)")
        elif logged_today(rows, "archive reading", "step 8"):
            warn.append(("archive reading not finished", msg + ". Logged; they stay on the summary backlog"))
        else:
            bad.append(("archive reading not finished", msg + f". Step 8 did not finish. Start readers for "
                        f"them, or if a limit cut it short: {LOG} \"archive reading\" \"<why it stopped>\""))
    if due and not unread and not unread_archive:
        note.append(f"{len(due)} episode(s) were due a reader today; none is waiting")

    # --- the edition ---------------------------------------------------------
    ed_path = os.path.join(root, "_state", "edition.json")
    due_edition, why = edition_due(root, iso, events)
    if not due_edition:
        note.append(f"no new edition is due: {why}")
        return bad, warn, note, None
    if not [e for e in events if e.get("kind") == "reconcile"]:
        pending = read_json(os.path.join(root, "_state", "pending-review.json"))
        if isinstance(pending, dict) and pending.get("run_date") != iso:
            bad.append(("reconcile did not run", f"_state/pending-review.json still names Version "
                        f"{pending.get('version')} from {pending.get('run_date')}, and no reconcile event is "
                        f"recorded today: run scripts/reconcile.py before anything is proposed"))
    edition = read_json(ed_path)
    if not isinstance(edition, dict):
        bad.append(("no edition", "_state/edition.json is missing or unreadable. If the week is too thin "
                    "to build one, record that: python3 scripts/record_edition.py --not-proposed \"<why>\""))
        return bad, warn, note, None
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
            bad.append(("check failed", f"scripts/{script} has {s['must']} \"must\" finding(s) open. A "
                        f"\"must\" from a script cannot be declined: reword the line or cut it"))
    for u in review["unusable"]:
        bad.append(("review file unusable", f"_state/review/{u}. Resume that reviewer and ask for the "
                    f"file again in the format docs/REVIEW.md gives"))
    for name in review["missing"]:
        plain = name.replace("-", " ")
        if name == "fact-checker":
            bad.append(("fact-check missing", "no findings file from the fact-checker in _state/review/. "
                        "Resume it once and ask for the file; if there is still none, start one fresh "
                        "fact-checker. Without a fact-check nothing is proposed"))
        elif logged_today(rows, name, plain, problems_only=False):
            warn.append(("review did not happen", f"the {plain} wrote no findings file; logged, and the "
                         f"edition goes on without that review"))
        else:
            bad.append(("review missing", f"no findings file from the {name} in _state/review/. Resume it "
                        f"once and ask for the file; if there is still none, start one fresh helper with "
                        f"the same brief. If that writes none either, log it and go on: {LOG} \"{name}\" "
                        f"\"wrote no findings file after a resume and a fresh start\""))
    for name, r in review["reviewers"].items():
        if r["open_must"]:
            bad.append(("must still open", f"{name}: " + "; ".join(
                f"{fid} ({r['open_why'].get(fid, 'open')})" for fid in r["open_must"])))
    if review["settled"]:
        warn.append((SETTLED, f"cold-reader: {', '.join(review['settled'])}. The cold reader could not say the "
                     f"line back (R7), the editor rewrote it, and the line judge found the line before the fix "
                     f"clearer. That line is back on the page and the finding is closed"))
    if review["late"]:
        warn.append((LATE, f"cold-reader: {', '.join(review['late'])}. Raised as \"must\" in round {LAST_ROUND} "
                     f"on a line the second fix did not change (it is not in changed-r{LAST_ROUND - 1}.json). "
                     f"Two earlier cold readers passed that line, so each counts as a \"should\""))
    if review["reviewers"] and not any(r["open_must"] for r in review["reviewers"].values()):
        total = sum(r["findings"] for r in review["reviewers"].values())
        n = len(review["reviewers"])
        note.append(f"{'four reviewers' if n == 4 else str(n) + ' of four reviewers'}, {review['rounds']} "
                    f"round(s), {total} finding(s), no \"must\" open")

    if pre:
        return bad, warn, note, sha

    # --- the edition was recorded ---------------------------------------------
    v = edition.get("version")
    page = review["scripts"].get("scripts-page") or {}
    if page and page.get("sha256") == sha and not (page.get("public") and page.get("links")):
        bad.append(("public copy not checked", "the last page_check.py run did not include --public and "
                    "--links, so the page readers get and its links were never checked"))
    pub = read_json(os.path.join(root, "_state", "publish-report.json"))
    pub = pub if isinstance(pub, dict) else {}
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
    data_copy = pub.get("archive_data")
    if data_copy and os.path.isfile(os.path.join(root, data_copy)):
        if read_json(os.path.join(root, data_copy)) != edition:
            bad.append(("edition changed since it was recorded", f"_state/edition.json no longer matches "
                        f"{data_copy}, the copy recorded with the pull request. Record the change "
                        f"(record_edition.py --edit, docs/PUBLISH.md) or put the edition back"))
    pending = read_json(os.path.join(root, "_state", "pending-review.json"))
    if not isinstance(pending, dict) or pending.get("version") != v or pending.get("run_date") != iso:
        bad.append(("pending review not written", "_state/pending-review.json does not name this edition, so "
                    "next week's run could not settle it"))
    logged = {dl.featured_key(r["item_id"]) for r in dl.read_featured_log(root) if r["date"] == iso}
    ids = [item.get("id") for _, _, _, item in dl.iter_items(edition)]
    absent = [i for i in ids if dl.featured_key(i) not in logged]
    if absent:
        bad.append(("items not logged as featured", f"{len(absent)} of {len(ids)} items have no row dated {iso} "
                    f"in digest/featured-log.tsv, so they could repeat: {absent[0]}"))
    else:
        note.append(f"Version {v} recorded: {len(ids)} items logged as featured")
    if pub.get("proposed") and pub.get("preview_built") is not True:
        note.append("the preview has not been confirmed as built (docs/PUBLISH.md section 4)")
    return bad, warn, note, sha


def write_result(root, today, pre, bad, warn, note, sha):
    out = {"date": today.isoformat(), "mode": "pre" if pre else "final", "pass": not bad,
           "checked_at": datetime.datetime.now().isoformat(timespec="seconds"),
           "edition_sha256": sha,
           "failed": [{"what": k, "detail": d} for k, d in bad],
           "warnings": [{"what": k, "detail": d} for k, d in warn],
           "notes": note}
    path = os.path.join(root, "_state", RESULT)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--pre", action="store_true", help="before building and proposing")
    ap.add_argument("--date", default=None, help="override today, YYYY-MM-DD (tests)")
    ap.add_argument("--root", default=dl.ROOT, help="repo root (tests)")
    a = ap.parse_args()
    today = dl.today(a.date)
    bad, warn, note, sha = check(a.root, today, a.pre)
    write_result(a.root, today, a.pre, bad, warn, note, sha)
    for n in note:
        print("  " + n)
    if warn:
        print(f"\n{len(warn)} warning(s). None stops the edition; each goes in the report:")
        for kind, detail in warn:
            print(f"  [{kind}] {detail}")
    if os.path.realpath(a.root) == os.path.realpath(dl.ROOT) and not a.date:
        runlog.record("run_check", pre=a.pre, failed=len(bad), warnings=len(warn), what=[k for k, _ in bad])
    if not bad:
        print("\nRun check: clean. " + ("Everything before proposing has happened."
                                        if a.pre else "The run did everything a run should."))
        sys.exit(0)
    print(f"\nRun check: {len(bad)} thing(s) did not happen.\n")
    for kind, detail in bad:
        print(f"  [{kind}]\n    {detail}\n")
    sys.exit(1)


if __name__ == "__main__":
    main()
