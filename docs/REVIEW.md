# REVIEW: finding problems and fixing them fast

Steps 4 to 5b of `docs/RUN.md`. Two scripts and four reviewers find problems and say how to fix them. The editor who wrote the page fixes them. Nothing is proposed with a "must" open.

## One finding format

Every reviewer writes `_state/review/<reviewer>-r<round>.json`. The scripts write `scripts-quotes.json` and `scripts-page.json` in the same format.

```
{"reviewer":"fact-checker","round":1,"pass":false,"findings":[
 {"id":"FC1","where":"sections[0].items[2].bullets[1]","line":"<the text as on the page>",
  "code":"A3","severity":"must","problem":"...","evidence":"<source words or the reason>",
  "fix":"<wording the source supports, or 'cut'>"}]}
```

- `pass` is true when no finding is a "must".
- `id` is the reviewer's prefix (FC, CR, SA, ST) and a number, never reused in a later round.
- `where` is the place in `_state/edition.json`. The cold reader gives the entry's title. The standalone reviewer gives the bracketed id from its input, and the coordinator turns it into a place with `python3 scripts/shuffle_bullets.py --resolve <file>`.
- `fix` is a whole replacement line that stands alone, or "cut".
- The cold reader adds `"choices":{"would_open":[three titles],"would_skip":[three titles]}`. It gives no scores and never asks for more length.

## Must and should

- **must:** the page cannot be proposed with it open. Fix it, cut it, or decline with evidence from the source (the quote and where it is), which the reviewer then judges.
- **should:** fix it unless that would make the line less true, less clear or longer for nothing. Decline in one line. A declined "should" is not raised again.

A code is a "should" unless marked must below. A script may raise a must code as a "should" when it cannot be sure, such as a link it could not test.

## The catalogue

Each line gives the fault, one real case and the standard fix. V4 means Version 4. "Rewrite" is the Version 14 rewrite.

**Accuracy, all must.** `digest-fact-checker` reads the edition and every `source_file`.

- **A1 invented causation.** "The discipline behind 18 hires and 65% headcount growth" joined two unconnected facts (V4). State them apart.
- **A2 a number tightened, converted or rounded.** "Two thirds" for "more than two thirds (69%)" (V4). The source's figure.
- **A3 the wrong speaker, or none we can name.** The host's "low-rate years" given to the guest (V3). The real speaker, or "one guest".
- **A4 a vendor's or sponsor's claim as fact.** "The first 25 screens are free", from a sponsor's blurb (V3). Attribute or cut.
- **A5 a name or title from captions.** "Kohli" for Vic Akosile (V8). The description's spelling, or no name.
- **A6 a target or prediction as a result.** A beta called "shipped" (V4). Say which it is.
- **A7 contents promised that are not there.** "The keynote recording is on Ashby's page" (V3). Promise only what `announces` lists.
- **A8 a duration, timecode or availability not in the source.** "Under 5 minutes", a newsletter's standing claim. The header and chapters, or nothing.
- **A9 a flourish.** "Automatic" added to "disqualifying criteria" (V3). Cut the word.
- **A10 title, date or link wrong.** An item dated after the window closed (V3). The file header's, or drop the item.

**Reader.** `digest-cold-reader` reads `_state/page.txt` and nothing else.

- **R1 cannot tell what the piece is** (must). The published V14 "7 Recruiting Trends" entry named none of the seven. Rewrite bullet 1 from `what_it_is` and `who`.
- **R2 no reason to open it.** "A number for any early careers conversation" (V14). Use `best_moment` or `for_whom`, or size it down.
- **R3 two entries sound alike.** First bullets opening "If you hire" and "If you place" (rewrite). Rewrite the weaker.
- **R4 sounds machine-written.** "Worth a look if your team already works in ChatGPT" (V14). Say it aloud, or cut.
- **R5 a date that will have passed** when the email goes out (must). An 11 December deadline on a page built on 13 December. Cut it.
- **R6 an opening point with no reason to care.** "**Regulation:** Colorado's rules take effect on 14 January" (V14). Say who must do what.

**Standalone.** `digest-standalone-reviewer` reads `_state/review/shuffled.txt` and nothing else.

