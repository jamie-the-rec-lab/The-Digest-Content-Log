#!/usr/bin/env python3
"""
Record an edition once its pull request is open: the version number, the
featured log, the archive copies and the two state files the next steps read.

    python3 scripts/record_edition.py _state/edition.json --pr <number> --pr-url <url> --site-commit <sha>
                                      [--preview-built yes|no] [--problem "<text>"]...

Every check runs first. Then it writes, in this order:

    _state/pending-review.json               status "recording": what reconcile.py needs to undo this
    digest/featured-log.tsv                  one row added per item: run date, source, id, title
    digest/version.txt                       the new version number
    digest/published/<monday>-v<N>.html      the public page, byte for byte (_state/public.html)
    digest/published/<monday>-v<N>.json      the edition data it was built from
    _state/publish-report.json               what health_report.py reads
    _state/pending-review.json               status "recorded"

The undo record is written first, so a run cut off part-way can always be
finished (run the same command again: nothing is added twice) or undone
(reconcile.py). Rows are only ever ADDED here. This mode never deletes or
rewrites a row of the featured log.

It refuses (exit 1, nothing written) if the edition data is not valid, the public
page was not built from this data, the version does not follow
digest/version.txt, an earlier edition is still waiting to be reconciled (the
same version number with another run date included: that would replace it), or
an item's id is already in the featured log. With `--dry-run` and no pull
request it makes all those checks and writes nothing: run it before proposing.

After Jamie asks for a change to an edition already proposed (edit
_state/edition.json, rebuild with build_page.py, push, then):

    python3 scripts/record_edition.py _state/edition.json --edit --site-commit <sha>
                                      [--removed <id>]... [--added <id>]... [--preview-built yes|no]

`--edit` overwrites this version's two archive copies and the site commit. The
featured log must still match the page: an item taken off the page needs
`--removed <id>` (its row, and only its row, is deleted so the item can run
another week) and an item put on it needs `--added <id>`. Without them the
edit is refused and the message names the ids.

When a run ends with nothing proposed, so the report does not show last week's
edition as this week's:

    python3 scripts/record_edition.py --not-proposed "<why>"

That writes only _state/publish-report.json (proposed false, blocked_by the
reason). If reconcile.py already wrote today's report, what it found is kept.
It is refused on a day an edition was proposed and recorded.

Other options: --public <file> (the public page, default _state/public.html),
--fact-check and --checks-passed (override what is read from _state/review/),
--dry-run (say what would be written, write nothing), --root <dir> (tests).
"""

import argparse
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import digestlib as dl
import build_page as bp

LOG_HEADER = ("# date_featured\tsource\titem_id\ttitle  (dedup key = item_id: library "
              "'Folder/file.md', or URL/synthetic id for web-only)\n")


def fail(msg):
    print(f"record_edition: {msg}", file=sys.stderr)
    print("record_edition: nothing was written.", file=sys.stderr)
    sys.exit(1)


def rel(root, path):
    return os.path.relpath(path, root).replace(os.sep, "/")


def read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except OSError:
        return None
    except json.JSONDecodeError as e:
        fail(f"{path} is not valid JSON ({e}). Fix or remove it first.")


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def read_version(root):
    try:
        return int(open(os.path.join(root, "digest", "version.txt"), encoding="utf-8").read().strip())
    except (OSError, ValueError):
        return 0


def read_log_lines(root):
    path = os.path.join(root, "digest", "featured-log.tsv")
    try:
        return open(path, encoding="utf-8").read().splitlines()
    except OSError:
        return []


def log_ids(lines):
    """{item id: the first row that carries it} for every data row."""
    out = {}
    for line in lines:
        if not line.strip() or line.startswith("#"):
            continue
        cols = line.split("\t")
        if len(cols) >= 3:
            out.setdefault(cols[2], line)
    return out


def row_id(row):
    cols = row.split("\t") if isinstance(row, str) else []
    return cols[2] if len(cols) >= 3 else None


