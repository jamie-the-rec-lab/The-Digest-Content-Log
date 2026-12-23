# FIXES: when something breaks

Open this when a step fails. Each entry is the symptom, the cause and the fix.
Log what happened either way, with `--problem`, or with `--blocked` when it
stops the edition (`CLAUDE.md`, "Nobody is awake"). Never try the same failing
thing more than twice. One bad source never stops the edition.

## Before the run starts

**`preflight.py` says this clone does not contain the tip of `origin/main`.**
Cause: the session's copy of the repo is older than `main`.
Fix: `git merge --no-edit origin/main` (preflight has already fetched it).
Then `git log --oneline origin/main..HEAD` must print nothing: if it lists
commits, the clone holds work that is not on `main`, so stop. Otherwise run
preflight once more.

**`preflight.py` says the template is not intact.**
Cause: `digest/template.html` and its backup differ. One was changed without
the other.
Fix: `git log -3 -- digest/template.html digest/template.backup.html`. The
copy changed by the latest merged pull request is the right one. Copy it over
the other, log it and run `preflight.py` again. If neither was changed that
way, stop.

## Fetching

**`fetch_all.py` exits 1 or 2.**
Cause: 1 means no show could be listed: the machine cannot reach
`www.youtube.com`, which the environment's network settings must allow. 2 means
`config/sources.yaml` could not be read, and the script names the line.
Fix: run it once more. If it fails again it is a step that cannot complete
(`CLAUDE.md`, "When to give up").

**Every episode fails with HTTP 401 or 403, or with 402 or a quota message.**
Cause: the TranscriptAPI key is missing or wrong in the environment's secrets
(401, 403), or the plan has run out (402).
Fix: none from inside a run. Only Jamie can change the environment settings.
Log it with `--blocked`.

**One show's status is "listing failed".**
Cause: a blip or a rate limit. The script has already tried it twice.
Fix: leave it, unless the same show has failed in three runs: then its address
in `config/sources.yaml` needs checking.

**A show's status is "feed empty".**
Cause: the feed read cleanly and lists nothing, so the channel was renamed or
made private, or its address is not in the `/channel/<UC id>/videos` form (an
`@handle` has no feed).
Fix: the address needs correcting in `config/sources.yaml`, by pull request.

**The table says "MORE MAY EXIST BEYOND THE FEED".**
Cause: none of the feed's newest 15 episodes was already held, and the feed
shows no more.
Fix: nothing in a weekly run. Going further back is a job Jamie asks for.

**A whole show's back catalogue is saved as new.**
Cause: its library folder no longer matches its `name` in config, so nothing
held is recognised.
Fix: `git mv` the folder back to the exact name, `git rm` the new copies and
fetch again.

**An episode was saved that is a copy of one already held.**
Cause: a second upload with a new video id and a title the fetcher could not
match.
Fix: add the new id to `_state/skip-ids.txt` with a note, then `git rm` the
copy. Without the line it comes back next week.

## Gathering

**The fetch tool returns a summary of a page, not its text.**
Fix: download the page with `curl` and take the text from the HTML. That is
fetching, not a browser.

**A report PDF gives almost no text.**
Cause: it is a scan.
Fix: `pdftoppm -r 150 -png <file> <prefix>`, then `tesseract` on each image,
inside the helper. If those tools are missing, the report is blocked.

**A newsletter has sent nothing for four weeks.**
Cause: usually a quiet publisher (Remade.md is irregular). It can also mean
the sender address changed or the subscription lapsed.
Fix: search Gmail once for the newsletter's name, with no sender. Log either
the new address, for a config fix, or that Jamie needs to check the
subscription. No Gem Newsletter issue had arrived by 22 December 2026.

**A library folder appears twice, one name with `%20` in it.**
Cause: a helper wrote the name URL-encoded.
Fix: `git mv` the files into the folder with real spaces and run
`collect_evidence.py` again.

**An index or TSV line is wrong.**
Fix: change the one field in the one line. Never find and replace across the
file: the paths contain the same words as the tags.

**A helper stopped before finishing its files.**
Cause: it ran out of room.
Fix: `collect_evidence.py` names the files still unread. Give them to a fresh
reader, three at most. A file still unread after that is logged and left out.

**`collect_evidence.py` rejects a handover.**
Cause: a field is missing or wrong, or a quote is not in the source file. The
script says which, and moves the file to `_state/evidence/rejected/`.
Fix: resume the helper that wrote it, once, with the script's message
(`docs/RUN.md` step 2c). Rejected again: leave the item out and log it. Never
mend a handover yourself.

**`collect_evidence.py` exits 1 or 2.**
Cause: 1 means nothing at all was collected: no fetch today, no gather row, no
usable handover, so steps 1 to 2b did not happen. 2 means
`config/sources.yaml` could not be read.
Fix: for 1, do those steps and collect again. For 2, see "`fetch_all.py` exits
1 or 2".

**`collect_evidence.py` says a gather job logged no row today.**
Cause: that helper did not run, or stopped before it finished.
Fix: start that helper once more. If it fails again, log it with `--problem`
under its own name and go on without that collection.

