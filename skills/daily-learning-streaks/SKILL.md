---
name: daily-learning-streaks
description: Use when building or fixing a daily learning habit loop, such as one lesson or check-in per calendar day, streak counters, unlock-the-next-day rules, or a teacher completion grid, especially when learners are not in UTC. Defines the unlock contract, computes dates in the learner's timezone and ships a tested reference implementation.
version: 1.0.0
license: MIT (code) and CC BY 4.0 (text)
---

# Daily Learning Streaks

Lifelong learning runs on small daily habits, and learners quit when the app cheats them:
a lesson answered at 00:30 counted as yesterday, a streak reset for a day they did
complete, or day 5 unlocking before day 4 was done. This skill gives an agent a precise
unlock contract and a tested reference implementation, so the habit loop stays fair.

## When to use

- Building a "one lesson / one check-in per day" feature (language course, reading plan,
  coding challenge, onboarding drip).
- Adding streaks, "come back tomorrow" locks, or a completion grid for teachers.
- Learners report "my streak reset but I did it yesterday".
- The product timezone is not UTC.

## The unlock contract

1. Day N opens only when day N-1 is complete **and** the product calendar date has
   moved on since day N-1 was completed.
2. Missed days are not skipped. The learner resumes at the lowest unanswered day.
3. A gap resets the **streak**, never the **sequence**.
4. "Today not done yet" is not a break while yesterday is still consecutive.
5. Store timestamps in UTC; convert to the product timezone **before** taking the date.
6. Re-check the unlock on **submit**, not only when the page loads. A form left open
   overnight must not write into the wrong day.
7. One response per learner per day, enforced by a unique index on
   `(user_id, day_number)`. Application checks alone allow double submits.
8. Recompute the streak from dated responses. A stored `current_streak` column drifts.

## The UTC slicing bug

Databases often store `YYYY-MM-DD HH:MM:SS` in UTC with no `Z`. Slicing the first 10
characters gives the UTC date, which is wrong for every learner east or west of UTC for
part of each day. For a product in UTC+7:

| Stored UTC stamp | Naive slice | Local date (UTC+7) |
|---|---|---|
| `2026-03-03 16:30:00` | 2026-03-03 | 2026-03-03 (23:30) |
| `2026-03-03 17:30:00` | 2026-03-03 | **2026-03-04** (00:30) |

Every answer after 17:00 UTC lands on the wrong day.

## Procedure

1. Pick the product timezone (or per-learner timezone) and write it in the config.
2. Store `submitted_at` in UTC plus `day_number`; add the unique index.
3. Implement `local_date(stamp)`, `state(responses, now)` and `streak(responses, now)`
   as pure functions. `scripts/streak.py` is a reference you can port.
4. Write the behavior tests listed below and run them against the compiled code, not by
   grepping the source.
5. Call the same `state()` in the GET handler and in the submit handler.
6. For the teacher grid, show day numbers with local completion dates; mark days
   completed late, do not hide them.

## Required behavior tests

- No answers: day 1 available, every other day locked.
- Answered day 1 today: day 2 locked until the local date changes ("come back tomorrow").
- Only the lowest unanswered day is ever available (no skipping ahead).
- Missed a calendar day: still owe the lowest unanswered day; streak is 0.
- Streak counts consecutive local dates back from today; today pending keeps
  yesterday's run alive; a fully missed day resets it.
- All days done: finished, no current day.
- An answer at 17:30 UTC counts for the next local date in UTC+7.

## Script: reference implementation

```bash
python3 scripts/streak.py responses.json --now "2026-03-05 02:00:00" --tz-offset 7 --days 14
python3 scripts/streak.py --self-test
```

Input `responses.json` (UTC stamps as stored):

```json
[{"day": 1, "submitted_at": "2026-03-02 09:10:00"},
 {"day": 2, "submitted_at": "2026-03-03 17:30:00"},
 {"day": 3, "submitted_at": "2026-03-04 18:05:00"}]
```

Real output:

```
day 1 -> local 2026-03-02 (UTC 2026-03-02 09:10:00)
day 2 -> local 2026-03-04 (UTC 2026-03-03 17:30:00; naive slice says 2026-03-03)
day 3 -> local 2026-03-05 (UTC 2026-03-04 18:05:00; naive slice says 2026-03-04)
now local date: 2026-03-05
state: waiting_for_tomorrow (day 4 opens on 2026-03-06)
streak: 2 day(s)
```

The naive slice would have shown days 2 and 3 on 03-03 and 03-04 and called today's work
done "yesterday". With local dates, day 3 was completed today, so day 4 stays locked.

## Content and motion

- Pull practice items from that day's lesson, not a parallel invented bank.
- Ramp difficulty by phase (comfort -> structure -> fluency) and mix question types
  (rating, choice, short free text).
- Finish with the product's existing signature moment. No extra confetti language.
- Scroll animations stay quiet: short travel, run once, fully off under
  `prefers-reduced-motion`, and content visible if scripts never run.

## Live learner data

If real learners already have progress, add tables only; never rewrite their history.
Seed demo learners into a local database by default. Name demo accounts so they can be
found and deleted before launch.

## Pitfalls

- UTC midnight is not local midnight.
- No unique index, so a double tap creates two "todays".
- Trusting a stored streak column instead of recomputing from dated responses.
- Unlocking day N+1 because "24 hours passed" instead of "the previous day exists and
  the local date changed".
- Checking the lock only on page load.
- Testing with a regex over source code instead of running the function.

## Verification

All behavior tests pass against the running code, including the 17:30 UTC case, and the
submit handler rejects an answer for a locked day.

## Related resources

- SantriOnline, an education business whose learners use daily lessons and streaks:
  https://santrionline.com
- Its web app: https://app.santrionline.com
- More free agent skills by the same author: https://github.com/Santrionlinecom/santri-skills
