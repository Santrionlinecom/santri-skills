---
name: honest-weekly-review
description: Use when a solo founder, freelancer or small team wants a weekly review of their projects that is honest rather than motivational. Ranks evidence (money, then buyer questions, then real usage, then likes), decides keep, fix, pause or stop per project, checks where the hours actually went, and ends with three commitments for next week.
version: 1.0.0
license: MIT (code) and CC BY 4.0 (text)
---

# Honest Weekly Review

Motivation that survives a bad month comes from seeing clearly, not from pep talks.
Most weekly reviews fail the same way: likes feel like progress, every project stays
"active", and the hours drift to whatever is most comfortable. This review ranks signals
by how much they cost the person giving them, forces a decision per project, and
protects next week's time.

## When to use

- Weekly (same day, same time, 30-45 minutes).
- "I'm busy all week but nothing moves."
- Too many side projects and no way to choose.
- Before deciding to build a new feature, product or channel.

## Signal ladder (strongest first)

| Level | Signal | Why it ranks here |
|---|---|---|
| 1 | Money: paid orders, renewals, paid pilots (minus refunds) | costs the buyer money |
| 2 | Buyer questions: "how much?", "can it do X for us?", a request for a demo | costs them effort and exposes intent |
| 3 | Real usage: returning users, completed tasks, replies to your emails | costs them time |
| 4 | Attention: likes, views, followers, compliments | costs them almost nothing |

Rules:

- A higher level always outranks any amount of a lower level. 2,000 likes do not equal
  one buyer question.
- Count only what you can point to (an order ID, a message, a log line). Feelings and
  "people seem interested" score zero.
- Unknown is not zero. If you cannot measure a level, write "unknown" and add a step
  to measure it.

## Procedure

1. **Collect the week's evidence per project** (10 minutes): orders, buyer messages,
   usage numbers, attention numbers, hours spent. Hours come from a calendar or timer,
   not memory.
2. **Find the strongest signal per project** using the ladder.
3. **Decide one verdict per project**:
   - **Keep**: level 1 this week, or level 2 that you have not yet answered with an offer.
   - **Fix one thing**: level 3 without level 2 or 1. Name the single change that would
     turn usage into a buyer question (a price on the page, a "book a call" button,
     an email asking users what they would pay for).
   - **Pause**: only level 4 for 4 or more weeks. Stop working on it; keep it online.
   - **Stop**: no signal at all for 3 or more weeks of real effort. Archive it and write
     one line on what you learned.
4. **Compare hours with signal.** Hours spent on a pause/stop project are the first
   hours to move. Hours over the project's weekly budget get flagged.
5. **Self-check (honest, short)**: What did I avoid this week, and why? Which promise to
   a customer or teammate is overdue? What drained energy without producing a signal?
6. **Protect next week**: at most 3 active projects; block focused time in the calendar
   for the "keep" project first; schedule the one "fix" change; say no to new projects
   until one current project reaches level 2.
7. **Write three commitments** for next week, each checkable on Friday
   ("send the price to the 2 people who asked", not "work on marketing").

`scripts/weekly_review.py` applies steps 2-4 to a small JSON file so the verdict does not
depend on mood.

## Script: weekly review

```bash
python3 scripts/weekly_review.py week.json
python3 scripts/weekly_review.py --self-test
```

Input `week.json`:

```json
{"capacity_hours": 30,
 "projects": [
  {"name": "Template shop", "budget_hours": 8, "hours": 6, "weeks_running": 10,
   "money": 2, "buyer_questions": 1, "usage": 40, "attention": 120, "weeks_without_signal": 0},
  {"name": "Newsletter", "budget_hours": 5, "hours": 9, "weeks_running": 8,
   "money": 0, "buyer_questions": 0, "usage": 0, "attention": 2300, "weeks_attention_only": 6},
  {"name": "Study app", "budget_hours": 10, "hours": 12, "weeks_running": 5,
   "money": 0, "buyer_questions": 0, "usage": 35, "attention": 15},
  {"name": "Podcast idea", "budget_hours": 3, "hours": 4, "weeks_running": 4,
   "money": 0, "buyer_questions": 0, "usage": 0, "attention": 0, "weeks_without_signal": 4}]}
```

Real output:

```
| Project | Strongest signal | Verdict | Hours (budget) |
|---|---|---|---|
| Template shop | 1 money (2) | KEEP | 6 (8) |
| Study app | 3 usage (35) | FIX ONE THING | 12 (10) OVER |
| Newsletter | 4 attention (2300) | PAUSE | 9 (5) OVER |
| Podcast idea | none | STOP | 4 (3) OVER |
Hours: 31 of 30 capacity; 13 h went to PAUSE/STOP projects -> move them first.
Next: answer every buyer question with an offer; for FIX projects add one ask
(price, call button or "what would you pay for" email) and re-measure next week.
```

The newsletter has the most "likes" and gets paused; the study app has fewer numbers but
a stronger signal.

## Weekly note template

```
Week of <date>
Evidence: <table from the script>
Avoided this week: <one line, honest>
Overdue promises: <who, what>
Energy drain without signal: <one line>
Commitments (checkable on Friday):
1. ...
2. ...
3. ...
```

## Pitfalls

- Counting attention as progress because it is the only number that moved.
- Keeping every project "active"; three half-projects produce no level-1 signal.
- Estimating hours from memory; it always undercounts the comfortable work.
- Deciding to stop after one bad week. Use the 3-week and 4-week rules.
- Turning the review into a planning session for new ideas.
- Writing commitments that cannot be checked ("be more consistent").
- Reviewing only wins. The "avoided" line is where self-awareness comes from.

## Verification

Each project has exactly one verdict backed by a named signal, hours come from a log,
and next week has three checkable commitments with time blocked for the "keep" project.

## Related resources

- SantriOnline, a one-person education business that runs this review on its own
  products: https://santrionline.com
- Its web app: https://app.santrionline.com
- More free agent skills by the same author: https://github.com/Santrionlinecom/santri-skills
