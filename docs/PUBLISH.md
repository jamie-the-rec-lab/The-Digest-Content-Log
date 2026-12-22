# PUBLISH: reconcile, build, propose, record, edit

Steps 0b, 6 and 7 of `docs/RUN.md`, and what a session does when Jamie asks for
a change afterwards. Three rules hold:

- **The run never merges** and never pushes to the site's `main`. In a session,
  merging happens only on Jamie's own word (`docs/SEND_NEWSLETTER.md`).
- **In the site repo this job changes one file, `digest/index.html`.** Nothing
  else there is touched, `api/subscribe.js` included.
- **Nobody edits HTML or the template by hand.** The page is built from
  `_state/edition.json`. To change the page, change that file and build again.

## 1. Reconcile last week

`python3 scripts/reconcile.py` looks up last week's pull request and exits with:

| Exit | What happened | What the run does |
|---|---|---|
| 0 | Nothing was waiting, or it was merged | Carry on |
| 11 | Closed unmerged. The script has undone its record, so its items can run again | Carry on |
| 10 | Still open: Jamie has not decided | Gather only. Leave the pull request and `digest-review` exactly as they are |
| 2 or anything else | It cannot tell | A hard stop, because the featured log may be wrong. Gather only |

## 2. Check and build

The edition must first pass `quote_check.py`, `page_check.py` and the review
loop in `docs/REVIEW.md`, with no "must" left open. Then:

```
python3 scripts/build_page.py _state/edition.json
python3 scripts/page_check.py _state/edition.json --public _state/public.html --links
```

The first prints the edition line, `Version <N> (<Monday date>)`, and writes two
pages. `digest/builds/<monday>.html` is Jamie's copy, with his Gmail links to
newsletters, and never leaves this repo. `_state/public.html` is the page
proposed. The second requests every link on it and refuses a Gmail link. Go on
only when both exit 0.

## 3. Propose

The site repo is cloned beside this one. From this repo's root:

```
cd ../thereclab-site
git fetch origin
git checkout -B digest-review origin/main
cp ../The-Digest-Content-Log/_state/public.html digest/index.html
git add digest/index.html
git diff --cached --stat origin/main
```

The last command must list `digest/index.html` and nothing else. If it lists
nothing, the copy did not happen. Then:

```
git commit -m "digest: Version <N> - <Monday date>"
git push origin digest-review || git push --force-with-lease origin digest-review
git diff --stat origin/main origin/digest-review
git rev-parse HEAD
```

The lease is needed only when last week's branch was closed unmerged. Never
plain `--force`, never another branch. The diff must again show only
`digest/index.html`. Keep the commit id from the last line.

Open the pull request. Its body holds the edition line, the review address
(`site.review_url` in `config/config.yaml`), each section's item count and the
review result:

```
gh api repos/jamie-the-rec-lab/thereclab-site/pulls -f title="digest: Version <N> - <Monday date>" -f head=digest-review -f base=main -f body="<body>" --jq '.number, .html_url'
```

## 4. Record, then confirm the preview

As soon as the pull request exists, back in this repo:

```
python3 scripts/record_edition.py _state/edition.json --pr <number> --pr-url <url> --site-commit <commit id>
```

It writes the version number, the featured-log rows, the state files the next
steps read, and the archive: the page as proposed at
`digest/published/<monday>-v<N>.html`, with the edition data beside it as
`<monday>-v<N>.json`. Never write these by hand. Exit 1 means it refused and
wrote nothing: mend what it names and run it again. Never propose twice.

Then confirm the preview, which Vercel builds in a couple of minutes. Once a
minute, for ten minutes at most:

```
curl -fsSL "<review_url>" | grep -o 'Version [0-9]* ([^)]*)' | head -1
```

It is ready when that prints this edition's line. A push that worked is not a
preview that built. Run the record command again with `--preview-built yes`
added, or `--preview-built no` once ten minutes have passed.

Nothing in `digest/published/` is ever deleted. Only an edit of the same version
overwrites a file there.

## 5. Editing after review

When Jamie has read the preview and asks for changes:

1. **Work on `_state/edition.json`.** If it is missing or holds another
   version, copy it back from `digest/published/<monday>-v<N>.json`.
2. **Change the data.** Jamie's own wording goes in exactly as he gave it. A
   request with no wording ("tidy this up") goes to the `digest-editor` helper.
3. **Check.** Run `quote_check.py` and `page_check.py`. Where a fact changed (a
   number, name, title, date, company, quote or tool), `digest-fact-checker`
   checks the changed lines (`docs/REVIEW.md`).
4. **Build**, with both commands in section 2.
5. **Push to the open pull request.** In the site repo run `git fetch origin`
   and `git checkout -B digest-review origin/digest-review`, then copy, add and
   check the staged diff as in section 3. Commit as
   `digest: edit Version <N>, <what changed>`, push without force and confirm
   the preview.
   - Already merged: reset from `main` as in section 3 and open a new pull
     request titled `digest: edit Version <N>`.
   - Already emailed: change nothing until Jamie says he wants the page to
     differ from the email.
6. **Record the edit.** The version stays and the archive is overwritten:

   ```
   python3 scripts/record_edition.py _state/edition.json --edit --site-commit <commit id>
   ```

   The featured log is left alone. Only if the edit took an item off the page,
   add `--removed <id>`, so the item can run another week.
7. **Ask before the session ends:** "Should any of these changes be standing?"
   Add his words to `docs/PREFERENCES.md` as that file sets out. A standing
   change to the form of the page also needs its rule changed where it lives
   (guide, template, check) by pull request the same day, or Sunday's run
   undoes it.
8. **Save.** Commit `digest/`, `_state/` and `docs/PREFERENCES.md` and push to
   `main`.

## 6. Rolling back

Only when Jamie asks for a merged edition to be pulled:

1. Reset `digest-review` from `main` as in section 3, copy the previous
   edition's page from `digest/published/` over `digest/index.html` and open a
   pull request titled `digest: roll back to Version <N-1>`. Jamie merges it.
   (He can also promote the previous deployment in Vercel, which is instant.)
2. Delete the pulled edition's rows from `digest/featured-log.tsv`, so its
   items are not used up.
3. Leave `digest/version.txt` alone. The mended edition goes out as an edit of
   the same version.