- **S1 subject not named** (must). "Nobody goes near a candidate for the first two weeks." Name who or what.
- **S2 a pointer out of the bullet** (must). "He also warns", "The issue also lists". Use the name.
- **S3 a company, product, body, law or acronym the line does not explain.** "Flowmingo's data", "the ICO". Two or three plain words from the source. A person's name never needs them.
- **S4 a fragment.** "36 minutes." A full sentence, or fold it in.
- **S5 strained variation.** "Applied Intuition's former head of talent" for Sheer (rewrite). The name.

**Standards.** `digest-standards-reviewer` reads the edition, the handovers and `docs/PREFERENCES.md`.

- **E1 a sponsor's or vendor's interest not on the page** (must). Pinpoint sponsored its own CEO's episode (V14). Say so in the who line or a bullet.
- **E2 a figure with no market** (must). A Talent Board figure lost "North American" (V3). Add `market`.
- **E3 a pick or link opening a paywall, sign-up page or email-only issue** (must). Data Driven Recruiter, picked in V9, V11 and V14. Change the pick. The entry's meta line says what the link opens.
- **E4 one figure in the opening, a pick and its entry.** 18% ran three times (V14). Keep two.
- **E5 against `docs/PREFERENCES.md`** (must). Quote the line and follow it.
- **E6 a label, banned word, tic or dash** (must). "Try this:". A plain sentence.
- **E7 anything written as Jamie** (must). Cut it.
- **E8 a padded entry.** A third bullet listing an issue's job adverts (rewrite). Cut the bullet.
- **E9 a report the reader must pay for** (must). The free summary and its figures only, or drop the item.

**Mechanical, all must.** `quote_check.py` and `page_check.py`, which also raise any code above that a script can spot.

- **M1 a quote or figure not in the source file.** "I'm kind of a three" welded two phrases (V3). Exact words, or no quote marks.
- **M2 schema or counts wrong.** Do what the message says.
- **M3 a dead link.** A per-issue link returning 404 (V12). A link that opens, or the `subscribe` address, said in the meta line.
- **M4 a Gmail link in the public copy.** `url` is the public link. Gmail goes in `private_url`.
- **M5 outside the window, or already featured.** Drop the item.
- **M6 older than the newest item featured from that source.** Episode 819 a week after 820 (V2). Drop the item.

## The loop

1. **Scripts.** An edition they cannot read goes back to the editor before any reviewer starts.
2. **Round 1.** The four reviewers run in parallel on the whole page and write `-r1.json`.
3. **Fix.** Skipped only when no file holds a finding of either kind. The coordinator copies `_state/edition.json` to `_state/review/edition-r1.json`, then resumes the same editor with every findings file. The editor answers each one in `response-r1.json` and saves the edition.
4. **Round 2.** Scripts run on the whole page. Each reviewer is resumed, never replaced, and re-checks only the lines in `response-r1.json`: each new line against its whole catalogue, because a fix for one reviewer can break another's rule, and each declined "must" on its evidence. The standalone reviewer gets the changed lines from `shuffle_bullets.py --since _state/review/edition-r1.json`. Each writes `-r2.json`. From here only a "must" reopens the page.
5. **Second fix,** if a "must" is open: as step 3, with `edition-r2.json` and `response-r2.json`.
6. **Close.** Scripts and reviewers check the round 2 changes (`-r3.json`). Nothing is rewritten now. The editor cuts whatever still fails a "must" (`response-r3.json`): the line first, then the item.

## Answering findings

The editor answers every finding in `_state/review/response-r<round>.json`:

```
{"round":1,"responses":[{"id":"FC1","action":"fixed|cut|declined","new":"<the line now>","why":"..."}]}
```

- **Prefer, in order:** the reviewer's wording if it is true and reads well, your own rewrite from the source, cutting the clause, cutting the bullet, cutting the item.
- **Never clear a finding by going vague** ("some", "many"), by dropping a specific that new wording would save, or by moving items around.
- **A fix obeys `docs/STYLE.md`**, the standalone test above all.
- **After a cut,** bullet 1 must still say what the piece is. If an item goes, remove its opening point and pick and add it to `dropped`.
- **When findings pull apart:** accuracy first, then standalone, then standards, then the cold reader. Decline a "should" that contradicts `docs/STYLE.md`, and say so.
- **A pick the cold reader would skip** counts as an R2 on that pick.

## What gets logged

With `python3 scripts/log_decision.py`: every cut line or item with its code, every declined "must" and how the reviewer ruled, and any reviewer that could not be resumed or ran on a fallback model. Findings and responses stay in `_state/review/` and are saved with the run.
