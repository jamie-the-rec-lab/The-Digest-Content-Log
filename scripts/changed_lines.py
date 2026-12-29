#!/usr/bin/env python3
"""
Which lines did a fix round change? Worked out from the two edition files, so
nobody has to trust a list the editor wrote about its own changes.

    python3 scripts/changed_lines.py _state/review/edition-r1.json _state/edition.json

The first file is the copy saved before the fix (the "old"), the second is the
edition as it now stands (the "new"). It prints a JSON list, one object for
every line a reader sees that differs, and writes the same list beside the old
file as changed-r<N>.json, where <N> is the number in the old file's name
(so the command above writes _state/review/changed-r1.json):

    [{"where": "sections[0].items[2].bullets[1]", "old": "<the line before>", "new": "<the line now>",
      "role": "bullet", "item": "<the entry's id>"}]

Covered: the opening's lead sentence, every opening point, the AI point, every
pick's reason, and each entry's title, date, link, who line, meta line and
bullets. Each reviewer's re-check covers exactly this list.

    "where"   the place in the NEW edition. For a line that was cut, the place
              it had in the old one.
    "old"     null for a line that is new (an added bullet, point or entry).
    "new"     null for a line that was cut (with its entry, or on its own).
    "role"    lead, point, ai_point, pick, title, date, url, who, meta or bullet;
              or "link" when a point or pick kept its words but now points at
              another entry (old and new are then the two entry ids).

Entries are matched by id, picks by label, and bullets and points by their
words, so cutting an entry or a bullet does not make every line after it look
changed. An entry that only moved is not a change. An empty list means nothing
a reader sees has changed.

    --round <N>    the number for the output file, when the old file's name has none
    --out <file>   write the list somewhere else

Exit 0 when the comparison was made (even if nothing changed), 2 when a file
cannot be read.
"""

import argparse
import difflib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import digestlib as dl


def text(v):
    """A line as compared: white space closed up. None for an absent line."""
    if not isinstance(v, str) or not v.strip():
        return None
    return " ".join(v.split())


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"changed_lines: cannot read {path}: {e}", file=sys.stderr)
        sys.exit(2)
    if not isinstance(data, dict):
        print(f"changed_lines: {path} must hold one JSON object", file=sys.stderr)
        sys.exit(2)
    return data


def point_text(p):
    if not isinstance(p, dict):
        return None
    return text(" ".join(x for x in (p.get("lead"), p.get("text")) if isinstance(x, str)))


def entries(edition):
    """{id: (where, entry)} in page order. An entry with no id is keyed by its place."""
    out = {}
    for si, ii, where, item in dl.iter_items(edition):
        iid = item.get("id") if isinstance(item.get("id"), str) and item["id"].strip() else f"(no id) {where}"
        out.setdefault(iid, (where, item))
    return out


def align(old, new):
    """Pair two lists of lines by their words. Yields (old index or None, new
    index or None) for every line that is not the same in both."""
    sm = difflib.SequenceMatcher(a=old, b=new, autojunk=False)
    for tag, a0, a1, b0, b1 in sm.get_opcodes():
        if tag == "equal":
            continue
        pairs = min(a1 - a0, b1 - b0)
        for k in range(pairs):                      # rewritten in place
            yield a0 + k, b0 + k
        for k in range(a0 + pairs, a1):             # cut
            yield k, None
        for k in range(b0 + pairs, b1):             # added
            yield None, k


