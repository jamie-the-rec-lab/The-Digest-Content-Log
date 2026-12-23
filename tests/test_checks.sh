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
# Covers: the config reader and the date rule; duplicate detection against the library's real
# files (the Lenny's Podcast and How I AI retitles and the Recruiting Future
# EP 844 double upload from _state/RUN_LOG.tsv); the fetcher and fetch_all with
# the network stubbed; index titles; preflight and the handovers it carries
# over; collect_evidence; quote_check and page_check on
# tests/fixtures/edition-v14.json; log_decision; run_check before and after
# recording; health_report from that sample state; check_summaries; then
# judge_lines (old line against new line after a fix round) and calls_check
# (Jamie's calls as a test set, and the guides' examples against them), each
# in its own folder under the temporary one. docs/calls.json keeps growing, so
# the tests that need a fixed set of calls use tests/fixtures/calls-first-ten.json,
# and only two checks read the live file: its examples in the guides, and that
# prepare writes one pair for each of its judged calls.
#
# The tests marked "(review)" replay the reproductions in the three review
# files of 22 December 2026, as the reviewers wrote them.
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
rows = [l for l in open(log, encoding="utf-8") if l.startswith("#") or l[:10] < "2026-12-20"]
open(log, "w", encoding="utf-8").write("".join(rows))
open(os.path.join(SB, "digest", "version.txt"), "w").write("13\n")
gone = glob.glob(os.path.join(SB, "digest", "builds", "*.html"))
for p in glob.glob(os.path.join(SB, "digest", "published", "**", "*-v*.*"), recursive=True):
    if os.path.basename(p)[:10] > "2026-12-14":      # Version 14 and anything later, wherever it was filed
        gone.append(p)
for p in gone:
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

py "config reader (review M-f): a comment after a name with an apostrophe is not part of the name" <<'EOF'
import digestlib as dl
d = dl.parse_yaml("shows:\n  - name: Lenny's Podcast   # note\n    url: https://x.example/a#b\n  - name: 'A # B'  # c\n", "t.yaml")
check(d == {"shows": [{"name": "Lenny's Podcast", "url": "https://x.example/a#b"}, {"name": "A # B"}]}, d)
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

py "duplicates: Recruiting Future EP 844 second upload: only one title is numbered, so the transcript decides; then the skip list" <<'EOF'
import fetch_transcripts as ft
d = os.path.join(SB, "library/podcasts/transcripts/Recruiting Future")
ep = {"id": "sFua-mYgnFo", "title": "EP 844 What AI Is Really Doing In Recruiting", "date": "2026-12-04"}
held = ft.held_episodes(d, d + "-none")
v, h = ft.find_held(ep, held, {})
check(v == "check-recording" and h["id"] == "BsCE77MujvA", (v, h and h["id"]))
body = open(h["path"], encoding="utf-8").read().split("## Transcript", 1)[1]
paras = [(0, t) for t in re.sub(r"\*\*\[[\d:]+\]\([^)]*\)\*\*", "\n", body).split("\n") if t.strip()]
check(ft.same_recording(paras, h.get("duration"), h), "the same words and length must be recognised as the same recording")
check(not ft.same_recording([(0, "a different talk entirely about something else " * 400)], h.get("duration"), h), "different words are a different recording")
check(not ft.same_recording(paras, (h.get("duration") or 1800) + 600, h) or not h.get("duration"), "ten minutes longer is a different recording")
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

py "fetcher (network stubbed): held episodes cost no request; a second upload is compared once, skipped and recorded; descriptions keep their chapters" <<'EOF'
import fetch_transcripts as ft
ft.PAUSE = 0
def held_transcript(rel):
    """The transcript of a file already in the library, as TranscriptAPI would return it."""
    text = read(rel)
    paras = [t.strip() for t in re.sub(r"\*\*\[[\d:]+\]\([^)]*\)\*\*", "\n", text.split("## Transcript", 1)[1]).split("\n") if t.strip()]
    secs = 0
    for part in re.search(r"^- \*\*Duration:\*\*\s*([\d:]+)", text, re.M).group(1).split(":"):
        secs = secs * 60 + int(part)
    return [{"text": t, "start": i * 30} for i, t in enumerate(paras)], secs, "en"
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
def transcript(vid, attempts=2):
    calls.append(vid)
    if vid == "FAILFAIL006":
        raise ft.TranscriptError("http_408: Request failed, please retry", 408, "")
    if vid == "DUPDUPDUP03":          # the same recording as the held Ep 847, uploaded again under a bare title
        return held_transcript("library/podcasts/transcripts/Recruiting Future/2026-12-16-ep-847-ai-in-ta-without-the-noise.md")
    n = 60 if vid == "TRAILER0005" else 900
    return [{"text": "word " * 8 + ".", "start": i * 4} for i in range(n)], n * 4, "en"
ft.list_episodes_with_retry = lambda url, limit=10, attempts=2: feed[:limit]
ft.get_transcript = transcript
res = ft.fetch_show("https://www.youtube.com/user/mattalder1/videos", "Recruiting Future", "podcasts/transcripts", "20240101", "10")
check(sorted(calls) == sorted(["NEWNEWNEW01", "DUPDUPDUP03", "PREVIEW0004", "TRAILER0005", "FAILFAIL006"]), f"transcripts requested for {calls}")
check(len(res["saved"]) == 2 and len(res["teasers"]) == 1 and len(res["duplicates"]) == 3 and len(res["failed"]) == 1, res)
check(res["failed"][0]["retry"] is True, "a timeout is worth the one more try the sweep gives it")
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
def transcript(vid, attempts=2):
    if vid.endswith("3"):
        raise ft.TranscriptError("http_500: boom", 500, "")
    return [{"text": "word " * 8 + ".", "start": i * 4} for i in range(900)], 3600, "en"
ft.list_episodes_with_retry = lambda url, limit=10, attempts=2: feed[:limit]
ft.get_transcript = transcript
res = ft.fetch_show("https://www.youtube.com/user/x/videos", "Test Show", "podcasts/transcripts", None, "10")
shutil.rmtree(os.path.join(SB, "library/podcasts/transcripts/Test Show")); write("_state/run-events.jsonl", "")
check(len(res["saved"]) == 9 and len(res["failed"]) == 1 and res["hit_limit"] is True, res)
EOF

py "fetcher (review S4, decision 11): EP 7 and EP 8 of one title are different episodes; a clip never costs the full episode" <<'EOF'
import fetch_transcripts as ft
ft.PAUSE = 0
show = "Test Show S4"; d = os.path.join(SB, "library/podcasts/transcripts", show)
E = lambda i, t, day: {"id": i, "title": t, "date": day, "published": day + "T09:00:00+00:00", "channel": show, "description": ""}
def run(feed, sizes=None):
    calls = []
    def transcript(vid, attempts=2):
        calls.append(vid)
        n = (sizes or {}).get(vid, 900)
        return [{"text": (vid[:5] + " word ") * 4 + ".", "start": i * 4} for i in range(n)], n * 4, "en"
    ft.list_episodes_with_retry = lambda url, limit=10, attempts=2: feed[:limit]
    ft.get_transcript = transcript
    return ft.fetch_show("https://www.youtube.com/user/x/videos", show, "podcasts/transcripts", None, "10"), calls
skip_before = dict(ft.read_skip_ids())
seven = E("EPSEVEN0007", "EP 7 Live Questions and Answers", "2026-12-10")
res, calls = run([seven])
check(len(res["saved"]) == 1, res)
res, calls = run([E("EPEIGHT0008", "EP 8 Live Questions and Answers", "2026-12-13"), seven])
check(calls == ["EPEIGHT0008"] and len(res["saved"]) == 1 and not res["duplicates"], f"EP 8 must be fetched and saved: {calls} {res}")
check(sorted(os.listdir(d)) == ["2026-12-10-ep-7-live-questions-and-answers.md", "2026-12-13-ep-8-live-questions-and-answers.md"], os.listdir(d))
check(ft.read_skip_ids() == skip_before, "nothing may go on the skip list for a different episode number")
v, h = ft.find_held(E("EPSEVENB007", "Episode 7: Live Questions and Answers", "2026-12-11"), ft.held_episodes(d, d + "-none"), {})
check(v == "same-recording" and h["id"] == "EPSEVEN0007", f"the same number and title a day apart is still a second upload, got {v}")
# a highlight clip of 700+ words saved first, then the full episode under "Ep 41: <same title>"
res, calls = run([E("CLIPCLIP041", "How We Hire Engineers", "2026-12-14")], {"CLIPCLIP041": 120})
check(len(res["saved"]) == 1, res)
res, calls = run([E("FULLFULL041", "Ep 41: How We Hire Engineers", "2026-12-15")], {"FULLFULL041": 1500})
check(calls == ["FULLFULL041"] and len(res["saved"]) == 1 and not res["duplicates"] and "FULLFULL041" not in ft.read_skip_ids(),
      f"the full episode must be saved beside its clip: {res}")
shutil.rmtree(d); write("_state/run-events.jsonl", "")
write("_state/RUN_LOG.tsv", "".join(l for l in open(os.path.join(REPO, "_state/RUN_LOG.tsv")) if l.startswith("#")))
EOF

py "fetcher (review S5, S6): a held file is never overwritten by a different video, and a reused title is fetched and recorded" <<'EOF'
import fetch_transcripts as ft
ft.PAUSE = 0
show = "Test Show S5"; rel_dir = "library/podcasts/transcripts/" + show; d = os.path.join(SB, rel_dir)
E = lambda i, t, day: {"id": i, "title": t, "date": day, "published": day + "T09:00:00+00:00", "channel": show, "description": ""}
def run(feed):
    calls = []
    def transcript(vid, attempts=2):
        calls.append(vid)
        return [{"text": (vid[:5] + " word ") * 4 + ".", "start": i * 4} for i in range(900)], 3600, "en"
    ft.list_episodes_with_retry = lambda url, limit=10, attempts=2: feed[:limit]
    ft.get_transcript = transcript
    return ft.fetch_show("https://www.youtube.com/user/x/videos", show, "podcasts/transcripts", None, "10"), calls
# S5: held 2026-09-01-ask-me-anything.md, no &t= links, with a summary block; the same title, a new id, on 18 Dec
old = rel_dir + "/2026-09-01-ask-me-anything.md"
for variant, header_url in (("the held file names its video", "- **URL:** https://www.youtube.com/watch?v=OLDOLDOLD01\n"), ("the held file names no video", "")):
    text = ("<!--SUMMARY-->\n## Actionable summary\nThe September session.\n<!--/SUMMARY-->\n\n# Ask Me Anything\n\n"
            "- **Podcast:** " + show + "\n- **Date:** 2026-09-01\n- **Duration:** 45:00\n" + header_url +
            "\n## Transcript\n\n" + "the september words " * 400 + "\n")
    write(old, text)
    res, calls = run([E("NEWNEWAMA02", "Ask Me Anything", "2026-12-18")])
    check(read(old) == text, f"{variant}: the September file was rewritten")
    new = rel_dir + "/2026-12-18-ask-me-anything.md"
    check(calls == ["NEWNEWAMA02"] and res["saved"] == [new] and "NEWNEWAMA02" in read(new) and "September session" not in read(new),
          f"{variant}: the December episode must be its own file with no borrowed summary: {res}")
    os.remove(os.path.join(SB, new))
os.remove(os.path.join(SB, old))
# S6: hold "Office Hours" (5 Oct); the feed gives "Office Hours", a new id, on 18 Dec
write("_state/run-events.jsonl", "")
res, _ = run([E("OFFICEHRS01", "Office Hours", "2026-10-05")])
res, calls = run([E("OFFICEHRS02", "Office Hours", "2026-12-18"), E("OFFICEHRS01", "Office Hours", "2026-10-05")])
check(calls == ["OFFICEHRS02"] and res["saved"] == [rel_dir + "/2026-12-18-office-hours.md"], f"a reused title must be fetched: {res}")
ev = [json.loads(l) for l in read("_state/run-events.jsonl").splitlines()]
check(any(e["kind"] == "title_reused" and e["id"] == "OFFICEHRS02" and e["earlier_id"] == "OFFICEHRS01" for e in ev), "the reuse is not in the run record")
# the same title two days later under a new id is a second upload: skipped, but recorded where it can be seen
res, calls = run([E("OFFICEHRS03", "Office Hours", "2026-12-20")])
check(calls == [] and len(res["duplicates"]) == 1 and "OFFICEHRS03" in ft.read_skip_ids() and "OFFICEHRS03" in read("_state/RUN_LOG.tsv"), res)
# two long titles that share their first 80 characters, on one day: the second is saved under a name ending in its id
long_ = "A Very Long Episode Title About Hiring Engineers In A Market That Will Not Sit Still For Anyone, "
res, _ = run([E("LONGLONG001", long_ + "Part One", "2026-12-19")])
first = res["saved"][0]; kept = read(first)
res, _ = run([E("LONGLONG002", long_ + "Part Two", "2026-12-19"), E("LONGLONG001", long_ + "Part One", "2026-12-19")])
check(len(res["saved"]) == 1 and res["saved"][0].endswith("-LONGLONG002.md") and read(first) == kept, f"name clash: {res}")
ev = [json.loads(l) for l in read("_state/run-events.jsonl").splitlines()]
check(any(e["kind"] == "name_clash" and e["id"] == "LONGLONG002" and e["held_id"] == "LONGLONG001" for e in ev), "the name clash is not in the run record")
shutil.rmtree(d); write("_state/run-events.jsonl", "")
shutil.copy(os.path.join(REPO, "_state/skip-ids.txt"), os.path.join(SB, "_state/skip-ids.txt"))
write("_state/RUN_LOG.tsv", "".join(l for l in open(os.path.join(REPO, "_state/RUN_LOG.tsv")) if l.startswith("#")))
EOF

py "fetcher (review S8): nothing is asked for more than twice, a rate limit is asked once, and a video gone for good is never asked again" <<'EOF'
import io, urllib.error
import fetch_all as fa, fetch_transcripts as ft
ft.PAUSE = 0; ft.RETRY_WAIT = 0; ft.time.sleep = lambda s: None; fa.time.sleep = lambda s: None
show = {"name": "Test Show S8", "collection": "podcasts", "destination": "podcasts/transcripts", "cutoff": None,
        "urls": ["https://www.youtube.com/user/x/videos"]}
feed = [{"id": "RATELIMIT01", "title": "A new episode", "date": "2026-12-18", "published": "2026-12-18T09:00:00+00:00", "channel": "t", "description": ""}]
hits = {"transcript": 0, "feed": 0}
def api(status, body):
    def get(url, timeout=60):
        hits["transcript"] += 1
        raise urllib.error.HTTPError(url, status, "x", {}, io.BytesIO(body.encode()))
    return get
def whole_run(listing_error=None):
    """One address through fetch_all: the first pass, then the sweep if it was parked."""
    hits.update(transcript=0, feed=0)
    def listing(url, limit=10):
        hits["feed"] += 1
        if listing_error:
            raise ft.ListingError(listing_error)
        return feed[:limit]
    ft.list_episodes = listing
    entry, parked = fa.fetch_show(show, 0)
    for url in parked:
        res, problem = fa.one_pass(show, url, ft.SCAN_LIMIT)
        fa.absorb(entry, url, res, problem, first=False)
    return entry, parked
ft._get = api(429, '{"detail": "rate limit exceeded"}')
entry, parked = whole_run()
check(hits["transcript"] == 1 and not parked and entry["failed"] == 1, f"a 429 must be asked once and not parked: {hits} {parked}")
ft._get = api(503, '{"detail": "try later"}')
entry, parked = whole_run()
check(hits["transcript"] == 2 and len(parked) == 1, f"a server error gets exactly one more try, in the sweep: {hits}")
ft._get = api(503, '{"detail": "try later"}')
hits["transcript"] = 0
try:
    ft.get_transcript("RATELIMIT01")
except ft.TranscriptError:
    pass
check(hits["transcript"] == 2, f"run on its own, the fetcher tries twice and no more: {hits}")
entry, parked = whole_run("feed returned HTTP 503")
check(hits["feed"] == 2 and entry["status"] == "listing failed", f"a feed that errors is listed twice in all: {hits} {entry['status']}")
entry, parked = whole_run("feed returned HTTP 404")
check(hits["feed"] == 1 and not parked and entry["status"] == "listing refused", f"a 404 feed is not tried again: {hits} {entry['status']}")
skip_before = dict(ft.read_skip_ids())
ft._get = api(404, '{"detail": "Video unavailable", "code": "video_unavailable"}')
entry, parked = whole_run()
gone = "RATELIMIT01" in ft.read_skip_ids()
entry2, _ = whole_run()
check(gone and hits["transcript"] == 0 and not parked, f"a video that is gone goes on the skip list and costs no request next time: {hits} {entry}")
shutil.copy(os.path.join(REPO, "_state/skip-ids.txt"), os.path.join(SB, "_state/skip-ids.txt"))
write("_state/run-events.jsonl", "")
write("_state/RUN_LOG.tsv", "".join(l for l in open(os.path.join(REPO, "_state/RUN_LOG.tsv")) if l.startswith("#")))
d = os.path.join(SB, "library/podcasts/transcripts/Test Show S8")
if os.path.isdir(d):
    shutil.rmtree(d)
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

py "preflight (offline): opens the run; clears handovers whose item was featured, left the window or is older than the newest one featured from its source, keeps the rest" <<'EOF'
h = json.load(open(os.path.join(SB, "tests/fixtures/handovers", [f for f in os.listdir(os.path.join(SB, "tests/fixtures/handovers")) if f.startswith("podcast--")][0])))
def left(name, **change):
    x = dict(h, collected="2026-12-13"); x.update(change)
    save("_state/evidence/items/" + name, x)
left("podcast--carried.json")                                                             # in the window, never featured
left("podcast--featured.json", id="Recruiting Future/2026-12-09-ep-845-is-ai-driving-bad-hiring-decisions.md", date="2026-12-09")
left("podcast--too-old.json", id="10x Recruiting/2026-09-30-an-episode-nobody-featured.md", date="2026-09-30")
left("launch--featured-url.json", kind="launch", id="https://www.ashbyhq.com/product-updates/people-workflows/", date="2026-12-08")
left("podcast--older.json", id="Recruiting Future/2026-12-07-an-episode-the-show-has-moved-past.md", date="2026-12-07")   # EP 845, of 9 December, was featured on the 13th
# (review, code S10) a side file an earlier run never merged: its line must reach the index before the file is cleared
tsv = "library/podcasts/episode_summaries.tsv"
lines = read(tsv).splitlines()
taken = [l for l in lines if l.startswith("10x Recruiting/2026-12-17")][0]
write(tsv, "\n".join(l for l in lines if l != taken) + "\n")
write("_state/evidence/tsv/podcasts--old.tsv", "x|||y|||z|||t\n" + taken + "\n")
write("_state/run-events.jsonl", '{"at": "2026-12-13T10:00:00", "kind": "fetch"}\n')
code, out = script("preflight.py", "--offline")
check(code == 0 and "GO." in out, out)
check(taken in read(tsv).splitlines() and "merged 1 index line" in out, "the unmerged side-file line was thrown away\n" + out)
left_now = sorted(os.path.basename(p) for p in glob.glob(os.path.join(SB, "_state/evidence/items/*.json")))
check(left_now == ["podcast--carried.json"], f"left after opening: {left_now}\n{out}")
check("(already featured: featured on 2026-12-13)" in out and "(outside the window: dated 2026-09-30, before the 8 week window opened on 2026-10-25)" in out
      and "(older than the newest item featured from Recruiting Future: dated 2026-12-07;" in out and "1 handover(s) from earlier weeks are kept" in out, out)
recorded = {os.path.basename(c["file"]): c["why"] for c in load("_state/run.json")["handovers_cleared"]}
check(recorded == {"podcast--featured.json": "already featured", "launch--featured-url.json": "already featured", "podcast--too-old.json": "outside the window",
                   "podcast--older.json": "older than the newest item featured from Recruiting Future"}, f"the run record must say what was cleared and why, for the collect to report: {recorded}")
check(load("_state/run.json")["run_date"] == TODAY and not glob.glob(os.path.join(SB, "_state/evidence/tsv/*")) and read("_state/run-events.jsonl").count("2026-12-13") == 0, "run not opened cleanly")
save("_state/evidence/items/podcast--this-week.json", {"id": "y"})
code, out = script("preflight.py", "--offline")
check(code == 0 and os.path.exists(os.path.join(SB, "_state/evidence/items/podcast--this-week.json")), "a second call the same day cleared this week's work")
os.remove(os.path.join(SB, "_state/evidence/items/podcast--this-week.json"))
pin_events()
EOF

