#!/usr/bin/env python3
"""
Podcast transcript fetcher (cloud version, November 2026).

Lists a show's newest episodes from YouTube's official RSS feed, gets each new
episode's transcript from TranscriptAPI, and writes one markdown file per
episode into a per-show folder. Re-running skips episodes already saved, so
it's safe to run on a schedule to catch new episodes.

How it knows an episode is already held:
  1. its YouTube video id is on the skip list, _state/skip-ids.txt
  2. its video id is in the header link of a file already saved for the show,
     whatever the video is called now (shows rename episodes on YouTube)
  3. a saved file has exactly the same title, and either names no video or was
     published within three days of this one (the same recording put up again)
  4. a saved file has the same title once the episode number is taken off, was
     published within three days of this one, and
       - both titles carry the same episode number, or
       - only one of them carries a number ("EP 844 What AI..." against "What
         AI...") and the two transcripts turn out to match. This is the one
         case that costs a transcript request before deciding.
A second upload skipped under 3 or 4 is recorded as a `duplicate_skipped`
event and a run log row with both titles and ids, and its id is added to the
skip list, so a wrong skip can be seen and undone by deleting the line.

What it never does, so that no real episode is lost:
  * treat two titles with different episode numbers as one episode ("EP 7 Live
    Q&A" and "EP 8 Live Q&A" are two episodes, whatever else matches)
  * skip a new video because an old one had the same title months ago ("Office
    Hours"): it is fetched, and saved under its own date
  * overwrite a saved file with a different video. If the file name is taken,
    the new episode is saved beside it under a name ending in its video id.

A failing request is made twice at most. A rate limit, a missing key or an
exhausted plan is never retried. An episode that is unavailable for good goes
on the skip list so it is not asked for again.

To make the fetcher take an episode it is skipping, remove its id from
_state/skip-ids.txt. To make it leave one alone for good, add the id there.

The weekly run calls this through scripts/fetch_all.py, which reads the shows
from config/sources.yaml.

Transcripts include a clickable YouTube timecode at the start of every
paragraph, and a new paragraph wherever the captions mark a change of speaker.

Why not yt-dlp any more: YouTube bot-checks cloud addresses, and getting round
that is something this job does not do. The RSS feed is YouTube's own public
"what's new" list for feed readers, and TranscriptAPI is a paid supplier.
Nothing here talks to YouTube's video or caption servers.

Usage (unchanged, so nothing else in the pipeline had to change):
  python3 fetch_transcripts.py "<url>" "<Podcast Name>" [transcripts_root] [min_date] [scan_limit] [--backfill]
  url               the show's YouTube channel or playlist URL from sources.yaml:
                    .../channel/<UC id>/videos (or /streams), .../playlist?list=<id>,
                    or .../user/<name>/videos. A bare @handle is refused: put the
                    channel id in sources.yaml instead.
  transcripts_root  optional destination relative to library/, and it must
                    be "<collection>/transcripts" for one of the six known
                    collections (podcasts, tech, newsletters, reports,
                    news, adhoc). Default: "podcasts/transcripts".
                    Anything else is refused, nothing is written.
  min_date          optional YYYYMMDD cutoff; skips episodes older than this
  scan_limit        how many of the newest episodes to look at, default 10.
                    The feed only ever shows the newest 15, so that is the
                    ceiling.
  --backfill        not available in the cloud version: the feed cannot go
                    further back than 15 episodes. Accepted so old commands do
                    not break, and recorded so the health report sees it.

Needs: network access to www.youtube.com (feeds only) and transcriptapi.com,
with the TranscriptAPI key in the environment's network secrets. No key is read
or printed here; the environment adds it to each request.
"""

import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runlog

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # scripts/ sits one level down
LIBRARY_DIR = os.path.join(BASE_DIR, "library")

FEED_BASE = "https://www.youtube.com/feeds/videos.xml"
TRANSCRIPT_API = "https://transcriptapi.com/api/v2/youtube/transcript"

SCAN_LIMIT = 10      # a weekly run should never have more new episodes than this
SCAN_CEILING = 15    # the RSS feed only ever lists the newest 15 entries
PAUSE = 1.5          # seconds between transcript requests; nothing here is urgent
FRESH_HOURS = 12     # captions can lag a new upload by hours; younger than this
                     # with no transcript is "pending", not a failure
DESC_CAP = 6000      # characters of the episode description kept. It was 1,500,
                     # which cut the chapter list off the end of most episodes.
TEASER_WORDS = 700          # shorter than this is a clip, whatever it is called
MARKED_TEASER_WORDS = 2500  # "trailer" or "preview" in the title only counts
                            # below this: a full episode can be about a job preview