def append_rows(root, rows):
    """Add rows to the end of the featured log. Every byte already in the file
    is written back unchanged, and the swap is one step, so a row is never lost."""
    if not rows:
        return
    path = os.path.join(root, "digest", "featured-log.tsv")
    try:
        old = open(path, "rb").read()
    except OSError:
        old = LOG_HEADER.encode("utf-8")
    if old and not old.endswith(b"\n"):
        old += b"\n"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "wb") as f:
        f.write(old + ("\n".join(rows) + "\n").encode("utf-8"))
    os.replace(path + ".tmp", path)


def remove_rows(root, rows):
    """Delete exactly these rows (whole-line matches) from the featured log and
    return how many went. Only two callers: `--edit --removed`, and
    reconcile.py when a pull request was closed unmerged. Nothing else may."""
    wanted = set(rows)
    path = os.path.join(root, "digest", "featured-log.tsv")
    try:
        lines = open(path, "rb").read().decode("utf-8").splitlines(keepends=True)
    except OSError:
        return 0
    keep = [l for l in lines if l.rstrip("\r\n") not in wanted]
    if len(keep) != len(lines):
        with open(path + ".tmp", "wb") as f:
            f.write("".join(keep).encode("utf-8"))
        os.replace(path + ".tmp", path)
    return len(lines) - len(keep)


def row_for(view, item):
    flat = lambda s: " ".join(str(s).split())
    return "\t".join([view["run_date"].isoformat(), flat(item["source"]), item["id"], flat(item["title"])])


def page_items(view):
    return [it for sec in view["sections"] for it in sec["items"]]


def copy_data(src, dst):
    """Archive the edition data. Editing from the archive copy itself is allowed."""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst) and os.path.samefile(src, dst):
        return
    shutil.copyfile(src, dst + ".tmp")
    os.replace(dst + ".tmp", dst)


# ---- what the reviews found ---------------------------------------------------
def review_summary(root):
    """A summary of _state/review/ for the report, or None when there is
    nothing there. What counts as an open "must" is decided in one place,
    run_check.review_state, so the report cannot disagree with the run check."""
    if not os.path.isdir(os.path.join(root, "_state", "review")):
        return None
    import run_check
    st = run_check.review_state(root)
    reviewers = {}
    for name, r in (st.get("reviewers") or {}).items():
        still = r.get("open_must")
        still = len(still) if isinstance(still, (list, tuple, set)) else int(still or 0)
        reviewers[name] = {"rounds": r.get("rounds"), "pass": still == 0, "findings": r.get("findings"),
                           "must": r.get("must"), "should": r.get("should"), "open_must": still}
    scripts = {k: {"pass": bool(v.get("pass")), "findings": int(v.get("must") or 0) + int(v.get("should") or 0)}
               for k, v in (st.get("scripts") or {}).items() if isinstance(v, dict)}
    missing = list(st.get("missing") or [])
    responses = dict(st.get("responses") or {})
    if not reviewers and not scripts and not any(responses.values()):
        return None
    return {"rounds": st.get("rounds") or 0, "open_must": sum(r["open_must"] for r in reviewers.values()),
            "passed": bool(reviewers) and not missing and all(r["pass"] for r in reviewers.values()),
            "reviewers": reviewers, "missing": missing, "scripts": scripts, "responses": responses}


def fact_check_line(review):
    fc = ((review or {}).get("reviewers") or {}).get("fact-checker")
    if not fc:
        return "not recorded", "No fact-checker file was found in _state/review/."
    detail = (f"{fc['findings']} finding(s) over {fc['rounds']} round(s): {fc['must']} must, "
              f"{fc['should']} should, {fc['open_must']} must still open.")
    if not fc["pass"]:
        return "failed", detail
    return ("pass" if fc["findings"] == 0 else f"corrected {fc['findings']}"), detail


