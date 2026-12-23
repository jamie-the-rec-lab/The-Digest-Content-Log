#!/usr/bin/env bash
# Check the record keeping (record_edition.py, reconcile.py), changed_lines.py
# and shuffle_bullets.py in throwaway copies built from frozen fixtures
# (tests/fixtures/), so the result does not depend on this week's state.
# Nothing in the real repo is touched and nothing is asked of GitHub: reconcile
# is given saved answers through --pr-json and --open-prs-json.
#
#     bash tests/test_records.sh
#
# Exit 0 when every check passes, 1 otherwise.
set -u
REPO="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
cd "$REPO" || exit 1

REPO="$REPO" TMP="$TMP" DIGEST_TODAY="2026-12-27" python3 - <<'PY'
import hashlib, json, os, re, shutil, subprocess, sys

REPO, TMP = os.environ["REPO"], os.environ["TMP"]
FIX = f"{REPO}/tests/fixtures/edition-v14.json"
FROZEN_LOG = f"{REPO}/tests/fixtures/featured-log.tsv"      # the log as it stood with Version 14 recorded
PR_URL = "https://github.com/jamie-the-rec-lab/thereclab-site/pull/58"
failed = []
def check(what, ok, detail=""):
    print(("ok      " if ok else "FAILED  ") + what + (f"\n        {detail}" if detail and not ok else ""))
    if not ok:
        failed.append(what)
def read(p):
    return open(p, encoding="utf-8").read()
def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)
def save(p, data):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
def run(script, *args):
    return subprocess.run(["python3", f"{REPO}/scripts/{script}", *args], capture_output=True, text=True)
def rows(root):
    return [l for l in read(f"{root}/digest/featured-log.tsv").splitlines() if l and not l.startswith("#")]
def snapshot(root):
    out = {}
    for d, _, files in os.walk(root):
        for f in files:
            out[os.path.relpath(os.path.join(d, f), root)] = open(os.path.join(d, f), "rb").read()
    return out
NOT_RECORD = ("pr.json", "open.json", "_state/publish-report.json", "_state/run-events.jsonl")
def record_only(root):
    """The record: everything but the report, the event list and the saved GitHub answers."""
    return {k: v for k, v in snapshot(root).items() if k not in NOT_RECORD}

V14_ROWS = [l for l in read(FROZEN_LOG).splitlines() if l.startswith("2026-12-20\t")]
def sandbox(name, version=13, edition=None, with_v14=False):
    """A copy of what the record keeping reads. By default as it stood before
    Version 14 was recorded; with_v14 leaves its 17 rows in the log."""
    root = f"{TMP}/{name}"
    os.makedirs(f"{root}/digest/published"); os.makedirs(f"{root}/_state")
    shutil.copytree(f"{REPO}/config", f"{root}/config")
    shutil.copy(f"{REPO}/digest/template.html", f"{root}/digest/template.html")
    log = [l for l in read(FROZEN_LOG).splitlines() if with_v14 or not l.startswith("2026-12-20\t")]
    open(f"{root}/digest/featured-log.tsv", "w", encoding="utf-8").write("\n".join(log) + "\n")
    open(f"{root}/digest/version.txt", "w").write(f"{version}\n")
    ed = load(FIX)
    if edition:
        edition(ed)
    save(f"{root}/_state/edition.json", ed)
    build(root)
    return root
def build(root):
    r = run("build_page.py", f"{root}/_state/edition.json", "--out-dir", f"{root}/_state/out")
    assert r.returncode == 0, r.stderr
    shutil.copy(f"{root}/_state/out/public.html", f"{root}/_state/public.html")
def record(root, *extra):
    return run("record_edition.py", f"{root}/_state/edition.json", "--root", root, *extra)
def change(root, fn):
    e = load(f"{root}/_state/edition.json"); fn(e)
    save(f"{root}/_state/edition.json", e)
NORMAL = ("--pr", "58", "--pr-url", PR_URL, "--site-commit", "01e9daba5fa03ea511767ae6164d1f04823ecc92")
check("the frozen featured log holds the 17 rows the Sunday run wrote for Version 14", len(V14_ROWS) == 17)

# ---- record_edition: a first record ---------------------------------------------------
A = sandbox("a")
before = len(rows(A))
r = record(A, "--dry-run")
check("record --dry-run with no pull request yet: every check runs, nothing is written",
      r.returncode == 0 and "can be recorded" in r.stdout and "16 featured-log row(s) added" in r.stdout
      and not os.path.exists(f"{A}/_state/pending-review.json") and read(f"{A}/digest/version.txt") == "13\n", r.stderr)
r = record(A, *NORMAL)
pend = load(f"{A}/_state/pending-review.json") if r.returncode == 0 else {}
rep = load(f"{A}/_state/publish-report.json") if r.returncode == 0 else {}
ed = load(FIX)
ids = [it["id"] for s in ed["sections"] for it in s["items"]]
check("record: exits 0", r.returncode == 0, r.stderr)
check("record: version.txt is 14", read(f"{A}/digest/version.txt") == "14\n")
new = rows(A)[before:]
check("record: one featured-log row per item: run date, library source, id exactly as in the data, title",
      [l.split("\t")[2] for l in new] == ids and all(l.split("\t")[0] == "2026-12-20" and len(l.split("\t")) == 4 for l in new)
      and "2026-12-20\tPromptMates\tPromptMates/2026-12-14-how-camunda-automates-recruiter-assignment-casey-firey-head-of-talent-ops.md\tHow Camunda Automates Recruiter Assignment" in new
      and "2026-12-20\tRecOps Collective\tRecOps Collective/2026-12-18-week-of-december-14th-2026.md\tWeek of December 14th, 2026" in new)
check("record: the rows are word for word the ones the Sunday run wrote by hand for the same items", set(new) <= set(V14_ROWS))
check("record: every row that was in the log before is still there, byte for byte",
      read(f"{A}/digest/featured-log.tsv").startswith("\n".join(l for l in read(FROZEN_LOG).splitlines() if not l.startswith("2026-12-20\t")) + "\n"))