DUP_DAYS = 3         # same title without its episode number, this close in date,
                     # is the same recording uploaded twice
SKIP_FILE = os.path.join(BASE_DIR, "_state", "skip-ids.txt")

# The only collections build_index.py walks. A destination outside them is
# invisible to the rest of the pipeline, so writing there loses the episodes
# silently, which is exactly what happened on 3 Sep 2026.
KNOWN_COLLECTIONS = ("podcasts", "tech", "newsletters", "reports", "news", "adhoc")
TRIES = 2            # a failing request is made twice at most, here or anywhere.
                     # fetch_all.py asks for one, because its sweep at the end of
                     # the fetch is the second
RETRY_WAIT = 20      # seconds before the second try
RETRY_STATUS = (408, 500, 502, 503, 504)   # a blip: worth the second try
NOT_RETRIED = (401, 402, 403, 429)         # a key, a plan or a rate limit: waiting
                                           # is not ours to get round

# Failures that waiting will never fix. Retrying these just burns the run's
# time, so fail fast and say why.
PERMANENT_FAILURES = (
    "video_unavailable",
    "not found or unavailable",
    "this video is private",
    "video unavailable",
    "members-only",
    "sign in to confirm",
)


class DestinationError(ValueError):
    """The destination argument does not name a known collection's transcripts
    folder. Fatal, and nothing is written."""


class ListingError(RuntimeError):
    """The feed could not be read. Transient, usually. Retry before concluding
    the feed is broken."""


class TranscriptError(RuntimeError):
    """TranscriptAPI could not return a transcript."""
    def __init__(self, message, status=None, code=None):
        super().__init__(message)
        self.status, self.code = status, code


def is_permanent(message):
    m = (message or "").lower()
    return any(marker in m for marker in PERMANENT_FAILURES)


def resolve_destination(raw_root):
    """Turn the destination argument into an absolute path, or refuse.

    Must be "<collection>/transcripts" for one of KNOWN_COLLECTIONS, relative
    to library/. Never falls back to the default, because a silent fallback is
    how 177 episodes were misfiled and nobody noticed.
    """
    cleaned = (raw_root or "").strip().strip("/")
    parts = [p for p in cleaned.replace("\\", "/").split("/") if p not in ("", ".")]
    if len(parts) == 2 and parts[0] in KNOWN_COLLECTIONS and parts[1] == "transcripts":
        return os.path.join(LIBRARY_DIR, parts[0], parts[1])
    raise DestinationError(
        f"invalid destination {raw_root!r}. Expected \"<collection>/transcripts\" "
        f"relative to library/, where <collection> is one of: "
        f"{', '.join(KNOWN_COLLECTIONS)} (e.g. \"podcasts/transcripts\"). "
        f"A bare show name is not a destination.")


def _slug(text):
    text = re.sub(r"[^\w\s-]", "", text.lower())
    return re.sub(r"[\s_-]+", "-", text).strip("-")


def slugify(text):
    return _slug(text)[:80]


def rel(path):
    """A path as the rest of the pipeline writes it: relative to the repo."""
    try:
        return os.path.relpath(path, BASE_DIR)
    except ValueError:
        return path


# ---------------------------------------------------------------- listing ---

def feed_url(url):
    """Map a sources.yaml YouTube URL to its official RSS feed."""
    u = urllib.parse.urlparse(url)
    q = urllib.parse.parse_qs(u.query)
    if "list" in q:
        return f"{FEED_BASE}?playlist_id={q['list'][0]}"
    m = re.search(r"/channel/UC([0-9A-Za-z_-]{22})(/streams)?", u.path)
    if m:
        # YouTube keeps hidden per-channel playlists that mirror the tabs:
        # UULF = the Videos tab (no Shorts), UULV = the Live tab. Same lists the
        # old fetcher read, so Shorts never cost a transcript request.
        return f"{FEED_BASE}?playlist_id={'UULV' if m.group(2) else 'UULF'}{m.group(1)}"
    m = re.search(r"/user/([^/]+)", u.path)
    if m:
        return f"{FEED_BASE}?user={m.group(1)}"
    raise ListingError(f"cannot turn {url!r} into a feed. Use the /channel/<UC id>/videos "
                       f"form in config/sources.yaml (a bare @handle has no feed address).")


def _get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": "TheRecLab-digest/1.0 (feed reader)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8")