py "preflight (review, code S7 and walkthrough S10): rows a reconcile or an edit took out are not a wiped log; older rows missing still stop the run" <<'EOF'
import preflight as pf, digestlib as dl
committed = open(os.path.join(REPO, "digest/featured-log.tsv"), encoding="utf-8").read()
rows = dl.read_featured_log(REPO)
newest = max(r["date"] for r in rows)
stop, note = pf.featured_log_shortfall(rows, committed)
check(stop is None and note is None, (stop, note))
after_reconcile = [r for r in rows if r["date"] != newest]            # exit 11: the newest edition's rows are removed
stop, note = pf.featured_log_shortfall(after_reconcile, committed)
check(stop is None and note and "not yet saved" in note, f"a legitimate reconcile was taken for a wiped log: {stop}")
cut = after_reconcile[:-30]                                            # rows of older editions gone as well
stop, note = pf.featured_log_shortfall(cut, committed)
check(stop and "wiped or cut" in stop, "a cut log must stop the run")
# rows a script recorded taking out (record_edition.py --edit --removed, a roll back) are allowed whatever their date
old_row = rows[5]
write("_state/run-events.jsonl.test", json.dumps({"kind": "record", "outcome": "edited", "removed_rows": ["\t".join((old_row["date"], old_row["source"], old_row["item_id"], old_row["title"]))]}) + "\n")
os.makedirs(os.path.join(WORK, "pf/_state"), exist_ok=True)
shutil.move(os.path.join(SB, "_state/run-events.jsonl.test"), os.path.join(WORK, "pf/_state/run-events.jsonl"))
removed = pf.removed_by_scripts(os.path.join(WORK, "pf"))
check(removed == {(old_row["date"], old_row["item_id"])}, removed)
stop, note = pf.featured_log_shortfall([r for r in rows if r is not old_row], committed, removed)
check(stop is None, f"a row the record script says it removed must not stop the run: {stop}")
stop, note = pf.featured_log_shortfall([r for r in rows if r is not old_row], committed)
check(stop and "wiped or cut" in stop, "without that record, an older row missing is a stop")
# the site clone PUBLISH.md pushes from: said at step 0, not found out at step 6
warns = []
pf.check_site_clone(os.path.join(WORK, "pf"), {"repo": "jamie-the-rec-lab/thereclab-site"}, warns)
check(len(warns) == 1 and "thereclab-site" in warns[0], warns)
EOF

py "preflight (review of 23 December): opening a run clears the last edition's working files, so last week's review files can never close a new \"must\"; --check clears nothing; today's recorded edition is kept and the run still opens" <<'EOF'
import run_check
root = os.path.join(WORK, "pf-open")
for d in ("config", "docs", "scripts", ".claude"):
    shutil.copytree(os.path.join(SB, d), os.path.join(root, d))
os.makedirs(os.path.join(root, "digest"))
for f in ("template.html", "template.backup.html", "version.txt", "featured-log.tsv"):
    shutil.copy(os.path.join(SB, "digest", f), os.path.join(root, "digest", f))
pf = lambda *args: script("preflight.py", "--offline", "--root", root, *args)
there = lambda rel: os.path.exists(os.path.join(root, rel))
def put(rel, data):
    os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
    with open(os.path.join(root, rel), "w", encoding="utf-8") as f:
        f.write(data if isinstance(data, str) else json.dumps(data))
WORKING = ("_state/edition.json", "_state/edit-notes.md", "_state/page.txt", "_state/public.html")
STALE = ("_state/review/fact-checker-r2.json", "_state/review/standards-reviewer-r2.json", "_state/review/cold-reader-r2.json", "_state/review/response-r1.json")
def last_week():
    """What main carries on a Sunday morning: Version 13's working files, and its pull request not yet settled."""
    put("_state/run.json", {"run_date": "2026-12-13", "opened_at": "2026-12-13T14:20:00"})
    put("_state/pending-review.json", {"version": 13, "run_date": "2026-12-13", "pr_number": 57})
    put("_state/edition.json", {"version": 13, "run_date": "2026-12-13", "sections": []})
    for rel in WORKING[1:]:
        put(rel, "last week's")
    for rel in STALE[:3]:
        put(rel, {"reviewer": os.path.basename(rel)[:-8], "round": 2, "pass": True, "findings": []})
    put(STALE[3], {"round": 1, "responses": []})
def this_week():
    """Round 1 of the new edition: the fact-checker raises a must and the editor answers 'fixed'. Nobody has checked it again."""
    put("_state/review/fact-checker-r1.json", {"reviewer": "fact-checker", "round": 1, "pass": False, "findings": [
        {"id": "FC1", "where": "sections[0].items[0].bullets[0]", "line": "x", "code": "A2", "severity": "must", "problem": "p", "evidence": "e", "fix": "f"}]})
    put("_state/review/response-r1.json", {"round": 1, "responses": [{"id": "FC1", "action": "fixed", "new": "n", "why": "w"}]})
    return run_check.review_state(root)["reviewers"]["fact-checker"]["open_must"]
last_week()
check(this_week() == [], "the fault as the reviewer reproduced it: last week's fact-checker-r2.json closes this week's FC1")
last_week()
code, out = pf("--check")
check(code == 0 and "GO." in out and all(there(f) for f in WORKING + STALE) and json.load(open(os.path.join(root, "_state/run.json")))["run_date"] == "2026-12-13"
      and "working files" not in out, "--check must clear nothing and open nothing\n" + out)
code, out = pf()
check(code == 0 and "GO." in out and json.load(open(os.path.join(root, "_state/run.json")))["run_date"] == TODAY, out)
check(not [f for f in WORKING + STALE if there(f)] and os.listdir(os.path.join(root, "_state/review")) == [], f"left after opening the run: {[f for f in WORKING + STALE if there(f)]}\n{out}")
lines = [l for l in out.splitlines() if "working files" in l]
check(len(lines) == 1 and lines[0].strip() == "cleared the last edition's working files: _state/review/, _state/edition.json, _state/edit-notes.md, _state/page.txt, _state/public.html. _state/review/ is ready",
      f"it says what it cleared, in one line: {lines}")
check(this_week() == ["FC1"], "with last week's files gone, this week's must is open until the fact-checker reads the fix")
# a second call the same day leaves this week's work alone
put("_state/edition.json", {"version": 14, "run_date": TODAY, "sections": []})
code, out = pf()
check(code == 0 and there("_state/edition.json") and there("_state/review/fact-checker-r1.json") and "working files" not in out,
      "a second call the same day must leave this week's edition and review files alone\n" + out)
# --new-edition still works at step 3, finds nothing left to do, and on its own still clears
os.remove(os.path.join(root, "_state/edition.json")); shutil.rmtree(os.path.join(root, "_state/review")); os.makedirs(os.path.join(root, "_state/review"))
code, out = pf("--new-edition")
check(code == 0 and "Cleared for a new edition: nothing was there. _state/review/ is ready." in out, out)
last_week()
code, out = pf("--new-edition")
check(code == 0 and not [f for f in WORKING + STALE if there(f)] and "Cleared for a new edition: _state/review/, _state/edition.json" in out, "--new-edition on its own still clears\n" + out)
# today's edition is recorded: its working files are kept, as --new-edition keeps them, and the run opens all the same
last_week()
put("_state/edition.json", {"version": 14, "run_date": TODAY, "sections": []})
put("_state/pending-review.json", {"version": 14, "run_date": TODAY, "pr_number": 58})
code, out = pf("--new-edition")
check(code == 1 and "Not cleared: Version 14 was recorded today" in out and all(there(f) for f in WORKING + STALE), out)
code, out = pf()
lines = [l for l in out.splitlines() if "working files" in l]
check(code == 0 and "GO." in out and all(there(f) for f in WORKING + STALE) and json.load(open(os.path.join(root, "_state/run.json")))["run_date"] == TODAY, "the refusal must not stop the run opening\n" + out)
check(len(lines) == 1 and "kept the edition's working files" in lines[0] and "Version 14 was recorded today" in lines[0], f"it says what it kept: {lines}")
EOF

py "dates (review, walkthrough minor 16): a run that crosses midnight keeps its date; preflight itself always takes the clock's" <<'EOF'
import datetime, digestlib as dl
os.environ.pop("DIGEST_TODAY", None)
now = datetime.datetime.now()
root = os.path.join(WORK, "midnight"); os.makedirs(root + "/_state", exist_ok=True)
y = (now.date() - datetime.timedelta(days=1)).isoformat()
def opened(hours_ago, run_date=y):
    json.dump({"run_date": run_date, "opened_at": (now - datetime.timedelta(hours=hours_ago)).isoformat(timespec="seconds")},
              open(root + "/_state/run.json", "w"))
keep_root, keep_run = dl.ROOT, dl.RUN_FILE
dl.ROOT, dl.RUN_FILE = root, root + "/_state/run.json"
try:
    opened(3)                                                # opened yesterday evening, three hours ago
    check(dl.today().isoformat() == y, f"a run opened yesterday evening should keep its date, got {dl.today()}")
    check(dl.today(follow_run=False) == now.date(), "preflight must take the clock's date")
    check(dl.today("2026-12-27").isoformat() == "2026-12-27", "--date wins")
    opened(40)                                               # last week's run file, in effect
    check(dl.today() == now.date(), "a run opened long ago must not hold the date back")
finally:
    dl.ROOT, dl.RUN_FILE = keep_root, keep_run
EOF

py "carry-over: the items of an edition still waiting for review keep their handovers until it is settled" <<'EOF'
import collect_evidence as ce, digestlib as dl
day = dl.parse_date(TODAY)
h = {"id": "Recruiting Future/2026-12-09-ep-845-is-ai-driving-bad-hiring-decisions.md", "date": "2026-12-09", "collected": "2026-12-13"}
older = {"id": "Recruiting Future/2026-12-07-an-episode-the-show-has-moved-past.md", "date": "2026-12-07", "collected": "2026-12-13"}
check(ce.leftover_reason(h, day, 56, ce.settled_featured(SB, day)) == ("already featured", "featured on 2026-12-13"), "settled edition")
why = ce.leftover_reason(older, day, 56, ce.settled_featured(SB, day))
check(why and why[0] == "older than the newest item featured from Recruiting Future" and "2026-12-09" in why[1] and "featured on 2026-12-13" in why[1], why)
save("_state/pending-review.json", {"version": 13, "run_date": "2026-12-13", "pr_number": 57})
check(ce.leftover_reason(h, day, 56, ce.settled_featured(SB, day)) is None, "an edition still waiting must not cost its items their handovers")
check(ce.leftover_reason(older, day, 56, ce.settled_featured(SB, day)) is None, "nor the older items of its sources: if it is closed unmerged they can run again")
os.remove(os.path.join(SB, "_state/pending-review.json"))
# one rule in one place: the page check blocks exactly what the collect clears (M5 for the first two, M6 for the third)
import page_check
ed = load("tests/fixtures/edition-v14.json")
entry = ed["sections"][0]["items"][0]
def page_says(**change):
    e = copy.deepcopy(ed); e["sections"][0]["items"][0].update(change)
    return sorted({f["code"] for f in page_check.check_edition(e, SB)[0] if f["where"].startswith("sections[0].items[0].") and f["severity"] == "must" and f["code"] in ("M5", "M6")})
for change, code, why in ((dict(id=h["id"], date=h["date"]), "M5", "already featured"), (dict(date="2026-09-30"), "M5", "outside the window"),
                          (dict(id=older["id"], date=older["date"]), "M6", "older than the newest item featured from Recruiting Future")):
    got = ce.leftover_reason(dict({"id": entry["id"], "date": entry["date"], "url": entry["url"]}, **change), day, 56, ce.settled_featured(SB, day))
    check(code in page_says(**change) and got and got[0] == why, f"{why}: the page check says {page_says(**change)}, the collect says {got}")
check(page_says() == [] and ce.leftover_reason({"id": entry["id"], "date": entry["date"], "url": entry["url"]}, day, 56, ce.settled_featured(SB, day)) is None, "an item that can run passes both")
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

py "fetch_all (fetcher stubbed): a failure worth it is tried once more and a refusal is not; a full new listing is rerun at 15; it ends with the reading lists" <<'EOF'
import fetch_all as fa, fetch_transcripts as ft, digestlib as dl
calls = []
OLD = "library/podcasts/transcripts/House of Visionaries/2026-03-01-an-older-episode.md"
UNREAD = "library/podcasts/transcripts/The Debrief/2026-12-10-left-unread-by-an-earlier-run.md"
for rel, date in ((OLD, "2026-03-01"), (UNREAD, "2026-12-10")):
    write(rel, f"# A test episode\n\n- **Podcast:** x\n- **Date:** {date}\n- **Duration:** 30:00\n- **URL:** https://www.youtube.com/watch?v=ZZZZZZZZZZ{date[-1]}\n\n## Transcript\n\n**[0:00](https://www.youtube.com/watch?v=ZZZZZZZZZZ{date[-1]}&t=0s)** words words\n")
SAVED = {"10x Recruiting": ["library/podcasts/transcripts/10x Recruiting/2026-12-17-how-to-build-an-elite-recruiting-team-from-scratch.md"],
         "AI For Humans": ["library/tech/transcripts/AI For Humans/2026-12-18-openais-skydive-took-over-our-computers-then-it-started-tweeting.md"],
         "House of Visionaries": [OLD]}
def fake(url, name, dest, cutoff, limit, backfill=False, attempts=2):
    check(attempts == 1, "fetch_all must ask the fetcher for one try each: its sweep is the second")
    limit = int(limit); calls.append((name, limit))
    n = sum(1 for c in calls if c[0] == name)
    base = {"source": name, "url": url, "outcome": "ok", "listed": limit, "saved": [], "teasers": [], "skipped": limit,
            "duplicates": [], "old": 0, "upcoming": 0, "failed": [], "pending": [], "hit_limit": False, "scan_limit": limit, "clamped": False}
    if name == "Brainfood" and n == 1:
        raise ft.ListingError("feed returned HTTP 503")
    if name == "The Debrief":
        raise ft.ListingError("feed returned HTTP 404")
    if name == "Recruiting Roadshow":
        raise ft.ListingError("feed returned HTTP 503")
    if name == "House of Visionaries" and limit == 10:
        base.update(skipped=0, hit_limit=True)
    if name == "Offer Accepted":
        base.update(skipped=9, failed=[{"title": "An episode", "id": "XXXXXXXXXXX", "detail": "http_408", "permanent": False, "retry": True}])
    if name == "Building the Talent Machine":
        base.update(skipped=9, failed=[{"title": "Rate limited", "id": "YYYYYYYYYYY", "detail": "http_429: slow down", "permanent": False, "retry": False}])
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
check(by["Recruiting Roadshow"]["status"] == "listing failed" and by["Recruiting Roadshow"]["swept"], by["Recruiting Roadshow"])
check(sum(1 for c in calls if c[0] == "Recruiting Roadshow") == 2, "a failed show is tried twice in all, no more")
check(by["The Debrief"]["status"] == "listing refused" and not by["The Debrief"]["swept"]
      and sum(1 for c in calls if c[0] == "The Debrief") == 1, "a feed that answers 404 will not change by waiting: asked once")
check(by["Building the Talent Machine"]["failed"] == 1 and not by["Building the Talent Machine"]["swept"]
      and sum(1 for c in calls if c[0] == "Building the Talent Machine") == 1, "a rate limit is not parked for the sweep")
check(("House of Visionaries", 15) in calls and by["House of Visionaries"]["reran_at_ceiling"], "no rerun at the ceiling")
check(by["Offer Accepted"]["failed"] == 1 and by["Offer Accepted"]["swept"], by["Offer Accepted"])
check(by["Lenny's Podcast"]["duplicates"] == 2 and by["Lenny's Podcast"]["saved"] == 0, by["Lenny's Podcast"])
check(by["10x Recruiting"]["saved"] == 1 and by["10x Recruiting"]["saved_files"] == SAVED["10x Recruiting"], by["10x Recruiting"])
check(set(by["PromptMates"]) >= {"saved", "skipped", "duplicates", "failed", "pending", "saved_files"}, "per-show fields")
# the reading lists (review, walkthrough B1): read_now is today's saves in the window plus anything in the window
# that could still be featured and that nobody has written a handover for, with a summary block or without
new_today, carried = SAVED["AI For Humans"][0], SAVED["10x Recruiting"][0]
check(UNREAD in s["read_now"] and UNREAD in s["read_now_left_by_earlier_runs"] and new_today in s["read_now"]
      and new_today not in s["read_now_left_by_earlier_runs"] and s["read_later"] == [OLD], (s["read_now"], s["read_later"]))
check(carried not in s["read_now"], "an item whose handover was carried over must not be read again")
featured = {r["item_id"] for r in dl.read_featured_log()}
check(not [p for p in s["read_now"] if p.split("/transcripts/")[1] in featured], "a featured item is on the reading list")
check(all("2026-10-25" <= os.path.basename(p)[:10] <= TODAY for p in s["read_now"] + s["hand_to_gatherers"]), "outside the window")
check(s["hand_to_gatherers"] and all(p.startswith(("library/newsletters/", "library/reports/")) for p in s["hand_to_gatherers"])
      and all(p.startswith(("library/podcasts/", "library/tech/", "library/adhoc/")) for p in s["read_now"]), "wrong helper for a collection")
save("_state/evidence/rejected/podcast--was-rejected.json", {"id": "The Debrief/" + os.path.basename(UNREAD), "source_file": UNREAD, "rejected": {"on": "2026-12-13", "errors": ["x"]}})
again = fa.reading_lists(s["shows"], dl.parse_date(TODAY))
check(UNREAD not in again[0] and len(again) == 4, "a file whose handover was rejected is not handed out again and again")
shutil.rmtree(os.path.join(SB, "_state/evidence/rejected"))
log = read("_state/RUN_LOG.tsv")
check("The Debrief" in log and "Offer Accepted" in log and "Recruiting Roadshow" in log, "problems not logged")
# the other unread episodes would be read at step 2; here they are simply taken off the list again
os.remove(os.path.join(SB, UNREAD)); s["read_now"] = [new_today]; s["read_now_left_by_earlier_runs"] = []; s["hand_to_gatherers"] = []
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
cleared = {os.path.basename(x["file"]): x["why"] for x in r["handovers_cleared"]}
check(cleared.get("report--left-over-featured.json") == "already featured" and r["handovers_cleared"][-1]["id"] == "REC/2026-12-07-report-on-jobs-december-2026.md"
      and not os.path.exists(os.path.join(SB, "_state/evidence/items/report--left-over-featured.json")), r["handovers_cleared"])
check(len(cleared) == 5 and cleared.get("podcast--older.json") == "older than the newest item featured from Recruiting Future" and cleared.get("podcast--too-old.json") == "outside the window",
      f"the run report lists what preflight cleared when it opened the run as well as what this collect cleared: {cleared}")
check(r["cleared_handovers"] == r["handovers_cleared"], "the older key holds the same list")
check(sorted(x["kind"] for x in r["handovers_new"]) == ["newsletter", "podcast", "tech"] and all(set(x) == {"file", "id", "kind", "source", "title", "date"} for x in r["handovers_new"]), r["handovers_new"])
check([x["kind"] for x in r["handovers_carried"]] == ["report"] and set(r["handovers_carried"][0]) == {"file", "id", "kind", "source", "title", "date", "send_to_a_friend", "why", "dropped_before"}
      and r["handovers_carried"][0]["why"] == c["why"] and r["handovers_carried"][0]["send_to_a_friend"] == c["send_to_a_friend"], r["handovers_carried"])
check(r["handovers_carried"][0]["dropped_before"] is None and r["handovers_dropped_from"] is None and not glob.glob(os.path.join(SB, "digest/published/*.json")),
      "Version 13 and earlier have no data file, so there is no drop reason to give")
check(r["handovers_set_aside"] == [] and "New handovers: 3," in out and "Carried handovers: 1," in out and "Cleared handovers: 5," in out, out)
n = r["collections"]
check(n["podcasts"]["10x Recruiting"] == 1 and n["tech"]["AI For Humans"] == 1 and n["tech"]["Lenny's Podcast"] == 0, n)
check(sum(n["newsletters"].values()) == 4 and sum(n["reports"].values()) == 3 and sum(n["news"].values()) == 3, n)
check(r["report_counts"] == {"complete": 3, "partial": 0, "blocked": 2}, r["report_counts"])
check("Gem Newsletter" in r["sources_with_nothing_new"] and all(r["gather_log"].values()), r["gather_log"])
check(r["index"]["podcasts"]["warnings"] == [] and len(r["unsummarised"]["archive"]) == 1 and not r["unsummarised"]["in_window"], r["unsummarised"])
EOF

