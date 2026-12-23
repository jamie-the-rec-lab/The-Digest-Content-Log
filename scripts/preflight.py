#!/usr/bin/env python3
"""
Is this session fit to run the weekly job? Step 0 of the run, before any work.

    python3 scripts/preflight.py                 check, and on "go" open today's run
    python3 scripts/preflight.py --check         check only, change nothing
    python3 scripts/preflight.py --new-edition   clear the last edition's working files
                                                 (_state/review/, edition.json, edit-notes.md,
                                                 page.txt, public.html), tracked by git or not.
                                                 Opening a run already does this, so at step 3
                                                 it finds nothing to clear and is harmless

Exit 0: go. Exit 1: stop, with each reason printed (do only the save and the
report, and put the reasons first in the report). With --new-edition: exit 0
when the files were cleared or none was there, exit 1 when it refuses because
an edition was recorded today.

What stops the run:
  * this clone does not contain the tip of origin/main (it fetches first), so
    the run would start from stale state and its save would be refused
  * digest/template.html differs from digest/template.backup.html
  * config/sources.yaml or config/config.yaml cannot be read, a show's address
    is not one the fetcher can turn into a feed, or two sources share a name
  * a script or a helper brief the run needs is missing
  * digest/version.txt or digest/featured-log.tsv is missing, or the featured
    log has lost rows that are on origin/main (it looks wiped). Rows of the
    newest edition there may be gone, because reconcile.py, an edit or a roll
    back takes those out, and so may any row those scripts recorded removing
    (`removed_rows` in _state/run-events.jsonl); any other row missing stops
    the run
  * `gh api` cannot read the site repo, so nothing could be proposed

What is only a warning (printed, logged, and the run goes on):
  * the TranscriptAPI host does not answer. One request is made to its
    transcript address with no video named, which cannot return a transcript
    and so cannot use a credit. --offline skips it, with everything else
    that needs the network or git (tests use it; the weekly run does not).
  * the clone is not on `main`, or has uncommitted changes outside run state
  * the site repo is not cloned beside this one, where docs/PUBLISH.md expects it
  * optional tools that are missing (OCR for scanned PDFs, bs4 for the email)

Connectors (Gmail, Slack, Resend) belong to the session, and a script cannot
see them. The note at the end lists the ones the run expects, for the main
thread to check against the tools it has been given.

On "go", unless --check is given, it opens the run: it writes _state/run.json
with today's date and clears what an earlier run left behind, so nothing from
last week can be taken for this week's:
  * the last edition's working files, everything --new-edition clears:
    _state/review/ (emptied), _state/edition.json, _state/edit-notes.md,
    _state/page.txt and _state/public.html. A findings file from last week
    left in _state/review/ could close a new "must" in scripts/run_check.py,
    so a new run must never see one. It says what it cleared in one line. The
    one exception is --new-edition's own: if an edition was recorded today
    (_state/pending-review.json carries today's run date) these are its
    working files, so they are kept, the line says so, and the run still
    opens. Last week's edition is not lost: its data is in digest/published/
    and docs/PUBLISH.md says how to copy it back for an edit
  * _state/evidence/tsv/ (after merging any index line an earlier run never
    merged), _state/fetch-summary.json, _state/run-report.json,
    _state/run-events.jsonl and the optional sweep.json, reports.json and
    to-grab.md
  * in _state/evidence/items/, only the handovers whose item can never run:
    one a settled edition has featured, one that has left the 8 week window,
    or one older than the newest item a settled edition featured from the same
    source (the rule is collect_evidence.leftover_reason, and the same gates
    scripts/page_check.py blocks a page on). Each is recorded with its reason
    under "handovers_cleared" in _state/run.json, and the collect copies that
    into the run report. A handover for an item that can still run is kept.
    scripts/collect_evidence.py marks it `"carried": true`, and the editor
    sees it again without the source being read twice. (The items of an
    edition still waiting for review keep theirs until its pull request is
    settled.)
  * in _state/evidence/rejected/, where collect_evidence.py puts a handover
    that failed its checks: those whose item can never run, or that were
    rejected more than 8 weeks ago
  * last week's _state/run-check.json
Running it twice on one day clears nothing the second time: the run is already
open, so the edition and review files this week's run has written since are
safe. It never touches the publish records.
"""

