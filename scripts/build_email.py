#!/usr/bin/env python3
"""
Turn a digest page into the newsletter: email-safe HTML (table layout, inline
styles, every section open) and a plain text part.

    python3 scripts/build_email.py <page.html> <out_prefix> [--test]

Writes <out_prefix>.html and <out_prefix>.txt. Both carry the
{{{RESEND_UNSUBSCRIBE_URL}}} token, which only a Resend broadcast fills in.

    --test   also write <out_prefix>-test.html and <out_prefix>-test.txt, the
             copies for a test send, with that token replaced by
             https://thereclab.ai/digest, and print each file's path and sha256.

The email is built FROM the page it is given, so build it from the page Jamie
approved and his edits are carried through.

It reads both page shapes: the one scripts/build_page.py writes (opening lead
and however many points the page has, optional "Jamie says", up to three picks
or none, entries with a who line, a meta line and bullets; a point's "kind" in
the edition data is never on the page, so it never reaches the email) and the older editions kept in digest/published/ (two
paragraph brief or labelled points, five standouts, grouped launch blocks).

The email tracks nothing: links go straight to each page, there is no tracking
parameter, no image and no link rewriting. Do not add any.
"""
import argparse, hashlib, html, os, re, sys

from bs4 import BeautifulSoup

COR="#b3411f"; DARK="#1a1a1a"; TXT="#33302b"; MUT="#8a7f70"; BODY="#4a453d"; LINE="#e7e1d6"; BAR="#242b38"; FONT="Arial,Helvetica,sans-serif"
UNSUB_TOKEN="{{{RESEND_UNSUBSCRIBE_URL}}}"
TEST_UNSUB="https://thereclab.ai/digest"
WEB_VIEW="https://thereclab.ai/digest/subscriber"
JAMIE_SLOT="\x00JAMIE SAYS\x00"   # stands in for his words while the rest is tidied
TRACKING=re.compile(r"[?&](utm_[a-z]+|mc_cid|mc_eid|fbclid|gclid|igshid|_hsenc|_hsmi|mkt_tok)=", re.I)

def _tidy(t):
    """Close up whitespace that sits before punctuation, and collapse runs."""
    t = re.sub(r"\s+([,.;:!?])(?!\d)", r"\1", t)  # keep the space before decimals like .42
    return re.sub(r"\s{2,}", " ", t).strip()

def _plain(el):
    """The words of an element exactly as written, white space closed up."""
    return " ".join(el.get_text().split()) if el else ""

def esc(s): return html.escape(s or "", quote=True)

def business():
    """Sender identity for the footer, read from config/config.yaml (business:).
    A plain line reader, so this script needs no YAML package."""
    out={"legal_name":"","postal_address":"","privacy_url":"https://thereclab.ai/privacy","email_notice":""}
    path=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"config","config.yaml")
    try:
        inside=False
        for line in open(path,encoding="utf-8"):
            if re.match(r"^business:\s*$",line): inside=True; continue
            if inside and re.match(r"^\S",line): break
            m=re.match(r"^\s+(legal_name|postal_address|privacy_url|email_notice):\s*(.*?)\s*(#.*)?$",line) if inside else None
            if m: out[m.group(1)]=m.group(2).strip().strip('"').strip("'")
    except OSError:
        pass
    return out