check("record: archive copies are the public page byte for byte and the edition data",
      read(f"{A}/digest/published/2026-12-21-v14.html") == read(f"{A}/_state/public.html")
      and read(f"{A}/digest/published/2026-12-21-v14.json") == read(f"{A}/_state/edition.json"))
sha = hashlib.sha256(open(f"{A}/_state/edition.json", "rb").read()).hexdigest()
check("record: pending-review.json has what reconcile needs, and is marked recorded",
      pend.get("status") == "recorded" and pend.get("pr_number") == 58 and pend.get("pr_url") == PR_URL and pend.get("version") == 14
      and pend.get("edition_date") == "21st December 2026" and pend.get("run_date") == "2026-12-20"
      and pend.get("previous_live_version") == 13 and pend.get("featured_rows") == new
      and pend.get("archive") == "digest/published/2026-12-21-v14.html"
      and pend.get("archive_data") == "digest/published/2026-12-21-v14.json" and pend.get("edition_sha256") == sha
      and pend.get("review_url", "").startswith("https://") and pend.get("site_commit", "").startswith("01e9dab"), json.dumps(pend)[:400])
check("record: publish-report.json keeps today's fields and adds picks and the edition's hash",
      rep.get("date") == "2026-12-20" and rep.get("version") == 14 and rep.get("edition_date") == "21st December 2026"
      and rep.get("url") == "https://thereclab.ai/digest" and rep.get("proposed") is True and rep.get("pr_number") == 58
      and rep.get("pr_url") == PR_URL and rep.get("review_url") == pend.get("review_url") and rep.get("preview_built") is None
      and rep.get("launches") == ["Greenhouse", "Juicebox"] and rep.get("items") == 16
      and rep.get("sections") == {"Recruiting Podcasts": 6, "Recruiting Newsletters": 3, "Recruiting reports, product updates, and more": 5, "AI & Tech Picks": 2}
      and rep.get("build") == "digest/builds/2026-12-21.html" and rep.get("archive") == pend.get("archive")
      and rep.get("site_commit") == pend.get("site_commit") and rep.get("problems") == [] and rep.get("edition_sha256") == sha
      and [p["label"] for p in rep.get("picks", [])] == ["Listen", "Read", "Try"]
      and rep["picks"][0] == {"label": "Listen", "item": ids[0], "source": "10x Recruiting", "title": "How to Build an Elite Recruiting Team From Scratch"}
      and rep.get("points") == {"count": 3, "kinds": {}}
      and rep.get("fact_check") == "not recorded" and rep.get("review") is None, json.dumps(rep)[:600])

r = record(A, *NORMAL, "--preview-built", "yes")
check("record again for the same version: nothing added twice, the preview confirmation is taken up",
      r.returncode == 0 and len(rows(A)) == before + 16 and load(f"{A}/_state/publish-report.json")["preview_built"] is True, r.stderr)

# ---- record_edition: the review summary ----------------------------------------------------
os.makedirs(f"{A}/_state/review")
def findings(name, rnd, items):
    json.dump({"reviewer": name, "round": rnd, "pass": not [f for f in items if f[1] == "must"],
               "findings": [{"id": i, "severity": s, "where": "sections[0].items[0].bullets[0]", "line": "x",
                             "code": "A2", "problem": "p", "evidence": "e", "fix": "f"} for i, s in items]},
              open(f"{A}/_state/review/{name}-r{rnd}.json", "w"))
findings("fact-checker", 1, [("FC1", "must"), ("FC2", "must"), ("FC3", "should")]); findings("fact-checker", 2, [])
findings("cold-reader", 1, [("CR1", "should")]); findings("standalone-reviewer", 1, []); findings("standards-reviewer", 1, [("ST1", "must")])
findings("standards-reviewer", 2, [("ST2", "must")])
json.dump({"round": 1, "responses": [{"id": "FC1", "action": "fixed"}, {"id": "FC2", "action": "cut"}, {"id": "FC3", "action": "fixed"},
                                    {"id": "CR1", "action": "fixed"}, {"id": "ST1", "action": "fixed"}]}, open(f"{A}/_state/review/response-r1.json", "w"))
save(f"{A}/_state/review/response-r2.json", {"round": 2, "responses": [{"id": "ST2", "action": "cut"}]})
r = record(A, *NORMAL)
rep = load(f"{A}/_state/publish-report.json") if r.returncode == 0 else {}
rv = rep.get("review") or {}
fc = (rv.get("reviewers") or {}).get("fact-checker") or {}
check("record: review summary from _state/review/ (rounds, findings, what was fixed and cut, nothing open)",
      rep.get("fact_check") == "corrected 3" and rv.get("rounds") == 2 and rv.get("open_must") == 0 and rv.get("passed") is True
      and rv.get("missing") == [] and (fc.get("rounds"), fc.get("pass"), fc.get("findings"), fc.get("must"), fc.get("should"), fc.get("open_must")) == (2, True, 3, 2, 1, 0)
      and rv["reviewers"]["standards-reviewer"]["pass"] is True and rv["responses"].get("fixed") == 4 and rv["responses"].get("cut") == 2,
      json.dumps(rep.get("review"))[:600] + r.stderr)
os.remove(f"{A}/_state/review/response-r2.json")
r = record(A, *NORMAL)
rep = load(f"{A}/_state/publish-report.json")
check("record: a 'must' still open in a reviewer's last round shows in the report",
      rep["review"]["open_must"] == 1 and rep["review"]["passed"] is False and rep["review"]["reviewers"]["standards-reviewer"]["pass"] is False
      and rep["fact_check"] == "corrected 3", json.dumps(rep["review"])[:400])