import argparse
import datetime
import glob
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import digestlib as dl
import runlog

SCRIPTS = ["preflight.py", "reconcile.py", "fetch_all.py", "fetch_transcripts.py",
           "collect_evidence.py", "build_index.py", "quote_check.py", "page_check.py",
           "shuffle_bullets.py", "build_page.py", "record_edition.py", "run_check.py",
           "health_report.py", "log_decision.py", "runlog.py", "digestlib.py"]
BRIEFS = ["digest-reader", "digest-newsletters", "digest-reports", "digest-launches",
          "digest-news", "digest-editor", "digest-fact-checker", "digest-cold-reader",
          "digest-standalone-reviewer", "digest-standards-reviewer"]
GUIDES = ["RUN.md", "GATHER.md", "READING.md", "READER.md", "SELECT.md", "STYLE.md",
          "PREFERENCES.md", "REVIEW.md", "PUBLISH.md"]
TRANSCRIPT_PROBE = "https://transcriptapi.com/api/v2/youtube/transcript"


def git(root, *args, timeout=60):
    try:
        r = subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return 99, str(e)


def check_git(root, stops, warns, notes, network):
    code, _ = git(root, "rev-parse", "--is-inside-work-tree")
    if code != 0:
        stops.append("this folder is not a git clone, so the run could not be saved")
        return
    if network:
        code, out = git(root, "fetch", "--quiet", "origin", "main", timeout=120)
        if code != 0:
            why = out.splitlines()[-1][:160] if out else "no output"
            stops.append(f"could not fetch origin/main ({why}), so there is no telling whether this "
                         f"clone is up to date")
            return
    code, tip = git(root, "rev-parse", "--verify", "--quiet", "origin/main")
    if code != 0:
        stops.append("there is no origin/main to compare with")
        return
    code, _ = git(root, "merge-base", "--is-ancestor", "origin/main", "HEAD")
    if code != 0:
        stops.append("this clone does not contain the tip of origin/main (%s): it is behind, so the "
                     "run would start from stale state. Bring it up to date (git merge --no-edit "
                     "origin/main, as docs/FIXES.md says) and run this again" % tip[:10])
    _, branch = git(root, "rev-parse", "--abbrev-ref", "HEAD")
    if branch != "main":
        notes.append(f"the clone is on branch {branch}, not main; the save still goes to main")
    _, dirty = git(root, "status", "--porcelain", "--", "scripts", "docs", "config", "digest/template.html",
                   "digest/template.backup.html", ".claude")
    if dirty:
        warns.append("uncommitted changes to code, guides or config in this clone (%d file(s)); "
                     "the run uses them as they are" % len(dirty.splitlines()))


