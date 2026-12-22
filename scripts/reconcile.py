#!/usr/bin/env python3
"""
Make the record match what happened to last week's edition. Run it at the start
of every weekly run, before anything is built.

    python3 scripts/reconcile.py [--dry-run]

It reads _state/pending-review.json, looks the pull request up with
`gh api repos/<site repo>/pulls/<number>` (a read; this script never writes to
GitHub) and exits with one of four codes:

    0    nothing was pending, or the pull request was merged: the edition was
         published, the record stands, the pending file is removed. Carry on.
    10   the pull request is still open. Jamie has not decided. Nothing is
         changed except _state/publish-report.json, which now says last week's
         edition is still waiting. Gather as usual; build NO new edition.
    11   the pull request was closed without merging. The record is undone:
         its featured-log rows are removed, digest/version.txt goes back to the
         version before it, its archive copies move to
         digest/published/not-published/, the decision is logged, the pending
         file is removed. Carry on and build this week's edition.
    2    cannot tell (no gh, no network, pull request not found, pending file
         unreadable). Hard stop: build nothing, save and report. The record is
         left as it is; _state/publish-report.json now says nothing was
         proposed and why.

    --dry-run          print what it would do and exit with the same code; change nothing
    --pr-json <file>   use a saved copy of the pull request JSON instead of calling gh
                       (tests, or when gh is not available and it was read another way)
    --root <dir>       work in a copy of the repo (tests)
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import digestlib as dl
import build_page as bp

OK, OPEN, CLOSED, CANNOT_TELL = 0, 10, 11, 2


class CannotTell(Exception):
    pass


def cannot_tell(msg):
    raise CannotTell(msg)


def stop(root, msg, dry):
    """The hard stop. The record is not touched; the report is, so it cannot
    go out still describing last week as this week's result."""
    print(f"reconcile: CANNOT TELL what happened to last week's edition. {msg}", file=sys.stderr)
    print("reconcile: this is a hard stop. Build no edition; save and report.", file=sys.stderr)
    if dry:
        return CANNOT_TELL
    path = os.path.join(root, "_state", "publish-report.json")
    try:
        report = json.load(open(path, encoding="utf-8"))
        if not isinstance(report, dict):
            report = {}
    except (OSError, json.JSONDecodeError):
        report = {}
    report.update({"date": dl.today().isoformat(), "proposed": False, "awaiting_previous": None,
                   "blocked_by": "reconcile.py could not tell what happened to last week's "
                                 f"edition, so no edition was built. {msg}"})
    try:
        write_json(path, report)
    except OSError:
        pass
    bp.record_event(root, "reconcile", outcome="cannot_tell", why=msg)
    return CANNOT_TELL


def fetch_pr(repo, number):
    """The pull request as GitHub describes it. Two tries, then give up."""
    cmd = ["gh", "api", f"repos/{repo}/pulls/{number}"]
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
                last = (r.stderr or r.stdout).strip().splitlines()[-1:] or ["gh failed"]
                last = last[0][:300]
                if "404" in last or "Not Found" in last:
                    break                      # asking again will not find it
        if attempt == 1:
            time.sleep(5)
    cannot_tell(f"`{' '.join(cmd)}` failed: {last}")


def write_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)