def changed(old, new):
    out = []

    def add(where, before, after, role, item=None):
        if before != after:
            out.append({"where": where, "old": before, "new": after, "role": role, "item": item})

    oop = old.get("opening") if isinstance(old.get("opening"), dict) else {}
    nop = new.get("opening") if isinstance(new.get("opening"), dict) else {}
    add("opening.lead", text(oop.get("lead")), text(nop.get("lead")), "lead")
    opts = [p for p in oop.get("points") or [] if point_text(p)]
    npts = [p for p in nop.get("points") or [] if point_text(p)]
    for i, j in align([point_text(p) for p in opts], [point_text(p) for p in npts]):
        src = npts[j] if j is not None else opts[i]
        add(f"opening.points[{j if j is not None else i}]",
            point_text(opts[i]) if i is not None else None,
            point_text(npts[j]) if j is not None else None, "point", src.get("item"))
    # A point whose words stayed but which now links to another entry.
    def links(p):                                 # a topic links to several entries
        return ", ".join(map(str, p["items"])) if isinstance(p.get("items"), list) else p.get("item")
    was = {point_text(p): links(p) for p in opts}
    for j, p in enumerate(npts):
        if point_text(p) in was and was[point_text(p)] != links(p):
            add(f"opening.points[{j}].item", was[point_text(p)], links(p), "link", links(p))
    oai = oop.get("ai_point") if isinstance(oop.get("ai_point"), dict) else {}
    nai = nop.get("ai_point") if isinstance(nop.get("ai_point"), dict) else {}
    add("opening.ai_point.text", text(oai.get("text")), text(nai.get("text")), "ai_point",
        nai.get("item") or oai.get("item"))
    if oai and nai:
        add("opening.ai_point.item", oai.get("item"), nai.get("item"), "link", nai.get("item"))

    def picks(ed):
        return {p.get("label"): (i, p) for i, p in enumerate(ed.get("picks") or [])
                if isinstance(p, dict) and isinstance(p.get("label"), str)}
    opk, npk = picks(old), picks(new)
    for label in list(npk) + [l for l in opk if l not in npk]:
        oi, op = opk.get(label, (None, {}))
        ni, np_ = npk.get(label, (None, {}))
        at = f"picks[{ni if ni is not None else oi}]"
        add(f"{at}.why", text(op.get("why")), text(np_.get("why")), "pick",
            np_.get("item") or op.get("item"))
        if op and np_:                                # same label, now pointing at another entry
            add(f"{at}.item", op.get("item"), np_.get("item"), "link", np_.get("item"))

    oen, nen = entries(old), entries(new)
    for iid in list(nen) + [i for i in oen if i not in nen]:
        owhere, oit = oen.get(iid, (None, {}))
        nwhere, nit = nen.get(iid, (None, {}))
        where = nwhere or owhere
        for key in ("title", "date", "url", "who", "meta"):
            add(f"{where}.{key}", text(oit.get(key)), text(nit.get(key)), key, iid)
        ob = [text(b) for b in oit.get("bullets") or [] if text(b)]
        nb = [text(b) for b in nit.get("bullets") or [] if text(b)]
        for i, j in align(ob, nb):
            add(f"{nwhere}.bullets[{j}]" if j is not None else f"{owhere}.bullets[{i}]",
                ob[i] if i is not None else None, nb[j] if j is not None else None, "bullet", iid)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="List the lines that differ between two edition files.")
    ap.add_argument("old", help="the copy saved before the fix, normally _state/review/edition-r<N>.json")
    ap.add_argument("new", help="the edition as it now stands, normally _state/edition.json")
    ap.add_argument("--round", type=int, dest="rnd", help="the number for the output file")
    ap.add_argument("--out", help="where to write the list (default: changed-r<N>.json beside the old file)")
    a = ap.parse_args(argv)
    result = changed(load(a.old), load(a.new))
    out = a.out
    if not out:
        m = re.search(r"-r(\d+)\.json$", os.path.basename(a.old))
        rnd = a.rnd if a.rnd is not None else (int(m.group(1)) if m else None)
        if rnd is None:
            print("changed_lines: the old file's name has no round number (edition-r<N>.json). "
                  "Give --round <N> or --out <file>.", file=sys.stderr)
            return 2
        folder = os.path.dirname(os.path.abspath(a.old)) if m else dl.REVIEW_DIR
        out = os.path.join(folder, f"changed-r{rnd}.json")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(json.dumps(result, indent=1, ensure_ascii=False))
    print(f"changed_lines: {len(result)} line(s) differ; list written to {out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