def check_files(root, stops, warns, notes):
    try:
        config = dl.load_config(root)
    except dl.ConfigError as e:
        stops.append(str(e))
        config = {}
    sources = None
    try:
        sources = dl.load_sources(root)
    except dl.ConfigError as e:
        stops.append(str(e))
    if sources is not None:
        import fetch_transcripts as ft
        shows = dl.shows(sources)
        if not shows:
            stops.append("config/sources.yaml lists no podcast or tech shows")
        seen = set()
        for s in shows:
            if not s["name"] or s["name"] in seen:
                stops.append(f"config/sources.yaml: show name missing or used twice ({s['name']!r})")
            seen.add(s["name"])
            if not s["urls"]:
                stops.append(f"config/sources.yaml: {s['name']} has no url")
            for u in s["urls"]:
                try:
                    ft.feed_url(u)
                except ft.ListingError as e:
                    stops.append(f"config/sources.yaml: {s['name']}: {e}")
            try:
                ft.resolve_destination(s["destination"])
            except ft.DestinationError as e:
                stops.append(f"config/sources.yaml: {s['name']}: {e}")
            if s["cutoff"] and not (len(s["cutoff"]) == 8 and s["cutoff"].isdigit()):
                stops.append(f"config/sources.yaml: {s['name']}: cutoff must be YYYYMMDD in quotes")
        titles = dl.newsletters(sources)
        if not titles:
            warns.append("config/sources.yaml lists no newsletters")
        for t in titles:
            if not t.get("name") or not (t.get("sender") or t.get("search")):
                stops.append(f"config/sources.yaml: a newsletter needs a name and a sender ({t.get('name')!r})")
    site = (config.get("site") or {}) if config else {}
    if config and not site.get("repo"):
        stops.append("config/config.yaml: site.repo is missing")

    digest = (config.get("digest") or {}) if config else {}
    tpl = os.path.join(root, digest.get("template", "digest/template.html"))
    bak = os.path.join(root, digest.get("template_backup", "digest/template.backup.html"))
    try:
        if open(tpl, "rb").read() != open(bak, "rb").read():
            stops.append("the template is not intact: digest/template.html and its backup differ "
                         "(docs/FIXES.md says how to tell which is right)")
    except OSError as e:
        stops.append(f"the template or its backup cannot be read ({e})")

    for name in SCRIPTS:
        if not os.path.isfile(os.path.join(root, "scripts", name)):
            stops.append(f"scripts/{name} is missing")
    for name in BRIEFS:
        if not os.path.isfile(os.path.join(root, ".claude", "agents", name + ".md")):
            stops.append(f"the helper brief .claude/agents/{name}.md is missing")
    for name in GUIDES:
        if not os.path.isfile(os.path.join(root, "docs", name)):
            stops.append(f"docs/{name} is missing")

    try:
        int(open(os.path.join(root, "digest", "version.txt"), encoding="utf-8").read().strip())
    except (OSError, ValueError):
        stops.append("digest/version.txt is missing or is not a number")
    rows = dl.read_featured_log(root)
    if not rows:
        stops.append("digest/featured-log.tsv is missing or empty: nothing would stop items repeating")
    else:
        code, text = git(root, "show", "origin/main:digest/featured-log.tsv")
        if code == 0:
            stop, note = featured_log_shortfall(rows, text, removed_by_scripts(root))
            if stop:
                stops.append(stop)
            if note:
                notes.append(note)
    return site


def removed_by_scripts(root):
    """(date, item id) of every featured-log row that reconcile.py or
    record_edition.py says it took out, from _state/run-events.jsonl."""
    out = set()
    try:
        lines = open(os.path.join(root, "_state", "run-events.jsonl"), encoding="utf-8").read().splitlines()
    except OSError:
        return out
    for line in lines:
        try:
            e = json.loads(line)
        except ValueError:
            continue
        for row in (e.get("removed_rows") or []) if isinstance(e, dict) else []:
            p = row.split("\t") if isinstance(row, str) else []
            if len(p) >= 3:
                out.add((p[0], p[2]))
    return out


def featured_log_shortfall(rows, committed_text, removed=()):
    """Compare the featured log here with the copy on origin/main. Returns
    (stop message or None, note or None).

    Rows may legitimately be missing in two cases: a script recorded taking
    them out (`removed`, from the run events), or they belong to the newest
    edition on main, which is what reconcile.py does when its pull request was
    closed unmerged and what an edit with --removed or a roll back does. Any
    other row gone means the log was wiped or cut, and nothing may be selected
    until it is restored."""
    here = {(r["date"], r["item_id"]) for r in rows} | set(removed)
    committed = []
    for line in committed_text.splitlines():
        p = line.split("\t")
        if line.strip() and not line.startswith("#") and len(p) >= 3 and dl.parse_date(p[0]):
            committed.append((p[0], p[2]))
    missing = [c for c in committed if c not in here]
    if not missing:
        return None, None
    newest = max(d for d, _ in committed)
    older = [m for m in missing if m[0] != newest]
    if older:
        return (f"digest/featured-log.tsv is missing {len(older)} row(s) that are on origin/main and "
                f"belong to editions before the latest (for example {older[0][0]} {older[0][1][:60]}): "
                f"it looks wiped or cut. Restore it before anything is selected"), None
    return None, (f"{len(missing)} featured-log row(s) of the latest edition ({newest}) are on origin/main "
                  f"but not here: taken out by reconcile.py, an edit or a roll back, and not yet saved")