py "collect_evidence (decision 1): a bad handover is rejected with the file and the field named, moved aside, and the run goes on" <<'EOF'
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
moved = "_state/evidence/rejected/podcast--zz-kind.json"
check(code == 0 and "REJECTED _state/evidence/items/podcast--zz-kind.json" in out and "kind: must be one of" in out, out)
check(not os.path.exists(os.path.join(SB, "_state/evidence/items/podcast--zz-kind.json")) and load(moved)["rejected"]["on"] == TODAY
      and any(e["field"] == "kind" for e in load(moved)["rejected"]["errors"]), "the rejected handover was not moved aside with its reason")
r = load("_state/run-report.json")
check(len(r["refused_handovers"]) == 1 and r["refused_handovers"][0]["moved_to"] == moved and len(r["handovers"]) == 3, r["refused_handovers"])
check("podcast--zz-kind.json" in read("_state/RUN_LOG.tsv"), "the rejection is not in the run log")
code, out = script("collect_evidence.py", "--no-index")
check(code == 0 and "podcast--zz-kind.json" in out and len(load("_state/run-report.json")["refused_handovers"]) == 1,
      "a second collect the same day must still report the rejection it made earlier\n" + out)
shutil.rmtree(os.path.join(SB, "_state/evidence/rejected"))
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
    check(code == 0 and f"podcast--zz-{name}.json" in out and want in out and "REJECTED" in out, f"{name}: wanted '{want}'\n{out}")
    check(os.path.exists(os.path.join(SB, f"_state/evidence/rejected/podcast--zz-{name}.json")), name + " not moved aside")
    shutil.rmtree(os.path.join(SB, "_state/evidence/rejected"))
write("_state/evidence/items/news--zz-broken.json", "{not json")
code, out = script("collect_evidence.py", "--no-index")
check(code == 0 and "not valid JSON" in out and os.path.exists(os.path.join(SB, "_state/evidence/rejected/news--zz-broken.json"))
      and "not valid JSON" in read("_state/evidence/rejected/news--zz-broken.json.reason.txt"), out)
shutil.rmtree(os.path.join(SB, "_state/evidence/rejected"))
os.rename(base + ".aside", base)
write("_state/RUN_LOG.tsv", "".join(l for l in read("_state/RUN_LOG.tsv").splitlines(True) if "podcast--zz-" not in l and "news--zz-" not in l))
code, out = script("collect_evidence.py", "--no-index")
check(code == 0 and not load("_state/run-report.json")["refused_handovers"] and len(load("_state/run-report.json")["handovers"]) == 4, out)
EOF

py "collect_evidence (review, code B2b): a broken handover is rejected once and never comes back, whatever the week" <<'EOF'
# the reviewer's reproduction: {"id":"x/y.md", broken in _state/evidence/items/podcast--broken.json, then
# preflight and collect for 2026-12-27, 2027-01-03 and 2027-03-07
keep = {f: read(f) for f in ("_state/run.json", "_state/run-report.json", "_state/RUN_LOG.tsv", "_state/run-events.jsonl", "_state/fetch-summary.json")}
items = os.path.join(SB, "_state/evidence/items"); shutil.copytree(items, os.path.join(WORK, "items-kept"))
write("_state/evidence/items/podcast--broken.json", '{"id":"x/y.md", broken')
seen = []
for day in ("2026-12-27", "2027-01-03", "2027-03-07"):
    code, out = script("preflight.py", "--offline", "--date", day)
    check(code == 0, out)
    code, out = script("collect_evidence.py", "--date", day, "--no-index")
    seen.append("podcast--broken.json" in out and "REJECTED" in out)
    check(not os.path.exists(os.path.join(items, "podcast--broken.json")), "the broken file is still among the handovers on " + day)
    check(code in (0, 1) and "Traceback" not in out, out)
check(seen == [True, False, False], f"rejected on: {seen} (wanted the first week only)")
check(not glob.glob(os.path.join(SB, "_state/evidence/rejected/*")), "preflight should clear an old rejected file once it can no longer matter")
shutil.rmtree(items); shutil.copytree(os.path.join(WORK, "items-kept"), items)
for f, text in keep.items():
    write(f, text)
EOF

py "collect_evidence (review, consistency 1): an episode whose reader wrote could_not_read counts as read and is carried, not asked for again" <<'EOF'
import collect_evidence as ce, digestlib as dl
ep = "library/podcasts/transcripts/The Debrief/2026-12-12-garbled-captions.md"
write(ep, "# Garbled\n\n- **Podcast:** The Debrief\n- **Date:** 2026-12-12\n- **Duration:** 30:00\n- **URL:** https://www.youtube.com/watch?v=GARBLED0001\n- **Fetched:** 2026-12-20\n\n## Transcript\n\n**[0:00](https://www.youtube.com/watch?v=GARBLED0001&t=0s)** zxq zxq zxq\n")
fs = load("_state/fetch-summary.json"); keep = copy.deepcopy(fs); fs["read_now"].append(ep); save("_state/fetch-summary.json", fs)
code, out = script("collect_evidence.py", "--no-index")
check(code == 0 and "NO SUMMARY " + ep in out and 'log_decision.py --problem "2026-12-12-garbled-captions.md"' in out, out)
save("_state/evidence/items/podcast--the-debrief--2026-12-12-garbled-captions.json",
     {"id": "The Debrief/2026-12-12-garbled-captions.md", "kind": "podcast", "source": "The Debrief", "title": "Garbled", "date": "2026-12-12",
      "source_file": ep, "in_window": True, "could_not_read": "garbled captions"})
code, out = script("collect_evidence.py", "--no-index")
r = load("_state/run-report.json")
check(code == 0 and "NO SUMMARY" not in out and "NO HANDOVER" not in out and not r["unsummarised"]["in_window"] and not r["no_handover"], out)
check(any(h.get("could_not_read") for h in r["handovers"]), "the run report should say which item could not be read")
os.remove(os.path.join(SB, ep)); os.remove(os.path.join(SB, "_state/evidence/items/podcast--the-debrief--2026-12-12-garbled-captions.json"))
save("_state/fetch-summary.json", keep)
code, out = script("collect_evidence.py", "--no-index")
check(code == 0 and len(load("_state/run-report.json")["handovers"]) == 4, out)
EOF

py "collect_evidence (review of 23 December): the editor is told which handovers are new and which are carried, with last time's drop reason; one that can never run is cleared with the reason, and nothing eligible is ever removed" <<'EOF'
keep = {f: read(f) for f in ("_state/run-report.json", "_state/RUN_LOG.tsv", "digest/featured-log.tsv")}
items = os.path.join(SB, "_state/evidence/items"); shutil.copytree(items, os.path.join(WORK, "items-lists"))
before = sorted(os.listdir(items))
collect = lambda: script("collect_evidence.py", "--no-index")
names = lambda rows: sorted(os.path.basename(x["file"]) for x in rows)
report = glob.glob(os.path.join(items, "report--*.json"))[0]             # the Indeed report, read on 13 December and not used
podcast = glob.glob(os.path.join(items, "podcast--*.json"))[0]           # 10x Recruiting, 17 December, written this run
carried, fresh = json.load(open(report)), json.load(open(podcast))
check(carried["carried"] is True and fresh["carried"] is False, "the sandbox is not as this test expects")
# carried from last week, and older than EP 845 (9 December), which a settled edition featured on the 13th: it can never run
save("_state/evidence/items/podcast--zz-older.json", dict(carried, kind="podcast", source="Recruiting Future", title="An Episode The Show Has Moved Past",
     id="Recruiting Future/2026-12-07-an-episode-the-show-has-moved-past.md", date="2026-12-07", collected="2026-12-13", first_collected="2026-12-13"))
# what the editor said when it left the report out of the last edition, and a data file recorded in this run, which is not "last time"
save("digest/published/2026-12-14-v13.json", {"version": 13, "run_date": "2026-12-13", "sections": [], "dropped": [
    {"id": carried["id"], "title": carried["title"], "why": "Held over: two  UK labour market reports already ran this week."},
    {"id": "Some Show/2026-12-01-not-a-handover.md", "title": "x", "why": "y"}]})
save("digest/published/2026-12-21-v14.json", {"version": 14, "run_date": TODAY, "sections": [], "dropped": [{"id": carried["id"], "title": carried["title"], "why": "This week's reason."}]})
code, out = collect()
r = load("_state/run-report.json")
check(code == 0 and not r["refused_handovers"], out)
gone = [x for x in r["handovers_cleared"] if os.path.basename(x["file"]) == "podcast--zz-older.json"]
check(len(gone) == 1 and gone[0]["why"] == "older than the newest item featured from Recruiting Future" and "2026-12-09" in gone[0]["detail"] and "featured on 2026-12-13" in gone[0]["detail"]
      and gone[0]["id"] == "Recruiting Future/2026-12-07-an-episode-the-show-has-moved-past.md" and not os.path.exists(os.path.join(items, "podcast--zz-older.json")), r["handovers_cleared"])
check(all(set(x) == {"file", "id", "kind", "source", "title", "date", "why", "detail"} for x in r["handovers_cleared"]) and r["cleared_handovers"] == r["handovers_cleared"], r["handovers_cleared"])
check(names(r["handovers_carried"]) == [os.path.basename(report)] and r["handovers_carried"][0]["dropped_before"] == "Held over: two UK labour market reports already ran this week."
      and r["handovers_dropped_from"] == "digest/published/2026-12-14-v13.json", f"the carried handover comes with what the editor said last time: {r['handovers_carried']} from {r['handovers_dropped_from']}")
check(os.path.basename(podcast) in names(r["handovers_new"]) and len(r["handovers_new"]) == 3 and not [x for x in r["handovers_new"] if x["file"] in {y["file"] for y in r["handovers_carried"]}], r["handovers_new"])
check(sorted(os.listdir(items)) == before and len(r["handovers"]) == 4 and names(r["handovers_new"] + r["handovers_carried"]) == before, f"nothing eligible may be removed: {sorted(os.listdir(items))}")
for line in ("New handovers: 3, written this run (handovers_new in the run report).", "Carried handovers: 1, from earlier weeks and still able to run (handovers_carried); the editor left 1 of them out last time.",
             "Cleared handovers: 6, deleted because the item can never run (handovers_cleared): 3 already featured, 2 older than the newest item featured from the same source, 1 outside the window."):
    check(line in out, f"missing '{line}' in:\n{out}")
check(len([l for l in out.splitlines() if re.match(r"\s+(New|Carried|Cleared) handovers: \d+,", l)]) == 3, "one line for each of the three counts\n" + out)
# a second collect the same day finds the file already gone, and must still report the clearing
code, out = collect()
r2 = load("_state/run-report.json")
check(code == 0 and r2["handovers_cleared"] == r["handovers_cleared"] and r2["handovers_carried"] == r["handovers_carried"] and r2["handovers_new"] == r["handovers_new"], "a second collect must not forget what the first cleared\n" + out)
# with no data file from before this run, as for Version 13 and earlier, there is no reason to give
os.remove(os.path.join(SB, "digest/published/2026-12-14-v13.json"))
code, out = collect()
r = load("_state/run-report.json")
check(r["handovers_carried"][0]["dropped_before"] is None and r["handovers_dropped_from"] is None and "left 1 of them out" not in out, f"an edition recorded in this run is not last time's: {r['handovers_carried']}")
os.remove(os.path.join(SB, "digest/published/2026-12-21-v14.json"))
r = (collect(), load("_state/run-report.json"))[1]
check(r["handovers_carried"][0]["dropped_before"] is None and r["handovers_dropped_from"] is None, r["handovers_carried"])
# a handover written in this run for an item that can never run is not deleted today (its episode would go back to a reader) and is not given to the editor
write("digest/featured-log.tsv", keep["digest/featured-log.tsv"].rstrip("\n") + "\n2026-12-13\t10x Recruiting\t10x Recruiting/2026-12-18-a-newer-episode.md\tA Newer Episode\n")
code, out = collect()
r = load("_state/run-report.json")
aside = {os.path.basename(x["file"]): x["why"] for x in r["handovers_set_aside"]}
check(code == 0 and aside == {os.path.basename(podcast): "older than the newest item featured from 10x Recruiting"} and os.path.exists(podcast)
      and os.path.basename(podcast) not in names(r["handovers_new"]) and len(r["handovers_new"]) == 2 and len(r["handovers"]) == 4 and "Set aside: 1 kept on file but not for the editor" in out, out)
# an edition still waiting for review costs nothing its handover: the rows of the 13th are not settled
write("digest/featured-log.tsv", keep["digest/featured-log.tsv"])
save("_state/evidence/items/podcast--zz-older.json", dict(carried, kind="podcast", source="Recruiting Future", title="An Episode The Show Has Moved Past",
     id="Recruiting Future/2026-12-07-an-episode-the-show-has-moved-past.md", date="2026-12-07", collected="2026-12-13", first_collected="2026-12-13"))
save("_state/pending-review.json", {"version": 13, "run_date": "2026-12-13", "pr_number": 57})
code, out = collect()
os.remove(os.path.join(SB, "_state/pending-review.json"))
r = load("_state/run-report.json")
check(not [x for x in r["handovers_cleared"] if os.path.basename(x["file"]) == "podcast--zz-older.json"] and os.path.exists(os.path.join(SB, "_state/evidence/rejected/podcast--zz-older.json")),
      "while Version 13 waits, the older items of its sources are not cleared (this one is then checked like any other, and rejected for its made-up source file)\n" + out)
shutil.rmtree(os.path.join(SB, "_state/evidence/rejected"))
shutil.rmtree(items); shutil.copytree(os.path.join(WORK, "items-lists"), items)
for f, text in keep.items():
    write(f, text)
code, out = collect()
check(code == 0 and len(load("_state/run-report.json")["handovers"]) == 4 and not load("_state/run-report.json")["refused_handovers"], out)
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

py "quote_check (review, M-a and M-b): a swapped currency is a must; '90s is not a quotation; a wrong type is a finding, not a crash" <<'EOF'
import quote_check as qc
src = qc.Source("x", "The grant is \u00a350,000 a year, and we raised $3m. In the '90s the recruiters' jobs changed.")
fig = lambda text: qc.extract_figures(text, "bullet")[0]
ok, sev, problem = qc.check_figure(fig("The grant is $50,000 a year."), src)
check(not ok and sev == "must" and "currency" in problem and "pounds" in problem, (ok, sev, problem))
check(qc.check_figure(fig("The grant is \u00a350,000 a year."), src)[0], "the same currency must pass")
check(qc.check_figure(fig("They raised $3 million."), src)[0] and not qc.check_figure(fig("They raised \u20ac3 million."), src)[0], "scaled amounts")
plain = qc.Source("y", "It costs fifty thousand a year, about 30k more than before.")
check(qc.check_figure(fig("It costs $50,000 a year."), plain)[0], "a spoken amount with no currency named cannot contradict the page")
check(qc.extract_quotes("In the '90s the recruiters' jobs changed") == ([], False), qc.extract_quotes("In the '90s the recruiters' jobs changed"))
check(qc.extract_quotes("He said 'hire slowly' and \u00abfire fast\u00bb.")[0] == ["fire fast", "hire slowly"], "single quotes and guillemets")
base = load("tests/fixtures/edition-v14.json")
for name, change in (("id is a list", lambda e: e["sections"][0]["items"][0].__setitem__("id", ["a"])),
                     ("pick.item is an object", lambda e: e["picks"][0].__setitem__("item", {})),
                     ("source_file is a list", lambda e: e["sections"][0]["items"][0].__setitem__("source_file", ["x"]))):
    e = copy.deepcopy(base); change(e); save("_state/tmp/wrong-type.json", e)
    out_file = os.path.join(WORK, "wrong-q.json")
    code, out = script("quote_check.py", "_state/tmp/wrong-type.json", "--out", out_file)
    check("Traceback" not in out and code in (0, 1) and json.load(open(out_file))["edition"]["sha256"], f"{name}: {out[-400:]}")
    if name != "pick.item is an object":
        check(code == 1 and any(f["severity"] == "must" for f in json.load(open(out_file))["findings"]), f"{name}: should be a must\n{out}")
shutil.rmtree(os.path.join(SB, "_state/tmp"))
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
for opener in ("This is how to turn candidates down.", "She says turn candidates down live.", "It covers rejection calls.", "They cover rejection calls.", "The podcast covers rejection calls."):
    case("bare opener: " + opener, lambda e: it(e, 0, 3)["bullets"].__setitem__(1, opener), "S2", "should")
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
# "This episode" and "The report" mean the piece the bullet sits under: no hint
for opener in ("This episode", "This show", "This issue", "This report", "This newsletter", "The episode", "The show", "The issue", "The report", "The newsletter"):
    e = copy.deepcopy(base); it(e, 0, 3)["bullets"][1] = opener + " covers rejection calls."
    got = [f for f in pc.check_edition(e)[0] if f["code"] == "S2" and (f["code"], f["where"], f["problem"]) not in known]
    check(not got, f"'{opener}' names the piece the bullet sits under and must draw no S2 hint: {got}")
# S5 means strained variation. A name written out in every bullet is the opposite, and is not hinted at
e = copy.deepcopy(base); it(e, 0, 1)["bullets"] = ["Tom Hacquoil says most teams dabble.", "Pinpoint's Tom Hacquoil sponsors it.", "Clean your data, says Tom Hacquoil."]
check(not [f for f in pc.check_edition(e)[0] if f["code"] == "S5"], "a full name in every bullet must draw no S5 hint")
EOF

py "page_check (review S3; decisions 7 and 10; M-a, M-c, M-e, M-h): exact featured keys, the agreed sizes, wrong types, a same-day second edition" <<'EOF'
import page_check as pc, digestlib as dl
base = load("tests/fixtures/edition-v14.json")
base["picks"].pop(1)
start, _ = pc.check_edition(base)
known = {(f["code"], f["where"], f["problem"]) for f in start}
check(not [f for f in start if f["code"] == "E8"], f"the benchmark page (opening 188 words, longest entry 138, longest bullet 55) must draw no size advisory: {[f['problem'] for f in start if f['code'] == 'E8']}")
check((pc.BULLET_WORDS, pc.ENTRY_WORDS, pc.OPENING_WORDS) == (60, 140, 220), "the three sizes")
it = lambda e, s, i: e["sections"][s]["items"][i]
def new(change, public=None, root=None):
    e = copy.deepcopy(base); change(e)
    return [f for f in pc.check_edition(e, root, public=public)[0] if (f["code"], f["where"], f["problem"]) not in known]
has = lambda fs, code, sev: any(f["code"] == code and f["severity"] == sev for f in fs)
# --- S3: the featured log tells three Greenhouse releases apart by anchor. A fourth anchor on that page is a new item
page = "https://support.greenhouse.io/hc/en-us/articles/54903667366299-Release-Notes-August-2026"
check(sum(1 for r in dl.read_featured_log() if r["item_id"].startswith(page)) == 3, "the three rows the reviewer named")
def launch(e, iid):
    it(e, 2, 3).update(id=iid, url=iid, title="Brand New Feature", date="2026-12-15")
