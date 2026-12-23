#!/usr/bin/env python3
"""
Did a fix make a line worse? After the editor answers a round of findings, each
line it rewrote is shown to a fresh line judge as an unlabelled pair, the line
before and the line after, and the judge says which is clearer. Where the OLD
line is clearer and nothing protects the change, the old line goes back. A
change that answered a finding on a fact or a standard always stays, whatever
the finding's severity: the judge reads no source and no guide, so it may
never undo one.

    python3 scripts/judge_lines.py _state/review/changed-r<N>.json
    python3 scripts/judge_lines.py --apply _state/review/judge-r<N>.json [--dry-run]

Step one reads the list scripts/changed_lines.py wrote for round N and writes,
in the same folder:

    pairs-r<N>.txt        the judge's whole input. One block for each pair:
                          "[P01]", then "A: ..." and "B: ...", then a blank
                          line. Which letter holds the old line is shuffled,
                          seeded from the edition's version and the round, so a
                          rerun writes the same file.
    pairs-r<N>-key.json   not for the judge. For each pair: "where" (its place
                          in the edition), "old_is" (A or B), "old", "new",
                          "role", "item", "must" (true when the pair is
                          protected: the new line stays whatever the verdict),
                          "protected_by" (the ids of the findings that forbid
                          putting the old line back, empty when "must" is
                          false), the "findings" the change is taken to have
                          answered, and "closes" (the cold reader's R7
                          findings a restore would settle).

It prints one line: how many pairs, how many of them are protected, and the
file to hand to the judge. With no pairs it writes an empty pairs file, says so
and exits 0.

A pair is a line of copy that was rewritten: a bullet, the opening's lead, an
opening point, the AI point or a pick's reason. The judge is asked about nothing
else: who lines, meta lines, titles, dates and links are never pairs, and
neither is a line that was cut or is new. Where a bullet was also cut from or
added to the same entry (or a point to the opening), the old and new lines there
are paired by the words they share, not by position, so a bullet cut above a
rewritten one is never taken for its earlier wording, and one that shares too
few words with any other is left unpaired. A pick, a point or the AI point that
now points at another entry is left out: its old words were about something
else.

A finding of round N is linked to a pair when:

  * the editor's answer in response-r<N>.json gives the pair's new line as its
    "new"; or
  * the finding's "where" is the pair's place (now, or before the fix), or the
    entry, point or pick the line belongs to; or
  * the finding's "line" is the pair's old line, or a part of it; or
  * its "where" is the title of the pair's entry, as the cold reader writes
    it, and its "line" is no pair's old line.

The links are wide on purpose: a finding that might have forced a change keeps
it. Which linked findings protect a pair, so that the old line may never go
back, depends on who raised them:

  * the fact-checker, the standards reviewer and the two check scripts
    (scripts-quotes.json, scripts-page.json): ANY finding, "must" or "should".
    They judge facts and standards. The fact-checker sometimes grades a real
    inaccuracy "should", and the judge would put the inaccurate line back
    because it reads better.
  * the standalone reviewer: a "must" only.
  * the cold reader: a "must" only, and never its R7, "a line the reader
    cannot say back". That is one reader's view of how clear a line is, which
    is the very question the judge is asked, so the judge settles it.
  * a findings file from anyone else: a "must" only.

So a pair linked only to "should" findings from the cold reader or the
standalone reviewer, to a cold reader's R7, or to nothing, may be put back:
"must": false, "protected_by": []. When a line is put back, the R7 findings
linked to it are closed: the pair's "closes" lists their ids, and
scripts/run_check.py reads them from restored-r<N>.json. An R7 linked by the
entry's title alone is not in "closes", because it may be about another line of
that entry. Findings are read from every <reviewer>-r<N>.json in the folder
and from scripts-quotes.json and scripts-page.json. If one of those two is
missing or was written after the fix (its "round" is no longer N), that check
is run again on edition-r<N>.json, in memory, to get the findings the editor
answered.

Step two reads the judge's file:

    {"round": N, "verdicts": [{"pair": "P01", "clearer": "A|B|same", "why": "..."}]}

For each verdict where the clearer line is the old one and the key says "must"
is false (the pair is not protected), the old line is written back at its place
in _state/edition.json, but only if the edition still holds the new line there.
Run twice, it puts nothing back twice and writes the same record. Capitals,
brackets and white space in a verdict do not matter. A verdict for a pair that
is not in the key, a pair with no verdict and a verdict that is not A, B or
same are each reported and skipped. It writes restored-r<N>.json beside the
judge's file:

    {"round": N, "restored": [{"pair", "where", "text", "why", "closes"}],
     "kept": n, "blocked_by_must": [the protected pairs where the old line was
     clearer: it stayed off the page], "skipped": [{"pair", "why"}]}

"closes" holds the ids of the cold reader's R7 findings that the restore
settles, and is empty for most lines.

"kept" counts every pair whose new line stays. Run the two check scripts and
scripts/changed_lines.py again after a restore: the edition has changed.

    --dry-run        with --apply: print what would be put back, write nothing
    --round <N>      the round, when the file's name has none
    --edition <file> the edition (default _state/edition.json)
    --root <dir>     the repo (tests)

Exit 0 when the work was done, even if nothing was put back. Exit 2 when a file
it needs cannot be read.
"""

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import digestlib as dl
import runlog

