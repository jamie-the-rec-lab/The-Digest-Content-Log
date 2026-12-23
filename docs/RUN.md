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
  from the file it wrote. Open every helper's prompt with the full path of
  this repo and the run date: its brief names files from the repo's root.
- **A helper's own report is not evidence. A check is.** After a helper step,
  run the script named for it and believe the script.
- **You start every helper yourself**, because helpers cannot start helpers.
  Start independent ones in one message so they run in parallel.

## Helpers

| Helper | Model | Effort |
|---|---|---|
| main thread | Fable 5.2, set on the task | default |
| `digest-reader` (step 2), `digest-newsletters`, `digest-reports`, `digest-launches`, `digest-news` | fable | medium |
| `digest-reader` (step 8) | sonnet | medium |
| `digest-editor` | opus | xhigh |
| `digest-fact-checker` | fable | high |
| `digest-cold-reader`, `digest-standalone-reviewer`, `digest-line-judge` | sonnet | medium |
| `digest-standards-reviewer` | fable | medium |

- **Model unavailable:** use the strongest available and log it (for the name
  `fable`, try `claude-fable-5-2` first). The fact-checker never runs below
  the strongest available.
- **Agent type not offered in this session:** read its brief,
  `.claude/agents/<name>.md`, and pass everything below the frontmatter,
  unchanged, as the prompt to a general agent with the model and effort above,
  then add this run's file paths. Tell it to use only the tools on its brief's
  `tools:` line: a general agent is offered far more, and a helper that reads
  strangers' emails or web pages must not hold tools that send or merge.
- **Resume, never restart.** Keep the agent id each helper returns. For a fix
  or a re-check, message that same agent: it still has its sources in context.
  If it cannot be resumed, start one new helper of that type with the edition
  and its own earlier files, and log it. The exceptions are the cold reader and
  the line judge: every round starts a new one, so that it reads cold.
- **No way to start helpers at all:** do steps 0 to 1, then 9 and 10.

Whenever a run will propose nothing, say why before step 9:
`python3 scripts/record_edition.py --not-proposed "<why>"`. Reconcile's exits 10
and 2 have already recorded theirs.

## The steps

**0. Preflight.** `python3 scripts/preflight.py`. It sends TranscriptAPI one
empty request, which cannot use a credit (`--offline` skips it).

- Exit 0: go on. Check the connectors it lists against your tools and log any
  that is missing.
- Exit 1: if `docs/FIXES.md` has an entry for a reason it prints, apply it once
  and run preflight again. Otherwise record the reasons with `--not-proposed`
  and do only steps 9 and 10.

**0b. Reconcile.** `python3 scripts/reconcile.py` settles last week's edition
from its pull request.

- Exit 0, or 11 (closed unmerged, record undone): go on.
- Exit 10 (a pull request from `digest-review` is still open): do steps 1 to 2c
  and 8 to 10, skip 3 to 7, and touch neither the pull request nor
  `digest-review`.
- Exit 2 or anything else (cannot tell): a hard stop. Same steps as exit 10.

**1. Fetch.** `python3 scripts/fetch_all.py` writes `_state/fetch-summary.json`.
It takes 5 to 15 minutes, longer than a command may run in the foreground: run
it in the background and wait to be told it has finished. If it was cut off
(no exit code, no `fetch-summary.json`), run it again the same way: it skips
what is already saved. Exit 0 means it ran, even if some shows failed: never
rerun it for those. Exit 1 or 2: `docs/FIXES.md`.

**2. Read.** Give `digest-reader` helpers the files under `read_now` in
`_state/fetch-summary.json`, at most three each, with the run date. Handovers
from earlier weeks are carried over by the scripts: do not read those sources
again.

**2b. Gather the rest**, at the same time: one each of `digest-newsletters`,
`digest-reports`, `digest-launches` and `digest-news`, with the run date
(`docs/GATHER.md`). If the summary lists files under `hand_to_gatherers`, give
each to the helper for its kind: it writes the missing handover from the
library file.

**2c. Collect.** `python3 scripts/collect_evidence.py` writes
`_state/run-report.json`. Retry each fault it prints once: a rejected handover
goes back to the helper that wrote it with the script's message, an unread
file to a new reader, and a gather helper with no row logged today is started
again. Collect again. What is still wrong is left out and logged with
`--problem`, naming the file or the helper: one bad source never stops the
edition. Exit 1 (nothing at all was
collected) or 2: `docs/FIXES.md`.

Then save, with the commands under "Saving" in `CLAUDE.md` and the outcome
"gathered, edition not yet proposed". Everything fetched and read so far is
now safe: a usage limit or a crash after this loses only the edition.

**3. Edit.** If the collect accepted no handover in the window, record
`--not-proposed "nothing eligible this week"` and go to step 8. Otherwise run
`python3 scripts/preflight.py --new-edition`. Opening the run at step 0 has
already cleared the last edition's working files, so this is a second guard
and normally finds nothing.

Start one `digest-editor` with the run date and the next version (the number
in `digest/version.txt` plus one). It writes `_state/edition.json` and
`_state/edit-notes.md`. `jamie_says` stays `null` in a weekly run. If it
replies that the week is too thin to send (`docs/SELECT.md`), record that with
`--not-proposed` and go to step 8.

