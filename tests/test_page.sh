#!/usr/bin/env bash
# Build the page and the email from tests/fixtures/edition-v14.json into a
# temporary folder and check what comes out. Touches nothing in the repo.
#
#     bash tests/test_page.sh
#
# Exit 0 when every check passes, 1 otherwise. Needs python3 and bs4 only.
set -u
REPO="$(cd "$(dirname "$0")/.." && pwd)"
FIX="$REPO/tests/fixtures/edition-v14.json"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
cd "$REPO" || exit 1

fail=0
step() { # step "<what>" <command...>   runs the command, reports ok or FAILED
  local what="$1"; shift
  if "$@" >"$TMP/step.out" 2>&1; then echo "ok      $what"
  else echo "FAILED  $what"; sed 's/^/        /' "$TMP/step.out"; fail=1; fi
}

step "template and its backup are identical" cmp digest/template.html digest/template.backup.html
step "build_page builds the fixture" python3 scripts/build_page.py "$FIX" --out-dir "$TMP/page"
step "build_email builds from the new page" python3 scripts/build_email.py "$TMP/page/public.html" "$TMP/email" --test
# Frozen copies of two editions built by hand before the rewrite, so these do
# not depend on what digest/published/ holds this week.
step "build_email still builds Version 13" python3 scripts/build_email.py tests/fixtures/published-v13.html "$TMP/v13"
step "build_email still builds Version 14 as first proposed" python3 scripts/build_email.py tests/fixtures/published-v14.html "$TMP/v14"

REPO="$REPO" FIX="$FIX" TMP="$TMP" python3 - <<'PY' || fail=1
import html, json, os, re, subprocess, sys
from html.parser import HTMLParser
from bs4 import BeautifulSoup

REPO, FIX, TMP = os.environ["REPO"], os.environ["FIX"], os.environ["TMP"]
failed = []
def check(what, ok, detail=""):
    print(("ok      " if ok else "FAILED  ") + what + (f"\n        {detail}" if detail and not ok else ""))
    if not ok:
        failed.append(what)
def read(p):
    return open(p, encoding="utf-8").read()

ed = json.load(open(FIX, encoding="utf-8"))
template = read(f"{REPO}/digest/template.html")
private, public = read(f"{TMP}/page/2026-12-21.html"), read(f"{TMP}/page/public.html")
text = read(f"{TMP}/page/page.txt")
items = [it for s in ed["sections"] for it in s["items"]]
bullets = [b for it in items for b in it["bullets"]]

# ---- the page -----------------------------------------------------------------
class Balance(HTMLParser):
    VOID = {"meta", "link", "input", "img", "br", "hr", "path"}
    def __init__(self):
        super().__init__(); self.stack, self.bad = [], []
    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID: self.stack.append(tag)
    def handle_endtag(self, tag):
        if tag in self.VOID: return
        if not self.stack or self.stack[-1] != tag: self.bad.append(f"</{tag}> at {self.getpos()}")
        else: self.stack.pop()
for name, page in (("build", private), ("public", public)):
    b = Balance(); b.feed(page)
    check(f"{name} page: every tag opened is closed, in order", not b.bad and not b.stack, str(b.bad[:3] or b.stack))
    soup = BeautifulSoup(page, "html.parser")
    check(f"{name} page: one html, head and body", all(len(soup.find_all(t)) == 1 for t in ("html", "head", "body")))
    check(f"{name} page: 16 items", len(soup.select("article.item")) == 16, str(len(soup.select("article.item"))))
    picks = [p.get_text() for p in soup.select(".summary ul.picks li .pick")]
    check(f"{name} page: three picks, Listen, Read, Try", picks == ["Listen", "Read", "Try"], str(picks))
    check(f"{name} page: no '{{{{' left", "{{" not in page)
    body = page[page.index("<body"):]
    check(f"{name} page: no em or en dash in the body", "\u2014" not in body and "\u2013" not in body)
    secs = [(s.select_one(".lbl").get_text(), int(s.select_one(".cnt").get_text()), len(s.select("article.item")),
             [("last" in a["class"]) for a in s.select("article.item")]) for s in soup.select("section")]
    check(f"{name} page: four sections in the fixed order", [s[0] for s in secs] == [
        "Recruiting Podcasts", "Recruiting Newsletters", "Recruiting reports, product updates, and more", "AI & Tech Picks"], str(secs))
    check(f"{name} page: each count matches its items (6, 3, 5, 2)", [s[1] for s in secs] == [s[2] for s in secs] == [6, 3, 5, 2])
    check(f"{name} page: only the last item of a section has class 'last'", all(s[3] == [False] * (s[2] - 1) + [True] for s in secs))
    # the furniture: every byte of the template outside the slots is in the page, in order
    pos, intact = 0, True
    for chunk in re.split(r"[ \t]*\{\{[A-Z_]+\}\}\n?", template):
        at = page.find(chunk, pos)
        if at < 0: intact = False; break
        pos = at + len(chunk)
    check(f"{name} page: everything in the template outside the slots is there byte for byte", intact)