# ---- record_edition: an edit after review -------------------------------------------------
change(A, lambda e: e["sections"][0]["items"][0]["bullets"].__setitem__(2, "A corrected third bullet about Sheer's interview test."))
r = record(A, "--edit", "--site-commit", "abc1234")
check("edit before rebuilding: refused, because the public page no longer matches the data",
      r.returncode == 1 and "was not built from" in r.stderr, r.stderr)
build(A)
log_before = rows(A)
r = record(A, "--edit", "--site-commit", "abc1234")
sha2 = hashlib.sha256(open(f"{A}/_state/edition.json", "rb").read()).hexdigest()
check("edit: archive copies overwritten, site commit and edition hash updated, featured log untouched",
      r.returncode == 0 and "A corrected third bullet" in read(f"{A}/digest/published/2026-12-21-v14.html")
      and "A corrected third bullet" in read(f"{A}/digest/published/2026-12-21-v14.json")
      and rows(A) == log_before and read(f"{A}/digest/version.txt") == "14\n"
      and load(f"{A}/_state/pending-review.json")["site_commit"] == "abc1234"
      and load(f"{A}/_state/publish-report.json")["site_commit"] == "abc1234"
      and load(f"{A}/_state/publish-report.json")["edition_sha256"] == sha2 != sha, r.stderr)
# the reviewer's reproduction (code review S2): --edit given the archive copy itself as the edition
shutil.copy(f"{A}/digest/published/2026-12-21-v14.json", f"{A}/keep.json")
r = run("record_edition.py", f"{A}/digest/published/2026-12-21-v14.json", "--root", A, "--edit", "--site-commit", "abc1234")
check("edit given the archived data file itself as the edition: no crash, the file is intact",
      r.returncode == 0 and read(f"{A}/digest/published/2026-12-21-v14.json") == read(f"{A}/keep.json"), r.stderr[-400:])
os.remove(f"{A}/keep.json")
gone = ids[5]
def drop(e):
    e["sections"][0]["items"] = [it for it in e["sections"][0]["items"] if it["id"] != gone]
change(A, drop); build(A)
snap = snapshot(A)
r = record(A, "--edit", "--site-commit", "abc1235")
check("edit that takes an item off the page, without --removed: refused, nothing written, the flag to add is named",
      r.returncode == 1 and f"--removed {gone!r}" in r.stderr and snapshot(A) == snap, r.stdout + r.stderr)
r = record(A, "--edit", "--site-commit", "abc1235", "--removed", gone)
pend = load(f"{A}/_state/pending-review.json")
check("edit with --removed: exactly that row goes from the featured log and from the pending record",
      r.returncode == 0 and rows(A) == [l for l in log_before if l.split("\t")[2] != gone] and len(pend["featured_rows"]) == 15
      and load(f"{A}/_state/publish-report.json")["sections"]["Recruiting Podcasts"] == 5, r.stderr)
ev = [json.loads(l) for l in read(f"{A}/_state/run-events.jsonl").splitlines()]
check("edit with --removed: the removed row is in the run events, for preflight's wiped-log test",
      ev[-1].get("kind") == "record" and ev[-1].get("outcome") == "edited" and ev[-1].get("rows_removed") == 1
      and [x.split("\t")[2] for x in ev[-1].get("removed_rows", [])] == [gone], str(ev[-1])[:300])
r = record(A, "--edit", "--site-commit", "abc1235", "--removed", gone)
check("the same edit command run twice changes nothing more", r.returncode == 0 and len(rows(A)) == len(log_before) - 1, r.stderr)
snap = snapshot(A)
r = record(A, "--edit", "--site-commit", "abc1235", "--removed", rows(A)[0].split("\t")[2])
check("edit: --removed refuses a row that belongs to another edition, and deletes nothing",
      r.returncode == 1 and "belongs to another edition" in r.stderr and snapshot(A) == snap, r.stderr)
# code review S9: an item put on the page by an edit must be logged
def put_back(e):
    e["sections"][0]["items"].append(next(it for it in load(FIX)["sections"][0]["items"] if it["id"] == gone))
change(A, put_back); build(A)
snap = snapshot(A)
r = record(A, "--edit", "--site-commit", "abc1236")
check("edit that puts an item on the page, without --added: refused, nothing written, the flag to add is named",
      r.returncode == 1 and f"--added {gone!r}" in r.stderr and snapshot(A) == snap, r.stderr)
r = record(A, "--edit", "--site-commit", "abc1236", "--added", gone)
check("edit with --added: the item is logged and joins the pending record",
      r.returncode == 0 and rows(A)[-1].split("\t")[2] == gone and len(rows(A)) == len(log_before)
      and len(load(f"{A}/_state/pending-review.json")["featured_rows"]) == 16, r.stderr)

# ---- record_edition: what it refuses ----------------------------------------------------------
def refused(what, root, expect, *args):
    snap = snapshot(root)
    r = record(root, *args)
    check(f"refused, nothing written: {what}", r.returncode == 1 and expect in r.stderr and snapshot(root) == snap, r.stderr[-300:])
B = sandbox("b")
open(f"{B}/digest/featured-log.tsv", "a", encoding="utf-8").write(f"2026-11-29\tIndeed\t{ids[9]}\tAn earlier feature\n")
refused("an id already in the featured log", B, "already in the featured log", *NORMAL)
C = sandbox("c", version=14)
refused("a version that does not follow version.txt", C, "digest/version.txt says 14", *NORMAL)
D = sandbox("d")
save(f"{D}/_state/pending-review.json", {"pr_number": 57, "version": 13, "run_date": "2026-12-13", "featured_rows": []})
refused("an earlier edition still waiting to be reconciled", D, "still waiting to be reconciled", *NORMAL)
E = sandbox("e")
open(f"{E}/_state/public.html", "a").write("<!-- edited by hand -->")
refused("a public page that was not built from the data", E, "was not built from", *NORMAL)
F = sandbox("f")
refused("a pull request link that does not match the number", F, "is not the link to pull request 59", "--pr", "59", "--pr-url", PR_URL, "--site-commit", "abc1234")
refused("no site commit", F, "--site-commit", "--pr", "58", "--pr-url", PR_URL)
refused("--edit for a version never recorded", F, "digest/version.txt says 13", "--edit", "--site-commit", "abc1234")
G = sandbox("g"); open(f"{G}/digest/featured-log.tsv", "w").write("# header only\n")
refused("a featured log that looks wiped", G, "looks wiped", *NORMAL)
r = run("record_edition.py", f"{F}/missing.json", "--root", F, *NORMAL)
check("refused: an edition file that cannot be read (exit 1, as every refusal here)", r.returncode == 1 and "cannot read" in r.stderr, r.stderr)

