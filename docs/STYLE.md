# STYLE: how the digest is written

This guide owns every word on the page. `docs/SELECT.md` decides which items go in. `docs/READER.md` says who reads them and how the page should sound. The page is built by script from `_state/edition.json`, so nothing here is about layout. Examples marked with a call ("call C06") are lines Jamie compared himself, kept with his words in `docs/calls.json`. The rest are from published editions.

**When two rules pull apart:** Jamie's recorded words (`docs/PREFERENCES.md`, `docs/calls.json`) beat this guide. True beats clear. Clear beats short. Nothing he preferred excuses a line the source does not support: call C03's better line is there for its clarity, and would not pass the fact check as written.

**The standard** is Jamie's, quoted in `docs/READER.md`. "Written with human love" means careful with the reader's time, a person in it, and exact.

## 1. Voice

The voice habits are under "Voice" in `docs/READER.md`. Four more that a reviewer can check:

- Use contractions, and split a sentence that runs much over 30 words.
- Use the reader's word for a thing only where the source plainly means the same thing.
- Make a comparison only when it is the source's own.
- Engineering terms (API, webhook, schema) count as jargon to explain.

<!-- BANNED-LIST: scripts/page_check.py reads the entries between these two markers, one between each comma -->
**Banned words:** delve, leverage, harness, landscape, dive deep, seamless, unlock, empower, robust, crucial, pivotal, realm, tapestry, testament, navigate, foster, it's worth noting

**Banned tics:** quietly, leans into, a reckoning, stacking up, hollowing out, a rare bit of

**Vendor adjectives:** powerful new, revolutionary, game-changing, next-generation, supercharge, cutting-edge
<!-- /BANNED-LIST -->

**Banned shapes:**

- The "not X, but Y" seesaw, when it is only rhetoric. A real contrast is fine ("before three great interviews, not after").
- The rule of three ("practical, useful and actionable").
- The closing sentence that restates what was just said.
- Vague attribution ("experts say", "research shows").
- Importance claiming ("marks a significant shift").
- The stock tail ("worth a look if", "free to read").
- The caveat that only protects us ("That is one anecdote, with no wider data behind it"). One that changes how to take the line stays, in a few words ("says a working paper").

Never an em dash or an en dash: use a comma, or restructure. If quoted words contain one, write a comma. The quote check ignores punctuation.

## 2. The entry

An entry is a title, an optional who line, an optional meta line, then one to three plain bullets. No labels ("Try this:") and no paragraph.

Between them the bullets let a reader decide "is this one for me?" and, where the source has it, take something away. The title and the who line already say what the piece is, so no bullet is spent introducing it.

- **Bullet 1 is the main thing you would learn from the piece**, said plainly, by name.
- **Bullet 2 is the best specific**: a number with its market, a method, or a line in the speaker's exact words.
- **Bullet 3 is something to use this week**, only when the handover's `takeaway` is not null.

### How a line is written

Write each line the way you would tell a colleague across the desk. `docs/calls.json` holds the pairs of lines Jamie compared, with what he said about each: read it before you write. The examples below are his calls.

**Say what happened, in plain English, in the order it happened.** Who did what, then what came of it. No teaser in front of the facts.

> GOOD (call C06): "When an Italian job platform swapped human screeners for an AI model, the penalty for having an immigrant-sounding name fell by 63%, says a working paper in the PromptMates Newsletter. But an age penalty the AI had removed came back once employers chose who to hire."
> BAD (call C06): "Somebody's going to tell you AI screening cuts bias, and that's only half the story."

**Explain why, without drama.** Give the reason the way the person would. A scene, a twist or a snappy turn reads as written for effect. Jamie on the second line below: "overly snappy and dramatic".

> GOOD (call C05): "For Eitan Sheer, building a recruiting team from scratch meant hiring new graduates, because the recruiters he messaged wanted fully remote and something like a 50k sign-on bonus."
> BAD (call C05): "Then he made a recruiter out of a graduate who'd applied for a coordinator job"

**Tell what the person did as their story.** Say what they do and why, then what happened, then what it showed. Do not turn it into an order to the reader unless they gave it as advice.

> GOOD (call C16): "Sheer tests whether a graduate can sell by arguing with them. He once spent maybe 15 minutes debating whether Cheese Board, a place in Berkeley, sells pizza or flatbread. The graduate wouldn't let it go, and that's the instinct he wants in a recruiter."
> BAD (call C16): "To find out if a candidate can sell, get them talking about something they know well, then tell them they're wrong."

**When the source has a good line of its own, keep it, and say what the piece concludes.** One sentence of verdict beats a paragraph of its evidence.

> GOOD (call C13): "Luke Eaton went looking for proof that AI interviews are rubbish "and found the opposite, which was very rude of the evidence". His Data Driven Recruiter newsletter decides they work for high-volume hiring, as long as you admit they're an application form with a voice."

**For a piece that applies to few readers, say who it is for and let everyone else skip it.** Two sentences beat three attributions. The claim still needs its owner, in a few words.

> GOOD (call C14): "Everyone else can skip this one."