check("public page: no Gmail link", "mail.google.com" not in public)
check("build page: Gmail permalinks on the three newsletter items (title, points, pick)",
      private.count("https://mail.google.com/mail/u/0/#all/") == 6, str(private.count("mail.google.com")))
check("the two pages differ only in those links", re.sub(r'href="[^"]*"', "", private) == re.sub(r'href="[^"]*"', "", public))

SUBTITLE = ('<p class="subtitle">A weekly digest of high quality recruiting content, built so you can quickly skim '
            "what's been going on in recruiting, then making it easy to double click on the content that resonates each "
            'week. The sources carefully selected by <a href="https://www.linkedin.com/in/jamiejaylyons/" target="_blank" '
            'rel="noopener">Jamie Jay Lyons</a></p>')
FINE = "By subscribing you agree to receive the weekly digest by email from TheRecLab. Unsubscribe any time."
TOP = f'<p class="fine">{FINE} <a href="/privacy">Privacy policy</a></p>'
BOTTOM = f'<p class="fine">{FINE} <a href="/privacy">Privacy policy</a> &middot; <a href="/terms">Terms</a></p>'
def block(page, start, end):
    i = page.index(start); return page[i:page.index(end, i) + len(end)]
check("subtitle wording is there byte for byte", public.count(SUBTITLE) == 1)
check("top sign-up form and its small print are there byte for byte",
      public.count(TOP) == 1 and block(public, '<div class="topsub">', TOP) == block(template, '<div class="topsub">', TOP))
check("bottom sign-up form and its small print are there byte for byte",
      public.count(BOTTOM) == 1 and block(public, '<div class="signup">', BOTTOM) == block(template, '<div class="signup">', BOTTOM))
check("two sign-up forms", len(re.findall(r"<form[ >]", public)) == 2 and public.count('class="subform"') == 2)
check("canonical tag and Vercel Web Analytics are there",
      '<link rel="canonical" href="https://www.thereclab.ai/digest">' in public
      and '<script defer src="/_vercel/insights/script.js"></script>' in public)
check("no privacy or terms link in the footer line", "/privacy" not in block(public, '<p class="foot">', "</p>"))

soup = BeautifulSoup(public, "html.parser")
check("edition line is derived: Version 14 (21st December 2026)", soup.select_one(".date").get_text() == "Version 14 (21st December 2026)")
check("page title is derived: 21 Dec 2026", soup.title.get_text() == "TheRecLab Weekly Digest \u2014 21 Dec 2026")
srcs = [" ".join(a.select_one(".src").get_text().split()) for a in soup.select("article.item")]
check("display names: PromptMates Live and RecOps Roundup, never the library names",
      "PromptMates Live" in srcs and "RecOps Roundup" in srcs and "PromptMates" not in srcs and "RecOps Collective" not in public)
check("brand credits from config", {"10x Recruiting by Metaview", "Offer Accepted by Ashby", "House of Visionaries by Bond Global"} <= set(srcs)
      and public.count('<span class="brand">') == 3)
check("type markers on section three and news items", {"Indeed · report", "ONS · report", "Bullhorn · report",
      "Greenhouse · launch", "Juicebox · launch", "Ogletree Deakins · news"} <= set(srcs) and "AI For Humans" in srcs)