# The reviewer's reproduction (code review S1): last week's Version 14 is still
# waiting (the pending file as the Sunday run wrote it), and an edition of new
# items arrives that is also numbered 14, from the next run.
def next_week(e):
    e["run_date"] = "2026-12-27"
    for s in e["sections"]:
        for it in s["items"]:
            new_id = it["id"].replace(".md", "-next.md") if not it["id"].startswith("http") else it["id"] + "-next"
            for p in e["picks"] + e["opening"]["points"] + [e["opening"]["ai_point"]]:
                if p["item"] == it["id"]:
                    p["item"] = new_id
            it["id"] = new_id
S1 = sandbox("s1", version=14, edition=next_week, with_v14=True)
json.dump({"pr_number": 58, "pr_url": PR_URL, "review_url": "https://example.vercel.app/digest", "version": 14,
           "edition_date": "21st December 2026", "run_date": "2026-12-20", "previous_live_version": 13,
           "archive": "digest/published/2026-12-21-v14.html", "site_commit": "01e9daba5fa03ea511767ae6164d1f04823ecc92",
           "featured_rows": V14_ROWS}, open(f"{S1}/_state/pending-review.json", "w"), indent=1)
snap = snapshot(S1)
r = record(S1, "--pr", "60", "--pr-url", PR_URL.replace("58", "60"), "--site-commit", "abcdef1234")
check("refused, nothing written: the waiting edition's version number reused with another run date (no row of last week's is deleted)",
      r.returncode == 1 and "would replace the one that is waiting" in r.stderr and snapshot(S1) == snap
      and [l for l in rows(S1) if l.startswith("2026-12-20\t")] == V14_ROWS, r.stdout + r.stderr[-400:])
r = record(S1, "--dry-run")
check("the same is caught before proposing, by --dry-run with no pull request", r.returncode == 1 and "would replace" in r.stderr, r.stderr[-300:])

r = record(F, *NORMAL, "--dry-run")
check("record --dry-run: says what it would do, writes nothing", r.returncode == 0 and "16 featured-log row(s) added" in r.stdout
      and not os.path.exists(f"{F}/_state/pending-review.json") and read(f"{F}/digest/version.txt") == "13\n", r.stderr)
r = run("record_edition.py", "--root", F, "--not-proposed", "the fact-check could not be cleared")
rep = load(f"{F}/_state/publish-report.json") if r.returncode == 0 else {}
check("record --not-proposed: a report that says nothing was proposed, dated today, and why",
      rep.get("proposed") is False and rep.get("blocked_by") == "the fact-check could not be cleared"
      and rep.get("date") == "2026-12-27" and rep.get("version") == 13 and rep.get("awaiting_previous") is None
      and rep.get("pending_review") is None, r.stderr)

K = sandbox("k")
os.environ["DIGEST_TODAY"] = "2026-12-20"
record(K, *NORMAL); snap = snapshot(K)
r = run("record_edition.py", "--root", K, "--not-proposed", "a mistake")
check("record --not-proposed is refused on the day an edition was proposed and recorded",
      r.returncode == 1 and "The report stands" in r.stderr and snapshot(K) == snap, r.stderr)
os.environ["DIGEST_TODAY"] = "2026-12-27"

# ---- reconcile ---------------------------------------------------------------------------------
def reconcile(root, state=None, *extra, open_prs=()):
    """Never asks GitHub: both answers are given as saved files."""
    save(f"{root}/open.json", list(open_prs))
    args = ["--root", root, "--open-prs-json", f"{root}/open.json", *extra]
    if state is not None:
        save(f"{root}/pr.json", state)
        args += ["--pr-json", f"{root}/pr.json"]
    return run("reconcile.py", *args)
OPEN = {"number": 58, "state": "open", "merged": False, "merged_at": None}
MERGED = {"number": 58, "state": "closed", "merged": True, "merged_at": "2026-12-22T09:00:00Z"}
CLOSED = {"number": 58, "state": "closed", "merged": False, "merged_at": None}
EDIT_PR = {"number": 61, "state": "open", "title": "digest: edit Version 14", "html_url": PR_URL.replace("58", "61")}

# ---- a record cut off part-way (code review S2) ---------------------------------------------------
BOOM = '''
import sys
sys.path.insert(0, sys.argv[1])
import record_edition as r
real, calls = r.write_json, []
def first_call_fails(path, data):
    calls.append(path)
    if len(calls) == 1:
        raise RuntimeError("the disk is full")
    return real(path, data)
r.write_json = first_call_fails
sys.exit(r.main(sys.argv[2:]))
'''
S2 = sandbox("s2")
r = subprocess.run(["python3", "-c", BOOM, f"{REPO}/scripts", f"{S2}/_state/edition.json", "--root", S2, *NORMAL], capture_output=True, text=True)
check("write_json failing on its first call (the reviewer's reproduction): the featured log and version are untouched",
      r.returncode == 1 and "interrupted" in r.stderr and len(rows(S2)) == before and read(f"{S2}/digest/version.txt") == "13\n"
      and not os.path.exists(f"{S2}/_state/pending-review.json"), r.stderr[-400:])
