# STYLE: how the digest is written

This guide owns every word on the page. `docs/SELECT.md` decides which items go in, `docs/READER.md` who reads them. The page is built by script from `_state/edition.json`, so nothing here is about layout. Examples marked "rewrite" are from the Version 14 rewrite Jamie chose as the standard on 22 December 2026. The rest are from published editions.

**The standard** is Jamie's, quoted in full in `docs/READER.md`: an entry lets a recruiter see what they would learn and decide to open it, and hands over something to use where the source has it. "Written with human love" means careful with the reader's time, a person in it, and exact.

## 1. Voice

Write like a sharp, warm colleague telling one recruiter about something they have just read or heard. If you would not say a line out loud, rewrite it. The habits are listed under "Voice" in `docs/READER.md`. On the page they look like this:

- "You", with contractions. No sentence over 30 words.
- The pain as they would say it: "if you can't find good recruiters", not "a shortage of TA talent".
- Their word for a thing only where the source plainly means the same thing.
- Jargon in plain words: "the UK data regulator". Recruiting terms (ATS, req, sourcing) need no gloss. Engineering terms (API, webhook, schema) do.
- A comparison only when it is the source's own.

<!-- BANNED-LIST: scripts/page_check.py reads the entries between these two markers, one between each comma -->
**Banned words:** delve, leverage, harness, landscape, dive deep, seamless, unlock, empower, robust, crucial, pivotal, realm, tapestry, testament, navigate, foster, it's worth noting

**Banned tics:** quietly, leans into, a reckoning, stacking up, hollowing out, a rare bit of

**Vendor adjectives:** powerful new, revolutionary, game-changing, next-generation, supercharge, cutting-edge
<!-- /BANNED-LIST -->

**Banned shapes:**

- The "not X, but Y" seesaw.
- The rule of three ("practical, useful and actionable").
- The closing sentence that restates what was just said.
- Vague attribution ("experts say", "research shows"). Name who, or drop the claim.
- Importance claiming ("marks a significant shift").
- The stock tail ("worth a look if", "free to read").
- The caveat that only protects us ("That is one anecdote, with no wider data behind it"). Keep one that changes how to take the line, in a few words ("says a working paper").

Never an em dash or an en dash: use a comma, or restructure.

## 2. The entry

An entry is a title, an optional who line, an optional meta line, then one to three plain bullets. No labels ("Try this:") and no paragraph.

- **Bullet 1 says what this piece is and why you would care**: who is talking and why they would know, what it is about, what you will come away with, by name.
- **Bullet 2 is the best specific**: a number with its market, a method, a scene, or a line in the speaker's exact words.
- **Bullet 3 is something to use this week**, only when the handover's `takeaway` is not null. It is a natural sentence to "you": "Before your next role opens, ask everyone on the interview panel what matters most in it."

A bullet is one or two sentences, 45 words at most. In a two-bullet entry the second is whichever is stronger, the specific or the thing to use.

> BAD bullet 1 (rewrite): 52 words of Eitan Sheer's back story before saying what the episode is.
> FIX: "The recruiters Eitan Sheer messaged wanted fully remote and something like a 50k sign-on bonus, so he trained new graduates instead. In this episode he explains how he finds them, interviews them and runs their first two weeks."

**Say what is inside. Never hint.** "Three buckets" is a hint. "Build it, buy it, or never touch it" tells you. If the piece announces its contents (seven trends, six predictions), give the count and name at least two of them in the entry.

> GOOD (rewrite): "House of Visionaries posts two talent leaders some voting paddles and makes them vote on six predictions for recruiting in 2030. Both think LinkedIn will have lost its place as recruiters' number one tool."

**Every bullet stands alone.** Cover everything but one bullet: no title, no who line, no other bullet. Can a recruiter tell who or what it is about?

