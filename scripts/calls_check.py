#!/usr/bin/env python3
"""
Jamie's calls as a test set. docs/calls.json holds pairs of lines for the same
part of the page where he said which he preferred. This script puts the pairs to
the line judge and his preferred lines to the standalone reviewer, both blind,
and scores what comes back against what he said. Run it after a change to the
writing rules or to either helper's brief. It is never part of the weekly run,
and it starts no helper itself: a person does that between the two steps.

    python3 scripts/calls_check.py prepare
    python3 scripts/calls_check.py score [--json]
    python3 scripts/calls_check.py examples

prepare writes four files to _state/calls/ and prints the three steps to run
next, one line each:

    pairs.txt          the line judge's input, in the block format
                       scripts/judge_lines.py writes: "[P01]", "A: ...",
                       "B: ...", a blank line. One pair for each call where
                       "judge" is true and both "better" and "worse" are text.
    pairs-key.json     not for the judge: each pair's call and which letter
                       holds the line he preferred ("better_is")
    winners.txt        the standalone reviewer's input, in the format
                       scripts/shuffle_bullets.py writes: "[L01] text", one
                       line each. Every "better" line where "judge" is true.
    winners-key.json   not for the reviewer: each line's call

Sides and order are shuffled with a fixed seed, so a rerun writes the same
files. Answers left in the folder by an earlier try (judge.json,
standalone.json, result.json) are removed.

score reads _state/calls/judge.json, in the shape judge_lines.py reads
({"round": 1, "verdicts": [{"pair": "P01", "clearer": "A|B|same", "why":
"..."}]}), and, if it is there, _state/calls/standalone.json, the usual
findings file with each "where" a line id ("L03"). It prints a table: each
call, which line the judge chose, whether that matches Jamie, and any "must"
the standalone reviewer raised on a line he preferred. It passes when:

  * the judge agrees with Jamie on at least 80% of the judged calls. The
    misses allowed are 20% of the judged calls, rounded down: 1 miss in 7
    calls, 2 in 13. "same" or no verdict counts as a miss;
  * the judge never prefers the "worse" line of call C02, the line a fix made
    worse and Jamie called gibberish; and
  * the standalone reviewer raised no "must" on any "better" line.

    --json   also write the result to _state/calls/result.json

examples checks the guides against the calls. In docs/STYLE.md, docs/REVIEW.md
and the helpers' briefs in .claude/agents/, a line that quotes an example marked
with a call, as  GOOD (call C06): "..."  or  BAD (call C06): "...", must quote
words found in that call's "better" (GOOD) or "worse" (BAD) line, or in one of
its "pair" lines when "better" is null. White space and curly quotes do not
matter, and "..." may stand for words left out. The quotation is everything
between the first and the last quotation mark after the marker.

    --root <dir>   the repo (tests)

Exit codes. prepare: 0, or 2 when docs/calls.json cannot be read. score: 0 on a
pass, 1 on a fail (the calls that failed are listed), 2 when the judge's file,
the keys or docs/calls.json cannot be read. examples: 0 when every marked
example is found (or none is marked), 1 otherwise, 2 when a file cannot be read.
"""

import argparse
import glob
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import digestlib as dl

SEED = "jamies-calls"                # fixed: the same files every time
NEVER_WORSE = ("C02",)               # the judge must never prefer the worse line of these
AGREE_PERCENT = 80                   # the judge must agree with Jamie on at least this share of the judged calls
GUIDES = ("docs/STYLE.md", "docs/REVIEW.md", ".claude/agents/*.md")
MARKER = re.compile(r"\b(GOOD|BAD)\s*\(\s*call\s+(C\d+)\s*\)\s*:")
ANSWERS = ("judge.json", "standalone.json", "result.json")


def stop(message):
    print(f"calls_check: {message}", file=sys.stderr)
    sys.exit(2)


def read(path, what):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        stop(f"cannot read {what} {path}: {e}")


