#!/usr/bin/env python3
"""
Print every bullet, opening point and pick reason on the page, each on its own
line, in a shuffled order, with nothing around them. This is the standalone
reviewer's whole input: a line that only makes sense under its title shows up
as soon as the title is gone.

    python3 scripts/shuffle_bullets.py _state/edition.json

The opening's lead sentence and the who and meta lines are left out on purpose:
they are not lines a reader meets on their own. (scripts/changed_lines.py lists
those too, for the reviewers who do check them.)

Each line starts with a short id, like "[L07]". The map from id back to the
place on the page is written to _state/review/shuffle-map.json (not for the
reviewer). The order is seeded from the run date, so running it again on the
same edition gives the same order.

    --since <older edition.json>   print only lines that are new or changed since
                                   that copy (the re-check after a fix round)
    --map <file>                   write the map somewhere else (tests)
    --resolve <findings.json>      no printing: rewrite a findings file whose
                                   "where" values are short ids ("L07") so they
                                   hold the real place ("sections[0].items[2].bullets[1]"),
                                   keeping the short id in "shuffle_id"
"""

import argparse
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import digestlib as dl

ROLES = ("point", "ai_point", "pick", "bullet")      # the lines a reader meets on their own


def page_lines(edition):
    """(where, role, item id, text) for each line, in page order."""
    return [(where, role, item, " ".join(text.split()))
            for where, text, item, role in dl.iter_texts(edition) if role in ROLES]


def shuffled(edition):
    lines = page_lines(edition)
    random.Random(str(edition.get("run_date"))).shuffle(lines)
    width = max(2, len(str(len(lines))))
    return [(f"L{i:0{width}d}", *line) for i, line in enumerate(lines, 1)]


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"shuffle_bullets: cannot read {path}: {e}", file=sys.stderr)
        sys.exit(2)
    return data


def resolve(findings_path, map_path):
    data, mapping = load(findings_path), load(map_path).get("lines") or {}
    changed = 0
    for f in (data.get("findings") or []) if isinstance(data, dict) else []:
        m = re.fullmatch(r"\[?(L\d+)\]?", str(f.get("where", "")).strip())
        if m and m.group(1) in mapping:
            f["shuffle_id"] = m.group(1)
            f["where"] = mapping[m.group(1)]["where"]
            changed += 1
        elif m:
            print(f"shuffle_bullets: {m.group(1)} is not in {map_path}", file=sys.stderr)
    with open(findings_path, "w", encoding="utf-8") as out:
        json.dump(data, out, indent=1, ensure_ascii=False)
        out.write("\n")
    print(f"{changed} finding(s) in {findings_path} now point at their place on the page.")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Print the page's lines shuffled, for the standalone reviewer.")
    ap.add_argument("edition", nargs="?", help="the edition data, normally _state/edition.json")
    ap.add_argument("--since", help="an older copy of the edition data: print only new or changed lines")
    ap.add_argument("--map", default=os.path.join(dl.REVIEW_DIR, "shuffle-map.json"),
                    help="where the id map is written (default _state/review/shuffle-map.json)")
    ap.add_argument("--resolve", metavar="FINDINGS", help="rewrite short ids in a findings file")
    a = ap.parse_args(argv)
    if a.resolve:
        return resolve(a.resolve, a.map)
    if not a.edition:
        ap.error("the edition data file is needed")
    edition = load(a.edition)
    if not isinstance(edition, dict) or not dl.parse_date(edition.get("run_date")):
        print(f"shuffle_bullets: {a.edition} has no run_date, so there is no seed for the order",
              file=sys.stderr)
        return 2
    lines = shuffled(edition)
    if not lines:
        sys.exit(f"shuffle_bullets: {a.edition} has no bullets, points or picks to print")
    before = {text for _, _, _, text in page_lines(load(a.since))} if a.since else set()
    os.makedirs(os.path.dirname(os.path.abspath(a.map)), exist_ok=True)
    with open(a.map, "w", encoding="utf-8") as f:
        json.dump({"version": edition.get("version"), "run_date": edition.get("run_date"),
                   "lines": {sid: {"where": where, "role": role, "item": item, "text": text}
                             for sid, where, role, item, text in lines}},
                  f, indent=1, ensure_ascii=False)
        f.write("\n")
    for sid, _, _, _, text in lines:
        if text not in before:
            print(f"[{sid}] {text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
