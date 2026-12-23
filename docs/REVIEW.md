# REVIEW: finding problems and fixing them fast

Steps 4 to 5b of `docs/RUN.md`, which has the commands. Two scripts and four reviewers find problems, and the editor who wrote the page fixes them. Nothing is proposed with a "must" open.

## One finding format

Every reviewer writes `_state/review/<reviewer>-r<round>.json`. The scripts write `scripts-quotes.json` and `scripts-page.json` in the same format.

```
{"reviewer":"fact-checker","round":1,"pass":false,"withdrawn":[],"findings":[
 {"id":"FC1","where":"sections[0].items[2].bullets[1]","line":"<the text as on the page>",
  "code":"A3","severity":"must","problem":"...","evidence":"<source words or the reason>",
  "fix":"<wording the source supports, or 'cut'>"}]}
```

- `pass` is true when no finding is a "must".
- `id`: the reviewer's prefix (FC, CR, SA, ST) and a number, from 1 in round 1, 101 in round 2 and 201 in round 3, so none is reused.
- `where`: the place in `_state/edition.json`. The cold reader gives the entry's title, the standalone reviewer the bracketed id from its input.
- `fix`: a whole replacement line that stands alone, or "cut".
- `withdrawn`: the ids of declined findings the reviewer now accepts. One it keeps goes in `findings` again under its old id.
- A real fault that is none of your codes still goes in the file: a "should" under the nearest code, with `problem` saying so. The editor reads files, never your reply.
- The cold reader adds `"choices":{"would_open":[three titles],"would_skip":[three titles]}`. It gives no scores and never asks for more length.

## Must and should