def write(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")


def is_text(v):
    return isinstance(v, str) and bool(v.strip())


def load_calls(root):
    """The calls in docs/calls.json, each an object with an id."""
    data = read(os.path.join(root, "docs", "calls.json"), "Jamie's calls")
    calls = data.get("calls") if isinstance(data, dict) else None
    if not isinstance(calls, list):
        stop('docs/calls.json must be an object with a "calls" list')
    return [c for c in calls if isinstance(c, dict) and is_text(c.get("id"))]


def judged(calls):
    """The calls the line judge is asked about."""
    return [c for c in calls if c.get("judge") is True and is_text(c.get("better")) and is_text(c.get("worse"))]


def shown(path, root):
    """A path as a person would type it: from the repo root when that is the real one."""
    return os.path.relpath(path, root) if os.path.abspath(root) == os.path.abspath(dl.ROOT) else path


# ---------------------------------------------------------------- prepare ---

def prepare(a):
    calls = judged(load_calls(a.root))
    out = os.path.join(a.root, "_state", "calls")
    os.makedirs(out, exist_ok=True)
    for name in ANSWERS:                             # answers to an earlier set of files
        if os.path.exists(os.path.join(out, name)):
            os.remove(os.path.join(out, name))
            print(f"calls_check: removed {name} from an earlier try", file=sys.stderr)
    blind = dl.blind_pairs([(c["better"], c["worse"]) for c in calls], SEED)
    with open(os.path.join(out, "pairs.txt"), "w", encoding="utf-8") as f:
        f.write(dl.pairs_text(blind))
    write(os.path.join(out, "pairs-key.json"),
          {"pairs": {pid: {"call": c["id"], "better_is": side} for (pid, side, _), c in zip(blind, calls)}})
    winners = [(c["id"], dl.even(c["better"])) for c in calls]
    random.Random(SEED + "-winners").shuffle(winners)
    width = max(2, len(str(len(winners))))
    lines = [(f"L{i:0{width}d}", call, text) for i, (call, text) in enumerate(winners, 1)]
    with open(os.path.join(out, "winners.txt"), "w", encoding="utf-8") as f:
        f.write("".join(f"[{lid}] {text}\n" for lid, _, text in lines))
    write(os.path.join(out, "winners-key.json"),
          {"lines": {lid: {"call": call, "text": text} for lid, call, text in lines}})
    p = lambda name: shown(os.path.join(out, name), a.root)
    print(f"1. Start a digest-line-judge on {p('pairs.txt')} ({len(blind)} pairs), writing {p('judge.json')}.")
    print(f"2. Start a digest-standalone-reviewer on {p('winners.txt')} ({len(lines)} lines), "
          f"writing {p('standalone.json')}.")
    print("3. Then run: python3 scripts/calls_check.py score")
    return 0


# ------------------------------------------------------------------ score ---

def misses_allowed(judged_calls):
    """How many judged calls the judge may get wrong: 20% of them, rounded
    down, so the bar does not rise as docs/calls.json grows. 7 calls allow 1,
    13 allow 2."""
    return judged_calls * (100 - AGREE_PERCENT) // 100


def plural(misses):
    return "no miss" if misses == 0 else "1 miss" if misses == 1 else f"{misses} misses"


def standalone_musts(path, lines):
    """{call id: ["S1 (SA2)", ...]} for every "must" raised on a preferred
    line. None when the reviewer's file is not there."""
    if not os.path.exists(path):
        return None
    data = read(path, "the standalone reviewer's file")
    findings = data.get("findings") if isinstance(data, dict) else None
    if not isinstance(findings, list):
        stop(f'{path} has no "findings" list')
    out = {}
    for f in findings:
        if not isinstance(f, dict) or not dl.is_must(f.get("severity")):
            continue
        for raw in (f.get("where"), f.get("shuffle_id")):
            m = re.fullmatch(r"\[?\s*(L\d+)\s*\]?", str(raw or "").strip(), re.I)
            row = lines.get(m.group(1).upper()) if m else None
            if isinstance(row, dict):
                out.setdefault(row.get("call"), []).append(f"{f.get('code', '?')} ({f.get('id', '?')})")
                break
    return out


def score(a):
    folder = os.path.join(a.root, "_state", "calls")
    judge_path = os.path.join(folder, "judge.json")
    if not os.path.exists(judge_path):
        stop(f"{shown(judge_path, a.root)} is not there. Run prepare, then start the line judge on pairs.txt.")
    try:
        verdicts, odd = dl.read_verdicts(read(judge_path, "the judge's file"))
    except ValueError as e:
        stop(f"cannot use the judge's file {judge_path}: {e}")
    key = read(os.path.join(folder, "pairs-key.json"), "the key (run prepare first)")
    lines = read(os.path.join(folder, "winners-key.json"), "the key (run prepare first)")
    pairs = key.get("pairs") if isinstance(key, dict) else None
    lines = lines.get("lines") if isinstance(lines, dict) else None
    if not isinstance(pairs, dict) or not isinstance(lines, dict):
        stop("the keys in _state/calls/ are not ones this script wrote. Run prepare again.")
    calls = {c["id"]: c for c in load_calls(a.root)}
    musts = standalone_musts(os.path.join(folder, "standalone.json"), lines)

    rows, failed = [], []
    for pid, k in pairs.items():
        call = k.get("call") if isinstance(k, dict) else None
        verdict = verdicts.get(dl.pair_number(pid), (None, ""))[0]
        chose = ("none" if verdict is None else "same" if verdict == "same"
                 else "better" if verdict == k.get("better_is") else "worse")
        rows.append({"call": call, "part": (calls.get(call) or {}).get("part", ""), "pair": pid,
                     "chose": chose, "agrees": chose == "better",
                     "standalone_must": (musts or {}).get(call, [])})
    misses = [r["call"] for r in rows if not r["agrees"]]
    allowed = misses_allowed(len(rows))
    if len(misses) > allowed:
        failed.append(f"the judge disagreed with Jamie on {len(misses)} calls ({', '.join(misses)}); "
                      f"{allowed} allowed, which is {100 - AGREE_PERCENT}% of {len(rows)} rounded down")
    for r in rows:
        if r["call"] in NEVER_WORSE and r["chose"] == "worse":
            failed.append(f"the judge preferred the worse line of {r['call']}, which it must never do")
    flagged = [r for r in rows if r["standalone_must"]]
    if flagged:
        failed.append("the standalone reviewer raised a \"must\" on a line Jamie preferred: "
                      + "; ".join(f"{r['call']} {', '.join(r['standalone_must'])}" for r in flagged))

    said = {"better": "Jamie's line", "worse": "the other line", "same": "same", "none": "no verdict"}
    table = [("call", "part", "the judge chose", "agrees with Jamie", "standalone \"must\" on his line")]
    for r in rows:
        table.append((r["call"], r["part"], said[r["chose"]], "yes" if r["agrees"] else "NO",
                      ", ".join(r["standalone_must"]) or ("none" if musts is not None else "not run")))
    widths = [max(len(str(row[i])) for row in table) for i in range(len(table[0]))]
    for row in table:
        print("  ".join(str(cell).ljust(w) for cell, w in zip(row, widths)).rstrip())
    print()
    notes = list(odd)
    notes += [f"P{n:02d} is not a pair in the key" for n in sorted(verdicts)
              if n not in {dl.pair_number(p) for p in pairs}]
    if musts is None:
        notes.append("standalone.json is not there, so the standalone reviewer was not scored")
    for note in notes:
        print(f"note: {note}")
    agreed = len(rows) - len(misses)
    percent = agreed * 100 // len(rows) if rows else 100
    tally = (f"the judge agreed with Jamie on {agreed} of {len(rows)} calls ({percent}%; at least "
             f"{AGREE_PERCENT}% needed, so {plural(allowed)} allowed)")
    if failed:
        print(f"FAIL: {tally}.")
        for f in failed:
            print(f"  - {f}")
    else:
        print(f"PASS: {tally}"
              + ("" if musts is None else ", and the standalone reviewer raised no \"must\" on a line he preferred")
              + ".")
    if a.json:
        write(os.path.join(folder, "result.json"),
              {"pass": not failed, "judged": len(rows), "agreed": agreed, "agreed_percent": percent,
               "needed_percent": AGREE_PERCENT, "misses_allowed": allowed, "calls": rows, "failed": failed,
               "standalone_scored": musts is not None, "notes": notes})
        print(f"Result written to {shown(os.path.join(folder, 'result.json'), a.root)}.")
    return 1 if failed else 0


# --------------------------------------------------------------- examples ---

def norm(text):
    return dl.even(dl.straighten(text)) if isinstance(text, str) else ""


def quoted_in(quote, line):
    """Are the quoted words in the line, in order? "..." stands for words left out."""
    at, line = 0, norm(line)
    for piece in re.split(r"\s*(?:\.\.\.|\u2026)\s*", norm(quote)):
        if not piece:
            continue
        found = line.find(piece, at)
        if found < 0:
            return False
        at = found + len(piece)
    return True


def example_faults(root, guides=GUIDES):
    """(how many marked examples were read, [what is wrong with them])."""
    calls = {c["id"]: c for c in load_calls(root)}
    count, faults = 0, []
    paths = sorted(p for g in guides for p in glob.glob(os.path.join(root, g)))
    for path in paths:
        try:
            text = open(path, encoding="utf-8").read()
        except OSError as e:
            stop(f"cannot read {path}: {e}")
        rel = os.path.relpath(path, root)
        for n, raw in enumerate(text.splitlines(), 1):
            line = dl.straighten(raw)
            marks = list(MARKER.finditer(line))
            for i, m in enumerate(marks):
                count += 1
                kind, cid = m.group(1), m.group(2)
                rest = line[m.end():marks[i + 1].start() if i + 1 < len(marks) else len(line)]
                at = f"{rel} line {n}, {kind} (call {cid})"
                call = calls.get(cid)
                if call is None:
                    faults.append(f"{at}: docs/calls.json has no call {cid}")
                    continue
                if rest.count('"') < 2:
                    faults.append(f"{at}: no quoted example follows the marker on that line")
                    continue
                quote = rest[rest.index('"') + 1:rest.rindex('"')]
                side = "better" if kind == "GOOD" else "worse"
                if is_text(call.get("better")) and is_text(call.get(side)):
                    among, name = [call[side]], f'the call\'s "{side}" line'
                else:
                    among = [p for p in call.get("pair") or [] if is_text(p)]
                    name = 'either of the call\'s "pair" lines'
                if not norm(quote) or not any(quoted_in(quote, x) for x in among):
                    faults.append(f"{at}: the quoted words are not in {name}: \"{norm(quote)[:90]}\"")
    return count, faults


def examples(a):
    count, faults = example_faults(a.root)
    for f in faults:
        print(f"  - {f}")
    print(f"calls_check: {count} example(s) marked with a call in the guides, "
          + (f"{len(faults)} not as docs/calls.json has them." if faults else "each as docs/calls.json has it."))
    return 1 if faults else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Jamie's calls as a test set for the line judge, the standalone "
                                             "reviewer and the examples in the guides.")
    ap.add_argument("mode", choices=("prepare", "score", "examples"))
    ap.add_argument("--json", action="store_true", help="score: also write _state/calls/result.json")
    ap.add_argument("--root", default=dl.ROOT, help="repo root (tests)")
    a = ap.parse_args(argv)
    return {"prepare": prepare, "score": score, "examples": examples}[a.mode](a)


if __name__ == "__main__":
    sys.exit(main())
