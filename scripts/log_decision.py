#!/usr/bin/env python3
"""
Record a decision or a problem in _state/RUN_LOG.tsv, so it reaches the report.

    python3 scripts/log_decision.py "<source>" "<what was decided and why>"
    python3 scripts/log_decision.py --problem "<source>" "<what went wrong>"

source  the show, newsletter, vendor, report, script or step it is about
what    one or two plain sentences: what happened or was decided, and why

By default the row is a decision: a judgement call nobody needs to act on
unless they disagree. The report lists these under "Decisions made".

  --problem              something is missing or broken (logged as "degraded")
  --blocked              it stopped the edition (logged as "blocked")
  --noted                worth watching, nothing to do
  --phase "<step>"       which step of docs/RUN.md, e.g. "2b gather"
  --resolved yes|no      defaults to yes for a decision or a note, no for a problem

A row that starts "ran:" (the line each gather helper logs when it finishes) is
filed as a note, not a decision. The same row is never written twice on one day,
so running a command again does no harm. Tabs and line breaks are flattened.

The log is appended to and never pruned. Columns: date, phase, source, what
happened, severity (blocked, degraded, noted or decision), resolved.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import digestlib as dl


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("source")
    ap.add_argument("what")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--problem", action="store_true")
    g.add_argument("--blocked", action="store_true")
    g.add_argument("--noted", action="store_true")
    g.add_argument("--severity", choices=dl.SEVERITIES, default=None)
    ap.add_argument("--phase", default="-")
    ap.add_argument("--resolved", choices=["yes", "no"], default=None)
    ap.add_argument("--date", default=None, help="override today, YYYY-MM-DD (tests)")
    ap.add_argument("--root", default=dl.ROOT, help="repo root (tests)")
    a = ap.parse_args()

    if not a.source.strip() or not a.what.strip():
        print("log_decision: both a source and what happened are needed")
        sys.exit(2)
    severity = a.severity or ("degraded" if a.problem else "blocked" if a.blocked
                              else "noted" if a.noted else "decision")
    if severity == "decision" and a.what.strip().lower().startswith("ran:"):
        severity = "noted"
    row = dl.log_row(a.source, a.what, severity=severity, phase=a.phase, resolved=a.resolved,
                     date=dl.today(a.date).isoformat(), root=a.root)
    if row is None:
        print("already logged today, nothing added")
    else:
        print(f"logged ({severity}): {a.source.strip()}: {' '.join(a.what.split())[:120]}")


if __name__ == "__main__":
    main()
