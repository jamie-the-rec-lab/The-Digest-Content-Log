#!/usr/bin/env bash
# Offline tests for the scripts that gather, check and report.
#
#     bash tests/test_checks.sh           run everything, print PASS or FAIL per test
#     KEEP=1 bash tests/test_checks.sh    keep the working copy and print where it is
#
# Nothing here uses the network, TranscriptAPI or any paid service, and nothing
# is written to this repo: the tests copy scripts/, config/, docs/, digest/,
# library/ and the fixtures into a temporary folder and work there. The copy is
# rolled back to the state before the 20 December 2026 run (Version 13 current,
# no Version 14 rows in the featured log), the clock is pinned to 2026-12-20
# with DIGEST_TODAY, and one whole run is then played through its scripts with
# the fetcher and the reviewers stubbed.
#
# Covers: the config reader; duplicate detection against the library's real
# files (the Lenny's Podcast and How I AI retitles and the Recruiting Future
# EP 844 double upload from _state/RUN_LOG.tsv); the fetcher and fetch_all with
# the network stubbed; index titles; preflight and the handovers it carries
# over; collect_evidence; quote_check and page_check on
# tests/fixtures/edition-v14.json; log_decision; run_check before and after
# recording; health_report from that sample state; check_summaries.
#
# Exit 0 when every test passes, 1 otherwise.

set -u
REPO="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/digest-checks.XXXXXX")"
SB="$WORK/repo"
export REPO SB WORK
export DIGEST_TODAY=2026-12-20 PYTHONDONTWRITEBYTECODE=1
pass=0; fail=0

cleanup() { if [ "${KEEP:-0}" = "1" ]; then echo "working copy kept at $WORK"; else rm -rf "$WORK"; fi; }
trap cleanup EXIT

py() {  # py "<test name>" <<'EOF' ... python ... EOF
  local name="$1" out code
  code="$(cat)"
  if out="$(cd "$SB" && python3 -c "$PRELUDE
$code" 2>&1)"; then
    echo "PASS  $name"; pass=$((pass + 1))
    echo "$out" | grep '^NOTE: ' | sed 's/^NOTE: /        /'
  else
    echo "FAIL  $name"; echo "$out" | tail -30 | sed 's/^/        /'; fail=$((fail + 1))
  fi
  return 0
}