def check_site(site, stops):
    repo = site.get("repo")
    if not repo:
        return
    if not shutil.which("gh"):
        stops.append("the gh command is not installed, so the site repo cannot be read or proposed to")
        return
    try:
        r = subprocess.run(["gh", "api", f"repos/{repo}", "--jq", ".full_name"],
                           capture_output=True, text=True, timeout=45)
        if r.returncode != 0 or repo.lower() not in r.stdout.lower():
            stops.append(f"gh api cannot read the site repo {repo}: "
                         f"{(r.stderr or r.stdout).strip().splitlines()[-1][:160] if (r.stderr or r.stdout).strip() else 'no answer'}")
    except (OSError, subprocess.TimeoutExpired) as e:
        stops.append(f"gh api did not answer for the site repo {repo} ({e})")


def check_site_clone(root, site, warns):
    """docs/PUBLISH.md pushes the edition from a clone of the site repo that
    sits beside this one. Better to hear now than at step 6."""
    repo = site.get("repo") or ""
    name = repo.split("/")[-1]
    if name and not os.path.isdir(os.path.join(os.path.dirname(os.path.realpath(root)), name, ".git")):
        warns.append(f"the site repo is not cloned beside this one (../{name}). Clone it before the "
                     f"edition is proposed: gh repo clone {repo} ../{name}")


def check_transcripts(warns, notes):
    """One request with no video named. Any answer from the service, even a
    refusal of the empty request, shows the host is reachable."""
    try:
        req = urllib.request.Request(TRANSCRIPT_PROBE, headers={"User-Agent": "TheRecLab-digest/1.0 (preflight)"})
        with urllib.request.urlopen(req, timeout=25) as r:
            notes.append(f"TranscriptAPI answered (HTTP {r.status})")
    except urllib.error.HTTPError as e:
        if e.code in (401, 402, 403, 407):
            warns.append(f"TranscriptAPI answered HTTP {e.code} to an empty request. If every episode "
                         f"fails the same way, the key is missing or the plan has run out (docs/FIXES.md)")
        elif e.code >= 500:
            warns.append(f"TranscriptAPI answered HTTP {e.code}: the service is having trouble; "
                         f"episodes that fail are tried again next week")
        else:
            notes.append(f"TranscriptAPI answered (HTTP {e.code} to an empty request, as expected)")
    except Exception as e:
        warns.append(f"TranscriptAPI did not answer ({type(e).__name__}: {str(e)[:100]}): no new "
                     f"episodes can be fetched if this holds; the rest of the run goes on")


def optional_tools(notes):
    missing = [t for t in ("pdftoppm", "tesseract") if not shutil.which(t)]
    if missing:
        notes.append("optional tools not installed: " + ", ".join(missing)
                     + " (a scanned report PDF will be a recorded gap)")
    try:
        import bs4  # noqa: F401
    except ImportError:
        notes.append("the bs4 module is not installed (only scripts/build_email.py needs it, "
                     "in a send session)")
    notes.append("connectors are not visible to a script. The run expects: Gmail (to read "
                 "newsletters and to email the report to Jamie), Slack (to send the report), and "
                 "web fetch and search (reports, launches, news). Resend is optional (two "
                 "read-only tools, for delivery figures). If the session lacks Gmail or Slack, "
                 "log it and say so first in the report")


