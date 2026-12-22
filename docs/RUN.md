# RUN: the weekly run, step by step

You are the main thread. You run scripts, start helpers, pass file paths and
make stop or go calls. You never write or change a word of the page. Work down
the steps in order, from the repo root. If a step fails partway, run it again:
the scripts skip what is already saved. If it fails twice, `docs/FIXES.md`.

## Habits for the whole run

- **Heavy reading happens only in helpers.** You never open a source: a
  transcript, an email body, a report, a web page. You read script output,
  findings files and `_state/edit-notes.md`.
- **Hand over by file, not by memory.** Give a helper paths. Take its result
  from the file it wrote.
- **A helper's own report is not evidence. A check is.** After a helper step,
  run the script named for it and believe the script.
- **You start every helper yourself**, because helpers cannot start helpers.
  Start independent ones in one message so they run in parallel.

## Helpers

Each brief is `.claude/agents/<name>.md`.

| Helper | Model | Effort |
|---|---|---|
| main thread | Fable 5.2, set on the task | default |
| `digest-reader` (step 2), `digest-newsletters`, `digest-reports`, `digest-launches`, `digest-news` | fable | medium |
| `digest-reader` (step 8) | sonnet | medium |
| `digest-editor` | opus | xhigh |
| `digest-fact-checker` | fable | high |
| `digest-cold-reader`, `digest-standalone-reviewer` | sonnet | medium |
| `digest-standards-reviewer` | fable | medium |

- **Model unavailable:** use the strongest available and log it. If the name
  `fable` is not accepted, use `claude-fable-5-2` and log it. The fact-checker
  never runs below the strongest available.
- **Agent type not offered in this session:** read the brief file and pass
  everything below its frontmatter, unchanged, as the prompt to a general
  agent with the model and effort above, then add this run's file paths.
- **Resume, never restart.** Keep the agent id each helper returns. For a fix
  or a re-check, message that same agent: it still has its sources in context.
  Only if it cannot be resumed, start one new helper of that type with the
  edition and its own earlier files, and log it.
- **No way to start helpers at all:** do steps 0 to 1, then 9 and 10. Propose
  nothing.

Whenever a run will propose nothing, say why before step 9:
`python3 scripts/record_edition.py --not-proposed "<why>"`. Reconcile's exits 10
and 2 have already recorded theirs.

## The steps

**0. Preflight.** `python3 scripts/preflight.py`. Exit 0: go on. It has cleared
what last week's gathering left, and it lists the connectors the run expects:
check them against your tools and log any that is missing. Exit 1: do only
steps 9 and 10, with its printed reasons first in the report.

**0b. Reconcile.** `python3 scripts/reconcile.py` reads
`_state/pending-review.json` and the state of last week's pull request.

- Exit 0 (nothing pending, or merged) or 11 (closed unmerged, record undone):
  go on.
- Exit 10 (still open): do steps 1 to 2c and 8 to 10, skip 3 to 7, leave the
  files in `_state/carried.txt` unread, and touch neither the pull request nor
  `digest-review`.
- Exit 2 or anything else (cannot tell): a hard stop. Same steps as exit 10.

**1. Fetch.** First list the files earlier runs gathered that no edition has
been built from. Usually there are none:

```
LAST=$(grep -v '^#' digest/featured-log.tsv | cut -f1 | sort | tail -1)
find library/*/transcripts -name '20[0-9][0-9]-[0-9][0-9]-[0-9][0-9]-*.md' -not -path '*/_*' | awk -F/ -v d="$LAST" 'substr($NF,1,10) > d' > _state/carried.txt
```

Then `python3 scripts/fetch_all.py`. It reads `config/sources.yaml`, saves new
episodes under `library/`, skips duplicates, retries failures once and writes
`_state/fetch-summary.json`. Exit 0 means it ran, even if some shows failed:
never rerun it for those. Exit 1 or 2: `docs/FIXES.md`.

**2. Read.** The candidates are the saved files in that summary whose name
starts with a date inside the 8 week window (`docs/GATHER.md`, section 1), and
every file in `_state/carried.txt`: handovers are cleared when a run opens, so
a week gathered with no edition is read again. Start `digest-reader` helpers,
at most three files each, with the paths, the run date and the kind of any
file that is not a podcast or tech transcript. Per file, a reader writes the
summary block where one is due, a TSV line in a side file and a handover in
`_state/evidence/items/` (`docs/READING.md`).