PRELUDE='
import copy, glob, hashlib, json, os, re, shutil, subprocess, sys
SB, REPO, WORK = os.environ["SB"], os.environ["REPO"], os.environ["WORK"]
sys.path.insert(0, os.path.join(SB, "scripts"))
TODAY = "2026-12-20"
def sh(*cmd):
    r = subprocess.run(list(cmd), cwd=SB, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr
def script(name, *args):
    return sh(sys.executable, os.path.join("scripts", name), *args)
def load(rel):
    return json.load(open(os.path.join(SB, rel), encoding="utf-8"))
def save(rel, data):
    os.makedirs(os.path.dirname(os.path.join(SB, rel)), exist_ok=True)
    json.dump(data, open(os.path.join(SB, rel), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
def read(rel):
    return open(os.path.join(SB, rel), encoding="utf-8").read()
def write(rel, text):
    os.makedirs(os.path.dirname(os.path.join(SB, rel)), exist_ok=True)
    open(os.path.join(SB, rel), "w", encoding="utf-8").write(text)
def pin_events():
    """The run record stamps events with the real clock. Move them to the pinned day."""
    p = os.path.join(SB, "_state", "run-events.jsonl")
    if os.path.exists(p):
        s = re.sub(r"\"at\": \"\d{4}-\d{2}-\d{2}", "\"at\": \"" + TODAY, open(p).read())
        open(p, "w").write(s)
def check(cond, msg=""):
    if not cond:
        print("ASSERTION FAILED:", msg); sys.exit(1)
'

# ---------------------------------------------------------------- set up ---
mkdir -p "$SB/_state"
for d in scripts config docs digest tests library; do cp -r "$REPO/$d" "$SB/$d"; done
[ -d "$REPO/.claude" ] && cp -r "$REPO/.claude" "$SB/.claude"
find "$SB" -name __pycache__ -type d -prune -exec rm -rf {} +
cp "$REPO/_state/skip-ids.txt" "$SB/_state/skip-ids.txt"
[ -f "$REPO/_state/summary-baseline.txt" ] && cp "$REPO/_state/summary-baseline.txt" "$SB/_state/"
grep '^#' "$REPO/_state/RUN_LOG.tsv" > "$SB/_state/RUN_LOG.tsv"
python3 - <<'EOF'
import os, glob
SB = os.environ["SB"]
log = os.path.join(SB, "digest", "featured-log.tsv")
rows = [l for l in open(log, encoding="utf-8") if not l.startswith("2026-12-20\t")]
open(log, "w", encoding="utf-8").write("".join(rows))
open(os.path.join(SB, "digest", "version.txt"), "w").write("13\n")
for p in glob.glob(os.path.join(SB, "digest", "published", "*-v14.*")) + glob.glob(os.path.join(SB, "digest", "builds", "*.html")):
    os.remove(p)
EOF
echo "Working copy ready (state as it was before the 20 December 2026 run)."
echo

# ----------------------------------------------------------------- config ---
py "config reader: both files parse, 13 shows and 14 addresses" <<'EOF'
import digestlib as dl
s, c = dl.load_sources(), dl.load_config()
shows = dl.shows(s)
check(len(shows) == 13 and sum(len(x["urls"]) for x in shows) == 14, f"{len(shows)} shows")
check(c["site"]["repo"] == "jamie-the-rec-lab/thereclab-site" and c["digest"]["freshness_weeks"] == 8, "config values")
check("lukeeaton.com" in dl.signup_pages(s), "sign-up pages")
try:
    import yaml
except ImportError:
    print("NOTE: PyYAML not installed, comparison with it skipped"); sys.exit(0)
for rel in ("config/sources.yaml", "config/config.yaml"):
    check(dl._load(rel) == yaml.safe_load(open(rel, encoding="utf-8")), rel + " differs from PyYAML")
EOF

py "config reader: a line it cannot place is an error naming the line" <<'EOF'
import digestlib as dl
try:
    dl.parse_yaml("podcasts:\n  shows:\n    - name: A\n   url: x\n", "test.yaml")
    check(False, "no error raised")
except dl.ConfigError as e:
    check("line 4" in str(e), str(e))
EOF

# ------------------------------------------------------ duplicate detection ---
py "duplicates: Lenny's Podcast retitle 19qrLchbQEc is recognised by video id" <<'EOF'
import fetch_transcripts as ft
d = os.path.join(SB, "library/tech/transcripts/Lenny's Podcast")
ep = {"id": "19qrLchbQEc", "title": "How to find product-market fit (but, actually) | Rob Snyder (Author, The Power of Pull)", "date": "2026-10-25"}
v, h = ft.find_held(ep, ft.held_episodes(d, d + "-none"), {})
check(v == "same-video" and h["file"].startswith("2026-10-25-an-86-minute-guide"), (v, h and h["file"]))
EOF

py "duplicates: Lenny's Podcast retitle Xa6rrKzNTIg is recognised by video id" <<'EOF'
import fetch_transcripts as ft
d = os.path.join(SB, "library/tech/transcripts/Lenny's Podcast")
ep = {"id": "Xa6rrKzNTIg", "title": "We're entering the era of generalists | Inside tech's next wave", "date": "2026-12-06"}
v, h = ft.find_held(ep, ft.held_episodes(d, d + "-none"), {})
check(v == "same-video" and h["file"].startswith("2026-12-06-inside-techs-fastest-growing-role"), (v, h and h["file"]))
EOF

py "duplicates: How I AI retitle ZDpP7JXPlhc is recognised by video id" <<'EOF'
import fetch_transcripts as ft
d = os.path.join(SB, "library/tech/transcripts/How I AI")
ep = {"id": "ZDpP7JXPlhc", "title": "Token fraud is here and it's BAD. Here's what you need to know", "date": "2026-11-16"}
v, h = ft.find_held(ep, ft.held_episodes(d, d + "-none"), {})
check(v == "same-video" and h["file"] == "2026-11-16-how-i-fight-token-fraud-as-an-ai-founder.md", (v, h and h["file"]))
EOF

py "duplicates: Recruiting Future EP 844 second upload is caught by title and date, and by the skip list" <<'EOF'
import fetch_transcripts as ft
d = os.path.join(SB, "library/podcasts/transcripts/Recruiting Future")
ep = {"id": "sFua-mYgnFo", "title": "EP 844 What AI Is Really Doing In Recruiting", "date": "2026-12-04"}
held = ft.held_episodes(d, d + "-none")
v, h = ft.find_held(ep, held, {})
check(v == "same-recording" and h["id"] == "BsCE77MujvA", (v, h and h["id"]))
v, h = ft.find_held(ep, held, ft.read_skip_ids())
check(v == "skip-list", "the seeded _state/skip-ids.txt should list sFua-mYgnFo, got %r" % v)
EOF

py "duplicates: a new episode, and the same title 16 days later, are not duplicates" <<'EOF'
import fetch_transcripts as ft
d = os.path.join(SB, "library/podcasts/transcripts/Recruiting Future")
held = ft.held_episodes(d, d + "-none")
check(ft.find_held({"id": "AAAAAAAAAAA", "title": "Ep 849: A Brand New Episode About Hiring", "date": "2026-12-21"}, held, {})[0] is None, "new episode")
check(ft.find_held({"id": "BBBBBBBBBBB", "title": "EP 900 What AI Is Really Doing In Recruiting", "date": "2026-12-21"}, held, {})[0] is None, "16 days apart")
check(ft.core_title("Brainfood Live On Air - Ep423 - Recruitment in 2026, The Verdict!") == "brainfood-live-on-air-recruitment-in-2026-the-verdict", "core title")
check(ft.core_title("7 Recruiting Trends and Lessons That Defined 2026").startswith("7-recruiting"), "a number that is part of the title stays")
EOF

py "fetcher (network stubbed): held episodes cost no request; a second upload is skipped and recorded; descriptions keep their chapters" <<'EOF'
import fetch_transcripts as ft
ft.PAUSE = 0
desc = "Intro text. " * 150 + "\nChapters\n00:00 Intro\n11:44 Interviews start\n35:10 Wrap up\n"
E = lambda i, t, d, desc="": {"id": i, "title": t, "date": d, "published": d + "T09:00:00+00:00", "channel": "Recruiting Future", "description": desc}
feed = [E("NEWNEWNEW01", "Ep 849: Hiring In 2027", "2026-12-19", desc),
        E("sFua-mYgnFo", "EP 844 What AI Is Really Doing In Recruiting", "2026-12-04"),
        E("eD-UqwLlOLE", "Ep 847: AI In TA Without The Noise (new name)", "2026-12-16"),
        E("DUPDUPDUP03", "AI In TA Without The Noise", "2026-12-18"),
        E("PREVIEW0004", "Making Interviews an Accurate Job Preview", "2026-12-19"),
        E("TRAILER0005", "Trailer: next week", "2026-12-19"),
        E("FAILFAIL006", "Ep 850: One That Fails", "2026-12-18")]
calls = []
def transcript(vid):
    calls.append(vid)
    if vid == "FAILFAIL006":
        raise ft.TranscriptError("http_408: Request failed, please retry", 408, "")
    n = 60 if vid == "TRAILER0005" else 900
    return [{"text": "word " * 8 + ".", "start": i * 4} for i in range(n)], n * 4, "en"
ft.list_episodes_with_retry = lambda url, limit=10: feed[:limit]
ft.get_transcript = transcript
res = ft.fetch_show("https://www.youtube.com/user/mattalder1/videos", "Recruiting Future", "podcasts/transcripts", "20240101", "10")
check(calls == ["NEWNEWNEW01", "PREVIEW0004", "TRAILER0005", "FAILFAIL006"], f"transcripts requested for {calls}")
check(len(res["saved"]) == 2 and len(res["teasers"]) == 1 and len(res["duplicates"]) == 3 and len(res["failed"]) == 1, res)
check(any("job-preview" in p for p in res["saved"]), "a full episode with 'preview' in its title must not be filed as a teaser")
kept = read(res["saved"][0]).split("## Episode description\n\n")[1].split("\n\n## Transcript")[0]
check(len(kept) > 1500 and "11:44 Interviews start" in kept, f"description kept {len(kept)} characters")
check("DUPDUPDUP03" in ft.read_skip_ids(), "second upload not added to the skip list")
ev = [json.loads(l) for l in open(os.path.join(SB, "_state/run-events.jsonl"))]
dup = [e for e in ev if e["kind"] == "duplicate_skipped"]
check(len(dup) == 1 and dup[0]["new_id"] == "DUPDUPDUP03" and dup[0]["held_id"] == "eD-UqwLlOLE" and dup[0]["new_title"] and dup[0]["held_title"], dup)
check(any(e["kind"] == "retitled" and e["id"] == "eD-UqwLlOLE" for e in ev), "retitled video not recorded")
check("DUPDUPDUP03" in read("_state/RUN_LOG.tsv"), "no run log row for the skip")
# put the copy back as it was for the tests that follow
for p in res["saved"] + res["teasers"]:
    os.remove(os.path.join(SB, p))
shutil.copy(os.path.join(REPO, "_state/skip-ids.txt"), os.path.join(SB, "_state/skip-ids.txt"))
write("_state/run-events.jsonl", "")
write("_state/RUN_LOG.tsv", "".join(l for l in open(os.path.join(REPO, "_state/RUN_LOG.tsv")) if l.startswith("#")))
EOF

py "fetcher: the warning for a full listing with nothing held fires even when one episode fails" <<'EOF'
import fetch_transcripts as ft
ft.PAUSE = 0
feed = [{"id": "T%010d" % i, "title": "Brand new %d" % i, "date": "2026-12-%02d" % (i + 1), "published": "2026-12-01T00:00:00+00:00", "channel": "t", "description": ""} for i in range(10)]
def transcript(vid):
    if vid.endswith("3"):
        raise ft.TranscriptError("http_500: boom", 500, "")
    return [{"text": "word " * 8 + ".", "start": i * 4} for i in range(900)], 3600, "en"
ft.list_episodes_with_retry = lambda url, limit=10: feed[:limit]
ft.get_transcript = transcript
res = ft.fetch_show("https://www.youtube.com/user/x/videos", "Test Show", "podcasts/transcripts", None, "10")
shutil.rmtree(os.path.join(SB, "library/podcasts/transcripts/Test Show")); write("_state/run-events.jsonl", "")
check(len(res["saved"]) == 9 and len(res["failed"]) == 1 and res["hit_limit"] is True, res)
EOF

# ---------------------------------------------- preflight and carry-over ---
py "preflight (offline): stops on a damaged template and clears nothing" <<'EOF'
save("_state/evidence/items/podcast--left-over.json", {"id": "x", "collected": "2026-12-13"})
tpl = os.path.join(SB, "digest/template.html"); keep = open(tpl, "rb").read()
open(tpl, "ab").write(b"\n<!-- stray -->\n")
code, out = script("preflight.py", "--offline")
open(tpl, "wb").write(keep)
check(code == 1 and "template is not intact" in out, out)
check(os.path.exists(os.path.join(SB, "_state/evidence/items/podcast--left-over.json")) and not os.path.exists(os.path.join(SB, "_state/run.json")), "a stopped preflight must not open the run")
os.remove(os.path.join(SB, "_state/evidence/items/podcast--left-over.json"))
EOF

py "preflight (offline): opens the run; clears handovers that were featured or left the window, keeps the rest" <<'EOF'
h = json.load(open(os.path.join(SB, "tests/fixtures/handovers", [f for f in os.listdir(os.path.join(SB, "tests/fixtures/handovers")) if f.startswith("podcast--")][0])))
def left(name, **change):
    x = dict(h, collected="2026-12-13"); x.update(change)
    save("_state/evidence/items/" + name, x)
left("podcast--carried.json")                                                             # in the window, never featured
left("podcast--featured.json", id="Recruiting Future/2026-12-09-ep-845-is-ai-driving-bad-hiring-decisions.md", date="2026-12-09")
left("podcast--too-old.json", id="10x Recruiting/2026-09-30-an-episode-nobody-featured.md", date="2026-09-30")
left("launch--featured-url.json", kind="launch", id="https://www.ashbyhq.com/product-updates/people-workflows/", date="2026-12-08")
write("_state/evidence/tsv/podcasts--old.tsv", "x|||y|||z|||t\n")
write("_state/run-events.jsonl", '{"at": "2026-12-13T10:00:00", "kind": "fetch"}\n')
code, out = script("preflight.py", "--offline")
check(code == 0 and "GO." in out, out)
left_now = sorted(os.path.basename(p) for p in glob.glob(os.path.join(SB, "_state/evidence/items/*.json")))
check(left_now == ["podcast--carried.json"], f"left after opening: {left_now}\n{out}")
check("was featured on 2026-12-13" in out and "has left the 8 week window" in out and "1 handover(s) from earlier weeks are kept" in out, out)
check(load("_state/run.json")["run_date"] == TODAY and not glob.glob(os.path.join(SB, "_state/evidence/tsv/*")) and read("_state/run-events.jsonl").count("2026-12-13") == 0, "run not opened cleanly")
save("_state/evidence/items/podcast--this-week.json", {"id": "y"})
code, out = script("preflight.py", "--offline")
check(code == 0 and os.path.exists(os.path.join(SB, "_state/evidence/items/podcast--this-week.json")), "a second call the same day cleared this week's work")
os.remove(os.path.join(SB, "_state/evidence/items/podcast--this-week.json"))
pin_events()
EOF

py "carry-over: the items of an edition still waiting for review keep their handovers until it is settled" <<'EOF'
import collect_evidence as ce, digestlib as dl
day = dl.parse_date(TODAY)
h = {"id": "Recruiting Future/2026-12-09-ep-845-is-ai-driving-bad-hiring-decisions.md", "date": "2026-12-09", "collected": "2026-12-13"}
check(ce.leftover_reason(h, day, 56, ce.settled_featured(SB, day)) == "its item was featured on 2026-12-13", "settled edition")
save("_state/pending-review.json", {"version": 13, "run_date": "2026-12-13", "pr_number": 57})
check(ce.leftover_reason(h, day, 56, ce.settled_featured(SB, day)) is None, "an edition still waiting must not cost its items their handovers")
os.remove(os.path.join(SB, "_state/pending-review.json"))
EOF

py "run_check --pre: fails on a fresh copy where nothing has run (it does not trust file dates)" <<'EOF'
code, out = script("run_check.py", "--pre")
check(code == 1, out)
for want in ("fetch did not run", "collect did not run", "index not rebuilt"):
    check(want in out, f"missing '{want}' in:\n{out}")
EOF

# ---------------------------------------------------------------- fetch_all ---
py "fetch_all --dry-run: lists the 14 calls and writes nothing" <<'EOF'
code, out = script("fetch_all.py", "--dry-run")
check(code == 0 and out.count("python3 scripts/fetch_transcripts.py") == 14, out)
check('"Brainfood" podcasts/transcripts 20240101 10' in out and '"AI & I" tech/transcripts 20260101 10' in out, out)
check(not os.path.exists(os.path.join(SB, "_state/fetch-summary.json")), "dry run wrote a summary")
EOF

py "fetch_all (fetcher stubbed): a failed show is tried once more, a full new listing is rerun at 15, and it ends with the two reading lists" <<'EOF'
import fetch_all as fa, fetch_transcripts as ft
calls = []
OLD = "library/podcasts/transcripts/House of Visionaries/2026-03-01-an-older-episode.md"
UNREAD = "library/podcasts/transcripts/The Debrief/2026-12-10-left-unread-by-an-earlier-run.md"
for rel, date in ((OLD, "2026-03-01"), (UNREAD, "2026-12-10")):
    write(rel, f"# A test episode\n\n- **Podcast:** x\n- **Date:** {date}\n- **Duration:** 30:00\n- **URL:** https://www.youtube.com/watch?v=ZZZZZZZZZZ{date[-1]}\n\n## Transcript\n\n**[0:00](https://www.youtube.com/watch?v=ZZZZZZZZZZ{date[-1]}&t=0s)** words words\n")
SAVED = {"10x Recruiting": ["library/podcasts/transcripts/10x Recruiting/2026-12-17-how-to-build-an-elite-recruiting-team-from-scratch.md"],
         "AI For Humans": ["library/tech/transcripts/AI For Humans/2026-12-18-openais-skydive-took-over-our-computers-then-it-started-tweeting.md"],
         "House of Visionaries": [OLD]}
def fake(url, name, dest, cutoff, limit, backfill=False):
    limit = int(limit); calls.append((name, limit))
    n = sum(1 for c in calls if c[0] == name)
    base = {"source": name, "url": url, "outcome": "ok", "listed": limit, "saved": [], "teasers": [], "skipped": limit,
            "duplicates": [], "old": 0, "upcoming": 0, "failed": [], "pending": [], "hit_limit": False, "scan_limit": limit, "clamped": False}
    if name == "Brainfood" and n == 1:
        raise ft.ListingError("feed returned HTTP 503")
    if name == "The Debrief":
        raise ft.ListingError("feed returned HTTP 404")
    if name == "House of Visionaries" and limit == 10:
        base.update(skipped=0, hit_limit=True)
    if name == "Offer Accepted":
        base.update(skipped=9, failed=[{"title": "An episode", "id": "XXXXXXXXXXX", "detail": "http_408", "permanent": False}])
    if name == "Lenny's Podcast":
        base.update(skipped=8, duplicates=[{"title": "Renamed", "id": "19qrLchbQEc", "why": "same video"}, {"title": "Renamed 2", "id": "Xa6rrKzNTIg", "why": "same video"}])
    if name in SAVED and n == 1:
        base.update(saved=SAVED[name], skipped=max(0, base["skipped"] - 1))
    return base
fa.ft.fetch_show = fake
sys.argv = ["fetch_all.py", "--pause", "0", "--sweep-wait", "0"]
try:
    fa.main()
except SystemExit as e:
    check(e.code in (0, None), f"exit {e.code}")
s = load("_state/fetch-summary.json")
by = {x["name"]: x for x in s["shows"]}
check(s["date"] == TODAY and len(by) == 13, (s["date"], len(by)))
check(by["Brainfood"]["status"] == "ok" and by["Brainfood"]["swept"], by["Brainfood"])
check(by["The Debrief"]["status"] == "listing failed" and by["The Debrief"]["swept"], by["The Debrief"])
check(sum(1 for c in calls if c[0] == "The Debrief") == 2, "a failed show is tried twice in all, no more")
check(("House of Visionaries", 15) in calls and by["House of Visionaries"]["reran_at_ceiling"], "no rerun at the ceiling")
check(by["Offer Accepted"]["failed"] == 1 and by["Offer Accepted"]["swept"], by["Offer Accepted"])
check(by["Lenny's Podcast"]["duplicates"] == 2 and by["Lenny's Podcast"]["saved"] == 0, by["Lenny's Podcast"])
check(by["10x Recruiting"]["saved"] == 1 and by["10x Recruiting"]["saved_files"] == SAVED["10x Recruiting"], by["10x Recruiting"])
check(set(by["PromptMates"]) >= {"saved", "skipped", "duplicates", "failed", "pending", "saved_files"}, "per-show fields")
check(s["read_now"] == [UNREAD] and s["read_now_left_by_earlier_runs"] == [UNREAD] and s["read_later"] == [OLD], (s["read_now"], s["read_later"]))
log = read("_state/RUN_LOG.tsv")
check("The Debrief" in log and "Offer Accepted" in log, "problems not logged")
# the unread episode would be read at step 2; here it is simply taken away again
os.remove(os.path.join(SB, UNREAD)); s["read_now"] = []; s["read_now_left_by_earlier_runs"] = []
save("_state/fetch-summary.json", s)
pin_events()
EOF

# ------------------------------------------------------------ index titles ---
py "index: no entry is titled <!--SUMMARY-->, and a summarised episode shows its real title" <<'EOF'
import build_index, io, contextlib
before = sum(open(os.path.join(REPO, f"library/{c}/INDEX.md"), encoding="utf-8").read().count("[<!--SUMMARY-->]") for c in ("podcasts", "tech"))
for c in ("podcasts", "tech", "reports", "news"):
    with contextlib.redirect_stdout(io.StringIO()):
        build_index.build(c, record=False)
    check("[<!--SUMMARY-->]" not in read(f"library/{c}/INDEX.md"), c + " still has summary-titled entries")
check("[How to Build an Elite Recruiting Team From Scratch](https://www.youtube.com/watch?v=P6meErjbk9A)" in read("library/podcasts/INDEX.md"), "real title missing")
print(f"NOTE: (the committed podcasts and tech indexes hold {before} such entries until they are next rebuilt)")
EOF

# -------------------------------------------------------- collect_evidence ---
py "collect_evidence: real handovers accepted and stamped, one carried over, new items counted from inside the files" <<'EOF'
os.remove(os.path.join(SB, "_state/evidence/items/podcast--carried.json"))
for p in glob.glob(os.path.join(SB, "tests/fixtures/handovers/*.json")):
    shutil.copy(p, os.path.join(SB, "_state/evidence/items"))
rep = glob.glob(os.path.join(SB, "_state/evidence/items/report--*.json"))[0]
h = json.load(open(rep)); h.update(collected="2026-12-13", in_window=True); json.dump(h, open(rep, "w"))    # read last week, not used
h2 = dict(h, id="REC/2026-12-07-report-on-jobs-december-2026.md", source_file="library/reports/transcripts/REC/2026-12-07-report-on-jobs-december-2026.md", date="2026-12-07")
save("_state/evidence/items/report--left-over-featured.json", h2)                                       # featured on 13 Dec
for src, what in (("newsletters", "ran: 4 issues saved; nothing from Gem Newsletter, Ashby Community"),
                  ("reports", "ran: 3 complete, 1 partial, 2 blocked; could not read Mercer"),
                  ("launch sweep", "ran: 15 vendors read; could not read Lever (401); material: Greenhouse, Juicebox"),
                  ("AI news", "ran: Colorado AI rules; general story: OpenAI Skydive")):
    check(script("log_decision.py", src, what)[0] == 0, src)
code, out = script("collect_evidence.py")
pin_events()
check(code == 0, out)
r = load("_state/run-report.json")
check(r["date"] == TODAY and len(r["handovers"]) == 4 and not r["refused_handovers"], out)
check(all(load(x["file"])["collected"] == TODAY for x in r["handovers"]), "not stamped")
carried = [x for x in r["handovers"] if x["carried"]]
check(len(carried) == 1 and carried[0]["kind"] == "report" and carried[0]["first_collected"] == "2026-12-13", carried)
c = load(carried[0]["file"])
check(c["carried"] is True and c["collected"] == TODAY and c["first_collected"] == "2026-12-13", "carried handover not restamped")
check([x["id"] for x in r["cleared_handovers"]] == ["REC/2026-12-07-report-on-jobs-december-2026.md"] and not os.path.exists(os.path.join(SB, "_state/evidence/items/report--left-over-featured.json")), r["cleared_handovers"])
n = r["collections"]
check(n["podcasts"]["10x Recruiting"] == 1 and n["tech"]["AI For Humans"] == 1 and n["tech"]["Lenny's Podcast"] == 0, n)
check(sum(n["newsletters"].values()) == 4 and sum(n["reports"].values()) == 3 and sum(n["news"].values()) == 3, n)
check(r["report_counts"] == {"complete": 3, "partial": 0, "blocked": 2}, r["report_counts"])
check("Gem Newsletter" in r["sources_with_nothing_new"] and all(r["gather_log"].values()), r["gather_log"])
check(r["index"]["podcasts"]["warnings"] == [] and len(r["unsummarised"]["archive"]) == 1 and not r["unsummarised"]["in_window"], r["unsummarised"])
EOF

py "collect_evidence: refuses bad handovers, naming the file and the field" <<'EOF'
base = glob.glob(os.path.join(SB, "_state/evidence/items/podcast--*.json"))[0]
good = json.load(open(base))
for k in ("collected", "first_collected", "carried"):
    good.pop(k, None)
def variant(name, change):
    h = copy.deepcopy(good); change(h)
    save("_state/evidence/items/podcast--zz-" + name + ".json", h)
os.rename(base, base + ".aside")                      # so each variant is the only handover for this item
variant("kind", lambda h: h.update(kind="webinar"))
code, out = script("collect_evidence.py", "--no-index")
check(code == 1 and "REFUSED _state/evidence/items/podcast--zz-kind.json" in out and "kind: must be one of" in out, out)
os.remove(os.path.join(SB, "_state/evidence/items/podcast--zz-kind.json"))
cases = {"date": (lambda h: h.update(date="17 Dec 2026"), "date: must be the item's date"),
         "window": (lambda h: h.update(in_window=False), "in_window: says false"),
         "noquote": (lambda h: h["points"][0].pop("quote"), "points[0].quote: every point needs"),
         "quote": (lambda h: h["points"][1].update(quote="We tripled our offer acceptance rate in a single quarter."), "points[1].quote: not found word for word"),
         "time": (lambda h: h.update(running_time="95 min"), "running_time: running time"),
         "start": (lambda h: h.update(where_to_start="13:37, the good bit"), "where_to_start: timecode 13:37"),
         "file": (lambda h: h.update(source_file="library/podcasts/transcripts/Nope/2026-12-01-x.md"), "source_file: library/podcasts/transcripts/Nope"),
         "id": (lambda h: h.update(id="https://www.youtube.com/watch?v=P6meErjbk9A"), "id: only a launch or news item")}
for name, (change, want) in cases.items():
    variant(name, change)
    code, out = script("collect_evidence.py", "--no-index")
    os.remove(os.path.join(SB, "_state/evidence/items/podcast--zz-" + name + ".json"))
    check(code == 1 and f"podcast--zz-{name}.json" in out and want in out, f"{name}: wanted '{want}'\n{out}")
write("_state/evidence/items/news--zz-broken.json", "{not json")
code, out = script("collect_evidence.py", "--no-index")
os.remove(os.path.join(SB, "_state/evidence/items/news--zz-broken.json"))
check(code == 1 and "not valid JSON" in out, out)
os.rename(base + ".aside", base)
EOF

py "collect_evidence: side files are merged without duplicating a path, and a second run changes nothing" <<'EOF'
tsv = os.path.join(SB, "library/podcasts/episode_summaries.tsv")
lines = open(tsv, encoding="utf-8").read().splitlines()
taken = [l for l in lines if l.startswith("10x Recruiting/2026-12-17")][0]
lines.remove(taken); open(tsv, "w", encoding="utf-8").write("\n".join(lines) + "\n")
changed = [l for l in lines if l.startswith("Recruiting Future/2026-12-16")][0].split("|||"); changed[1] = "CHANGED for the test"
write("_state/evidence/tsv/podcasts--reader-1.tsv", taken + "\n" + "|||".join(changed) + "\nNope/2026-01-01-missing.md|||x|||y|||z\nonly two|||fields\n")
code, out = script("collect_evidence.py")
check(code == 0 and "1 lines added, 1 updated" in out and "2 refused" in out, out)
after = open(tsv, encoding="utf-8").read().splitlines()
keys = [l.split("|||")[0] for l in after]
check(len(after) == len(lines) + 1 and len(set(keys)) == len(keys) and taken in after, "merge wrong")
check(any(l.startswith("Recruiting Future/2026-12-16") and "CHANGED for the test" in l for l in after), "line not updated")
h = hashlib.md5(open(tsv, "rb").read()).hexdigest()
code, out = script("collect_evidence.py")
check(code == 0 and "0 lines added, 0 updated, 2 already there" in out and h == hashlib.md5(open(tsv, "rb").read()).hexdigest(), out)
check(sum(1 for x in load("_state/run-report.json")["handovers"] if x["carried"]) == 1, "a second collect must keep the carried mark")
pin_events()
EOF

# -------------------------------------------------------------- quote_check ---
py "quote_check: the Version 14 fixture passes, 10 quotes and 34 figures found in their sources" <<'EOF'
code, out = script("quote_check.py", "tests/fixtures/edition-v14.json", "--out", os.path.join(WORK, "q.json"))
check(code == 0, out)
q = json.load(open(os.path.join(WORK, "q.json")))
check(q["reviewer"] == "scripts-quotes" and q["pass"] is True and q["findings"] == [], q)
check(q["stats"]["quotes"] == 10 and q["stats"]["figures"] == 34, q["stats"])
EOF

py "quote_check: a changed quote, figure, timecode and running time are each caught as M1" <<'EOF'
import quote_check as qc
base = load("tests/fixtures/edition-v14.json")
it = lambda e, s, i: e["sections"][s]["items"][i]
cases = [("quote", lambda e: it(e, 1, 1)["bullets"].__setitem__(0, it(e, 1, 1)["bullets"][0].replace("very rude of the evidence", "very rude of the data")), "quote not found"),
         ("count", lambda e: it(e, 2, 1)["bullets"].__setitem__(0, it(e, 2, 1)["bullets"][0].replace("704,000", "740,000")), "740,000"),
         ("percent", lambda e: it(e, 2, 0)["bullets"].__setitem__(1, it(e, 2, 0)["bullets"][1].replace("51%", "52%")), "52%"),
         ("money", lambda e: it(e, 1, 0)["bullets"].__setitem__(2, it(e, 1, 0)["bullets"][2].replace("$30,000", "$35,000")), "$35,000"),
         ("timecode", lambda e: it(e, 0, 0).__setitem__("meta", "36 min, interviews start at 11:47"), "timecode 11:47"),
         ("running time", lambda e: it(e, 0, 0).__setitem__("meta", "42 min, interviews start at 11:44"), "running time"),
         ("pick", lambda e: e["picks"][2].__setitem__("why", e["picks"][2]["why"].replace("absolute abject failure", "an absolute and abject failure")), "quote not found"),
         ("carried over", lambda e: it(e, 2, 1)["bullets"].__setitem__(0, it(e, 2, 1)["bullets"][0] + " Only 46% are confident."), "46%")]
for name, change, want in cases:
    e = copy.deepcopy(base); change(e)
    f, _ = qc.check_edition(e)
    check(len(f) == 1 and f[0]["code"] == "M1" and f[0]["severity"] == "must" and want in f[0]["problem"], f"{name}: {f}")
e = copy.deepcopy(base)
it(e, 1, 1)["bullets"][0] = it(e, 1, 1)["bullets"][0].replace('"which was very rude of the evidence"', "\u201cWhich was very rude of the evidence,\u201d")
it(e, 0, 5)["bullets"][2] = it(e, 0, 5)["bullets"][2].replace("product manager used to be a recruiter", "product manager ... be a recruiter")
check(qc.check_edition(e)[0] == [], "curly quotes, a capital, a comma inside or an ellipsis should not fail a real quote")
EOF

# --------------------------------------------------------------- page_check ---
py "page_check: on the fixture the only \"must\" is the pick that opens a sign-up page (E3)" <<'EOF'
out_file = os.path.join(WORK, "p.json")
code, out = script("page_check.py", "tests/fixtures/edition-v14.json", "--out", out_file)
p = json.load(open(out_file))
musts = [f for f in p["findings"] if f["severity"] == "must"]
check(code == 1 and len(musts) == 1 and musts[0]["code"] == "E3" and musts[0]["where"] == "picks[1]", out)
check({f["code"] for f in p["findings"]} <= {"E3", "E8", "R3", "M2"}, [f["code"] for f in p["findings"]])
check(all(set(f) >= {"id", "where", "line", "code", "severity", "problem", "evidence", "fix"} for f in p["findings"]), "finding format")
print("NOTE: (its advisories on the fixture: " + "; ".join(f"{f['code']} {f['problem'][:58]}" for f in p["findings"] if f["severity"] != "must") + ")")
EOF

py "page_check: labels, dashes, banned words, counts, sections, window, featured log, series order, Gmail and sign-up links" <<'EOF'
import page_check as pc
base = load("tests/fixtures/edition-v14.json")
base["picks"].pop(1)                                   # the known E3, so each case below is the only new fault
start, _ = pc.check_edition(base)
known = {(f["code"], f["where"], f["problem"]) for f in start}
check(not [f for f in start if f["severity"] == "must"], "the fixture without its sign-up pick should have no must")
it = lambda e, s, i: e["sections"][s]["items"][i]
def case(name, change, code, severity="must", public=None):
    e = copy.deepcopy(base); change(e)
    new = [f for f in pc.check_edition(e, public=public)[0] if (f["code"], f["where"], f["problem"]) not in known]
    check(any(f["code"] == code and f["severity"] == severity for f in new), f"{name}: wanted {code} {severity}, got {[(f['code'], f['severity'], f['problem'][:50]) for f in new]}")
case("label", lambda e: it(e, 0, 0)["bullets"].__setitem__(2, "Try this: " + it(e, 0, 0)["bullets"][2]), "E6")
case("label 2", lambda e: it(e, 0, 0)["bullets"].__setitem__(1, "Worth knowing: new recruiters did not go near a candidate."), "E6")
case("em dash", lambda e: it(e, 0, 1)["bullets"].__setitem__(0, it(e, 0, 1)["bullets"][0].replace("dabbling, says", "dabbling \u2014 says")), "E6")
case("banned word", lambda e: it(e, 0, 1)["bullets"].__setitem__(2, "Leveraging your data is what counts while you wait."), "E6")
case("banned tic", lambda e: it(e, 0, 1)["bullets"].__setitem__(2, "Pinpoint quietly rebuilt its matching."), "E6")
case("vendor adjective", lambda e: it(e, 2, 4)["bullets"].__setitem__(0, "Juicebox has a game changing pay filter."), "E6")
case("four bullets", lambda e: it(e, 0, 0)["bullets"].append("A fourth bullet here."), "M2")
case("no bullets", lambda e: it(e, 0, 0).__setitem__("bullets", []), "M2")
case("unknown kind", lambda e: it(e, 2, 0).__setitem__("kind", "webinar"), "M2")
case("label reworded", lambda e: e["sections"][2].__setitem__("label", "Recruiting reports, product updates and more"), "M2")
case("out of order", lambda e: e["sections"].reverse(), "M2")
case("four picks", lambda e: e["picks"].extend([{"label": "Read", "item": it(e, 1, 0)["id"], "why": "x"}, {"label": "Read", "item": it(e, 1, 2)["id"], "why": "y"}]), "M2")
case("pick off the page", lambda e: e["picks"][0].__setitem__("item", "Nope/2026-12-01-x.md"), "M2")
case("AI opener", lambda e: e["opening"]["ai_point"].__setitem__("text", "In AI news, OpenAI did a thing."), "M2")
case("outside the window", lambda e: it(e, 0, 5).__setitem__("date", "2026-10-20"), "M5")
case("after the run date", lambda e: it(e, 0, 0).__setitem__("date", "2026-12-21"), "M5")
case("already featured", lambda e: it(e, 2, 1).update(id="REC/2026-12-07-report-on-jobs-december-2026.md", date="2026-12-07"), "M5")
case("series going backwards", lambda e: it(e, 0, 1).update(id="Recruiting Future/2026-12-01-an-older-one.md", date="2026-12-01"), "M6")
case("sign-up pick", lambda e: e["picks"].append({"label": "Read", "item": it(e, 1, 1)["id"], "why": "x"}), "E3")
case("sign-up entry not disclosed", lambda e: it(e, 1, 1).__setitem__("meta", None), "E3")
case("Gmail url", lambda e: it(e, 1, 0).__setitem__("url", it(e, 1, 0)["private_url"]), "M4")
pub = os.path.join(WORK, "public.html")
open(pub, "w").write('<a href="https://mail.google.com/mail/u/0/#all/1a27">x</a>')
case("Gmail in the public copy", lambda e: None, "M4", public=pub)
case("version", lambda e: e.__setitem__("version", 16), "M2")
case("figure three times", lambda e: it(e, 2, 0)["bullets"].__setitem__(1, it(e, 2, 0)["bullets"][1] + " Only 18% are confident."), "E4", "should")
case("pronoun opener", lambda e: it(e, 0, 3)["bullets"].__setitem__(1, "He says turn candidates down live wherever you can."), "S2", "should")
case("the show opener", lambda e: it(e, 0, 3)["bullets"].__setitem__(1, "The show covers rejection calls."), "S2", "should")
case("full name in every bullet", lambda e: it(e, 0, 1).__setitem__("bullets", ["Tom Hacquoil says most teams dabble.", "Pinpoint's Tom Hacquoil sponsors it.", "Clean your data, says Tom Hacquoil."]), "S5", "should")
case("long bullet", lambda e: it(e, 0, 0)["bullets"].__setitem__(0, " ".join(["word"] * 70)), "E8", "should")
case("Jamie's line set", lambda e: e.__setitem__("jamie_says", "I loved this one."), "E7", "should")
case("launch title seen before", lambda e: it(e, 2, 3).update(id="https://example.com/people-workflows", url="https://example.com/people-workflows", title="People Workflows"), "M5", "should")
# what it must not do
e = copy.deepcopy(base)
it(e, 0, 0)["bullets"][0] = "Sheer hired graduates, trained them, paired them, tested them, and kept all five, which he did not expect, so he built an academy, and he explains it here."
it(e, 0, 1)["bullets"][2] = "Sarah Foster at Harness says \"we leverage data\" a lot."
it(e, 2, 3)["kind"] = "event"; it(e, 2, 4)["kind"] = "essay"      # the two older kinds build_page.py still prints
e["sections"][0]["items"].reverse()                               # oldest first
new = [f for f in pc.check_edition(e)[0] if (f["code"], f["where"], f["problem"]) not in known and f["severity"] == "must"]
check(not new, f"commas, order, names, quoted words and the event and essay kinds must not block: {[(f['code'], f['problem']) for f in new]}")
EOF

py "page_check --links (requests stubbed): 404 is a dead link, 403 is only 'could not verify', YouTube is never requested" <<'EOF'
import page_check as pc
calls = []
def fake(url, timeout=15):
    calls.append(url)
    return ("dead", "HTTP 404") if "juicebox" in url else ("unverified", "HTTP 403, likely a bot check or a login wall") if "ons.gov" in url else ("ok", "HTTP 200")
pc.check_link = fake; pc.time.sleep = lambda s: None
found, notes = pc.check_edition(load("tests/fixtures/edition-v14.json"), links=True)
m3 = sorted((f["severity"], f["problem"][:22]) for f in found if f["code"] == "M3")
check(m3 == [("must", "dead link (HTTP 404)"), ("should", "could not verify this ")], m3)
check(len(calls) == 9 and not any("youtu" in c for c in calls) and "7 YouTube links not requested" in notes[-1], (len(calls), notes))
EOF

py "page_check: the banned list is the BANNED-LIST block in docs/STYLE.md as written; the built-in copy is only a fallback" <<'EOF'
import page_check as pc
words, where = pc.load_banned()
check("BANNED-LIST block" in where, f"docs/STYLE.md should carry the block; read from: {where}")
for w in ("delve", "it's worth noting", "quietly", "a rare bit of", "game-changing", "powerful new"):
    check(w in words, f"'{w}' not read from the block: {words}")
check(not any("banned" in w or "*" in w or ":" in w for w in words), f"a label leaked into the list: {words}")
print(f"NOTE: ({len(words)} entries read from {where})")
keep = read("docs/STYLE.md")
write("docs/STYLE.md", "# STYLE\n\nNo list here.\n")
words, where = pc.load_banned()
write("docs/STYLE.md", keep)
check("built-in" in where and "delve" in words, (where, words))
EOF

# ------------------------------------------------- one whole run, in scripts ---
py "log_decision: a decision, a problem and a \"ran:\" row are filed correctly, and never twice" <<'EOF'
import digestlib as dl
n = lambda: len(read("_state/RUN_LOG.tsv").splitlines())
a = n()
check(script("log_decision.py", "Recruiting Future", "Featured Ep 847; left out the round up, which repeats episodes already featured.")[0] == 0, "decision")
check(script("log_decision.py", "--problem", "Lever", "Release notes returned 401, same as last week.")[0] == 0, "problem")
check(script("log_decision.py", "Lever", "Release notes returned 401, same as last week.", "--problem")[1].startswith("already logged"), "logged twice")
by = {r["source"]: r for r in dl.read_run_log(date=TODAY)}
check(n() == a + 2 and by["Recruiting Future"]["severity"] == "decision" and by["Lever"]["severity"] == "degraded" and by["Lever"]["resolved"] == "no", by)
check(by["newsletters"]["severity"] == "noted", by["newsletters"])
EOF

py "run_check --pre: names the missing edition; then holds a reviewer's \"must\" open until it is cut or cleared by a later round" <<'EOF'
code, out = script("run_check.py", "--pre")
check(code == 1 and "_state/edition.json is missing" in out and "collect did not run" not in out and "fetch did not run" not in out, out)
ed = load("tests/fixtures/edition-v14.json")
save("_state/edition.json", ed)
os.makedirs(os.path.join(SB, "_state/review"), exist_ok=True)
code, out = script("page_check.py", "_state/edition.json")
check(code == 1 and "E3" in out, out)
ed["picks"].pop(1)                                    # the editor drops the pick that opens a sign-up page
save("_state/edition.json", ed)
check(script("quote_check.py", "_state/edition.json")[0] == 0, "quote_check")
check(script("page_check.py", "_state/edition.json")[0] == 0, "page_check")
F = lambda i, code, sev: {"id": i, "where": "sections[0].items[0].bullets[1]", "line": "x", "code": code, "severity": sev, "problem": "p", "evidence": "e", "fix": "f"}
save("_state/review/fact-checker-r1.json", {"reviewer": "fact-checker", "round": 1, "pass": False, "findings": [F("FC1", "A2", "must"), F("FC2", "A9", "must")]})
save("_state/review/cold-reader-r1.json", {"reviewer": "cold-reader", "round": 1, "pass": True, "findings": [F("CR1", "R3", "should")], "choices": {"would_open": [], "would_skip": []}})
save("_state/review/standalone-reviewer-r1.json", {"reviewer": "standalone-reviewer", "round": 1, "pass": True, "findings": []})
code, out = script("run_check.py", "--pre")
check(code == 1 and "no findings file from the standards-reviewer" in out and "must still open" in out and "FC1" in out, out)
save("_state/review/standards-reviewer-r1.json", {"reviewer": "standards-reviewer", "round": 1, "pass": False, "findings": [F("ST1", "E1", "must")]})
save("_state/review/response-r1.json", {"round": 1, "responses": [{"id": "FC1", "action": "fixed", "new": "n", "why": "w"}, {"id": "FC2", "action": "cut", "new": "", "why": "w"},
                                                              {"id": "ST1", "action": "fixed", "new": "n", "why": "w"}, {"id": "CR1", "action": "declined", "new": "", "why": "w"}]})
code, out = script("run_check.py", "--pre")
check(code == 1 and "FC1" in out and "ST1" in out and "FC2" not in out, "a must answered 'fixed' stays open until the reviewer re-checks; one answered 'cut' is closed\n" + out)
save("_state/review/fact-checker-r2.json", {"reviewer": "fact-checker", "round": 2, "pass": True, "findings": []})
save("_state/review/standards-reviewer-r2.json", {"reviewer": "standards-reviewer", "round": 2, "pass": True, "findings": []})
check(script("quote_check.py", "_state/edition.json")[0] == 0 and script("page_check.py", "_state/edition.json")[0] == 0, "round 2 checks")
p = load("_state/review/scripts-page.json")
check(p["round"] == 2 and all(int(f["id"][1:]) > 100 for f in p["findings"]), "round 2 finding ids must not reuse round 1's")
code, out = script("run_check.py", "--pre")
check(code == 0 and "Run check: clean" in out and "four reviewers, 2 round(s)" in out and "1 carried over" in out, out)
EOF

py "run_check --pre: fails again if the edition changes after the checks ran" <<'EOF'
ed = load("_state/edition.json"); ed["sections"][0]["items"][0]["bullets"][0] += " "
save("_state/edition.json", ed)
code, out = script("run_check.py", "--pre")
check(code == 1 and out.count("check out of date") == 2, out)
check(script("quote_check.py", "_state/edition.json")[0] == 0 and script("page_check.py", "_state/edition.json")[0] == 0, "checks rerun")
code, out = script("run_check.py", "--pre")
check(code == 0, out)
EOF

py "run_check: clean only after build, record and archive reading; an item missing from the featured log fails it" <<'EOF'
code, out = script("run_check.py")
check(code == 1 and "not recorded" in out and "archive reading not finished" in out, out)
code, out = script("build_page.py", "_state/edition.json")
check(code == 0, out)
drv = "import sys; sys.path.insert(0, 'scripts'); import page_check as pc; pc.check_link = lambda u, timeout=15: ('ok', 'HTTP 200'); pc.time.sleep = lambda s: None; sys.argv = ['page_check.py', '_state/edition.json', '--public', '_state/public.html', '--links']; pc.main()"
code, out = sh(sys.executable, "-c", drv)
check(code == 0 and "links:" in out, out)
code, out = script("record_edition.py", "_state/edition.json", "--pr", "99", "--pr-url", "https://github.com/jamie-the-rec-lab/thereclab-site/pull/99",
                   "--site-commit", "0123456789abcdef0123456789abcdef01234567", "--preview-built", "yes")
check(code == 0, out)
# step 8: the archive reader writes the summary block of the older episode, then collect runs again
old = "library/podcasts/transcripts/House of Visionaries/2026-03-01-an-older-episode.md"
write(old, "<!--SUMMARY-->\n## Actionable summary\nA block.\n<!--/SUMMARY-->\n\n" + read(old))
write("_state/evidence/tsv/podcasts--archive.tsv", "House of Visionaries/2026-03-01-an-older-episode.md|||An older episode.|||Bond Global|||ta leadership\n")
code, out = script("collect_evidence.py")
check(code == 0, out)
check(len(load("_state/run-report.json")["handovers"]) == 4, "this week's handovers must survive the collect that follows recording")
pin_events()
code, out = script("run_check.py")
check(code == 0 and "Version 14 recorded: 16 items logged as featured" in out, out)
log = os.path.join(SB, "digest/featured-log.tsv"); keep = open(log, encoding="utf-8").read()
open(log, "w", encoding="utf-8").write("\n".join(keep.splitlines()[:-1]) + "\n")
code, out = script("run_check.py")
open(log, "w", encoding="utf-8").write(keep)
check(code == 1 and "items not logged as featured" in out, out)
EOF

# ------------------------------------------------------------ health_report ---
py "health_report: one message under 3,000 characters with the links, the edition, the review and the library" <<'EOF'
before = hashlib.md5(open(os.path.join(SB, "_state/RUN_LOG.tsv"), "rb").read()).hexdigest()
code, out = script("health_report.py", "--no-git")
check(code == 0 and len(out) < 3000, f"{len(out)} characters\n{out}")
for want in ("**Status:** Needs attention", "Version 14 (21st December 2026)", "/pull/99", "**Preview:** https://",
             "16 items: 6 podcasts, 3 newsletters, 5 reports and launches, 2 AI and tech",
             "Listen: How to Build an Elite Recruiting Team From Scratch", "Try: AI In TA Without The Noise",
             "2 rounds", "Fact-checker 2 findings (2 must, none left open)", "fixed 2, cut 1, declined 1",
             "10x Recruiting 1", "3 complete, 0 partial, 2 blocked", "waiting to be fetched by hand",
             "The Debrief: could not be fetched (listing failed)", "Offer Accepted: 1 episode had no transcript",
             "Lever: Release notes returned 401", "Decisions made (1)", "Skipped as duplicates:** 2 episodes",
             "Carried over:** 1 item", "Gem Newsletter (nothing ever received)", "Last email:"):
    check(want in out, f"missing: {want}\n{out}")
check("Lenny's Podcast 2" not in out and "+2" not in out, "duplicates must not be counted as new")
code, mail = script("health_report.py", "--no-git", "--format", "email")
check(mail.startswith("To: jamie@thereclab.ai\nSubject: Digest report, Version 14, NEEDS ATTENTION\n") and "**" not in mail, mail[:300])
check(before == hashlib.md5(open(os.path.join(SB, "_state/RUN_LOG.tsv"), "rb").read()).hexdigest(), "running the report twice changed the run log")
print(f"NOTE: ({len(out)} characters; the message as it would go to Slack:)")
print("\n".join("NOTE:     | " + l for l in out.rstrip().split("\n")))
EOF

py "health_report: a blocked problem can no longer hide behind \"Healthy\"" <<'EOF'
keep = {f: read(f) for f in ("_state/RUN_LOG.tsv", "_state/fetch-summary.json")}
fs = load("_state/fetch-summary.json")
for s in fs["shows"]:
    s.update(status="ok", failed=0, failed_detail=[], more_beyond_feed=False)
save("_state/fetch-summary.json", fs)
write("_state/RUN_LOG.tsv", "".join(l for l in keep["_state/RUN_LOG.tsv"].splitlines(True) if "\tdegraded\t" not in l))
code, out = script("health_report.py", "--no-git")
check("**Status:** Healthy" in out, "with every problem removed the sample run should read Healthy\n" + out)
script("log_decision.py", "--blocked", "newsletters", "no newsletters were read this week")
code, out = script("health_report.py", "--no-git")
check("**Status:** Needs attention" in out and "newsletters: no newsletters were read this week" in out, out)
for f, text in keep.items():
    write(f, text)
EOF

py "health_report: says plainly when a step did not run and when nothing was proposed, and fits one message with 41 decisions" <<'EOF'
keep = {f: read(f) for f in ("_state/RUN_LOG.tsv", "_state/fetch-summary.json", "_state/run-report.json", "_state/publish-report.json", "_state/run.json")}
os.remove(os.path.join(SB, "_state/fetch-summary.json"))
r = load("_state/run-report.json"); r["gather_log"]["newsletters"] = None; save("_state/run-report.json", r)
pub = load("_state/publish-report.json"); pub.update(proposed=False, blocked_by="page_check.py could not be cleared: a dead link in the lead item.", pr_url=None)
save("_state/publish-report.json", pub)
for i in range(40):
    script("log_decision.py", "selection %d" % i, "Left out item %d because it repeats a study already led on in an earlier edition, and said so here at some length." % i)
code, out = script("health_report.py", "--no-git")
check(len(out) < 3000, f"{len(out)} characters")
for want in ("**Status:** Stopped", "NOTHING PROPOSED. page_check.py could not be cleared", "The fetch did not run",
             "Newsletters did not run or did not finish", "Decisions made (41)", "more in the run log"):
    check(want in out, f"missing: {want}\n{out}")
os.remove(os.path.join(SB, "_state/publish-report.json")); os.remove(os.path.join(SB, "_state/run.json"))
code, out = script("health_report.py", "--no-git")
check("Preflight did not open today's run" in out and "NOTHING PROPOSED" in out and "**Status:** Stopped" in out, out)
for f, text in keep.items():
    write(f, text)
EOF

py "health_report: last week's edition still waiting is said first, with its links" <<'EOF'
keep = read("_state/publish-report.json")
save("_state/publish-report.json", {"date": TODAY, "version": 13, "edition_date": "14th December 2026", "proposed": False,
     "awaiting_previous": {"version": 13, "edition_date": "14th December 2026", "pr_url": "https://github.com/jamie-the-rec-lab/thereclab-site/pull/57", "review_url": "https://example.vercel.app/digest"}})
code, out = script("health_report.py", "--no-git")
write("_state/publish-report.json", keep)
check("none built this week. Version 13 (14th December 2026) is still waiting for your review" in out and "/pull/57" in out and "NOTHING PROPOSED" not in out, out)
EOF

# --------------------------------------------------------- check_summaries ---
py "check_summaries: old faults are on the baseline, a named file is always checked, an invented figure is caught" <<'EOF'
os.remove(os.path.join(SB, "library/podcasts/transcripts/House of Visionaries/2026-03-01-an-older-episode.md"))   # the stand-in from the run above
code, out = script("check_summaries.py")
check(code == 0 and "Summary check: clean." in out and "on the baseline" in out, out)
f = "library/podcasts/transcripts/10x Recruiting/2026-12-17-how-to-build-an-elite-recruiting-team-from-scratch.md"
check(script("check_summaries.py", f)[0] == 0, "a good block should pass")
keep = read(f)
write(f, keep.replace("**Big idea:**", "**Big idea:** Offer acceptance rose 437% in a year.", 1))
code, out = script("check_summaries.py", f)
write(f, keep)
check(code == 1 and "figure not in the transcript: 437" in out, out)
EOF

echo
echo "$pass passed, $fail failed."
[ "$fail" -eq 0 ]