def open_run(root, today):
    """Start today's run: clear what an earlier run left, then write
    _state/run.json. Returns (the list of things cleared, the run record, one
    line about the last edition's working files or None when the run was
    already open and nothing was looked at)."""
    state = os.path.join(root, "_state")
    os.makedirs(state, exist_ok=True)
    run = dl.read_run(root)
    iso = today.isoformat()
    cleared, kept, edition_line = [], 0, None
    if run.get("run_date") != iso:
        import collect_evidence as ce
        # The last edition's working files go first: a new run must never see
        # last week's review files. A refusal (today's edition is recorded) is
        # said and the run opens all the same.
        removed, recorded = clear_edition_files(root, today)
        if recorded is not None:
            edition_line = (f"kept the edition's working files (_state/review/, _state/edition.json and the "
                            f"rest): Version {recorded} was recorded today and they are its own")
        else:
            edition_line = ("cleared the last edition's working files: "
                            + (", ".join(removed) if removed else "nothing was there")
                            + ". _state/review/ is ready")
        no_use = ce.clear_leftovers(root, today, dl.window_days(root))
        for c in no_use:
            cleared.append(f"{c['file']} ({c['why']}" + (f": {c['detail']}" if c.get("detail") else "") + ")")
        kept = len(glob.glob(os.path.join(state, "evidence", "items", "*.json")))
        # A side file an earlier run never merged still holds index lines nobody
        # will write again, so merge before clearing.
        leftover_tsv = glob.glob(os.path.join(state, "evidence", "tsv", "*.tsv"))
        if leftover_tsv:
            merged = ce.merge_tsv(root, [])
            if merged["added"] or merged["updated"]:
                cleared.append(f"(merged {merged['added'] + merged['updated']} index line(s) an earlier "
                               f"run left in its side files)")
        for path in leftover_tsv:
            os.remove(path)
            cleared.append(os.path.relpath(path, root))
        # Rejected handovers are kept while their item could still matter, then go.
        settled = ce.settled_featured(root, today)
        for path in glob.glob(os.path.join(state, "evidence", "rejected", "*")):
            if path.endswith(".reason.txt"):
                continue
            try:
                h = json.load(open(path, encoding="utf-8"))
                on = dl.parse_date((h.get("rejected") or {}).get("on")) if isinstance(h, dict) else None
                gone = bool(ce.leftover_reason(h, today, dl.window_days(root), settled))
            except (OSError, ValueError):
                h, on, gone = None, None, False
            if on is None:                    # not JSON: the date is in the note written beside it
                try:
                    on = dl.parse_date(open(path + ".reason.txt", encoding="utf-8").read()[len("Rejected on "):][:10])
                except OSError:
                    on = None
            # (never the file's own timestamp: a fresh clone makes every file new)
            if gone or on is None or (today - on).days > dl.window_days(root):
                for victim in (path, path + ".reason.txt"):
                    if os.path.exists(victim):
                        os.remove(victim)
                cleared.append(os.path.relpath(path, root))
        for name in ("fetch-summary.json", "run-report.json", "run-check.json", "evidence/sweep.json",
                     "evidence/reports.json"):
            path = os.path.join(state, name)
            if not os.path.exists(path):
                continue
            try:
                same_day = json.load(open(path, encoding="utf-8")).get("date") == iso
            except (OSError, ValueError, AttributeError):
                same_day = False
            if not same_day:
                os.remove(path)
                cleared.append(os.path.relpath(path, root))
        for name in ("to-grab.md",):
            path = os.path.join(state, name)
            if os.path.exists(path):
                os.remove(path)
                cleared.append(os.path.relpath(path, root))
        events = os.path.join(state, "run-events.jsonl")
        if os.path.exists(events) and os.path.getsize(events):
            open(events, "w").close()
            cleared.append("_state/run-events.jsonl (emptied)")
        _, head = git(root, "rev-parse", "HEAD")
        run = {"run_date": iso, "edition_date": dl.monday_for(today).isoformat(),
               "opened_at": datetime.datetime.now().isoformat(timespec="seconds"),
               "head": head if len(head) == 40 else None, "handovers_carried": kept,
               "handovers_cleared": no_use}
        with open(os.path.join(state, "run.json"), "w", encoding="utf-8") as f:
            json.dump(run, f, indent=1)
            f.write("\n")
    for sub in ("evidence/items", "evidence/tsv"):
        os.makedirs(os.path.join(state, sub), exist_ok=True)
    return cleared, run, edition_line


NEW_EDITION_FILES = ("_state/review", "_state/edition.json", "_state/edit-notes.md", "_state/page.txt",
                     "_state/public.html")