# ---- the checks every mode shares ----------------------------------------------
def load_checked(root, edition_path, public_path):
    """The edition data, its view and the public page bytes, all checked."""
    try:
        ed = bp.load_edition(edition_path)
    except bp.EditionUnreadable as e:
        fail(str(e))
    try:
        names = bp.source_names(dl.load_sources(root))
    except dl.ConfigError as e:
        fail(str(e))
    errors, _ = bp.check(ed, names)
    if errors:
        fail(f"{edition_path} is not valid edition data:\n  - " + "\n  - ".join(errors))
    view = bp.build_view(ed, names)
    try:
        public = open(public_path, encoding="utf-8").read()
    except OSError as e:
        fail(f"cannot read the public page {public_path} ({e}). Run build_page.py first.")
    if bp.is_gmail(public):
        fail(f"{public_path} has a Gmail link in it, so it is not the public page.")
    if public != bp.render_html(view, bp.read_template(root), private=False):
        fail(f"{public_path} was not built from {edition_path} as it now stands. Run "
             "scripts/build_page.py again, push that page, then record it.")
    return ed, view, public


def check_pr(a, repo):
    if a.pr is None or not a.pr_url:
        fail("--pr and --pr-url are both needed.")
    want = re.compile(r"https://github\.com/[^/]+/[^/]+/pull/%d/?$" % a.pr)
    if not want.match(a.pr_url):
        fail(f"--pr-url {a.pr_url!r} is not the link to pull request {a.pr}.")
    if repo and f"github.com/{repo}/" not in a.pr_url:
        fail(f"--pr-url {a.pr_url!r} is not in the site repo {repo} (config/config.yaml).")


def check_commit(sha):
    if not sha or not re.fullmatch(r"[0-9a-f]{7,40}", sha):
        fail("--site-commit must be the commit pushed to the review branch (7 to 40 hex characters).")


def report_core(root, view, site, a, archive_rel, data_rel, review):
    fc, fc_detail = fact_check_line(review)
    if a.fact_check:
        fc = a.fact_check
    scripts = (review or {}).get("scripts") or {}
    checks = all(s["pass"] for s in scripts.values()) if scripts else None
    if a.checks_passed:
        checks = a.checks_passed == "yes"
    items = page_items(view)
    launches = []
    for it in items:
        if it["kind"] == "launch" and it["display"] not in launches:
            launches.append(it["display"])
    return {
        "date": view["run_date"].isoformat(),
        "version": view["version"],
        "edition_date": view["edition_date"],
        "url": site.get("live_url", "https://thereclab.ai/digest"),
        "proposed": True,
        "review_url": site.get("review_url", ""),
        "pr_url": a.pr_url,
        "pr_number": a.pr,
        "preview_built": {"yes": True, "no": False}.get(a.preview_built),
        "awaiting_previous": None,
        "fact_check": fc,
        "fact_check_detail": fc_detail,
        "checks_passed": checks,
        "launches": launches,
        "sections": {s["label"]: len(s["items"]) for s in view["sections"]},
        "items": len(items),
        "picks": [{"label": p["label"], "item": p["item"]["id"], "source": p["item"]["display"],
                   "title": p["item"]["title"]} for p in view["picks"]],
        "points": dl.count_points([p for p in view["points"] if not p.get("ai")]),
        "review": review,
        "build": f"digest/builds/{view['monday'].isoformat()}.html",
        "archive": archive_rel,
        "archive_data": data_rel,
        "site_commit": a.site_commit,
        # The edition data exactly as recorded, so a later check can tell whether
        # _state/edition.json is still the edition this report describes.
        "edition_sha256": dl.file_hash(a.edition),
        "problems": list(a.problem or []),
    }