check(not has(new(lambda e: launch(e, page + "#brand-new-feature")), "M5", "must"), "a new anchor on a featured page was taken for the featured item")
check(not has(new(lambda e: launch(e, page + "?page=2")), "M5", "must"), "a query string was stripped")
check(has(new(lambda e: launch(e, page + "#talent-matching-assistant")), "M5", "must"), "the very anchor already featured must still be caught")
check(has(new(lambda e: launch(e, page.replace("https://support.greenhouse.io", "HTTPS://Support.Greenhouse.io") + "/")), "M5", "must"), "scheme and host case and one trailing slash are not differences")
check(dl.featured_key("Recruiting Future/2026-12-09-Ep.md") == "Recruiting Future/2026-12-09-Ep.md" and dl.featured_key(page + "/#a") == page + "/#a", "library paths and anchors are kept as written")
import collect_evidence as ce
h = {"id": page + "#brand-new-feature", "date": "2026-12-15", "collected": "2026-12-13"}
day = dl.parse_date(TODAY)
check(ce.leftover_reason(h, day, 56, ce.settled_featured(SB, day)) is None, "collect would have deleted the new release's handover as already featured")
# --- decision 7, and the wider top: opening over 220, bullet over 60, entry over 140. Advisory only
words = lambda n: " ".join(["word"] * n)
check(not has(new(lambda e: it(e, 2, 1)["bullets"].__setitem__(0, words(60))), "E8", "should"), "a 60 word bullet is inside the limit")
check(has(new(lambda e: it(e, 2, 1)["bullets"].__setitem__(0, words(61))), "E8", "should"), "a 61 word bullet")
check(not has(new(lambda e: it(e, 0, 3).__setitem__("bullets", [words(50), words(50), words(40)])), "E8", "should"), "a 140 word entry is inside the limit")
check(has(new(lambda e: it(e, 0, 3).__setitem__("bullets", [words(50), words(50), words(41)])), "E8", "should"), "a 141 word entry")
check(not has(new(lambda e: e["opening"]["points"][0].__setitem__("text", e["opening"]["points"][0]["text"] + " " + words(32))), "E8", "should"), "a 220 word opening is inside the limit")
f = new(lambda e: e["opening"]["points"][0].__setitem__("text", e["opening"]["points"][0]["text"] + " " + words(33)))
check(has(f, "E8", "should") and not has(f, "E8", "must"), "a 221 word opening is an advisory, never a block")
fix = [x["fix"] for x in f if x["code"] == "E8" and x["where"] == "opening"]
check(fix == ["drop the weakest point; never squeeze a line to fit"], f"the hint must never ask for a line to be tightened: {fix}")
# --- M-c: a Gmail link is a Gmail link whatever its capitals
check(has(new(lambda e: it(e, 1, 0).__setitem__("url", "https://Mail.Google.com/mail/u/0/#all/1a27")), "M4", "must"), "Mail.Google.com in an entry's url")
pub = os.path.join(WORK, "public-caps.html")
open(pub, "w").write('<a HREF="HTTPS://MAIL.GOOGLE.COM/mail/u/0/#all/1a27">x</a>')
check(has(new(lambda e: None, public=pub), "M4", "must"), "MAIL.GOOGLE.COM in the public copy")
# --- M-e: the check and scripts/build_page.py accept and refuse the same openings
import build_page as bp
for name, change in (("opening: null", lambda e: e.__setitem__("opening", None)),
                     ("ai_point.item: null", lambda e: e["opening"]["ai_point"].__setitem__("item", None))):
    e = copy.deepcopy(base); change(e); save("_state/tmp/shape.json", e)
    built = script("build_page.py", "_state/tmp/shape.json", "--out-dir", os.path.join(WORK, "shape-out"))[0] == 0
    blocked = has(new(change), "M2", "must")
    check(built != blocked, f"{name}: build_page.py {'builds' if built else 'refuses'} it and page_check.py {'blocks' if blocked else 'passes'} it")
shutil.rmtree(os.path.join(SB, "_state/tmp"))
# --- M-a: wrong types are M2 findings in the findings file, never a crash
for name, change in (("id is a list", lambda e: it(e, 0, 0).__setitem__("id", ["a"])),
                     ("pick.item is an object", lambda e: e["picks"][0].__setitem__("item", {})),
                     ("label is a list", lambda e: e["picks"][0].__setitem__("label", ["Listen"])),
                     ("url is a number", lambda e: it(e, 0, 0).__setitem__("url", 5)),
                     ("sections is an object", lambda e: e.__setitem__("sections", {"a": 1})),
                     ("bullets is an object", lambda e: it(e, 0, 0).__setitem__("bullets", {"a": 1}))):
    e = copy.deepcopy(base); change(e); save("_state/tmp/wrong-type.json", e)
    out_file = os.path.join(WORK, "wrong-p.json")
    code, out = script("page_check.py", "_state/tmp/wrong-type.json", "--out", out_file)
    got = json.load(open(out_file))
    check(code == 1 and "Traceback" not in out and any(f["code"] == "M2" and f["severity"] == "must" for f in got["findings"]), f"{name}: {out[-500:]}")
shutil.rmtree(os.path.join(SB, "_state/tmp"))
# --- M-h: a second edition on the day another was recorded and merged
root = os.path.join(WORK, "sameday"); os.makedirs(root + "/digest")
for d in ("config", "docs", "library"):
    os.symlink(os.path.join(SB, d), os.path.join(root, d))
log = read("digest/featured-log.tsv")
first_ids = [it(base, 0, 0)["id"], it(base, 0, 1)["id"]]
open(root + "/digest/featured-log.tsv", "w").write(log + "".join(f"{TODAY}\tx\t{i}\tt\n" for i in first_ids))
open(root + "/digest/version.txt", "w").write("14\n")
def second(e, version):
    e["version"] = version
    e["sections"][0]["items"] = e["sections"][0]["items"][2:]          # none of the items the first edition logged today
    e["picks"] = [p for p in e["picks"] if p["item"] not in first_ids]
    e["opening"]["points"] = [p for p in e["opening"]["points"] if p["item"] not in first_ids]
vf = lambda fs: [f["problem"] for f in fs if f["where"] == "version"]
check(vf(new(lambda e: second(e, 15), root=root)) == [], f"a new edition after a same-day merge is Version 15: {vf(new(lambda e: second(e, 15), root=root))}")
got = vf(new(lambda e: second(e, 14), root=root))
check(len(got) == 1 and "should be 15" in got[0], f"it must not be told to reuse the published Version 14: {got}")
check(has(new(lambda e: e.__setitem__("version", 15), root=root), "M5", "must"), "the first edition's items are featured: a second edition cannot run them again")
check(vf(new(lambda e: e.__setitem__("version", 14), root=root)) == [] and not has(new(lambda e: e.__setitem__("version", 14), root=root), "M5", "must"),
      "the recorded edition itself (same version, its own rows) must still pass when checked again")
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

py "page_check and build_page (the wider top): five points and no picks pass; six points fail; four points and three picks fail, seven together" <<'EOF'
import page_check as pc, build_page as bp, digestlib as dl
check((dl.MAX_POINTS, dl.MAX_PICKS, dl.MAX_TOP) == (5, 3, 6), "the three limits live in digestlib.py")
base = load("tests/fixtures/edition-v14.json")
base["picks"].pop(1)                                   # the known E3
ids = [i["id"] for _, _, _, i in dl.iter_items(base)]
def top(points, picks):
    e = copy.deepcopy(base)
    while len(e["opening"]["points"]) < points:
        k = len(e["opening"]["points"])
        e["opening"]["points"].append({"lead": f"Point {k + 1} says something plain.", "text": "And a little more about it.", "item": ids[k]})
    e["opening"]["points"] = e["opening"]["points"][:points]
    e["picks"] = (e["picks"] + [{"label": "Read", "item": e["sections"][2]["items"][0]["id"], "why": "A reason to read it."}])[:picks]
    return e
def verdict(points, picks):
    e = top(points, picks)
    musts = [f for f in pc.check_edition(e)[0] if f["severity"] == "must"]
    return musts, bp.check(e)[0]
for points, picks in ((5, 0), (5, 1), (3, 3), (4, 2), (0, 3), (0, 0)):
    musts, errors = verdict(points, picks)
    check(not musts and not errors, f"{points} points and {picks} picks should pass: {[(f['where'], f['problem']) for f in musts]} {errors}")
musts, errors = verdict(6, 0)
check([(f["code"], f["where"]) for f in musts] == [("M2", "opening.points")] and "more than 5 points" in musts[0]["problem"], musts)
check(len(errors) == 1 and "6 points, the most is 5" in errors[0], errors)
musts, errors = verdict(4, 3)
check([(f["code"], f["where"]) for f in musts] == [("M2", "picks")] and "more than 6 points and picks together" in musts[0]["problem"], musts)
check(len(errors) == 1 and "4 opening points and 3 picks, the most is 6 together" in errors[0], errors)
musts, errors = verdict(5, 2)
check(len(musts) == 1 and len(errors) == 1, f"five points and two picks are seven together: {musts} {errors}")
e = top(5, 0); save("_state/tmp/wide.json", e)
code, out = script("build_page.py", "_state/tmp/wide.json", "--out-dir", os.path.join(WORK, "wide-out"))
page = open(os.path.join(WORK, "wide-out", "public.html"), encoding="utf-8").read() if code == 0 else ""
check(code == 0 and "0 picks" in out and "Standout content" not in page[page.index("<body"):] and page.count('role="listitem"') == 6, out)
shutil.rmtree(os.path.join(SB, "_state/tmp"))
EOF

py "page_check (point kinds): an edition with no kinds still passes; with no picks every point needs one; at most three news and one each of listen, read and try; a listen, read or try point must open the piece; the build ignores the kind" <<'EOF'
import page_check as pc, build_page as bp, digestlib as dl
check(dl.POINT_KINDS == ("news", "listen", "read", "try") and dl.MAX_NEWS_POINTS == 3, "the kinds and the limit live in digestlib.py")
base = load("tests/fixtures/edition-v14.json")
base["picks"].pop(1)                                   # the known E3
ids = [i["id"] for _, _, _, i in dl.iter_items(base)]  # the first six are podcasts, which open the piece itself
check(base["opening"]["points"][1]["item"].startswith("Data Driven Recruiter/"), "the second point links to the issue whose link is a sign-up page")
def page(kinds, picks=False):
    e = copy.deepcopy(base)
    pts = e["opening"]["points"]
    while len(pts) < len(kinds):
        pts.append({"lead": f"Point {len(pts) + 1} says something plain.", "text": "And a little more about it.", "item": ids[len(pts)]})
    del pts[len(kinds):]
    for p, k in zip(pts, kinds):
        if k is not None:
            p["kind"] = k
    if not picks:
        e["picks"] = []
    return e
def musts(e, root=None):
    return [(f["code"], f["where"], f["problem"]) for f in pc.check_edition(e, root)[0] if f["severity"] == "must"]
for kinds, picks in (((None, None, None), True), ((None, None, None), False),               # an old edition: no kinds at all
                     (("news", "news", "news"), False), (("news", None, "news"), True),        # with picks, a point may go without
                     (("news", "news", "news", "listen", "try"), False), (("listen", "news", "read", "try"), False)):
    check(musts(page(kinds, picks)) == [], f"{kinds} with{'' if picks else ' no'} picks should pass: {musts(page(kinds, picks))}")
got = musts(page(("news", None, "news")))
check(len(got) == 1 and got[0][:2] == ("M2", "opening.points[1].kind") and "has no kind" in got[0][2], f"no picks, and one point without a kind: {got}")
got = musts(page(("news", None, None, "listen")))
check([g[:2] for g in got] == [("M2", "opening.points[1].kind"), ("M2", "opening.points[2].kind")], got)
got = musts(page(("news", "news", "news", "news")))
check(len(got) == 1 and got[0][:2] == ("M2", "opening.points") and "more than 3 news points" in got[0][2], got)
for k in ("listen", "read", "try"):
    got = musts(page(("news", "news", "news", k, k)))
    check(len(got) == 1 and got[0][:2] == ("M2", "opening.points") and f"more than one {k} point" in got[0][2], f"two {k} points: {got}")
got = [g for g in musts(page(("news", "news", "try", "try"), picks=True)) if g[0] == "M2"]
check(len(got) == 1 and "more than one try point" in got[0][2], f"the counts hold with picks on the page too: {got}")
got = musts(page(("news", "watch", "news")))
check(len(got) == 1 and got[0][:2] == ("M2", "opening.points[1].kind") and "news, listen, read, try" in got[0][2], f"a kind that is not one of the four: {got}")
# a listen, read or try point does a pick's job, so its link must open the piece itself (E3), as a pick's must
for k in ("listen", "read", "try"):
    got = musts(page(("news", k, "news")))
    check(len(got) == 1 and got[0][:2] == ("E3", "opening.points[1]") and f"this {k} point's link is the sign-up page" in got[0][2], f"a {k} point on a sign-up page: {got}")
check(musts(page(("news", "news", "news"))) == [], "a news point may link to an issue that only went out by email")
root = os.path.join(WORK, "kinds-root"); os.makedirs(os.path.join(root, "_state", "evidence", "items"))
for d in ("config", "docs", "library", "digest"):
    os.symlink(os.path.join(SB, d), os.path.join(root, d))
json.dump({"id": base["opening"]["points"][2]["item"], "link_opens": "email only"}, open(os.path.join(root, "_state", "evidence", "items", "x.json"), "w"))
got = musts(page(("news", "news", "try")), root)
check(len(got) == 1 and got[0][:2] == ("E3", "opening.points[2]") and "the handover says this try point's link opens: email only" in got[0][2], f"a try point whose handover says the link is email only: {got}")
check(musts(page(("news", "news", "news")), root) == [], "the same link under a news point is fine")
# build_page.py accepts the kind and never prints it; the email is built from the page, so it never sees it
check(bp.check(page(("news", "watch", "news")))[0] == [] and bp.check(page(("news", "news", "news", "news")))[0] == [], "the build accepts any kind: the page check is the gate")
outs = {}
for name, kinds in (("plain", (None, None, None)), ("kinds", ("news", "read", "news"))):
    save("_state/tmp/kinds.json", page(kinds, picks=True))
    code, out = script("build_page.py", "_state/tmp/kinds.json", "--out-dir", os.path.join(WORK, "kinds-" + name))
    check(code == 0, out)
    outs[name] = [open(os.path.join(WORK, "kinds-" + name, f), "rb").read() for f in ("public.html", "2026-12-21.html", "page.txt")]
check(outs["plain"] == outs["kinds"] and b'"kind"' not in outs["kinds"][0], "the page, the build copy and page.txt are the same bytes with or without kinds")
view = bp.build_view(page(("news", "read", "news")))
check(dl.count_points([p for p in view["points"] if not p.get("ai")]) == {"count": 3, "kinds": {"news": 2, "read": 1}} and dl.count_points(base["opening"]["points"]) == {"count": 3, "kinds": {}}, "the count the record keeps")
shutil.rmtree(os.path.join(SB, "_state/tmp"))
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

py "run_check --pre (decision 1; review, code B2a): a rejected handover, an unread episode and a failed gather helper are warnings once logged, never a stop" <<'EOF'
keep = {f: read(f) for f in ("_state/run-report.json", "_state/RUN_LOG.tsv", "_state/fetch-summary.json")}
# the reviewer's reproduction: in a passing --pre state, add one entry to run-report.json refused_handovers
r = load("_state/run-report.json")
r["refused_handovers"].append({"file": "_state/evidence/items/podcast--bad.json", "id": "x/y.md", "source_file": None,
                               "errors": [{"field": "kind", "message": "must be one of podcast, tech, newsletter"}]})
save("_state/run-report.json", r)
code, out = script("run_check.py", "--pre")
check(code == 0 and "[handover rejected]" in out and "podcast--bad.json" in out and "None stops the edition" in out, out)
rc = load("_state/run-check.json")
check(rc["date"] == TODAY and rc["mode"] == "pre" and rc["pass"] is True and rc["failed"] == []
      and [w["what"] for w in rc["warnings"]].count("handover rejected") == 1, rc)
import digestlib as dl
check(rc["edition_sha256"] == dl.file_hash(os.path.join(SB, "_state/edition.json")), "the run check must record which edition it looked at")
# an in-window episode whose reader failed ("saved but no handover"): the failure names its own way out
ep = "library/podcasts/transcripts/The Debrief/2026-12-12-reader-failed.md"
write(ep, "# Reader failed\n\n- **Podcast:** The Debrief\n- **Date:** 2026-12-12\n- **Duration:** 30:00\n- **URL:** https://www.youtube.com/watch?v=READFAIL001\n\n## Transcript\n\n**[0:00](https://www.youtube.com/watch?v=READFAIL001&t=0s)** words\n")
fs = load("_state/fetch-summary.json"); fs["read_now"].append(ep); save("_state/fetch-summary.json", fs)
code, out = script("run_check.py", "--pre")
check(code == 1 and "[episode not read]" in out and 'log_decision.py --problem "2026-12-12-reader-failed.md"' in out, out)
check(load("_state/run-check.json")["pass"] is False, "a failed check must say so in _state/run-check.json")
check(script("log_decision.py", "--problem", "2026-12-12-reader-failed.md", "The reader failed twice on this file; left out this week.")[0] == 0, "log")
code, out = script("run_check.py", "--pre")
check(code == 0 and "[episode left out]" in out, out)
# a gather helper that never wrote its "ran:" row (a missing Gmail connector, say)
r["gather_log"]["newsletters"] = None; save("_state/run-report.json", r)
code, out = script("run_check.py", "--pre")
check(code == 1 and "[gather step missing]" in out and 'log_decision.py --problem "newsletters"' in out, out)
check(script("log_decision.py", "--problem", "newsletters", "The Gmail connector was not attached to this session.")[0] == 0, "log")
code, out = script("run_check.py", "--pre")
check(code == 0 and "[gather step failed]" in out and len(load("_state/run-check.json")["warnings"]) >= 3, out)
os.remove(os.path.join(SB, ep))
for f, text in keep.items():
    write(f, text)
code, out = script("run_check.py", "--pre")
check(code == 0, out)
EOF

py "run_check --pre (decision 13; review, code B1): a declined \"must\" stays open until its reviewer withdraws it; MUST is a must; a file with no findings list is not a pass" <<'EOF'
rdir = os.path.join(SB, "_state/review"); kept = os.path.join(WORK, "review-13"); shutil.copytree(rdir, kept)
F = lambda i, code, sev: {"id": i, "where": "sections[0].items[0].bullets[1]", "line": "x", "code": code, "severity": sev, "problem": "p", "evidence": "e", "fix": "f"}
R = lambda name, rnd, findings, **more: save(f"_state/review/{name}-r{rnd}.json", dict({"reviewer": name, "round": rnd, "pass": not findings, "findings": findings}, **more))
def pre():
    return script("run_check.py", "--pre")
# round 2: the standards reviewer raises a must, and the editor declines it with a reason
R("standards-reviewer", 2, [F("ST101", "E2", "must")])
save("_state/review/response-r2.json", {"round": 2, "responses": [{"id": "ST101", "action": "declined", "new": "", "why": "the source says exactly this"}]})
code, out = pre()
check(code == 1 and "ST101 (declined, and the reviewer has not withdrawn it)" in out, out)
R("standards-reviewer", 3, [])                                   # it came back and said nothing about ST101
code, out = pre()
check(code == 1 and "ST101" in out, "a later file that neither withdraws nor repeats the finding does not close it\n" + out)
R("standards-reviewer", 3, [], withdrawn=["ST101"])               # the reviewer withdraws it
code, out = pre()
check(code == 0, "withdrawn by the reviewer who raised it: closed\n" + out)
R("standards-reviewer", 3, [F("ST101", "E2", "must")])            # or keeps it: listed again under its old id
code, out = pre()
check(code == 1 and "ST101" in out, "kept by the reviewer: open\n" + out)
R("standards-reviewer", 3, [], withdrawn=["ST101"])
# a must from the cold reader cannot be declined, and no later file can withdraw it for the editor
R("cold-reader", 2, [F("CR101", "R1", "must")])
save("_state/review/response-r2.json", {"round": 2, "responses": [{"id": "ST101", "action": "declined", "new": "", "why": "w"}, {"id": "CR101", "action": "declined", "new": "", "why": "I like it"}]})
R("cold-reader", 3, [], withdrawn=["CR101"])
code, out = pre()
check(code == 1 and "CR101 (declined, and a \"must\" from the cold reader cannot be declined" in out, out)
save("_state/review/response-r2.json", {"round": 2, "responses": [{"id": "ST101", "action": "declined", "new": "", "why": "w"}, {"id": "CR101", "action": "fixed", "new": "n", "why": "w"}]})
code, out = pre()
check(code == 0, "fixed, and a fresh cold reader has read the page since: closed\n" + out)
# the last round: no reviewer runs again, so a "must" closes only when the editor took the reviewer's own line word for word
shutil.rmtree(rdir); shutil.copytree(kept, rdir)
on_page = load("_state/edition.json")["sections"][0]["items"][0]["bullets"][1]
G = lambda fix: dict(F("ST201", "E10", "must"), fix=fix)
R("standards-reviewer", 3, [G(on_page)])
save("_state/review/response-r3.json", {"round": 3, "responses": [{"id": "ST201", "action": "fixed", "new": on_page, "why": "your fix, word for word"}]})
code, out = pre()
check(code == 0, "the reviewer's own fix, word for word, and on the page: closed\n" + out)
save("_state/review/response-r3.json", {"round": 3, "responses": [{"id": "ST201", "action": "fixed", "new": on_page + " And one more thing.", "why": "improved it"}]})
code, out = pre()
check(code == 1 and "ST201 (answered \"fixed\", but the reviewer has not checked it again)" in out, "a line the editor wrote itself in the last round is unchecked\n" + out)
R("standards-reviewer", 3, [G("A line that is not on the page at all, whatever the response says.")])
save("_state/review/response-r3.json", {"round": 3, "responses": [{"id": "ST201", "action": "fixed", "new": "A line that is not on the page at all, whatever the response says.", "why": "w"}]})
code, out = pre()
check(code == 1 and "ST201" in out, "the fix must be on the page, not only in the response\n" + out)
os.remove(os.path.join(rdir, "response-r3.json"))
# the review's second route to a false pass: severities written by a model
shutil.rmtree(rdir); shutil.copytree(kept, rdir)
R("cold-reader", 2, [F("CR101", "R1", "MUST")])
code, out = pre()
check(code == 1 and "must still open" in out and "CR101" in out, "\"MUST\" is a must\n" + out)
save("_state/review/cold-reader-r2.json", {"reviewer": "cold-reader", "round": 2, "pass": False, "issues": [F("CR101", "R1", "must")]})
code, out = pre()
check(code == 1 and "[review file unusable]" in out and "cold-reader-r2.json" in out, "a file with \"issues\" and no \"findings\" is not a pass\n" + out)
save("_state/review/cold-reader-r2.json", {"reviewer": "cold-reader", "round": 2, "pass": False, "findings": []})
code, out = pre()
check(code == 1 and "must still open" in out and "\"pass\": false" in out, "pass: false with nothing listed is not a pass\n" + out)
# a script's must cannot be declined either
page = load("_state/review/scripts-page.json"); keep_page = copy.deepcopy(page)
page["findings"].append(F("P901", "E6", "must")); page["pass"] = False; save("_state/review/scripts-page.json", page)
shutil.copy(os.path.join(kept, "cold-reader-r1.json"), rdir); os.remove(os.path.join(rdir, "cold-reader-r2.json"))
save("_state/review/response-r2.json", {"round": 2, "responses": [{"id": "P901", "action": "declined", "new": "", "why": "w"}]})
code, out = pre()
check(code == 1 and "[check failed]" in out and "cannot be declined" in out, out)
shutil.rmtree(rdir); shutil.copytree(kept, rdir)
code, out = pre()
check(code == 0, out)
EOF

