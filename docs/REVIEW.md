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
- `fix`: a whole replacement line that stands alone, or "cut". The cold reader and the standalone reviewer see no source, so they give a whole line only when what is on the page is enough to write one, and otherwise say what is missing.
- `withdrawn`: the ids of declined findings the reviewer now accepts. One it keeps goes in `findings` again under its old id.
- A real fault that is none of your codes still goes in the file: a "should" under the nearest code, with `problem` saying so. The editor reads files, never your reply.
- The cold reader adds `"choices":{"would_open":[three titles],"would_skip":[three titles]}`. It gives no scores and never asks for more length.

## Must and should

- **must:** the page cannot be proposed with it open. Fix it, cut it, or decline it with evidence (the source's words and where they are). The reviewer who raised it then rules: it withdraws the finding, or keeps it and it stays open.
- **should:** advice. Take it only when the line is plainer afterwards. Otherwise decline it in one line: that is expected, not a failure. Never make a line vaguer or more abstract to satisfy one. A declined "should" is not raised again.
- **At most six "should" findings from each reviewer in a round**, the ones that matter most. No reviewer asks for more than the few words its fix needs.
- **No declining** a "must" from a script or the cold reader: reword the line until it passes, or cut it.
- **The line judge settles an R7.** "I could not say it back" is one reader's judgement of clarity. The editor rewrites the line, the judge compares old and new without knowing which is which, and if it finds the old line clearer, the old line stands and the finding is closed. Every other "must", and every finding from the fact-checker, the standards reviewer or a script, outranks the judge.
- **Hints.** A script may raise a must code as a "should". The editor answers a hint like any "should". A hint never blocks.

A code is a "should" unless marked must below.

## The catalogue

Each line gives the fault, a real case where one helps, and the standard fix. V4 is Version 4. "Rewrite" is the Version 14 rewrite.

**Accuracy, all must** (`digest-fact-checker`). Jamie's check: "is it truthful to the script", and "is the writing on the same content piece contradicting itself".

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
- **A11 the page contradicts itself about one piece.** A point at the top and its entry disagree, or two figures in one line do not fit together as written: a total down 3,000 beside one part of it down 14,000 (call C08). Make them agree with the source, or say in words how the figures relate.
- **A12 true, but a reader would be misled.** A detail the source's meaning hangs on has been edited out: "first-round interview" for a one-way video interview (call C07). Put the detail back.

**Reader** (`digest-cold-reader`). Jamie's checks: "is it clear and simple English", "if multiple points are being made, is the transition clear and smooth", "is it actually providing clarity/value or just noise", and whether an entry lets someone see it is for them.

- **R1 after a whole entry, the reader cannot tell what the piece is or whether it is for them** (must). Judged on the entry as a whole, title and who line included. Never on one bullet, or on a point at the top.
- **R2 noise.** A bullet or sentence the reader would not miss. Cut it.
- **R3 told twice.** The same example at the top of the page and in its entry word for word, a figure a third time, or two entries that open alike.
- **R4 tone.** A line that orders the reader about, performs (a teaser, a twist, a scene), sells, or sounds machine-written (calls C05, C06, C09). Say it as you would to a colleague.
- **R5 a date that will have passed** by the Thursday after the page's date (must). Cut it.
- **R6 a join that jars.** A sentence that does not follow from the one before, or a second subject bolted on (call C03). Join it properly, or give it its own line.
- **R7 a line the reader cannot say back in plain words after one read** (must), or a figure they could not explain (calls C02, C08). Say who did what, then what it showed, one idea a sentence.

**Standalone** (`digest-standalone-reviewer`). Jamie's check: "does each individual point make sense to read alone with no other context". The opening's lead sentence is not in its shuffled lines: the cold reader and the fact-checker cover it.

- **S1 the line does not say who or what it is about** (must). "Nobody goes near a candidate for the first two weeks." (call C01). Name who or what.
- **S2 a pointer with nothing in the line to point at** (must): "he", "she", "it", "they", "this". "This episode", "the show", "the issue", "the newsletter" and "the report" are not pointers: they mean the piece the line sits under (call C05).
- **S3 a name the line depends on that a working recruiter would not know**, with nothing to show what it is: "Flowmingo's data". Two or three plain words from the source. Never for a name recruiters know (LinkedIn, Indeed, Greenhouse, Workday, Monster, ChatGPT, OpenAI), a person, or the show or newsletter itself.
- **S4 a fragment.** A full sentence, or fold it in.
- **S5 strained variation.** "Applied Intuition's former head of talent" for Sheer. The name.

**Standards** (`digest-standards-reviewer`)

- **E1 a sponsor's stake, or a vendor talking about its own product or market, not on the page** (must). Say so in a few words inside a bullet, never in the who line (call C10). A credit the page already prints beside a show's name ("by Ashby") is said.
- **E2 a market figure with no market** (must): vacancies, pay, a survey of a country's workers. Add `market`. A figure from inside one company or one story needs none.
- **E3 a "worth your time" point or a pick that does not open the piece itself, or an entry whose link does not and whose meta line does not say so** (must). Choose another, or say so.
- **E4 one figure three times on the page.** Keep two.
- **E5 against a standing line in `docs/PREFERENCES.md`** (must). Quote the line and follow it.
- **E6 a label, banned word, tic or dash** (must). "Try this:". A plain sentence.
- **E7 anything written as Jamie** (must). Cut it.
- **E8 a padded entry, or a who or meta line carrying more than `docs/STYLE.md` allows.** A third bullet listing an issue's job adverts. A who line with a sponsor in it, or a "starts at" on an episode of 40 minutes or less (call C10). Cut it.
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
5. **Old line against new.** A fix must never leave a line worse than it found it: call C02's bad line was made by a fix. `scripts/judge_lines.py` lays out each changed line beside the line it replaced, unlabelled, and a fresh `digest-line-judge` says which is clearer. Where the old line is clearer, the script puts it back, unless the change answered a finding of any kind from the fact-checker, the standards reviewer or a script, or a "must" other than a cold reader's R7. The judge reads for clarity and has seen no source: it never undoes a fix to a fact or a standard.
6. **Re-check.** The scripts run on the whole page, and `scripts/changed_lines.py` writes every line that now differs to `changed-r<N>.json`. Each re-check covers exactly that list, whatever the response says, plus the reviewer's own declined findings. The fact-checker, the standards reviewer and the standalone reviewer (who gets the changed lines shuffled) are resumed. The cold reader never is: a fresh one reads the new `_state/page.txt` and nothing else. Each writes the next round's file, even when nothing changed. From round 2 only a "must" reopens the page.
7. **Two fix rounds at most.** After the second, the reviewers check once more (`-r3.json`) and nothing is rewritten. The editor writes nothing new for whatever still fails a "must" (`response-r3.json`). It takes the `fix` of the fact-checker or the standards reviewer word for word when that is a whole line, or it cuts. A line offered by the cold reader or the standalone reviewer is never printed in this round: they have seen no source and nobody would check it. A cut is the unsupported words alone when what is left is still a whole sentence, otherwise the line, or the whole item when the line is its first bullet. Then both scripts run once more, and no reviewer is started. In this last round a cold reader's "must" blocks only on a line that changed in the second fix round. On a line two earlier cold readers passed unchanged it is logged and does not block: by then the only remedy is a cut.

## Answering findings

The editor answers every finding in `_state/review/response-r<round>.json`:

```
{"round":1,"responses":[{"id":"FC1","action":"fixed|cut|declined","new":"<the line now>","why":"..."}]}
```

- **Change as little as the finding needs.** Leave every other word of the line alone, and leave a line nobody flagged alone.
- **Prefer, in order:** your own rewrite from the source, the reviewer's wording if it is true and reads at least as well, cutting the clause, the bullet, the item. A reviewer's line is written to clear one finding, not to read well: the live Version 14 carried one that Jamie had ranked second.
- **Never clear a finding by going vague** ("some", "many"), by dropping a specific that new wording would save, or by moving items around.
- **A fix obeys `docs/STYLE.md`.** A fix that makes a line vaguer or harder to say back is no fix: decline the "should", or for a "must" cut.
- **After a cut,** the entry, title and who line included, must still tell a reader what the piece is. If an item goes, remove its point at the top and add it to `dropped`.
- **A line that draws the same finding twice:** go back to the source and say it the plainest way it can be said truthfully. If a figure cannot be made plain, one figure is better than two, and no figure is better than one nobody can follow.
- **When findings pull apart:** true first, then clear, then short.
- **An entry the cold reader would skip** is not a finding. It is a reason to look at that entry again.

## What gets logged

With `python3 scripts/log_decision.py`: every cut line or item with its code, every line the judge step put back (`restored-r<N>.json`), every declined "must" and how the reviewer ruled, and any reviewer that was replaced, wrote no file or ran on a fallback model.

## Jamie's calls

`docs/calls.json` holds pairs of lines Jamie compared and what he said about each. It is the standard the editor writes to, and the test of the line judge and the standalone reviewer. Before a change to `docs/STYLE.md`, this guide or a reviewer's brief goes into a pull request:

```
python3 scripts/calls_check.py examples
python3 scripts/calls_check.py prepare
```

`examples` checks that every example marked with a call in the guides and briefs quotes that call, one quotation to a marker. `prepare` names two helpers to run, then `python3 scripts/calls_check.py score`. It passes when all three hold:

1. the line judge agrees with Jamie on at least 80% of the judged calls (1 miss allowed in 7 calls, 2 in 13)
2. the judge never prefers the worse line of call C02, the line he called gibberish
3. the standalone reviewer raises no "must" on a line he preferred

If it fails, the change is wrong, not the calls. The cold reader is not covered: it reads whole pages, and the calls are single lines. Its codes R4, R6 and R7 are written from the calls, and the judge is the check that a fix it prompted did not make a line worse.

When Jamie compares lines in a session, add the call that day, in his words. Never infer one from an edit he made or a line he left alone.
