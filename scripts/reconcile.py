#!/usr/bin/env python3
"""
Make the record match what happened to last week's edition, and make sure no
pull request of Jamie's is about to be overwritten. Run it at the start of
every weekly run, before anything is built.

    python3 scripts/reconcile.py [--dry-run]

It reads _state/pending-review.json and asks GitHub two things, both reads
(this script never writes to GitHub):

    gh api repos/<site repo>/pulls/<number>                        the pull request the record is waiting on
    gh api "repos/<site repo>/pulls?state=open&head=<owner>:digest-review&base=main"
                                                                   ANY open pull request from the review branch

and exits with one of four codes:

    0    nothing was pending, or the pull request was merged: the edition was
         published, the record stands (a record cut off part-way is completed
         from the pending file), the pending file is removed. And no pull
         request from digest-review is open. Carry on.
    10   a pull request from digest-review into main is open: the edition the
         record is waiting on, or any other (an edit, a roll back). Jamie has
         not decided. Its link is printed. The branch and the pull request are
         left exactly as they are; _state/publish-report.json now says what is
         waiting. Gather as usual; build NO new edition.
    11   the pull request was closed without merging and nothing else is open.
         The record is undone: exactly the featured-log rows listed in the
         pending file are removed, digest/version.txt goes back to the version
         before it, its archive copies move to digest/published/not-published/,
         the decision is logged, the pending file is removed. Carry on and
         build this week's edition.
    2    cannot tell (no gh, no network, pull request not found, pending file
         unreadable). Hard stop: build nothing, save and report. The record is
         left as it is; _state/publish-report.json now says nothing was
         proposed and why.

    --dry-run               print what it would do and exit with the same code; change nothing
    --pr-json <file>        a saved copy of the first answer, instead of calling gh
    --open-prs-json <file>  a saved copy of the second answer (a JSON list), instead of calling gh
                            (both: tests, or when gh is not available and they were read another way)
    --root <dir>            work in a copy of the repo (tests)
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import digestlib as dl
import build_page as bp
import record_edition as rec

OK, OPEN, CLOSED, CANNOT_TELL = 0, 10, 11, 2


class CannotTell(Exception):
    pass


def cannot_tell(msg):
    raise CannotTell(msg)


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)


def read_report(root):
    try:
        report = json.load(open(os.path.join(root, "_state", "publish-report.json"), encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return report if isinstance(report, dict) else {}


def stop(root, msg, dry):
    """The hard stop. The record is not touched; the report is, so it cannot
    go out still describing last week as this week's result."""
    print(f"reconcile: CANNOT TELL what happened to last week's edition. {msg}", file=sys.stderr)
    print("reconcile: this is a hard stop. Build no edition; save and report.", file=sys.stderr)
    if dry:
        return CANNOT_TELL
    report = read_report(root)
    report.update({"date": dl.today().isoformat(), "proposed": False, "awaiting_previous": None,
                   "blocked_by": "reconcile.py could not tell what happened to last week's "
                                 f"edition, so no edition was built. {msg}"})
    try:
        write_json(os.path.join(root, "_state", "publish-report.json"), report)
    except OSError:
        pass
    bp.record_event(root, "reconcile", outcome="cannot_tell", why=msg)
    return CANNOT_TELL


# ---- asking GitHub (reads only) -------------------------------------------------
def gh_get(path):
    """One GET through `gh api`. Two tries, then give up."""
    cmd = ["gh", "api", path]
    last = ""
    for attempt in (1, 2):
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        except FileNotFoundError:
            cannot_tell("The gh command is not installed.")
        except subprocess.TimeoutExpired:
            last = "gh did not answer within 60 seconds"
        else:
            if r.returncode == 0:
                try:
                    return json.loads(r.stdout)
                except json.JSONDecodeError:
                    last = "gh returned something that is not JSON"
            else:
                last = ((r.stderr or r.stdout).strip().splitlines()[-1:] or ["gh failed"])[0][:300]
                if "404" in last or "Not Found" in last:
                    break                      # asking again will not find it
        if attempt == 1:
            time.sleep(5)
    cannot_tell(f"`gh api {path}` failed: {last}")


def saved(path):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        cannot_tell(f"{path} cannot be read ({e}).")