r = record(S2, *NORMAL)
check("... and the same command run again records the edition", r.returncode == 0 and len(rows(S2)) == before + 16
      and load(f"{S2}/_state/pending-review.json")["status"] == "recorded", r.stderr[-300:])

S3 = sandbox("s3")
os.makedirs(f"{S3}/digest/published/2026-12-21-v14.html.tmp")    # the archive cannot be written
r = record(S3, *NORMAL)
pend = load(f"{S3}/_state/pending-review.json") if os.path.exists(f"{S3}/_state/pending-review.json") else {}
check("cut off after the rows and the version were written: the undo record is already there, marked 'recording'",
      r.returncode == 1 and "interrupted" in r.stderr and len(rows(S3)) == before + 16 and read(f"{S3}/digest/version.txt") == "14\n"
      and pend.get("status") == "recording" and pend.get("previous_live_version") == 13 and len(pend.get("featured_rows", [])) == 16, r.stderr[-400:])
os.rmdir(f"{S3}/digest/published/2026-12-21-v14.html.tmp")
shutil.copytree(S3, f"{TMP}/s3-closed"); shutil.copytree(S3, f"{TMP}/s3-merged")
r = reconcile(f"{TMP}/s3-closed", CLOSED)
check("... reconcile can undo it if the pull request is closed: exactly its rows go, version back to 13",
      r.returncode == 11 and len(rows(f"{TMP}/s3-closed")) == before and read(f"{TMP}/s3-closed/digest/version.txt") == "13\n"
      and not os.path.exists(f"{TMP}/s3-closed/_state/pending-review.json"), r.stdout + r.stderr)
r = record(S3, *NORMAL)
check("... or the same command run again finishes it: no row twice, archive written, marked 'recorded'",
      r.returncode == 0 and len(rows(S3)) == before + 16 and len(set(rows(S3))) == len(rows(S3))
      and os.path.isfile(f"{S3}/digest/published/2026-12-21-v14.html") and os.path.isfile(f"{S3}/digest/published/2026-12-21-v14.json")
      and load(f"{S3}/_state/pending-review.json")["status"] == "recorded", r.stderr[-300:])

S4 = sandbox("s4")
os.makedirs(f"{S4}/digest/featured-log.tsv.tmp")                 # the featured log cannot be written
r = record(S4, *NORMAL)
os.rmdir(f"{S4}/digest/featured-log.tsv.tmp")
check("cut off before any row was written: pending says 'recording', log and version untouched",
      r.returncode == 1 and load(f"{S4}/_state/pending-review.json")["status"] == "recording" and len(rows(S4)) == before
      and read(f"{S4}/digest/version.txt") == "13\n", r.stderr[-300:])
r = reconcile(S4, MERGED)
check("... and if that edition is then merged, reconcile completes the record from the pending file",
      r.returncode == 0 and "Completing it from the pending file" in r.stdout and [l.split("\t")[2] for l in rows(S4)[before:]] == ids
      and read(f"{S4}/digest/version.txt") == "14\n" and not os.path.exists(f"{S4}/_state/pending-review.json")
      and "cut off part-way" in read(f"{S4}/_state/RUN_LOG.tsv"), r.stdout + r.stderr)

# ---- reconcile: the four outcomes ------------------------------------------------------------------
H = sandbox("h")
log_before_record = read(f"{H}/digest/featured-log.tsv")
snap = record_only(H)
r = reconcile(H)
check("reconcile, nothing pending and no open pull request: exit 0, nothing changed", r.returncode == 0 and "Nothing to reconcile" in r.stdout and record_only(H) == snap, r.stderr)
record(H, *NORMAL)
recorded = record_only(H)

save(f"{H}/pr.json", OPEN)
r = run("reconcile.py", "--root", H, "--pr-json", f"{H}/pr.json", "--open-prs-json", f"{H}/never-read.json")
rep = load(f"{H}/_state/publish-report.json")
check("reconcile, still open: exit 10, prints the link, record untouched (the second lookup is not needed)",
      r.returncode == 10 and PR_URL in r.stdout and record_only(H) == recorded, r.stdout + r.stderr)
check("reconcile, still open: the report now says last week's edition is waiting and nothing new is proposed",
      rep["proposed"] is False and rep["date"] == "2026-12-27" and rep["awaiting_previous"]["version"] == 14
      and rep["awaiting_previous"]["pr_url"] == PR_URL and rep["sections"]["Recruiting Podcasts"] == 6)

r = run("record_edition.py", "--root", H, "--not-proposed", "last week's edition is still open")
rep2 = load(f"{H}/_state/publish-report.json")
check("record --not-proposed after that: keeps what reconcile found (still waiting, its link) and adds the reason",
      r.returncode == 0 and rep2["proposed"] is False and rep2["blocked_by"] == "last week's edition is still open"
      and rep2["awaiting_previous"] == rep["awaiting_previous"] and rep2["pending_review"]["pr_url"] == PR_URL
      and rep2["sections"] == rep["sections"], r.stderr)

for what, state in (("an answer for a different pull request", {"number": 7, "state": "open"}),
                    ("a state it does not know", {"number": 58, "state": "draft"}), ("an answer that is not a pull request", [1, 2])):
    snap = record_only(H); r = reconcile(H, state)
    check(f"reconcile, cannot tell ({what}): exit 2, the record untouched", r.returncode == 2 and "hard stop" in r.stderr and record_only(H) == snap, r.stderr)
snap = record_only(H); r = run("reconcile.py", "--root", H, "--pr-json", f"{H}/missing.json", "--open-prs-json", f"{H}/open.json")
rep = load(f"{H}/_state/publish-report.json")
check("reconcile, cannot tell (no answer at all): exit 2, the record untouched, the report says nothing was proposed and why",
      r.returncode == 2 and record_only(H) == snap and rep["proposed"] is False and rep["awaiting_previous"] is None
      and "could not tell" in rep["blocked_by"] and rep["date"] == "2026-12-27", r.stderr)
