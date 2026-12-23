# WHY: the reasons behind the rules

The guides say what to do. This file says why, with the incident behind each
rule, so the guides can be short without losing the lesson.

People read this. An agent opens it only when a rule seems wrong, to see what
the rule protects before making a call. Nothing here is an instruction: each
heading names the document that owns the rules under it. When a rule changes,
change its entry here in the same pull request. Dates are 2026 unless they say
otherwise.

## What the job is for

There is a lot of poor content in the recruiting world. This job is meant to be
the opposite: one place that reliably delivers practical, high quality content.

- **The library is the asset.** Each week adds to an archive of what the
  recruiting world is saying, searchable and quotable, in Jamie's own hands and
  not scattered across podcast apps and inboxes. It feeds client work, workshops
  and content long after an edition is forgotten.
- **The digest is the weekly proof of it.** It gives recruiters something worth
  their time, keeps The Rec Lab visible without costing Jamie a day, and builds
  the subscriber list.

That order settles a judgement call. Quality over volume. Never publish what
the archive cannot back up. Never include an item that has not earned its place.

## Why the set-up was rewritten on 22 December

Three independent reviews and a blind test agreed that the digest was accurate
but flat because of how the job was wired, not because the writing rules needed
polish. The 20 December run (Version 14) was the evidence.

- **The writing got two minutes.** The run took 28 and a half minutes: six and
  a half reading, seven and a half checking, and two choosing 17 items and
  writing every word on the page.
- **Whoever read never wrote, and whoever wrote never read.** A helper read
  each source, wrote a full summary for the archive, then handed the page three
  or four facts. The writer was barred from the source and from that summary.
  For one 8,000 word episode the writer got about 490 words, half of them
  warnings.
- **So entries were paraphrases.** The median bullet shared 79% of its
  meaningful words with one handed-over fact, against 6% for a fact from another
  item.
- **The style guide banned the sentence readers need most.** A bullet was "not
  a description of what the episode was about". Saying what a piece is and why
  you would open it is the first thing Jamie asks of an entry.
- **Nobody read the finished page as a reader before Jamie did.** He sent the
  opening back on 23 September, 7 October, 7 December and 22 December. Each fix
  lived in that one edition's file, and the next run started from the old rules.
- **Checks rewarded flat copy.** The prose check had passed one edition in 14
  as clean, and reviewers rated that edition the flattest.
- **The instructions had grown to about 21,000 words** on the weekly path, with
  the old run day still named on 15 lines and around 14 contradictions between
  documents.

Jamie compared three versions of Version 14, written from the same sources by
three models, without knowing which was which. He chose the one Opus wrote,
with entries as plain bullets, as "the best yet". The rules are now written to
make that page come out of an unattended run.

## `CLAUDE.md`

**Never publish, never merge.** Until October the job committed each edition
straight to the site's `main`. On 17 October an automated safety check blocked
that commit as a production deploy, and Version 8 did not go out. From
4 November the job only proposes: a branch, a pull request and a Vercel preview
that Jamie reads on his phone. His rules from that day: the job never merges,
closes or replaces a review pull request, and if last week's is still open
there is no new edition.

**The weekly run never sends through Resend.** The report to Jamie goes by
Slack and Gmail and the newsletter goes by Resend, on purpose: a note to his
inbox cannot become a broadcast if it does not use the thing that broadcasts.
The rule says "the weekly run" because every session reads `CLAUDE.md`, and the
first wording ("never touch Resend") would have stopped his own send sessions
(4 November). He keeps the Resend connector on the scheduled task by choice, so
it is the rule that stops a run sending, not a missing connector. Its tools are
meant to ask for his approval as a second gate, but on 20 December a read-only
one answered at once with nobody there, so the rule cannot lean on that
setting.

**The two read-only figure tools.** Jamie asked on 21 November for delivery
figures in the report. The exception named three tools while opens and clicks
were measured, and two once they were not. On 13 December the run skipped the
figures because the scheduled task's stored prompt still said never to call any
Resend tool. That is why the stored prompt now repeats no rules (see
"Documents" below).

**The email tracks nothing (22 November).** Open and click tracking went on in
Resend on 21 November. The next day it became clear that tracking each
subscriber needs consent under the ICO's guidance. A one-night trial counted
clicks in total through a `/go/` page on the site. Jamie preferred no tracking
sentence at sign-up to having click totals, and it was all removed the same
night before any email used it. The `links.news.thereclab.ai` record in
Cloudflare stays: it costs nothing, and removing it could break a link in an
old email.

