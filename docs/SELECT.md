# SELECT: what goes in, in what order, at what size

The editor's rules for choosing. How items are written is `docs/STYLE.md`.

## 1. The two gates

An item is eligible only if it was published in the 8 weeks ending on the run date, and its key is not in `digest/featured-log.tsv`. The key is the handover's `id`, copied unchanged. Never prune or rebuild the log.

## 2. Never go backwards through a dated series

An item is never older than the newest item already featured from the same source: podcasts, tech shows, newsletters and recurring reports alike. Older files can reach the library late, unfeatured and in the window, and they are still out. A source with nothing eligible sits out.

## 3. Reader fit

Passing the gates is the floor. An item earns its place with this reader (`docs/READER.md`) or it is dropped, however new.

- **One item a source, the best eligible one**, not always the newest. A second only when it would beat anything else on the page.
- **Free to read.** Never feature a report the reader would have to pay for. A free email sign-up is fine for an entry whose meta line says so. When the summary is free and the full data is paid, link the summary and use only its figures.
- **A vendor or sponsor is no reason to drop an item.** Having nothing left once the vendor's own unsourced figures are set aside is.

## 4. What fills each section

- **Recruiting Podcasts** and **Recruiting Newsletters:** the tracked shows and newsletters. Recruiting Roadshow: full interviews only.
- **Recruiting reports, product updates, and more:** reports and launches about recruiting, talent or the hiring market.
- **AI & Tech Picks:** tech episodes that pass the subject gate, then news items: AI news and AI regulation, including regulation of hiring.

**The subject gate for tech episodes.** An episode qualifies only if it is about hiring, talent, teams or people, or about AI in a way a recruiter could act on or would raise at work. Finish the sentence "after this, a recruiter would". If you cannot, or it is borderline, drop it.

An empty section is left out.

## 5. Order

Best first inside each section: what this reader would most want to open. Date only breaks a tie. Three fixed points: launches come after reports, a regular market figure (ONS, the Bullhorn indicator) sits last among the reports, and news items sit after episodes in "AI & Tech Picks".

## 6. How many, and what size

There is no quota. Keep the entries together under about 1,900 words. Over that, drop the weakest item. Never trim everything evenly.

**Too thin to send.** With fewer than four eligible items across all sections, write no edition and say so in your reply. `docs/RUN.md` says what the run does then.

**Bullets.** Give an item three wherever it earns them: something for each of the three bullets `docs/STYLE.md` describes, the third resting on the handover's `takeaway`. Two when one of those is missing, or when the takeaway rests on the same fact as the specific. One for a regular market figure unless it has turned, a launch, or a news item that applies to few readers, with a second only when the source gives something to do this week.

## 7. Dropping an item

Drop an item when its handover's `send_to_a_friend` is "no" and nothing in it argues otherwise, when an honest first bullet would tell most readers to skip it, when another item covers it better, or when it is a roundup of pieces already featured.

Record every in-window item you left out in `dropped`, with one sentence of why: Jamie sees it in the report. The item stays eligible, and its handover comes back next week marked `carried`.

## 8. Launches

- **Material only:** a net-new product, a major AI capability, a notable acquisition. Not tweaks, integrations or UI changes.
- **One entry per vendor,** for its most material release. A second goes in `dropped` and stays eligible.
- **Two vendors a week at most**, one or none in a strong reports week.
- **Tier A first** (`config/sources.yaml`). Tier B only when its launch clearly outweighs anything tier A shipped.

## 9. The topics at the top

`docs/STYLE.md`, section 3, says how they are written. Two or three, each a discussion that two or more entries on the page are really having.

- **Look for it after the entries are written.** Which entries would two recruiters end up talking about together? They may agree, disagree or come at it from different sides.
- **A subject one entry is about is not a topic**, however good the entry.
- **Specific to this week.** If the line could have run last week, or any week ("AI in hiring"), it is a category. Find the actual question, or leave it out.
- **Never stretch an entry to make a topic.** With fewer than two honest topics, `opening` is null and the section does not print.