dates = [a.select_one(".cdate").get_text() for a in soup.select("article.item")]
check("item dates read DD Mon YYYY", all(re.fullmatch(r"\d\d (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{4}", d) for d in dates), str(dates))
check("every bullet is on the page, escaped", all(html.escape(b, quote=False) in public for b in bullets))
check("who and meta lines print where given, and only there",
      len(soup.select("article.item .guest")) == sum(1 for it in items if it["who"])
      and len(soup.select("article.item .meta")) == sum(1 for it in items if it["meta"]))
pts = soup.select(".summary .brief-pts .brief-pt")
check("opening: lead sentence, three points and the AI point, each one link with a bold first sentence",
      soup.select_one(".summary .brief-lead").get_text() == ed["opening"]["lead"] and len(pts) == 4
      and all(len(p.find_all("a")) == 1 and p.a.find("strong") and p.get_text() == p.a.get_text() for p in pts)
      and [p.a.strong.get_text() for p in pts] == [x["lead"] for x in ed["opening"]["points"]] + ["And in the world of AI,"])
check("no 'Jamie says' block when he gave no line", '<div class="jamie">' not in public and "Jamie says" not in public[public.index("<body"):])
check("a dropped item never prints", "Jev" not in public and "Left out" not in public)

# ---- the words-only text --------------------------------------------------------
check("page.txt: words only, no links or tags", "http" not in text and "<" not in text)
check("page.txt: every bullet, in page order", [l[2:] for l in text.splitlines() if l.startswith("* ")][4:] == bullets)
order = [text.index(x) for x in ("THIS WEEK IN THE WORLD OF RECRUITING", "STANDOUT CONTENT FROM THIS WEEK", "RECRUITING PODCASTS (6)", "AI & TECH PICKS (2)")]
check("page.txt: opening, picks, then the entries", order == sorted(order))
check("page.txt: source line, title, who and meta for an entry",
      "10x Recruiting by Metaview · 17 Dec 2026\nHow to Build an Elite Recruiting Team From Scratch\n"
      "Eitan Sheer · Former head of talent @ Applied Intuition\n36 min, interviews start at 11:44\n* " in text)

# ---- the email --------------------------------------------------------------------
eh, et = read(f"{TMP}/email.html"), read(f"{TMP}/email.txt")
th, tt = read(f"{TMP}/email-test.html"), read(f"{TMP}/email-test.txt")
esoup = BeautifulSoup(eh, "html.parser")
check("email: every bullet in the HTML and in the plain text", all(html.escape(b) in eh and b in et for b in bullets))
points = [f'{p["lead"]} {p["text"]}' for p in ed["opening"]["points"]] + [ed["opening"]["ai_point"]["text"]]
check("email: lead sentence, every opening point and every pick reason",
      all(x in et and x in esoup.get_text() for x in [ed["opening"]["lead"]] + points + [p["why"] for p in ed["picks"]]))
check("email: opening points are links with a bold first sentence",
      all(f'<strong style="color:#1a1a1a;">{html.escape(p["lead"])}</strong>' in eh for p in ed["opening"]["points"]))
check("email: who and meta lines", all((it["who"] or "") in et and html.escape(it["who"] or "") in eh
      and (it["meta"] or "") in et and html.escape(it["meta"] or "") in eh for it in items))
hrefs = [a["href"] for a in esoup.find_all("a")]
TRACK = re.compile(r"[?&](utm_|mc_cid|mc_eid|fbclid|gclid|igshid|_hsenc|_hsmi|mkt_tok)", re.I)
check("email: no tracking parameter on any link", not [h for h in hrefs if TRACK.search(h)] and not TRACK.search(et))
check("email: no image, script, form or stylesheet (nothing that could track)", not esoup.find_all(["img", "script", "form", "link", "style", "iframe"]))
fixed = {"https://www.linkedin.com/in/jamiejaylyons/", "https://thereclab.ai/digest/subscriber", "{{{RESEND_UNSUBSCRIBE_URL}}}", "https://thereclab.ai/privacy"}
check("email: every link goes straight to a page on the digest, or is one of the four fixed links",
      set(hrefs) - fixed == {it["url"] for it in items} and "mail.google.com" not in eh)
