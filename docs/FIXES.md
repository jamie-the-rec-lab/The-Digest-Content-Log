# FIXES: when something breaks

Open this when a step fails. Each entry is the symptom, the cause and the fix.
Log what happened either way:
`python3 scripts/log_decision.py --problem "<source>" "<what went wrong>"`.
Never try the same failing thing more than twice (`CLAUDE.md`, "When to give
up").

## Fetching

**`fetch_all.py` exits 1 or 2.**
Cause: 1 means no show could be listed, so the machine cannot reach
`www.youtube.com`, which the environment's network settings must allow. 2 means
`config/sources.yaml` could not be read, and the script names the line.
Fix: run it once more. If it fails again the run cannot fix it: it is a step
that cannot complete (`CLAUDE.md`, "When to give up").

**Every episode fails with HTTP 401 or 403, or with 402 or a quota message.**
Cause: the TranscriptAPI key is missing or wrong in the environment's secrets
(401, 403), or the plan has run out (402).
Fix: none from inside a run. Only Jamie can change the environment settings.
Report it first in the message.

**One show's status is "listing failed".**
Cause: a blip or a rate limit. The script has already tried it twice.
Fix: leave it. Only if the same show fails in three runs is its address in
`config/sources.yaml` worth checking.

**A show's status is "feed empty".**
Cause: the feed read cleanly and lists nothing, so the channel was renamed or
made private, or its address is not in the `/channel/<UC id>/videos` form (an
`@handle` has no feed).
Fix: the address needs correcting in `config/sources.yaml`, by pull request.

**The table says "MORE MAY EXIST BEYOND THE FEED".**
Cause: none of the newest 15 episodes was already held. The feed shows no more
than 15.
Fix: nothing in a weekly run. Going further back is a separate job that Jamie
asks for.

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
Cause: usually a quiet publisher (Remade.md and AI & I are irregular). It can
also mean the sender address changed or the subscription lapsed.
Fix: search Gmail once for the newsletter's name, with no sender. If issues
are arriving from another address, log the address for a config fix. If
nothing is arriving, say so in the report: Jamie needs to check the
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
Fix: `collect_evidence.py` lists the files with no summary. Give them to a
fresh reader, three at most.

**`collect_evidence.py` refuses a handover as left over from an earlier run.**
Cause: last week's file is still in `_state/evidence/items/`, which
`preflight.py` normally clears.
Fix: `git rm` the files it names and run it again.

**`collect_evidence.py` says a gather job logged no row today.**
Cause: that helper did not run, or stopped before it finished.
Fix: start that helper once more. If it fails again, log it and go on without
that collection.

**A file will not delete.**
Cause: a safety check.
Fix: use `git rm`. If that is refused too, leave the file and log it. Never
fail a run over it.

## Checks and building

**`preflight.py` says the template is not intact.**
Cause: `digest/template.html` and its backup differ. One was changed without
the other.
Fix: `git log -3 -- digest/template.html digest/template.backup.html`. The
copy changed by the latest merged pull request is the right one. Copy it over
the other, log it and run `preflight.py` again. If neither was changed that
way, stop.

**`page_check.py --links` reports a link that is gone (404 or 410).**
Fix: resume the editor to replace the link from the item's library file or cut
the item. A link it only "could not verify" (a bot check, a timeout) does not
block the edition: leave it.

## Proposing and recording

**The staged diff lists other files.**
Fix: `git restore --staged <file>` for each. Only `digest/index.html` goes up.

**A push or commit is refused by a safety check.**
Fix: do not work round it. Propose nothing, run
`record_edition.py --not-proposed "<why>"` and report it.

**GitHub says a pull request already exists for `digest-review`.**
Cause: an earlier try in this run opened it.
Fix: use that one:
`gh api "repos/jamie-the-rec-lab/thereclab-site/pulls?head=jamie-the-rec-lab:digest-review&state=open" --jq '.[0] | .number, .html_url'`.

**The preview does not show the new version after ten minutes.**
Cause: the Vercel build failed or is slow.
Fix: record with `--preview-built no` and say so in the report. Do not push
again to hurry it.

**The edition was proposed but `record_edition.py` did not finish.**
Cause: nothing looks broken, and next week would repeat this week's items.
Fix: run it again with the same arguments. Never propose again.

**`reconcile.py` exits 2.**
Cause: it could not read the pull request: `gh` is not signed in to the site
repo, the network is down, or `_state/pending-review.json` is damaged.
Fix: run `gh auth status` and try once more. If `gh` cannot be used and the
GitHub connector can, save the pull request's JSON to a file and run
`python3 scripts/reconcile.py --pr-json <file>`. Otherwise it is a hard stop.

**A merged edition is wrong.**
Fix: `docs/PUBLISH.md`, "Rolling back". Only on Jamie's word.

**The public site has not changed after a merge.**
Cause: the merge worked and the deployment did not.
Fix: check the page itself, then Vercel, before touching the repo again. Tell
Jamie.

## Sending

**A Resend tool is waiting for approval during a weekly run.**
Cause: something has gone wrong: the run sends nothing.
Fix: do not approve it or wait for it. Log it and say so first in the report.

**A Resend call is refused by the session's permission check.**
Fix: do not work round it. Tell Jamie. When he has confirmed in his own words,
try once more. If it is refused again, leave the broadcast as a draft for him
to schedule in Resend.

**The reply-to on a broadcast is blank.**
Cause: Resend dropped it.
Fix: set it with `update-broadcast` and read it back. If it will not hold,
Jamie sets it in Resend. Never schedule without it.

**The email is missing something the page has.**
Cause: the page's shape changed and `scripts/build_email.py` does not know the
new shape.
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