**Keep the detail the meaning hangs on.** A line can be true and still mislead once that detail is edited out. Jamie on the second line below: "not even clear its a video interview...which completely changes the meaning".

> GOOD (call C07): "If candidates seem to be ignoring your one-way interviews, you may be looking too soon."
> BAD (call C07): "Check your first-round interview completion rate a day after the invitations go out"

**Name the reader's problem in the reader's words**, when the piece answers one, as the good line above does. Never invent a problem to make an opening.

**Advice is a suggestion with its reason, never an order.** Say what happens if you don't. Jamie on the first line below: "less invasive but still very clear and feels personal".

> GOOD (call C09): "Make sure your interviewers agree on what matters most in a role before you open it. If a candidate asks each of them and gets 10 different answers, Ogborn says, they'll start to wonder what they're walking into."
> BAD (call C09): "Before your next role opens, ask everyone on the interview panel what matters most in it."

**Say it so a reader could say it back.** One idea a sentence, and each sentence follows from the one before. Say who did what before you say what it showed, and never squeeze a finding into a link between two abstractions. Jamie on the second line below: "for me this is gibberish".

> GOOD (call C02): "Recruiters use AI on tasks it's bad at as readily as tasks it's good at. Veris Insights, a consulting firm, asked recruiters about 396 tasks: do you use AI for this, and how well does AI suit it? It found "no relationship" between the two answers."
> BAD (call C02): "Where recruiters use AI has nothing to do with where it's any good. That's from recruiters' own answers on 396 tasks, says consultancy Veris Insights."

**A second subject gets its own line.** A point at the top links to one item, so a second item never rides on it. Jamie on call C03: "the way it pivots fairly abruptly to Colorado is not ideal".

**Every line says who or what it is about.** Cover everything but this one line. Can a recruiter tell who or what it is about?

> GOOD (call C01): "New recruiters at Applied Intuition's graduate academy didn't go near a candidate for their first two weeks."
> BAD (call C01): "Nobody goes near a candidate for the first two weeks."

How to pass that test without sounding like a wire report:

- **A named person is enough.** Use the full name the first time in the entry and the surname after. Never say again who they are, and never invent a description to avoid repeating a name ("Applied Intuition's former head of talent" for Sheer).
- **"This episode", "the show", "the issue", "the newsletter" and "the report" mean the piece the line sits under.** They are fine, and plainer than repeating the show's name in every bullet.
- **A name a working recruiter knows needs no explaining**: LinkedIn, Indeed, Greenhouse, Workday, Monster, ChatGPT, OpenAI. One they would not know gets two or three plain words from the source the first time ("one platform, Flowmingo"). A public body may be described that briefly even when the source gives only its initials ("the UK data regulator, the ICO"). A company or product is never described from memory: no description beats a guessed one.
- **A fact, figure or opinion carries its owner inside the line**, in a few words: "says a working paper", "Ogborn says". The source's own advice to "you" needs no "he says".

**Say what is inside. Never hint.** "Three buckets" is a hint. "Build it, buy it, or never touch it" tells you. If the piece announces its contents (seven trends, six predictions), give the count and name at least two of them in the entry.

**A sponsor or a vendor's stake is said once, in a few words, inside a bullet**, where it reads as part of the sentence: "Tom Hacquoil runs Pinpoint, which sells an ATS and sponsors this episode."

**No two entries open alike,** and no device is used twice on a page.

### Size

`docs/SELECT.md` says how many bullets an item gets. A bullet is one or two sentences, up to about 55 words. An entry runs up to about 140 words. Nothing is padded: a bullet the reader would not miss is cut. What else is in an issue goes in a clause, never a bullet of its own, and only when it is a reason to open.

**Over a limit, drop a bullet or a point. Never squeeze a line to fit.** Call C02's bad line was made by shortening a clear one to stay inside a word limit.

### Bullet 1 by kind

The title and the who line count: bullet 1 never repeats them.

- **Podcast interview:** the guest's problem and what they did about it.
- **Panel, recap or long show:** what it covers, by name. Then the best part, never a summary of 100 minutes.
- **Newsletter:** what the lead piece argues or found, and whose it is. If the reader cannot open the issue, the bullets carry the substance.
- **Report:** what changed, in words, then the figure that proves it, with its market and what it is compared with.
- **Launch:** what you can now do.
- **News and regulation:** who it applies to, then the date and what they would have to do, attributed. Never state the law on our own authority.
- **Tech episode:** what they tried and what happened, then what a recruiter would do differently, only when the episode says.

### The who line and the meta line

Both stay short (call C10).

**Who line** (optional): who is talking, from the handover's `who`. One guest: `Name · Title @ Company`. A panel or hosts only: "Hung Lee and five guests". A report's evidence: "Survey with YouGov in eight countries". A launch: who can get it. News: who is saying it ("US law firm"). Never a sponsor or a stake: that goes in a bullet. Never a name found only in captions: say the firm, or "one panellist". Nothing true to say: null.

**Meta line** (optional): the handover's `running_time` ("36 min"). Add `where_to_start` only for an episode over 40 minutes ("1 hr 40 min, the AI study starts at 1:25:57"). Never a reading time, or the publication's own claim about its length. One case is required: when the link does not open the piece itself, the meta line says so ("Email only, so the link opens his sign-up page").