check("email: 'View this edition on the web' goes to /digest/subscriber",
      esoup.find("a", string="View this edition on the web")["href"] == "https://thereclab.ai/digest/subscriber")
check("email: the unsubscribe token is kept, once in each part", eh.count("{{{RESEND_UNSUBSCRIBE_URL}}}") == 1 and et.count("{{{RESEND_UNSUBSCRIBE_URL}}}") == 1)
check("email: sender identity footer from config", "is sent by Jamie Jay Lyons, trading as TheRecLab, International House, 64 Nile Street, London, N1 7SR." in et
      and "You are receiving this because you subscribed at thereclab.ai/digest." in esoup.get_text())
check("email: table layout, inline styles only", len(esoup.find_all("table")) >= 2 and 'class="' not in eh)
check("email: no em or en dash", not re.search("[\u2014\u2013]", eh + et))
check("email --test: token replaced by https://thereclab.ai/digest and nothing else changed",
      "RESEND_UNSUBSCRIBE_URL" not in th + tt and th == eh.replace("{{{RESEND_UNSUBSCRIBE_URL}}}", "https://thereclab.ai/digest")
      and tt == et.replace("{{{RESEND_UNSUBSCRIBE_URL}}}", "https://thereclab.ai/digest"))
out = subprocess.run(["python3", f"{REPO}/scripts/build_email.py", f"{TMP}/page/public.html", f"{TMP}/again", "--test"], capture_output=True, text=True).stdout
check("email --test: prints the path and sha256 of each test copy", len(re.findall(r"again-test\.(html|txt)\s+sha256 [0-9a-f]{64}", out)) == 2, out)

r = subprocess.run(["python3", f"{REPO}/scripts/build_email.py", f"{TMP}/page/2026-12-21.html", f"{TMP}/private"], capture_output=True, text=True)
check("email: refuses the build copy, which has Gmail links", r.returncode == 1 and "Gmail links" in r.stderr and not os.path.exists(f"{TMP}/private.html"), r.stderr)

open(f"{TMP}/capitals.html", "w", encoding="utf-8").write(public.replace("https://www.lukeeaton.com", "https://MAIL.Google.com/mail/u/0/#all/abc"))
r = subprocess.run(["python3", f"{REPO}/scripts/build_email.py", f"{TMP}/capitals.html", f"{TMP}/capitals-out"], capture_output=True, text=True)
check("email: refuses a Gmail link however it is capitalised (code review M-c)",
      r.returncode == 1 and "Gmail links" in r.stderr and not os.path.exists(f"{TMP}/capitals-out.html") and not os.path.exists(f"{TMP}/capitals-out.txt"), r.stderr)

# older editions still build: same items, same bullets, five standouts
for name in ("v13", "v14"):
    page = read(f"{REPO}/tests/fixtures/published-{name}.html")
    ps, es = BeautifulSoup(page, "html.parser"), BeautifulSoup(read(f"{TMP}/{name}.html"), "html.parser")
    txt = read(f"{TMP}/{name}.txt")
    lis = [" ".join(li.get_text(" ", strip=True).split()) for li in ps.select("ul.pts li")]
    check(f"email from the older edition {name}: every item, every bullet, five standouts",
          len(es.find_all("ul")) == len(ps.select("article.item")) and all(b in txt for b in lis)
          and len(ps.select(".summary ul li")) == 5 and all(li.select_one(".why").get_text() in txt for li in ps.select(".summary ul li")))
    check(f"email from the older edition {name}: brief carried over", all(p.get_text(" ", strip=True)[-60:] in txt for p in ps.select(".summary .brief-text")))

# ---- what the build refuses, and what it derives -------------------------------------
def build(change, *args):
    e = json.loads(json.dumps(ed)); change(e)
    path = f"{TMP}/case.json"; json.dump(e, open(path, "w", encoding="utf-8"))
    out = f"{TMP}/case"; subprocess.run(["rm", "-rf", out])
    r = subprocess.run(["python3", f"{REPO}/scripts/build_page.py", path, "--out-dir", out, *args], capture_output=True, text=True)
    return r, out