# ---- the three modes -------------------------------------------------------------
def not_proposed(root, a):
    site = (dl.load_config(root).get("site") or {})
    today = dl.today().isoformat()
    path = os.path.join(root, "_state", "publish-report.json")
    existing = read_json(path)
    existing = existing if isinstance(existing, dict) else {}
    if existing.get("proposed") is True and existing.get("date") == today:
        fail(f"Version {existing.get('version')} was proposed and recorded today "
             f"({existing.get('pr_url')}). The report stands.")
    pending = read_json(os.path.join(root, "_state", "pending-review.json"))
    if existing.get("proposed") is False and existing.get("date") == today:
        # reconcile.py already wrote today's report (last week's edition still
        # open, or it could not tell). Keep what it found and add the reason.
        report = dict(existing)
        earlier = report.get("blocked_by")
        report["problems"] = list(report.get("problems") or []) + list(a.problem or [])
        if earlier and earlier != a.not_proposed and earlier not in report["problems"]:
            report["problems"].append(earlier)
    else:
        report = {
            "date": today, "version": read_version(root), "edition_date": None,
            "url": site.get("live_url", "https://thereclab.ai/digest"),
            "review_url": site.get("review_url", ""), "pr_url": None, "pr_number": None,
            "preview_built": None, "awaiting_previous": None,
            "fact_check": "not run", "checks_passed": None,
            "launches": [], "sections": {}, "items": 0, "picks": [],
            "build": None, "archive": None, "archive_data": None, "site_commit": None,
            "problems": list(a.problem or []),
        }
    try:
        review = review_summary(root)
    except Exception:
        review = None
    report.update({"proposed": False, "blocked_by": a.not_proposed, "review": review})
    if a.fact_check:
        report["fact_check"] = a.fact_check
    # An edition whose pull request has not been reconciled, whatever its state:
    # the link "to whatever is waiting" for the last message of the run.
    report["pending_review"] = ({k: pending.get(k) for k in ("version", "edition_date", "pr_url",
                                                             "pr_number", "review_url")}
                                if isinstance(pending, dict) else None)
    if a.dry_run:
        print(json.dumps(report, indent=1, ensure_ascii=False))
        return 0
    write_json(path, report)
    bp.record_event(root, "record", outcome="not_proposed", why=a.not_proposed)
    print("recorded: nothing proposed this run (" + a.not_proposed + ")")
    print("wrote _state/publish-report.json")
    return 0


def interrupted(e, what):
    print(f"record_edition: interrupted while writing ({type(e).__name__}: {e}).", file=sys.stderr)
    print(f"record_edition: {what}", file=sys.stderr)
    return 1