save(f"{H}/pr.json", CLOSED)
snap = record_only(H); r = run("reconcile.py", "--root", H, "--pr-json", f"{H}/pr.json", "--open-prs-json", f"{H}/missing.json")
check("reconcile, cannot tell (closed, but the list of open pull requests cannot be read): exit 2, nothing undone",
      r.returncode == 2 and record_only(H) == snap, r.stderr)
snap = snapshot(H); r = run("reconcile.py", "--root", H, "--pr-json", f"{H}/missing.json", "--open-prs-json", f"{H}/open.json", "--dry-run")
check("reconcile --dry-run, cannot tell: exit 2, nothing changed at all", r.returncode == 2 and snapshot(H) == snap, r.stderr)

save(f"{H}/pr.json", CLOSED); save(f"{H}/open.json", [])
snap = snapshot(H)
r = run("reconcile.py", "--root", H, "--pr-json", f"{H}/pr.json", "--open-prs-json", f"{H}/open.json", "--dry-run")
check("reconcile --dry-run, closed without merging: exit 11, says what it would do, changes nothing",
      r.returncode == 11 and "16 featured-log row(s) removed" in r.stdout and "version.txt back to 13" in r.stdout and snapshot(H) == snap, r.stdout + r.stderr)
r = reconcile(H, CLOSED)
runlog = read(f"{H}/_state/RUN_LOG.tsv") if os.path.exists(f"{H}/_state/RUN_LOG.tsv") else ""
check("reconcile, closed without merging and nothing else open: exit 11", r.returncode == 11, r.stderr)
check("  exactly its featured-log rows are removed: the log is byte for byte what it was before the record", read(f"{H}/digest/featured-log.tsv") == log_before_record)
check("  version.txt is back to 13", read(f"{H}/digest/version.txt") == "13\n")
check("  its archive copies are in digest/published/not-published/",
      sorted(os.listdir(f"{H}/digest/published/not-published")) == ["2026-12-21-v14.html", "2026-12-21-v14.json"]
      and not os.path.exists(f"{H}/digest/published/2026-12-21-v14.html"))
check("  the decision is logged and the pending file is gone",
      "2026-12-27\t0\treconcile\tSite pull request 58 was closed without merging" in runlog and runlog.rstrip("\n").endswith("\tdecision\tyes")
      and not os.path.exists(f"{H}/_state/pending-review.json"), runlog)
ev = [json.loads(l) for l in read(f"{H}/_state/run-events.jsonl").splitlines() if '"reconcile"' in l]
check("  the run events name the rows it removed, for preflight's wiped-log test",
      ev[-1].get("outcome") == "closed" and ev[-1].get("rows_removed") == 16 and len(ev[-1].get("removed_rows", [])) == 16, str(ev[-1])[:200])
r = record(H, "--pr", "59", "--pr-url", PR_URL.replace("58", "59"), "--site-commit", "abc1239")
check("after that the same edition can be recorded afresh as Version 14", r.returncode == 0 and len(rows(H)) == before + 16
      and os.path.exists(f"{H}/digest/published/2026-12-21-v14.html"), r.stderr)
r = reconcile(H, {**CLOSED, "number": 59})
check("a second closed proposal of the same version does not overwrite the first in not-published/",
      r.returncode == 11 and len(os.listdir(f"{H}/digest/published/not-published")) == 4, str(os.listdir(f"{H}/digest/published/not-published")))

I = sandbox("i"); record(I, *NORMAL); recorded = record_only(I)
r = reconcile(I, MERGED); after = record_only(I)
check("reconcile, merged and nothing else open: exit 0, pending file removed, version, rows and archive kept",
      r.returncode == 0 and "_state/pending-review.json" not in after and "The record stands" in r.stdout
      and after == {k: v for k, v in recorded.items() if k != "_state/pending-review.json"}, r.stderr)

# The pending file exactly as the Sunday run of 20 December wrote it (no status,
# no data file named, 17 rows), closed without merging.
L = sandbox("legacy", version=14, with_v14=True)
open(f"{L}/digest/published/2026-12-21-v14.html", "w").write("the page as proposed")
json.dump({"pr_number": 58, "pr_url": PR_URL, "review_url": "https://example.vercel.app/digest", "version": 14,
           "edition_date": "21st December 2026", "run_date": "2026-12-20", "previous_live_version": 13,
           "archive": "digest/published/2026-12-21-v14.html", "site_commit": "01e9dab", "featured_rows": V14_ROWS},
          open(f"{L}/_state/pending-review.json", "w"))
r = reconcile(L, CLOSED)
check("reconcile reads the pending file the old pipeline wrote: closed unmerged removes exactly its 17 rows",
      r.returncode == 11 and "\n".join(rows(L)) == "\n".join(l for l in read(FROZEN_LOG).splitlines() if not l.startswith(("2026-12-20\t", "#")))
      and read(f"{L}/digest/version.txt") == "13\n" and os.listdir(f"{L}/digest/published/not-published") == ["2026-12-21-v14.html"], r.stdout + r.stderr)
L2 = sandbox("legacy2", version=14, with_v14=True)
touched = V14_ROWS[0] + " (retitled by hand)"
text = read(f"{L2}/digest/featured-log.tsv").replace(V14_ROWS[0], touched)
open(f"{L2}/digest/featured-log.tsv", "w", encoding="utf-8").write(text)
json.dump({"pr_number": 58, "pr_url": PR_URL, "version": 14, "run_date": "2026-12-20", "previous_live_version": 13, "featured_rows": V14_ROWS},
          open(f"{L2}/_state/pending-review.json", "w"))
r = reconcile(L2, CLOSED)
check("reconcile removes only rows that match the pending file word for word, and says which it left",
      r.returncode == 11 and touched in rows(L2) and len([l for l in rows(L2) if l.startswith("2026-12-20\t")]) == 1
      and "1 recorded row(s) are not in the featured log word for word" in r.stdout, r.stdout + r.stderr)