**The `/digest/subscriber` link and the canonical tag (22 November).** The
email's web link opens the same page under its own address, so Web Analytics
shows visits from the email apart from the rest, in total. The canonical tag
tells search engines the two addresses are one page.

**Privacy and Terms links by the forms only (22 November).** Jamie's call: the
footer links duplicated the ones beside each form, and the line beside each
form is the one that has to stay. A day earlier, two reviews had found that the
site had no privacy policy, that the emails did not say who sends them, that
the form's bot trap was missing, and that its different replies revealed who
was already on the list. `docs/DATA_RECORD.md` dates from then.

**Never wait for an answer.** An early prompt told the job to ask when a rule
was missing. Nobody was there, so the run hung or the instruction was ignored.
The next version said "take the conservative option", which threw away good
items whenever a rule did not quite cover them. The rule now splits by kind of
decision: editorial judgement is wanted, because the reader profile and the
selection rules give enough to judge with. Supplying a fact, settling a
mismatch or doing something that cannot be undone is never a judgement call,
because a confident wrong answer is worse than a gap and nobody sees it until
it is public.

**The three hard stops.** Each is worse to guess at than to leave for Jamie. A
featured log that looks wiped may have been wiped on purpose, and guessing
corrupts weeks of history and repeats items for months. A failed check that is
proposed anyway puts something visibly broken in front of him. Changing a page
that subscribers already have by email makes the two disagree.

**When to give up.** Without a stop rule, a stubborn fact-check or a failing
feed can grind for hours. Giving up on a source costs one week, not the
episodes: the digest looks back 8 weeks. The fetcher's own retries are 20 and
40 seconds apart and meet the same conditions, which is why the second try
comes at the end of gathering, minutes later. A bot check or a private video
never clears by waiting.

**Never use a browser.** The rule is about driving a browser, not about the
network. On 10 September a helper read "no browser" as "no fetching" and
silently dropped the whole launch sweep. So the guides now name the tool to
use, not only the one to avoid.