> BAD (Jamie rejected it): "Nobody goes near a candidate for the first two weeks."
> GOOD (rewrite): "New recruiters at Applied Intuition's graduate academy didn't go near a candidate for their first two weeks."

How to pass without sounding like a wire report:

- **Name the subject once in each bullet, in its plainest form**: the full name the first time in the entry, the surname after that, a show or newsletter by the name readers see. "He", "she", "it" or "they" may then point back inside that bullet. A named person is enough: do not say again who they are.
- **The subject need not be the speaker.** Make it the academy, the finding, the tool or the reader, and the bullets stop reading "X says, X adds, X argues". Role and company sit in the who line, and at most once in the bullets.
- **Advice to "you"** names what it is about ("a one-way interview", not "it"). The source's own advice needs no "he says". A fact, figure or opinion always carries its owner inside the bullet.
- **A company, product, body or law** gets two or three plain words from the source when the sentence does not already show what kind of thing it is: "one platform, Flowmingo".
- **"The show", "the issue", "this episode"** only after the bullet has named it.
- **Never invent a description to avoid repeating a name.**

> BAD (rewrite): "Applied Intuition's former head of talent once argued with one for about 15 minutes".
> FIX: "Sheer once argued with a candidate for about 15 minutes over whether a place in Berkeley sells pizza or flatbread."

**No two entries open alike.** A device that works once ("that's only half the story", "everyone else can skip this one", opening on a question) is used once a page.

**Size.** `docs/SELECT.md` gives each item a size. Lead: up to three bullets, about 110 words. Standard: two bullets, about 70 words. Brief: one bullet of 30 to 50 words. Nothing is padded to three. What else is in an issue goes in a clause, and only when it is a reason to open.

> BAD (rewrite, a third bullet that could go with no loss): "If you're after a RecOps job, the RecOps Roundup newsletter lists openings at Mistral, Gong and Anduril."

### Bullet 1 by kind

- **Podcast interview:** the guest's problem and what they did about it.
- **Panel, recap or long show:** the format, and what it announces by name. Then the best part by timecode, never a summary of 100 minutes.
- **Newsletter:** what the lead piece argues or found, and whose it is. If the reader cannot open the issue, the bullets carry the substance.
- **Report:** what changed, in words, then the figure that proves it, with its market and what it is compared with. For a regular market figure: the figure, which part moved, who it matters to.
- **Launch:** what you can now do.
- **News and regulation:** who it applies to, then the date and what they would have to do, attributed. Never state the law on our own authority.
- **Tech episode:** what they tried and what happened, then what a recruiter would do differently.

### The who line and the meta line

**Who line** (optional): who is talking, and their stake, from the handover's `who` and `interest`. One guest: `Name · Title @ Company`. A panel or hosts only, said as such: "Hung Lee and five guests". A stake, said plainly: "His own product sponsors the issue", "vendor survey". A report's evidence: "Survey with YouGov in eight countries". A launch: who can get it. A name found only in captions is never used: say the firm, or "one panellist". Nothing true to say: null.

**Meta line** (optional): the handover's `running_time` and `where_to_start` ("36 min, how he interviews starts at 11:44"). Never a reading time, or the publication's own claim about its length. One case is required: when the link does not open the piece itself, the meta line says so ("Email only, so the link opens his sign-up page").

## 3. The opening

"This week in the world of recruiting" is what a recruiter should know even if they open nothing. Write it last, in 70 to 130 words.

- **Lead sentence**, optional: the week's thread, as a question or claim a recruiter would repeat, with no figures, and only when three or more items honestly share it. GOOD (rewrite): "Last digest before Christmas, and one question keeps coming up: could you tell a rejected candidate why you said no?"
- **Up to three points.** Each is a bold first sentence that makes a claim, then one or two sentences on what happened and why a recruiter should care or what to do. Each names its item.
- **AI point**, optional and last, opening "And in the world of AI,". The test: would this still be a story if no recruiter ever used it? A story about a recruiting team is a point above.