py "run_check --pre (review of 23 December): in the last round only a reviewer who has read the sources may supply the line: a cold reader's or a standalone reviewer's own wording stays open until it is cut, or the line judge settles an R7" <<'EOF'
rdir = os.path.join(SB, "_state/review"); kept = os.path.join(WORK, "review-sources"); shutil.copytree(rdir, kept)
place = "sections[0].items[0].bullets[1]"
entry = load("_state/edition.json")["sections"][0]["items"][0]
on_page = entry["bullets"][1]
F = lambda i, code: {"id": i, "where": place, "line": on_page, "code": code, "severity": "must", "problem": "p", "evidence": "e", "fix": on_page}
R = lambda name, rnd, findings: save(f"_state/review/{name}-r{rnd}.json", {"reviewer": name, "round": rnd, "pass": not findings, "withdrawn": [], "findings": findings})
answer = lambda rnd, i, action="fixed": save(f"_state/review/response-r{rnd}.json", {"round": rnd, "responses": [{"id": i, "action": action, "new": on_page if action == "fixed" else "", "why": "w"}]})
pre = lambda: script("run_check.py", "--pre")
UNSOURCED = "(answered \"fixed\" with the reviewer's own line, but the reviewer who wrote this line has not seen the sources: cut it)"
still_open = lambda out: out.split("[must still open]")[-1] if "[must still open]" in out else ""
# the line the second fix changed, so a cold reader's last-round "must" on it blocks
save("_state/review/changed-r2.json", [{"where": place, "old": "The line before the second fix.", "new": on_page, "role": "bullet", "item": entry["id"]}])
check(pre()[0] == 0, "clean before any last-round finding")
# the two reviewers who read the sources: their own line, word for word and on the page, closes the finding
for name, i, code_ in (("fact-checker", "FC201", "A2"), ("standards-reviewer", "ST201", "E10")):
    R(name, 3, [F(i, code_)]); answer(3, i)
    code, out = pre()
    check(code == 0 and "must still open" not in out, f"{name}: it has read the sources, so its line may go on the page\n" + out)
    R(name, 3, [])
# the standalone reviewer has seen only shuffled lines
R("standalone-reviewer", 3, [F("SA201", "S1")]); answer(3, "SA201")
code, out = pre()
check(code == 1 and "SA201 " + UNSOURCED in still_open(out), "a standalone reviewer's own wording must not be printed unchecked\n" + out)
answer(3, "SA201", "cut")
code, out = pre()
check(code == 0, "cut: closed\n" + out)
R("standalone-reviewer", 3, [])
# the cold reader has seen only the page
R("cold-reader", 3, [F("CR201", "R1")]); answer(3, "CR201")
code, out = pre()
check(code == 1 and "CR201 " + UNSOURCED in still_open(out), "a cold reader's own wording must not be printed unchecked\n" + out)
answer(3, "CR201", "cut")
code, out = pre()
check(code == 0, "cut: closed\n" + out)
# its R7: the same, unless the line judge put the old line back and it is still there
R("cold-reader", 3, [F("CR201", "R7")]); answer(3, "CR201")
code, out = pre()
check(code == 1 and "CR201 " + UNSOURCED in still_open(out), "an R7 answered with the cold reader's own line is open like any other\n" + out)
save("_state/review/restored-r3.json", {"round": 3, "restored": [{"pair": "P01", "where": place, "text": on_page, "why": "plainer", "closes": ["CR201"]}], "kept": 0, "blocked_by_must": [], "skipped": []})
code, out = pre()
check(code == 0 and "[settled by the line judge]" in out and "CR201" in out and "must still open" not in out, "the line judge's \"closes\" settles an R7, as in any round\n" + out)
os.remove(os.path.join(rdir, "restored-r3.json"))
# the existing rule stands: on a line the second fix did not change, a late cold-reader "must" is downgraded
save("_state/review/changed-r2.json", [])
code, out = pre()
check(code == 0 and "late cold-reader finding, not blocking" in out and "CR201" in out, "two earlier cold readers passed the line: a warning, not a stop\n" + out)
# before the last round nothing changes: the reviewer comes back, and a finding it does not list again is closed
shutil.rmtree(rdir); shutil.copytree(kept, rdir)
R("standalone-reviewer", 2, [F("SA101", "S1")]); answer(2, "SA101")
code, out = pre()
check(code == 1 and "SA101 " + UNSOURCED in still_open(out), "until the standalone reviewer has been back, its own wording is unchecked in any round\n" + out)
R("standalone-reviewer", 3, [])
code, out = pre()
check(code == 0, "the standalone reviewer read the changed lines again in round 3 and did not list it: closed\n" + out)
shutil.rmtree(rdir); shutil.copytree(kept, rdir)
code, out = pre()
check(code == 0, out)
EOF

py "run_check --pre (decision 14): no fact-check, nothing proposed; another review that did not happen is logged, the edition goes on, and the report says which" <<'EOF'
rdir = os.path.join(SB, "_state/review"); kept = os.path.join(WORK, "review-14"); shutil.copytree(rdir, kept)
keep_log = read("_state/RUN_LOG.tsv")
for f in glob.glob(os.path.join(rdir, "standalone-reviewer-r*.json")):
    os.remove(f)
code, out = script("run_check.py", "--pre")
check(code == 1 and "[review missing]" in out and "Resume it once" in out and "start one fresh helper" in out
      and 'log_decision.py --problem "standalone-reviewer"' in out, out)
check(script("log_decision.py", "--problem", "standalone-reviewer", "wrote no findings file after a resume and a fresh start")[0] == 0, "log")
code, out = script("run_check.py", "--pre")
check(code == 0 and "[review did not happen]" in out and "standalone reviewer" in out and "3 of four reviewers" in out, out)
code, rep = script("health_report.py", "--no-git")
check("standalone reviewer wrote no findings file" in rep and "**Status:** Healthy" not in rep, rep)
for f in glob.glob(os.path.join(rdir, "fact-checker-r*.json")):
    os.remove(f)
code, out = script("run_check.py", "--pre")
check(code == 1 and "[fact-check missing]" in out and "nothing is proposed" in out, out)
script("log_decision.py", "--problem", "fact-checker", "wrote no findings file after a resume and a fresh start")
code, out = script("run_check.py", "--pre")
check(code == 1 and "[fact-check missing]" in out, "logging it cannot stand in for the fact-check\n" + out)
shutil.rmtree(rdir); shutil.copytree(kept, rdir); write("_state/RUN_LOG.tsv", keep_log)
code, out = script("run_check.py", "--pre")
check(code == 0, out)
EOF

py "run_check --pre (the last round): a cold reader's \"must\" in round 3 blocks only on a line the second fix changed; on any other line it is a warning and does not block" <<'EOF'
rdir = os.path.join(SB, "_state/review"); kept = os.path.join(WORK, "review-late"); shutil.copytree(rdir, kept)
ed = load("_state/edition.json")
entry = ed["sections"][0]["items"][0]
changed_line, other_line = entry["bullets"][1], entry["bullets"][0]
F = lambda i, line, where=None, sev="must": {"id": i, "where": where or entry["title"], "line": line, "code": "R7", "severity": sev, "problem": "p", "evidence": "e", "fix": "cut"}
R = lambda name, rnd, findings: save(f"_state/review/{name}-r{rnd}.json", {"reviewer": name, "round": rnd, "pass": not findings, "findings": findings})
pre = lambda: script("run_check.py", "--pre")
late = lambda out: [l for l in out.splitlines() if "late cold-reader finding, not blocking" in l]
R("cold-reader", 3, [F("CR201", other_line)])
code, out = pre()
check(code == 1 and "must still open" in out and "CR201" in out and not late(out), "with no changed-r2.json nothing is downgraded\n" + out)
row = lambda line, item=entry["id"]: {"where": "sections[0].items[0].bullets[1]", "old": "The line before the second fix.", "new": line, "role": "bullet", "item": item}
save("_state/review/changed-r2.json", [row("  " + changed_line.replace(" ", "   ", 2))])               # white space is evened out
code, out = pre()
check(code == 0 and "must still open" not in out and len(late(out)) == 1 and "CR201" in late(out)[0], "a line round 2 did not change: a warning, and the edition goes on\n" + out)
check(load("_state/run-check.json")["pass"] is True and any("late cold-reader finding, not blocking" in json.dumps(w) and "CR201" in json.dumps(w) for w in load("_state/run-check.json")["warnings"]), load("_state/run-check.json"))
R("cold-reader", 3, [F("CR201", other_line), F("CR202", "* " + changed_line), F("CR203", other_line, sev="should")])
code, out = pre()
still_open = out.split("[must still open]")[-1] if "[must still open]" in out else ""
check(code == 1 and "CR202" in still_open and "CR201" not in still_open and "CR201" in late(out)[0] and "CR202" not in late(out)[0] and "CR203" not in late(out)[0],
      "a line round 2 changed: the must blocks, as before\n" + out)
save("_state/review/response-r3.json", {"round": 3, "responses": [{"id": "CR202", "action": "cut", "new": "", "why": "cut, as the last round allows"}]})
code, out = pre()
check(code == 0 and "CR201" in late(out)[0], "once the blocking one is cut the edition goes on, and the late one is still reported\n" + out)
os.remove(os.path.join(rdir, "response-r3.json"))
R("cold-reader", 3, [F("CR204", "")])                               # no line given: the entry's title decides
code, out = pre()
check(code == 1 and "CR204" in out and not late(out), "a must that names no line, on an entry round 2 changed, still blocks\n" + out)
save("_state/review/changed-r2.json", [row(changed_line, item=ed["sections"][0]["items"][1]["id"])])
code, out = pre()
check(code == 0 and "CR204" in late(out)[0], "... and on an entry round 2 left alone it does not\n" + out)
save("_state/review/changed-r2.json", [])                           # round 2 changed nothing at all
R("cold-reader", 3, [F("CR201", other_line)])
code, out = pre()
check(code == 0 and "CR201" in late(out)[0], "an empty list is still a list: nothing was changed, so nothing blocks\n" + out)
# only the cold reader, and only the last round
R("cold-reader", 3, []); R("cold-reader", 2, [F("CR101", other_line)])
code, out = pre()
check(code == 1 and "CR101 (not answered)" in out and not late(out), "a round 2 must is never downgraded, whatever line it is on\n" + out)
save("_state/review/response-r2.json", {"round": 2, "responses": [{"id": "CR101", "action": "fixed", "new": "n", "why": "w"}]})
code, out = pre()
check(code == 0 and not late(out), "fixed, and the fresh cold reader of round 3 did not raise it again: closed, as before\n" + out)
os.remove(os.path.join(rdir, "cold-reader-r2.json")); os.remove(os.path.join(rdir, "response-r2.json"))
R("standards-reviewer", 3, [dict(F("ST201", other_line), code="E6")])
code, out = pre()
check(code == 1 and "ST201" in out and not late(out), "another reviewer's last-round must blocks whatever line it is on\n" + out)
shutil.rmtree(rdir); shutil.copytree(kept, rdir)
code, out = pre()
check(code == 0 and not late(out), out)
EOF

py "run_check --pre and judge_lines (R7): the line judge settles a cold reader's \"cannot say back\": the old line back closes it with a warning; the new line kept, or the line edited again, leaves it open" <<'EOF'
rdir = os.path.join(SB, "_state/review"); kept = os.path.join(WORK, "review-r7"); shutil.copytree(rdir, kept)
keep = {f: read(f) for f in ("_state/edition.json", "_state/run-events.jsonl")}
ed = json.loads(keep["_state/edition.json"])
entry, place = ed["sections"][0]["items"][0], "sections[0].items[0].bullets[1]"
old_line, new_line = entry["bullets"][1], "New recruiters at Applied Intuition's graduate academy kept away from candidates for their first fortnight."
pre = lambda: script("run_check.py", "--pre")
def checks():
    check(script("quote_check.py", "_state/edition.json")[0] == 0 and script("page_check.py", "_state/edition.json")[0] == 0, "the two check scripts on the edition as it stands")
settled = lambda out: [l for l in out.splitlines() if "[settled by the line judge]" in l]
still_open = lambda out: out.split("[must still open]")[-1] if "[must still open]" in out else ""
# round 2: the cold reader cannot say a line back (R7), and the editor rewrites it
save("_state/review/cold-reader-r2.json", {"reviewer": "cold-reader", "round": 2, "pass": False, "withdrawn": [], "findings": [
    {"id": "CR101", "where": entry["title"], "line": old_line, "code": "R7", "severity": "must", "problem": "p", "evidence": "e", "fix": "f"}]})
shutil.copy(os.path.join(SB, "_state/edition.json"), os.path.join(rdir, "edition-r2.json"))
entry["bullets"][1] = new_line; save("_state/edition.json", ed)
save("_state/review/response-r2.json", {"round": 2, "responses": [{"id": "CR101", "action": "fixed", "new": new_line, "why": "reworded"}]})
checks()
code, out = pre()
check(code == 1 and "CR101 (answered \"fixed\", but the reviewer has not checked it again)" in out and not settled(out), out)
check(script("changed_lines.py", "_state/review/edition-r2.json", "_state/edition.json")[0] == 0, "changed_lines")
code, out = script("judge_lines.py", "_state/review/changed-r2.json")
key = load("_state/review/pairs-r2-key.json")["pairs"]
check(code == 0 and list(key) == ["P01"] and key["P01"]["where"] == place and key["P01"]["must"] is False and key["P01"]["closes"] == ["CR101"], out + str(key))
verdict = lambda side: save("_state/review/judge-r2.json", {"round": 2, "verdicts": [{"pair": "P01", "clearer": side, "why": "plainer"}]})
# the judge finds the NEW line clearer: nothing changes, and the finding waits for the next cold reader as before
verdict("A" if key["P01"]["old_is"] == "B" else "B")
code, out = script("judge_lines.py", "--apply", "_state/review/judge-r2.json")
check(code == 0 and load("_state/review/restored-r2.json")["restored"] == [] and load("_state/edition.json")["sections"][0]["items"][0]["bullets"][1] == new_line, out)
code, out = pre()
check(code == 1 and "CR101" in still_open(out) and not settled(out), "the new line stands, so the R7 is still open\n" + out)
# the judge finds the OLD line clearer: it goes back, and that closes the finding
verdict(key["P01"]["old_is"])
code, out = script("judge_lines.py", "--apply", "_state/review/judge-r2.json")
res = load("_state/review/restored-r2.json")
check(code == 0 and [(x["pair"], x["where"], x["text"], x["closes"]) for x in res["restored"]] == [("P01", place, old_line, ["CR101"])]
      and load("_state/edition.json")["sections"][0]["items"][0]["bullets"][1] == old_line, out + str(res))
code, out = pre()
check(code == 1 and out.count("check out of date") == 2, "the restore changed the edition, so the two checks must run again\n" + out)
checks()
code, out = pre()
check(code == 0 and len(settled(out)) == 1 and "CR101" in settled(out)[0] and "must still open" not in out, "the old line is back: closed, with a warning\n" + out)
result = load("_state/run-check.json")
check(result["pass"] is True and any("settled by the line judge" in json.dumps(w) and "CR101" in json.dumps(w) for w in result["warnings"]), result)
# a "closes" that does not hold: another round's file, another code, another reviewer, a line edited again
shutil.move(os.path.join(rdir, "restored-r2.json"), os.path.join(rdir, "restored-r1.json"))
code, out = pre()
check(code == 1 and "CR101" in still_open(out) and not settled(out), "restored-r1.json says nothing about a finding answered in round 2\n" + out)
shutil.move(os.path.join(rdir, "restored-r1.json"), os.path.join(rdir, "restored-r2.json"))
cr = load("_state/review/cold-reader-r2.json"); cr["findings"][0]["code"] = "R1"; save("_state/review/cold-reader-r2.json", cr)
code, out = pre()
check(code == 1 and "CR101" in still_open(out) and not settled(out), "only R7 is the judge's to settle\n" + out)
cr["findings"][0]["code"] = "R7"; save("_state/review/cold-reader-r2.json", cr)
st = read("_state/review/standards-reviewer-r2.json")
save("_state/review/standards-reviewer-r2.json", {"reviewer": "standards-reviewer", "round": 2, "pass": False, "findings": [dict(cr["findings"][0], id="ST150")]})
res["restored"][0]["closes"] = ["CR101", "ST150"]; save("_state/review/restored-r2.json", res)
code, out = pre()
check(code == 1 and "ST150" in still_open(out) and "CR101" not in still_open(out) and "ST150" not in settled(out)[0], "only the cold reader's\n" + out)
write("_state/review/standards-reviewer-r2.json", st)
check(pre()[0] == 0, "back to settled")
e = load("_state/edition.json"); e["sections"][0]["items"][0]["bullets"][1] = old_line + " And they were quizzed again."; save("_state/edition.json", e)
checks()
code, out = pre()
check(code == 1 and "CR101" in still_open(out) and not settled(out), "the restored line has been edited again since: the finding is open again\n" + out)
for f, text in keep.items():
    write(f, text)
shutil.rmtree(rdir); shutil.copytree(kept, rdir)
code, out = pre()
check(code == 0 and not settled(out), out)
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
check(load("_state/run-check.json")["pass"] is False and load("_state/run-check.json")["failed"][0]["what"] == "items not logged as featured", "the failure is not on record")
code, out = script("run_check.py")
import digestlib as dl
rc = load("_state/run-check.json")
check(code == 0 and rc["mode"] == "final" and rc["pass"] is True and rc["date"] == TODAY
      and rc["edition_sha256"] == dl.file_hash(os.path.join(SB, "_state/edition.json")), (out, rc))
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
             "Recruiting Roadshow: could not be fetched (listing failed)", "The Debrief: could not be fetched (listing refused)",
             "Offer Accepted: 1 episode had no transcript", "Building the Talent Machine: 1 episode had no transcript",
             "Lever: Release notes returned 401", "Decisions made (1)", "Skipped as duplicates:** 2 episodes",
             "Carried over:** 1 item", "Gem Newsletter (nothing ever received)", "Last email:"):
    check(want in out, f"missing: {want}\n{out}")