def refuses(what, change, expect):
    r, out = build(change)
    check(f"refused: {what}", r.returncode == 1 and expect in r.stderr and not os.path.exists(out), r.stderr[-300:])
first = lambda e: e["sections"][0]["items"][0]
refuses("unknown section label", lambda e: e["sections"][0].update(label="Podcasts"), "unknown section label")
refuses("four bullets", lambda e: first(e)["bullets"].append("One too many."), "the most is 3")
refuses("no bullets", lambda e: first(e).update(bullets=[]), "needs one to 3 bullets")
refuses("a pick whose item is not on the page", lambda e: e["picks"][0].update(item=e["dropped"][0]["id"]), "is not the id of an item on the page")
refuses("an opening point whose item is not on the page", lambda e: e["opening"]["points"][0].update(item="nope"), "opening.points[0].item")
refuses("missing url", lambda e: first(e).pop("url"), "url: missing or not a web address")
refuses("a Gmail link as the public url", lambda e: first(e).update(url="https://mail.google.com/mail/u/0/#all/abc"), "a Gmail link only works for Jamie")
refuses("a Gmail link as the public url, written in capitals (code review M-c)", lambda e: first(e).update(url="https://Mail.Google.com/mail/u/0/#all/abc"), "a Gmail link only works for Jamie")
refuses("a tracking parameter on a url", lambda e: first(e).update(url=first(e)["url"] + "&utm_source=x"), "tracking parameter")
refuses("a private_url that is not a Gmail permalink", lambda e: first(e).update(private_url="https://example.com/x"), "private_url")
refuses("a date that is not a date", lambda e: first(e).update(date="17 Dec 2026"), "date: must be YYYY-MM-DD")
refuses("the same id twice", lambda e: e["sections"][1]["items"][0].update(id=first(e)["id"]), "is already on the page")
refuses("the page name typed as the source", lambda e: e["sections"][0]["items"][4].update(source="PromptMates Live"), "Write the library name 'PromptMates'")
refuses("unknown kind", lambda e: first(e).update(kind="webinar"), "unknown kind")
def more_points(e, n):
    """Bring the opening to n points, each linked to an entry on the page."""
    ids = [it["id"] for s in e["sections"] for it in s["items"]]
    while len(e["opening"]["points"]) < n:
        k = len(e["opening"]["points"])
        e["opening"]["points"].append({"lead": f"Point {k + 1} says something plain.", "text": "And a little more about it.", "item": ids[k]})
refuses("six opening points", lambda e: (more_points(e, 6), e.update(picks=[])), "6 points, the most is 5")
refuses("four opening points and three picks, seven together", lambda e: more_points(e, 4), "the most is 6 together")
refuses("an AI point that does not open 'And in the world of AI,'", lambda e: e["opening"]["ai_point"].update(text="Meanwhile in AI, something."), "must open with")
refuses("two picks with the same label", lambda e: e["picks"][1].update(label="Listen"), "there are two 'Listen' picks")
refuses("an unknown pick label", lambda e: e["picks"][1].update(label="Watch"), "unknown pick label")
refuses("four picks", lambda e: e["picks"].append({"label": "Try", "item": first(e)["id"], "why": "x"}), "the most is 3")
refuses("an unfilled placeholder in a bullet", lambda e: first(e)["bullets"].__setitem__(0, "{{point one}}"), "unfilled placeholder")
refuses("a missing title", lambda e: first(e).update(title=""), "title: missing")
refuses("a version that is not a number", lambda e: e.update(version="14"), "version: must be a whole number")
refuses("a run date that is not a date", lambda e: e.update(run_date="20/12/2026"), "run_date: must be YYYY-MM-DD")
refuses("something written as Jamie that is not text", lambda e: e.update(jamie_says={"text": "hi"}), "jamie_says")