> BAD (Version 14 as published, a label and a figure with no reason to care): "**Early careers:** Only 18% of UK jobseekers aged 18 to 24 are confident they could find a new job within the next month".
> GOOD (rewrite): "**UK candidates must be able to challenge an AI's no.** Using AI to rank applicants can count as a decision in itself, says the UK data regulator's final guidance, so "a human makes the final decision" may not cover you."

- **Choose** what one recruiter would bring up with another this week. A regular market figure only when it has turned, and never a figure the last three editions led on.
- **A date to act on goes first**, and only if it is still ahead four days after the run date (the email goes out after Jamie's review).
- **At most one point ends in advice.**
- **A figure appears in its entry and at most once more on the page**, so never in both the opening and a pick.
- **Over 130 words: drop the weakest point.** Never trim every point evenly.

## 4. The picks

"Standout content from this week": up to three, labelled Listen, Read and Try in that order. `docs/SELECT.md` chooses them.

Each is 25 to 50 words. It says why to open this one and who it is for, and adds something its entry does not say: how it opens, what the host said about it, what you walk away with. Listen says how long the episode is.

> GOOD (rewrite, Listen): "If you can't find good recruiters, grow your own. Eitan Sheer trained five graduates as recruiters, expecting one to stick, and all five are still doing it. The episode's 36 minutes long."
> BAD (rewrite, Read): "The issue only went out by email, so the best of it is below." A pick must open the piece itself. Choose another or drop the pick.

## 5. Numbers

Cite a number as the source gives it. Never convert, recalculate or round it: "more than two thirds (69%)" is 69%, never "two thirds".

- **Say what a number means, then give the number.** GOOD (rewrite): "Young UK jobseekers used to be the hopeful ones, surer than the country as a whole of finding a job within a month. Now only 18% of them are confident". BAD (Version 14 as published): "Only 18% of active UK jobseekers aged 18 to 24 are confident".
- **Name the market** in every bullet, point or pick that carries a market figure: "UK vacancies", "38% of US candidates".
- **Say whose number it is** when that changes how to read it: a vendor's own data, a survey with no sample size, a working paper.
- **Use the speaker's own gloss of a statistic**: "no link between", not "a correlation of negative .02".
- **Percentages, money and any figure of 10 or more go in digits**, as the source has them, so the quote check can find them.
- **A hedge travels with its number**: "about 15 minutes".
- **A quote is exact**, copied from the source text, never from a summary block, a description or memory. If the exact words are clumsy, paraphrase without quote marks.

## 6. Launches are not press releases

Say what the thing does and who can get it, in plain words. Never the vendor's adjectives (the banned list has them). A vendor's figure is the vendor's. A beta is a beta, and "coming soon" is not released. If you cannot tell from the announcement what a release does, leave it out.

## 7. Where errors come from

The quoted facts in a handover are almost always right. Errors arrive while they are polished into copy, and none shows on a reread: a cause nobody stated ("which is the main reason"), a number tightened, a flourish ("the first serious route"), a plan written as done, a promise the piece does not keep ("he explains how", for twenty seconds of talk).

When a sentence needs one more clause to land, that clause is where the error will be. Check it against the source or cut it. `docs/REVIEW.md` lists every kind with its standard fix.

## 8. Titles, names and what the script fills in

- **Titles and dates** come from the handover (`docs/READING.md`). Never retype, invent or improve a title.
- **Section labels**, exactly: "Recruiting Podcasts", "Recruiting Newsletters", "Recruiting reports, product updates, and more", "AI & Tech Picks".
- **Never type** the edition date, a display date, a display name, a brand credit ("by Metaview") or a "· report", "· launch" or "· news" marker: the build script derives them from `config/sources.yaml`. `source` holds the library name.
- **In the copy**, call a source what readers see ("the RecOps Roundup newsletter", never "RecOps Collective"): the `display` lines in `config/sources.yaml`.