# ---- reading the page --------------------------------------------------------
def read_page(src):
    """Everything the email needs from the page, as plain data."""
    raw=open(src,encoding="utf-8").read()
    if "mail.google.com" in raw.lower():
        # Gmail permalinks only open for Jamie. They are in his build copy
        # (digest/builds/), never in the public page the email is built from.
        sys.exit(f"build_email: {src} has Gmail links in it, so it is the build copy, not the public page. "
                 "Nothing was written. Build the email from the public page.")
    soup=BeautifulSoup(raw,"html.parser")
    # A page written by build_page.py. Older editions take the paths they always took.
    new=bool(soup.select_one(".summary .brief-pts, .summary .brief-lead, .summary .jamie, "
                             ".summary ul.picks, article.item .meta")) or "Built by scripts/build_page.py" in raw
    p={"new":new}
    kicker=soup.select_one(".kicker"); date=soup.select_one(".date")
    if not kicker or not date:
        sys.exit(f"build_email: {src} is not a digest page (no header found)")
    p["kicker"]=kicker.get_text(strip=True)
    p["date"]=date.get_text(strip=True)
    sub=soup.select_one(".subtitle")
    p["sub_html"]="".join(str(c) for c in sub.children) if sub else ""

    bl=soup.select_one(".summary .brief-label")
    p["brief_label"]=bl.get_text(strip=True) if bl else ""
    # Older editions: up to two paragraphs, the recruiting news then a separate
    # one opening "And in the world of AI,". Keep every one, in order.
    paras=[b.get_text(" ", strip=True) for b in soup.select(".summary .brief-text")]
    p["brief_paras"]=[b for b in paras if b]
    # Version 14 as first published: <p class="brief-text brief-pt"> lines, each
    # a bold <strong> label followed by a link to its item.
    labelled=[]
    for bp in soup.select(".summary .brief-text.brief-pt"):
        st=bp.find("strong"); la=bp.find("a")
        label=st.get_text(" ", strip=True) if st else ""
        href=la.get("href","") if la else ""
        whole=bp.get_text(" ", strip=True).lstrip("\u2022").replace("\xa0"," ").strip()
        body=whole[len(label):].strip() if label and whole.startswith(label) else whole
        if body: labelled.append((label, href, _tidy(body)))
    p["labelled"]=labelled
    # The page build_page.py writes: an optional lead sentence, then points whose
    # bold first sentence and text sit together inside one link to the item.
    le=soup.select_one(".summary .brief-lead")
    p["lead"]=_plain(le)
    points=[]
    for bp in soup.select(".summary .brief-pts .brief-pt"):
        # A topic (Version 15 on) ends in a line of links to the entries it covers.
        srcs=[]; se=bp.select_one(".brief-src")
        if se:
            for a in se.find_all("a"):
                note=a.next_sibling if isinstance(a.next_sibling, str) else ""
                srcs.append((_plain(a), a.get("href",""), note.strip().strip(",").strip()))
            se.extract()
        st=bp.find("strong"); la=bp.find("a")
        first=_plain(st); whole=_plain(bp)
        rest=whole[len(first):].strip() if first and whole.startswith(first) else whole
        if whole: points.append((first, la.get("href","") if la else "", rest, srcs))
    p["points"]=points
    je=soup.select_one(".summary .jamie")
    jl=je.select_one(".jamie-label") if je else None
    p["jamie_label"]=_plain(jl) or "Jamie says"
    p["jamie"]=[t for t in (_plain(x) for x in je.select(".jamie-text"))  if t] if je else []

    sh=soup.select_one(".summary h2.sh")
    p["standout_heading"]=sh.get_text(" ", strip=True) if sh else "Standout content from this week"
    standouts=[]
    for li in soup.select(".summary ul li"):
        a=li.find("a")
        if not a: continue
        href=a.get("href","")
        atext=a.get_text(" ", strip=True)
        pick_el=li.select_one(".pick")
        pick=pick_el.get_text(" ", strip=True) if pick_el else ""
        # WHY: prefer the dedicated .why span; fall back to body text after the title
        why_el=li.select_one(".why")
        if why_el:
            why=_plain(why_el) if new else why_el.get_text(" ", strip=True)
        else:
            body=li.select_one(".body")
            btext=(body.get_text(" ", strip=True) if body else li.get_text(" ", strip=True))
            why=btext[len(atext):].lstrip(" ,").strip()
        standouts.append((pick, href, atext, why))
    p["standouts"]=standouts

    sections=[]
    for sec in soup.select("section"):
        lbl_el=sec.select_one("summary.sec .lbl")
        if not lbl_el: continue
        label=lbl_el.decode_contents()  # keep &amp; entities
        items=[]
        for art in sec.select("article.item"):
            src_el=art.select_one(".src")
            src_txt=src_el.decode_contents() if src_el else ""  # keeps brand span
            cdate=art.select_one(".cdate").get_text(strip=True) if art.select_one(".cdate") else ""
            a=art.select_one("a.ttl")
            if a:
                href=a.get("href",""); title=a.get_text(" ", strip=True)
            else:
                vg=art.select_one(".vgroup-title")
                href=""; title=vg.get_text(" ", strip=True) if vg else ""
            g=art.select_one(".guest")
            guest=g.get_text(" ", strip=True) if g else ""
            meta=_plain(art.select_one(".meta"))
            # A pitch paragraph was trialled on Version 14 and dropped. Still read,
            # so a page that has one builds as it did.
            pe=art.select_one("p.pitch")
            pitch=_tidy(pe.get_text(" ", strip=True)) if pe else ""
            bullets=[]
            for bli in art.select("ul.pts li"):
                ba=bli.find("a")
                # Older pages: get_text(" ") joins child nodes with a space, which
                # puts a space before the punctuation that follows a
                # <span class="rt"> release name in a grouped vendor block, so
                # those are tidied. A new page's bullet is one run of text and
                # is taken exactly as written.
                text=_plain(bli) if new else _tidy(bli.get_text(" ", strip=True))
                bullets.append((text, ba.get("href","") if ba else ""))
            items.append((src_txt, cdate, href, title, guest, bullets, pitch, meta))
        sections.append((label, items))
    p["sections"]=sections
    return p