def jamie(e): e["jamie_says"] = "First line, with <b>marks</b> & all.\n\nSecond paragraph \u2014 with his own dash."
r, out = build(jamie)
page = read(f"{out}/public.html") if r.returncode == 0 else ""
check("'Jamie says' prints his words, escaped, as two paragraphs, between the opening and the picks",
      page.count('<div class="jamie">') == 1 and '<p class="jamie-label">Jamie says</p>' in page
      and '<p class="jamie-text">First line, with &lt;b&gt;marks&lt;/b&gt; &amp; all.</p>' in page
      and '<p class="jamie-text">Second paragraph \u2014 with his own dash.</p>' in page
      and page.find('class="brief-pts"') < page.find('<div class="jamie">') < page.find('<h2 class="sh">'), r.stderr)
subprocess.run(["python3", f"{REPO}/scripts/build_email.py", f"{out}/public.html", f"{TMP}/jamie"], capture_output=True)
jh, jt = read(f"{TMP}/jamie.html"), read(f"{TMP}/jamie.txt")
check("email carries 'Jamie says' exactly as he wrote it, his dash included (code review M-d)",
      "Jamie says\nFirst line, with <b>marks</b> & all.\nSecond paragraph \u2014 with his own dash.\n" in jt
      and "First line, with &lt;b&gt;marks&lt;/b&gt; &amp; all." in jh and ">Second paragraph \u2014 with his own dash.</p>" in jh
      and ">Jamie says</p>" in jh and "\x00" not in jh + jt)

# code review M-e: the build must not refuse what the page check allows
r, out = build(lambda e: e["opening"]["ai_point"].update(item=None))
page = read(f"{out}/public.html") if r.returncode == 0 else ""
ai = BeautifulSoup(page, "html.parser").select_one(".brief-ai")
check("an AI point with no entry to link to builds, and prints without a link",
      r.returncode == 0 and ai is not None and ai.find("a") is None and ai.find("strong").get_text() == "And in the world of AI,"
      and ai.get_text().startswith("And in the world of AI, OpenAI's Skydive"), r.stderr)
subprocess.run(["python3", f"{REPO}/scripts/build_email.py", f"{out}/public.html", f"{TMP}/nolink"], capture_output=True)
check("... and the email carries it, also without a link",
      ed["opening"]["ai_point"]["text"] in read(f"{TMP}/nolink.txt")
      and '<strong style="color:#1a1a1a;">And in the world of AI,</strong> OpenAI' in read(f"{TMP}/nolink.html"))
r = subprocess.run(["python3", f"{REPO}/scripts/build_page.py", f"{TMP}/no-such-file.json", "--out-dir", f"{TMP}/none"], capture_output=True, text=True)
open(f"{TMP}/broken.json", "w").write('{"version": 14, broken')
r2 = subprocess.run(["python3", f"{REPO}/scripts/build_page.py", f"{TMP}/broken.json", "--out-dir", f"{TMP}/none"], capture_output=True, text=True)
check("an edition file that is missing or not JSON: exit 2, as the check scripts do, nothing written",
      r.returncode == 2 and r2.returncode == 2 and "not valid JSON" in r2.stderr and not os.path.exists(f"{TMP}/none"), r.stderr + r2.stderr)

def wide(e): more_points(e, 5); e["picks"] = []
r, out = build(wide)
page = read(f"{out}/public.html") if r.returncode == 0 else ""
sw = BeautifulSoup(page, "html.parser")
check("five opening points and no picks builds: six lines in the opening with the AI point, and no 'Standout content' heading",
      r.returncode == 0 and len(sw.select(".summary .brief-pts .brief-pt")) == 6 and not sw.select("h2.sh")
      and not sw.select("ul.picks") and "Standout content" not in page[page.index("<body"):] and "{{" not in page, r.stderr)
r = subprocess.run(["python3", f"{REPO}/scripts/build_email.py", f"{out}/public.html", f"{TMP}/wide"], capture_output=True, text=True)
wt = read(f"{TMP}/wide.txt") if r.returncode == 0 else ""
check("... and the email carries all five points and the AI point, with no standout heading",
      r.returncode == 0 and "opening points: 6" in r.stdout and "standouts: 0" in r.stdout
      and all(f"* Point {k} says something plain. And a little more about it." in wt for k in (4, 5))
      and "Standout content" not in wt and "Standout content" not in read(f"{TMP}/wide.html"), r.stdout + r.stderr)
