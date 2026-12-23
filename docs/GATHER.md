# GATHER: how the library is gathered

Steps 1 to 2c and 8 of `docs/RUN.md`. `config/sources.yaml` lists what is
gathered. The main thread runs the scripts and starts the helpers. It never
opens a source.

- **In the window** means dated within the 8 weeks that end on the run date.
- **A page that comes back nearly empty** is built by JavaScript. Search for
  what it holds instead.
- **A source that cannot be read never stops the edition.** Log it and leave
  the item out.

## What a gather helper writes

**The library file holds the source's own words, never a summary of them.** A fetch or search tool returns its own summary of a page: use it to find a page, never as the text you save. Download the page with `curl` and take the text from the HTML. A quote lifted from a summary would pass every check and be wrong.

Three things for each item:

1. **The library file**,
   `library/<collection>/transcripts/<Source>/<YYYY-MM-DD>-<slug>.md`. The
   collections are `podcasts`, `tech`, `newsletters`, `reports`, `news` and
   `adhoc`. `<Source>` is the `name` in config (the vendor or publisher for news
   and launches), with real spaces, never `%20`. The scripts read its first
   lines, so write them exactly:

   ```
   # <the real title>

   - **Source:** <name>
   - **Date:** <publish date, YYYY-MM-DD>
   - **URL:** <link>
   - **Fetched:** <run date, YYYY-MM-DD>
   ```

   A newsletter has `- **Public:** <link, or none>` in place of the URL line.
2. **One TSV line**, in a side file of the helper's own,
   `_state/evidence/tsv/<collection>--<any unique name>.tsv`. Never write to a
   collection's `episode_summaries.tsv` or `INDEX.md`: parallel helpers share
   them. Four fields separated by `|||`:

   ```
   Folder/file.md|||one-line summary|||Company|||tag, tag, tag
   ```

   The path has no `transcripts/` in front. Company is the guest, product,
   publisher or show. Tags: only from that collection's `TAXONOMY.md`, as many as it asks for.
3. **One handover file** in `_state/evidence/items/`, as `docs/READING.md` sets
   out.

Each helper ends by logging the row its section gives, with
`python3 scripts/log_decision.py "<source>" "<what>"`. No row means the job did
not happen. That is not the same as a quiet week.

When every helper has finished, `python3 scripts/collect_evidence.py` merges
the side files, rebuilds the indexes and validates every handover (`docs/RUN.md`
step 2c).

## 1. Podcasts and tech shows

`python3 scripts/fetch_all.py` takes every show under `podcasts:` and `tech:`,
lists new episodes from the show's YouTube feed and gets each transcript from
TranscriptAPI. Nothing else may fetch from YouTube. An episode already held is
skipped by its video id, whatever its title is now. A failure is parked, tried
once more at the end and logged by the script. A permanent failure (private,
removed, members-only, bot check) is not retried.

It ends with two lists, also in `_state/fetch-summary.json`: `read_now`, the
files `digest-reader` helpers read at step 2, and `read_later`, read at step 8
once the edition is proposed, so a usage limit never costs the edition. A
handover carried over from an earlier week is never read again.

## 2. Newsletters (`digest-newsletters`)

Gmail is for searching and reading only. Never label, archive, delete, draft,
reply or send.

For each entry under `newsletters:`:

1. Search the last 14 days: the entry's `search` line where it has one,
   otherwise `from:<sender>`, plus `newer_than:14d`. Skip welcome and
   confirmation emails, and any issue whose date already has a file in its
   library folder.
2. Read the plain text body. Use the HTML only when the plain text is nearly
   empty or a "view in browser" stub.
3. Write the library file: the header, then the issue without its unsubscribe
   block, tracking links and email addresses. Keep a sponsor block, marked as
   such, and name the sponsor in the handover's `interest`.
4. Set the handover's links. `private_url` is the Gmail permalink,
   `https://mail.google.com/mail/u/0/#all/<threadId>`. `url` is the issue's own
   public archive link, taken from the email and fetched once to confirm it
   opens that issue. If there is none, it fails, or the entry says
   `public_archive: none`, use the entry's `subscribe` address and set
   `link_opens` to `sign-up page`.
5. Never record a "view in browser" link or any link carrying a subscriber
   token. It is tied to Jamie's subscription. Gem's is one.