# ---- the email ---------------------------------------------------------------
def build(p, biz):
    """Returns (html, text) for the page data from read_page()."""
    new=p["new"]
    identity="You are receiving this because you subscribed at thereclab.ai/digest."
    notice=biz["email_notice"]
    notice_html=""
    if notice:
        notice_html=(f'<p style="margin:0 0 18px;padding:10px 12px;background-color:#f3ede2;font-family:{FONT};font-size:13px;color:{BODY};line-height:1.5;">'
                     f'{esc(notice)} <a href="{esc(biz["privacy_url"])}" style="color:{COR};">Privacy policy</a></p>')
        print("NOTE: this email carries the one-off notice from config/config.yaml (business.email_notice). "
              "Clear it after this send.", file=sys.stderr)
    if biz["legal_name"] and biz["postal_address"]:
        identity=f"TheRecLab Weekly Digest is sent by {biz['legal_name']}, {biz['postal_address']}. "+identity
    else:
        print("WARNING: config/config.yaml has no business legal_name or postal_address, so the "
              "email footer does not say who sends it. Fill both in before a send.", file=sys.stderr)
    kicker=p["kicker"]; date=p["date"]; sub_html=p["sub_html"]
    brief_label=p["brief_label"]; standout_heading=p["standout_heading"]
    standouts=p["standouts"]; sections=p["sections"]
    brief_paras=p["brief_paras"]; brief_points=p["labelled"]; points=p["points"]; lead=p["lead"]

    if brief_points:
        brief_paras=[(l+" "+t).strip() for l,_,t in brief_points]
    theme="\n\n".join(brief_paras)
    if brief_points:
        theme="\n".join(f"* {(l+' ') if l else ''}{t}{(' '+h) if h else ''}" for l,h,t in brief_points)

    LABELS=("Try this:", "Good to know:", "Take away:", "Worth knowing:")
    def bullet_li(bt, bh):
        for lab in LABELS:
            if bt.startswith(lab) and not bh and not new:
                return f'<li style="margin:0 0 5px;"><strong style="color:{DARK};">{esc(lab)}</strong>{esc(bt[len(lab):])}</li>'
        if bh:
            return f'<li style="margin:0 0 5px;"><a href="{esc(bh)}" style="color:{BODY};text-decoration:none;">{esc(bt)}</a></li>'
        return f'<li style="margin:0 0 5px;">{esc(bt)}</li>'
    def item_html(src_txt, cdate, href, title, guest, bullets, pitch="", meta=""):
        # src_txt may contain a <span class="brand">by X</span>; strip class, keep muted
        st=src_txt.replace('<span class="brand">','<span style="color:#9a8f70;font-weight:normal;">')
        b="".join(bullet_li(bt,bh) for bt,bh in bullets)
        gh=f'<p style="margin:4px 0 0;font-family:{FONT};font-size:13px;font-style:italic;color:{MUT};">{esc(guest)}</p>' if guest else ""
        mh=f'<p style="margin:3px 0 0;font-family:{FONT};font-size:12px;color:#9a8f80;line-height:1.45;">{esc(meta)}</p>' if meta else ""
        if href:
            title_html=f'<a href="{esc(href)}" style="font-family:{FONT};font-size:18px;font-weight:bold;color:{DARK};text-decoration:none;line-height:1.3;">{esc(title)}</a>'
        else:
            title_html=f'<p style="margin:0;font-family:{FONT};font-size:18px;font-weight:bold;color:{DARK};line-height:1.3;">{esc(title)}</p>'
        return (f'<tr><td style="padding:16px 20px 14px;border-bottom:1px solid {LINE};">'
                f'<p style="margin:0 0 3px;font-family:{FONT};font-size:12px;font-weight:bold;color:{COR};text-transform:uppercase;letter-spacing:1px;">{st} <span style="color:{MUT};font-weight:normal;">&middot; {esc(cdate)}</span></p>'
                f'{title_html}'
                f'{gh}{mh}'
                + (f'<p style="margin:9px 0 0;font-family:{FONT};font-size:14px;color:{BODY};line-height:1.5;">{esc(pitch)}</p>' if pitch else '')
                + (f'<ul style="margin:9px 0 0;padding-left:20px;color:{BODY};font-family:{FONT};font-size:14px;line-height:1.5;">{b}</ul>' if bullets else '')
                + '</td></tr>')

    def bar(label):
        return (f'<tr><td bgcolor="{BAR}" style="background-color:{BAR};color:#f3ede2;font-family:{FONT};font-size:11px;font-weight:bold;letter-spacing:2px;text-transform:uppercase;padding:11px 20px;">{label}</td></tr>')

    so_html="".join(
        f'<p style="margin:0 0 12px;font-family:{FONT};font-size:14px;line-height:1.5;color:{BODY};">'
        + (f'<span style="font-family:{FONT};font-size:11px;font-weight:bold;letter-spacing:1px;text-transform:uppercase;color:{COR};">{esc(pick)}</span><br>' if pick else '')
        + f'<a href="{esc(href)}" style="color:{DARK};text-decoration:none;font-weight:bold;">{esc(atext)}</a>'
        + (f'<br><span style="color:{BODY};">{esc(why)}</span>' if why else '') + '</p>'
        for pick, href, atext, why in standouts)

    sect_html="".join(bar(lbl)+"".join(item_html(*it) for it in items) for lbl,items in sections)

    def point_table(rows):
        """Bulleted rows, as a table so the bullet and its text line up in every client."""
        def row(i, inner):
            pad=0 if i==len(rows)-1 else 8
            cell=f'font-family:{FONT};font-size:14px;color:{BODY};line-height:1.55;padding:0 0 {pad}px;'
            return (f'<tr><td valign="top" width="16" style="width:16px;{cell}color:{COR};">&bull;</td>'
                    f'<td valign="top" style="{cell}">{inner}</td></tr>')
        return ('<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 18px;">'
                + "".join(row(i,r) for i,r in enumerate(rows)) + '</table>')

    # one <p> per brief paragraph; the last keeps the wider gap before the standouts
    brief_html="\n".join(
        f'<p style="margin:0 0 {18 if i==len(brief_paras)-1 else 10}px;font-family:{FONT};font-size:14px;color:{BODY};line-height:1.55;">{esc(b)}</p>'
        for i,b in enumerate(brief_paras))
    if brief_points:
        def labelled_row(label, href, t):
            lab=f'<strong style="color:{DARK};">{esc(label)}</strong> ' if label else ''
            txt=(f'<a href="{esc(href)}" style="color:{BODY};text-decoration:none;">{esc(t)}</a>' if href else esc(t))
            return lab+txt
        brief_html=point_table([labelled_row(*bp) for bp in brief_points])

    label_html=f'<p style="margin:0 0 6px;font-family:{FONT};font-size:11px;font-weight:bold;letter-spacing:1px;text-transform:uppercase;color:{DARK};">{esc(brief_label)}</p>'
    heading_html=f'<p style="margin:0 0 12px;font-family:{FONT};font-size:11px;font-weight:bold;letter-spacing:1px;text-transform:uppercase;color:{COR};">{esc(standout_heading)}</p>'
    jamie_html=""
    if new:
        # The whole point is one link in the text colour, bold first sentence included.
        def point_row(first, href, rest, srcs):
            inner=(f'<strong style="color:{DARK};">{esc(first)}</strong> ' if first else '')+esc(rest)
            if href: inner=f'<a href="{esc(href)}" style="color:{BODY};text-decoration:none;">{inner}</a>'
            if srcs:
                inner+=f'<br><span style="font-size:13px;color:{MUT};">'+", ".join(
                    f'<a href="{esc(h)}" style="color:{COR};text-decoration:none;">{esc(n)}</a>'+(f' {esc(w)}' if w else '')
                    for n,h,w in srcs)+'</span>'
            return inner
        lead_html=(f'<p style="margin:0 0 {10 if points else 18}px;font-family:{FONT};font-size:15px;color:{DARK};line-height:1.5;">{esc(lead)}</p>' if lead else '')
        brief_html=lead_html+(point_table([point_row(*pt) for pt in points]) if points else '')
        if not (lead or points): label_html=""
        if not standouts: heading_html=""
        if p["jamie"]:
            jp="".join(f'<p style="margin:{0 if i==0 else 8}px 0 0;font-family:{FONT};font-size:14px;color:{TXT};line-height:1.55;">{esc(t)}</p>' for i,t in enumerate(p["jamie"]))
            jamie_html=('<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 18px;"><tr>'
                        f'<td style="padding:11px 14px;background-color:#f3ede2;border-left:3px solid {COR};">'
                        f'<p style="margin:0 0 4px;font-family:{FONT};font-size:11px;font-weight:bold;letter-spacing:1px;text-transform:uppercase;color:{COR};">{esc(p["jamie_label"])}</p>'
                        f'{jp}</td></tr></table>\n')

    email=f'''<!DOCTYPE html>
<html><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><meta http-equiv="X-UA-Compatible" content="IE=edge"><title>{esc(kicker)}</title></head>
<body style="margin:0;padding:0;background-color:#efe9df;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#efe9df" style="background-color:#efe9df;">
<tr><td align="center" style="padding:24px 12px;">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px;max-width:600px;background-color:#fbfaf7;">
<tr><td style="padding:32px 20px 20px;border-bottom:2px solid #1a1a1a;">
<p style="margin:0;font-family:{FONT};font-size:26px;font-weight:bold;color:{DARK};line-height:1.15;">{esc(kicker)}</p>
<p style="margin:10px 0 0;font-family:{FONT};font-size:12px;letter-spacing:1px;text-transform:uppercase;color:#9a8f80;">{esc(date)}</p>
<p style="margin:14px 0 0;font-family:{FONT};font-size:14px;font-style:italic;color:{MUT};line-height:1.5;">{sub_html}</p>
</td></tr>
<tr><td style="padding:22px 20px 8px;">
{notice_html}
{label_html}
{brief_html}
{JAMIE_SLOT if jamie_html else ""}{heading_html}
{so_html}
</td></tr>
{sect_html}
<tr><td style="padding:20px;">
<p style="margin:0;font-family:{FONT};font-size:12px;color:#b0a695;line-height:1.55;">While sources are carefully selected by <a href="https://www.linkedin.com/in/jamiejaylyons/" style="color:#b0a695;text-decoration:underline;">Jamie Jay Lyons</a>, descriptions are generated by Claude. Reply any time with sources you think we should add.</p>
<p style="margin:14px 0 0;font-family:{FONT};font-size:12px;color:#b0a695;"><a href="{WEB_VIEW}" style="color:{COR};text-decoration:none;font-weight:bold;">View this edition on the web</a> &nbsp;&middot;&nbsp; <a href="{UNSUB_TOKEN}" style="color:#b0a695;text-decoration:underline;">Unsubscribe</a> &nbsp;&middot;&nbsp; <a href="{esc(biz['privacy_url'])}" style="color:#b0a695;text-decoration:underline;">Privacy policy</a></p>
<p style="margin:10px 0 0;font-family:{FONT};font-size:11px;color:#b0a695;line-height:1.5;">{esc(identity)}</p>
</td></tr>
</table></td></tr></table></body></html>'''

    # plain text
    # Comma, not a dash. The digest voice bans em and en dashes, and the later
    # safety pass used to swap the dash for a comma while leaving its spaces,
    # producing "TheRecLab Weekly Digest ,  Version 2" in the plain text header.
    lines=[f"{kicker}, {date}", ""]+([notice+" Privacy policy: "+biz["privacy_url"], ""] if notice else [])
    if new:
        if lead or points:
            lines.append(brief_label)
            if lead: lines+=[lead, ""]
            lines+=[f"* {(f+' ') if f else ''}{r}{(' '+h) if h else ''}"+"".join(f"\n    {n}{(' '+w) if w else ''}: {u}" for n,u,w in srcs) for f,h,r,srcs in points]
            lines.append("")
        if p["jamie"]:
            lines+=[p["jamie_label"], JAMIE_SLOT, ""]
        if standouts: lines+=[standout_heading, ""]
    else:
        lines+=[brief_label, theme, "", standout_heading, ""]
    for pick, href, atext, why in standouts:
        lines.append(f"{pick.upper()+': ' if pick else ''}{atext}".strip())
        if why: lines.append(why)
        lines.append(href)
        lines.append("")
    lines.append("")
    for lbl,items in sections:
        lines.append(html.unescape(lbl).upper())
        for st,cd,href,title,guest,bullets,pitch,meta in items:
            plain_src=BeautifulSoup(st,"html.parser").get_text(" ",strip=True)
            if href:
                lines.append(f"- {title} ({plain_src}, {cd}) {href}")
            else:
                lines.append(f"- {title} ({plain_src}, {cd})")
            # The who and meta lines are printed for pages build_page.py wrote.
            # An older edition's plain text stays exactly as it was first sent.
            if new and guest: lines.append(f"    {guest}")
            if new and meta: lines.append(f"    {meta}")
            if pitch: lines.append(f"    {pitch}")
            for bt,bh in bullets:
                lines.append(f"    * {bt}{(' '+bh) if bh else ''}")
        lines.append("")
    lines.append(f"View on the web: {WEB_VIEW}")
    lines.append(f"Unsubscribe: {UNSUB_TOKEN}")
    lines.append("Privacy policy: "+biz["privacy_url"])
    lines.append("")
    lines.append(identity)
    text="\n".join(lines)

    # SAFETY NET: the digest must never contain em/en dashes; strip any that slip
    # through (in the source prose or an inserted separator) from both outputs.
    for ch in ("—","–"):        # em dash, en dash
        email=email.replace(ch, ", ")
        text=text.replace(ch, ", ")
    email=email.replace("&mdash;", ", ").replace("&ndash;", ", ")
    # Jamie's own line goes in after the safety net, so it prints exactly as he
    # wrote it, as it does on the page. Nobody edits his words, not even a script.
    email=email.replace(JAMIE_SLOT, jamie_html)
    text=text.replace(JAMIE_SLOT, "\n".join(p["jamie"]))
    return email, text


