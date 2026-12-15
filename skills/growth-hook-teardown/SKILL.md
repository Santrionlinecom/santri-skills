---
name: growth-hook-teardown
description: Use when someone shares a viral post, reel, funnel or sales page and asks to study the marketing method and adapt it for their own product. Extracts the real evidence, names the mechanism behind the tactic, counts the extra steps your version adds, and produces a small honest experiment instead of a copied funnel.
version: 1.0.0
license: MIT (code) and CC BY 4.0 (text)
---

# Growth Hook Teardown

Creative growth work is not "do what they did". A tactic copied without its mechanism
gets adapted wrongly, and a funnel copied without counting its extra hops quietly loses
most of its people. This skill turns "study this post" into an evidence-based teardown
and one small experiment the owner can run tomorrow.

## When to use

- "Study this Reel / TikTok / thread and do the same for our product."
- "How do we get our first users for the bot / course / app?"
- A long competitor sales page arrives as screenshots: "market ours like this".
- A post claims a platform "makes people rich" and the owner wants to know if it fits.

## 1. Read the evidence before analysing

- Use the attached screenshot first. It usually shows the caption, follower count,
  reactions, comments and date, and reading it costs one vision call.
- Otherwise extract the page with comments included (not main-content-only): the comment
  list and the engagement counts are the finding.
- If every route fails, say so and ask for a paste. Never analyse a post you never saw.
- Quote real numbers: "836 comments in 2 days" is evidence, "high engagement" is not.
- Treat earnings screenshots, sales counters and "sold out" labels as the seller's claims
  until independently checked.

## 2. Read the comments, not just the caption

A comment-keyword campaign shows up as hundreds of near-identical replies. Their spelling
drift is a design finding:

```
Guide · guide · GUIDE · Guidee · guide pls · the guide
```

An automation that matches the keyword exactly drops these people silently. Measure it
with `scripts/keyword_variants.py` (below) before designing any trigger.

## 3. Name the mechanism, not just the tactic

For the common "comment a word, get it by DM" pattern there are three layers:

| Layer | Why it works |
|---|---|
| The bait is knowledge, not a discount | it feels like receiving, not being sold to |
| Cost to take part is near zero | typing one word beats "link in bio" |
| Comments are visible activity | the keyword is often unrelated to the topic, so every comment is attributable to that post and cannot be typed by accident |

When you adapt it, state which layers your version keeps and which it weakens. A plan
that keeps the bait but loses the attribution layer is a different plan.

Other mechanisms to recognise:

- **Reaction as ballot** on broadcast channels with no comments: one lesson, one
  question, up to four options each tied to an emoji that differs in shape or colour.
  Post the answer the next day; the open question brings readers back.
- **Copy-paste prompt as bait**: a long prompt that produces a finished result with your
  product. Run it yourself at least twice before posting; a prompt never run is not content.
- **Interactive teaser**: stop a short promo at a decision and send people to a playable
  sample with two choices and one next step into the real product.

## 4. Count the platform hops

The studied account often delivers inside one platform (post -> DM on the same app).
Your version may need one more jump (post -> DM -> your app). Every hop loses people.
Say this plainly. The mitigation is to make the reward only openable in the destination:
not "click the link" but "the recording is inside the app, type this". If your product is
itself the reward (a bot, a tool), that is your advantage: people land inside it.

## 5. Find your unfair advantage

Adapting a rival's generic hook means competing on their ground. Name what you have that
they cannot copy: original data, a content bank, a niche audience, a working product.
Build the hook around that.

## 6. Design one small experiment

- One channel, one destination, two weeks. Two channels at once makes a weak result
  impossible to diagnose.
- Manual delivery first. Build automation only after a manual run proves the offer converts.
- Confirm the product's own account exists, is a business/creator account, and who
  films, before drafting a content calendar.
- Separate the funnel stages in the plan: reach -> replies -> visits -> sign-ups -> sales.
  Unknown stages stay "unknown", never zero.
- Report two honest numbers side by side instead of one blended total
  ("312 answered in the app, 1,204 reactions on the channel").

## Script: keyword variant audit

`scripts/keyword_variants.py` reads one comment per line and a keyword, then shows how
many comments an exact-match trigger would catch versus a case-insensitive contains match,
and lists the variants.

```bash
python3 scripts/keyword_variants.py comments.txt guide
python3 scripts/keyword_variants.py --self-test
```

Input `comments.txt` (12 comments copied from a post):

```
guide
Guide
GUIDE
Guidee
guide pls
the guide
great post!
guide
Guide 🙏
can I get the guide
GUIDE
nice
```

Real output:

```
comments: 12
exact match 'guide': 2 (16.7%)
contains match (case-insensitive): 10 (83.3%)
missed by exact match: 8 of 10 keyword comments (80.0%)
variants:
  3  guide (case only)
  2  guide
  1  guidee
  1  guide pls
  1  the guide
  1  guide 🙏
  1  can i get the guide
not about the keyword: 2
```

Design rule from that run: trigger on case-insensitive containment, not equality.

## Teardown template

```
Source: <URL or screenshot>, read on <date>
Evidence: <followers, comments, reactions, date> (quoted, not estimated)
Tactic: <one line>
Mechanism: <layers, which ones matter>
Seller claims not verified: <list>
Our version: <what we keep, what we weaken, extra hops>
Our unfair advantage: <one line>
Experiment: <channel, destination, duration, manual or automated, success signal>
Unknowns: <stages we cannot measure yet>
```

## Pitfalls

- Analysing from the URL slug or the owner's summary because the extractor was blocked.
- Exact-match keyword triggers. Real people type caps, plurals, typos and extra words.
- Choosing a keyword related to the topic: accidental triggers and no attribution.
- A discount as the lead magnet for an education product. Knowledge converts better.
- Delivering a PDF when the product itself could be the deliverable.
- Copying testimonials or persona quotes from a sales page. Many are labelled
  "illustration" in small print; use only real, permitted testimonials.
- Merging anonymous reaction counts with per-person poll answers into one "participants"
  number. It collapses the first time someone asks where it came from.
- Building automation, or requesting platform API approvals, before a manual test.
- Calling a platform payout "income" when the money came from selling something else.

## Verification

The teardown quotes real figures with a date, names the mechanism layers, counts hops,
labels unverified claims, and ends with one experiment that has a measurable signal.

## Related resources

- SantriOnline, a small education business that tests hooks this way before building
  automation: https://santrionline.com
- Its web app: https://app.santrionline.com
- More free agent skills by the same author: https://github.com/Santrionlinecom/santri-skills