def clear_edition_files(root, today):
    """Clear the working files of the last edition, whatever git thinks of
    them, so the editor and the reviewers start from nothing. Returns (what
    was removed, None), or ([], the version) when nothing was touched because
    that version was recorded today and these are its working files. One
    rule, used by --new-edition and by the opening of a run."""
    pending = None
    try:
        pending = json.load(open(os.path.join(root, "_state", "pending-review.json"), encoding="utf-8"))
    except (OSError, ValueError):
        pass
    if isinstance(pending, dict) and pending.get("run_date") == today.isoformat():
        return [], pending.get("version")
    removed = []
    for rel in NEW_EDITION_FILES:
        path = os.path.join(root, rel)
        if os.path.isdir(path):
            if os.listdir(path):
                removed.append(rel + "/")
            shutil.rmtree(path)
        elif os.path.exists(path):
            os.remove(path)
            removed.append(rel)
    os.makedirs(os.path.join(root, "_state", "review"), exist_ok=True)
    return removed, None


def new_edition(root, today):
    """--new-edition: clear the last edition's working files and say what
    went. Refuses, with exit 1, once today's edition has been recorded."""
    removed, recorded = clear_edition_files(root, today)
    if recorded is not None:
        print(f"Not cleared: Version {recorded} was recorded today, and these are its "
              f"working files. To change that edition follow docs/PUBLISH.md.")
        return 1
    print("Cleared for a new edition: " + (", ".join(removed) if removed else "nothing was there")
          + ". _state/review/ is ready.")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="check only: do not open the run or clear anything")
    ap.add_argument("--new-edition", action="store_true",
                    help="clear the last edition's working files (step 3) and do nothing else")
    ap.add_argument("--offline", action="store_true",
                    help="skip everything that needs the network or git (tests)")
    ap.add_argument("--date", default=None, help="override today, YYYY-MM-DD (tests)")
    ap.add_argument("--root", default=dl.ROOT, help="repo root (tests)")
    a = ap.parse_args()
    if a.new_edition:
        sys.exit(new_edition(a.root, dl.today(a.date)))
    today = dl.today(a.date, follow_run=False)        # preflight decides the run date: the clock's
    stops, warns, notes = [], [], []
    real = os.path.realpath(a.root) == os.path.realpath(dl.ROOT)

    if not a.offline:
        check_git(a.root, stops, warns, notes, network=True)
    site = check_files(a.root, stops, warns, notes)
    if not a.offline:
        check_site(site, stops)
        check_site_clone(a.root, site, warns)
        check_transcripts(warns, notes)
    else:
        notes.append("offline: the git, site repo and TranscriptAPI checks were skipped")
    optional_tools(notes)

    go = not stops
    cleared, run, edition_line = [], {}, None
    if go and not a.check:
        cleared, run, edition_line = open_run(a.root, today)
    if real and not a.check:
        runlog.record("preflight", outcome="go" if go else "stop", stops=stops, warnings=warns)
        for s in stops:
            dl.log_row("preflight", s, severity="blocked", phase="0 preflight", date=today.isoformat(), root=a.root)
        for w in warns:
            dl.log_row("preflight", w, severity="degraded", phase="0 preflight", date=today.isoformat(), root=a.root)

    edition = dl.monday_for(today)
    print(f"Preflight for the run of {today.isoformat()} "
          f"(edition date {dl.ordinal_date(edition)}; window from "
          f"{(today - datetime.timedelta(days=dl.window_days(a.root))).isoformat()} to {today.isoformat()}).")
    for s in stops:
        print(f"  STOP: {s}")
    for w in warns:
        print(f"  warning: {w}")
    for n in notes:
        print(f"  note: {n}")
    if go and not a.check:
        if cleared:
            print(f"  opened today's run and cleared {len(cleared)} file(s) left by earlier runs:")
            for c in cleared[:12]:
                print(f"    {c}")
            if len(cleared) > 12:
                print(f"    and {len(cleared) - 12} more")
        else:
            print(f"  today's run is open (opened at {run.get('opened_at')}); nothing left by earlier runs to clear")
        if edition_line:
            print(f"  {edition_line}")
        if run.get("handovers_carried"):
            print(f"  {run['handovers_carried']} handover(s) from earlier weeks are kept: their items are still "
                  f"in the window and have not been featured. Do not read those sources again")
    if go:
        print("GO." + (" Warnings above go first in the report." if warns else ""))
        sys.exit(0)
    print(f"STOP: {len(stops)} reason(s) above. Do only the save and the report, with these reasons first.")
    sys.exit(1)


if __name__ == "__main__":
    main()