**4. Review.** Scripts first:

```
python3 scripts/quote_check.py _state/edition.json
python3 scripts/page_check.py _state/edition.json
python3 scripts/build_page.py _state/edition.json --text
python3 scripts/shuffle_bullets.py _state/edition.json > _state/review/shuffled.txt
```

If one cannot read the edition, resume the editor to mend it first. Then start
the four reviewers together, each with only its input:

- `digest-fact-checker` and `digest-standards-reviewer`: `_state/edition.json`
- `digest-cold-reader`: `_state/page.txt` and the round number, 1
- `digest-standalone-reviewer`: `_state/review/shuffled.txt`

Each writes `_state/review/<reviewer>-r1.json` (`docs/REVIEW.md`). If one wrote
no file, resume it once and ask for it, then start one new helper of that type.
Still nothing from the fact-checker: a hard stop. Still nothing from another:
go on, and log with `--problem` which reviewer wrote no file. Then run
`python3 scripts/shuffle_bullets.py --resolve _state/review/standalone-reviewer-r1.json`.

**5. Fix.** Skip to step 6 only if no file in `_state/review/` holds a finding
of either kind. Otherwise, for round N (1, then 2), first keep a copy of the
edition:

```
cp _state/edition.json _state/review/edition-r<N>.json
```

Then resume the editor with the folder `_state/review/`. It answers every
finding in `response-r<N>.json` and saves the edition.

Then check that no fix left a line worse than it found it:

```
python3 scripts/changed_lines.py _state/review/edition-r<N>.json _state/edition.json
python3 scripts/judge_lines.py _state/review/changed-r<N>.json
```

Start a new `digest-line-judge` with `_state/review/pairs-r<N>.txt`, the round
number and nothing else. It writes `_state/review/judge-r<N>.json`. Then
`python3 scripts/judge_lines.py --apply _state/review/judge-r<N>.json` puts
back each old line the judge found clearer, unless the change answered the
fact-checker, the standards reviewer or a script, or a "must" other than a
cold reader's R7.
Log each line it put back (`_state/review/restored-r<N>.json`) with
`log_decision.py`.
If the judge writes no file, go on without it and log it with `--problem`.

**5b. Re-check.** Run the first three commands of step 4 again, then:

```
python3 scripts/changed_lines.py _state/review/edition-r<N>.json _state/edition.json
python3 scripts/shuffle_bullets.py _state/edition.json --since _state/review/edition-r<N>.json > _state/review/shuffled-r<N+1>.txt
```

- Resume the fact-checker and the standards reviewer with
  `_state/review/changed-r<N>.json` and `response-r<N>.json`.
- Resume the standalone reviewer with `shuffled-r<N+1>.txt` and any finding of
  its own that the editor declined, with the editor's reason.
- Start a new `digest-cold-reader` with `_state/page.txt` and the round number,
  N+1, nothing else.

Each writes `-r<N+1>.json`, even when nothing changed. Resolve the standalone
file as before. If the `-r2.json` files hold a "must", do steps 5 and 5b once
more, with N as 2. If the `-r3.json` files still hold one, resume the editor to
take a fix from the fact-checker or the standards reviewer as given, or cut
(`response-r3.json`), run the two check scripts again, and start no
reviewer. Go on only when both check scripts exit 0 and no "must" is open.

**6. Build and propose.**

```
python3 scripts/run_check.py --pre
python3 scripts/build_page.py _state/edition.json
python3 scripts/page_check.py _state/edition.json --public _state/public.html --links
```

If `run_check.py` exits 1, do what it names. If `page_check.py` exits 1, resume
the editor to mend the link or cut the item, nothing else, then run
`quote_check.py`, `page_check.py` and this step again. Two tries, then a hard
stop. When all three exit 0, push to `digest-review` and open the pull request,
exactly as `docs/PUBLISH.md` section 3 sets out.

**7. Record and save**, as soon as the pull request is open:

```
python3 scripts/record_edition.py _state/edition.json --pr <number> --pr-url <url> --site-commit <sha>
```

If it refuses, mend what it names and run it again. Never propose twice.
Confirm the preview built and record the answer (`docs/PUBLISH.md` section 4).
Then save at once, with the commands under "Saving" in `CLAUDE.md`: step 8 must
not be able to lose the record.

**8. Archive reading.** Give `digest-reader` helpers, with the model overridden
to sonnet, the files under `read_later` in `_state/fetch-summary.json`. Tell
each it is archive reading. Then `python3 scripts/collect_evidence.py` and
`python3 scripts/run_check.py`: the report carries what they find. If a usage
limit cuts this short, log it and leave the rest for next week.

**9. Save** again.

**10. Report.** Run `python3 scripts/health_report.py` and send what it prints
to Slack as one message (`slack.dm` in `config/config.yaml`). Run it again with
`--format email` and send that through Gmail, to the address and with the
subject it prints. If the save failed, add `--save-failed "<why>"` to both. If
Slack or Gmail is missing, send the other and say so in the last message.

Last of all, refresh `digest/email-metrics.json` per "Email figures" in
`docs/SEND_NEWSLETTER.md`, one try, and save once more if it changed. It comes
after the report so that a Resend call that hangs or asks for approval can
never hold the report back. Finish with the last message in `CLAUDE.md`.
