#!/usr/bin/env python3
"""
The report of the weekly run: one Slack message and one email. Step 10.

    python3 scripts/health_report.py                  the Slack message
    python3 scripts/health_report.py --format email   the same for Gmail:
                                                      a To line, a Subject line, plain text

It prints; the main thread sends. It reads the state files and changes
nothing, so running it twice (once for each form) writes nothing twice, and
the same files always give the same message.

The Slack message is always under 3,000 characters, so it goes as one message.
It says, in this order:
  * if the run is not saved or not pushed, that, on the first line
  * the status: Healthy, Needs attention, Waiting on you, or Stopped.
    "Healthy" has to be earned: _state/run-check.json must say the final run
    check passed today, on the edition exactly as it stands now
  * the edition and its two links (preview, pull request)
  * what is in the edition: items per section and the picks by title. On a
    page with no picks, how many points lead it, and how many of each kind
  * the fact-check and review: rounds, findings, what the editor fixed, cut
    and declined, and any "must" still open
  * what needs Jamie first: a failed run check, anything logged as blocked,
    every step that failed or did not run and every review that did not
    happen, said plainly, the most serious first. This list comes before the
    library lines, so it is never the part cut to fit
  * new library items per source (the six busiest, then "and N more"),
    counted from _state/fetch-summary.json and the files collected today, so
    an episode skipped as a duplicate is never counted
  * reports as complete, partial and blocked, and how many are waiting to be
    fetched by hand (the list itself is in a file, not in the message)
  * quiet feeds
  * the decisions made, newest first, capped with "and N more in the run log"
  * the last email's delivery figures (the email tracks no opens or clicks)

What it reads: _state/run.json, fetch-summary.json, run-report.json,
run-check.json, publish-report.json, pending-review.json, edition.json, review/,
run-events.jsonl and RUN_LOG.tsv (today's rows), digest/email-metrics.json,
config/, and the dates in library file names. A missing or stale file is never
fatal: it is reported as the step that did not happen.

This job never touches Resend. The subscriber newsletter is sent only in a
session Jamie starts (docs/SEND_NEWSLETTER.md).
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import digestlib as dl
import run_check

LIMIT = 3000             # Slack: one message
QUIET_WEEKS = 4          # a source is quiet at 4 or more weeks since its newest item
QUIET_WEEKS_IRREGULAR = 8
EMAIL_TO = "jamie@thereclab.ai"
SHORT = {"Recruiting Podcasts": "podcasts", "Recruiting Newsletters": "newsletters",
         "Recruiting reports, product updates, and more": "reports and launches",
         "AI & Tech Picks": "AI and tech"}


def read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def clip(text, n=170):
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[:n - 1].rstrip() + "…"


def plural(n, word):
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


# ------------------------------------------------------------- the parts ---

def save_state(root):
    """Lines to shout if the run's work is not committed and pushed. Nothing
    when it is, or when this is not a git clone."""
    def git(*args):
        try:
            r = subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True, timeout=30)
            return r.returncode, r.stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            return 99, ""
    code, _ = git("rev-parse", "--is-inside-work-tree")
    if code != 0:
        return []
    out = []
    code, dirty = git("status", "--porcelain", "--", "library", "digest", "_state")
    if code == 0 and dirty:
        out.append(f"NOT SAVED: {plural(len(dirty.splitlines()), 'changed file')} under library/, digest/ "
                   f"or _state/ not committed. Next week would start from stale state.")
    code, ahead = git("rev-list", "--count", "origin/main..HEAD", "--", "library", "digest", "_state")
    if code == 0 and ahead.isdigit() and int(ahead) > 0:
        out.append(f"NOT PUSHED: {plural(int(ahead), 'commit')} to library/, digest/ or _state/ here "
                   f"not on origin/main. The cloud machine is wiped when the session ends.")
    return out


def quiet_feeds(root, sources, today):
    """[(name, weeks or None)] for recurring sources with nothing recent."""
    out = []
    irregular = set()
    for coll in ("podcasts", "tech"):
        for s in (sources.get(coll) or {}).get("shows") or []:
            if str(s.get("cadence", "")).lower() == "irregular":
                irregular.add(s.get("name"))
    for coll, names in dl.source_names(sources).items():
        for name in names:
            folder = os.path.join(root, "library", coll, "transcripts", name)
            dates = []
            if os.path.isdir(folder):
                dates = [f[:10] for f in os.listdir(folder) if re.match(r"\d{4}-\d{2}-\d{2}-.*\.md$", f)]
            if not dates:
                out.append((name, None))
                continue
            newest = dl.parse_date(max(dates))
            weeks = (today - newest).days // 7 if newest else None
            limit = QUIET_WEEKS_IRREGULAR if name in irregular else QUIET_WEEKS
            if weeks is not None and weeks >= limit:
                out.append((name, weeks))
    out.sort(key=lambda x: (-1 if x[1] is None else -x[1], x[0]))
    return out


def to_grab(root, sources):
    """(count, path) of reports waiting to be fetched by hand."""
    own = os.path.join(root, "_state", "to-grab.md")
    if os.path.exists(own):
        n = sum(1 for l in open(own, encoding="utf-8") if l.startswith("- "))
        return n, "_state/to-grab.md"
    rel = ((sources.get("reports") or {}).get("to_grab")) or "library/reports/_TO_GRAB.md"
    path = os.path.join(root, rel)
    if not os.path.exists(path):
        return None, rel
    n, resolved = 0, False
    for line in open(path, encoding="utf-8"):
        if line.startswith("#"):
            resolved = "resolved" in line.lower() or "captured" in line.lower()
        elif line.startswith("- ") and not resolved:
            n += 1
    return n, rel


def email_line(root, today):
    data = read_json(os.path.join(root, "digest", "email-metrics.json"))
    eds = sorted((e for e in data.get("editions", []) if isinstance(e, dict) and e.get("version") is not None),
                 key=lambda e: e["version"])
    if not eds:
        return None
    e = eds[-1]
    sent_on = dl.parse_date(e.get("sent_on"))
    when = f"{sent_on.day} {sent_on.strftime('%b')}" if sent_on else "date unknown"
    line = (f"**Last email:** Version {e.get('version')} (sent {when}): delivered "
            f"{e.get('delivered', '?')} of {e.get('sent', '?')}")
    if e.get("unsubscribed"):
        line += f", {e['unsubscribed']} unsubscribed"
    line += ". The email tracks no opens or clicks."
    updated = dl.parse_date(data.get("updated"))
    if updated and (today - updated).days > 10:
        line += f" Figures last read {(today - updated).days} days ago."
    return line


def new_items(root, iso, report, fetch):
    """{collection: {source: count}} of files new this run. From the collect
    step when it ran; otherwise from the fetch summary and the handovers."""
    if report.get("collections"):
        return report["collections"], True
    out = {"podcasts": {}, "tech": {}, "newsletters": {}, "reports": {}, "news": {}}
    for s in fetch.get("shows", []):
        kept = [p for p in s.get("saved_files", []) if os.path.isfile(os.path.join(root, p))]
        if s.get("collection") in out:
            out[s["collection"]][s.get("name")] = len(kept)
    items = os.path.join(root, "_state", "evidence", "items")
    kinds = {"newsletter": "newsletters", "report": "reports", "launch": "news", "news": "news"}
    if os.path.isdir(items):
        for name in sorted(os.listdir(items)):
            h = read_json(os.path.join(items, name))
            if h.get("kind") in kinds and h.get("source"):
                c = out[kinds[h["kind"]]]
                c[h["source"]] = c.get(h["source"], 0) + 1
    return out, False


def counts_text(counts, most=6):
    """"Source 2, Source 1". Past `most` sources only the busiest are named,
    so a long list can never push the rest of the message out."""
    got = [(k, v) for k, v in sorted(counts.items()) if v]
    if len(got) <= most:
        return ", ".join(f"{k} {v}" for k, v in got) if got else "none"
    top = sorted(got, key=lambda kv: (-kv[1], kv[0]))[:most]
    rest = [kv for kv in got if kv not in top]
    return ", ".join([f"{k} {v}" for k, v in sorted(top)]
                     + [f"and {len(rest)} more sources ({sum(v for _, v in rest)} items)"])


# ------------------------------------------------------------ the report ---

def build(root, today, check_git=True, save_failed=None):
    iso = today.isoformat()
    try:
        sources = dl.load_sources(root)
    except dl.ConfigError:
        sources = {}
    run = dl.read_run(root)
    fetch = read_json(os.path.join(root, "_state", "fetch-summary.json"))
    report = read_json(os.path.join(root, "_state", "run-report.json"))
    pub = read_json(os.path.join(root, "_state", "publish-report.json"))
    pending = read_json(os.path.join(root, "_state", "pending-review.json"))
    edition = read_json(os.path.join(root, "_state", "edition.json"))
    events = run_check.events_for(root, iso)
    rows = dl.read_run_log(root, iso)
    fetch_ok = fetch.get("date") == iso
    report_ok = report.get("date") == iso
    if not fetch_ok:
        fetch = {}
    if not report_ok:
        report = {}
    pub_today = pub.get("date") == iso
    proposed = pub_today and pub.get("proposed") is True
    waiting = pub.get("awaiting_previous") if pub_today and isinstance(pub.get("awaiting_previous"), dict) else None
    edition_today = edition.get("run_date") == iso

    needs = []            # what Jamie should read
    first = []            # the most serious of them: these lead the list
    LIB = []              # the library lines, printed after the needs list
    rc = read_json(os.path.join(root, "_state", "run-check.json"))
    rc_today = rc.get("date") == iso
    top = list(save_state(root)) if check_git else []
    if save_failed:
        top.insert(0, f"NOT SAVED: {save_failed}")

    # ---- steps that failed or did not run --------------------------------
    stopped = False
    pre = [e for e in events if e.get("kind") == "preflight"]
    if pre and pre[-1].get("outcome") == "stop":
        stopped = True
        for s in pre[-1].get("stops") or ["no reason recorded"]:
            first.append("Preflight stopped the run: " + clip(s, 220))
    elif run.get("run_date") != iso:
        needs.append("Preflight did not open today's run (_state/run.json is "
                     f"{'missing' if not run else 'dated ' + str(run.get('run_date'))}), so the steps "
                     "below may be reading last week's files.")
    for w in (pre[-1].get("warnings") if pre else None) or []:
        needs.append("Preflight warning: " + clip(w, 200))
    if not fetch_ok and not stopped:
        needs.append("The fetch did not run: no fetch summary for today, so no new episodes were looked for.")
    if not report_ok and not stopped:
        needs.append("The collect step did not run: no run report for today, so new items and "
                     "handovers were never checked.")
    for name, text in (report.get("gather_log") or {}).items():
        if not text:
            needs.append(f"{name[0].upper() + name[1:]} did not run or did not finish: it logged no row "
                         f"today. That is not a quiet week.")
    rec = [e for e in events if e.get("kind") == "reconcile"]
    if rec and rec[-1].get("outcome") == "cannot_tell":
        stopped = True

    # ---- has "Healthy" been earned? ------------------------------------------
    ed_hash = dl.file_hash(os.path.join(root, "_state", "edition.json"))
    earned = False
    if pre and pre[-1].get("outcome") == "stop":
        pass                                  # the stop is already the first thing said
    elif not rc_today:
        first.append("The run check did not run today (scripts/run_check.py), so nothing confirms the run "
                     "did what a run should.")
    elif rc.get("pass") is not True:
        failed = [f for f in rc.get("failed") or [] if isinstance(f, dict)]
        for f in failed[:6]:
            first.append(f"Run check failed, {f.get('what', '?')}: " + clip(f.get("detail", ""), 200))
        if len(failed) > 6:
            first.append(f"Run check: {len(failed) - 6} more failure(s) in _state/run-check.json.")
        if not failed:
            first.append("The run check did not pass, and gave no reason (_state/run-check.json).")
    elif rc.get("mode") != "final":
        first.append("Only the check before proposing ran. The final run check, after recording and "
                     "archive reading, did not.")
    else:
        earned = True
    if rc_today and rc.get("edition_sha256") and rc.get("edition_sha256") != ed_hash:
        earned = False
        first.append("The edition was changed after the run check last looked at it, so the checks and "
                     "reviews do not cover the page as it now stands.")
    if rc_today:
        for w in rc.get("warnings") or []:
            if isinstance(w, dict) and w.get("what") not in ("show not fetched",):
                needs.append(f"{str(w.get('what', '')).capitalize()}: " + clip(w.get("detail", ""), 200))

    # ---- the edition -------------------------------------------------------
    version = pub.get("version") if pub_today else None
    L = []
    if proposed:
        ed_line = (f"**Edition:** Version {pub.get('version')} ({pub.get('edition_date')}), ready for your "
                   f"review. Not public until you merge the pull request.")
        L += [ed_line, f"**Preview:** {pub.get('review_url') or '(no preview address recorded)'}",
              f"**Pull request:** {pub.get('pr_url') or '(no pull request recorded)'}"]
        if pub.get("preview_built") is not True:
            needs.append("The pull request is open but the preview was not confirmed as showing this "
                         "version. Check it before reviewing.")
        data_copy = pub.get("archive_data")
        if data_copy and os.path.isfile(os.path.join(root, data_copy)) and edition_today \
                and read_json(os.path.join(root, data_copy)) != edition:
            earned = False
            first.append(f"_state/edition.json no longer matches {data_copy}, the edition recorded with "
                         f"the pull request: it was changed afterwards and the change was not recorded.")
    elif waiting:
        L += [f"**Edition:** none built this week. Version {waiting.get('version', '?')} "
              f"({waiting.get('edition_date', '?')}) is still waiting for your review.",
              f"**Preview:** {waiting.get('review_url', '')}", f"**Pull request:** {waiting.get('pr_url', '')}"]
    else:
        why = pub.get("blocked_by") if pub_today else None
        if not why:
            why = ("an edition was written today but never proposed or recorded" if edition_today
                   else "no edition was written today and the run recorded no reason")
            if not stopped:
                needs.append("Nothing was proposed and the run did not say why "
                             "(record_edition.py --not-proposed was never run).")
        L.append("**Edition:** NOTHING PROPOSED. " + clip(why, 400))
        if why and pub_today:
            first.append("Nothing was proposed: " + clip(why, 260))
        still = pub.get("pending_review") if pub_today else None
        still = still if isinstance(still, dict) else ({k: pending.get(k) for k in ("version", "pr_url", "review_url")}
                                                       if pending.get("pr_url") else None)
        if still and still.get("pr_url"):
            L.append(f"**Still waiting:** Version {still.get('version', '?')}: {still.get('pr_url')}")
        stopped = True
    for p in (pub.get("problems") if pub_today else None) or []:
        needs.append(clip(p if isinstance(p, str) else p.get("what", str(p)), 240))

    # ---- what is in it -------------------------------------------------------
    if proposed and (edition_today or pub.get("sections")):
        secs = ({s.get("label"): len(s.get("items") or []) for s in edition.get("sections") or []}
                if edition_today else pub.get("sections") or {})
        total = sum(secs.values())
        L.append("")
        L.append(f"**In the edition:** {plural(total, 'item')}: " + ", ".join(
            f"{n} {SHORT.get(label, label)}" for label, n in secs.items() if n) + ".")
        titles = {i.get("id"): i.get("title") for _, _, _, i in dl.iter_items(edition)} if edition_today else {}
        picks = ([(p.get("label"), titles.get(p.get("item"), p.get("item"))) for p in edition.get("picks") or []]
                 if edition_today else [(p.get("label"), p.get("title")) for p in pub.get("picks") or []])
        if picks:
            L.append("**Picks:** " + " · ".join(f"{a}: {clip(b, 70)}" for a, b in picks))
        else:
            # A page with no picks leads with its points. Say how many, and of which kinds.
            lead_points = (dl.count_points((edition.get("opening") or {}).get("points") if isinstance(edition.get("opening"), dict) else None)
                   if edition_today else pub.get("points"))
            if isinstance(lead_points, dict) and lead_points.get("count"):
                kinds = lead_points.get("kinds") if isinstance(lead_points.get("kinds"), dict) else {}
                L.append(f"**At the top:** {plural(lead_points['count'], 'point')}"
                         + (" (" + ", ".join(f"{n} {k}" for k, n in kinds.items()) + ")" if kinds else "") + ".")
        dropped = edition.get("dropped") if edition_today else None
        if dropped:
            L.append(f"**Left out by the editor:** {plural(len(dropped), 'item')} "
                     f"({'; '.join(clip(d.get('title', '?'), 45) for d in dropped[:3] if isinstance(d, dict))}"
                     f"{', ...' if len(dropped) > 3 else ''}).")

    # ---- fact-check and review -------------------------------------------------
    review = run_check.review_state(root) if (edition_today or proposed) else None
    if review and not review["reviewers"]:
        # no reviewer files on disk: fall back on what was recorded with the edition
        if proposed and pub.get("fact_check") and pub.get("fact_check") != "not recorded":
            L.append(f"**Fact-check (as recorded with the edition):** {pub['fact_check']}. "
                     + clip(pub.get("fact_check_detail") or "", 260))
        else:
            L.append("**Fact-check and review:** NO REVIEW ON RECORD for this edition.")
        first.append("There are no reviewer files in _state/review/ for this edition, so the review "
                     "cannot be confirmed from the record.")
    elif review:
        r = review["reviewers"]
        fc = r.get("fact-checker")
        parts = []
        if fc:
            state = "none left open" if not fc["open_must"] else f"{len(fc['open_must'])} STILL OPEN"
            parts.append(f"fact-checker {plural(fc['findings'], 'finding')} ({fc['must']} must, {state})")
        for name, label in (("cold-reader", "cold reader"), ("standalone-reviewer", "standalone"),
                            ("standards-reviewer", "standards")):
            if name in r:
                parts.append(f"{label} {r[name]['findings']}"
                             + (f" ({len(r[name]['open_must'])} must STILL OPEN)" if r[name]["open_must"] else ""))
        c = review["responses"]
        joined = "; ".join(parts)
        line = (f"**Fact-check and review:** {plural(review['rounds'], 'round')}. " + joined[:1].upper() + joined[1:]
                + f". The editor fixed {c['fixed']}, cut {c['cut']}, declined {c['declined']}.")
        L.append(line)
        for name in review["missing"]:
            line = f"The {name.replace('-', ' ')} review did not happen: it wrote no findings file."
            if rc_today and any(name.replace("-", " ") in str(w.get("detail", "")) for w in rc.get("warnings") or []
                                if isinstance(w, dict)):
                continue                      # the run check's warning already says so
            (first if name == "fact-checker" else needs).append(line)
        for name, d in r.items():
            if d["open_must"]:
                first.append(f"A \"must\" finding from the {name.replace('-', ' ')} is still open "
                             f"({', '.join(map(str, d['open_must'][:4]))}). Nothing should be proposed like this.")
        for key, sc in review["scripts"].items():
            which = "quote_check.py" if key == "scripts-quotes" else "page_check.py"
            if not sc["pass"]:
                first.append(f"{which} still has {sc['must']} \"must\" finding(s) on this edition.")
            elif sc.get("sha256") and sc["sha256"] != ed_hash:
                earned = False
                first.append(f"{which} last ran on a different version of the edition: its pass does not "
                             f"cover this page.")

    # ---- the library -------------------------------------------------------------
    counts, from_collect = new_items(root, iso, report, fetch)
    if fetch_ok or report_ok:
        LIB.append("**New in the library:** podcasts: " + counts_text(counts.get("podcasts", {}))
                 + ". Tech: " + counts_text(counts.get("tech", {}))
                 + ". Newsletters: " + counts_text(counts.get("newsletters", {}))
                 + ". Launches and news: " + counts_text(counts.get("news", {})) + ".")
        carried = sum(1 for h in report.get("handovers") or [] if h.get("carried"))
        if carried:
            LIB.append(f"**Carried over:** {plural(carried, 'item')} read in an earlier week, still in the "
                     f"window and not yet featured, offered to the editor again.")
        dups = sum(s.get("duplicates", 0) for s in fetch.get("shows", []))
        if dups:
            LIB.append(f"**Skipped as duplicates:** {plural(dups, 'episode')} already held under another "
                     f"title or upload (not counted above).")
    else:
        LIB.append("**New in the library:** not known, the fetch and the collect did not run.")
    rc = report.get("report_counts") or {}
    grab_n, grab_path = to_grab(root, sources)
    if report_ok and rc:
        line = (f"**Reports:** {rc.get('complete', 0)} complete, {rc.get('partial', 0)} partial, "
                f"{rc.get('blocked', 0)} blocked.")
    else:
        line = "**Reports:** not known."
    if grab_n:
        line += f" {plural(grab_n, 'report')} waiting to be fetched by hand: {grab_path}."
    LIB.append(line)
    quiet = quiet_feeds(root, sources, today) if sources else []
    if quiet:
        LIB.append("**Quiet feeds:** " + ", ".join(
            f"{n} (nothing ever received)" if w is None else f"{n} ({w}w)" for n, w in quiet[:8])
            + (f", and {len(quiet) - 8} more" if len(quiet) > 8 else "") + ".")

    # ---- more for the needs list ---------------------------------------------------
    for s in fetch.get("shows", []):
        name, status = s.get("name"), s.get("status", "ok")
        if status == "feed empty":
            needs.append(f"{name}: its feed listed nothing. Likely a renamed or private channel; "
                         f"its address in config/sources.yaml needs checking.")
        elif status != "ok":
            needs.append(f"{name}: could not be fetched ({status}). It got nothing this run and is tried "
                         f"again next week.")
        if s.get("failed"):
            needs.append(f"{name}: {plural(s['failed'], 'episode')} had no transcript "
                         f"({clip('; '.join(f.get('title', '') for f in s.get('failed_detail', [])[:2]), 90)}). "
                         f"Tried again next week.")
        if s.get("more_beyond_feed"):
            needs.append(f"{name}: nothing in its feed was already held, so older episodes may be missing.")
    # What the run report found. Anything today's run check already named (in a
    # failure or a warning) is not said twice.
    rc_items = [x for x in (rc.get("failed") or []) + (rc.get("warnings") or []) if isinstance(x, dict)] if rc_today else []
    rc_said = " ".join(str(x.get("detail", "")) for x in rc_items)
    rc_whats = {str(x.get("what", "")) for x in rc_items}
    unsaid = lambda paths: [p for p in paths or [] if os.path.basename(str(p)) not in rc_said]
    un = report.get("unsummarised") or {}
    inw = unsaid(un.get("in_window"))
    if inw:
        needs.append(f"{plural(len(inw), 'file')} saved today and dated in the window "
                     f"had no summary block when last collected, e.g. {os.path.basename(inw[0])}.")
    if un.get("archive") and "archive reading not finished" not in rc_whats:
        needs.append(f"Archive reading did not finish: {plural(len(un['archive']), 'older episode')} saved "
                     f"today still had no summary block when last collected.")
    noh = unsaid(report.get("no_handover"))
    if noh:
        needs.append(f"{plural(len(noh), 'episode')} in the window had no handover, so the "
                     f"editor never saw them, e.g. {os.path.basename(noh[0])}.")
    for r in report.get("refused_handovers") or []:
        if isinstance(r, dict) and unsaid([r.get("file", "?")]):
            needs.append(f"A handover was rejected and left out: {os.path.basename(r.get('file', '?'))}.")
    if "index warning" not in rc_whats:
        for coll, data in (report.get("index") or {}).items():
            for w in (data or {}).get("warnings") or []:
                needs.append(f"Index warning ({coll}): {clip(w, 150)}")
    empties = {s.get("name") for s in fetch.get("shows", []) if s.get("status") == "feed empty"}
    for n, w in quiet:
        if n in empties:
            needs.append(f"{n} is quiet AND its feed is empty: a real break, not a slow month.")
    # every problem anyone logged today that is not settled
    seen = " ".join(first + needs).lower()
    sev = lambda r: str(r.get("severity", "")).strip().lower()
    for r in rows:
        if sev(r) in ("blocked", "degraded") and r["resolved"].strip().lower() not in ("yes", "resolved", "true"):
            text = f"{r['source']}: {r['what']}"
            if r["source"].lower() in ("preflight",) or clip(r["what"], 60).lower() in seen:
                continue
            if r["source"].strip().lower() + ":" in seen and r["phase"].startswith("1 fetch"):
                continue                      # the fetch lines above already say it
            if r["phase"].startswith("2c collect") and (r["source"] in rc_said or r["source"].lower() in seen):
                continue                      # a rejected handover: already said above
            (first if sev(r) == "blocked" else needs).append(clip(text, 230))
    for r in rows:
        if sev(r) == "blocked":
            stopped = stopped or not proposed

    decisions = [r for r in rows if sev(r) == "decision"][::-1]     # newest first
    needs = first + needs

    # ---- status ----------------------------------------------------------------------
    if top:
        status = "NOT SAVED"
    elif stopped and not proposed and not waiting:
        status = "Stopped"
    elif waiting and not needs and earned:
        status = "Waiting on you"
    elif needs or not earned:
        status = "Needs attention"
    else:
        status = "Healthy"
    return {"iso": iso, "status": status, "top": top, "body": L, "library": LIB, "needs": needs,
            "decisions": decisions,
            "email": email_line(root, today), "version": version or (waiting or {}).get("version"),
            "proposed": proposed, "waiting": bool(waiting)}


def render(parts, limit=LIMIT, max_decisions=8, max_needs=12):
    """The message as text. With a limit, shrink the long lists until it fits."""
    def compose(nd, nn, width, lib_width=400):
        out = []
        out += [f"**{t}**" for t in parts["top"]]
        out.append(f"**WEEKLY DIGEST REPORT, {parts['iso']}**")
        out.append(f"**Status:** {parts['status']}")
        out += parts["body"]
        needs = parts["needs"]
        if needs:
            out.append("")
            out.append(f"**Needs you first ({len(needs)}):**")
            out += [f"- {clip(n, width)}" for n in needs[:nn]]
            if len(needs) > nn:
                out.append(f"- and {len(needs) - nn} more in _state/run-check.json and _state/RUN_LOG.tsv")
        if parts.get("library"):
            out.append("")
            out += [clip(l, lib_width) for l in parts["library"]]
        dec = parts["decisions"]
        if dec:
            out.append("")
            out.append(f"**Decisions made ({len(dec)}), nothing needed unless you disagree:**")
            out += [f"- {clip(d['source'] + ': ' + d['what'], width)}" for d in dec[:nd]]
            if len(dec) > nd:
                out.append(f"- and {len(dec) - nd} more in the run log (_state/RUN_LOG.tsv)")
        if parts["email"]:
            out.append("")
            out.append(parts["email"])
        return "\n".join(out)

    text = compose(max_decisions, max_needs, 170)
    if not limit:
        return text
    nd, nn, width, lib = max_decisions, max_needs, 170, 400
    while len(text) >= limit and (nd > 0 or nn > 5 or width > 90 or lib > 120):
        if nd > 3:
            nd -= 1
        elif lib > 200:
            lib -= 100
        elif width > 110:
            width -= 20
        elif nn > 8:
            nn -= 1
        elif nd > 0:
            nd -= 1
        elif lib > 120:
            lib -= 40
        elif width > 90:
            width -= 10
        elif nn > 5:
            nn -= 1
        text = compose(nd, nn, width, lib)
    tail = "\n… cut to fit one message; the rest is in _state/RUN_LOG.tsv"
    if len(text) >= limit:
        text = text[:limit - len(tail) - 2].rstrip() + tail
    return text


def plain(msg):
    """Bold markers are litter in an email, and the subject already carries the title."""
    out = [l.replace("**", "") for l in msg.split("\n")]
    return "\n".join(l for l in out if not l.startswith("WEEKLY DIGEST REPORT")).strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--format", choices=["slack", "email"], default="slack")
    ap.add_argument("--date", default=None, help="override today, YYYY-MM-DD (tests)")
    ap.add_argument("--project", "--root", dest="root", default=dl.ROOT, help="repo root (tests)")
    ap.add_argument("--save-failed", metavar="WHY", default=None,
                    help="the save or the push failed: put this on the first line")
    ap.add_argument("--no-git", action="store_true", help="do not ask git whether the run is saved (tests)")
    ap.add_argument("--no-log", action="store_true", help="accepted for old commands; this script never writes")
    a = ap.parse_args()
    today = dl.today(a.date)
    parts = build(a.root, today, check_git=not a.no_git, save_failed=a.save_failed)
    if a.format == "email":
        v = f"Version {parts['version']}" if parts["version"] else "no edition"
        print(f"To: {EMAIL_TO}")
        print(f"Subject: Digest report, {v}, {parts['status'].upper()}")
        print()
        print(plain(render(parts, limit=None, max_decisions=25, max_needs=30)))
    else:
        print(render(parts))


if __name__ == "__main__":
    main()
