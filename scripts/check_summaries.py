#!/usr/bin/env python3
"""
Quality check on the summary blocks in the library, against docs/READING.md.

    python3 scripts/check_summaries.py                    every block, podcasts, tech and adhoc
    python3 scripts/check_summaries.py podcasts           one collection
    python3 scripts/check_summaries.py <file.md> [...]    just these files (a reader's batch)
    python3 scripts/check_summaries.py --list             print the paths of the faulty files only
    python3 scripts/check_summaries.py --all              include the old blocks on the baseline
    python3 scripts/check_summaries.py --baseline         accept today's faults as the baseline
    python3 scripts/check_summaries.py --fix              repair what can be repaired

It first prints how many transcripts have a block and how many still need one.

What it checks in each block: it sits at the top of the file; it has the
headings docs/READING.md asks for and a Guest or Host line that says who the
person is; it is between 200 and 550 words (the guide asks for 250 to 450);
every figure in it appears in the transcript underneath, in digits or in words
("a thousand" for 1,000); its plays carry a number, a name or a quote; it has no
em or en dash outside a quotation; and its bullets were not lifted from the
episode description.

Old blocks that were written before a rule existed are listed in
_state/summary-baseline.txt and are not reported again, so a new fault is not
lost among old ones. Naming a file on the command line always checks it, on
the baseline or not.

--fix does two mechanical things and nothing clever:
  * replaces em and en dashes in our own prose with a comma, leaving quotes alone
  * strips a block that is far too short, so it is written again

Exit 0 when nothing new is wrong, exit 1 when something is.
"""
import collections
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import digestlib as dl
import quote_check as qc

REQUIRED = ["## Actionable summary", "**Show:**", "**Tags:**",
            "**When to use this:**", "**Big idea:**", "**Steal this"]
COLLECTIONS = ["podcasts", "tech", "adhoc"]
BASELINE = os.path.join(dl.STATE, "summary-baseline.txt")
MIN_WORDS, MAX_WORDS = 200, 550