r, out = build(lambda e: (more_points(e, 5), e.update(picks=e["picks"][:1])))
check("five opening points and one pick builds (six together)", r.returncode == 0 and os.path.exists(f"{out}/public.html"), r.stderr)

def thin(e):
    e["sections"][1]["items"] = []; e["sections"][3]["items"] = []
    keep = {it["id"] for s in e["sections"] for it in s["items"]}
    e["opening"] = None; e["picks"] = [p for p in e["picks"] if p["item"] in keep][:1]
    e["sections"][2]["items"][0]["date"] = "2026-12"; e["run_date"] = "2027-01-02"; e["version"] = 15
r, out = build(thin)
ok = r.returncode == 0 and os.path.exists(f"{out}/2027-01-04.html")
page = read(f"{out}/public.html") if ok else ""
s2 = BeautifulSoup(page, "html.parser")
check("a thin week: empty sections dropped, no opening label, one pick, month-only date, Monday derived",
      ok and [x.get_text() for x in s2.select(".lbl")] == ["Recruiting Podcasts", "Recruiting reports, product updates, and more"]
      and "brief-label\"" not in page[page.index("<body"):] and len(s2.select("ul.picks li")) == 1
      and s2.select("section")[1].select_one(".cdate").get_text() == "Dec 2026"
      and s2.select_one(".date").get_text() == "Version 15 (4th January 2027)" and "{{" not in page, r.stderr)
r, out = build(lambda e: (e["picks"].reverse(), e["sections"].reverse()))
s3 = BeautifulSoup(read(f"{out}/public.html"), "html.parser") if r.returncode == 0 else BeautifulSoup("", "html.parser")
check("sections and picks come out in the fixed order whatever order the data has",
      [x.get_text() for x in s3.select(".pick")] == ["Listen", "Read", "Try"] and [x.get_text() for x in s3.select(".lbl")][0] == "Recruiting Podcasts")
def nasty(e): first(e).update(title='A <script>alert(1)</script> & "B"', who="X <i>y</i>", meta="1 < 2")
r, out = build(nasty)
page = read(f"{out}/public.html") if r.returncode == 0 else ""
check("text from the data is HTML-escaped", "A &lt;script&gt;alert(1)&lt;/script&gt; &amp; \"B\"</a>" in page and "X &lt;i&gt;y&lt;/i&gt;" in page and "1 &lt; 2" in page and "<script>alert" not in page)
r = subprocess.run(["python3", f"{REPO}/scripts/build_page.py", FIX, "--check"], capture_output=True, text=True)
check("--check validates and writes nothing", r.returncode == 0 and "valid" in r.stdout)

# ---- the default paths, in a copy of the repo so the real build file is left alone -----
import shutil
copy = f"{TMP}/repo"
os.makedirs(f"{copy}/digest/builds"); os.makedirs(f"{copy}/_state")
shutil.copytree(f"{REPO}/scripts", f"{copy}/scripts", ignore=shutil.ignore_patterns("__pycache__"))
shutil.copytree(f"{REPO}/config", f"{copy}/config")
shutil.copy(f"{REPO}/digest/template.html", f"{copy}/digest/template.html")
open(f"{copy}/digest/builds/2026-12-14.html", "w").write("last week's build")
shutil.copy(FIX, f"{copy}/_state/edition.json")
r = subprocess.run(["python3", f"{copy}/scripts/build_page.py", f"{copy}/_state/edition.json", "--text"], capture_output=True, text=True, cwd=TMP)
check("--text (the review step) writes only _state/page.txt and leaves last week's build alone",
      r.returncode == 0 and read(f"{copy}/_state/page.txt") == text and sorted(os.listdir(f"{copy}/_state")) == ["edition.json", "page.txt"]
      and os.listdir(f"{copy}/digest/builds") == ["2026-12-14.html"], r.stdout + r.stderr + str(os.listdir(f"{copy}/_state")))