# ---- reconcile: never overwrite an open pull request (decision 4) ------------------------------------
M = sandbox("m")
snap = record_only(M)
r = reconcile(M, open_prs=[EDIT_PR])
rep = load(f"{M}/_state/publish-report.json")
check("no pending file, but a pull request from digest-review is open (an edit or a roll back): exit 10, its link printed, nothing touched",
      r.returncode == 10 and EDIT_PR["html_url"] in r.stdout and "digest: edit Version 14" in r.stdout and record_only(M) == snap, r.stdout + r.stderr)
check("  the report says nothing was proposed, why, and what is waiting",
      rep["proposed"] is False and rep["date"] == "2026-12-27" and EDIT_PR["html_url"] in rep["blocked_by"]
      and rep["pending_review"] == {"version": 14, "pr_url": EDIT_PR["html_url"], "pr_number": 61, "title": "digest: edit Version 14",
                                    "review_url": rep["pending_review"]["review_url"]}, json.dumps(rep)[:400])
ev = [json.loads(l) for l in read(f"{M}/_state/run-events.jsonl").splitlines()]
check("  the run events say 'open', so no edition is due this run", ev[-1].get("kind") == "reconcile" and ev[-1].get("outcome") == "open" and ev[-1].get("other") is True)
r = reconcile(M, None, "--dry-run", open_prs=[EDIT_PR])
check("  --dry-run gives the same exit code", r.returncode == 10, r.stderr)
r = run("reconcile.py", "--root", M, "--open-prs-json", f"{M}/missing.json")
check("no pending file and the list of open pull requests cannot be read: exit 2, not a guess", r.returncode == 2 and record_only(M) == snap, r.stderr)

N = sandbox("n"); record(N, *NORMAL); recorded = record_only(N)
r = reconcile(N, MERGED, open_prs=[EDIT_PR])
check("last week's edition merged, and an edit pull request is open: the record is settled, then exit 10",
      r.returncode == 10 and not os.path.exists(f"{N}/_state/pending-review.json") and EDIT_PR["html_url"] in r.stdout
      and record_only(N) == {k: v for k, v in recorded.items() if k != "_state/pending-review.json"}, r.stdout + r.stderr)
O = sandbox("o"); record(O, *NORMAL); recorded = record_only(O)
r = reconcile(O, CLOSED, open_prs=[{**EDIT_PR, "title": "digest: Version 14 - 21st December 2026"}])
check("pull request closed, but another from digest-review is open: exit 10 and nothing is undone until Jamie decides",
      r.returncode == 10 and record_only(O) == recorded and "left as it is" in r.stdout, r.stdout + r.stderr)
r = reconcile(O, CLOSED, open_prs=[{"number": 58, "state": "closed", "title": "stale"}])
check("... and once nothing is open, the closed one is undone", r.returncode == 11 and len(rows(O)) == before, r.stdout + r.stderr)

# ---- changed_lines ---------------------------------------------------------------------------------
P = sandbox("p"); os.makedirs(f"{P}/_state/review")
shutil.copy(f"{P}/_state/edition.json", f"{P}/_state/review/edition-r1.json")
old = load(f"{P}/_state/edition.json")
r = run("changed_lines.py", f"{P}/_state/review/edition-r1.json", f"{P}/_state/edition.json")
check("changed_lines: nothing changed gives an empty list, printed and written beside the old file as changed-r1.json",
      r.returncode == 0 and json.loads(r.stdout) == [] and load(f"{P}/_state/review/changed-r1.json") == [], r.stderr)
def fix_round(e):
    pods = e["sections"][0]["items"]
    pods[0]["bullets"][1] = "A rewritten second bullet about Applied Intuition's academy."      # rewritten in place
    del pods[1]["bullets"][0]                                                                    # first bullet cut: the rest move up
    pods[2]["who"] = "Hung Lee and four guests"                                                  # who line changed
    pods[3]["meta"] = None                                                                       # meta line removed
    del pods[5]                                                                                  # a whole entry cut
    pods[0], pods[1] = pods[1], pods[0]                                                          # two entries swap places
    e["sections"][1]["items"][0]["bullets"].pop(0)                                               # one bullet cut ...
    e["sections"][1]["items"][0]["bullets"].append("A new third bullet for the PromptMates issue.")   # ... and one added
    e["opening"]["points"].pop(0)                                                                # the first opening point dropped
    e["opening"]["lead"] = "A new lead sentence."
    e["picks"][2]["why"] = "A new reason to try it."
    e["picks"][0]["item"] = pods[0]["id"]                                                        # same words, another entry
    e["sections"][3]["items"][1]["title"] = "Colorado AI Rules Take Effect January 14, 2027"
change(P, fix_round)
new_ed = load(f"{P}/_state/edition.json")
r = run("changed_lines.py", f"{P}/_state/review/edition-r1.json", f"{P}/_state/edition.json")
got = json.loads(r.stdout) if r.returncode == 0 else []
by = {(c["where"], c["role"]): c for c in got}
def at(e, where):
    node = e
    for key, idx in re.findall(r"([a-z_]+)(?:\[(\d+)\])?", where):
        node = node[key]
        if idx:
            node = node[int(idx)]
    return node if isinstance(node, str) or node is None else f'{node["lead"]} {node["text"]}'
check("changed_lines: every line that is still on the page is reported at its place in the NEW edition, with its new words",
      got and all(c["new"] == at(new_ed, c["where"]) for c in got if c["new"] is not None and c["role"] != "link"), r.stderr)
check("changed_lines: every cut line is reported at its place in the OLD edition, with new null",
      all(c["old"] == at(old, c["where"]) for c in got if c["new"] is None))
sheer, hacq = old["sections"][0]["items"][0], old["sections"][0]["items"][1]
check("changed_lines: a rewritten bullet (the entry has moved to second place)",
      by.get(("sections[0].items[1].bullets[1]", "bullet"), {}).get("old") == sheer["bullets"][1]
      and by[("sections[0].items[1].bullets[1]", "bullet")]["item"] == sheer["id"])
