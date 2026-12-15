---
name: multi-llm-quality-gate
description: Use when AI-generated content (quiz items, lessons, articles, product copy) must pass a quality bar before users see it. Builds a generate, validate twice independently, rewrite, recheck pipeline where numeric scores and blocking errors decide, model labels never do, and every technical failure means do not publish.
version: 1.0.0
license: MIT (code) and CC BY 4.0 (text)
---

# Multi-LLM Quality Gate

A generator that grades its own work is not a gate. This skill builds a pipeline in
which two independent validators judge each item from different angles, a rewriter fixes
only what failed, the result is checked again, and anything uncertain is held back.

It comes from a real build of a medical-English quiz bank, where validators caught
regional terms (British "draw bloods" in a US-English course) that every regex had missed.

## When to use

- Generated content must not go straight to users.
- You need two different judgments (for example teaching accuracy and natural language).
- There is a numeric quality bar and you need an audit trail.

## Pipeline

```
GENERATE -> VALIDATOR-1 -> VALIDATOR-2 -> REWRITE if needed -> RECHECK -> PASS -> PUBLISH
                                                  \-> after N cycles -> QUARANTINE
```

Rules:

1. **Every role is a separate call** with its own system instructions. Never ask one
   call to "write, grade and fix itself".
2. **Independence**: validator 2 never sees validator 1's verdict. They must be free to
   catch different defects.
3. **Validate the full package** the user will see (dialogue + question + options +
   explanation). A bare fragment rightly scores low on teaching value.
4. **Lock product constraints** (language variety, forbidden terms, answer-key format)
   and pass them to every role. The rewriter changes anything you did not lock.
5. **Cap the cycles** (2-3) and quarantine after that. Repeated rewrites can make good
   content worse; the cap is a real safety device, not a formality.

## Decide with scores, not labels (most important)

Same content, three runs, one real result:

```
run 1: FAIL   (all category scores 8-10, no blocking error)
run 2: PASS   (all category scores 8-10, no blocking error)
run 3: FAIL   (all category scores 8-10, no blocking error)
```

Models also invent labels outside your enum (`REVISE`, `NEEDS_REVISION`). The numbers
were stable; the label was not. So:

```python
passed = (not blocking_errors) and all(s >= threshold for s in scores.values())
# never: passed = (label == "PASS")
```

Store the label as metadata only. A permissive label can never override a low score.

## Fail-safe: default is DO NOT PUBLISH

Hold the item when any of these happens:

- the response is incomplete or the JSON cannot be parsed after a retry;
- a validator times out;
- a score is missing;
- rewritten content has not been rechecked;
- a locked constraint is violated after PASS (run a post-check).

A technical error is never a pass.

## Parsing pitfalls you will hit

1. **CLIs echo the prompt.** Example JSON inside your instructions gets parsed as the
   answer. Put a marker such as `=== CONTENT TO EVALUATE ===` before the content and
   parse only text after the last marker, then take the last balanced JSON object that
   contains the expected keys, not the first.
2. **Box-drawing output wraps long strings**, inserting newlines inside JSON string
   values. Rejoin newlines that fall inside quotes before parsing.

Both make a correct validator look broken. Check parsing before blaming the model.
`scripts/gate.py` implements both fixes plus the decision rule.

## Post-check: USE versus EXPLAIN

A naive forbidden-word check flags this valid teaching sentence:
*"'bloods' is Commonwealth usage rather than US"*, and also this real violation:
*"Can you draw bloods for a gas?"*. Distinguish by location: words in the learner-facing
text (dialogue, options) are a use; words in the explanation are teaching. For
unstructured text use context markers (`rather than`, `instead of`, `avoid`).
Test the checker both ways before trusting it.

## Script: parse and decide

```bash
python3 scripts/gate.py decide v1.txt v2.txt --threshold 7
python3 scripts/gate.py --self-test
```

`v1.txt` and `v2.txt` are raw validator outputs (prompt echo and wrapping included).
Each must end with a JSON object holding `scores` (category -> 0-10), `blocking_errors`
(list) and optionally `label`.

Real output for a validator that said `"label": "PASS"` but scored naturalness 5:

```
v1.txt: scores ok, min 8 (accuracy), blocking 0, label PASS
v2.txt: scores ok, min 5 (naturalness), blocking 0, label PASS
DECISION: HOLD -> rewrite (below threshold 7: v2.txt naturalness=5)
```

And for an unparseable validator response:

```
v1.txt: scores ok, min 8 (accuracy), blocking 0, label PASS
v2.txt: UNPARSEABLE
DECISION: HOLD -> do not publish (technical failure is never a pass)
```

## Prove the gate before bulk runs

Write two-way test cases:

- bad items must be held (wrong key, ambiguous stem, fake distractor, stiff language,
  too hard);
- good items must pass without a rewrite. This is the case that proves the gate judges
  rather than rejects everything.

For a bad item, "held then passed after rewrite" and "quarantined" are both acceptable.
Passing without ever being held is the only failure.

Run the gate on a few real items first. One real catch often pays for the whole build.

## Cost control

- Validate when content is created or updated, not when a user opens it:
  `generate -> validate once -> store the PASS version -> serve many times`.
- Measure real cost on 5-10 items before a bulk run; model price differences can be 20x.
- Tier models: a cheap model for simple items, a strong one for high-stakes items.

## Pitfalls

- Using the model's PASS/FAIL label as the decision.
- Letting the rewriter add questions until the answer key no longer matches, or put the
  correct answer in position A every time. Check key alignment and answer-position spread.
- Treating a parse error as "validator says fail" (or worse, as pass).
- Skipping the recheck after a rewrite.
- No good-item test case, so nobody notices the gate rejects everything.
- Running validation on every page view.

## Verification

The gate is ready when the self-test passes, the two-way cases behave as expected on
real items, and a forced technical failure (timeout, bad JSON) results in HOLD.

## Related resources

- SantriOnline, an education business that runs AI-written learning content through
  gates like this: https://santrionline.com
- Its web app: https://app.santrionline.com
- More free agent skills by the same author: https://github.com/Santrionlinecom/santri-skills