def tracking_found(email):
    """Anything in the built HTML that would track a reader. The email tracks
    nothing (Jamie's call, 22 November 2026): links go straight to each page,
    and Resend's open and click tracking stay off."""
    found=[f"link with a tracking parameter: {h}" for h in re.findall(r'href="([^"]*)"', email) if TRACKING.search(html.unescape(h))]
    if re.search(r"<img\b", email, re.I): found.append("an image tag (the email carries no images)")
    return found


def sha256(path):
    return hashlib.sha256(open(path,"rb").read()).hexdigest()


def main(src, outp, test=False):
    p=read_page(src)
    email,text=build(p, business())
    for w in tracking_found(email):
        print(f"WARNING: the email tracks nothing, but this build has {w}", file=sys.stderr)
    with open(outp+".html","w",encoding="utf-8") as f: f.write(email)
    with open(outp+".txt","w",encoding="utf-8") as f: f.write(text)
    print("wrote",outp+".html",len(email),"bytes;",outp+".txt",len(text),"bytes")
    print("sections:",[(BeautifulSoup(l,'html.parser').get_text(),len(i)) for l,i in p["sections"]])
    print("standouts:",len(p["standouts"]))
    if p["new"]:
        print("opening points:",len(p["points"]),"| lead:","yes" if p["lead"] else "no","| Jamie says:","yes" if p["jamie"] else "no")
    if test:
        # A one-off send does not fill in the broadcast's unsubscribe token, so
        # the test copies point that link at the digest page instead.
        with open(outp+"-test.html","w",encoding="utf-8") as f: f.write(email.replace(UNSUB_TOKEN, TEST_UNSUB))
        with open(outp+"-test.txt","w",encoding="utf-8") as f: f.write(text.replace(UNSUB_TOKEN, TEST_UNSUB))
        print("test copies (unsubscribe link points at",TEST_UNSUB+"):")
        for path in (outp+"-test.html", outp+"-test.txt"):
            print(f"  {path}  sha256 {sha256(path)}")
        print("broadcast copies (unsubscribe token kept):")
        for path in (outp+".html", outp+".txt"):
            print(f"  {path}  sha256 {sha256(path)}")


if __name__=="__main__":
    ap=argparse.ArgumentParser(description="Build the newsletter email from a digest page.")
    ap.add_argument("page", help="the digest page to build from")
    ap.add_argument("out_prefix", help="writes <out_prefix>.html and <out_prefix>.txt")
    ap.add_argument("--test", action="store_true", help="also write the test copies and print sha256 sums")
    a=ap.parse_args()
    main(a.page, a.out_prefix, a.test)