os.remove(f"{copy}/_state/page.txt")
r = subprocess.run(["python3", f"{copy}/scripts/build_page.py", f"{copy}/_state/edition.json"], capture_output=True, text=True, cwd=TMP)
events = read(f"{copy}/_state/run-events.jsonl") if os.path.exists(f"{copy}/_state/run-events.jsonl") else ""
check("default paths: digest/builds/<monday>.html, _state/public.html and _state/page.txt, the same bytes as with --out-dir",
      r.returncode == 0 and read(f"{copy}/digest/builds/2026-12-21.html") == private and read(f"{copy}/_state/public.html") == public
      and read(f"{copy}/_state/page.txt") == text and "build:  digest/builds/2026-12-21.html" in r.stdout
      and "public: _state/public.html" in r.stdout, r.stdout + r.stderr)
check("default paths: last week's build file is removed, and the build is recorded in run-events.jsonl",
      os.listdir(f"{copy}/digest/builds") == ["2026-12-21.html"] and '"kind": "build"' in events and '"version": 14' in events, events)
open(f"{copy}/digest/template.html", "w").write(template.replace("{{PICKS}}", ""))
r = subprocess.run(["python3", f"{copy}/scripts/build_page.py", f"{copy}/_state/edition.json"], capture_output=True, text=True)
check("a template with a slot missing is refused", r.returncode != 0 and "slot missing or repeated: PICKS" in r.stderr, r.stderr)

# Topics at the top, from Version 15: the page and the email name and link every source.
ed = json.load(open(FIX)); ed["version"] = 15; ed["picks"] = []
its = [i for sec in ed["sections"] for i in sec["items"]]
ed["opening"] = {"lead": None, "ai_point": None, "points": [
    {"lead": "Topic one.", "text": "Both sides of it.", "items": [its[0]["id"], its[-1]["id"]]},
    {"lead": "Topic two.", "text": "What is said.", "items": [its[1]["id"], its[2]["id"]]}]}
json.dump(ed, open(f"{TMP}/topics.json", "w"))
r = subprocess.run([sys.executable, "scripts/build_page.py", f"{TMP}/topics.json", "--out-dir", f"{TMP}/topics"], capture_output=True, text=True, cwd=REPO)
page = open(f"{TMP}/topics/public.html").read() if r.returncode == 0 else ""
sp = BeautifulSoup(page, "html.parser")
links = [a["href"] for a in sp.select(".summary .brief-pt .brief-src a")]
want = [its[0]["url"], its[-1]["url"], its[1]["url"], its[2]["url"]]
check("topics: the page has the new label, two topics and a link to each entry", links == want
      and "What's being talked about this week" in page and "in the world of recruiting" not in page, r.stderr + str(links))
r = subprocess.run([sys.executable, "scripts/build_email.py", f"{TMP}/topics/public.html", f"{TMP}/topics-email"], capture_output=True, text=True, cwd=REPO)
mail = open(f"{TMP}/topics-email.html").read() if r.returncode == 0 else ""
words = open(f"{TMP}/topics-email.txt").read() if r.returncode == 0 else ""
check("topics: the email carries them with every link, in both forms",
      all(html.escape(u) in mail and u in words for u in want) and "Topic one." in mail and "Topic two." in words, r.stderr)

sys.path.insert(0, f"{REPO}/scripts")
import datetime, digestlib as dl
d = datetime.date
check("edition date: the Monday after a Sunday run, with the right ordinal",
      [dl.ordinal_date(dl.monday_for(x)) for x in (d(2026, 12, 20), d(2026, 12, 27), d(2027, 1, 31), d(2027, 2, 21), d(2027, 3, 7), d(2027, 4, 11))]
      == ["21st December 2026", "28th December 2026", "1st February 2027", "22nd February 2027", "8th March 2027", "12th April 2027"])

print(f"\n{'ALL CHECKS PASSED' if not failed else str(len(failed)) + ' CHECK(S) FAILED'}")
sys.exit(1 if failed else 0)
PY

if [ "$fail" -ne 0 ]; then echo "tests/test_page.sh: FAILED"; exit 1; fi
echo "tests/test_page.sh: passed"