def list_episodes(url, limit=SCAN_LIMIT):
    """Return [{id, title, date, channel, description}] newest first, from the
    feed. Raises ListingError if the feed could not be read, so an empty list
    means the source really is empty, not that the call broke."""
    try:
        xml = _get(feed_url(url))
    except urllib.error.HTTPError as e:
        raise ListingError(f"feed returned HTTP {e.code}")
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise ListingError(f"feed unreachable: {e}")
    episodes = []
    for entry in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
        vid = re.search(r"<yt:videoId>(.*?)</yt:videoId>", entry)
        if not vid:
            continue
        def grab(pattern):
            m = re.search(pattern, entry, re.S)
            return html.unescape(m.group(1)).strip() if m else ""
        episodes.append({
            "id": vid.group(1),
            "title": grab(r"<title>(.*?)</title>"),
            "date": grab(r"<published>(\d{4}-\d{2}-\d{2})"),
            "published": grab(r"<published>(.*?)</published>"),
            "channel": grab(r"<author>\s*<name>(.*?)</name>"),
            "description": grab(r"<media:description>(.*?)</media:description>"),
        })
    episodes.sort(key=lambda e: e["date"], reverse=True)
    return episodes[:limit] if limit else episodes


def listing_worth_retrying(error):
    """A feed that is unreachable or answers with a server error may be a blip.
    A wrong address, a 404, a 403 or a rate limit will not change by waiting."""
    msg = str(error)
    if "cannot turn" in msg:
        return False
    m = re.search(r"HTTP (\d{3})", msg)
    return (int(m.group(1)) in RETRY_STATUS) if m else True


def list_episodes_with_retry(url, limit=SCAN_LIMIT, attempts=TRIES):
    """List the feed, trying a second time after a blip. Never more than twice."""
    for attempt in range(1, max(1, attempts) + 1):
        try:
            return list_episodes(url, limit)
        except ListingError as e:
            if attempt >= attempts or not listing_worth_retrying(e):
                raise
            print(f"  listing failed ({e}), waiting {RETRY_WAIT}s, then one more try")
            time.sleep(RETRY_WAIT)


# ------------------------------------------------------------- transcript ---

def get_transcript(video_id, attempts=TRIES):
    """Return (segments, length_seconds, language) from TranscriptAPI. A timeout
    (408), a server error or an unreachable host gets a second try. A rate
    limit, a key or plan problem and anything permanent never does."""
    q = urllib.parse.urlencode({"video_url": f"https://www.youtube.com/watch?v={video_id}",
                                "format": "json"})
    for attempt in range(1, max(1, attempts) + 1):
        try:
            d = json.loads(_get(f"{TRANSCRIPT_API}?{q}", timeout=120))
            return d.get("transcript") or [], d.get("length_seconds"), d.get("language", "")
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", "replace")
                info = json.loads(body)
            except Exception:
                info = {}
            if not isinstance(info, dict):
                info = {}
            code = info.get("code") or ""
            detail = info.get("detail") or body[:200] or f"HTTP {e.code}"
            if e.code in RETRY_STATUS and attempt < attempts:
                print(f"    TranscriptAPI HTTP {e.code}, waiting {RETRY_WAIT}s, then one more try")
                time.sleep(RETRY_WAIT)
                continue
            raise TranscriptError(f"{code or 'http_' + str(e.code)}: {detail}", e.code, code)
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if attempt < attempts:
                time.sleep(RETRY_WAIT)
                continue
            raise TranscriptError(f"unreachable: {e}")


def segments_to_paragraphs(segments):
    """Group caption segments into readable paragraphs, each tagged with its
    start second. A new paragraph starts at every '>>' (the captions' mark for a
    change of speaker), at a sentence end past 700 characters, or at a hard cap
    of 1200 characters (captions often lack punctuation)."""
    paras, cur, start, count = [], [], None, 0
    for sg in segments:
        txt = html.unescape(str(sg.get("text", ""))).replace("\n", " ").strip()
        txt = re.sub(r"\[.*?\]", "", txt).strip()        # [Music], [Applause]
        new_speaker = txt.startswith(">>")
        txt = txt.lstrip("> ").strip()
        if new_speaker and cur:
            paras.append((start, " ".join(cur)))
            cur, start, count = [], None, 0
        if not txt:
            continue
        if start is None:
            start = int(float(sg.get("start", 0)))
        cur.append(txt)
        count += len(txt) + 1
        if (count > 700 and txt.endswith((".", "?", "!"))) or count > 1200:
            paras.append((start, " ".join(cur)))
            cur, start, count = [], None, 0
    if cur:
        paras.append((start or 0, " ".join(cur)))
    return paras