**2b. Gather the rest**, at the same time: one each of `digest-newsletters`,
`digest-reports`, `digest-launches` and `digest-news`, with the run date
(`docs/GATHER.md`). Each writes library files and a handover per item.

**2c. Collect.** `python3 scripts/collect_evidence.py` merges the side files,
rebuilds the indexes, validates every handover and writes
`_state/run-report.json`. For a refused handover, resume the helper that wrote
it, once, with the script's message. Give a file with no summary to a new
reader. Run it again. Still refused: leave the item out and log it.

**3. Edit.** Clear last week's working files:

```
git rm -rq --ignore-unmatch _state/review _state/edition.json _state/edit-notes.md
mkdir -p _state/review
```

Start one `digest-editor` with the run date and the next version (the number
in `digest/version.txt` plus one). It reads the handovers and the last three
editions in `digest/published/`, and writes `_state/edition.json` and
`_state/edit-notes.md`. `jamie_says` stays `null` in a weekly run.

**4. Review.** Scripts first:

```
python3 scripts/quote_check.py _state/edition.json
python3 scripts/page_check.py _state/edition.json
python3 scripts/build_page.py _state/edition.json --text
python3 scripts/shuffle_bullets.py _state/edition.json > _state/review/shuffled.txt
```

If a script cannot read the edition (exit 2), resume the editor to mend it
first. Then start the four reviewers together, each with only its input:

- `digest-fact-checker` and `digest-standards-reviewer`: `_state/edition.json`
- `digest-cold-reader`: `_state/page.txt`
- `digest-standalone-reviewer`: `_state/review/shuffled.txt`

Each writes `_state/review/<reviewer>-r1.json` (`docs/REVIEW.md`). Then run
`python3 scripts/shuffle_bullets.py --resolve _state/review/standalone-reviewer-r1.json`.

**5. Fix.** Skip to step 6 only if no file in `_state/review/` holds a finding
of either kind. Otherwise follow "The loop" in `docs/REVIEW.md` from its step 3.
Before fix round N (1, then 2), keep a copy of the edition, then resume the
editor with the folder `_state/review/`:

```
cp _state/edition.json _state/review/edition-r<N>.json
```

**5b. Re-check.** After each fix, run the four commands of step 4 again, with
`--since _state/review/edition-r<N>.json` added to the last and its output sent
to `shuffled-r<N+1>.txt`. Resume each reviewer: the standalone reviewer with
that file, the others with `response-r<N>.json`. Resolve the standalone file as
before. After round 2 the editor only cuts. Go on only when both check scripts
exit 0 and no "must" is open.

**6. Build and propose.**

```
python3 scripts/run_check.py --pre
python3 scripts/build_page.py _state/edition.json
python3 scripts/page_check.py _state/edition.json --public _state/public.html --links
```

If `run_check.py` fails, do what it names. If `page_check.py` fails, resume the
editor to mend the link or cut the item, then build again. Two tries, then it
is a hard stop: do not propose. When all three exit 0, push to `digest-review`
and open the pull request, exactly as `docs/PUBLISH.md` section 3 sets out.

**7. Record**, as soon as the pull request is open:

```
python3 scripts/record_edition.py _state/edition.json --pr <number> --pr-url <url> --site-commit <sha>
```

It writes the version, the featured-log rows, the archive copy,
`_state/pending-review.json` and `_state/publish-report.json`. If it refuses,
mend what it names and run it again. Never propose twice. Then confirm the
preview built and record the answer (`docs/PUBLISH.md` section 4).

**8. Archive reading.** Start `digest-reader` helpers, with the model
overridden to sonnet, for the saved files outside the window. Tell each it is
archive reading: summary block and TSV line only. Then
`python3 scripts/collect_evidence.py` and `python3 scripts/run_check.py`: the
report carries what they find. If a usage limit cuts this step short, log it
and leave the rest for next week.

**9. Save.** Refresh `digest/email-metrics.json` per "Email figures" in
`docs/SEND_NEWSLETTER.md`, one try. Then commit and push as `CLAUDE.md` says.

**10. Report.** Run `python3 scripts/health_report.py` and send what it prints
to Slack as one message (`slack.dm` in `config/config.yaml`). Run it again with
`--format email` and send that through Gmail, to the address and with the
subject it prints. If the push in step 9 failed, add `--save-failed "<why>"` to
both. If you logged anything after step 9, save again. Finish with the last
message in `CLAUDE.md`.