**A file will not delete.**
Fix: use `git rm`. If a safety check refuses that too, leave the file and log
it. Never fail a run over it.

## Checks and building

**`page_check.py --links` reports a link that is gone (404 or 410).**
Fix: resume the editor to replace the link from the item's library file or cut
the item. A link it only "could not verify" (a bot check, a timeout) does not
block the edition: leave it.

**A reviewer wrote no findings file.**
Fix: `docs/RUN.md` step 4 says what to do. Only the fact-checker's absence
stops the edition.

**The edition to edit has no data file.**
Cause: Version 13 and earlier were built before the page was made from data,
so they have no `digest/published/<monday>-v<N>.json`.
Fix: it cannot be edited as `docs/PUBLISH.md` section 5 says. Tell Jamie. If
he still wants the change, write that edition's data by hand in the format of a
later `.json`, and change nothing until `build_page.py` gives a page that says
what the archived `.html` says.

## Proposing and recording

**`reconcile.py` exits 10 at the propose step, or GitHub says a pull request
already exists for `digest-review`.**
Cause: a pull request from that branch is open: last week's edition, an edit
or a roll back. It is Jamie's to merge or close.
Fix: none. Never reset the branch, push to it, or close or reuse the pull
request. Propose nothing and log its link with `--blocked`. The one exception
is a pull request this run opened itself a moment ago, in an earlier try of
the same step: its title is this edition's, `digest: Version <N> - <Monday
date>`. Record that one and push nothing more. To see what is open:
`gh api "repos/jamie-the-rec-lab/thereclab-site/pulls?head=jamie-the-rec-lab:digest-review&state=open" --jq '.[] | .number, .html_url, .title'`.

**The staged diff lists other files.**
Fix: `git -C ../thereclab-site restore --staged <file>` for each. Only
`digest/index.html` goes up.

**A push or commit is refused by a safety check.**
Fix: do not work round it. Propose nothing, run
`python3 scripts/record_edition.py --not-proposed "<why>"` and log it with
`--blocked`.

**The preview does not show the new version after ten minutes.**
Fix: record with `--preview-built no`. Do not push again to hurry Vercel.

**The edition was proposed but `record_edition.py` did not finish.**
Fix: run it again with the same arguments, or next week repeats this week's
items. Never propose again.

**`reconcile.py` exits 2.**
Cause: it could not read the pull request: `gh` is not signed in to the site
repo, the network is down, or `_state/pending-review.json` is damaged.
Fix: run `gh auth status` and try once more. If `gh` cannot be used and the
GitHub connector can, save the two answers the script asks GitHub for (its
header names them) to files and pass them with `--pr-json` and
`--open-prs-json`. Otherwise it is a hard stop.

**A merged edition is wrong.**
Fix: `docs/PUBLISH.md`, "Rolling back". Only on Jamie's word.

**A merged edition is abandoned.**
Cause: it was rolled back and Jamie does not want it mended, so its items
should be free to run again.
Fix, in the session and on his word: delete from `digest/featured-log.tsv` the
rows whose first column is that edition's `run_date` (it is in the edition's
`.json` in `digest/published/`), set `digest/version.txt` back by one, and
leave the archive files where they are. Log it and save at once: `preflight.py`
stops a run whose featured log is shorter than the one on `main`.

**The public site has not changed after a merge.**
Cause: the merge worked and the deployment did not.
Fix: check the page itself, then tell Jamie. Do not touch the repo again.

## Sending

**A Resend tool is waiting for approval during a weekly run.**
Fix: the run sends nothing, so do not approve it or wait for it. Log it with
`--blocked`.

**A Resend call is refused by the session's permission check.**
Fix: do not work round it. Tell Jamie. When he has confirmed in his own words,
try once more. If it is refused again, leave the broadcast as a draft for him
to schedule in Resend.

**The reply-to on a broadcast is blank.**
Cause: Resend dropped it.
Fix: set it with `update-broadcast` and read it back. If it will not hold,
Jamie sets it in Resend. Never schedule without it.

**The email is missing something the page has.**
Cause: the page's shape changed and `scripts/build_email.py` does not know it.
Fix: send nothing. The script needs changing, by pull request.

## Picking a run back up

- **A step failed partway.** Run it again. Scripts skip what is already saved.
- **The run died and is restarted on Monday.** The edition keeps that Monday's
  date. The window ends on the day the run really happens.
- **A whole run was missed.** Run as normal: one edition from the bigger pool,
  never two. Only newsletters can be lost, so after two missed runs widen
  their Gmail search to `newer_than:21d`.

## The same fault three times

A fault logged in three runs is no longer a hiccup. Count them:

```
grep -v "^#" _state/RUN_LOG.tsv | cut -f3 | sort | uniq -c | sort -rn | head
```

A weekly run cannot change a script or the config. It logs the fault once more,
starting "third time:", with what would fix it. In a session with Jamie, fix it
properly by pull request and add or remove its entry here.