def problems(path):
    s = open(path, encoding="utf-8").read()
    if "<!--SUMMARY-->" not in s or "<!--/SUMMARY-->" not in s:
        return None                      # no block yet: a reader's job, not a fault
    out = []
    if not s.startswith("<!--SUMMARY-->"):
        out.append("block is not at the top of the file")
    i, j = s.index("<!--SUMMARY-->"), s.index("<!--/SUMMARY-->")
    if j < i:
        return ["closing marker before the opening one"]
    b = s[i:j]
    for n in REQUIRED:
        if n not in b:
            out.append("missing " + n)
    # a guest OR a host, never neither, and it has to say who they are
    if "**Guest:**" not in b and "**Host:**" not in b:
        out.append("no Guest or Host line")
    else:
        m = re.search(r"\*\*(?:Guest|Host):\*\*\s*(.+?)(?:·|\n)", b)
        person = m.group(1).strip() if m else ""
        if len(person.split()) < 3 or ("," not in person and "@" not in person):
            out.append("Guest or Host line does not say who they are")

    # Every figure in a block must appear in the transcript underneath it, in
    # digits or in words. Pushing a summary to be useful is exactly when a
    # number gets made up. The transcript is read the way quote_check.py reads
    # it, so "a thousand", "50k" and "eighteen percent" all count.
    src = qc.Source(path, s)
    title = re.search(r"^# (.+)$", s[j:], re.M)
    in_title = set(re.findall(r"\d+", title.group(1))) if title else set()
    ghosts = []
    prose = re.sub(r"\*\*Show:\*\*[^\n]*", " ", b)             # the episode date is not a figure
    for raw in sorted(set(re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", prose))):
        clean = raw.replace(",", "").rstrip(".")
        if len(clean) < 2 or re.match(r"^(19|20)\d\d$", clean) or clean in in_title:
            continue                                            # single digits, years, episode numbers
        try:
            value = round(float(clean), 4)
        except ValueError:
            continue
        if value not in src.values and clean not in src.norm:
            ghosts.append(clean)
    if ghosts:
        out.append("figure not in the transcript: " + ", ".join(ghosts[:4]))

    # A play is a method you could run, not a principle you already know.
    fr = re.search(r"\*\*Frameworks & plays:\*\*(.*?)(?:\n\*\*|\Z)", b, re.S)
    plays = re.findall(r"^- (.+)$", fr.group(1), re.M) if fr else []
    if plays:
        specific = sum(1 for p in plays if re.search(r"\d|[A-Z][a-z]+ [A-Z]|\"|\'[a-z]", p))
        if specific < max(1, len(plays) // 2):
            out.append("plays are generic, %d of %d carry a number, name or quote"
                       % (specific, len(plays)))
    # dashes are allowed inside a verbatim quote, never in our own prose
    if re.search(r"[—–]", re.sub(r'"[^"]*"', "", b)):
        out.append("em or en dash outside a quote")
    if s.count("<!--SUMMARY-->") > 1:
        out.append("more than one block")
    words = len(b.split())
    if words < MIN_WORDS:
        out.append("block is only %d words, the guide asks for 250 to 450" % words)
    elif words > MAX_WORDS:
        out.append("block is %d words, the guide asks for 250 to 450" % words)

    # Scraped from the episode description instead of read from the transcript.
    desc = ""
    m = re.search(r"## Episode description(.*?)(?=\n## |\Z)", s, re.S)
    if m:
        desc = m.group(1).lower()
    if desc:
        lifted = 0
        for line in re.findall(r"^- (.{30,})$", b, re.M):
            probe = " ".join(line.split()[:6]).strip(",.").lower()
            if len(probe) > 20 and probe in desc:
                lifted += 1
        if lifted >= 2:
            out.append("%d bullets lifted from the episode description, not the transcript" % lifted)
    return out


def fix(path):
    """Mechanical repairs only."""
    s = open(path, encoding="utf-8").read()
    if "<!--SUMMARY-->" not in s:
        return None
    i, j = s.index("<!--SUMMARY-->"), s.index("<!--/SUMMARY-->") + len("<!--/SUMMARY-->")
    b = s[i:j]
    probs = problems(path) or []
    if any(x.startswith("block is only") for x in probs):
        open(path, "w", encoding="utf-8").write((s[:i] + s[j:]).lstrip("\n"))
        return "stripped, to be written again: far too short"
    parts = re.split(r'("[^"]*")', b)          # keep quotes untouched
    for k in range(0, len(parts), 2):
        parts[k] = re.sub(r"\s*[—–]\s*", ", ", parts[k])
    nb = re.sub(r",\s*,", ",", "".join(parts))
    if nb != b:
        open(path, "w", encoding="utf-8").write(s[:i] + nb + s[j:])
        return "dashes replaced with commas"
    return None


def files_for(args):
    """(paths, named): the files to check, and whether they were named one by one."""
    named = [a for a in args if a.endswith(".md")]
    if named:
        return [a if os.path.isabs(a) else os.path.join(dl.ROOT, a) if not os.path.exists(a) else a
                for a in named], True
    out = []
    for c in (args or COLLECTIONS):
        base = os.path.join(dl.LIBRARY, c, "transcripts")
        out += [f for f in sorted(glob.glob(os.path.join(glob.escape(base), "*", "*.md")))
                if not os.path.basename(os.path.dirname(f)).startswith("_")]
    return out, False


def rel(path):
    return os.path.relpath(path, dl.ROOT).replace("\\", "/")


def read_baseline():
    try:
        return {l.strip() for l in open(BASELINE, encoding="utf-8") if l.strip() and not l.startswith("#")}
    except OSError:
        return set()


if __name__ == "__main__":
    flags = {a for a in sys.argv[1:] if a.startswith("-")}
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if flags & {"--help", "-h"}:
        print(__doc__.strip())
        sys.exit(0)
    unknown = flags - {"--list", "--all", "--baseline", "--fix"}
    if unknown:
        print(f"check_summaries.py: unknown option {', '.join(sorted(unknown))}. "
              f"Known: --list, --all, --baseline, --fix, --help. Nothing was checked or changed.")
        sys.exit(2)
    paths, named = files_for(args)
    if "--fix" in flags:
        n = collections.Counter()
        for f in paths:
            if problems(f):
                r = fix(f)
                if r:
                    n[r] += 1
        for k, v in n.most_common():
            print(f"  {v:4}  {k}")
        print("done, run again without --fix to confirm")
        sys.exit(0)

    found, total, withblock = {}, 0, 0
    for f in paths:
        total += 1
        p = problems(f)
        if p is None:
            continue
        withblock += 1
        if p:
            found[rel(f)] = p
    if "--baseline" in flags:
        with open(BASELINE, "w", encoding="utf-8") as out:
            out.write("# Summary blocks with faults that were accepted as they stood when this list was\n"
                      "# written. scripts/check_summaries.py does not report these again, so a new\n"
                      "# fault is not lost among old ones. Rewrite it with --baseline, on purpose.\n")
            out.write("\n".join(sorted(found)) + ("\n" if found else ""))
        print(f"baseline written: {len(found)} file(s) in {rel(BASELINE)}")
        sys.exit(0)
    baseline = set() if ("--all" in flags or named) else read_baseline()
    fresh = {f: p for f, p in found.items() if f not in baseline}
    old = len(found) - len(fresh)
    if "--list" in flags:
        print("\n".join(sorted(fresh)))
        sys.exit(1 if fresh else 0)
    print(f"{withblock} of {total} transcripts have a summary block; {total - withblock} still need one.")
    if old:
        print(f"{old} older block(s) with known faults are on the baseline and not listed "
              f"(--all shows them).")
    if not fresh:
        print("Summary check: clean.")
        sys.exit(0)
    print(f"\n{len(fresh)} block(s) with problems:\n")
    if named or len(fresh) <= 12:
        for f, p in sorted(fresh.items()):
            print(f"  {f}")
            for x in p:
                print(f"      {x}")
    else:
        counts = collections.Counter(x for p in fresh.values() for x in p)
        for k, v in counts.most_common():
            print(f"  {v:4}  {k}")
        print("\nRun again with --list to get the file paths.")
    sys.exit(1)