check("Lenny's Podcast 2" not in out and "+2" not in out, "duplicates must not be counted as new")
check(out.index("**Needs you first") < out.index("**New in the library") < out.index("**Decisions made"), "what needs Jamie comes before the library lines")
code, mail = script("health_report.py", "--no-git", "--format", "email")
check(mail.startswith("To: jamie@thereclab.ai\nSubject: Digest report, Version 14, NEEDS ATTENTION\n") and "**" not in mail, mail[:300])
check(before == hashlib.md5(open(os.path.join(SB, "_state/RUN_LOG.tsv"), "rb").read()).hexdigest(), "running the report twice changed the run log")
print(f"NOTE: ({len(out)} characters; the message as it would go to Slack:)")
print("\n".join("NOTE:     | " + l for l in out.rstrip().split("\n")))
EOF

py "health_report: a page with no picks shows its points at the top, by kind when they have kinds, and never \"Picks: none this week\"" <<'EOF'
keep = {f: read(f) for f in ("_state/edition.json", "_state/publish-report.json")}
def report(change):
    ed = json.loads(keep["_state/edition.json"]); change(ed); save("_state/edition.json", ed)
    return script("health_report.py", "--no-git")[1]
check("**Picks:** Listen:" in report(lambda e: None), "with picks, the Picks line as before")
out = report(lambda e: e.__setitem__("picks", []))
check("**At the top:** 3 points." in out and "**Picks:**" not in out and "none this week" not in out, out)
def kinds(e):
    e["picks"] = []
    for p, k in zip(e["opening"]["points"], ("news", "read", "news")):
        p["kind"] = k
out = report(kinds)
check("**At the top:** 3 points (2 news, 1 read)." in out and "**Picks:**" not in out, out)
out = report(lambda e: (e.__setitem__("picks", []), e["opening"].__setitem__("points", e["opening"]["points"][:1])))
check("**At the top:** 1 point." in out, out)
out = report(lambda e: (e.__setitem__("picks", []), e["opening"].__setitem__("points", [])))
check("**At the top:**" not in out and "**Picks:**" not in out and "none this week" not in out and "**In the edition:**" in out, "no picks and no points: neither line\n" + out)
# when the edition file is not today's, the recorded copy speaks
pub = json.loads(keep["_state/publish-report.json"]); pub["picks"] = []; pub["points"] = {"count": 5, "kinds": {"news": 3, "listen": 1, "try": 1}}
save("_state/publish-report.json", pub)
out = report(lambda e: e.__setitem__("run_date", "2026-12-13"))
check("**At the top:** 5 points (3 news, 1 listen, 1 try)." in out and "none this week" not in out, out)
for f, text in keep.items():
    write(f, text)
check("**Picks:** Listen:" in script("health_report.py", "--no-git")[1], "restored")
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
script("log_decision.py", "--problem", "Lever", "Release notes returned 401 again.")
script("log_decision.py", "--blocked", "newsletters", "no newsletters were read this week")
code, out = script("health_report.py", "--no-git")
check("**Status:** Needs attention" in out and "newsletters: no newsletters were read this week" in out, out)
first = out.split("**Needs you first")[1].splitlines()[1]
check(first.startswith("- newsletters: no newsletters were read"), "(review, walkthrough S15) a row logged with --blocked goes first in the list, got: " + first)
for f, text in keep.items():
    write(f, text)
EOF

py "health_report (review, code B1; decision 8): Healthy is earned from the run check, on the edition exactly as it stands" <<'EOF'
files = ("_state/RUN_LOG.tsv", "_state/fetch-summary.json", "_state/edition.json", "_state/run-check.json", "_state/run-events.jsonl")
keep = {f: read(f) for f in files}
rdir = os.path.join(SB, "_state/review"); kept = os.path.join(WORK, "review-b1"); shutil.copytree(rdir, kept)
fs = load("_state/fetch-summary.json")
for sh_ in fs["shows"]:
    sh_.update(status="ok", failed=0, failed_detail=[], more_beyond_feed=False)
save("_state/fetch-summary.json", fs)
write("_state/RUN_LOG.tsv", "".join(l for l in keep["_state/RUN_LOG.tsv"].splitlines(True) if "\tdegraded\t" not in l))
report = lambda: script("health_report.py", "--no-git")[1]
first = lambda out: out.split("**Needs you first")[1].splitlines()[1]
check(script("run_check.py")[0] == 0 and "**Status:** Healthy" in report(), "the starting point: everything passed\n" + report())
# the reviewer's reproduction: change one bullet, and append a run_check event with failed: 3
ed = load("_state/edition.json"); ed["sections"][0]["items"][0]["bullets"][0] += " Changed after every check had passed."
save("_state/edition.json", ed)
open(os.path.join(SB, "_state/run-events.jsonl"), "a").write(json.dumps({"at": TODAY + "T16:00:00", "kind": "run_check", "failed": 3,
     "what": ["items not logged as featured", "check out of date", "public copy not checked"]}) + "\n")
out = report()
check("**Status:** Healthy" not in out and "**Status:** Needs attention" in out and "The edition was changed after the run check last looked at it" in first(out), out)
code, chk = script("run_check.py", "--date", TODAY)
check(code == 1 and chk.count("check out of date") == 2 and "edition changed since it was recorded" in chk, chk)
out = report()
check("**Status:** Needs attention" in out and first(out).startswith("- Run check failed, check out of date"), out)
check("Subject: Digest report, Version 14, NEEDS ATTENTION" in script("health_report.py", "--no-git", "--format", "email")[1], "the email must say so too")
write("_state/edition.json", keep["_state/edition.json"])
# no run check at all today, and then only the check before proposing
os.remove(os.path.join(SB, "_state/run-check.json"))
out = report()
check("**Status:** Needs attention" in out and "The run check did not run today" in first(out), out)
check(script("run_check.py", "--pre")[0] == 0, "pre")
out = report()
check("**Status:** Needs attention" in out and "Only the check before proposing ran" in first(out), out)
# a must written as "MUST", and a file with "issues" in place of "findings"
F = {"id": "CR101", "where": "opening.lead", "line": "x", "code": "R1", "severity": "MUST", "problem": "p", "evidence": "e", "fix": "f"}
for body in ({"findings": [F]}, {"issues": [dict(F, severity="must")]}):
    save("_state/review/cold-reader-r2.json", dict({"reviewer": "cold-reader", "round": 2, "pass": False}, **body))
    check(script("run_check.py")[0] == 1, f"run_check passed a cold reader file with {list(body)[0]} and pass: false")
    out = report()
    check("**Status:** Healthy" not in out and "cold" in out.split("**Needs you first")[1].lower(), out)
shutil.rmtree(rdir); shutil.copytree(kept, rdir)
check(script("run_check.py")[0] == 0 and "**Status:** Healthy" in report(), "put back as it was, it is healthy again\n" + report())
for f, text in keep.items():
    write(f, text)
check(script("run_check.py")[0] == 0, "the sample run's own check")
EOF

py "health_report (review, code S11): with 25 sources a collection and 40 rejected handovers the list of what needs Jamie is still there, under 3,000" <<'EOF'
keep = read("_state/run-report.json")
r = load("_state/run-report.json")
for coll in r["collections"]:
    r["collections"][coll] = {f"A Source With A Fairly Long Name {i:02d}": 2 for i in range(25)}
r["refused_handovers"] = [{"file": f"_state/evidence/items/podcast--refused-{i:02d}.json", "id": None, "source_file": None,
                           "errors": [{"field": "kind", "message": "must be one of podcast, tech"}]} for i in range(40)]
save("_state/run-report.json", r)
code, out = script("health_report.py", "--no-git")
check(len(out) < 3000, f"{len(out)} characters")
check("**Status:** Needs attention" in out and "**Needs you first (" in out and "podcast--refused-00.json" in out
      and "more in _state/run-check.json" in out, out)
check(out.index("**Needs you first") < out.index("**New in the library") and "more sources (" in out, "the library lines must be capped and come after\n" + out)
write("_state/run-report.json", keep)
print(f"NOTE: ({len(out)} characters with 150 sources and 40 rejected handovers; the needs list is kept)")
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
check("selection 39:" in out and "selection 0:" not in out, "(review, walkthrough minor 13) the newest decisions are the ones shown\n" + out)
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
code, out = script("check_summaries.py", "--help")
check(code == 0 and out.startswith("Quality check on the summary blocks") and "transcripts have a summary block" not in out, "(review, walkthrough minor 4) --help must print help, not run the check\n" + out[:300])
check(script("check_summaries.py", "--fixx")[0] == 2, "an option it does not know must not run the default check")
EOF

py "preflight --new-edition (review, walkthrough S9): clears the last edition's working files whatever git thinks; refuses once today's is recorded" <<'EOF'
write("_state/edit-notes.md", "notes"); write("_state/page.txt", "page")
code, out = script("preflight.py", "--new-edition", "--offline")
check(code == 1 and "was recorded today" in out and os.path.exists(os.path.join(SB, "_state/edition.json"))
      and os.path.exists(os.path.join(SB, "_state/review/response-r1.json")), out)
os.remove(os.path.join(SB, "_state/pending-review.json"))            # as on the Sunday after: nothing recorded today
code, out = script("preflight.py", "--new-edition", "--offline")
check(code == 0 and os.listdir(os.path.join(SB, "_state/review")) == [], out)
check(not [f for f in ("edition.json", "edit-notes.md", "page.txt", "public.html") if os.path.exists(os.path.join(SB, "_state", f))], "working files left behind")
check(script("preflight.py", "--new-edition", "--offline")[0] == 0, "a second call with nothing to clear is fine")
EOF

