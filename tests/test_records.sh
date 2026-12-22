#!/usr/bin/env bash
# Check the record keeping (record_edition.py, reconcile.py) and
# shuffle_bullets.py in a throwaway copy of the repo's config and records.
# Nothing in the real repo is touched and nothing is asked of GitHub: reconcile
# is given saved pull request answers through --pr-json.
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
import json, os, shutil, subprocess, sys

REPO, TMP = os.environ["REPO"], os.environ["TMP"]
FIX = f"{REPO}/tests/fixtures/edition-v14.json"
PR_URL = "https://github.com/jamie-the-rec-lab/thereclab-site/pull/58"
failed = []
def check(what, ok, detail=""):
    print(("ok      " if ok else "FAILED  ") + what + (f"\n        {detail}" if detail and not ok else ""))
    if not ok:
        failed.append(what)
def read(p):
    return open(p, encoding="utf-8").read()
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

def record_only(root):
    """The record: everything but the report and the saved pull request answer."""
    return {k: v for k, v in snapshot(root).items() if k not in ("pr.json", "_state/publish-report.json")}

def sandbox(name, version=13, edition=None):
    """A copy of what the record keeping reads, as it stood before Version 14 was recorded."""
    root = f"{TMP}/{name}"
    os.makedirs(f"{root}/digest/published"); os.makedirs(f"{root}/_state")
    shutil.copytree(f"{REPO}/config", f"{root}/config")
    shutil.copy(f"{REPO}/digest/template.html", f"{root}/digest/template.html")
    log = [l for l in read(f"{REPO}/digest/featured-log.tsv").splitlines() if not l.startswith("2026-12-20\t")]
    open(f"{root}/digest/featured-log.tsv", "w", encoding="utf-8").write("\n".join(log) + "\n")
    open(f"{root}/digest/version.txt", "w").write(f"{version}\n")
    ed = json.load(open(FIX, encoding="utf-8"))
    if edition:
        edition(ed)
    json.dump(ed, open(f"{root}/_state/edition.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    build(root)
    return root
def build(root):
    r = run("build_page.py", f"{root}/_state/edition.json", "--out-dir", f"{root}/_state/out")
    assert r.returncode == 0, r.stderr
    shutil.copy(f"{root}/_state/out/public.html", f"{root}/_state/public.html")
def record(root, *extra):
    return run("record_edition.py", f"{root}/_state/edition.json", "--root", root, *extra)
NORMAL = ("--pr", "58", "--pr-url", PR_URL, "--site-commit", "01e9daba5fa03ea511767ae6164d1f04823ecc92")

# ---- record_edition: a first record ---------------------------------------------------
A = sandbox("a")
before = len(rows(A))
r = record(A, *NORMAL)
pend = json.load(open(f"{A}/_state/pending-review.json")) if r.returncode == 0 else {}
rep = json.load(open(f"{A}/_state/publish-report.json")) if r.returncode == 0 else {}
ed = json.load(open(FIX, encoding="utf-8"))
ids = [it["id"] for s in ed["sections"] for it in s["items"]]
check("record: exits 0", r.returncode == 0, r.stderr)
check("record: version.txt is 14", read(f"{A}/digest/version.txt") == "14\n")
new = rows(A)[before:]
check("record: one featured-log row per item: run date, library source, id exactly as in the data, title",
      [l.split("\t")[2] for l in new] == ids and all(l.split("\t")[0] == "2026-12-20" and len(l.split("\t")) == 4 for l in new)
      and "2026-12-20\tPromptMates\tPromptMates/2026-12-14-how-camunda-automates-recruiter-assignment-casey-firey-head-of-talent-ops.md\tHow Camunda Automates Recruiter Assignment" in new
      and "2026-12-20\tRecOps Collective\tRecOps Collective/2026-12-18-week-of-december-14th-2026.md\tWeek of December 14th, 2026" in new)
check("record: the rows match the ones the Sunday run wrote by hand for the same items",
      set(new) <= set(read(f"{REPO}/digest/featured-log.tsv").splitlines()))
check("record: archive copies are the public page byte for byte and the edition data",
      read(f"{A}/digest/published/2026-12-21-v14.html") == read(f"{A}/_state/public.html")
      and read(f"{A}/digest/published/2026-12-21-v14.json") == read(f"{A}/_state/edition.json"))
check("record: pending-review.json has what reconcile needs",
      pend.get("pr_number") == 58 and pend.get("pr_url") == PR_URL and pend.get("version") == 14
      and pend.get("edition_date") == "21st December 2026" and pend.get("run_date") == "2026-12-20"
      and pend.get("previous_live_version") == 13 and pend.get("featured_rows") == new
      and pend.get("archive") == "digest/published/2026-12-21-v14.html"
      and pend.get("archive_data") == "digest/published/2026-12-21-v14.json"
      and pend.get("review_url", "").startswith("https://") and pend.get("site_commit", "").startswith("01e9dab"), json.dumps(pend)[:400])
check("record: publish-report.json keeps today's fields and adds picks",
      rep.get("date") == "2026-12-20" and rep.get("version") == 14 and rep.get("edition_date") == "21st December 2026"
      and rep.get("url") == "https://thereclab.ai/digest" and rep.get("proposed") is True and rep.get("pr_number") == 58
      and rep.get("pr_url") == PR_URL and rep.get("review_url") == pend.get("review_url") and rep.get("preview_built") is None
      and rep.get("launches") == ["Greenhouse", "Juicebox"] and rep.get("items") == 16
      and rep.get("sections") == {"Recruiting Podcasts": 6, "Recruiting Newsletters": 3, "Recruiting reports, product updates, and more": 5, "AI & Tech Picks": 2}
      and rep.get("build") == "digest/builds/2026-12-21.html" and rep.get("archive") == pend.get("archive")
      and rep.get("site_commit") == pend.get("site_commit") and rep.get("problems") == []
      and [p["label"] for p in rep.get("picks", [])] == ["Listen", "Read", "Try"]
      and rep["picks"][0] == {"label": "Listen", "item": ids[0], "source": "10x Recruiting", "title": "How to Build an Elite Recruiting Team From Scratch"}
      and rep.get("fact_check") == "not recorded" and rep.get("review") is None, json.dumps(rep)[:600])

r = record(A, *NORMAL, "--preview-built", "yes")
check("record again for the same version: nothing added twice, the preview confirmation is taken up",
      r.returncode == 0 and len(rows(A)) == before + 16 and json.load(open(f"{A}/_state/publish-report.json"))["preview_built"] is True, r.stderr)

# ---- record_edition: the review summary ----------------------------------------------------
os.makedirs(f"{A}/_state/review")
def findings(name, rnd, items):
    json.dump({"reviewer": name, "round": rnd, "pass": not [f for f in items if f[1] == "must"],
               "findings": [{"id": i, "severity": s, "where": "sections[0].items[0].bullets[0]", "line": "x",
                             "code": "A2", "problem": "p", "evidence": "e", "fix": "f"} for i, s in items]},
              open(f"{A}/_state/review/{name}-r{rnd}.json", "w"))
findings("fact-checker", 1, [("FC1", "must"), ("FC2", "must"), ("FC3", "should")]); findings("fact-checker", 2, [])
findings("cold-reader", 1, [("R1", "should")]); findings("standalone-reviewer", 1, []); findings("standards-reviewer", 1, [("E1", "must")])
findings("standards-reviewer", 2, [("E1", "must")])
json.dump([{"id": "FC1", "action": "fixed"}, {"id": "FC2", "action": "cut"}, {"id": "E1", "action": "fixed"}], open(f"{A}/_state/review/response-r1.json", "w"))
json.dump([{"id": "E1", "action": "cut"}], open(f"{A}/_state/review/response-r2.json", "w"))
json.dump({"reviewer": "scripts", "round": 1, "pass": True, "findings": []}, open(f"{A}/_state/review/scripts-page.json", "w"))
r = record(A, *NORMAL)
rep = json.load(open(f"{A}/_state/publish-report.json")) if r.returncode == 0 else {}
rv = rep.get("review") or {}
check("record: review summary read from _state/review/ (rounds, findings, what was cut, script checks)",
      rep.get("fact_check") == "corrected 3" and rep.get("checks_passed") is True and rv.get("rounds") == 2
      and rv.get("open_must") == 0 and rv.get("passed") is True and rv.get("missing") == []
      and rv["reviewers"]["fact-checker"] == {"rounds": 2, "pass": True, "findings": 3, "must": 2, "should": 1, "open_must": 0}
      and rv["reviewers"]["standards-reviewer"]["pass"] is True and rv["responses"] == {"fixed": 2, "cut": 2, "declined": 0}
      and rv["scripts"] == {"scripts-page": {"pass": True, "findings": 0}}, json.dumps(rep.get("review"))[:500] + r.stderr)
os.remove(f"{A}/_state/review/response-r2.json")
r = record(A, *NORMAL)
rep = json.load(open(f"{A}/_state/publish-report.json"))
check("record: a 'must' still open in a reviewer's last round shows in the report",
      rep["review"]["open_must"] == 1 and rep["review"]["passed"] is False and rep["fact_check"] == "corrected 3")

# ---- record_edition: an edit after review -------------------------------------------------
def change(root, fn):
    e = json.load(open(f"{root}/_state/edition.json", encoding="utf-8")); fn(e)
    json.dump(e, open(f"{root}/_state/edition.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
change(A, lambda e: e["sections"][0]["items"][0]["bullets"].__setitem__(2, "A corrected third bullet about Sheer's interview test."))
r = record(A, "--edit", "--site-commit", "abc1234")
check("edit before rebuilding: refused, because the public page no longer matches the data",
      r.returncode == 1 and "was not built from" in r.stderr, r.stderr)
build(A)
log_before = rows(A)
r = record(A, "--edit", "--site-commit", "abc1234")
check("edit: archive copies overwritten, site commit updated, featured log untouched",
      r.returncode == 0 and "A corrected third bullet" in read(f"{A}/digest/published/2026-12-21-v14.html")
      and "A corrected third bullet" in read(f"{A}/digest/published/2026-12-21-v14.json")
      and rows(A) == log_before and read(f"{A}/digest/version.txt") == "14\n"
      and json.load(open(f"{A}/_state/pending-review.json"))["site_commit"] == "abc1234"
      and json.load(open(f"{A}/_state/publish-report.json"))["site_commit"] == "abc1234", r.stderr)
gone = ids[5]
def drop(e):
    e["sections"][0]["items"] = [it for it in e["sections"][0]["items"] if it["id"] != gone]
change(A, drop); build(A)
r = record(A, "--edit", "--site-commit", "abc1235")
check("edit that takes an item off the page, without --removed: log untouched and the script says so",
      r.returncode == 0 and rows(A) == log_before and "no longer on the page" in r.stdout and gone in r.stdout, r.stdout + r.stderr)
r = record(A, "--edit", "--site-commit", "abc1235", "--removed", gone)
pend = json.load(open(f"{A}/_state/pending-review.json"))
check("edit with --removed: that row goes from the featured log and from the pending record, nothing else",
      r.returncode == 0 and rows(A) == [l for l in log_before if l.split("\t")[2] != gone] and len(pend["featured_rows"]) == 15
      and json.load(open(f"{A}/_state/publish-report.json"))["sections"]["Recruiting Podcasts"] == 5, r.stderr)
r = record(A, "--edit", "--site-commit", "abc1235", "--removed", rows(A)[0].split("\t")[2])
check("edit: --removed refuses a row that belongs to an earlier edition", r.returncode == 1 and "earlier edition" in r.stderr, r.stderr)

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
json.dump({"pr_number": 57, "version": 13, "featured_rows": []}, open(f"{D}/_state/pending-review.json", "w"))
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
r = record(F, *NORMAL, "--dry-run")
check("record --dry-run: says what it would do, writes nothing", r.returncode == 0 and "16 featured-log row(s) added" in r.stdout
      and not os.path.exists(f"{F}/_state/pending-review.json") and read(f"{F}/digest/version.txt") == "13\n", r.stderr)
r = run("record_edition.py", "--root", F, "--not-proposed", "the fact-check could not be cleared")
rep = json.load(open(f"{F}/_state/publish-report.json")) if r.returncode == 0 else {}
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
def reconcile(root, state=None, *extra):
    args = ["--root", root, *extra]
    if state is not None:
        json.dump(state, open(f"{root}/pr.json", "w"))
        args += ["--pr-json", f"{root}/pr.json"]
    return run("reconcile.py", *args)
OPEN = {"number": 58, "state": "open", "merged": False, "merged_at": None}
MERGED = {"number": 58, "state": "closed", "merged": True, "merged_at": "2026-12-22T09:00:00Z"}
CLOSED = {"number": 58, "state": "closed", "merged": False, "merged_at": None}

H = sandbox("h")
log_before_record = read(f"{H}/digest/featured-log.tsv")
snap = snapshot(H)
r = reconcile(H)
check("reconcile, nothing pending: exit 0, nothing changed", r.returncode == 0 and "Nothing to reconcile" in r.stdout and snapshot(H) == snap, r.stderr)
record(H, *NORMAL)
recorded = snapshot(H)

r = reconcile(H, OPEN)
rep = json.load(open(f"{H}/_state/publish-report.json"))
after = snapshot(H)
check("reconcile, still open: exit 10, prints the link, record untouched",
      r.returncode == 10 and PR_URL in r.stdout and {k: v for k, v in after.items() if k not in ("pr.json", "_state/publish-report.json")}
      == {k: v for k, v in recorded.items() if k != "_state/publish-report.json"}, r.stdout + r.stderr)
check("reconcile, still open: the report now says last week's edition is waiting and nothing new is proposed",
      rep["proposed"] is False and rep["date"] == "2026-12-27" and rep["awaiting_previous"]["version"] == 14
      and rep["awaiting_previous"]["pr_url"] == PR_URL and rep["sections"]["Recruiting Podcasts"] == 6)

r = run("record_edition.py", "--root", H, "--not-proposed", "last week's edition is still open")
rep2 = json.load(open(f"{H}/_state/publish-report.json"))
check("record --not-proposed after that: keeps what reconcile found (still waiting, its link) and adds the reason",
      r.returncode == 0 and rep2["proposed"] is False and rep2["blocked_by"] == "last week's edition is still open"
      and rep2["awaiting_previous"] == rep["awaiting_previous"] and rep2["pending_review"]["pr_url"] == PR_URL
      and rep2["sections"] == rep["sections"], r.stderr)

for what, state in (("an answer for a different pull request", {"number": 7, "state": "open"}),
                    ("a state it does not know", {"number": 58, "state": "draft"}), ("an answer that is not a pull request", [1, 2])):
    snap = record_only(H); r = reconcile(H, state)
    check(f"reconcile, cannot tell ({what}): exit 2, the record untouched", r.returncode == 2 and "hard stop" in r.stderr and record_only(H) == snap, r.stderr)
snap = record_only(H); r = run("reconcile.py", "--root", H, "--pr-json", f"{H}/missing.json")
rep = json.load(open(f"{H}/_state/publish-report.json"))
check("reconcile, cannot tell (no answer at all): exit 2, the record untouched, the report says nothing was proposed and why",
      r.returncode == 2 and record_only(H) == snap and rep["proposed"] is False and rep["awaiting_previous"] is None
      and "could not tell" in rep["blocked_by"] and rep["date"] == "2026-12-27", r.stderr)
snap = snapshot(H); r = run("reconcile.py", "--root", H, "--pr-json", f"{H}/missing.json", "--dry-run")
check("reconcile --dry-run, cannot tell: exit 2, nothing changed at all", r.returncode == 2 and snapshot(H) == snap, r.stderr)

snap = snapshot(H); r = reconcile(H, CLOSED, "--dry-run"); snap["pr.json"] = open(f"{H}/pr.json", "rb").read()
check("reconcile --dry-run, closed without merging: exit 11, says what it would do, changes nothing",
      r.returncode == 11 and "16 featured-log row(s) removed" in r.stdout and "version.txt back to 13" in r.stdout and snapshot(H) == snap, r.stdout + r.stderr)
r = reconcile(H, CLOSED)
runlog = read(f"{H}/_state/RUN_LOG.tsv") if os.path.exists(f"{H}/_state/RUN_LOG.tsv") else ""
check("reconcile, closed without merging: exit 11", r.returncode == 11, r.stderr)
check("  its featured-log rows are removed and no others", read(f"{H}/digest/featured-log.tsv") == log_before_record)
check("  version.txt is back to 13", read(f"{H}/digest/version.txt") == "13\n")
check("  its archive copies are in digest/published/not-published/",
      sorted(os.listdir(f"{H}/digest/published/not-published")) == ["2026-12-21-v14.html", "2026-12-21-v14.json"]
      and not os.path.exists(f"{H}/digest/published/2026-12-21-v14.html"))
check("  the decision is logged and the pending file is gone",
      "2026-12-27\t0\treconcile\tSite pull request 58 was closed without merging" in runlog and runlog.rstrip("\n").endswith("\tdecision\tyes")
      and not os.path.exists(f"{H}/_state/pending-review.json"), runlog)
r = record(H, "--pr", "59", "--pr-url", PR_URL.replace("58", "59"), "--site-commit", "abc1239")
check("after that the same edition can be recorded afresh as Version 14", r.returncode == 0 and len(rows(H)) == before + 16
      and os.path.exists(f"{H}/digest/published/2026-12-21-v14.html"), r.stderr)
r = reconcile(H, {**CLOSED, "number": 59})
check("a second closed proposal of the same version does not overwrite the first in not-published/",
      r.returncode == 11 and len(os.listdir(f"{H}/digest/published/not-published")) == 4, str(os.listdir(f"{H}/digest/published/not-published")))

I = sandbox("i"); record(I, *NORMAL); recorded = snapshot(I)
r = reconcile(I, MERGED); after = snapshot(I)
check("reconcile, merged: exit 0, pending file removed, version, rows and archive kept",
      r.returncode == 0 and "_state/pending-review.json" not in after
      and {k: v for k, v in after.items() if k != "pr.json"} == {k: v for k, v in recorded.items() if k != "_state/pending-review.json"}, r.stderr)

# ---- shuffle_bullets ----------------------------------------------------------------------------
J = sandbox("j")
m = f"{J}/_state/review/shuffle-map.json"
r = run("shuffle_bullets.py", f"{J}/_state/edition.json", "--map", m)
lines = r.stdout.splitlines()
smap = json.load(open(m))["lines"] if r.returncode == 0 else {}
def at(e, where):
    import re
    node = e
    for key, idx in re.findall(r"([a-z_]+)(?:\[(\d+)\])?", where):
        node = node[key]
        if idx:
            node = node[int(idx)]
    return node if isinstance(node, str) else f'{node["lead"]} {node["text"]}'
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
json.dump({"reviewer": "standalone-reviewer", "round": 2, "pass": False, "findings": [{"id": "S1", "where": sid, "line": "x", "code": "S1", "severity": "must", "problem": "p", "evidence": "", "fix": ""}]}, open(f"{J}/f.json", "w"))
r3 = run("shuffle_bullets.py", "--resolve", f"{J}/f.json", "--map", m)
f = json.load(open(f"{J}/f.json"))["findings"][0]
check("shuffle --resolve: a finding's short id becomes the place on the page", r3.returncode == 0 and f["where"] == "picks[0].why" and f["shuffle_id"] == sid, r3.stderr)

print(f"\n{'ALL CHECKS PASSED' if not failed else str(len(failed)) + ' CHECK(S) FAILED'}")
sys.exit(1 if failed else 0)
PY
status=$?
if [ "$status" -ne 0 ]; then echo "tests/test_records.sh: FAILED"; exit 1; fi
echo "tests/test_records.sh: passed"