## 3. The top of the page

"This week in the world of recruiting" is all some readers read. It is one list: an optional lead sentence, up to five linked points (usually three or four), then an optional AI point. Write it last, in up to 220 words. Each point also carries an unprinted `kind`: news, listen, read or try. One list in place of an opening and separate picks is a try from the Version 14 rewrite, until Jamie says it is standing (`docs/PREFERENCES.md`).

- **Lead sentence**, optional: the week's thread, as a question or claim a recruiter would repeat, with no figures, and only when three or more items honestly share it.
- **Points.** Each links to its item, opens on a bold sentence that makes sense alone, and runs two or three sentences. A point is one of two kinds, and `docs/SELECT.md` chooses them:
  - **News a recruiter should know even if they open nothing.** The bold sentence is a plain claim. Then what happened and why it matters, with its owner ("Bloomberg Law reports").
  - **A piece worth their time**: at most one to listen to, one to read and one to try. The bold sentence is a plain statement that says who it is for by naming their problem. Then why this one in a sentence or two, and for something to listen to, how long it is. Never a label or an order ("Listen:", "Try this"). Jamie on call C04 liked "how snappy it is while still covering the same value", and that the other version said who it was for.

    > GOOD (call C04): "If you can't find good recruiters, grow your own. Eitan Sheer trained five graduates as recruiters, expecting one to stick, and all five are still doing it. The episode's 36 minutes long."
- **AI point**, optional and last, opening "And in the world of AI,". The test: would this still be a story if no recruiter ever used it? A story about a recruiting team is a point above.

Then:

- **News first**, and a date to act on first of all, only if it falls after the Thursday that follows the page's date. The email goes out after Jamie's review.
- **Choose** what one recruiter would bring up with another this week. A regular market figure only when it has turned, and never a figure the last three editions led on.
- **Nothing is told three times.** A point says in its own words what its entry then gives in detail. It never repeats the entry's example or figure word for word, and a figure appears in its entry and at most once more on the page.
- **Over 220 words: drop the weakest point.** Never squeeze a line to fit.

> GOOD (call C02): "Recruiters use AI on tasks it's bad at as readily as tasks it's good at."

## 4. The picks

There is no separate "Standout content" list in a new edition: what was the Listen, Read and Try picks are now points in the top of the page (section 3), and `picks` is written as an empty list. The page builder still prints picks for an old edition that has them.

## 5. Numbers

Cite a number as the source gives it. Never convert, recalculate or round it: "more than two thirds (69%)" is 69%, never "two thirds".

- **Two figures in one line must visibly fit together.** If a reader could not explain them back, say in words how they relate, or use one figure. Jamie on call C08, a line with a total down 3,000 and one part of it down 14,000: "I'm not even fully sure what either of them mean". A plain consequence of the source's own figures may be said in words, with no new number: "the smallest firms fell by 14,000 while the total fell by 3,000, so vacancies at other firms rose".
- **Say what a number means, then give the number.** GOOD (Version 14 rehearsal): "Young jobseekers in the UK have lost more confidence in a year than their peers in the seven other countries Indeed surveyed. Only 18% of UK jobseekers aged 18 to 24 are confident of finding a job within a month, down from 31% a year earlier."
- **Name the market** in every bullet, point or pick that carries a market figure: "UK vacancies", "38% of US candidates".
- **Say whose number it is** when that changes how to read it: a vendor's own data, a survey with no sample size, a working paper.
- **Use the speaker's own gloss of a statistic**: "no link between", not "a correlation of negative .02".
- **Percentages, money and any figure of 10 or more go in digits**, as the source has them, so the quote check can find them.
- **A hedge travels with its number**: "about 15 minutes".
- **A quote is exact**, copied from the source text, never from a summary block, a description or memory. If the exact words are clumsy, paraphrase without quote marks.

## 6. Launches are not press releases

Say what the thing does and who can get it, in plain words. Never the vendor's adjectives (the banned list has them). A vendor's figure is the vendor's. A beta is a beta, and "coming soon" is not released. If you cannot tell from the announcement what a release does, leave it out.

## 7. Where errors come from

Errors arrive while a handover's facts are polished into copy, and none shows on a reread. When a sentence needs one more clause to land, that clause is where the error will be: check it against the source or cut it. `docs/REVIEW.md` lists every kind with its standard fix.

## 8. Titles, names and what the script fills in

- **Titles and dates** come from the handover (`docs/READING.md`). Never retype, invent or improve a title.
- **Section labels**, exactly: "Recruiting Podcasts", "Recruiting Newsletters", "Recruiting reports, product updates, and more", "AI & Tech Picks".
- **Never type** the edition date, a display date, a display name, a brand credit ("by Metaview") or a "· report", "· launch" or "· news" marker: the build script derives them from `config/sources.yaml`. `source` holds the library name.
- **In the copy**, call a source what readers see ("the RecOps Roundup newsletter", never "RecOps Collective"): the `display` lines in `config/sources.yaml`.
