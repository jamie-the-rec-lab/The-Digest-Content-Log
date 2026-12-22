# READING: one read, two outputs

For every helper that opens a source: `digest-reader` and the four gather helpers. You are the only one who reads the whole piece. The editor writes the page from what you hand over, and the library keeps what you write for years. So read once, and write both outputs while the source is open.

1. **The summary block**, at the top of the library file, for the archive. Podcast, tech and adhoc transcripts only. A newsletter, report, launch or news item has none: its library file is its archive form.
2. **The handover**, one JSON file for this week's editor, with draft bullets. Every item in the window, of every kind.

Each item also gets a TSV line (`docs/GATHER.md`). A file outside the window gets the summary block and the TSV line, and no handover.

## Rules for both outputs

- **Only what the source says.** Never invent, tidy, convert or round a figure, quote, name, title or date. `null` is a good answer: an empty field is expected, and better than padding.
- **The episode description is marketing copy.** It is evidence of how a name or title is spelled, which captions garble, and of nothing that was said.
- **Captions carry no speaker names.** If you cannot tell who said a line, say so in `cautions` and attribute it to nobody.
- **If the source cannot be read** (cut off, a wall, garbled), say why in `could_not_read` and guess nothing.

## How to read: two steps, both required

**Step 1: gather the evidence.** Read the whole source. Collect the 10 to 12 most specific moments: a number, a price, a named tool, an exact phrase, a step-by-step account of how someone did something. Write each as a short verbatim quote with its timecode or section and a line of context. Skip general opinions and anything most recruiters already agree with.

**Step 2: write from that list only.** Every figure and claim in either output traces back to a quote from step 1. If you catch yourself adding a statistic to make a line land, or turning a target into a result, stop: that is where errors enter.

## Output 1: the summary block

Its reader never heard the episode. It is Jamie, or a search on his behalf, months from now, asking "how are teams measuring quality of hire". So **write the play, not the biography**: what someone in another country, at a company of another size, could do, with the number that makes it credible. Name a person only when the claim's weight depends on who makes it. Generalise the method ("a WhatsApp group, Slack workspace or membership site" when they used WhatsApp). Never generalise the facts.

Put it at the very top of the file, above the `# ` title: 250 to 450 words, in complete standalone sentences. British English, and no em or en dashes in your own prose (never alter a quote to remove one). Leave out a section with nothing in it. Panels, roundups and host-only episodes use `**Host:**` in place of `**Guest:**`. Skip a file that already has a block.

```
<!--SUMMARY-->
## Actionable summary
**Guest:** <name, role, company, and why they are worth hearing>  ·  **Show:** <show>, <DD Mon YYYY>
**Tags:** <the same tags as the TSV line>

**When to use this:** <one sentence naming the problem or situation this helps with>

**Big idea:** <the core thesis in one standalone sentence>

**Frameworks & plays:**
- <3 to 7: the method WITH its worked example, exact step or number>

**Data & benchmarks:**
- <exact numbers, each with its context>

**Tools & prompts:**
- <named tool and exactly how it is used; the guest's own prompt wording verbatim>

**Contrarian take:**
- <the claim, attributed to who said it>

**Steal this (do tomorrow):**
- <1 to 3 actions a recruiter could apply on their next role>
<!--/SUMMARY-->
```

## Output 2: the handover

`_state/evidence/items/<kind>--<slug>.json`, where `<slug>` is the library file's folder and name in lower case, with every run of other characters turned into a hyphen.

The editor reads this before anything else. Its first job is to answer five questions: what is this piece, who is talking, who is it for, what does it announce, what is its best moment. Cautions come last and stay short. Copy every quote from the file: `scripts/collect_evidence.py` refuses a handover whose quotes are not in `source_file` word for word.

```
{"id":"...","kind":"podcast|tech|newsletter|report|launch|news","source":"...","title":"...",
 "date":"YYYY-MM-DD","url":"...","private_url":null,"source_file":"library/...md","in_window":true,
 "what_it_is":"...","who":"...","who_source":"description|spoken intro (unverified)|byline",
 "interest":null,"for_whom":"...","announces":["..."],
 "best_moment":{"text":"...","quote":"...","where":"..."},
 "takeaway":{"text":"...","quote":"..."},
 "running_time":"36 min","where_to_start":"11:44, how he interviews",
 "link_opens":"video|article|PDF|sign-up page|email only","market":"UK",
 "cautions":["..."],"points":[{"point":"...","quote":"...","where":"..."}],
 "draft_bullets":["..."],"send_to_a_friend":"yes|maybe|no","why":"...","could_not_read":null}
```

**Identity.** The editor copies these unchanged.

- `id`: the featured-log key. The library path `Folder/file.md`, or the URL for a launch or news item.
- `source`: the library name in `config/sources.yaml`, which is also the folder.
- `title`: the source's real title, less episode numbers ("Ep 805:"), a trailing "with <name>" and a repeated newsletter name. Never invented or improved. If it has no topic, the guests' names as the description gives them.
- `date`: from the file header. `in_window`: true when it falls in the 8 weeks ending on the run date.
- `url`: the link for readers. `private_url`: a newsletter's Gmail permalink, otherwise null.

**What it is.**

- `what_it_is`: one concrete sentence a stranger could follow: the format, who is talking, the subject. "A 36 minute interview in which Eitan Sheer explains how he turned new graduates into recruiters at Applied Intuition."
- `who`: who is talking and why they would know. The name is spelled as the description or byline spells it. No written name, no name. `who_source` says where the role comes from.
- `interest`: a sponsor's or vendor's stake ("Pinpoint, the guest's company, sponsors this episode"), or null.
- `for_whom`: the recruiter situation it helps, in their words. "You can't find or afford experienced recruiters."
- `announces`: the contents the piece itself announces, each named as said (all seven trends), checked against the body. An empty list when there are none.
- `best_moment`: the one moment you would tell a colleague about, with its verbatim quote and where it is. Or null.
- `takeaway`: something to do this week that the piece itself gives, or a plain check that follows directly from a fact in it, with the verbatim quote it rests on. Null when there is none: never build one.

**Practical.**

- `running_time`: the file header's Duration, rounded to the minute ("36 min", "1 hr 40"). Null for text.
- `where_to_start`: the timecode a listener short of time should jump to and what is there, taken only from chapters or timecodes in the file. Null when it starts at the start.
- `link_opens`: what `url` really opens.
- `market`: the market its figures belong to, or null.

**Evidence.**

- `points`: five to eight facts worth printing, each with its verbatim quote and where it is. Include how the piece opens, or what the host says of it, when that would help someone decide. Fewer for a short piece.
- `cautions`: only what would make a line false if missed. A hedge ("maybe 15 minutes"), a target that is not a result, a vendor's own figure, a missing sample size, a name found only in captions, a clip nobody can attribute.

**Your view.**

- `draft_bullets`: one to three bullets, written now, following "The entry" and "Numbers" in `docs/STYLE.md`. The editor sizes and may rewrite them, but bullets drafted with the source open are the best material it gets.
- `send_to_a_friend` and `why`: would you send this to a recruiter you respect, and one honest sentence of why. "No" is useful.
- `could_not_read`: null, or what stopped you.