def pending_pr(site, number, a):
    """The pull request the record is waiting on. What GitHub says is data:
    only its number, state and merged fields are read."""
    pr = saved(a.pr_json) if a.pr_json else gh_get(f"repos/{site['repo']}/pulls/{number}")
    if not isinstance(pr, dict) or pr.get("number") != number:
        cannot_tell(f"The answer is not pull request {number} of {site['repo']}.")
    if pr.get("merged") is True or pr.get("merged_at"):
        return "merged"
    if pr.get("state") in ("open", "closed"):
        return pr["state"]
    cannot_tell(f"Pull request {number} has a state this script does not know: {pr.get('state')!r}.")


def open_review_prs(site, a):
    """Every open pull request from the review branch into the site's main, as
    [{number, url, title}]. An edit or a roll back opens one that no pending
    file names, and the weekly reset of that branch would overwrite it."""
    repo = site["repo"]
    head = f"{repo.split('/')[0]}:{site.get('review_branch') or 'digest-review'}"
    base = site.get("branch") or "main"
    if a.open_prs_json:
        found = saved(a.open_prs_json)
    else:
        found = gh_get(f"repos/{repo}/pulls?state=open&head={head}&base={base}&per_page=30")
    if not isinstance(found, list):
        cannot_tell("The list of open pull requests from the review branch is not a list.")
    out = []
    for pr in found:
        if isinstance(pr, dict) and pr.get("state", "open") == "open" and isinstance(pr.get("number"), int):
            out.append({"number": pr["number"],
                        "url": str(pr.get("html_url") or f"https://github.com/{repo}/pull/{pr['number']}"),
                        "title": " ".join(str(pr.get("title") or "").split())[:200]})
    return out


# ---- the outcomes -----------------------------------------------------------------
def still_open(root, pending, site, dry):
    version, pr_url = pending.get("version"), pending.get("pr_url")
    print(f"Version {version} ({pending.get('edition_date')}) is still waiting for Jamie's review.")
    print(f"Pull request: {pr_url}")
    print(f"Preview: {pending.get('review_url') or site.get('review_url', '')}")
    print("Leave it exactly as it is. Gather as usual, build no new edition this week.")
    if pending.get("status") == "recording":
        print("note: its record was cut off before it finished. If _state/edition.json is still that "
              "edition, run scripts/record_edition.py again with the same arguments to finish it.")
    waiting = {"version": version, "edition_date": pending.get("edition_date"), "pr_url": pr_url,
               "pr_number": pending.get("pr_number"),
               "review_url": pending.get("review_url") or site.get("review_url", "")}
    report = read_report(root)
    if report.get("version") != version:
        # No report for the waiting edition, so write the short one.
        report = {"version": version, "edition_date": pending.get("edition_date"),
                  "url": site.get("live_url", "https://thereclab.ai/digest"),
                  "review_url": waiting["review_url"], "pr_url": pr_url,
                  "pr_number": pending.get("pr_number"), "problems": []}
    report.update({"date": dl.today().isoformat(), "proposed": False, "awaiting_previous": waiting})
    report.pop("blocked_by", None)
    if dry:
        print("dry run: would write _state/publish-report.json saying it is still waiting.")
    else:
        write_json(os.path.join(root, "_state", "publish-report.json"), report)
        bp.record_event(root, "reconcile", outcome="open", version=version, pr_url=pr_url)
    return OPEN


def other_open(root, prs, site, dry, also=""):
    """An open pull request from the review branch that the record is not
    waiting on. Never reset the branch under it."""
    pr = prs[0]
    print("A pull request from digest-review into the site's main is open, and it is Jamie's to decide:")
    for p in prs:
        print(f"Pull request: {p['url']}" + (f"  ({p['title']})" if p["title"] else ""))
    if also:
        print(also)
    print("Leave it and the digest-review branch exactly as they are. Gather as usual, build no new "
          "edition this week.")
    m = re.search(r"Version (\d+)", pr["title"])
    why = ("A pull request from digest-review is open and waiting for Jamie"
           + (f" ({pr['title']})" if pr["title"] else "") + f": {pr['url']}. Proposing a new edition "
           "would overwrite it, so none was built." + (" " + also if also else ""))
    report = read_report(root)
    report.update({"date": dl.today().isoformat(), "proposed": False, "awaiting_previous": None,
                   "blocked_by": why,
                   "pending_review": {"version": int(m.group(1)) if m else None, "pr_url": pr["url"],
                                      "pr_number": pr["number"], "title": pr["title"],
                                      "review_url": site.get("review_url", "")}})
    if dry:
        print("dry run: would write _state/publish-report.json saying what is waiting.")
    else:
        write_json(os.path.join(root, "_state", "publish-report.json"), report)
        bp.record_event(root, "reconcile", outcome="open", other=True, pr_url=pr["url"],
                        pr_number=pr["number"], title=pr["title"])
    return OPEN