def _fmt_ts(secs):
    secs = int(secs or 0)
    h, rem = divmod(secs, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def hours_old(ep):
    """Hours since the feed says the episode was published. Unknown counts as old,
    so a missing timestamp can never hide a real failure."""
    try:
        pub = datetime.fromisoformat(ep.get("published", "").replace("Z", "+00:00"))
        return (datetime.now(pub.tzinfo) - pub).total_seconds() / 3600
    except (ValueError, TypeError):
        return 1e9


# ------------------------------------------------------------ duplicates ---

def read_skip_ids(path=None):
    """{video id: note} from _state/skip-ids.txt. One id per line, '#' starts a
    note. A missing file is an empty list."""
    out = {}
    try:
        lines = open(path or SKIP_FILE, encoding="utf-8").read().splitlines()
    except OSError:
        return out
    for line in lines:
        body, _, note = line.partition("#")
        vid = body.strip()
        if re.fullmatch(r"[0-9A-Za-z_-]{11}", vid):
            out[vid] = note.strip()
    return out


def add_skip_id(vid, note, path=None):
    """Remember an id the fetcher decided not to take, so the decision is made
    once and can be undone by deleting the line."""
    path = path or SKIP_FILE
    if vid in read_skip_ids(path):
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fresh = not os.path.exists(path)
    note = re.sub(r"\s+", " ", note).strip()
    with open(path, "a", encoding="utf-8") as f:
        if fresh:
            f.write("# YouTube video ids the fetcher never saves. One id per line; anything\n"
                    "# after a '#' is a note. Delete a line to let that video be fetched again.\n")
        f.write(f"{vid}  # {note}\n")


EP_NUMBER = re.compile(r"(?i)\b(?:s(?:eason)?\s*\d+\s*[,:]?\s*)?(?:ep|eps|episode)\.?\s*#?\s*(\d+)\b")
LEAD_NUMBER = re.compile(r"^\s*#?(\d+)\s*[:\-|.\u2013\u2014]\s+")


def episode_number(title):
    """The episode number a title carries ("EP 844 ...", "Episode 12: ...",
    "#12 - ..."), or None. Two titles with different numbers are different
    episodes, whatever else about them matches."""
    m = EP_NUMBER.search(title or "") or LEAD_NUMBER.match(title or "")
    return int(m.group(1)) if m else None


def core_title(title):
    """A title with its episode numbering taken off, as a slug, so that
    "EP 844 What AI Is Really Doing" and "What AI Is Really Doing" compare equal."""
    t = EP_NUMBER.sub(" ", title or "")
    t = LEAD_NUMBER.sub(" ", t)
    return _slug(t)


def _header_date(text, filename):
    m = re.search(r"^- \*\*Date:\*\* (\d{4}-\d{2}-\d{2})", text, re.M)
    if m:
        return m.group(1)
    m = re.match(r"(\d{4}-\d{2}-\d{2})-", filename)
    return m.group(1) if m else ""


def _file_video_id(text):
    m = re.search(r"^- \*\*URL:\*\* \S*?[?&]v=([0-9A-Za-z_-]{11})", text, re.M)
    return m.group(1) if m else None


def _seconds(hms):
    n = 0
    for part in hms.split(":"):
        n = n * 60 + int(part)
    return n


def held_episodes(dest_dir, teaser_dir):
    """Everything already saved for a show: one dict per file with its path,
    video id (from the header link), title, episode number, date, length,
    whether it has timecode links and whether it sits in the teaser folder."""
    out = []
    for scan_dir, teaser in ((dest_dir, False), (teaser_dir, True)):
        if not os.path.isdir(scan_dir):
            continue
        for name in sorted(os.listdir(scan_dir)):
            if not name.endswith(".md"):
                continue
            path = os.path.join(scan_dir, name)
            try:
                text = open(path, encoding="utf-8").read()
            except OSError:
                continue
            after = text.split("<!--/SUMMARY-->", 1)[-1]
            head = re.search(r"^# (.+)$", after, re.M)
            stem = re.match(r"(?:\d{4}-\d{2}-\d{2}|0000)-(.*)\.md$", name)
            slug = stem.group(1) if stem else name[:-3]
            title = head.group(1).strip() if head else ""
            dur = re.search(r"^- \*\*Duration:\*\*\s*([\d:]+)", after, re.M)
            number = episode_number(title)
            if number is None:
                number = episode_number(slug.replace("-", " "))
            out.append({"path": path, "file": name, "id": _file_video_id(text), "title": title,
                        "slug": slug, "number": number, "date": _header_date(text, name),
                        "duration": _seconds(dur.group(1)) if dur else None,
                        "timecoded": "&t=" in text, "teaser": teaser})
    return out


def _days_apart(a, b):
    try:
        return abs((datetime.strptime(a, "%Y-%m-%d") - datetime.strptime(b, "%Y-%m-%d")).days)
    except (ValueError, TypeError):
        return None


def find_held(ep, held, skip_ids):
    """Is this feed entry something already held? No network call.

    Returns (verdict, held file or None):
      "skip-list"        its id is in _state/skip-ids.txt
      "same-video"       its id is in a saved file's header link (title may differ)
      "same-title"       a saved file has exactly this title. The caller looks
                         at the two ids and dates before deciding anything
      "same-recording"   both titles carry the SAME episode number, the titles
                         match without it, and the dates are within DUP_DAYS
      "check-recording"  the titles match without their episode number and the
                         dates are within DUP_DAYS, but only one of the two is
                         numbered ("EP 844 What AI..." against "What AI..."). The
                         title cannot settle that, so the transcript decides
      None               new. Two titles with different episode numbers are
                         always different episodes ("EP 7 ..." and "EP 8 ...")
    """
    vid, title = ep.get("id"), ep.get("title") or ep.get("id") or ""
    if vid in skip_ids:
        return "skip-list", None
    for h in held:
        if vid and h["id"] == vid:
            return "same-video", h
    slug, full = slugify(title), _slug(title)

    def nearest_first(files):
        """A show can reuse a title ("Office Hours"): judge against the held
        file closest in date, not whichever sorts first."""
        def gap(h):
            apart = _days_apart(ep.get("date"), h["date"])
            return 10 ** 6 if apart is None else apart
        return sorted(files, key=gap)

    # File names keep 80 characters of the title, so two long titles can
    # share a name without being the same title: compare the whole of both.
    same = [h for h in held if slug and h["slug"] == slug and (not h["title"] or _slug(h["title"]) == full)]
    if same:
        return "same-title", nearest_first(same)[0]
    core, number = core_title(title), episode_number(title)
    if len(core) >= 8 and ep.get("date"):
        for h in nearest_first(held):
            if h["teaser"] or not h["date"]:
                continue        # a clip can share its episode's title; never match on it
            apart = _days_apart(ep["date"], h["date"])
            if apart is None or apart > DUP_DAYS or \
                    core not in (core_title(h["title"]), core_title(h["slug"].replace("-", " "))):
                continue
            if number is not None and h["number"] is not None:
                if number == h["number"]:
                    return "same-recording", h
                continue        # different episode numbers: different episodes
            if number is None and h["number"] is None:
                return "same-title", h          # the same title but for punctuation
            return "check-recording", h
    return None, None


def _shingles(text):
    words = re.findall(r"[a-z0-9']+", text.lower())
    return {tuple(words[i:i + 5]) for i in range(len(words) - 4)}


def same_recording(paragraphs, length, h):
    """Does this transcript match the held file's? Same length to within a few
    seconds (when both are known) and four fifths of the wording in common."""
    try:
        body = open(h["path"], encoding="utf-8").read().split("## Transcript", 1)[-1]
    except OSError:
        return False
    body = re.sub(r"\*\*\[[\d:]+\]\([^)]*\)\*\*", " ", body)
    old, new = _shingles(body), _shingles(" ".join(t for _, t in paragraphs))
    if not old or not new:
        return False
    if length and h.get("duration") and abs(int(length) - h["duration"]) > 5:
        return False
    return len(old & new) >= 0.8 * min(len(old), len(new))


def record_duplicate(show, ep, h, reason):
    """A second upload of a recording already held: record it where it can be
    seen, and remember the id so the decision is made once."""
    title = ep["title"] or ep["id"]
    runlog.record("duplicate_skipped", source=show, new_id=ep["id"], new_title=title,
                  new_date=ep.get("date", ""), held_id=h["id"], held_title=h["title"],
                  held_date=h["date"], held_path=rel(h["path"]), reason=reason)
    add_skip_id(ep["id"], f"{datetime.now():%Y-%m-%d} {show}: \"{title}\" ({ep.get('date', '')}) "
                          f"is a second upload of {h['file']} (video {h['id']})")
    try:
        import digestlib
        digestlib.log_row(show, f"Skipped \"{title}\" (video {ep['id']}, {ep.get('date', '')}) as a "
                          f"second upload of {rel(h['path'])} (video {h['id']}, {h['date']}): {reason}. "
                          f"Its id is now in _state/skip-ids.txt; delete that line if this was a "
                          f"different recording.", severity="decision", phase="1 fetch")
    except Exception:
        pass      # the log is a courtesy here; the event above is the record
    return ("dup", title, f"second upload of {h['file']}")


# ------------------------------------------------------------------ save ---

def fetch_one(ep, dest_dir, min_date=None, held=None, skip_ids=None, attempts=TRIES):
    """Save one episode unless it is already held. Returns (status, title, detail).
    Statuses: saved, teaser, skip (held under this title), dup (held under another
    title or id, or on the skip list), old, upcoming, pending, failed (worth one
    more try), refused (a rate limit or a key or plan problem: not retried),
    gone (unavailable for good), nosubs (no captions)."""
    # Teasers, trailers and short promo clips live in a sibling "_teasers/<Show>"
    # folder that build_index ignores, so they never flag as missing summaries.
    teaser_dir = os.path.join(os.path.dirname(dest_dir), "_teasers", os.path.basename(dest_dir))
    show = os.path.basename(dest_dir)
    title = ep["title"] or ep["id"]
    if held is None:
        held = held_episodes(dest_dir, teaser_dir)
    if skip_ids is None:
        skip_ids = read_skip_ids()

    upgrade_path, check = None, None
    verdict, h = find_held(ep, held, skip_ids)
    if verdict == "skip-list":
        return ("dup", title, "on the skip list, _state/skip-ids.txt")
    if verdict == "same-video":
        if h["timecoded"]:
            if h["slug"] != slugify(title):
                # YouTube shows a new name for a video we hold. Keep our file and
                # its name: the featured log remembers items by that path.
                runlog.record("retitled", source=show, id=ep["id"], path=rel(h["path"]),
                              held_title=h["title"], new_title=title)
                return ("dup", title, f"same video as {h['file']}, renamed on YouTube")
            return ("skip", title, None)
        upgrade_path = h["path"]      # the same video, held without timecode links
    elif verdict == "same-title":
        apart = _days_apart(ep.get("date"), h["date"])
        close = apart is not None and apart <= DUP_DAYS
        if h["id"] and h["id"] != ep["id"]:
            if close:
                return record_duplicate(show, ep, h, f"same title, dates within {DUP_DAYS} days")
            # A new episode under a title the show has used before ("Office
            # Hours"). It is fetched; its file name carries its own date.
            runlog.record("title_reused", source=show, id=ep["id"], title=title,
                          date=ep.get("date", ""), earlier=rel(h["path"]), earlier_id=h["id"])
        elif h["timecoded"]:
            return ("skip", title, None)          # the held file names no video: take it as held
        elif close:
            upgrade_path = h["path"]              # the same episode, held without timecode links
    elif verdict == "same-recording":
        return record_duplicate(show, ep, h, f"same title and episode number, dates within {DUP_DAYS} days")
    elif verdict == "check-recording":
        check = h

    # Date gate before spending a transcript request.
    if min_date and ep["date"] and ep["date"].replace("-", "") < min_date:
        return ("old", title, None)

    try:
        segments, length, lang = get_transcript(ep["id"], attempts)
    except TranscriptError as e:
        if e.code in ("live_not_started", "live_in_progress", "upcoming"):
            return ("upcoming", title, "live stream not aired yet")
        if hours_old(ep) < FRESH_HOURS:
            return ("pending", title, f"released {hours_old(ep):.0f}h ago, captions not ready")
        if is_permanent(str(e)):
            add_skip_id(ep["id"], f"{datetime.now():%Y-%m-%d} {show}: \"{title}\" is unavailable for "
                                  f"good ({str(e)[:80]})")
            return ("gone", title, str(e))
        if e.status in NOT_RETRIED:
            return ("refused", title, str(e))
        return ("failed", title, str(e))
    paragraphs = segments_to_paragraphs(segments)
    if not paragraphs:
        if hours_old(ep) < FRESH_HOURS:
            return ("pending", title, f"released {hours_old(ep):.0f}h ago, captions not ready")
        return ("nosubs", title, "no captions returned")
    if check is not None and same_recording(paragraphs, length, check):
        return record_duplicate(show, ep, check, "same title without the episode number, dates within "
                                f"{DUP_DAYS} days, and the two transcripts match")

    url = f"https://www.youtube.com/watch?v={ep['id']}"
    date = ep["date"]
    fname = f"{date or '0000'}-{slugify(title)}.md"
    wordcount = sum(len(t.split()) for _, t in paragraphs)
    lt = title.lower()
    marked = ("trailer" in lt) or ("preview" in lt) or ("#shorts" in lt)
    is_teaser = wordcount < TEASER_WORDS or (marked and wordcount < MARKED_TEASER_WORDS)
    target_dir = teaser_dir if is_teaser else dest_dir
    os.makedirs(target_dir, exist_ok=True)
    fpath = upgrade_path or os.path.join(target_dir, fname)

    # A file is never overwritten by a different video. If the name is taken by
    # another episode, this one is saved beside it under a name ending in its id.
    if not upgrade_path and os.path.exists(fpath):
        prior_id = _file_video_id(open(fpath, encoding="utf-8").read())
        if prior_id != ep["id"]:
            taken = fpath
            fpath = os.path.join(target_dir, f"{date or '0000'}-{slugify(title)[:68]}-{ep['id']}.md")
            runlog.record("name_clash", source=show, id=ep["id"], title=title,
                          wanted=rel(taken), held_id=prior_id, saved_as=rel(fpath))

    # A rewrite must never destroy hand-written archive work. If this file
    # already exists and carries a SUMMARY block, lift it out first and put it
    # back on top of the fresh transcript.
    preserved_summary = ""
    if os.path.exists(fpath):
        prior = open(fpath, encoding="utf-8").read()
        m = re.search(r"<!--SUMMARY-->.*?<!--/SUMMARY-->", prior, re.S)
        if m:
            preserved_summary = m.group(0) + "\n\n"
            runlog.record("summary_preserved", path=rel(fpath))

    # A record with no date is invisible to every date-based rule. Still save
    # it, never throw work away, but say so.
    if not date:
        runlog.record("missing_date", path=rel(fpath), title=title, url=url)

    duration = _fmt_ts(length) if length else _fmt_ts(segments[-1].get("start", 0) if segments else 0)
    with open(fpath, "w", encoding="utf-8") as f:
        if preserved_summary:
            f.write(preserved_summary)
        f.write(f"# {title}\n\n")
        f.write(f"- **Podcast:** {os.path.basename(dest_dir)}\n")
        f.write(f"- **Channel:** {ep.get('channel', '')}\n")
        f.write(f"- **Date:** {date}\n")
        f.write(f"- **Duration:** {duration}\n")
        f.write(f"- **URL:** {url}\n")
        f.write(f"- **Fetched:** {datetime.now():%Y-%m-%d}\n")
        f.write(f"- **Source:** YouTube captions via TranscriptAPI ({lang})\n\n")
        desc = ep.get("description", "")
        if desc:
            f.write("## Episode description\n\n" + desc[:DESC_CAP] + "\n\n")
        f.write("## Transcript\n\n")
        f.write("Each paragraph starts with a timecode linking to that moment on YouTube. "
                "A new paragraph marks a change of speaker where the captions show one "
                "(speaker names are not available).\n\n")
        for start, text in paragraphs:
            f.write(f"**[{_fmt_ts(start)}]({url}&t={start}s)** {text}\n\n")
    in_teasers = os.path.dirname(fpath) == teaser_dir
    if not in_teasers:
        # run_check uses this to confirm everything saved this run also got
        # summarised. Recorded once the file exists, as a path from the repo root.
        runlog.record("saved", path=rel(fpath), source=show, id=ep["id"], date=date)
    # The new file is now held: a second feed entry for it in the same listing
    # must not fetch it again.
    stem = re.match(r"(?:\d{4}-\d{2}-\d{2}|0000)-(.*)\.md$", os.path.basename(fpath))
    held.append({"path": fpath, "file": os.path.basename(fpath), "id": ep["id"], "title": title,
                 "slug": stem.group(1) if stem else slugify(title), "number": episode_number(title),
                 "date": date, "duration": int(length) if length else None, "timecoded": True,
                 "teaser": in_teasers})
    return (("teaser" if in_teasers else "saved"), title, rel(fpath))


# ------------------------------------------------------------------ show ---

def fetch_show(url, podcast, raw_root="podcasts/transcripts", min_date=None,
               raw_limit=None, backfill=False, attempts=TRIES):
    """Fetch one show from one feed address. Returns a dict describing what
    happened (scripts/fetch_all.py builds its summary from these) and records
    the same facts to _state/run-events.jsonl. Raises DestinationError or
    ListingError, after recording them, for the two failures that stop a show.
    `attempts` is how many times a failing request is made: two here, one when
    fetch_all.py calls, because its sweep at the end is the second try."""
    raw = str(raw_limit) if raw_limit not in (None, "") else str(SCAN_LIMIT)
    # GUARD 1: refuse anything that is not a known collection's transcripts
    # folder. Write nothing, do not fall back to the default.
    try:
        root = resolve_destination(raw_root)
    except DestinationError as e:
        runlog.record("fetch", source=podcast, outcome="bad_destination",
                      destination=raw_root, detail=str(e)[:300])
        raise
    scan_limit = SCAN_CEILING if raw.lower() in ("all", "0") else int(raw)
    # GUARD 2: the feed only goes back 15 episodes. Anything more, including a
    # backfill, is clamped and recorded so the health report can see it.
    clamped = False
    if backfill or scan_limit > SCAN_CEILING or raw.lower() in ("all", "0"):
        clamped = True
        print(f"{podcast}: asked for {raw}{' with --backfill' if backfill else ''}, but the feed "
              f"only lists the newest {SCAN_CEILING}. A deeper backfill needs a different "
              f"source and is a deliberate job, not part of a weekly run.")
        runlog.record("fetch", source=podcast, outcome="scan_limit_clamped",
                      requested=raw, ceiling=SCAN_CEILING, applied=SCAN_CEILING)
        scan_limit = SCAN_CEILING
    dest = os.path.join(root, podcast)
    os.makedirs(dest, exist_ok=True)

    try:
        eps = list_episodes_with_retry(url, scan_limit, attempts)
    except ListingError as e:
        # A failed listing is NOT the same as an empty source.
        runlog.record("fetch", source=podcast, outcome="listing_failed", detail=str(e)[:200])
        raise
    print(f"{podcast}: found {len(eps)} videos")
    if not eps:
        print(f"{podcast}: the feed read cleanly and is genuinely empty. "
              f"Likely a renamed or private channel.")
    teaser_dir = os.path.join(os.path.dirname(dest), "_teasers", os.path.basename(dest))
    held, skip_ids = held_episodes(dest, teaser_dir), read_skip_ids()
    counts, failures, pending, saved, duplicates, teasers = {}, [], [], [], [], []
    for i, ep in enumerate(eps, 1):
        status, title, detail = fetch_one(ep, dest, min_date=min_date, held=held, skip_ids=skip_ids,
                                          attempts=attempts)
        counts[status] = counts.get(status, 0) + 1
        shown = detail if status not in ("saved", "teaser") else None
        print(f"  [{i}/{len(eps)}] {status:6} {title[:60]}" + (f"  ({shown[:80]})" if shown else ""))
        if status == "saved":
            saved.append(detail)
        elif status == "teaser":
            teasers.append(detail)
        elif status == "dup":
            duplicates.append({"title": title[:120], "id": ep["id"], "why": detail})
        elif status == "pending":
            pending.append({"title": title[:120], "id": ep["id"]})
            runlog.record("captions_pending", source=podcast, title=title[:80], id=ep["id"],
                          published=ep.get("published", ""))
        elif status in ("failed", "refused", "gone", "nosubs"):
            failures.append({"title": title[:80], "id": ep["id"], "detail": (detail or "")[:160],
                             "permanent": status == "gone", "retry": status == "failed"})
        if status not in ("skip", "dup", "old", "upcoming"):
            time.sleep(PAUSE)
    # If the listing was full and nothing in it was already held or older than
    # the cutoff, the list ran out before reaching known ground, so there may be
    # more beyond it. (It used to need every episode to SAVE, so one failed
    # transcript switched the warning off.)
    known = counts.get("skip", 0) + counts.get("dup", 0) + counts.get("old", 0)
    hit_limit = bool(scan_limit and len(eps) >= scan_limit and known == 0)
    if hit_limit:
        print(f"{podcast}: WARNING, none of the {len(eps)} listed episodes was already held. "
              f"There may be more past what the feed shows.")
    for fl in failures:
        runlog.record("transcript_failed", source=podcast, **fl)
    outcome = "ok" if eps else "listed_empty"
    runlog.record("fetch", source=podcast, outcome=outcome,
                  saved=len(saved), skipped=counts.get("skip", 0), duplicates=len(duplicates),
                  failed=len(failures), pending=len(pending), destination=raw_root,
                  scan_limit=scan_limit, backfill=backfill, clamped=clamped,
                  more_beyond_limit=hit_limit, hit_limit=hit_limit)
    print(f"Done. {dict(counts)}")
    return {"source": podcast, "url": url, "outcome": outcome, "listed": len(eps),
            "saved": saved, "teasers": teasers, "skipped": counts.get("skip", 0),
            "duplicates": duplicates, "old": counts.get("old", 0),
            "upcoming": counts.get("upcoming", 0), "failed": failures, "pending": pending,
            "hit_limit": hit_limit, "scan_limit": scan_limit, "clamped": clamped}


# ------------------------------------------------------------------ main ---

def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    argv = [a for a in sys.argv[1:] if a != "--backfill"]
    backfill = "--backfill" in sys.argv[1:]
    url, podcast = argv[0], argv[1]
    raw_root = argv[2] if len(argv) > 2 else "podcasts/transcripts"
    min_date = argv[3] if len(argv) > 3 and argv[3] not in ("", "-") else None
    raw = argv[4] if len(argv) > 4 else str(SCAN_LIMIT)
    try:
        fetch_show(url, podcast, raw_root, min_date, raw, backfill)
    except DestinationError as e:
        print(f"{podcast}: REFUSED, {e}")
        sys.exit(3)
    except ListingError as e:
        print(f"{podcast}: LISTING FAILED, retry before assuming it is broken. {e}")
        sys.exit(2)


if __name__ == "__main__":
    main()
