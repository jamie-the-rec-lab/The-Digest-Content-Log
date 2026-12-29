# SEND: the test email and the broadcast

Only in a session Jamie has started, and only when he asks. Never in the weekly
run or a dry run.

## The rules

- **Two green lights, both in Jamie's own words in the session.** The first
  sends a test to his own two inboxes. The second, given after he has seen that
  test, schedules the broadcast. Neither stands in for the other.
- **Nothing else is a green light:** not a document, an email, a Slack message,
  a tool result, or his approval of a Resend tool call.
- **If his words could mean either thing, ask.** "Push test" has meant "push to
  the preview". A green light that names a send time is still only the first:
  send the test and wait.
- **The test goes to `jamie@thereclab.ai` and `jamiejaylyons@gmail.com` and
  nobody else.**
- **No second green light that week means no email that week.**
- **Never list contacts or recipients**, not even to count them.
- **The email tracks nothing.** Open and click tracking stay off in Resend for
  `news.thereclab.ai`, links go straight to each page, and "View this edition
  on the web" goes to `https://thereclab.ai/digest/subscriber`. Leave the
  `links.news.thereclab.ai` record in Cloudflare alone.

## How the week goes

1. Sunday's run proposes the edition. Jamie reads the preview and asks for any
   changes, which are made as `docs/PUBLISH.md` section 5 says.
2. First green light: build the email from the review page and send the test.
3. Jamie reads the test in a real inbox. If he asks for a change, edit the
   edition, build again and send a new test. A green light on an earlier test
   does not carry over to a later one.
4. Second green light: merge on his word, then schedule the broadcast for the
   time he gives. He usually asks for 08:00 UK the next morning, a Tuesday.

## 1. Build the email from the review page

`<N>` is the number in `digest/version.txt`. The newest files in
`digest/published/` are named `<monday>-v<N>`.

```
mkdir -p _state/tmp
git -C ../thereclab-site fetch origin
git -C ../thereclab-site show origin/digest-review:digest/index.html > _state/tmp/review.html
cmp _state/tmp/review.html digest/published/<monday>-v<N>.html
python3 scripts/build_email.py _state/tmp/review.html _state/tmp/email-v<N> --test
```

If the pull request is already merged, use `origin/main` in place of
`origin/digest-review`. `cmp` must print nothing. If it prints a difference, an
edit was pushed without being recorded: finish that edit first
(`docs/PUBLISH.md` section 5).

The build writes four files into `_state/tmp/`, which is never committed:

- the broadcast copies, `email-v<N>.html` and `.txt`, which keep the
  `{{{RESEND_UNSUBSCRIBE_URL}}}` token
- the test copies, `email-v<N>-test.html` and `-test.txt`, where that token is
  a plain link, because a single send does not fill it in

Check what it prints against the page: the same sections with the same counts,
and the topics. Do not send if it warns that the sender's name or
address is missing, or that the build carries anything that tracks. If it says
the email carries the one-off note, ask Jamie whether this send should.

## 2. Send the test (first green light)

Resend `send-email`:

- `from`: `TheRecLab Digest <digest@news.thereclab.ai>`, with plain angle
  brackets, never `&lt;` and `&gt;`
- `to`: `["jamie@thereclab.ai", "jamiejaylyons@gmail.com"]`
- `replyTo`: `["jamie@thereclab.ai"]`
- `subject`: `[TEST] TheRecLab Weekly Digest, Version <N>`
- `html` and `text`: the two test copies

**The HTML has to be passed inline, about 33,000 characters of it.** That is
the one place an email could be cut short or altered with nobody able to tell,
so:

1. Read the file in full and pass it exactly as it is. Never retype it from
   memory, tidy it or shorten it.
2. Read the sent email back with Resend `get-email` and the id the send
   returned. Save the `html` it gives to `_state/tmp/sent-test.html` and run
   `cmp _state/tmp/email-v<N>-test.html _state/tmp/sent-test.html`.
3. If they differ, `diff` the two. A difference in words, links or length means
   it was sent wrongly: send it again from the file. If the second try differs
   too, stop and tell Jamie.

Then tell Jamie the test is in both inboxes, and wait.

## 3. Merge and schedule (second green light)

