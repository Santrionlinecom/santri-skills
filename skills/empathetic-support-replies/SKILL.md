---
name: empathetic-support-replies
description: Use when a customer or user complaint arrives and an agent must triage it and draft the reply. Sets priority from impact (P1-P4), restates the user's problem in their own words before solving it, separates what is known from what is being checked, never claims fixed without proof, and keeps personal data out of replies and notes.
version: 1.0.0
license: MIT (code) and CC BY 4.0 (text)
---

# Empathetic Support Replies

People forgive a bug; they do not forgive feeling unheard. Most bad support replies
skip the listening step: they answer the question the agent expected, promise a fix
nobody has shipped, or blame the user. This skill makes the agent listen first (mirror
the problem), triage by impact, and write a short reply that is warm, honest and
specific.

## When to use

- A complaint or question arrives by email, chat, comment or form.
- The owner asks "how should I answer this customer?"
- A bug report needs to go to engineering with full context.
- A solved issue should become a help article.

## Step 1: listen (mirror before solving)

Write three lines before anything else:

```
They tried to: <goal, in their words>
What happened: <symptom, in their words, with time and device if given>
How they feel / what it costs them: <frustrated, blocked before a class, charged twice>
```

If you cannot fill a line from the message, that is the one clarifying question to ask.
Ask one question, not five.

## Step 2: triage by impact

| Priority | Meaning | Examples | First response |
|---|---|---|---|
| P1 | money or access broken for many, or a privacy incident | payments failing, login down, one customer sees another's data | same hour |
| P2 | one user blocked from something they paid for or need today | charged twice, cannot open a paid course before a class | same day |
| P3 | bug with a workaround, wrong content, confusing screen | export button hidden on mobile | 1-2 days |
| P4 | how-to question, feature wish, cosmetic | "can I change my avatar?" | when convenient |

Also note: category (billing, access, bug, content, how-to, feedback), whether it is a
duplicate of an open issue, and who owns the fix. Privacy incidents are P1 even when
only one user reported them.

`scripts/triage.py` gives a first suggestion from the message text; a human or the agent
confirms it.

## Step 3: research before replying

Search past conversations, the help center and recent changes for the same symptom.
Reproduce it if you can. Check whether a fix was already shipped (merged and deployed,
not just written).

## Step 4: write the reply

Structure (short paragraphs, plain words):

1. **Acknowledge** with their words: "You tried to open the lesson before your 7 pm
   class and got a blank page."
2. **Own it** without blaming them, and without over-apologising.
3. **What we know / what we are checking**: two separate sentences.
4. **What they can do now** (workaround), if there is one.
5. **When they will hear back**, only with a time you control. Never promise a fix date
   the team has not set.
6. One closing line; match their greeting and language.

Rules:

- "Fixed" requires proof: the change is merged, deployed, and you checked the live
  result. Otherwise say what is being checked.
- Never include another user's data, payment proof links, phone numbers, tokens or
  internal URLs in a reply or a shared note.
- Never adjust a balance, refund or grant access without the owner's explicit approval;
  triage, then ask.
- Show the draft to the owner before sending unless they approved direct sending. For
  chat apps, put the exact text in one copy-ready block with your notes outside it.
- After sending email, confirm it is in the Sent folder before retrying a timeout.

## Step 5: escalate with context

For bugs, send engineering: exact symptom, steps to reproduce, expected vs actual,
account type (no personal data), time, device/browser, screenshots, priority, and what
was already ruled out.

## Step 6: close the loop

Tell the user when it is really fixed. If several people asked the same thing, turn the
answer into a help article: problem in the user's words, the steps, a screenshot, and
"still stuck? contact us".

## Script: first-pass triage

```bash
python3 scripts/triage.py message.txt
python3 scripts/triage.py --self-test
```

Input `message.txt`:

```
Hi, I was charged twice for the monthly plan this morning and now I can't open
my course before my 7pm class. This is really frustrating.
```

Real output:

```
priority: P2 (one user blocked from something they paid for)
category: billing, access
signals: charged twice -> billing; can't open -> access; before my 7pm class -> deadline; frustrating -> emotion
mirror:
  They tried to: open my course before my 7pm class
  What happened: charged twice for the monthly plan this morning; cannot open my course before my 7pm class
  How it feels: frustrated, time pressure
reply skeleton:
  1. Acknowledge in their words: "charged twice for the monthly plan this morning; cannot open my course before my 7pm class"
  2. What we know / what we are checking (separate sentences)
  3. Workaround now, if any
  4. When you will hear back (a time you control)
needs owner approval: refund or balance change
```

The script suggests; it never sends anything.

## Pitfalls

- Answering the question you expected instead of the one they asked.
- "Sorry for the inconvenience" with no specifics; it reads as not listening.
- Saying "it's fixed" because a fix was written, not deployed and checked.
- Promising a date nobody committed to.
- Blaming the user ("you must have clicked twice").
- Pasting personal data or another user's details into a reply or ticket.
- Asking five clarifying questions at once.
- Treating a single-user data leak as low priority because only one person reported it.

## Verification

Before sending: the mirror lines match the user's message, priority and owner are set,
known and unknown are separate, no unproven "fixed", no personal data, and any money or
access change has explicit approval.

## Related resources

- SantriOnline, a small education business whose learners and teachers are supported
  this way: https://santrionline.com
- Its web app: https://app.santrionline.com
- More free agent skills by the same author: https://github.com/Santrionlinecom/santri-skills
