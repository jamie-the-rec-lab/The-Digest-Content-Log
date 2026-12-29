# TheRecLab digest

A weekly job that keeps a library of recruiting content up to date and, from
it, proposes one digest page a week for Jamie to review. Nothing reaches the
public site or a subscriber's inbox until he says so.

## Start here

- **How the job runs:** `CLAUDE.md` (the rules for every session), then
  `docs/RUN.md` (the steps).
- **Why a rule exists:** `docs/WHY.md`.
- **What changed, and when:** `docs/CHANGELOG.md`.

## Folders

| Folder | What is in it |
|---|---|
| `docs/` | The guides, listed below. |
| `.claude/agents/` | One brief for each helper. The brief is the helper's whole job: guides are named in it, never copied into it, except the few codes a reviewer who must read nothing else needs. The roster, with each helper's model and effort, is in `docs/RUN.md`. |
| `config/` | `sources.yaml`: every show, newsletter and vendor tracked, with its display name and credit. `config.yaml`: the site repo, the review address, the Slack target, the schedule. |
| `scripts/` | The tools, listed below. |
| `library/` | The archive, in six collections: `podcasts` (recruiting shows), `tech` (AI and tech shows), `newsletters`, `reports`, `news` (launches and AI news) and `adhoc` (one-offs added by hand). Each has `transcripts/`, `INDEX.md`, `TAXONOMY.md` and `episode_summaries.tsv`. |
| `digest/` | `template.html`, `version.txt`, `featured-log.tsv` (what has run, never pruned), `builds/` (this edition's build copy, whose newsletter links are Gmail permalinks that open only for the mailbox owner), `published/` (every edition as proposed, never deleted), `email-metrics.json`. |
| `_state/` | The run's working files: `run.json`, `fetch-summary.json`, `evidence/items/` (one handover per item, carried over until the item is featured or leaves the window), `evidence/rejected/` (handovers that failed validation), `run-report.json`, `edition.json` (the page as data), `review/` (findings and answers), `run-check.json`, `publish-report.json`, `pending-review.json`, `skip-ids.txt` (videos the fetcher never saves) and `RUN_LOG.tsv` (every problem and decision, appended, never pruned). |
| `tests/` | Shell tests for the page, email and record scripts, with fixtures. They touch nothing in the repo. |

## Documents

Read during the weekly run:

| File | Holds | Read by |
|---|---|---|
| `CLAUDE.md` | What must never happen, the standing decisions, where to start | every session |
| `docs/RUN.md` | The steps, the helpers, their models and effort | the main thread |
| `docs/GATHER.md` | How each collection is gathered | the main thread, gather helpers |
| `docs/READING.md` | The library summary and the handover: two outputs from one read | readers, gather helpers |
| `docs/READER.md` | Who the digest is for, and the voice | readers, the editor, reviewers |
| `docs/SELECT.md` | What gets in, how big, in what order, the topics | the editor |
| `docs/STYLE.md` | How a line, an entry and the top of the page are written | readers, the editor, reviewers |
| `docs/calls.json` | The lines Jamie compared and what he said: the standard, and the test set | the editor, anyone changing the rules |
| `docs/PREFERENCES.md` | What Jamie has said he wants, dated, in his words | the editor, the standards reviewer |
| `docs/REVIEW.md` | The reviewers, the catalogue of findings, the fix loop | the main thread, the editor, reviewers |
| `docs/PUBLISH.md` | Build, propose, record, edit after review, roll back | the main thread, edit sessions |

Outside the weekly run:

| File | Holds |
|---|---|
| `docs/SEND_NEWSLETTER.md` | The test email and the broadcast, only when Jamie asks. The email figures. |
| `docs/FIXES.md` | Known faults and what to do about each |
| `docs/WHY.md` | The incident and the reasoning behind each rule |
| `docs/HOW_TO_QUERY.md` | Searching the library |
| `docs/DATA_RECORD.md` | The record of what personal data is held, and why |
| `docs/CHANGELOG.md` | Every change to a document or script, newest first |

## Scripts

In the order the run uses them. Run each as `python3 scripts/<name>` unless its
row says otherwise.

| Script | What it does |
|---|---|
| `preflight.py` | Checks the session before any work (up to date with `main`, template, config, featured log, access to the site repo), then clears last week's gathering files |
| `reconcile.py` | Settles last week's edition from the state of its pull request |
| `fetch_all.py` | Runs every show through the fetcher, parks failures and tries them once more |
| `fetch_transcripts.py` | Saves one show's new episodes. Skips an episode already held, by video id |
| `collect_evidence.py` | Merges the helpers' side files, rebuilds the indexes, validates every handover, writes `_state/run-report.json` |
| `build_index.py` | Rebuilds one collection's index |
| `check_summaries.py` | Checks summary blocks against `docs/READING.md` |
| `quote_check.py` | Confirms every quote and figure on the page is in its source file |
| `page_check.py` | Checks the edition: shape, labels, counts, banned words, the window and featured-log gates, links |
| `shuffle_bullets.py` | Prints every bullet in shuffled order, for the standalone reviewer |
| `judge_lines.py` | Lays out each fixed line beside the one it replaced for the line judge, then puts back an old line that was clearer |
| `calls_check.py` | Tests the line judge and the standalone reviewer against the lines Jamie compared (`docs/calls.json`) |
| `changed_lines.py` | Lists every line of the page that differs between two copies of the edition, for a re-check |
| `build_page.py` | Builds the page from `_state/edition.json` and the template: a build copy and a public copy |
| `record_edition.py` | Writes the version, the featured-log rows, the archive copy and the two review files |
| `run_check.py` | Answers "did the run do what a run does?" |
| `health_report.py` | Prints the Slack message and the email to Jamie |
| `log_decision.py` | Appends a decision or a problem to `_state/RUN_LOG.tsv` |
| `digestlib.py`, `runlog.py` | Shared code, never run directly: the fixed names, config readers and date rules, and the record each script keeps in `_state/run-events.jsonl` |
| `build_email.py` | Turns a built page into the subscriber email. Send sessions only |
| `cloud_setup.sh` | A record of the cloud environment's set-up script, never run by the job. Change both copies together |

## The scheduled task

The job runs every Sunday at 14:20 UK time in a Claude Code cloud session
(`schedule:` in `config/config.yaml`). Each run starts on a new machine with
this repo cloned, so only what is pushed survives.

- **Connectors:** Slack (the report), Gmail (newsletters in, the report out)
  and GitHub (the site repo). Resend is attached by Jamie's choice, for the
  delivery figures and for his own send sessions.
- **Secrets:** the TranscriptAPI key sits in the environment's secrets and is
  added to requests automatically. No script reads or prints it.
- **The stored prompt** should say only this. A rule repeated there drifts from
  `CLAUDE.md`:

  > Run the weekly TheRecLab digest. This is a real run. Follow CLAUDE.md in
  > jamie-the-rec-lab/The-Digest-Content-Log exactly. Propose the edition, never
  > merge it. Nobody is watching: decide, log it, carry on.

Only Jamie can change the stored prompt, the connectors and the secrets.

## Changing things

One change at a time, through a pull request, with a line in
`docs/CHANGELOG.md`. Three rules keep the guides short:

1. A new rule replaces an old one.
2. A rule has one home. Other documents point at it.
3. If a script can do it, it is not a rule.

To add or remove a source, edit `config/sources.yaml`. Every script reads
names, display names and credits from there.

## Words used here

- **Collection:** one body of library content with its own folder, index, tags
  and summary file.
- **Library name, display name:** a source's folder name, and what readers see.
  They differ for PromptMates (shown as PromptMates Live) and RecOps Collective
  (shown as RecOps Roundup).
- **Item id:** how an item is remembered so it never repeats. The library path
  `Folder/file.md`, using the library name, or the URL for a launch or news
  item.
- **Featured log:** `digest/featured-log.tsv`, one row for every item that has
  run.
- **Window:** the 8 weeks that end on the run date. Nothing older is eligible.
- **Summary block:** the written summary at the top of a transcript, between
  `<!--SUMMARY-->` markers.
- **Handover:** one file per item that tells the editor what the piece is, with
  quotes to back it. It is carried over from week to week until the item is
  featured or leaves the window.
- **Edition:** `_state/edition.json`, the page as data.
- **Point:** one of up to five linked lines at the top of Version 14. Older editions had an opening and up to three picks (Listen, Read, Try). From Version 15 the page has topics instead.
- **Topic:** one of two or three lines at the top of the page: a discussion that two or more entries are having, with links to them.
- **Finding:** one problem a reviewer or a check script reports, with a code.
- **Build copy, public copy:** the same page twice. The build copy links
  newsletters by Gmail permalink, which opens only for the mailbox owner. The
  public copy uses public links, and is what is proposed and archived.
- **Teaser:** a clip under about 700 words, or a short one titled as a trailer
  or preview. Filed in `_teasers` and ignored by everything else.
- **Gap:** something that could not be read or confirmed. It is recorded and
  left out, never filled.

## Open jobs outside the weekly run

**The summary backlog.** Every podcast and tech episode should carry a summary
block. On 22 December 2026, 750 older files did not: 588 in `podcasts`, 160 in
`tech`, 2 in `adhoc`. `python3 scripts/check_summaries.py` prints the current
count. Work it off in a session Jamie starts, never in the weekly run:

- newest first, at most three files to a helper, on Sonnet or better
- the summary block only, as `docs/READING.md` sets out: no TSV line and no
  handover, because those files already have their index line
- after each batch, run `check_summaries.py` and `build_index.py <collection>`
  and mend what they report before starting the next