# ------------------------------------------------- the line judge (judge_lines) ---
# One fix round to judge, built fresh for each test in its own folder under
# $WORK: the Version 14 fixture with one wrong figure as the page before the
# fix, the page the editor saved, the reviewers' round 1 files and the editor's
# answers. Nothing here touches the sandbox's own _state/.
cat > "$WORK/judge_case.py" <<'EOF'
def judge_case(name):
    J = os.path.join(WORK, "judge-" + name); R = os.path.join(J, "review")
    shutil.rmtree(J, ignore_errors=True); os.makedirs(R)
    it = lambda e, s, i: e["sections"][s]["items"][i]
    dump = lambda path, data: json.dump(data, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    old = load("tests/fixtures/edition-v14.json")
    it(old, 2, 1)["bullets"][0] = it(old, 2, 1)["bullets"][0].replace("704,000", "740,000")     # a figure the quote check refuses
    new = copy.deepcopy(old)
    new["opening"]["lead"] = "The last digest before Christmas keeps coming back to one question: could you tell a rejected candidate why you said no?"
    new["opening"]["points"][1]["text"] = "He'd use one to hire seasonal hotel staff."           # answers a "should" on the point's text
    new["picks"][0]["why"] = "If you can't find good recruiters, you can grow your own, as Eitan Sheer did."   # answers nothing
    new["picks"][1].update(item=it(new, 1, 2)["id"], why="A different issue altogether, picked in its place.")   # the pick now points elsewhere
    it(new, 0, 0)["bullets"][0] = "Eitan Sheer couldn't hire experienced recruiters, so he trained graduates and built an academy."   # answers a "should"
    it(new, 0, 0)["bullets"][1] = "New recruiters at Applied Intuition's graduate academy spent their first fortnight reading, listening and being quizzed."   # answers the fact-checker's "must"
    it(new, 0, 1)["who"] = "Tom Hacquoil of Pinpoint"                                             # a who line and a meta line
    it(new, 0, 0)["meta"] = "36 minutes"                                                          # are never put to the judge
    del it(new, 0, 2)["bullets"][0]                                                               # a bullet cut ...
    it(new, 0, 2)["bullets"][0] = it(new, 0, 2)["bullets"][0].replace("The firm explains", "Veris Insights explains")   # ... above one reworded
    it(new, 0, 3)["bullets"][2] = "Ask everyone on the interview panel what matters most in the role."   # answers the cold reader's R7 "must" on that line
    it(new, 0, 4)["title"] = it(new, 0, 4)["title"] + ", Updated"                                 # a title is not copy
    it(new, 2, 1)["bullets"][0] = it(new, 2, 1)["bullets"][0].replace("740,000", "704,000").replace("barely moved", "hardly moved")   # answers the quote check's "must"
    dump(os.path.join(R, "edition-r1.json"), old); dump(os.path.join(J, "edition.json"), new)
    def findings(reviewer, *rows):
        dump(os.path.join(R, reviewer + "-r1.json"), {"reviewer": reviewer, "round": 1, "pass": not any(r[3] == "must" for r in rows), "withdrawn": [],
             "findings": [{"id": i, "where": w, "line": l, "code": c, "severity": s, "problem": "p", "evidence": "", "fix": "f"} for i, w, c, s, l in rows]})
    findings("fact-checker", ("FC1", "sections[0].items[0].bullets[1]", "A8", "must", it(old, 0, 0)["bullets"][1]))
    findings("standards-reviewer", ("ST1", "sections[0].items[0].bullets[0]", "E8", "should", ""))
    findings("standalone-reviewer", ("SA1", "opening.points[1].text", "S3", "should", ""))
    findings("cold-reader", ("CR1", it(old, 0, 3)["title"], "R7", "must", it(old, 0, 3)["bullets"][2]),          # R7 alone: the judge settles it
             ("CR2", it(old, 0, 0)["title"], "R7", "must", it(old, 0, 0)["bullets"][1]))                           # R7 on the line the fact-checker's must is on
    dump(os.path.join(R, "scripts-quotes.json"), {"reviewer": "scripts-quotes", "round": 2, "pass": True, "findings": []})   # run again since the fix
    dump(os.path.join(R, "response-r1.json"), {"round": 1, "responses": [
        {"id": "FC1", "action": "fixed", "new": it(new, 0, 0)["bullets"][1], "why": ""}, {"id": "ST1", "action": "fixed", "new": it(new, 0, 0)["bullets"][0], "why": ""},
        {"id": "SA1", "action": "fixed", "new": "", "why": ""}, {"id": "CR1", "action": "fixed", "new": it(new, 0, 3)["bullets"][2], "why": ""},
        {"id": "CR2", "action": "fixed", "new": it(new, 0, 0)["bullets"][1], "why": ""},
        {"id": "Q1", "action": "fixed", "new": it(new, 2, 1)["bullets"][0], "why": ""}]})
    code, out = script("changed_lines.py", os.path.join(R, "edition-r1.json"), os.path.join(J, "edition.json"))
    check(code == 0, out)
    case = {"dir": J, "review": R, "edition": os.path.join(J, "edition.json"), "changed": os.path.join(R, "changed-r1.json"),
            "pairs": os.path.join(R, "pairs-r1.txt"), "key": os.path.join(R, "pairs-r1-key.json"), "judge": os.path.join(R, "judge-r1.json"),
            "restored": os.path.join(R, "restored-r1.json"), "old": old, "new": new, "it": it, "dump": dump, "findings": findings}
    case["prepare"] = lambda: subprocess.run([sys.executable, "scripts/judge_lines.py", case["changed"], "--edition", case["edition"]], cwd=SB, capture_output=True, text=True)
    case["apply"] = lambda *more: subprocess.run([sys.executable, "scripts/judge_lines.py", "--apply", case["judge"], "--edition", case["edition"], *more], cwd=SB, capture_output=True, text=True)
    def verdicts(prefer, **other):
        """The judge prefers the old line ("old") or the new one ("new") everywhere, except the pairs named."""
        key = json.load(open(case["key"], encoding="utf-8"))["pairs"]
        side = lambda row, want: row["old_is"] if want == "old" else ("B" if row["old_is"] == "A" else "A") if want == "new" else want
        rows = [{"pair": p, "clearer": side(row, other.get(p, prefer)), "why": "why " + p} for p, row in key.items() if other.get(p) != "none"]
        dump(case["judge"], {"round": 1, "verdicts": rows})
        return key
    case["verdicts"] = verdicts
    return case
# The eight pairs of the case, by place. P01 the lead, P02 the point, P03 a pick's reason, P04 and P05
# two bullets of one entry, P06 the bullet reworded under a cut one, P07 and P08 two more bullets.
PLACES = {"P01": "opening.lead", "P02": "opening.points[1]", "P03": "picks[0].why", "P04": "sections[0].items[0].bullets[0]", "P05": "sections[0].items[0].bullets[1]",
          "P06": "sections[0].items[2].bullets[0]", "P07": "sections[0].items[3].bullets[2]", "P08": "sections[2].items[1].bullets[0]"}
EOF

py "judge_lines: eight rewritten lines become eight pairs; the file hides which side is old and a rerun writes the same file" <<'EOF'
exec(open(os.path.join(WORK, "judge_case.py")).read())
import digestlib as dl
c = judge_case("blind")
r = c["prepare"]()
check(r.returncode == 0 and r.stdout.count("\n") == 1 and "8 pair(s)" in r.stdout and "pairs-r1.txt" in r.stdout and "3 protected (the new line stays whatever the verdict), 5 the judge may put back" in r.stdout, r.stdout + r.stderr)
text, key = open(c["pairs"], encoding="utf-8").read(), json.load(open(c["key"], encoding="utf-8"))
blocks = re.findall(r"\[(P\d\d)\]\nA: (.+)\nB: (.+)\n\n", text)
check("".join(f"[{p}]\nA: {a}\nB: {b}\n\n" for p, a, b in blocks) == text, "the pairs file holds blocks of an id, A, B and a blank line, and nothing else")
check({p: key["pairs"][p]["where"] for p, _, _ in blocks} == PLACES, {p: row["where"] for p, row in key["pairs"].items()})
for p, a, b in blocks:
    row = key["pairs"][p]
    check({"A": a, "B": b}[row["old_is"]] == row["old"] and {"A": b, "B": a}[row["old_is"]] == row["new"] and row["old"] != row["new"], f"{p}: the key does not match the file")
    check(row["old"] == dl.even(dl.line_at(c["old"], row.get("old_where") or row["where"])) and row["new"] == dl.even(dl.line_at(c["new"], row["where"])),
          f"{p}: the old line must be the line before the fix and the new line the one on the page now")
sides = [key["pairs"][p]["old_is"] for p, _, _ in blocks]
check(sides.count("A") == 4 and sides.count("B") == 4 and sides != sorted(sides), f"the old line must sit under A as often as under B, in no order: {sides}")
check(not re.search(r"(?im)^(old|new|before|after|was|now)\b\s*:", text) and "sections[" not in text and "FC1" not in text, "the file tells the judge something about which line is which")
check([l["where"] for l in key["left_out"]] == ["picks[1].why"], f"a pick that now points at another entry is left out, with the reason: {key['left_out']}")
changed_roles = {x["role"] for x in json.load(open(c["changed"], encoding="utf-8"))}
check({"who", "meta", "title", "link"} <= changed_roles and {row["role"] for row in key["pairs"].values()} == {"lead", "point", "pick", "bullet"},
      f"the who line, the meta line, the title and the moved link all changed, and none is put to the judge: {changed_roles}")
r2 = c["prepare"]()
check(r2.stdout == r.stdout and open(c["pairs"], encoding="utf-8").read() == text and json.load(open(c["key"], encoding="utf-8")) == key, "a rerun must write the same files")
EOF

py "judge_lines: which pairs are protected: by place, by the editor's answer, by the entry's title, and by a script check run again on the page before the fix; a cold reader's R7 alone protects nothing" <<'EOF'
exec(open(os.path.join(WORK, "judge_case.py")).read())
c = judge_case("links")
r = c["prepare"]()
key = json.load(open(c["key"], encoding="utf-8"))
got = {p: (row["must"], sorted(str(f["id"]) for f in row["findings"] if str(f["severity"]).lower() == "must")) for p, row in key["pairs"].items()}
check(got["P05"] == (True, ["CR2", "FC1"]), f"the fact-checker's must, at the line's place and in the editor's answer, beside the cold reader's R7 on the same line: {got['P05']}")
check(got["P07"] == (False, ["CR1"]) and key["pairs"]["P07"]["closes"] == ["CR1"] and key["pairs"]["P05"]["closes"] == ["CR2"],
      f"a cold reader's R7 is linked and recorded, but does not forbid a restore: the judge settles it: {key['pairs']['P07']}")
check(all(row["closes"] == [] for p, row in key["pairs"].items() if p not in ("P05", "P07")) and not any(f["id"] == "CR2" for f in key["pairs"]["P04"]["findings"]),
      "an R7 that names its line stays on that line, and no other pair closes anything")
check(got["P08"][0] is True and "M1" in [f["code"] for f in key["pairs"]["P08"]["findings"]], f"the quote check's must on the page before the fix: {key['pairs']['P08']['findings']}")
check("quote_check was run again on edition-r1.json" in r.stderr and any("quote_check was run again" in n for n in key["notes"]), r.stderr)
check(got["P04"][0] is True and key["pairs"]["P04"]["protected_by"] == ["ST1"] and got["P04"][1] == [], f"a \"should\" from the standards reviewer protects the pair like a must: {key['pairs']['P04']}")
check(not got["P02"][0] and key["pairs"]["P02"]["protected_by"] == [] and "SA1" in [f["id"] for f in key["pairs"]["P02"]["findings"]],
      f"opening.points[1].text is the point opening.points[1], and a \"should\" from the standalone reviewer is linked and protects nothing: {key['pairs']['P02']}")
check(key["pairs"]["P01"]["must"] is False and key["pairs"]["P01"]["findings"] == [] and key["pairs"]["P03"]["must"] is False, f"a pair linked to nothing is must: false: {key['pairs']['P01']} {key['pairs']['P03']}")
check(all(row["must"] == bool(row["protected_by"]) for row in key["pairs"].values()) and key["pairs"]["P05"]["protected_by"] == ["FC1"] and key["pairs"]["P07"]["protected_by"] == [],
      f"\"must\" is true exactly when \"protected_by\" names a finding, and an R7 is never one: {[(p, row['must'], row['protected_by']) for p, row in key['pairs'].items()]}")
check(key["pairs"]["P06"].get("old_where") == "sections[0].items[2].bullets[1]", f"the reworded bullet sat one place lower before the cut: {key['pairs']['P06']}")
# the script files as they stood in round 1 are used as they are, when they are still there
c["dump"](os.path.join(c["review"], "scripts-quotes.json"), {"reviewer": "scripts-quotes", "round": 1, "pass": False, "findings": [
    {"id": "Q1", "where": "sections[2].items[1].bullets[0]", "line": "", "code": "M1", "severity": "MUST", "problem": "p", "evidence": "", "fix": "f"}]})
r = c["prepare"]()
row = json.load(open(c["key"], encoding="utf-8"))["pairs"]["P08"]
check(row["must"] is True and [(f["id"], f["from"]) for f in row["findings"] if f["code"] == "M1"] == [("Q1", "scripts-quotes.json")] and "quote_check was run again" not in r.stderr, (row, r.stderr))
# only the cold reader's R7 is the judge's to settle: any other code from the cold reader, and an R7 from anyone else, still forbids
old_line, title = c["old"]["sections"][0]["items"][3]["bullets"][2], c["old"]["sections"][0]["items"][3]["title"]
P07 = lambda: json.load(open(c["key"], encoding="utf-8"))["pairs"]["P07"]
c["findings"]("cold-reader", ("CR1", title, "R1", "must", old_line)); c["prepare"]()
check(P07()["must"] is True and P07()["closes"] == [], f"a cold reader's R1 is a must like any other: {P07()}")
c["findings"]("cold-reader", ("CR1", title, "r7 ", "MUST", "")); c["prepare"]()
check(P07()["must"] is False and P07()["closes"] == [] and [f["link"] for f in P07()["findings"] if f["id"] == "CR1"] == ["the entry's title"],
      f"an R7 that names only the entry does not forbid a restore, and is not closed by one: it may be about another line: {P07()}")
c["findings"]("cold-reader"); c["findings"]("standards-reviewer", ("ST9", "sections[0].items[3].bullets[2]", "R7", "must", old_line)); c["prepare"]()
check(P07()["must"] is True and P07()["closes"] == [], f"R7 from another reviewer is still a must: {P07()}")
EOF

py "judge_lines --apply: a protected line is never put back (a \"must\", or any finding from the fact-checker, the standards reviewer or a script); one changed for a standalone \"should\", a cold reader's R7 or nothing is; \"same\" and \"the new line is clearer\" change nothing; the check scripts still read the edition" <<'EOF'
exec(open(os.path.join(WORK, "judge_case.py")).read())
import digestlib as dl
c = judge_case("apply"); c["prepare"]()
key = c["verdicts"]("old", P03="new", P06="same")
r = c["apply"]()
check(r.returncode == 0 and "3 old line(s) put back" in r.stdout and "5 new line(s) kept" in r.stdout and "3 where the old line was clearer but the pair is protected" in r.stdout and "(settles CR1)" in r.stdout
      and re.search(r"protected\s+P04\s+sections\[0\]\.items\[0\]\.bullets\[0\]\s+\(by ST1\)", r.stdout), r.stdout + r.stderr)
now, old, new, it = json.load(open(c["edition"], encoding="utf-8")), c["old"], c["new"], c["it"]
res = json.load(open(c["restored"], encoding="utf-8"))
check([x["pair"] for x in res["restored"]] == ["P01", "P02", "P07"] and res["kept"] == 5 and res["blocked_by_must"] == ["P04", "P05", "P08"] and res["skipped"] == [] and res["round"] == 1, res)
check({x["pair"]: x["closes"] for x in res["restored"]} == {"P01": [], "P02": [], "P07": ["CR1"]}, f"the restored line the cold reader's R7 was on closes it: {res['restored']}")
check(all(set(x) == {"pair", "where", "text", "why", "closes"} and x["where"] == PLACES[x["pair"]] and x["text"] == key[x["pair"]]["old"] and x["why"] == "why " + x["pair"] for x in res["restored"]), res["restored"])
check(now["opening"]["points"][1] == old["opening"]["points"][1], f"the point comes back as its own lead, text and item: {now['opening']['points'][1]}")
check(now["opening"]["lead"] == old["opening"]["lead"], "the line changed for nothing goes back, and so did the point changed for the standalone reviewer's should")
for p in ("P04", "P05", "P08"):
    check(dl.line_at(now, PLACES[p]) == dl.line_at(new, PLACES[p]) != key[p]["old"], f"{p} is protected: the new line stays although the judge preferred the old one")
check(it(now, 0, 3)["bullets"][2] == it(old, 0, 3)["bullets"][2], "the line changed for the cold reader's R7 alone goes back when the judge finds it clearer")
check(it(now, 0, 0)["bullets"][1] == it(new, 0, 0)["bullets"][1], "the line with an R7 and the fact-checker's must on it is never put back")
check(now["picks"][0] == new["picks"][0] and it(now, 0, 2)["bullets"] == it(new, 0, 2)["bullets"], "the new line is clearer, or the two are the same: nothing changes")
check(now["picks"][1] == new["picks"][1] and it(now, 0, 4)["title"] == it(new, 0, 4)["title"] and it(now, 0, 1)["who"] == it(new, 0, 1)["who"] and it(now, 0, 0)["meta"] == it(new, 0, 0)["meta"],
      "nothing that was not a pair is touched")
expected = copy.deepcopy(new)
expected["opening"]["points"][1] = old["opening"]["points"][1]; expected["opening"]["lead"] = old["opening"]["lead"]
it(expected, 0, 3)["bullets"][2] = it(old, 0, 3)["bullets"][2]
check(now == expected, "the edition differs from the saved one in exactly the three lines put back")
for name in ("quote_check.py", "page_check.py"):
    out_file = os.path.join(c["dir"], name + ".json")
    code, out = script(name, c["edition"], "--out", out_file)
    got = json.load(open(out_file, encoding="utf-8"))
    check(code in (0, 1) and "Traceback" not in out and "cannot read" not in out and got["edition"]["sha256"] == hashlib.sha256(open(c["edition"], "rb").read()).hexdigest()
          and not [f for f in got["findings"] if f["code"] == "M2" and f["severity"] == "must" and "version" not in f["where"]], f"{name} after the restore: {out[-600:]}")
    if name == "quote_check.py":
        check(code == 0, f"the restored lines are the fixture's own, which pass the quote check: {out[-600:]}")
stamp = open(c["edition"], "rb").read()
r = c["apply"]()
check(r.returncode == 0 and json.load(open(c["restored"], encoding="utf-8")) == res and open(c["edition"], "rb").read() == stamp and "The edition has changed" not in r.stdout,
      f"run twice: nothing more is written and the record stays as it was: {r.stdout}")
# the judge prefers the new line of the R7 pair: nothing changes, and nothing is closed
c = judge_case("r7-new"); c["prepare"]()
c["verdicts"]("new")
r = c["apply"]()
res = json.load(open(c["restored"], encoding="utf-8"))
check(r.returncode == 0 and res["restored"] == [] and res["kept"] == 8 and res["blocked_by_must"] == [] and json.load(open(c["edition"], encoding="utf-8")) == c["new"] and "CR1" not in json.dumps(res),
      f"the new line is clearer: the editor's rewrite stands and the R7 is left to the next cold reader: {res}")
EOF

py "judge_lines (review of 23 December): the judge never undoes a fix to a fact or a standard: a fact-checker's \"should\", a standards \"should\" and a script's finding each protect their pair; a standalone or cold-reader \"should\" does not; a standalone \"must\" does" <<'EOF'
exec(open(os.path.join(WORK, "judge_case.py")).read())
import digestlib as dl
c = judge_case("protect")
old, new, it = c["old"], c["new"], c["it"]
# the fact-checker grades a real inaccuracy in the lead "should"; the page check has a hint on the pick; the cold reader has a "should" on the bullet under the cut one
c["findings"]("fact-checker", ("FC1", "sections[0].items[0].bullets[1]", "A8", "must", it(old, 0, 0)["bullets"][1]), ("FC2", "opening.lead", "A12", "should", ""))
c["findings"]("cold-reader", ("CR1", it(old, 0, 3)["title"], "R7", "must", it(old, 0, 3)["bullets"][2]), ("CR2", it(old, 0, 0)["title"], "R7", "must", it(old, 0, 0)["bullets"][1]),
              ("CR3", it(old, 0, 2)["title"], "R2", "should", it(old, 0, 2)["bullets"][1]))
c["dump"](os.path.join(c["review"], "scripts-page.json"), {"reviewer": "scripts-page", "round": 1, "pass": True, "findings": [
    {"id": "P1", "where": "picks[0].why", "line": "", "code": "E4", "severity": "should", "problem": "p", "evidence": "", "fix": "f"}]})
r = c["prepare"]()
key = json.load(open(c["key"], encoding="utf-8"))["pairs"]
got = {p: (row["must"], row["protected_by"]) for p, row in key.items()}
check(r.returncode == 0 and "5 protected (the new line stays whatever the verdict), 3 the judge may put back" in r.stdout, r.stdout + r.stderr)
check(got["P01"] == (True, ["FC2"]), f"a fact-checker's \"should\": {key['P01']}")
check(got["P04"] == (True, ["ST1"]), f"a standards reviewer's \"should\": {key['P04']}")
check(got["P03"] == (True, ["P1"]) and [f["from"] for f in key["P03"]["findings"]] == ["scripts-page.json"], f"a script's finding, a \"should\" at that: {key['P03']}")
check(got["P08"][0] is True and any(f["code"] == "M1" and f["from"].startswith("scripts-quotes.json") for f in key["P08"]["findings"]), f"the quote check, run again on the page before the fix: {key['P08']}")
check(got["P02"] == (False, []) and [f["id"] for f in key["P02"]["findings"]] == ["SA1"], f"linked only to a standalone \"should\": {key['P02']}")
check(got["P06"] == (False, []) and [(f["id"], f["severity"]) for f in key["P06"]["findings"]] == [("CR3", "should")], f"linked only to a cold reader's \"should\": {key['P06']}")
check(got["P07"] == (False, []) and key["P07"]["closes"] == ["CR1"], f"linked only to a cold reader's R7, as before: {key['P07']}")
c["verdicts"]("old")                                  # the judge finds every old line clearer
r = c["apply"]()
now, res = json.load(open(c["edition"], encoding="utf-8")), json.load(open(c["restored"], encoding="utf-8"))
check(r.returncode == 0 and [x["pair"] for x in res["restored"]] == ["P02", "P06", "P07"] and res["blocked_by_must"] == ["P01", "P03", "P04", "P05", "P08"] and res["kept"] == 5, r.stdout + str(res))
for p, who in (("P01", "the fact-checker's \"should\""), ("P04", "the standards reviewer's \"should\""), ("P03", "the page check's finding"), ("P05", "the fact-checker's \"must\""), ("P08", "the quote check's \"must\"")):
    check(dl.even(dl.line_at(now, PLACES[p])) == key[p]["new"] != key[p]["old"], f"{p} answered {who}: the old line must never come back, although the judge preferred it")
    check(re.search(rf"protected\s+{p}\s", r.stdout), r.stdout)
for p in ("P02", "P06", "P07"):
    check(dl.even(dl.line_at(now, key[p]["where"])) == key[p]["old"], f"{p} is not protected and the judge preferred the old line: it goes back")
# a standalone "must" protects; the same finding as a "should" does not
c = judge_case("protect-standalone")
c["findings"]("standalone-reviewer", ("SA1", "opening.points[1].text", "S1", "must", "")); c["prepare"]()
row = json.load(open(c["key"], encoding="utf-8"))["pairs"]["P02"]
check(row["must"] is True and row["protected_by"] == ["SA1"], f"a standalone \"must\": {row}")
c["findings"]("standalone-reviewer", ("SA1", "opening.points[1].text", "S1", "should", "")); c["prepare"]()
row = json.load(open(c["key"], encoding="utf-8"))["pairs"]["P02"]
check(row["must"] is False and row["protected_by"] == [], f"a standalone \"should\": {row}")
# a key written before protected_by existed still holds its line
k = json.load(open(c["key"], encoding="utf-8"))
for row in k["pairs"].values():
    row.pop("protected_by")
c["dump"](c["key"], k); c["verdicts"]("old")
res = (c["apply"](), json.load(open(c["restored"], encoding="utf-8")))[1]
check(res["blocked_by_must"] == ["P04", "P05", "P08"], f"\"must\": true alone is enough: {res}")
EOF

py "judge_lines --apply: --dry-run leaves the edition untouched; an unknown pair, a missing verdict and an unreadable one are skipped with a message; a line edited since is not overwritten" <<'EOF'
exec(open(os.path.join(WORK, "judge_case.py")).read())
c = judge_case("dry"); c["prepare"]()
c["verdicts"]("old", P03="none", P01="the first one")
j = json.load(open(c["judge"], encoding="utf-8"))
for v in j["verdicts"]:
    if v["pair"] == "P02": v.update(pair=" [p2] ", clearer=f" {v['clearer'].lower()}. ")        # capitals, brackets and white space
j["verdicts"].append({"pair": "P77", "clearer": "A", "why": "no such pair"})
c["dump"](c["judge"], j)
before = open(c["edition"], "rb").read()
r = c["apply"]("--dry-run")
check(r.returncode == 0 and open(c["edition"], "rb").read() == before and not os.path.exists(c["restored"]), "a dry run must write nothing")
check("3 old line(s) would be put back" in r.stdout and all(f"would put back  {p}" in r.stdout for p in ("P02", "P06", "P07")) and "would put back  P04" not in r.stdout and "Dry run" in r.stdout, r.stdout)
for pair, why in (("P77", "not in the key"), ("P03", "no verdict"), ("P01", "not A, B or same")):
    check(re.search(rf"skipped\s+{pair}\s+.*{why}", r.stdout), f"{pair} should be skipped, saying '{why}': {r.stdout}")
e = json.load(open(c["edition"], encoding="utf-8"))
e["sections"][0]["items"][3]["bullets"][2] = "The editor has rewritten this line again since the pairs were made."
c["dump"](c["edition"], e)
r = c["apply"]()
now, res = json.load(open(c["edition"], encoding="utf-8")), json.load(open(c["restored"], encoding="utf-8"))
check(r.returncode == 0 and [x["pair"] for x in res["restored"]] == ["P02", "P06"] and res["kept"] == 6 and res["blocked_by_must"] == ["P04", "P05", "P08"], res)
check(sorted(s["pair"] for s in res["skipped"]) == ["P01", "P03", "P07", "P77"] and any("no longer holds the new line" in s["why"] for s in res["skipped"]), res["skipped"])
check(now["sections"][0]["items"][3]["bullets"][2].startswith("The editor has rewritten") and now["opening"]["points"][1] == c["old"]["opening"]["points"][1], "only a line still as the key has it goes back")
check(now["sections"][0]["items"][2]["bullets"] == c["old"]["sections"][0]["items"][2]["bullets"][1:], "the bullet reworded under a cut one goes back at its new place, and the cut stays cut")
EOF

py "judge_lines: no rewritten line is an empty pairs file and exit 0; a file that cannot be read is exit 2" <<'EOF'
exec(open(os.path.join(WORK, "judge_case.py")).read())
c = judge_case("none")
rows = [x for x in json.load(open(c["changed"], encoding="utf-8")) if x["role"] in ("title", "link", "who", "meta") or x["old"] is None or x["new"] is None]
check(len(rows) >= 5, rows)
c["dump"](c["changed"], rows)
r = c["prepare"]()
check(r.returncode == 0 and "nothing to judge" in r.stdout and r.stdout.count("\n") == 1 and open(c["pairs"]).read() == "" and json.load(open(c["key"]))["pairs"] == {}, r.stdout + r.stderr)
bare = lambda *args: subprocess.run([sys.executable, "scripts/judge_lines.py", *args], cwd=SB, capture_output=True, text=True)
run = lambda *args: bare(*args, "--edition", c["edition"])
check(run(os.path.join(c["review"], "changed-r9.json")).returncode == 2, "a missing changed-lines file")
check(bare(c["changed"], "--edition", os.path.join(c["dir"], "nope.json")).returncode == 2, "a missing edition")
check(run("--apply", c["judge"]).returncode == 2, "a missing judge file")
c["dump"](c["judge"], {"round": 1, "verdict": []})
r = run("--apply", c["judge"])
check(r.returncode == 2 and "verdicts" in r.stderr, r.stderr)
c["dump"](c["judge"], {"round": 1, "verdicts": []}); os.remove(c["key"])
r = run("--apply", c["judge"])
check(r.returncode == 2 and "pairs-r1-key.json" in r.stderr, r.stderr)
check(run().returncode == 2 and run(c["changed"], "--apply", c["judge"]).returncode == 2 and run(c["changed"], "--dry-run").returncode == 2, "one mode at a time")
check(json.load(open(c["edition"], encoding="utf-8")) == c["new"] and not os.path.exists(c["restored"]), "nothing is written on the way out")
EOF

py "judge_lines: a bullet cut above a rewritten one is not taken for its earlier wording; every pair in Jamie's first ten calls counts as one line reworded" <<'EOF'
import judge_lines as jl, digestlib as dl
calls = [x for x in load("tests/fixtures/calls-first-ten.json")["calls"] if x.get("judge") and x.get("better") and x.get("worse")]
check(len(calls) == 7 and all(jl.likeness(x["better"], x["worse"]) >= jl.SAME_LINE for x in calls), [(x["id"], round(jl.likeness(x["better"], x["worse"]), 2)) for x in calls])
b = load("tests/fixtures/edition-v14.json")["sections"][0]["items"][2]["bullets"]
check(all(jl.likeness(x, y) < jl.SAME_LINE for i, x in enumerate(b) for y in b[i + 1:]), "three different bullets of one entry must not look like rewrites of each other")
row = lambda where, old, new, role="bullet", item="X/1.md": {"where": where, "old": old, "new": new, "role": role, "item": item}
reworded = b[1].replace("The firm explains its research", "Veris Insights walks through it")
# as changed_lines.py lists it: the cut bullet is paired, by position, with the rewrite of the bullet below it
pairs, left = jl.rewritten([row("s.bullets[0]", b[0], reworded), row("s.bullets[1]", b[1], None)])
check([(p["where"], p["old"], p["new"]) for p in pairs] == [("s.bullets[0]", " ".join(b[1].split()), " ".join(reworded.split()))], pairs)
pairs, _ = jl.rewritten([row("s.bullets[0]", b[0], "A bullet about something else entirely, written new."), row("s.bullets[1]", b[1], None)])
check(pairs == [], f"a cut bullet and an unrelated new one are not a pair: {pairs}")
pairs, _ = jl.rewritten([row("s.bullets[0]", b[0], "Wholly new words, first."), row("s.bullets[1]", b[1], "Wholly new words, second.")])
check([(p["old"], p["new"]) for p in pairs] == [(b[0], "Wholly new words, first."), (b[1], "Wholly new words, second.")], "with nothing cut or added, each line is paired where it stood, however much it changed")
pairs, left = jl.rewritten([row("picks[0].why", "Old reason.", "New reason.", "pick"), row("picks[0].item", "A/1.md", "B/2.md", "link"),
                            row("sections[0].items[0].title", "Old", "New", "title"), row("opening.lead", "Same  words.", "Same words.", "lead"),
                            row("sections[0].items[0].meta", "36 min", "36 min, starts at 11:44", "meta"), row("sections[0].items[0].who", "A · B", "A of B", "who"),
                            row("opening.ai_point.text", "And in the world of AI, one thing.", "And in the world of AI, another thing.", "ai_point")])
check([p["where"] for p in pairs] == ["opening.ai_point.text"] and [l["where"] for l in left] == ["picks[0].why"], (pairs, left))
# the shared place helpers
e = load("tests/fixtures/edition-v14.json")
check(all(dl.line_at(e, where) == text for where, text, _, _ in dl.iter_texts(e)), "line_at reads every line iter_texts names")
check(dl.line_where("opening.points[2].lead") == "opening.points[2]" and dl.line_where("picks[1]") == "picks[1].why" and dl.where_steps("7 Recruiting Trends") is None
      and dl.where_steps("sections[0].items[2].bullets[1]") == ["sections", 0, "items", 2, "bullets", 1], "place names")
check(dl.set_line(e, "sections[1].items[0].bullets[1]", "A new line.") and e["sections"][1]["items"][0]["bullets"][1] == "A new line."
      and not dl.set_line(e, "sections[1].items[0].bullets[9]", "x") and not dl.set_line(e, "opening.points[0]", "one string for a point")
      and dl.set_line(e, "opening.points[0].text", parts={"lead": "L.", "text": "T."}) and dl.line_at(e, "opening.points[0]") == "L. T.", "set_line")
EOF

# ------------------------------------------------ Jamie's calls (calls_check) ---
# Each test works in its own folder under $WORK, given with --root, so
# _state/calls/ is never written in the sandbox or in the repo. Its
# docs/calls.json is the frozen first ten calls unless the test says "live".
cat > "$WORK/calls_case.py" <<'EOF'
FROZEN_CALLS = os.path.join(SB, "tests", "fixtures", "calls-first-ten.json")
def calls_case(name, calls_file=FROZEN_CALLS):
    root = os.path.join(WORK, "calls-" + name)
    shutil.rmtree(root, ignore_errors=True); os.makedirs(os.path.join(root, "docs"))
    if isinstance(calls_file, str):
        shutil.copy(calls_file, os.path.join(root, "docs", "calls.json"))
    else:
        json.dump(calls_file, open(os.path.join(root, "docs", "calls.json"), "w", encoding="utf-8"))
    out = os.path.join(root, "_state", "calls")
    run = lambda *args: subprocess.run([sys.executable, "scripts/calls_check.py", *args, "--root", root], cwd=SB, capture_output=True, text=True)
    def answers(wrong=(), same=(), standalone=None):
        """A judge file that agrees with Jamie except on the calls named, and a standalone file if asked for."""
        key = json.load(open(os.path.join(out, "pairs-key.json"), encoding="utf-8"))["pairs"]
        other = {"A": "B", "B": "A"}
        rows = [{"pair": p, "clearer": "same" if k["call"] in same else other[k["better_is"]] if k["call"] in wrong else k["better_is"], "why": "w"} for p, k in key.items()]
        json.dump({"round": 1, "verdicts": rows}, open(os.path.join(out, "judge.json"), "w"))
        if standalone is not None:
            lines = json.load(open(os.path.join(out, "winners-key.json"), encoding="utf-8"))["lines"]
            lid = {v["call"]: k for k, v in lines.items()}
            json.dump({"reviewer": "standalone-reviewer", "round": 1, "pass": not any(s == "must" for _, s in standalone), "withdrawn": [],
                       "findings": [{"id": f"SA{n}", "where": lid[call], "line": "", "code": "S1", "severity": sev, "problem": "p", "evidence": "", "fix": "f"}
                                    for n, (call, sev) in enumerate(standalone, 1)]}, open(os.path.join(out, "standalone.json"), "w"))
        elif os.path.exists(os.path.join(out, "standalone.json")):
            os.remove(os.path.join(out, "standalone.json"))
    return root, out, run, answers
EOF

py "calls_check prepare: writes the pairs and the preferred lines, hides Jamie's answer, and a rerun writes the same files" <<'EOF'
exec(open(os.path.join(WORK, "calls_case.py")).read())
root, out, run, answers = calls_case("prepare")
calls = {c["id"]: c for c in json.load(open(FROZEN_CALLS, encoding="utf-8"))["calls"]}
check(list(calls) == ["C%02d" % n for n in range(1, 11)], "the frozen copy holds the first ten calls")
asked = [c for c in calls.values() if c.get("judge") is True and isinstance(c.get("better"), str) and isinstance(c.get("worse"), str)]
check([c["id"] for c in asked] == ["C01", "C02", "C03", "C05", "C06", "C07", "C09"], [c["id"] for c in asked])
r = run("prepare")
steps = r.stdout.splitlines()
check(r.returncode == 0 and len(steps) == 3 and "digest-line-judge" in steps[0] and "pairs.txt" in steps[0] and "judge.json" in steps[0]
      and "digest-standalone-reviewer" in steps[1] and "winners.txt" in steps[1] and "standalone.json" in steps[1]
      and "calls_check.py score" in steps[2], r.stdout + r.stderr)
check(sorted(os.listdir(out)) == ["pairs-key.json", "pairs.txt", "winners-key.json", "winners.txt"], os.listdir(out))
text = open(os.path.join(out, "pairs.txt"), encoding="utf-8").read()
key = json.load(open(os.path.join(out, "pairs-key.json"), encoding="utf-8"))["pairs"]
blocks = re.findall(r"\[(P\d\d)\]\nA: (.+)\nB: (.+)\n\n", text)
check("".join(f"[{p}]\nA: {a}\nB: {b}\n\n" for p, a, b in blocks) == text and [p for p, _, _ in blocks] == list(key), "the same block format the line judge reads in a run, and nothing else")
check(sorted(k["call"] for k in key.values()) == sorted(c["id"] for c in asked), key)
for p, a, b in blocks:
    c, better = calls[key[p]["call"]], key[p]["better_is"]
    check({"A": a, "B": b}[better] == " ".join(c["better"].split()) and {"A": b, "B": a}[better] == " ".join(c["worse"].split()), f"{p}: the key does not match the file")
sides = [k["better_is"] for k in key.values()]
check(abs(sides.count("A") - sides.count("B")) <= 1 and sides != sorted(sides) and sides != sorted(sides, reverse=True), f"his line must sit under A about as often as under B: {sides}")
check(not re.search(r"C\d\d|better|worse|Jamie|picked", text), "the pairs file tells the judge something about which line he preferred")
win = open(os.path.join(out, "winners.txt"), encoding="utf-8").read()
lines = json.load(open(os.path.join(out, "winners-key.json"), encoding="utf-8"))["lines"]
got = re.findall(r"(?m)^\[(L\d\d)\] (.+)$", win)
check("".join(f"[{l}] {t}\n" for l, t in got) == win and len(got) == len(asked), "one '[L01] text' line for each preferred line, as shuffle_bullets.py writes them")
check(all(t == " ".join(calls[lines[l]["call"]]["better"].split()) for l, t in got) and sorted(v["call"] for v in lines.values()) == sorted(c["id"] for c in asked), lines)
check([lines[l]["call"] for l, _ in got] != [c["id"] for c in asked] and not re.search(r"C\d\d", win), "the preferred lines are shuffled and carry no call id")
snap = {n: open(os.path.join(out, n), "rb").read() for n in os.listdir(out)}
for n in ("judge.json", "standalone.json", "result.json"):
    open(os.path.join(out, n), "w").write("{}")
r2 = run("prepare")
check(r2.stdout == r.stdout and {n: open(os.path.join(out, n), "rb").read() for n in os.listdir(out)} == snap, "a rerun writes the same four files, and clears the answers to the earlier ones")
check(not os.path.exists(os.path.join(SB, "_state", "calls")), "with --root, nothing is written to the sandbox's own _state/")
EOF

py "calls_check score: passes when the judge agrees with Jamie on at least 80% of the calls (one miss in 7, two in 13); C02's worse line never; a standalone \"must\" on a preferred line fails; no judge file is exit 2" <<'EOF'
exec(open(os.path.join(WORK, "calls_case.py")).read())
root, out, run, answers = calls_case("score")
check(run("prepare").returncode == 0, "prepare")
r = run("score")
check(r.returncode == 2 and "judge.json is not there" in r.stderr, f"no judge file: {r.returncode} {r.stderr}")
answers()                                                        # a perfect judge, no standalone file
r = run("score")
check(r.returncode == 0 and "PASS: the judge agreed with Jamie on 7 of 7 calls (100%; at least 80% needed, so 1 miss allowed)." in r.stdout
      and "standalone reviewer was not scored" in r.stdout and not os.path.exists(os.path.join(out, "result.json")), r.stdout + r.stderr)
table = [l for l in r.stdout.splitlines() if re.match(r"C\d\d\s", l)]
check(len(table) == 7 and all("Jamie's line" in l and "yes" in l for l in table) and r.stdout.splitlines()[0].startswith("call"), r.stdout)
answers(standalone=[("C05", "should"), ("C01", "should")])       # shoulds on preferred lines do not fail it
r = run("score", "--json")
res = json.load(open(os.path.join(out, "result.json"), encoding="utf-8"))
check(r.returncode == 0 and "PASS: the judge agreed with Jamie on 7 of 7 calls (100%; at least 80% needed, so 1 miss allowed), and the standalone reviewer raised no \"must\" on a line he preferred." in r.stdout, r.stdout)
check(res["pass"] is True and res["agreed"] == res["judged"] == 7 and res["failed"] == [] and res["standalone_scored"] is True
      and (res["agreed_percent"], res["needed_percent"], res["misses_allowed"]) == (100, 80, 1), res)
answers(wrong=["C07"])                                            # one miss is allowed
r = run("score")
check(r.returncode == 0 and "PASS: the judge agreed with Jamie on 6 of 7 calls (85%; at least 80% needed, so 1 miss allowed)" in r.stdout and re.search(r"C07 .*the other line\s+NO", r.stdout), r.stdout)
answers(same=["C02"])                                             # "same" on C02 is a miss, not a preference for the worse line
check(run("score").returncode == 0, "same on C02 counts as the one miss allowed")
answers(wrong=["C07", "C09"])                                     # two misses
r = run("score", "--json")
res = json.load(open(os.path.join(out, "result.json"), encoding="utf-8"))
check(r.returncode == 1 and "FAIL: the judge agreed with Jamie on 5 of 7 calls (71%; at least 80% needed, so 1 miss allowed)." in r.stdout
      and "disagreed with Jamie on 2 calls (C07, C09); 1 allowed, which is 20% of 7 rounded down" in r.stdout and res["pass"] is False and res["agreed"] == 5
      and [c["call"] for c in res["calls"] if not c["agrees"]] == ["C07", "C09"], r.stdout + str(res))
answers(wrong=["C07"], same=["C09"])
check(run("score").returncode == 1, "a miss and a 'same' are two calls not agreed")
answers(wrong=["C02"])                                            # the only miss, but it is C02's worse line
r = run("score")
check(r.returncode == 1 and "preferred the worse line of C02" in r.stdout and "6 of 7" in r.stdout, r.stdout)
answers(standalone=[("C05", "MUST")])                             # a perfect judge, but a must on a line he preferred
r = run("score")
check(r.returncode == 1 and "raised a \"must\" on a line Jamie preferred: C05 S1 (SA1)" in r.stdout and "7 of 7" in r.stdout, r.stdout)
j = json.load(open(os.path.join(out, "judge.json")))             # a verdict missing, one for a pair that is not there, odd capitals
j["verdicts"] = [dict(v, pair=f" [{v['pair'].lower()}] ", clearer=v["clearer"].lower() + " ") for v in j["verdicts"][1:]] + [{"pair": "P55", "clearer": "A"}]
json.dump(j, open(os.path.join(out, "judge.json"), "w")); os.remove(os.path.join(out, "standalone.json"))
r = run("score")
check(r.returncode == 0 and "6 of 7" in r.stdout and "no verdict" in r.stdout and "P55 is not a pair in the key" in r.stdout, r.stdout + r.stderr)
open(os.path.join(out, "judge.json"), "w").write("{not json")
check(run("score").returncode == 2, "a judge file that cannot be read is exit 2")
# the rule as the set grows: 20% of the judged calls, rounded down, may be missed
import calls_check as cc
check([cc.misses_allowed(n) for n in (0, 1, 4, 5, 7, 9, 10, 13, 14, 15, 20)] == [0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 4], [cc.misses_allowed(n) for n in (0, 1, 4, 5, 7, 9, 10, 13, 14, 15, 20)])
made = {"about": "thirteen made-up calls, with a field the script has never seen", "calls": [
    {"id": "C%02d" % n, "date": "2026-12-23", "part": "bullet", "judge": True, "better": f"The clear line of call {n}.", "worse": f"The muddled line of call {n}.",
     "his_words": "w", "lesson": "l", "others": ["a third line"], "also_better": None, "something_new": {"a": 1}} for n in range(1, 14)]}
root, out, run, answers = calls_case("thirteen", made)
check(run("prepare").returncode == 0 and len(json.load(open(os.path.join(out, "pairs-key.json")))["pairs"]) == 13, "prepare on thirteen calls")
answers(wrong=["C05", "C11"])
r = run("score")
check(r.returncode == 0 and "PASS: the judge agreed with Jamie on 11 of 13 calls (84%; at least 80% needed, so 2 misses allowed)." in r.stdout, r.stdout + r.stderr)
answers(wrong=["C05", "C11"], same=["C13"])
r = run("score")
check(r.returncode == 1 and "FAIL: the judge agreed with Jamie on 10 of 13 calls (76%; at least 80% needed, so 2 misses allowed)." in r.stdout
      and "disagreed with Jamie on 3 calls (C05, C11, C13); 2 allowed, which is 20% of 13 rounded down" in r.stdout, r.stdout)
answers(wrong=["C02"])
check(run("score").returncode == 1, "C02's worse line fails it however many misses are allowed")
four = dict(made, calls=made["calls"][:4])
root, out, run, answers = calls_case("four", four)
check(run("prepare").returncode == 0, "prepare on four calls")
answers(wrong=["C03"])
r = run("score")
check(r.returncode == 1 and "3 of 4 calls (75%; at least 80% needed, so no miss allowed)" in r.stdout, f"with four calls one miss is 75%: {r.stdout}")
EOF

py "the live docs/calls.json: every example in the guides marked GOOD or BAD with a call id quotes that call's line; prepare writes one pair for each judged call" <<'EOF'
exec(open(os.path.join(WORK, "calls_case.py")).read())
import calls_check as cc
# the only two checks that read the live file. Neither knows how many calls it holds or which ids
count, faults = cc.example_faults(SB)
check(not faults, "an example in the guides is not as docs/calls.json has it:\n  " + "\n  ".join(faults))
code, out = script("calls_check.py", "examples")
check(code == 0 and f"{count} example(s)" in out, out)
live = load("docs/calls.json")["calls"]
asked = [c for c in live if isinstance(c, dict) and c.get("judge") is True and isinstance(c.get("better"), str) and c["better"].strip()
         and isinstance(c.get("worse"), str) and c["worse"].strip()]
root, out, run, answers = calls_case("live", os.path.join(SB, "docs", "calls.json"))
r = run("prepare")
key = json.load(open(os.path.join(out, "pairs-key.json"), encoding="utf-8"))["pairs"] if r.returncode == 0 else {}
blocks = re.findall(r"\[(P\d+)\]\nA: (.+)\nB: (.+)\n\n", open(os.path.join(out, "pairs.txt"), encoding="utf-8").read()) if r.returncode == 0 else []
check(r.returncode == 0 and len(r.stdout.splitlines()) == 3 and [k["call"] for k in key.values()] == [c["id"] for c in asked] and [p for p, _, _ in blocks] == list(key), r.stdout + r.stderr)
by_id = {c["id"]: c for c in asked}
check(all({"A": a, "B": b}[key[p]["better_is"]] == " ".join(by_id[key[p]["call"]]["better"].split()) and {"A": b, "B": a}[key[p]["better_is"]] == " ".join(by_id[key[p]["call"]]["worse"].split())
          for p, a, b in blocks), "each pair is its call's better and worse line")
check(len(open(os.path.join(out, "winners.txt"), encoding="utf-8").read().splitlines()) == len(asked), "one preferred line for each judged call")
extra = sorted({k for c in live if isinstance(c, dict) for k in c} - {"id", "date", "part", "judge", "better", "worse", "his_words", "lesson", "pair", "fact_note"})
print(f"NOTE: ({count} marked example(s) in the guides, each found in its call; {len(live)} calls in the live file, {len(asked)} put to the judge"
      + (f"; fields the script does not use: {', '.join(extra)}" if extra else "") + ")")
EOF

py "calls_check examples (proof on the frozen calls): no marked example passes; a right one of each kind passes; a wrong one is named with its file and line" <<'EOF'
exec(open(os.path.join(WORK, "calls_case.py")).read())
import calls_check as cc
root = os.path.join(WORK, "calls-examples"); shutil.rmtree(root, ignore_errors=True); os.makedirs(os.path.join(root, "docs"))
shutil.copy(FROZEN_CALLS, os.path.join(root, "docs", "calls.json"))
def guide(name, text):
    open(os.path.join(root, "docs", name), "w", encoding="utf-8").write(text)
guide("STYLE.md", "# STYLE\n\nNo example here is marked with a call. Both stay short (call C10).\n")
check(cc.example_faults(root) == (0, []), "no marked example must pass")
r = subprocess.run([sys.executable, "scripts/calls_check.py", "examples", "--root", root], cwd=SB, capture_output=True, text=True)
check(r.returncode == 0 and "0 example(s)" in r.stdout, r.stdout + r.stderr)
guide("STYLE.md", "\n".join([
    "> GOOD (call C06): \u201cWhen an Italian job platform swapped human screeners for an AI model, the penalty for having an immigrant-sounding name fell by 63%\u201d",   # curly quotes, part of the line
    "> BAD (call C06): \"Somebody's going to tell you AI screening cuts bias,   and that's only half the story.\"",                                                # uneven white space
    "> GOOD (call C02): \"It found \"no relationship\" between the two answers.\"",                                                                                  # quotation marks inside
    "> GOOD (call C09): \"Make sure your interviewers agree ... before you open it.\" and BAD (call C09): \"Before your next role opens\"",                         # words left out; two on a line
    "> GOOD (call C04): \"If you can't find good recruiters, grow your own.\"",                                                                                      # better is null: either pair line
    "> BAD (call C08): \"UK vacancies slipped by 3,000 to 704,000\"", ""]))
guide("REVIEW.md", "- **S1** GOOD (call C01): \"New recruiters at Applied Intuition's graduate academy didn't go near a candidate\"\n")
count, faults = cc.example_faults(root)
check(count == 8 and faults == [], f"eight right examples: {count} {faults}")
guide("REVIEW.md", "\n".join([
    "- GOOD (call C01): \"Nobody goes near a candidate for the first two weeks.\"",                    # the worse line, marked good
    "- BAD (call C06): \"Somebody will tell you AI screening cuts bias\"",                             # reworded
    "- GOOD (call C99): \"A line from a call that does not exist.\"",
    "- BAD (call C02): no quotation here", ""]))
count, faults = cc.example_faults(root)
check(count == 11 and len(faults) == 4 and all("docs/REVIEW.md line" in f for f in faults), f"four wrong examples, each named with its file and line: {faults}")
check("C01" in faults[0] and "\"better\"" in faults[0] and "C06" in faults[1] and "\"worse\"" in faults[1] and "no call C99" in faults[2] and "no quoted example" in faults[3], faults)
r = subprocess.run([sys.executable, "scripts/calls_check.py", "examples", "--root", root], cwd=SB, capture_output=True, text=True)
check(r.returncode == 1 and "4 not as docs/calls.json has them" in r.stdout and "docs/REVIEW.md line 1" in r.stdout, r.stdout + r.stderr)
EOF

echo
echo "$pass passed, $fail failed."
[ "$fail" -eq 0 ]
