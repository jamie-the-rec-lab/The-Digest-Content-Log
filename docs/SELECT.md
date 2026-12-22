# SELECT: what goes in, in what order, at what size

The editor's rules for choosing. How items are written is `docs/STYLE.md`.

## 1. The two gates

An item is eligible only if it was published in the 8 weeks ending on the run date, and its key is not in `digest/featured-log.tsv`. The key is the handover's `id`, copied unchanged. Never prune or rebuild the log.

A source with nothing eligible does not appear. Never reach back for an older item to fill its place.

## 2. Never go backwards through a dated series

An item must be newer than the newest item already featured from the same source: podcasts, tech shows, newsletters and recurring reports alike. Older files can reach the library late, unfeatured and in the window, and they are still out. That source sits out until its next item.

`scripts/page_check.py` tests sections 1 and 2 (M5, M6).

## 3. Reader fit

Passing the gates is the floor. An item earns its place with this reader (`docs/READER.md`) or it is dropped, however new.

- **One item a source, the best eligible one**, not always the newest. A second only when it would earn its place against anything else on the page.
- **Free to read.** A report the reader would have to pay for is never featured ("Access" in `docs/READER.md`).
- **A vendor or sponsor is no reason to drop an item.** Having nothing left once the vendor's own unsourced figures are set aside is.

## 4. What fills each section

- **Recruiting Podcasts:** the recruiting shows. Recruiting Roadshow: full interviews only.
- **Recruiting Newsletters:** the tracked newsletters.
- **Recruiting reports, product updates, and more:** reports, then launches, all about recruiting, talent or the hiring market.
- **AI & Tech Picks:** tech episodes that pass the subject gate, then news items: AI news and AI regulation, including regulation of hiring. The opening's AI point needs an item here to point at.

**The subject gate for tech episodes.** An episode qualifies only if it is about hiring, talent, teams or people, or about AI in a way a recruiter could act on or would raise at work. Finish the sentence "after this, a recruiter would". If you cannot, or it is borderline, drop it.

A section with nothing in it is left out.

## 5. Order

Best first inside each section: what this reader would most want to open. Date only breaks a tie. Two fixed points: news items sit after episodes in "AI & Tech Picks", and a regular market figure (ONS, the Bullhorn indicator) sits last among the reports.

## 6. How many, and what size

There is no quota. Recent editions ran 12 to 17 items, and fewer is fine. Keep opening, picks and entries together under about 1,800 words. Over that, drop the weakest item or cut it down a size. Never trim everything evenly.

Give every item a size before writing:

- **Lead:** the three picks, and at most one more per section.
- **Brief:** a regular market figure unless it has turned, a launch, a news item that applies to few readers.
- **Standard:** everything else.

## 7. Dropping an item

Each handover carries `send_to_a_friend` and `why`, the verdict of the one helper who read the whole piece. Drop an item when that verdict is "no" and nothing in the handover argues otherwise, when an honest first bullet would tell most readers to skip it, when another item covers it better, or when it is a roundup of pieces already featured.

Record every in-window item you left out in `dropped`, with one sentence of why: "It's a technical chat with a founder selling his own kind of AI model, and there's almost nothing in it a recruiter could use." The reason reaches Jamie in the report. The item stays eligible.

## 8. Launches

- **Material only:** a net-new product, a major AI capability, a notable acquisition. Not tweaks, integrations or UI changes.
- **One entry per vendor.** A second material release gets a bullet in that entry.
- **Two vendors a week at most**, one or none in a strong reports week.
- **Tier A first** (`config/sources.yaml`). Tier B only when its launch clearly outweighs anything tier A shipped.

## 9. The three picks

Listen, Read, Try. Each is an item already on the page, and no item fills two.

- **Listen:** the recruiting episode you would send a colleague, a practitioner with a method and enough detail to copy. A tech episode only when it is clearly the best listen of the week. Never Brainfood.
- **Read:** the newsletter, report or essay that most changes what the reader would say or do. Its link must open the piece itself, free: `link_opens` is "article" or "PDF", never "sign-up page" or "email only".
- **Try:** the most usable thing on the page, from any item, that a recruiter can do this week whatever tools they have. A launch only when most readers could use it.

Weigh, in this order: would they do something differently, would they retell it, has the speaker done the job. Drop a pick with no honest candidate.