- **must:** the page cannot be proposed with it open. Fix it, cut it, or decline it with evidence (the source's words and where they are). The reviewer who raised it then rules: it withdraws the finding, or keeps it and it stays open.
- **should:** fix it unless that would make the line less true, less clear or longer for nothing. Decline in one line. A declined "should" is not raised again.
- **No declining** a "must" from a script or the cold reader: reword the line until it passes, or cut it.
- **Hints.** A script may raise a must code as a "should", a hint for the reviewer who owns that code. A hint never blocks.

A code is a "should" unless marked must below.

## The catalogue

Each line gives the fault, a real case where one helps, and the standard fix. V4 is Version 4. "Rewrite" is the Version 14 rewrite.

**Accuracy, all must** (`digest-fact-checker`)

- **A1 invented causation.** Two true facts joined by a "because" nobody said. State them apart.
- **A2 a number tightened, converted or rounded.** "Two thirds" for "more than two thirds (69%)" (V4). The source's figure.
- **A3 the wrong speaker, or none we can name.** The real speaker, or "one guest".
- **A4 a vendor's or sponsor's claim as fact.** "The first 25 screens are free", from a sponsor's blurb (V3). Attribute or cut.
- **A5 a name or title from captions.** "Kohli" for Vic Akosile (V8). The description's spelling, or no name.
- **A6 a target, a prediction or a beta as a result.** Say which it is.
- **A7 contents promised that are not there.** Promise only what `announces` lists.
- **A8 a duration, timecode or availability not in the source.** The header and chapters, or nothing.
- **A9 a flourish** ("the first", "automatic"). Cut the word.
- **A10 title, date or link wrong.** The file header's, or drop the item.

**Reader** (`digest-cold-reader`)

- **R1 cannot tell what the piece is** (must). The published V14 "7 Recruiting Trends" entry named none of the seven. Rewrite bullet 1 from `what_it_is` and `who`.
- **R2 no reason to open it.** Use `best_moment` or `for_whom`, or give it fewer bullets.
- **R3 two entries sound alike or open the same way.** Rewrite the weaker.
- **R4 sounds machine-written,** a banned shape included. "Worth a look if your team already works in ChatGPT" (V14). Say it aloud, or cut.
- **R5 a date that will have passed** by the Thursday after the page's date (must). Cut it.
- **R6 an opening point with no reason to care.** Say who must do what.
- **R7 a line the reader cannot say back in plain words after one read** (must). "Where recruiters use AI has nothing to do with where it's any good", which Jamie called gibberish (rehearsal). Say who did what, then what it showed, one idea a sentence.

**Standalone** (`digest-standalone-reviewer`). The opening's lead sentence is not in its shuffled lines: the cold reader and the fact-checker cover it.

- **S1 subject not named** (must). "Nobody goes near a candidate for the first two weeks." Name who or what.
- **S2 a pointer out of the bullet** (must). "He also warns", "The issue also lists". Use the name.
- **S3 a company, product, body, law or acronym the line does not explain.** "Flowmingo's data", "the ICO". Two or three plain words from the source. A person's name never needs them.
- **S4 a fragment.** A full sentence, or fold it in.
- **S5 strained variation.** "Applied Intuition's former head of talent" for Sheer (rewrite). The name.

**Standards** (`digest-standards-reviewer`)

- **E1 a sponsor's or vendor's interest not on the page** (must). Say so in the who line or a bullet.
- **E2 a figure with no market** (must). Add `market`.
- **E3 a pick that does not open the piece itself, or an entry whose link does not and whose meta line does not say so** (must). Change the pick, or say so.
- **E4 one figure in the opening, a pick and its entry.** Keep two.
- **E5 against a standing line in `docs/PREFERENCES.md`** (must). Quote the line and follow it.
- **E6 a label, banned word, tic or dash** (must). "Try this:". A plain sentence.
- **E7 anything written as Jamie** (must). Cut it.
- **E8 a padded entry.** A third bullet listing an issue's job adverts (rewrite). Cut the bullet.
- **E9 a report the reader must pay for** (must). The free summary and its figures only, or drop the item.
- **E10 a caution in the handover that the page ignores** (must). "Hiring included" stated flat when the caution said it was a law firm's reading (rehearsal). Attribute, hedge as the caution says, or cut.

**Mechanical, all must** (the scripts, whose findings carry their own fix)

- **M1** a quote or figure not in the source file. Exact words, or no quote marks.
- **M2** schema or counts wrong. **M3** a dead link. **M4** a Gmail link in the public copy.
- **M5** outside the window, or already featured. **M6** older than the newest item featured from that source. Drop the item.

The R and S codes are copied into the cold reader's and the standalone reviewer's briefs, which may not read this guide. Change both together.

## The loop

1. **Scripts first.** An edition they cannot read goes back to the editor before any reviewer starts.
2. **Round 1.** The four reviewers run in parallel on the whole page, each given only its own input, and write `-r1.json`.
3. **No file.** A reviewer that writes none is resumed once and asked for it, then replaced once by a fresh helper with the same brief. If the fact-checker still writes nothing, nothing is proposed. If another does, the run goes on and the report says which review did not happen.
4. **Fix.** Skipped only when no file holds a finding of either kind. The edition is copied to `edition-r<N>.json`, then the same editor is resumed and answers every finding in `response-r<N>.json`.
5. **Re-check.** The scripts run on the whole page, and `scripts/changed_lines.py` writes every line that now differs to `changed-r<N>.json`. Each re-check covers exactly that list, whatever the response says, plus the reviewer's own declined findings. The fact-checker, the standards reviewer and the standalone reviewer (who gets the changed lines shuffled) are resumed. The cold reader never is: a fresh one reads the new `_state/page.txt` and nothing else. Each writes the next round's file, even when nothing changed. From round 2 only a "must" reopens the page.
6. **Two fix rounds at most.** After the second, the reviewers check once more (`-r3.json`) and nothing is rewritten. The editor writes nothing new for whatever still fails a "must" (`response-r3.json`). It takes the reviewer's own `fix` line word for word, or it cuts: the unsupported words alone when what is left is still a whole sentence, otherwise the line, or the whole item when the line is its first bullet. Then both scripts run once more, and no reviewer is started.

## Answering findings

The editor answers every finding in `_state/review/response-r<round>.json`:

```
{"round":1,"responses":[{"id":"FC1","action":"fixed|cut|declined","new":"<the line now>","why":"..."}]}
```

- **Prefer, in order:** the reviewer's wording if it is true and reads well, your own rewrite from the source, cutting the clause, the bullet, the item.
- **Never clear a finding by going vague** ("some", "many"), by dropping a specific that new wording would save, or by moving items around.
- **A fix obeys `docs/STYLE.md`**, the standalone test above all.
- **After a cut,** bullet 1 must still say what the piece is. If an item goes, remove its opening point and pick and add it to `dropped`.
- **When findings pull apart:** accuracy first, then standalone, then standards, then the cold reader. Decline a "should" that contradicts `docs/STYLE.md`.
- **A pick the cold reader would skip** counts as an R2 on that pick.

## What gets logged

With `python3 scripts/log_decision.py`: every cut line or item with its code, every declined "must" and how the reviewer ruled, and any reviewer that was replaced, wrote no file or ran on a fallback model.