def still_open(root, pending, site, dry):
    version, pr_url = pending.get("version"), pending.get("pr_url")
    print(f"Version {version} ({pending.get('edition_date')}) is still waiting for Jamie's review.")
    print(f"Pull request: {pr_url}")
    print(f"Preview: {pending.get('review_url') or site.get('review_url', '')}")
    print("Leave it exactly as it is. Gather as usual, build no new edition this week.")
    waiting = {"version": version, "edition_date": pending.get("edition_date"), "pr_url": pr_url,
               "pr_number": pending.get("pr_number"),
               "review_url": pending.get("review_url") or site.get("review_url", "")}
    path = os.path.join(root, "_state", "publish-report.json")
    try:
        report = json.load(open(path, encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        report = None
    if not isinstance(report, dict) or report.get("version") != version:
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
        write_json(path, report)
        bp.record_event(root, "reconcile", outcome="open", version=version, pr_url=pr_url)
    return OPEN


def merged(root, pending, pending_path, dry):
    print(f"Version {pending.get('version')} ({pending.get('edition_date')}) was merged: "
          f"{pending.get('pr_url')}")
    print("The record stands: version, featured-log rows and archive copies are kept.")
    if dry:
        print("dry run: would remove _state/pending-review.json.")
    else:
        os.remove(pending_path)
        bp.record_event(root, "reconcile", outcome="merged", version=pending.get("version"),
                        pr_url=pending.get("pr_url"))
        print("removed _state/pending-review.json")
    return OK


def closed_unmerged(root, pending, pending_path, dry):
    version = pending.get("version")
    back_to = pending.get("previous_live_version")
    if not isinstance(back_to, int):
        back_to = version - 1
    rows = [r for r in pending.get("featured_rows") or [] if isinstance(r, str)]
    ids = {r.split("\t")[2] for r in rows if r.count("\t") >= 2}
    run_date = pending.get("run_date")

    log_path = os.path.join(root, "digest", "featured-log.tsv")
    try:
        lines = open(log_path, encoding="utf-8").read().splitlines()
    except OSError:
        cannot_tell("digest/featured-log.tsv cannot be read, so its rows cannot be removed.")

    def ours(line):
        if line in rows:
            return True
        cols = line.split("\t")
        # The row was touched since it was written: same id, same run date.
        return len(cols) >= 3 and not line.startswith("#") and cols[2] in ids and cols[0] == run_date
    keep = [l for l in lines if not ours(l)]
    taken = len(lines) - len(keep)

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
    print(f"Undoing its record: {taken} featured-log row(s) removed (of {len(rows)} recorded), "
          f"digest/version.txt back to {back_to}, {len(moves)} archive file(s) moved to "
          "digest/published/not-published/.")
    if taken != len(rows):
        print(f"note: {len(rows) - taken} recorded row(s) were not found in the featured log.")
    if dry:
        for src, dst in moves:
            print(f"dry run: would move {os.path.relpath(src, root)} to {os.path.relpath(dst, root)}")
        print("dry run: would log the decision and remove _state/pending-review.json.")
        return CLOSED

    with open(log_path + ".tmp", "w", encoding="utf-8") as f:
        f.write("\n".join(keep) + "\n")
    os.replace(log_path + ".tmp", log_path)
    with open(os.path.join(root, "digest", "version.txt"), "w", encoding="utf-8") as f:
        f.write(f"{back_to}\n")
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
                    rows_removed=taken, pr_url=pending.get("pr_url"))
    print("logged the decision and removed _state/pending-review.json")
    return CLOSED


def main(argv=None):
    ap = argparse.ArgumentParser(description="Reconcile last week's edition with its pull request.")
    ap.add_argument("--dry-run", action="store_true", help="print what it would do, change nothing")
    ap.add_argument("--pr-json", help="a saved copy of the pull request JSON, instead of calling gh")
    ap.add_argument("--root", default=dl.ROOT, help="work in a copy of the repo (tests)")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    try:
        return reconcile(root, a)
    except CannotTell as e:
        return stop(root, str(e), a.dry_run)


def reconcile(root, a):
    pending_path = os.path.join(root, "_state", "pending-review.json")
    if not os.path.exists(pending_path):
        print("Nothing to reconcile: there is no _state/pending-review.json.")
        return OK
    try:
        pending = json.load(open(pending_path, encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        cannot_tell(f"_state/pending-review.json cannot be read ({e}).")
    number, version = pending.get("pr_number"), pending.get("version")
    if not isinstance(number, int) or not isinstance(version, int):
        cannot_tell("_state/pending-review.json has no pull request number or no version.")
    try:
        site = dl.load_config(root).get("site") or {}
    except dl.ConfigError as e:
        cannot_tell(str(e))
    repo = site.get("repo")
    if not repo:
        cannot_tell("config/config.yaml has no site.repo.")

    if a.pr_json:
        try:
            pr = json.load(open(a.pr_json, encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            cannot_tell(f"{a.pr_json} cannot be read ({e}).")
    else:
        pr = fetch_pr(repo, number)
    # What GitHub says is data. Only these three fields are read.
    if not isinstance(pr, dict) or pr.get("number") != number:
        cannot_tell(f"The answer is not pull request {number} of {repo}.")
    state = pr.get("state")
    if pr.get("merged") is True or pr.get("merged_at"):
        return merged(root, pending, pending_path, a.dry_run)
    if state == "open":
        return still_open(root, pending, site, a.dry_run)
    if state == "closed":
        return closed_unmerged(root, pending, pending_path, a.dry_run)
    cannot_tell(f"Pull request {number} has a state this script does not know: {state!r}.")


if __name__ == "__main__":
    sys.exit(main())