**Never get round a bot check.** Tested on 27 August: the same YouTube request
was refused from a cloud machine on the first try ("Sign in to confirm you're
not a bot") and worked from a home connection. It is a bot check, not a rate
limit, so waiting never clears it. Since 4 November episode lists come from
each channel's public feed and transcripts from TranscriptAPI. Jamie ruled out
a second transcript service the same day: a TranscriptAPI failure is a recorded
gap.

**The one branch that is rewritten.** The site's `digest-review` branch is
rebuilt from the site's `main` each week, so the preview shows this edition on
top of the current site and nothing else. That can need
`--force-with-lease`. The old `CLAUDE.md` said "never force-push" while
`PUBLISH.md` allowed it, so the exception is now stated beside the rule.

**Saving to `main`.** Next week's run starts from `main`, so state saved
anywhere else is state lost. The opposite holds for code: on 22 December a
change to the email builder sat on a side branch while a test email was built
with it, and a new session would have built the email without it.
`docs/PREFERENCES.md` is saved with the state because it is a record of what
Jamie said, and a pull request would leave it unmerged on the Sunday it was
needed.

**The dates (4 November).** The run moved to Sunday at 14:20 UK time. The
edition carries the Monday after, because readers get it in the new week. The
window ends on the run date, because nothing can be chosen from a day that has
not happened. On 7 December a run that had died on the Sunday was restarted on
the Monday: the edition kept its Monday date and the window ended on the day
the run really happened.

**Jamie's line is only his words.** His own voice guide is marked as a draft he
has not approved, to be used "never to write in Jamie's own voice or name". The
benchmark page suggested a question to ask him. It did not write his answer.

## `docs/RUN.md`

**The main thread only orchestrates.** Anything the main thread reads stays in
its memory and is carried through every later step. On 20 December it was
holding about 228,000 tokens by the time it wrote the page, of which about
29,000 were that week's content.

**One editor who can open the sources.** Of the eleven errors the fact-check
caught on 20 December, six began before the writing: four were already wrong in
the handover, one came from a handover that did not say who was speaking, and
one from two handovers that disagreed. A writer who may not look cannot spot
those. The editor is also a
helper, so the sources it opens never sit in the main thread.

**You start every helper yourself.** The old rules said to run each phase as
its own helper. Helpers cannot start helpers, so a phase helper could not hand
the reading or the fact-check to anyone. That was logged on eight run days, and
on 16 and 23 September the writer ended up checking its own facts.

**No way to start helpers means no edition.** On 30 September and 17 October
the session had no helper tool at all, and the main thread read every source
itself. On 16 September, with no helper to hand it to, the fact-check was run
by the thread that wrote the copy. An edition nobody independent has checked is
not proposed.

**Hand over by file.** A crash costs nothing already done, the next step starts
clean, and after a bad run you can open the file and see what was found. Before
`_state/run-report.json` existed the counts were carried in the agent's head
and the Slack report drifted.

**A helper's own report is not evidence.** On 27 August every backfill batch
reported "done, 0 failed". A quarter of the summaries were too short, and one
batch of 40 had been built from episode descriptions, not transcripts. Nothing
in any report hinted at either. A helper cannot judge its own output.

**One job per helper, and no shared files.** Both times the index was damaged
on 27 August, a helper was doing two jobs and the second wrote to a file shared
with other helpers: one added 23 duplicate lines, another wrote folder names
with the spaces stripped, making 20 lines that pointed at nothing. The old fix
was to summarise one file at a time. The 20 December run found the better one:
helpers write side files and one script merges them.

**Readers take three files at most.** The old guide gave the whole list to one
helper. On 7 December two transcripts went unsummarised "because this helper
ran out of room to read them". On 20 December the list was 27 transcripts.

**Fetch runs once.** The old guide said to rerun each show "until nothing new
saves". On 13 December every rerun fetched the same three duplicates again.

**Handovers are carried over, and no source is read twice.** A handover is
kept until its item is featured or leaves the window, and is marked as carried
when it comes back. Without that, a week gathered while the pull request before
it was still open would never have reached an editor, and an item the editor
passed over could not be picked up later. The first draft of this guide had the
readers read such files again. That would have meant reading everything twice
after a week with no edition, and a reader cannot rebuild a newsletter's
handover, because it has no way to check the link.

**One bad source never stops the edition.** In the first draft, one unreadable
transcript or one refused handover failed the check before proposing, and it
would have failed it again every week until the file left the window. A
handover that fails validation is now set aside with the reason, logged and
left out.

**Archive reading comes last.** The 6 December run died on a usage limit at the
start of gathering. On 20 December about 376,000 tokens went on a new show's
back catalogue, 14 episodes of which one reached the page, before the edition
existed. Read last, a usage limit costs archive summaries that next week can
redo, and never the edition.

**Resume, never restart.** A reviewer that is resumed still has the sources in
context. On 20 December the second fact-check pass read the whole page and all
17 sources again, an estimated 122,000 tokens, to confirm eleven fixes. The
cold reader is the exception: having seen the old page it is no longer cold, so
each re-check starts a new one, and it is never shown another reviewer's
findings.

**The agent-type fallback.** A cloud session that opens two repos may ignore
most of a repo's settings. The documentation says helper briefs still load.
Nobody had tested it when this was written, so the checklist says what to do if
they do not.

**Models and effort.** On 27 August a smaller model was tested on the reading.
It got the figures right and missed the judgement: it did not flag that a guest
was the vendor behind the product being praised, repeated a statistic without
its source, and called a comfortable prediction a contrarian take. Hence
nothing that reads a source runs below Sonnet. On 4 November everything moved
to Opus 5.5 and on 16 November to Fable 5.2 (Jamie's calls: accuracy and
judgement over usage). Effort was never set, so every step ran at the default.
The table of 22 December sets both for each helper:

- The editor is Opus at extra high effort, because Jamie picked the
  Opus-written page blind, and effort is how the editor is given time.
- The fact-checker is the strongest model at high effort: it is the last thing
  between a mistake and the page.
- The cold reader is a different model from the editor on purpose, so it does
  not simply like what the editor likes.
- Archive-only reading can be Sonnet because it never reaches the page.

**Preflight.** On 16 November the session's copy of the repo was older than
`main`, so the helpers ran on the previous model. On 23 September the GitHub
connector was attached but needed signing in again, and served no tools. On
15 and 16 November the runs died at set-up before the job began, because the
set-up script installed a package into a different Python
(`scripts/cloud_setup.sh` now uses `python3 -m pip`). Preflight also sends
TranscriptAPI one request with no video named, to learn that the service
answers before an hour of work depends on it. The checklist says so because
two reviewers were surprised by it.

**Save twice, and a report that writes nothing.** The record of an edition
(its version, its featured-log rows, the note of its pull request) exists only
on the machine until it is pushed. Archive reading is the step most likely to
hit a usage limit, and the main thread shares that limit. So the run saves as
soon as the edition is recorded, and again at the end. The save names its
target, `HEAD:main`, because a cloud session usually sits on a side branch and
a bare push would save the run where next week cannot find it. The old report
appended rows to the run log after the save, so they were lost, or the run
saved several times: three on 20 December, once before the fact-check had
passed. Running it a second time for the email also wrote every row twice
unless a flag was remembered. The report now only reads, and says on its first
line if the run is not saved.

**One Slack message that tells the truth.** The 20 December report was 8,142
characters, sent as three messages. Two fifths of it was one standing list of
reports behind forms. It said "Healthy" on a day when four vendors could not be
read, printed "0 full, 0 partial" in a week with three complete reports because
script and guide used different words, and never said what was in the edition
or that the fact-check's first pass had found eleven problems.

**The run log.** The Slack message is read once and forgotten. The log is what
shows that a source has failed six weeks running and not once.

**Working files carry today's date.** A report left over from last week must
never be mistaken for this week's, or a failed gathering step hands old
material to a new edition. Preflight clears last week's working files, and
`scripts/run_check.py` reads the date written inside each file. The edition and
its review files were at first cleared later, only when a new edition was
begun, because Jamie might still be editing last week's. Since 23 December
2026 opening a run clears them too: a review found that a findings file left
from last week could close a new blocking finding if that one later command
was skipped. An edit to last week's edition copies its data back from
`digest/published/` (`docs/PUBLISH.md`, section 5).

**A week too thin to send.** An edition with nothing in it cannot pass the
checks, and the fix loop would have spun for two rounds on a finding nobody
could fix. So a week with too little is not proposed: the run gathers, saves
and says why.

**Ask a service for only what you need.** Fetching the site's digest page to
read its version marker returned 49,000 characters. Listing the folder and
asking for two fields returned about 100. Scripts make these calls now, and the
habit still holds for any call a helper makes.

## `docs/GATHER.md`

**The fetcher refuses a bad destination.** On 3 September a show name was
passed where the destination belongs. 177 episodes landed in folders at the top
of `library/`, where no index looks. The script reported success, three
episodes that belonged in the edition were missing from it, and only Jamie
asking why the week looked quiet caught it.

**The feed's ceiling, and backfills kept out of the weekly run.** The same week
the guide said to rerun with a bigger limit whenever every listed episode was
new, with no ceiling. One run went to 50 and then 100 and pulled 50 Brainfood
and 61 Recruiting Future episodes, most of them months old. They arrived
unfeatured and inside the window, and six were published as that week's picks
(see "Never go backwards" below).

**Duplicates are matched by video, not title.** Shows rename their episodes on
YouTube. The fetcher knew an episode by its title, so one Lenny's Podcast video
was saved as new and removed by hand on six run days from 16 November to
20 December, and the log named the cause each time. A second upload of one
Recruiting Future episode came back the same way. A weekly run may not change
code, so the diagnosis sat in the log for six weeks.

**Teasers are judged on length.** Anything with "preview" or "trailer" in its
title used to be filed as a teaser. That hid a 31 minute Offer Accepted
episode, "Making Interviews an Accurate Job Preview", which the digest was
never offered. Those words now count only when the transcript is short.

**More of the description is kept.** Descriptions were cut at 1,500
characters, which shortened 72 of the 116 episodes fetched in the cloud and
lost the guest's job title and the chapter times: the plainest account of what
an episode covers. The fetcher now keeps 6,000.

**The fetcher keeps an existing summary.** On 4 September the "already saved"
test read only the start of a file. A summary block sits above the title and
pushed the marker out of view, so six freshly summarised files were downloaded
again over the top. The better the summary, the likelier it was to be
destroyed.

**An episode with no date is reported.** A record with no date used to be saved
silently as `0000-<slug>.md`, which no date-based rule can see. Three were
repaired by hand on 4 September.

**A failed listing is not an empty feed.** During the August trial a rate limit
made a working feed look broken. "Listing failed" is a blip. "Found 0 videos"
is a renamed or private channel.

**The folder name is the show's name.** On 4 November a zip download turned
`Lenny's Podcast` into `Lenny_s Podcast`. Every featured-log path broke and the
fetcher treated all 57 episodes as new.

**Newsletters: plain text, 14 days, the `search` line.** The HTML body is six
to thirteen times larger than the plain text and is packaging. The search
covers 14 days so one missed run loses nothing. The `search` line exists
because Gem sends webinar and promotional email from the same address as its
newsletter.

**Every newsletter helper says which senders sent nothing.** Data Driven
Recruiter moved from Kajabi to beehiiv, the sender address in the config no
longer matched, and for about ten weeks the source looked like a quiet feed.
An issue was missed. Gem Newsletter, added on 4 November, had never delivered
an issue by 22 December and no report said so.

**The launch sweep always logs that it ran.** The sweep was once described only
in a passing line of the document for the phase that did not do it. On
10 September neither phase swept, and the edition went out with no product
updates because nobody had looked. "No launches this week" and "nobody swept"
must be different answers.

**News and launches are saved to `library/news`.** Everything else on the page
is checked against a saved file. An item with no file could only be checked
against notes the job wrote itself, which proves the wording matches the notes
and nothing more. Anything with a date or a legal effect is confirmed on a
second source, because one saved explainer can be out of date.

**Complete, partial, blocked.** The guide said "complete" and the report script
counted "full". One vocabulary now.

**A missed week does not make a double edition.** Anything not picked stays
eligible, because only featured items are logged. A catch-up issue that crams
two weeks in is the padding the digest exists to avoid.

## `docs/READING.md`

**Read the transcript, never the description.** The description's "what you'll
learn" list is topic labels, not methods, and nobody said it, so it cannot
carry a quote. A summary built from it looks fine, which is why it is an easy
mistake: the batch of 40 on 27 August had to be thrown away.

**Quotes first, then the write-up.** Measured on one episode with one model on
27 August. Written in one pass, about 4 summaries in 10 were usable: "document
your best practices in playbooks" could have been written without the episode.
Collecting quotes first and then writing gave specifics, but as biography.
Writing for the searcher without the quote step gave useful plays and invented
things: a "3x engagement" figure that appears nowhere, and next year's £500k
target reported as revenue already earned. Pushing for useful is exactly when
things get made up, so both steps are required and every figure traces to a
quote.

**Specific is not the same as useful.** "Sam and Ulli hit £298,000 of revenue
on £2,000 a month of overheads" is a fact about their business. "Fund your
first year by having one founder take an embedded TA contract" is the same
moment written as something a reader could run. That holds for the archive
summary, whose reader is Jamie searching six months later. The handover has a
different reader, the recruiter deciding what to open, and does want to know
who is talking.

**Every point carries a verbatim quote.** A summary without its source drifts
into something the source never said, and nobody can tell afterwards. The quote
also lets a script confirm the line in a second.

**Summaries have a floor on length.** 107 were stripped and redone on 27 August
for coming in around 180 words. A short summary reads like a synopsis, which
the index line already is.

**One read, two outputs.** The reader has just taken in the whole piece. It
knows the argument was funny and that the good part starts at 11:44. On
20 December the host of one episode said "My takeaway is you should listen to
this whole thing", and nobody passed it on because nobody had asked.

## `docs/SELECT.md`

**The featured log is keyed by library path.** Titles get reused and links
change. The path does not. The log is never pruned: it is small and it is the
only record of what has run.

**A log that looks wiped is a hard stop.** If Jamie cleared it on purpose to
start afresh, rebuilding the history from an old page would drop strong items
because a test page once used them. If it was damaged, carrying on repeats
items for months. The run cannot tell which, so it stops.

**Never go backwards through a dated series.** On 3 September six podcast items
were published that were older than the episode featured from the same show the
week before, including episode 819 the week after episode 820. The edition had
to be corrected after it was public. Being unfeatured and in the window is the
floor, not the test. On 23 September Jamie made one exception: both halves of a
two-part episode ran together in one edition.

**Best first, not freshest first.** The guide said to order newsletters by
interest and a check demanded freshest first. The clash was logged on six runs,
and the run took a different side from week to week because a script can fail a
page and a guide cannot. On 20 December it moved the best newsletter down to
satisfy the check. Order is now the editor's call and no script judges it.

**A pick must open.** Data Driven Recruiter was the newsletter pick in Versions
9, 11 and 14, and each time its link went to a sign-up page.

**The editor reads recent editions.** The same study of 70,000 applicants led
the opening in Version 6 and again in Version 14.

**AI news and regulation sit in section four (10 September), and every tech
show is judged on the same bar (4 September).** Both are Jamie's instructions.
Section three is strictly recruiting.

**A report the reader must pay for is never featured.** The link must not land
on a paywall. A free sign-up is acceptable.

## `docs/STYLE.md`

**Say what the piece is.** See the rewrite above. The old rule made each bullet
a fact that could stand "on a blank page", so no line could say what the piece
was, and entries came out the same size whatever the item was worth: Version
14's 17 entries all ran between 68 and 92 words.

**Every bullet clear standing alone, with the subject named once.** Jamie's
rule, from a bullet he rejected because it only made sense under its title.
Followed carelessly it makes every bullet reintroduce its speaker (Version 13
named one guest in all three bullets of an entry), or reach for a strained
variation to avoid the name. Hence the plainest form of the name, once in each
bullet.

**Where errors come from.** On 27 August a full digest came back from its
fact-check with 16 mismatches across 17 items. The helpers' quoted facts were
accurate. Every error was added while polishing them into copy, in three
shapes that read perfectly well: invented causation ("which is the main reason
a small team can absorb 20 hires a week"), a number tightened until it broke
("filled within a week", when the source said within a week of a two month
target), and an editorial flourish ("the first serious route"). None is caught
by rereading. When a line feels as if it needs one more clause to land, that
clause is where the error will be.

**Numbers as the source gives them.** A converted figure is one the source
never published, and it cannot be checked.

**The opening has reasons, not topics.** It began as a preview of topics, was
reshaped on 10 September into recruiting news followed by one AI sentence, and
became two paragraphs on 22 November. Jamie cut it to "just a few points" on
7 December and asked for bullet points on 22 December. "And in the world of
AI," survives from the September shape, and so does its test for what counts
as general AI: would this still be a story if no recruiter ever used it?

**No labels.** The trial page had a pitch paragraph and "Try this:" labels.
Jamie preferred plain bullets.

**The sponsor goes on the page.** Version 14 named a guest as co-founder of the
company that sponsored the episode and said so nowhere. The reading helper had
flagged it. No rule carried the flag to the page.

## `docs/REVIEW.md`

**The fact-check is independent and on the strongest model.** Checking your own
wording against your own notes only proves the two match.

**Scripts first.** A quote that is not in its source file can be found in a
second for nothing. The fact-check costs about a hundred thousand tokens a
pass.

**A cold reader.** Nothing in the old run asked "would I open this?".

**Changed lines are computed, not reported.** A reviewer once re-checked only
the lines the editor listed as changed. A line the editor altered and did not
list would have passed unseen, so a script compares the two copies of the
edition and every re-check covers exactly what differs.

**A declined "must" is judged by the reviewer who raised it.** Otherwise the
editor could close its own finding by declining it.

**A review that did not happen is said, not hidden.** A reviewer that writes no
file is asked again, then replaced. Without a fact-check nothing is proposed.
Without one of the other three the edition goes on and the report says which
review is missing.

**Each reviewer sees only what its job needs.** The cold reader gets the words
of the page and nothing about how it was made. The standalone reviewer gets
every line shuffled, with no title above it: a line that only makes sense
under its title shows as soon as the title is gone.

**The cold reader makes choices and never gives scores.** In the first round of
tests, AI judges preferred the longer version every time, and a scored reader
marked every page near the top and separated nothing. So it says which three it
would open and which it would skip, and may not ask for more length.

**What the fact-check lets through is shown.** On Version 14 the checker noticed
that a product was not available to UK users at launch, that one method had
stopped working as the team grew, and that a vendor's pay figures were
estimates. It filed all three as "Residual points accepted, not mismatches".
Nobody saw them and the next pass overwrote the file. Each kind now has a code
in the catalogue, so it is raised as a finding and answered.

**Checks that rewarded flat copy are gone.** The old prose check counted
commas, joins and sentence lengths. On 20 December, clearing its flags cut the
most useful line about a Greenhouse release ("available on Core, Plus and Pro
plans") and a story from the opening. On Version 12, the first proposal passed
clean and the version Jamie approved raised four flags.

**A check needs a consequence.** On 27 August the index script correctly
printed "17 missing index lines" and the run carried on, because nothing
depended on it. A check that only reports is read once and then ignored, and a
check that is overruled every week teaches the run to ignore checks.

**Several old checks could not fail.** One read file dates, which on a new
cloud machine are all today. One looked for the opening by an exact class name
and silently found nothing once the class changed. One counted "use" as naming
the US market. One flagged every item against its own row in the featured log.

**Real cases behind the catalogue.** The catalogue in `docs/REVIEW.md` keeps
one case only where a code needs it. These are the rest, each from a published
edition (V3 is Version 3) or from the Version 14 rewrite.

- **A1 invented causation.** "The discipline behind 18 hires and 65% headcount
  growth" joined two unconnected facts (V4).
- **A3 the wrong speaker.** The host's "low-rate years" was given to the guest
  (V3).
- **A6 a target or a beta as a result.** A beta was called "shipped" (V4).
- **A7 contents promised that are not there.** "The keynote recording is on
  Ashby's page" (V3).
- **A8 a duration not in the source.** "Under 5 minutes", a newsletter's
  standing claim about itself.
- **A9 a flourish.** "Automatic" was added to "disqualifying criteria" (V3).
- **A10 a wrong date.** An item dated after the window had closed (V3).
- **R2 no reason to open it.** "A number for any early careers conversation"
  (V14).
- **R3 two entries that sound alike.** First bullets opening "If you hire" and
  "If you place" (rewrite).
- **R5 a date that had passed.** An 11 December deadline on a page built on
  13 December.
- **R6 an opening point with no reason to care.** "Regulation: Colorado's rules
  take effect on 14 January" (V14).
- **S4 a fragment.** "36 minutes."
- **E1 an interest not on the page.** Pinpoint sponsored its own chief
  executive's episode (V14).
- **E2 a figure with no market.** A Talent Board figure lost "North American"
  (V3).
- **E3 a pick that does not open.** Data Driven Recruiter, picked in V9, V11
  and V14.
- **E4 one figure three times.** 18% ran in the opening, a pick and its entry
  (V14).
- **M1 a quote not in the source.** "I'm kind of a three" welded two phrases
  together (V3).
- **M3 a dead link.** A per-issue link that returned 404 (V12).
- **M6 an older item after a newer one.** Episode 819 a week after 820 (V2).

## `docs/PUBLISH.md`

**The page is built by a script from one file of data.** The run used to type
the whole page as HTML by hand, then make a second copy with different links.
The email builder picked that HTML apart, so a change of shape lost things
without warning: on 22 November the AI paragraph would have vanished from the
email, and on 22 December the opening's points lost their bullets, bold and
links. Every small edit was a session, because the words lived inside the
page's code.

**Reconcile before building.** The record has to match what readers saw. If
Jamie closed last week's pull request without merging, its items are put back
in play and the version number goes back. If it is still open, the decision is
his alone, so the run leaves it untouched and builds nothing new on top of it.

**Check the change is really there, before and after pushing.** The first cloud
run on 4 November pushed a review branch identical to `main` and noticed only
afterwards.

**Confirm the preview built.** A push that succeeded is not a preview that
built, and a commit can succeed while the deployment fails.

**Record in the same breath as proposing.** If the edition is proposed and the
record is not written, nothing looks broken and next week repeats items. The
record is written as if Jamie will merge, and the reconcile step corrects it if
he does not.

**The public copy carries no Gmail link.** The build copy links newsletters to
the issue in Jamie's inbox. If one of those links reached the public page,
that newsletter's link would be broken for every reader and nothing else would
notice. No guide calls the build copy private: this repo is public on GitHub.
A Gmail permalink opens only for the owner of the mailbox, and that is all the
guides claim.

**Every link is requested before proposing.** A dead link is the most visible
error a digest can carry.

**Nothing in `digest/published/` is ever deleted.** It is what makes a
roll-back possible. An edit to an edition keeps its version number and
overwrites that edition's file, so the archive matches what readers saw. The
one copy that does not is Version 1, archived before nine edits on the morning
of 27 August and left alone because it had already been emailed.

## `docs/SEND_NEWSLETTER.md`

**Two green lights, and ask when his words could mean either.** One for the
test, one for the broadcast, and neither can stand in for the other. On
7 December "Ok push live for 8 am tomo send" was read as yes to the merge and
the broadcast together. That was a fair reading and no document covered it. On
22 December "push test" meant "push to the preview", not "send the test
email".

**The test is built from the review page.** The old guide built the email from
the public page, which forced a merge before the test. Jamie tests before he
merges, as he did on 7, 14 and 22 December.

**The send time is the one Jamie gives.** The old guide scheduled Thursday
08:00 by default. Versions 10 to 13 went out on Tuesdays, at the time he asked
for each week.

**The test is read back after sending.** The email's HTML, about 33,000
characters, is passed to the send tool by hand. That is the one place it could
be cut short or altered with nobody able to tell.

**Reply-to is jamie@thereclab.ai** (30 September, Jamie's call), checked on the
broadcast before scheduling because Resend can drop it. That day it showed
blank on the broadcast although it had been set when the broadcast was made.

**A green light does not carry over to a new test.** On 18 September Jamie
approved a test subject to one word changing. The word was changed and a second
test sent, and the broadcast was held until he approved that one: his "good to
go" had been given for a different email.

**The schedule is confirmed by reading the broadcast back.** The same day,
`send-broadcast` replied only "sent successfully" for a broadcast that had been
scheduled for later. Reading it back with `get-broadcast` showed it was
scheduled, and for the right time.

**A Resend call the permission check refuses is never worked round.** On
18 September the session's permission check refused the scheduling call as a
real-world transaction, and allowed it once Jamie had confirmed in his own
words. On 30 September it refused again, so the broadcast was left as a draft
and Jamie scheduled it in Resend himself. On 9 October it refused the test
three times: no test went out, and the broadcast was left unsent for him.

## `docs/FIXES.md`

**Three strikes.** A source that fails once is noise. The same fault three
times is a pattern that wants a code fix or a written workaround. The rule had
no owner: the duplicate fetch was logged for six weeks and marked resolved each
time, because the extra file had been deleted.

**Never find and replace across an index file.** On 27 August a blanket change
of the tag "billings" to "billing" also rewrote "billings" inside six file
names and broke every one of those paths.

**An index that says every entry is missing.** On 27 August a collection's
`episode_summaries.tsv` was found with a line number stuck on the front of
every row, so no path matched a file. It looked catastrophic and was not.
`scripts/build_index.py` has ignored such a prefix since that day. The repair
used then was `sed -i -E 's/^[0-9]+\t//'` on the file, followed by a rebuild.

**A summary of a page is not the page.** On 13 December the fetch tool
summarised three pages about a US rule instead of returning their text. They
were downloaded directly and the text taken from the HTML. A summary cannot be
quoted or checked. Downloading a page is fetching, not driving a browser.

## `docs/PREFERENCES.md`

**Why it exists.** On 22 December Jamie asked for the opening as bullet points.
It took five rounds, each patched into that edition's file, and the log noted
that "next week's edition goes back to two paragraphs unless Jamie asks".

**Why silence is not approval.** Jamie: "Don't over index on what changes I've
made previously, because I have done fairly lightweight reviews on average."
One review suggested comparing each proposed page with the merged one to learn
his taste. Those differences are examples at best, so only what he says
becomes a line.

## Documents

**Short, and split by who reads them.** By 27 August the job was one
instruction of about 7,000 words, and it was rebuilt as separate documents. By
22 December those had grown to about 21,000 words on the weekly path, mostly by
adding a paragraph after each incident. Three rules are meant to stop it
growing back: a new rule replaces an old one, a thing a script can do is not a
rule, and a rule has one home. The old glossary put the last best: "a second
copy of a rule eventually disagrees with the first".

**Names are kept in `config/sources.yaml` and nowhere else.** Adding one podcast on
13 December meant editing six places by hand. One of the copies had already
drifted: Gem Newsletter was missing from the report's own list.

**The stored prompt on the scheduled task repeats no rules.** It once restated
six rules from `CLAUDE.md` and fell out of step with them (the Resend
exception). The wording to use is in `README.md`. Only Jamie can change it.

## Rules that were retired

- **Three bullets an item, five standout rows, the two-paragraph brief and
  freshest-first order** (22 December). The sections above say why.
- **The curve ball quota.** Section three once had to carry "two to five" items
  from outside the tracked sources. A quota is padding by another name, and it
  contradicted "never pad" in the same guide. `docs/SELECT.md` now says there is
  no quota.
- **The Wikipedia list of signs of AI writing.** The style guide named
  https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing as the place to
  look when refreshing the banned lists, and told the run never to fetch it
  (about 15,000 words, mostly about encyclopedia articles). A link the run must
  not open does not belong in the run's guide. It is still worth a person's
  time when the lists in `docs/STYLE.md` are revised.
- **Emptying the handover files by hand at the start of a run.** The shell
  refused it on 4 November. `scripts/preflight.py` clears them now.

## Decisions on record

Calls that are not rules but explain why things are as they are.

- **27 August.** The audience widened to the UK, the US and English-speaking
  Europe. Empty sections are dropped, not shown with a "nothing new" line.
  Vendor takeover episodes are saved, and selection decides whether they earn a
  place. The agency collection (383 transcripts) was removed because nothing
  used it. Tech transcripts start at 1 January 2026, since the digest only looks
  back 8 weeks. Two slow newsletters, Data Driven Recruiter and Remade.md, keep
  their place.
- **4 September.** AI For Humans joined the tech shows.
- **4 November.** The job moved to a cloud session, because the run on Jamie's
  own computer had stopped for weeks (on 16 September a dropped connection
  ended a run before it began). Gem Newsletter was added.
- **13 December.** House of Visionaries was added, credited "by Bond Global".
  The same week a Brainfood episode with Jamie on its panel was featured:
  leaving it out because he was on it seemed the stranger call.
- **22 December.** Every podcast and tech episode is meant to carry a summary
  block. 750 older files still lack one. `README.md` says how that backlog is
  worked off outside the weekly run.