check("changed_lines: cutting an entry's first bullet reports that one line, not the bullets that moved up",
      [c for c in got if c["item"] == hacq["id"] and c["role"] == "bullet"]
      == [{"where": "sections[0].items[1].bullets[0]", "old": hacq["bullets"][0], "new": None, "role": "bullet", "item": hacq["id"]}])
check("changed_lines: a who line changed, a meta line removed, a title changed",
      by[("sections[0].items[2].who", "who")]["new"] == "Hung Lee and four guests" and by[("sections[0].items[3].meta", "meta")]["new"] is None
      and by[("sections[3].items[1].title", "title")]["old"].endswith("Amid AG Concerns"))
hov = old["sections"][0]["items"][5]
check("changed_lines: a cut entry gives one line for each thing it printed, and its neighbours are not touched",
      sorted(c["role"] for c in got if c["item"] == hov["id"]) == sorted(["title", "date", "url", "meta"] + ["bullet"] * 3)
      and all(c["new"] is None and c["where"].startswith("sections[0].items[5].") for c in got if c["item"] == hov["id"])
      and not [c for c in got if c["item"] == old["sections"][0]["items"][4]["id"]])
check("changed_lines: an opening point dropped, the lead rewritten, a pick's reason changed, a pick pointed at another entry",
      by[("opening.points[0]", "point")]["new"] is None and by[("opening.lead", "lead")]["new"] == "A new lead sentence."
      and by[("picks[2].why", "pick")]["new"] == "A new reason to try it."
      and by[("picks[0].item", "link")] == {"where": "picks[0].item", "old": sheer["id"], "new": hacq["id"], "role": "link", "item": hacq["id"]}
      and len([c for c in got if c["role"] == "point"]) == 1)
pm = old["sections"][1]["items"][0]
check("changed_lines: one bullet cut and one added in the same entry are a cut and an addition",
      {(c["old"], c["new"]) for c in got if c["item"] == pm["id"] and c["role"] == "bullet"}
      == {(pm["bullets"][0], None), (None, "A new third bullet for the PromptMates issue.")})
check("changed_lines: nothing else is listed (18 lines in all), and the file holds the same list",
      len(got) == 18 and load(f"{P}/_state/review/changed-r1.json") == got and set(got[0]) == {"where", "old", "new", "role", "item"}, f"{len(got)} lines")
r = run("changed_lines.py", f"{P}/_state/review/edition-r1.json", f"{P}/_state/edition.json", "--round", "2")
check("changed_lines --round: writes changed-r2.json", r.returncode == 0 and load(f"{P}/_state/review/changed-r2.json") == got)
r = run("changed_lines.py", f"{P}/_state/missing.json", f"{P}/_state/edition.json")
check("changed_lines: a file that cannot be read is exit 2", r.returncode == 2 and "cannot read" in r.stderr)
r = run("changed_lines.py", f"{P}/_state/edition.json", f"{P}/_state/edition.json")
check("changed_lines: an old file with no round in its name needs --round or --out", r.returncode == 2 and "--round" in r.stderr)

# ---- shuffle_bullets ----------------------------------------------------------------------------
J = sandbox("j")
m = f"{J}/_state/review/shuffle-map.json"
r = run("shuffle_bullets.py", f"{J}/_state/edition.json", "--map", m)
lines = r.stdout.splitlines()
smap = load(m)["lines"] if r.returncode == 0 else {}
check("shuffle: 45 lines (38 bullets, 3 points, the AI point, 3 pick reasons), each '[id] text' and nothing else",
      len(lines) == 45 and all(l.startswith(f"[L{i:02d}] ") for i, l in enumerate(lines, 1)), r.stderr)
check("shuffle: every id maps back to the place that text sits in the edition data",
      len(smap) == 45 and all(at(ed, v["where"]) == v["text"] == lines[int(k[1:]) - 1][6:] for k, v in smap.items()))
order = [v["where"] for v in smap.values()]
check("shuffle: the order is not the page order, and is the same on a second run",
      order != sorted(order) and run("shuffle_bullets.py", f"{J}/_state/edition.json", "--map", m).stdout == r.stdout)
shutil.copy(f"{J}/_state/edition.json", f"{J}/_state/edition-r1.json")
change(J, lambda e: e["picks"][0].update(why="A new reason to listen to Sheer's episode."))
r2 = run("shuffle_bullets.py", f"{J}/_state/edition.json", "--map", m, "--since", f"{J}/_state/edition-r1.json")
check("shuffle --since: only the changed line is printed", len(r2.stdout.splitlines()) == 1 and "A new reason to listen" in r2.stdout, r2.stdout)
sid = r2.stdout[1:4]
save(f"{J}/f.json", {"reviewer": "standalone-reviewer", "round": 2, "pass": False, "findings": [{"id": "S1", "where": sid, "line": "x", "code": "S1", "severity": "must", "problem": "p", "evidence": "", "fix": ""}]})
r3 = run("shuffle_bullets.py", "--resolve", f"{J}/f.json", "--map", m)
f = load(f"{J}/f.json")["findings"][0]
check("shuffle --resolve: a finding's short id becomes the place on the page", r3.returncode == 0 and f["where"] == "picks[0].why" and f["shuffle_id"] == sid, r3.stderr)
r = run("shuffle_bullets.py", f"{J}/missing.json", "--map", m)
check("shuffle: an edition that cannot be read is exit 2, as the check scripts do", r.returncode == 2, r.stderr)

print(f"\n{'ALL CHECKS PASSED' if not failed else str(len(failed)) + ' CHECK(S) FAILED'}")
sys.exit(1 if failed else 0)
PY
status=$?
if [ "$status" -ne 0 ]; then echo "tests/test_records.sh: FAILED"; exit 1; fi
echo "tests/test_records.sh: passed"