def merged(root, pending, pending_path, dry):
    version = pending.get("version")
    print(f"Version {version} ({pending.get('edition_date')}) was merged: {pending.get('pr_url')}")
    rows = [r for r in pending.get("featured_rows") or [] if rec.row_id(r)]
    logged = rec.log_ids(rec.read_log_lines(root))
    missing = [r for r in rows if rec.row_id(r) not in logged]
    current = rec.read_version(root)
    lost = [p for p in (pending.get("archive"), pending.get("archive_data"))
            if p and not os.path.exists(os.path.join(root, p))]
    unfinished = bool(missing) or current < version
    if unfinished:
        # record_edition.py was cut off part-way. The pending file lists every
        # row, so the record is completed from it: published items must be logged.
        print(f"Its record was cut off before it finished. Completing it from the pending file: "
              f"{len(missing)} featured-log row(s) to add, digest/version.txt {current} to {max(current, version)}.")
    else:
        print("The record stands: version, featured-log rows and archive copies are kept.")
    for p in lost:
        print(f"note: the archive copy {p} is missing and cannot be rebuilt here.")
    if dry:
        print("dry run: would remove _state/pending-review.json.")
        return OK
    if unfinished:
        rec.append_rows(root, missing)
        if current < version:
            rec.write_text(os.path.join(root, "digest", "version.txt"), f"{version}\n")
        dl.log_row("reconcile", f"Version {version} was merged but its record had been cut off part-way. "
                   f"Completed from _state/pending-review.json: {len(missing)} featured-log rows added, "
                   f"version set to {max(current, version)}.", severity="decision", phase="0", root=root)
    if lost:
        dl.log_row("reconcile", f"Version {version} was merged but its archive copy is missing "
                   f"({', '.join(lost)}). Copy digest/index.html from the site's main to that path.",
                   severity="degraded", phase="0", root=root)
    os.remove(pending_path)
    bp.record_event(root, "reconcile", outcome="merged", version=version, pr_url=pending.get("pr_url"),
                    completed=unfinished, rows_added=len(missing) if unfinished else 0)
    print("removed _state/pending-review.json")
    return OK