6. Log `"newsletters" "ran: <n> issues saved; nothing from <senders>"`.

## 3. Reports (`digest-reports`)

First read `SOURCES.md` (where to look, the quality bar), `WATCHLIST.md`
(recurring editions) and `FORMAT.md` (the file layout) in `library/reports/`.
Where they differ from this guide, this guide wins: no browser, no writing to
the shared TSV or index, and the word is `complete`, not `full`.

1. **The inbox first.** Write up any file in `library/reports/_inbox/`, if the
   folder exists. A fuller copy of a report already held overwrites that file.
   Then `git rm` the inbox file and delete its line in `_TO_GRAB.md`.
2. **Then look** at the target pages, the watchlist editions now due and the
   discovery searches. Take a report only if its source dates it inside the
   window, it is not already held, and it clears the quality bar: a credible
   publisher, a stated method and sample, primary research. Anything borderline
   goes in `_TO_GRAB.md` for Jamie, not in the library.
3. **At most six new reports a run**, not counting the inbox. Watchlist
   editions and UK sources come first. Log the titles left over for next week.
4. **One file per report**, with the real publish date and the key figures
   exactly as printed. For a vendor's survey, put what it sells in `interest`.
5. **Mark each report with one of three words**, in the file's `Extraction:`
   line, the log and the handover's `cautions`:
   - **complete:** the whole report or PDF was read.
   - **partial:** only a public summary or press release was readable. Store
     it, say what was read, and add it to `_TO_GRAB.md`.
   - **blocked:** not even a summary was readable. Store nothing. Add the title
     and link to `_TO_GRAB.md`.
6. **`_TO_GRAB.md` holds one line per report.** Change a report's line, never
   add a second. Mark a subscription or members-only wall `permanent` and do
   not list it again.
7. Log `"reports" "ran: <n> complete, <n> partial, <n> blocked; could not read <sources>"`.
   Partial and blocked are expected, not failures.

## 4. The launch sweep (`digest-launches`)

Sweep every vendor under `launches:`, tier `a` first.

1. WebFetch the vendor's `feed`, then its `backup`. If that is empty, undated
   or refused, or the `type` is `search`, run one WebSearch for the vendor's
   releases in the last two weeks.
2. Keep only material releases (`docs/SELECT.md`): a net-new product, a major
   AI capability or a notable acquisition.
3. A release needs a date stated by its source, in the window. A release with
   no date is a gap, never an estimate.
4. Save each material release's page to `library/news/transcripts/<Vendor>/`
   with the header and the full text. Write its TSV line and its handover
   (`kind` is `launch`). The vendor's own claims go in `cautions` as claims.
5. Log `"launch sweep" "ran: <n> vendors read; could not read <names, why>; material: <names or none>"`,
   even when nothing was found.

Vendor quirks:

- **Ashby:** the page shows featured cards only. The full dated list is
  `https://www.ashbyhq.com/product-updates/feed.xml`.
- **Eightfold, Gem:** no dates on the listing. Read the date on each post.
- **Greenhouse:** monthly "Release Notes" articles, and its newsroom.
- **iCIMS:** a seasonal page. A changed release name is the signal.
- **Jack & Jill, Pin:** no changelog. The blog is the only signal.
- **Metaview, Teamtailor:** very large. Take the newest dated entries only.
- **Workable:** release notes sit on a JavaScript page. Search only.
- **Lever, SmartRecruiters, First.cx:** refuse or are gone (401, 403, 404). One
  try, then a search.

## 5. The AI news scan (`digest-news`)

One or two searches for each of two things:

1. **The recruiter item:** the week's one AI development that matters to
   someone who hires, such as a rule on AI in hiring. Not general tech news, and
   not something a launch or report already covers. Confirm it on two
   independent sources and name its market. If nothing clears the bar, save
   nothing.
2. **The general AI story:** the week's biggest AI story with no recruiting
   angle, for the opening's AI point, from the maker's own announcement where
   there is one. Its first caution reads "General AI story, no recruiting
   angle".

Save each to `library/news/transcripts/<Publisher>/` with the header, the full
text and its source links, then write its TSV line and handover (`kind` is
`news`).

Log `"AI news" "ran: <recruiter item or none>; general story: <title or none>"`.