def record(root, a):
    site = (dl.load_config(root).get("site") or {})
    # With --dry-run and no pull request yet, every other check still runs:
    # the way to find out, before proposing, whether this edition can be recorded.
    precheck = a.dry_run and a.pr is None and not a.pr_url and not a.site_commit
    if not precheck:
        check_pr(a, site.get("repo"))
        check_commit(a.site_commit)
    public_path = a.public or os.path.join(root, "_state", "public.html")
    ed, view, public = load_checked(root, a.edition, public_path)
    n, iso, run_date = view["version"], view["monday"].isoformat(), view["run_date"].isoformat()
    archive = os.path.join(root, "digest", "published", f"{iso}-v{n}.html")
    data = os.path.join(root, "digest", "published", f"{iso}-v{n}.json")
    pending_path = os.path.join(root, "_state", "pending-review.json")
    pending = read_json(pending_path)
    if pending is not None and not isinstance(pending, dict):
        fail("_state/pending-review.json is not a record this script wrote. Hard stop: do not guess.")
    current = read_version(root)

    if pending:
        waiting = (f"Version {pending.get('version')} from the run of {pending.get('run_date')} "
                   f"(pull request {pending.get('pr_number')}) is still waiting to be reconciled.")
        if pending.get("version") != n:
            fail(waiting + " Run scripts/reconcile.py first; while that pull request is open, "
                 "no new edition is recorded.")
        if pending.get("run_date") != run_date:
            fail(waiting + f" This edition is also Version {n} but from the run of {run_date}: "
                 "recording it would replace the one that is waiting and free its items to run again. "
                 "That is a hard stop. Run scripts/reconcile.py first; a new edition takes the next number.")
        # The same edition again: a run cut off part-way, a preview confirmation,
        # or a new pull request for the same proposal. Finish from the pending file.
        previous_live = pending.get("previous_live_version")
        previous_live = previous_live if isinstance(previous_live, int) else n - 1
        own = {row_id(r): r for r in pending.get("featured_rows") or [] if row_id(r)}
    else:
        if n != current + 1:
            fail(f"the edition says Version {n} but digest/version.txt says {current}, so the next "
                 f"edition is Version {current + 1}. Replacing an edition already recorded is a hard stop.")
        if os.path.exists(archive) or os.path.exists(data):
            fail(f"{rel(root, archive)} already exists. An archived edition is never overwritten "
                 "by a new one; use --edit to correct this version.")
        previous_live, own = current, {}

    lines = read_log_lines(root)
    logged = log_ids(lines)
    if current >= 2 and not logged:
        fail(f"digest/featured-log.tsv has no rows although digest/version.txt says Version {current}. "
             "The featured log looks wiped, which is a hard stop.")
    items = page_items(view)
    clash = [it for it in items if it["id"] in logged and it["id"] not in own]
    if clash:
        fail("already in the featured log, so it cannot be featured again:\n  - "
             + "\n  - ".join(f"{it['id']}  (logged: {logged[it['id']].split(chr(9))[0]})" for it in clash))
    page_rows = [own.get(it["id"]) or row_for(view, it) for it in items]
    to_add = [r for r in page_rows if row_id(r) not in logged]
    on_page = {it["id"] for it in items}
    # Rows recorded for this edition whose item has since been cut. They stay in
    # the log and in the undo record: only --edit --removed deletes a row.
    cut_since = [r for i, r in own.items() if i not in on_page]

    try:
        review = review_summary(root)
        review_fault = None
    except Exception as e:                              # the record matters more than its summary
        review, review_fault = None, f"The review summary could not be read ({type(e).__name__}: {e})."
    report = report_core(root, view, site, a, rel(root, archive), rel(root, data), review)
    if review_fault:
        report["problems"].append(review_fault)
    if report["fact_check"] == "failed":
        report["problems"].append("The fact-check has a 'must' finding still open in its last round.")
    pending_out = {
        "status": "recording",
        "pr_number": a.pr, "pr_url": a.pr_url, "review_url": site.get("review_url", ""),
        "version": n, "edition_date": view["edition_date"], "run_date": run_date,
        "previous_live_version": previous_live,
        "archive": rel(root, archive), "archive_data": rel(root, data),
        "site_commit": a.site_commit, "edition_sha256": report["edition_sha256"],
        "featured_rows": page_rows + cut_since,
    }
    summary = (f"Version {n} ({view['edition_date']}): {len(items)} items, {len(to_add)} featured-log "
               f"row(s) added, pull request {a.pr}, fact-check: {report['fact_check']}")
    if a.dry_run:
        print("dry run, nothing written. " + ("This edition can be recorded once its pull request is open:"
                                             if precheck else "It would record:"))
        print("  " + summary)
        for r in to_add:
            print("  + " + r)
        return 0

    try:
        write_json(pending_path, pending_out)           # first: from here on it can be finished or undone
        append_rows(root, to_add)
        write_text(os.path.join(root, "digest", "version.txt"), f"{n}\n")
        write_text(archive, public)
        copy_data(a.edition, data)
        write_json(os.path.join(root, "_state", "publish-report.json"), report)
        write_json(pending_path, dict(pending_out, status="recorded"))
    except Exception as e:
        return interrupted(e, "The record is unfinished: _state/pending-review.json says how far it got. "
                              "Mend the cause and run the same command again. It finishes the record "
                              "and adds nothing twice.")
    bp.record_event(root, "record", outcome="recorded", version=n, edition_date=view["edition_date"],
                    items=len(items), rows_added=len(to_add), pr_number=a.pr,
                    archive=rel(root, archive), fact_check=report["fact_check"],
                    edition_sha256=report["edition_sha256"])
    print("recorded: " + summary)
    for path in ("_state/pending-review.json", "digest/featured-log.tsv", "digest/version.txt",
                 rel(root, archive), rel(root, data), "_state/publish-report.json"):
        print("wrote " + path)
    for r in cut_since:
        print(f"note: logged for this edition but no longer on the page: {row_id(r)}. Its row stays "
              "until `--edit --removed` takes it out.")
    if report["preview_built"] is None:
        print("note: the preview is not confirmed yet. Once the review address shows this version, "
              "run the same command again with --preview-built yes.")
    return 0