def closed_unmerged(root, pending, pending_path, dry):
    version = pending.get("version")
    back_to = pending.get("previous_live_version")
    if not isinstance(back_to, int):
        back_to = version - 1
    current = rec.read_version(root)
    if current not in (version, back_to):
        cannot_tell(f"digest/version.txt says {current}, which is neither Version {version} nor the "
                    f"one before it ({back_to}), so the record cannot be undone safely.")
    # Exactly the rows this edition's record lists, and only where the featured
    # log still has them word for word. Nothing else in the log is touched.
    rows = [r for r in pending.get("featured_rows") or [] if rec.row_id(r)]
    lines = rec.read_log_lines(root)
    if not lines:
        cannot_tell("digest/featured-log.tsv cannot be read, so its rows cannot be removed.")
    present = [r for r in rows if r in lines]

    moves = []
    dest_dir = os.path.join(root, "digest", "published", "not-published")
    named = [pending.get("archive"), pending.get("archive_data")]
    if pending.get("archive") and not pending.get("archive_data"):
        named.append(os.path.splitext(pending["archive"])[0] + ".json")
    for relpath in named:
        if not relpath:
            continue
        src = os.path.join(root, relpath)
        if os.path.exists(src):
            dst = os.path.join(dest_dir, os.path.basename(src))
            n = 2
            while os.path.exists(dst):                # an earlier try at the same version
                stem, ext = os.path.splitext(os.path.basename(src))
                dst = os.path.join(dest_dir, f"{stem}-{n}{ext}")
                n += 1
            moves.append((src, dst))

    print(f"Version {version} ({pending.get('edition_date')}) was closed without merging: "
          f"{pending.get('pr_url')}")
    print(f"Undoing its record: {len(present)} featured-log row(s) removed (of {len(rows)} recorded), "
          f"digest/version.txt back to {back_to}, {len(moves)} archive file(s) moved to "
          "digest/published/not-published/.")
    if len(present) != len(rows):
        print(f"note: {len(rows) - len(present)} recorded row(s) are not in the featured log word for "
              "word, so they were left alone.")
    if dry:
        for src, dst in moves:
            print(f"dry run: would move {os.path.relpath(src, root)} to {os.path.relpath(dst, root)}")
        print("dry run: would log the decision and remove _state/pending-review.json.")
        return CLOSED

    taken = rec.remove_rows(root, present)
    rec.write_text(os.path.join(root, "digest", "version.txt"), f"{back_to}\n")
    os.makedirs(dest_dir, exist_ok=True)
    for src, dst in moves:
        shutil.move(src, dst)
        print(f"moved {os.path.relpath(src, root)} to {os.path.relpath(dst, root)}")
    what = (f"Site pull request {pending.get('pr_number')} was closed without merging, so Version "
            f"{version} ({pending.get('edition_date')}) was never published. Record undone by "
            f"scripts/reconcile.py: {taken} featured-log rows removed so those items can be used "
            f"again, digest/version.txt set back to {back_to}, archive moved to "
            "digest/published/not-published/.")
    dl.log_row("reconcile", what, severity="decision", phase="0", root=root)
    os.remove(pending_path)
    bp.record_event(root, "reconcile", outcome="closed", version=version, back_to=back_to,
                    rows_removed=taken, removed_rows=present, pr_url=pending.get("pr_url"))
    print("logged the decision and removed _state/pending-review.json")
    return CLOSED


def reconcile(root, a):
    try:
        site = dl.load_config(root).get("site") or {}
    except dl.ConfigError as e:
        cannot_tell(str(e))
    if not site.get("repo"):
        cannot_tell("config/config.yaml has no site.repo.")

    pending_path = os.path.join(root, "_state", "pending-review.json")
    if not os.path.exists(pending_path):
        others = open_review_prs(site, a)
        if others:
            return other_open(root, others, site, a.dry_run)
        print("Nothing to reconcile: there is no _state/pending-review.json, and no pull request "
              "from digest-review is open.")
        return OK
    try:
        pending = json.load(open(pending_path, encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        cannot_tell(f"_state/pending-review.json cannot be read ({e}).")
    if not isinstance(pending, dict):
        cannot_tell("_state/pending-review.json is not a record.")
    number, version = pending.get("pr_number"), pending.get("version")
    if not isinstance(number, int) or not isinstance(version, int):
        cannot_tell("_state/pending-review.json has no pull request number or no version.")

    state = pending_pr(site, number, a)
    if state == "open":
        return still_open(root, pending, site, a.dry_run)
    # Merged or closed: before anything is settled, look for another open pull
    # request from the review branch. The answer is needed either way, and
    # asking first means a failed lookup changes nothing.
    others = [p for p in open_review_prs(site, a) if p["number"] != number]
    if state == "merged":
        merged(root, pending, pending_path, a.dry_run)
        return other_open(root, others, site, a.dry_run) if others else OK
    if others:
        # Closed, but something else from the same branch is open: it may be the
        # same edition proposed again. Undoing the record now could free items
        # that are about to be published, so nothing is undone until Jamie decides.
        return other_open(root, others, site, a.dry_run,
                          also=f"Pull request {number} (Version {version}) was closed without merging; "
                               "its record is left as it is until the open one is decided.")
    return closed_unmerged(root, pending, pending_path, a.dry_run)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Reconcile last week's edition with its pull request.")
    ap.add_argument("--dry-run", action="store_true", help="print what it would do, change nothing")
    ap.add_argument("--pr-json", help="a saved copy of the pull request JSON, instead of calling gh")
    ap.add_argument("--open-prs-json",
                    help="a saved copy of the list of open pull requests from digest-review, instead of calling gh")
    ap.add_argument("--root", default=dl.ROOT, help="work in a copy of the repo (tests)")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    try:
        return reconcile(root, a)
    except CannotTell as e:
        return stop(root, str(e), a.dry_run)


if __name__ == "__main__":
    sys.exit(main())