COPY_ROLES = ("lead", "point", "ai_point", "pick", "bullet")     # who and meta lines are not put to the judge
SEVERAL = ("bullet", "point")        # roles where one place holds several lines
SAME_LINE = 1 / 3                    # the share of the shorter line's words two wordings of one line have in common
SMALL_WORDS = set("the and for you your are how why what its it's that this with from they their them his her "
                  "who which was were has have had not but than then when there one two can will would may "
                  "more most all any about into out says said say".split())
# A finding against one of these covers every line inside it.
WHOLE = re.compile(r"^(?:sections\[\d+\]\.items\[\d+\](?:\.bullets)?|opening\.points\[\d+\]|opening\.ai_point|picks\[\d+\])$")


def stop(message):
    print(f"judge_lines: {message}", file=sys.stderr)
    sys.exit(2)


def read(path, what):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        stop(f"cannot read {what} {path}: {e}")


def read_quietly(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return None


def write(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")


def round_of(path, given, data=None):
    m = re.search(r"-r(\d+)\.json$", os.path.basename(path))
    if given is not None:
        return given
    if m:
        return int(m.group(1))
    if isinstance(data, dict) and isinstance(data.get("round"), int) and not isinstance(data["round"], bool):
        return data["round"]
    stop(f"{path} has no round number in its name. Give --round <N>.")


def shown(path, root):
    """A path as the run would type it: from the repo root when it is inside."""
    full = os.path.abspath(path)
    return os.path.relpath(full, root) if full.startswith(os.path.abspath(root) + os.sep) else path


def norm(text):
    return dl.even(dl.straighten(text)) if isinstance(text, str) else ""


# ------------------------------------------------------------------ pairs ---

def words(line):
    return {w for w in re.findall(r"[a-z0-9']+", norm(line).lower()) if len(w) > 2 and w not in SMALL_WORDS}


def likeness(a, b):
    """How much of the shorter line's vocabulary the two lines share, 0 to 1."""
    wa, wb = words(a), words(b)
    both = wa & wb
    return len(both) / min(len(wa), len(wb)) if len(both) >= 2 else 0.0


def rewritten(changed):
    """The rewritten lines in a changed-lines list: ([{where, role, item, old,
    new}] in the list's order, [{where, why}] for lines left out on purpose)."""
    rows = [c for c in changed if isinstance(c, dict)]
    moved = {str(c.get("where"))[:-len(".item")] for c in rows
             if c.get("role") == "link" and str(c.get("where", "")).endswith(".item")}
    found, left, groups = [], [], {}
    for n, c in enumerate(rows):
        role, where = c.get("role"), c.get("where")
        if role not in COPY_ROLES or not isinstance(where, str):
            continue
        old, new = dl.even(c.get("old")), dl.even(c.get("new"))
        if role in SEVERAL:
            groups.setdefault((role, c.get("item") if role == "bullet" else None), []).append((n, c, old, new))
        elif old and new and old != new:
            if where.rsplit(".", 1)[0] in moved:
                left.append({"where": where, "why": "it now points at another entry, so its old words "
                                                    "were about something else"})
            else:
                found.append((n, {"where": where, "role": role, "item": c.get("item"), "old": old, "new": new}))
    for group in groups.values():
        if all(old and new for _, _, old, new in group):
            matched = [(n, c, old, new) for n, c, old, new in group]     # each rewritten where it stood
        else:
            # A line was cut or added here, so position says nothing: the list
            # pairs a cut bullet with the rewrite of the one below it. Pair by
            # shared words instead, and leave unpaired what shares too few.
            olds = [old for _, _, old, _ in group if old]
            news = [(n, c, new) for n, c, _, new in group if new]
            scores = sorted((-likeness(o, new), j, i) for i, o in enumerate(olds) for j, (_, _, new) in enumerate(news))
            match = {}                               # index in news -> index in olds
            for score, j, i in scores:
                if -score >= SAME_LINE and j not in match and i not in match.values():
                    match[j] = i
            matched = [(news[j][0], news[j][1], olds[i], news[j][2]) for j, i in match.items()]
        for n, c, old, new in matched:
            if old != new:
                found.append((n, {"where": c["where"], "role": c["role"], "item": c.get("item"),
                                  "old": old, "new": new}))
    return [p for _, p in sorted(found, key=lambda x: x[0])], left


def old_places(old_edition):
    """What the copy saved before the fix tells us: where each line sat, and
    each opening point's two fields and the entry it pointed at."""
    places, points = {}, {}
    if not isinstance(old_edition, dict):
        return places, points
    for where, text, _, role in dl.iter_texts(old_edition):
        places.setdefault((role, dl.even(text)), where)
    op = old_edition.get("opening") if isinstance(old_edition.get("opening"), dict) else {}
    for p in op.get("points") or []:
        if isinstance(p, dict) and isinstance(p.get("lead"), str) and isinstance(p.get("text"), str):
            points.setdefault(dl.even(p["lead"] + " " + p["text"]), p)
    return places, points


def entry_titles(*editions):
    """{entry id: its title, lower case} from every edition given."""
    out = {}
    for ed in editions:
        if isinstance(ed, dict):
            for _, _, _, item in dl.iter_items(ed):
                if isinstance(item.get("id"), str) and isinstance(item.get("title"), str) and item["title"].strip():
                    out.setdefault(item["id"], norm(item["title"]).casefold())
    return out


# --------------------------------------------------------------- findings ---

def round_findings(folder, rnd, old_edition, root):
    """Every finding raised in round N, and notes on where they came from."""
    found, notes = [], []
    for name in sorted(os.listdir(folder)):
        if re.fullmatch(r".+-r%d\.json" % rnd, name):
            data = read_quietly(os.path.join(folder, name))
            if isinstance(data, dict) and isinstance(data.get("findings"), list):
                found += [dict(f, file=name) for f in data["findings"] if isinstance(f, dict)]
    for name, check in (("scripts-quotes.json", "quote_check"), ("scripts-page.json", "page_check")):
        data = read_quietly(os.path.join(folder, name))
        if isinstance(data, dict) and isinstance(data.get("findings"), list) and data.get("round") in (None, rnd):
            found += [dict(f, file=name) for f in data["findings"] if isinstance(f, dict)]
            continue
        if not isinstance(old_edition, dict):
            notes.append(f"{name} is missing or not from round {rnd} and there is no edition-r{rnd}.json to check again, "
                         f"so the {check} findings of round {rnd} were not read")
            continue
        try:                                          # the file on disk is about the page after the fix
            import page_check
            import quote_check
            module = quote_check if check == "quote_check" else page_check
            again = module.check_edition(old_edition, root, rnd=rnd)[0]
            found += [dict(f, file=f"{name} (run again on edition-r{rnd}.json)") for f in again]
            notes.append(f"{name} is missing or not from round {rnd}: {check} was run again on "
                         f"edition-r{rnd}.json, in memory")
        except Exception as e:                        # noqa: BLE001 - a check must never stop the judge
            notes.append(f"{name} is missing or not from round {rnd} and {check} could not be run again "
                         f"({type(e).__name__}: {str(e)[:80]})")
    return found, notes


ANY_FINDING_PROTECTS = ("fact-checker", "standards-reviewer", "scripts-quotes", "scripts-page")


def raised_by(finding):
    """Who raised a finding, from the file it was read from: "fact-checker" for
    fact-checker-r1.json, "scripts-quotes" for scripts-quotes.json."""
    return re.sub(r"(?:-r\d+)?\.json.*$", "", str(finding.get("file", "")))


def protects(finding):
    """Does this finding forbid putting the old line back? Any finding at all
    from a reviewer or a script that judges facts or standards does. From
    anyone else only a "must" does, and never the cold reader's R7."""
    if raised_by(finding) in ANY_FINDING_PROTECTS:
        return True
    return dl.is_must(finding.get("severity")) and not judge_settles(finding)


def judge_settles(finding):
    """Is this the cold reader's R7, "a line the reader cannot say back"? One
    reader's view of how clear a line is: the judge is asked the same question
    blind, so the judge's answer settles it and it never forbids a restore."""
    return str(finding.get("file", "")).startswith("cold-reader-r") and \
        str(finding.get("code", "")).strip().upper() == "R7"


def inside(a, b):
    """Is place a the same as place b, or a part of it?"""
    return a == b or a.startswith(b + ".") or a.startswith(b + "[")


def close(a, b):
    """Two lines that are the same, or one quoted from the other."""
    return bool(a) and bool(b) and (a == b or (len(a) >= 20 and a in b) or (len(b) >= 20 and b in a))


def answered(pair, findings, responses, titles, pinned=()):
    """The findings this change is taken to have answered. `pinned` holds the
    findings whose "line" is some pair's old line: those are about that line,
    so their entry's title does not spread them to the entry's other lines."""
    by_id, hits = {}, {}
    for f in findings:
        by_id.setdefault(str(f.get("id")), []).append(f)
    title = titles.get(pair.get("item")) or ""
    for f in findings:
        fw = dl.line_where(f.get("where"))
        places = [p for p in (pair["where"], pair.get("old_where")) if p]
        if fw and any(inside(fw, p) or (WHOLE.match(fw) and inside(p, fw)) for p in places):
            hits[id(f)] = (f, "the same place")
        elif close(norm(f.get("line")), norm(pair["old"])):
            hits[id(f)] = (f, "the old line")
        elif id(f) not in pinned and len(title) >= 8 and title in norm(f.get("where")).casefold():
            hits[id(f)] = (f, "the entry's title")
    unknown = []
    for r in responses:
        if isinstance(r, dict) and close(norm(r.get("new")), norm(pair["new"])):
            for f in by_id.get(str(r.get("id")), []):
                hits.setdefault(id(f), (f, "the editor's answer"))
            if str(r.get("id")) not in by_id:
                unknown.append(str(r.get("id")))
    return [{"id": f.get("id"), "code": f.get("code"), "severity": f.get("severity"), "from": f.get("file"),
             "link": link, "judge_settles": judge_settles(f), "protects": protects(f)}
            for f, link in hits.values()], unknown


# ---------------------------------------------------------------- step one ---

def prepare(a):
    changed = read(a.file, "the changed-lines list")
    if not isinstance(changed, list):
        stop(f"{a.file} must hold the list scripts/changed_lines.py writes")
    rnd = round_of(a.file, a.rnd)
    folder = os.path.dirname(os.path.abspath(a.file))
    edition = read(a.edition, "the edition")
    if not isinstance(edition, dict):
        stop(f"{a.edition} must hold one JSON object")
    old_edition = read_quietly(os.path.join(folder, f"edition-r{rnd}.json"))
    places, old_points = old_places(old_edition)
    titles = entry_titles(edition, old_edition)
    response = read_quietly(os.path.join(folder, f"response-r{rnd}.json"))
    responses = response.get("responses") if isinstance(response, dict) else response
    responses = responses if isinstance(responses, list) else []
    findings, notes = round_findings(folder, rnd, old_edition, a.root)
    if response is None:
        notes.append(f"response-r{rnd}.json could not be read, so no pair is linked through the editor's answers")

    pairs = []
    found, left = rewritten(changed)
    for p in found:
        p["old_where"] = places.get((p["role"], p["old"]))
        if p["role"] == "point":
            before = old_points.get(p["old"])
            now = dl.value_at(edition, p["where"])
            lead = dl.even(now.get("lead")) if isinstance(now, dict) else ""
            if before and before.get("item") != p.get("item"):
                left.append({"where": p["where"], "why": "it now points at another entry, so its old words "
                                                         "were about something else"})
                continue
            if before:
                p["old_parts"] = {"lead": before["lead"], "text": before["text"]}
            elif lead and p["old"].startswith(lead + " "):
                p["old_parts"] = {"lead": lead, "text": p["old"][len(lead) + 1:]}
            else:
                left.append({"where": p["where"], "why": f"the old point's bold lead and its text cannot be told "
                                                         f"apart without edition-r{rnd}.json"})
                continue
        pairs.append(p)

    blind = dl.blind_pairs([(p["old"], p["new"]) for p in pairs], f"{edition.get('version')}-r{rnd}")
    key, unknown = {}, set()
    pinned = {id(f) for f in findings if any(close(norm(f.get("line")), norm(p["old"])) for p in pairs)}
    for (pid, side, _), p in zip(blind, pairs):
        linked, missing = answered(p, findings, responses, titles, pinned)
        unknown |= set(missing)
        protected_by = [str(f["id"]) for f in linked if f["protects"]]
        row = {"where": p["where"], "role": p["role"], "item": p.get("item"), "old_is": side,
               "old": p["old"], "new": p["new"],
               "must": bool(protected_by), "protected_by": protected_by,
               "closes": [str(f["id"]) for f in linked if f["judge_settles"] and f["link"] != "the entry's title"],
               "findings": linked}
        if p.get("old_where") and p["old_where"] != p["where"]:
            row["old_where"] = p["old_where"]
        if p.get("old_parts"):
            row["old_parts"] = p["old_parts"]
        key[pid] = row
    if unknown:
        notes.append("the editor answered findings that are in no file read for this round: " + ", ".join(sorted(unknown)))

    pairs_path = os.path.join(folder, f"pairs-r{rnd}.txt")
    with open(pairs_path, "w", encoding="utf-8") as f:
        f.write(dl.pairs_text(blind))
    write(os.path.join(folder, f"pairs-r{rnd}-key.json"),
          {"round": rnd, "version": edition.get("version"), "changed": os.path.basename(a.file),
           "pairs": key, "left_out": left, "notes": notes})
    for note in notes:
        print(f"judge_lines: note: {note}", file=sys.stderr)
    protected = sum(1 for row in key.values() if row["must"])
    if not key:
        print(f"judge_lines: no line was rewritten in round {rnd}, so there is nothing to judge. "
              f"An empty {shown(pairs_path, a.root)} was written.")
    else:
        print(f"judge_lines: {len(key)} pair(s) for the line judge in {shown(pairs_path, a.root)}: "
              f"{protected} protected (the new line stays whatever the verdict), "
              f"{len(key) - protected} the judge may put back.")
    return 0


# ---------------------------------------------------------------- step two ---

def apply(a):
    judged = read(a.apply, "the judge's file")
    try:
        verdicts, odd = dl.read_verdicts(judged)
    except ValueError as e:
        stop(f"cannot use the judge's file {a.apply}: {e}")
    rnd = round_of(a.apply, a.rnd, judged)
    folder = os.path.dirname(os.path.abspath(a.apply))
    key_path = os.path.join(folder, f"pairs-r{rnd}-key.json")
    key = read(key_path, "the key")
    pairs = key.get("pairs") if isinstance(key, dict) else None
    if not isinstance(pairs, dict):
        stop(f"{key_path} is not a key this script wrote. Run step one again.")
    edition = read(a.edition, "the edition")
    if not isinstance(edition, dict):
        stop(f"{a.edition} must hold one JSON object")

    restored, blocked, skipped, wrote = [], [], [{"pair": "-", "why": o} for o in odd], False
    numbers = {dl.pair_number(pid): pid for pid in pairs}
    for number in sorted(n for n in verdicts if n not in numbers):
        skipped.append({"pair": f"P{number:02d}", "why": "the verdict names a pair that is not in the key"})
    for pid, row in pairs.items():
        if not isinstance(row, dict):
            continue
        verdict, why = verdicts.get(dl.pair_number(pid), ("missing", ""))
        if verdict == "missing":
            skipped.append({"pair": pid, "why": "the judge gave no verdict"})
        elif verdict is None:
            skipped.append({"pair": pid, "why": "the verdict is not A, B or same"})
        elif verdict != row.get("old_is"):
            continue                                  # the new line is clearer, or the two are the same
        elif row.get("must") or row.get("protected_by"):
            blocked.append(pid)
        elif dl.even(dl.line_at(edition, row.get("where"))) == dl.even(row.get("old")):
            restored.append({"pair": pid, "where": row["where"], "text": row["old"], "why": why,   # put back by an earlier try
                             "closes": list(row.get("closes") or [])})
        elif dl.even(dl.line_at(edition, row.get("where"))) != dl.even(row.get("new")):
            skipped.append({"pair": pid, "why": f"the edition no longer holds the new line at {row.get('where')}"})
        elif not dl.set_line(edition, row["where"], row.get("old"), row.get("old_parts")):
            skipped.append({"pair": pid, "why": f"the old line could not be written at {row['where']}"})
        else:
            restored.append({"pair": pid, "where": row["where"], "text": row["old"], "why": why,
                             "closes": list(row.get("closes") or [])})
            wrote = True

    kept = len(pairs) - len(restored)
    out = {"round": rnd, "restored": restored, "kept": kept, "blocked_by_must": blocked, "skipped": skipped}
    if not a.dry_run:
        if wrote:
            write(a.edition, edition)
        write(os.path.join(folder, f"restored-r{rnd}.json"), out)
        if os.path.abspath(a.edition) == os.path.abspath(dl.EDITION):   # a test run elsewhere leaves no trace
            runlog.record("judge_lines", round=rnd, pairs=len(pairs), restored=len(restored),
                          blocked_by_must=len(blocked), skipped=len(skipped))
    print(f"judge_lines: round {rnd}: {len(restored)} old line(s) "
          + ("would be put back" if a.dry_run else "put back") + f", {kept} new line(s) kept"
          + (f", {len(blocked)} where the old line was clearer but the pair is protected" if blocked else "")
          + (f", {len(skipped)} skipped" if skipped else "") + "."
          + (" Dry run: nothing was written." if a.dry_run else ""))
    for r in restored:
        print(f"  {'would put back' if a.dry_run else 'put back'}  {r['pair']}  {r['where']}: {r['text'][:110]}"
              + (f"  (settles {', '.join(r['closes'])})" if r["closes"] else ""))
    for pid in blocked:
        by = ", ".join(str(x) for x in pairs[pid].get("protected_by") or [])
        print(f"  protected  {pid}  {pairs[pid].get('where')}" + (f"  (by {by})" if by else ""))
    for s in skipped:
        print(f"  skipped  {s['pair']}  {s['why']}")
    if wrote and not a.dry_run:
        print("  The edition has changed: run quote_check.py, page_check.py and changed_lines.py again.")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Old line against new line after a fix round: write the pairs "
                                             "for the line judge, then put back the old lines it found clearer.")
    ap.add_argument("file", nargs="?", help="step one: the changed-lines list, _state/review/changed-r<N>.json")
    ap.add_argument("--apply", metavar="JUDGE", help="step two: the judge's file, _state/review/judge-r<N>.json")
    ap.add_argument("--dry-run", action="store_true", help="with --apply: print what would be put back, write nothing")
    ap.add_argument("--round", type=int, dest="rnd", help="the round, when the file's name has none")
    ap.add_argument("--edition", help="the edition (default _state/edition.json)")
    ap.add_argument("--root", default=dl.ROOT, help="repo root (tests)")
    a = ap.parse_args(argv)
    if bool(a.file) == bool(a.apply):
        ap.error("give the changed-lines list, or --apply with the judge's file, not both and not neither")
    if a.dry_run and not a.apply:
        ap.error("--dry-run goes with --apply")
    a.edition = a.edition or os.path.join(a.root, "_state", "edition.json")
    return apply(a) if a.apply else prepare(a)


if __name__ == "__main__":
    sys.exit(main())
