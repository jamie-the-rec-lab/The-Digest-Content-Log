# PUBLISH: reconcile, build, propose, record, edit

Steps 0b, 6 and 7 of `docs/RUN.md`, and what a session does when Jamie asks for
a change afterwards. Three rules hold:

- **The run never merges** and never pushes to the site's `main`. In a session,
  merging happens only on Jamie's own word (`docs/SEND_NEWSLETTER.md`).
- **In the site repo this job changes one file, `digest/index.html`.** Nothing
  else there is touched, `api/subscribe.js` included.
- **Nobody edits HTML or the template by hand.** The page is built from
  `_state/edition.json`. To change the page, change that file and build again.

Every command below is run from this repo's root. The site repo is cloned
beside it, at `../thereclab-site`.

## 1. Reconcile

`docs/RUN.md` step 0b runs `python3 scripts/reconcile.py` and says what each
exit means. The rule behind it: **never overwrite a pull request Jamie has
open.** Section 3 applies it.

## 2. Check and build

Once `quote_check.py`, `page_check.py` and the review loop in `docs/REVIEW.md`
have passed with no "must" left open:

```
python3 scripts/build_page.py _state/edition.json
python3 scripts/page_check.py _state/edition.json --public _state/public.html --links
```

The first prints the edition line, `Version <N> (<Monday date>)`, and writes
two pages: `_state/public.html`, the page proposed, and a build copy in
`digest/builds/` whose newsletter links are Gmail permalinks that open only for
the mailbox owner. Go on only when both exit 0.

## 3. Propose

Resetting `digest-review` replaces whatever is on it, so the branch is reset
only after `reconcile.py` has exited 0 in this run. Run it again now, then the
record's own checks, which write nothing:

```
python3 scripts/reconcile.py
python3 scripts/record_edition.py _state/edition.json --dry-run
```

Exit 0 from the first says no pull request from that branch is open. If either
fails, leave the site repo alone and propose nothing. Otherwise:

```
git -C ../thereclab-site fetch origin
git -C ../thereclab-site checkout -B digest-review origin/main
cp _state/public.html ../thereclab-site/digest/index.html
git -C ../thereclab-site add digest/index.html
git -C ../thereclab-site diff --cached --stat origin/main
```

The last command must list `digest/index.html` and nothing else. If it lists
nothing, the copy did not happen. Then:

```
git -C ../thereclab-site commit -m "digest: Version <N> - <Monday date>"
git -C ../thereclab-site push origin digest-review
git -C ../thereclab-site diff --stat origin/main origin/digest-review
git -C ../thereclab-site rev-parse HEAD
```

If git refuses the push as not a fast-forward, the branch still holds an
edition that was closed unmerged. Then, and for no other failure, push once
more with `--force-with-lease`. Never plain `--force`, never another branch.
The diff must again show only `digest/index.html`. Keep the commit id.

Open the pull request. Its body holds the edition line, the review address
(`site.review_url` in `config/config.yaml`), each section's item count and the
review result:

```
gh api repos/jamie-the-rec-lab/thereclab-site/pulls -f title="digest: Version <N> - <Monday date>" -f head=digest-review -f base=main -f body="<body>" --jq '.number, .html_url'
```

## 4. Record, then confirm the preview

As soon as the pull request exists:

```
python3 scripts/record_edition.py _state/edition.json --pr <number> --pr-url <url> --site-commit <commit id>
```

It writes the version number, the featured-log rows and the archive in
`digest/published/`: the page as proposed, `<monday>-v<N>.html`, and the
edition data beside it, `<monday>-v<N>.json`. Never write these by hand, and
never delete anything from `digest/published/`.

Then confirm the preview, which Vercel builds in a couple of minutes. Once a
minute, for ten minutes at most:

```
curl -fsSL "<review_url>" | grep -o 'Version [0-9]* ([^)]*)' | head -1
```

It is ready when that prints this edition's line. Run the record command again
with `--preview-built yes` added, or `--preview-built no` once ten minutes have
passed.

## 5. Editing after review

When Jamie has read the preview and asks for changes:

1. **Work on `_state/edition.json`.** If it is missing or holds another
   version, copy it back from `digest/published/<monday>-v<N>.json`. Version 13
   and earlier have no data file and cannot be edited this way: `docs/FIXES.md`
   says what to do.
2. **Change the data.** Jamie's own wording goes in exactly as he gave it, and
   a line for "Jamie says" goes in `jamie_says`. A request with no wording
   ("tidy this up") goes to the `digest-editor` helper.
3. **Check.** Run `quote_check.py` and `page_check.py`. Where a fact changed (a
   number, name, title, date, company, quote or tool), `digest-fact-checker`
   checks the changed lines (`docs/REVIEW.md`).
4. **Build**, with both commands in section 2.
5. **Push to the open pull request.** Run the `git` commands of section 3
   with `origin/digest-review` in the `checkout` line and
   `digest: edit Version <N>, <what changed>` as the commit message. Never
   force. An edit keeps the version line, so confirm the preview with words
   from a changed line: `curl -fsSL "<review_url>" | grep -c "<six of its words>"`
   must print 1 or more.
   - Already merged: run `reconcile.py`, which must exit 0, then the `git`
     commands of section 3 as they stand, and open a new pull request titled
     `digest: edit Version <N>`.
   - Already emailed: change nothing until Jamie says he wants the page to
     differ from the email.
6. **Record the edit.** The version stays and the archive is overwritten:

   ```
   python3 scripts/record_edition.py _state/edition.json --edit --site-commit <commit id> --preview-built yes
   ```

   Add `--removed <id>` for an item the edit took off the page, so it can run
   another week, and `--added <id>` for one it put on, so it cannot run twice.
7. **Ask before the session ends:** "Should any of these changes be standing?"
   Record his words as `docs/PREFERENCES.md` sets out, or Sunday's run undoes
   them.
8. **Save**, as "Saving" in `CLAUDE.md` says.

## 6. Rolling back

Only when Jamie asks for a merged edition to be pulled:

1. Run `reconcile.py`, which must exit 0, then the `git` commands of section 3
   with the previous edition's page from `digest/published/` in place of
   `_state/public.html`. Title the pull request
   `digest: roll back to Version <N-1>`. Jamie merges it.
2. Leave the featured log and `digest/version.txt` alone, and ask Jamie what
   becomes of the pulled edition. Mended, it goes out as an edit of the same
   version (section 5, "Already merged"). Abandoned, see "A merged edition is
   abandoned" in `docs/FIXES.md`.
3. Log it with `scripts/log_decision.py` and save, as "Saving" in `CLAUDE.md`
   says.