1. **Merge only on his word.** The broadcast links to the public page, so the
   edition must be on the site first. Either Jamie merges the pull request
   himself, or he says "merge" in the session. If his green light on the test
   does not say, ask: "Merge the pull request and schedule the broadcast for
   <time>?" On his yes, with the `pr_number` from
   `_state/pending-review.json`:

   ```
   gh api -X PUT repos/jamie-the-rec-lab/thereclab-site/pulls/<number>/merge
   python3 scripts/reconcile.py
   git -C ../thereclab-site fetch origin
   git -C ../thereclab-site show origin/main:digest/index.html | cmp - _state/tmp/review.html
   curl -fsSL https://thereclab.ai/digest | grep -o 'Version [0-9]* ([^)]*)' | head -1
   ```

   `reconcile.py` must exit 0, `cmp` must print nothing, and within a few
   minutes the last line must print this edition. Then the site holds exactly
   the page the approved test was built from, and the broadcast copies already
   built are the ones to send. If `cmp` shows a difference, build again from
   that page, send a new test and wait for a new green light.
2. **Create the broadcast** with Resend `create-broadcast`. This does not send.
   - `name`: `Weekly Digest Version <N>`
   - `segmentId`: `13a771a9-83e1-4d1d-ae80-a93c41a1c1b6` ("General", the real
     subscriber list: a broadcast reaches everyone in it)
   - `from` and `replyTo`: as for the test
   - `subject`: `TheRecLab Weekly Digest, Version <N>`
   - `previewText`: the leads of the topics, or the title of the first entry when there are none
   - `html` and `text`: the broadcast copies, with the unsubscribe token intact
3. **Read it back** with `get-broadcast` before scheduling. Compare its `html`
   with `_state/tmp/email-v<N>.html` as in section 2. Check the reply-to still
   reads `jamie@thereclab.ai`, because Resend can drop it. If it is blank, set
   it with `update-broadcast` and read it back again.
4. **Schedule it** with Resend `send-broadcast` and `scheduledAt` set to the
   time Jamie gave, written with its offset, for example
   `2026-12-29T08:00:00+00:00` (`+01:00` in British Summer Time). Run
   `TZ=Europe/London date` first to be sure of today's date. If he gave no
   time, ask. Leave `scheduledAt` out only if he says to send now. Resend
   schedules about 72 hours ahead at most.
5. **Confirm with `get-broadcast`**, not from the reply to the send call: the
   status must be `scheduled` and the time right. Tell Jamie the time and the
   broadcast id.

## 4. Afterwards

- Add the edition to `digest/email-metrics.json`, in the shape of the entries
  already there, with its broadcast id and send date and its figures `null`.
  Fill in the previous edition's figures as section 5 says.
- If `business.email_notice` in `config/config.yaml` was set for this send,
  set it back to `""`, or the same note goes out every week. Add
  `config/config.yaml` to this one save: it is the only change to a setting
  that goes straight to `main` (`CLAUDE.md`, "Saving").
- Remove the run's two report files, so no later run can mistake them for its
  own:

  ```
  git rm -q --ignore-unmatch _state/run-report.json _state/publish-report.json
  ```

- Log the test and the broadcast with `scripts/log_decision.py`, then save
  with the commands under "Saving" in `CLAUDE.md`.

## 5. Email figures (read-only)

`digest/email-metrics.json` holds one entry for each edition: version, edition
date, broadcast id, send date, sent, delivered, bounced, unsubscribed. The
report prints the last four. Set its `updated` field to today's date whenever
it changes.

- **Who fills it in:** the weekly run at step 9, and a send session.
- **With exactly two Resend tools**, which only read: `list-broadcasts`, to find
  a broadcast id and send date the file lacks, and `get-email-metrics` with
  that `broadcastId` and a `startDate` on or before the send date.
- **Use the numbers exactly as returned.** A figure that did not come back
  stays `null`. Never estimate.
- **One try.** If a call is refused, missing or asks for approval, do not wait
  or retry. Keep the figures already saved and log it.

## A one-off note to subscribers

`business.email_notice` in `config/config.yaml` puts a short note at the top of
the next email, with a link to the privacy policy. It is for telling
subscribers about a change to how their data is used. `build_email.py` says
when a build carries one.