def edit(root, a):
    check_commit(a.site_commit)
    site = (dl.load_config(root).get("site") or {})
    if (a.pr is None) != (not a.pr_url):
        fail("give --pr and --pr-url together, or neither.")
    if a.pr is not None:
        check_pr(a, site.get("repo"))
    public_path = a.public or os.path.join(root, "_state", "public.html")
    ed, view, public = load_checked(root, a.edition, public_path)
    n, iso, run_date = view["version"], view["monday"].isoformat(), view["run_date"].isoformat()
    archive = os.path.join(root, "digest", "published", f"{iso}-v{n}.html")
    data = os.path.join(root, "digest", "published", f"{iso}-v{n}.json")
    if n != read_version(root):
        fail(f"--edit corrects the current edition. The data says Version {n}, "
             f"digest/version.txt says {read_version(root)}.")
    if not os.path.exists(archive):
        fail(f"{rel(root, archive)} does not exist, so Version {n} was never recorded. "
             "Record it first, without --edit.")
    pending_path = os.path.join(root, "_state", "pending-review.json")
    pending = read_json(pending_path)
    if pending is not None and not (isinstance(pending, dict) and pending.get("version") == n
                                    and pending.get("run_date") == run_date):
        fail("_state/pending-review.json names another edition (Version "
             f"{pending.get('version') if isinstance(pending, dict) else '?'}), not the one being edited.")

    lines = read_log_lines(root)
    logged = log_ids(lines)
    items = {it["id"]: it for it in page_items(view)}
    # This edition's rows: the ones its undo record lists, or, once it has been
    # reconciled, the rows carrying its run date.
    if pending:
        own = {row_id(r): r for r in pending.get("featured_rows") or [] if row_id(r)}
    else:
        own = {i: r for i, r in logged.items() if r.split("\t")[0] == run_date}
    removed, added, take_out, put_in = list(a.removed or []), list(a.added or []), [], []
    for iid in removed:
        if iid in items:
            fail(f"--removed {iid!r}: that item is still on the page.")
        if iid not in logged:
            continue                                   # already gone (this command run twice)
        if iid not in own or logged[iid].split("\t")[0] != run_date:
            fail(f"--removed {iid!r}: its row is dated {logged[iid].split(chr(9))[0]} and belongs "
                 "to another edition, so it stays.")
        take_out.append(logged[iid])
    for iid in added:
        if iid not in items:
            fail(f"--added {iid!r}: that item is not on the page.")
        if iid in logged and logged[iid].split("\t")[0] == run_date:
            continue                                   # already added (this command run twice)
        if iid in logged:
            fail(f"--added {iid!r}: it is already in the featured log from an earlier edition "
                 f"(logged {logged[iid].split(chr(9))[0]}), so it cannot be featured again.")
        put_in.append(row_for(view, items[iid]))
    gone = {row_id(r) for r in take_out} | {i for i in removed if i not in logged}
    after = (set(logged) - gone) | {row_id(r) for r in put_in}
    unlogged = [i for i in items if i not in after]
    stale = [i for i in own if i not in items and i not in gone]
    if unlogged or stale:
        fail("the featured log would no longer match the page:"
             + "".join(f"\n  - on the page but not logged: {i}  (add --added {i!r})" for i in unlogged)
             + "".join(f"\n  - logged for this edition but off the page: {i}  (add --removed {i!r})"
                       for i in stale))
    rows_now = [r for i, r in own.items() if i not in gone] + put_in

    report_path = os.path.join(root, "_state", "publish-report.json")
    report = read_json(report_path)
    if a.dry_run:
        print(f"dry run, nothing written. It would overwrite {rel(root, archive)} and "
              f"{rel(root, data)}, set the site commit to {a.site_commit}, remove {len(take_out)} "
              f"featured-log row(s) and add {len(put_in)}.")
        return 0

    sha = dl.file_hash(a.edition)
    try:
        if pending:                                     # the undo record first, as when recording
            pending.update({"site_commit": a.site_commit, "archive": rel(root, archive),
                            "archive_data": rel(root, data), "edition_sha256": sha,
                            "featured_rows": rows_now})
            write_json(pending_path, pending)
        remove_rows(root, take_out)
        append_rows(root, put_in)
        write_text(archive, public)
        copy_data(a.edition, data)
        if isinstance(report, dict) and report.get("version") == n:
            report.update({
                "site_commit": a.site_commit, "edition_sha256": sha,
                "sections": {s["label"]: len(s["items"]) for s in view["sections"]},
                "items": len(items),
                "picks": [{"label": p["label"], "item": p["item"]["id"], "source": p["item"]["display"],
                           "title": p["item"]["title"]} for p in view["picks"]],
                "points": dl.count_points([p for p in view["points"] if not p.get("ai")]),
                "launches": list(dict.fromkeys(it["display"] for it in items.values()
                                               if it["kind"] == "launch")),
                "archive": rel(root, archive), "archive_data": rel(root, data),
                "edited_on": dl.today().isoformat(),
            })
            if a.pr is not None:
                report["pr_number"], report["pr_url"] = a.pr, a.pr_url
            if a.preview_built:
                report["preview_built"] = a.preview_built == "yes"
            write_json(report_path, report)
    except Exception as e:
        return interrupted(e, "The edit is half recorded. Mend the cause and run the same command again.")
    bp.record_event(root, "record", outcome="edited", version=n, site_commit=a.site_commit,
                    rows_removed=len(take_out), rows_added=len(put_in), removed_rows=take_out,
                    edition_sha256=sha)
    print(f"edit recorded: Version {n} archive overwritten, site commit {a.site_commit}, "
          f"{len(take_out)} featured-log row(s) removed, {len(put_in)} added")
    if a.pr is not None and pending and pending.get("pr_number") != a.pr:
        print(f"note: _state/pending-review.json still names pull request {pending.get('pr_number')}, "
              "the one reconcile.py will look up. If this new pull request replaces it as the "
              "proposal, record again without --edit.")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Record a proposed edition, or an edit to one.")
    ap.add_argument("edition", nargs="?", help="the edition data, normally _state/edition.json")
    ap.add_argument("--pr", type=int, help="the pull request number")
    ap.add_argument("--pr-url", help="the pull request link")
    ap.add_argument("--site-commit", help="the commit pushed to the review branch")
    ap.add_argument("--preview-built", choices=["yes", "no"],
                    help="whether the review address was seen showing this version")
    ap.add_argument("--edit", action="store_true", help="record an edit to the current edition")
    ap.add_argument("--removed", action="append", metavar="ID",
                    help="with --edit: an item taken off the page; its featured-log row is removed")
    ap.add_argument("--added", action="append", metavar="ID",
                    help="with --edit: an item put on the page; a featured-log row is added")
    ap.add_argument("--not-proposed", metavar="WHY",
                    help="write a report saying nothing was proposed this run, and why")
    ap.add_argument("--public", help="the public page (default _state/public.html)")
    ap.add_argument("--fact-check", help="override the fact-check line read from _state/review/")
    ap.add_argument("--checks-passed", choices=["yes", "no"],
                    help="override the script check result read from _state/review/")
    ap.add_argument("--problem", action="append", help="a problem for the report (repeatable)")
    ap.add_argument("--dry-run", action="store_true",
                    help="say what would be written, write nothing (no pull request needed: "
                         "use it before proposing)")
    ap.add_argument("--root", default=dl.ROOT, help="work in a copy of the repo (tests)")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    try:
        if a.not_proposed:
            return not_proposed(root, a)
        if not a.edition:
            ap.error("the edition data file is needed")
        if (a.removed or a.added) and not a.edit:
            ap.error("--removed and --added only apply with --edit")
        return edit(root, a) if a.edit else record(root, a)
    except dl.ConfigError as e:
        fail(str(e))


if __name__ == "__main__":
    sys.exit(main())
