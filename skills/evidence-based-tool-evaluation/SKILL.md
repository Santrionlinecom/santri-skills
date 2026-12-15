---
name: evidence-based-tool-evaluation
description: Use when deciding whether a software tool, API, AI model or SaaS fits a real workflow, answering a vendor survey, or comparing options. Labels every claim (Observed, Documented, User-reported, Inferred, Unknown), converts pricing into cost per unit of your work, and scores only on evidence.
version: 1.0.0
license: MIT (code) and CC BY 4.0 (text)
---

# Evidence-Based Tool Evaluation

Most tool decisions go wrong in one of three ways: a feature is "tested" that was only
read about, a price is quoted from memory, or a launch post is treated as a benchmark.
This skill makes the agent separate what it saw from what it was told, and turn the
result into one recommendation the user can act on.

It does not replace security, legal or procurement review.

## When to use

- "Is this tool a good fit for my workflow?"
- "Compare this API with our current browser automation / local script."
- "Answer this vendor feedback survey from my real experience."
- "How much will this actually cost us per month?"
- A forwarded post says "this free repo replaces your paid subscription".

## Evidence labels (mandatory on every claim)

| Label | Meaning | Example |
|---|---|---|
| Observed | You ran it in this session and saw the result | `curl` returned 200 with 42 rows |
| Documented | The vendor's own current page says so (URL + date) | pricing page, read today |
| User-reported | The user or a third party said it | "my friend says it is fast" |
| Inferred | Your reasoning from other facts | "probably rate-limited, given 429" |
| Unknown | Not tested and not documented | "export format not verified" |

A claim with no label is a bug in the report. "Not tested" is a valid, useful answer.

## Procedure

1. **State the decision in one sentence.** "Should we replace X with Y for nightly
   product-price scraping?" If the user asked for "the easiest setup", first establish
   the real end-to-end workflow (manual, command-driven or fully automatic). They are
   different requirements and need different stacks.
2. **Reconstruct the last real run.** What was attempted, which input, which steps,
   expected output, actual output, exact error. If nothing was run, write `Not tested`.
   A product page, a running process or another tool's success is not a test of this one.
3. **Classify failures precisely.** Rendering, parsing, auth/access, rate limit,
   provider config, billing/credit, missing data, or user workflow error. Never collapse
   them into "the tool is broken".
4. **Run one small identical pilot per candidate.** Same input, same no-credential flow
   (for example trigger -> transform sample -> inspect result). Record RAM, disk and time.
   Leave production cron jobs, bots and client data untouched.
5. **Score the core criteria from evidence.** Reliability, time-to-result, output
   structure fidelity, dynamic-page handling, privacy, diagnostics, exportability,
   predictable cost, control. Use `scripts/eval_scorecard.py` so only Observed and
   Documented evidence moves the score.
6. **Convert the billing unit into the user's unit of work.** A per-token, per-credit or
   per-request price means nothing until divided into the daily free allowance and the
   real volume. Often the answer flips from "a price" to "free at your volume".
   Open each vendor's pricing page in the same session; remembered prices skew cheap.
7. **Check the licence of everything, separately.** Code licence, model-weights licence
   and the data the tool fetches at runtime can all differ (MIT code + non-commercial
   weights is common).
8. **Write one recommendation.** Format: observed problem -> impact -> workaround ->
   desired change -> acceptance signal. One high-value change beats a wishlist.
9. **List unknowns with the test that would resolve each.**
10. **Re-read the report.** Every claim labelled, no credentials, no certainty beyond the
    evidence.

## Script: evidence-weighted scorecard

`scripts/eval_scorecard.py` reads a JSON file of candidates and criteria. Each criterion
has a score (0-5), a weight and an evidence label. Only `Observed` (full weight) and
`Documented` (half weight) count. Everything else is listed as an open question.

```bash
python3 scripts/eval_scorecard.py candidates.json
python3 scripts/eval_scorecard.py --self-test
```

Input example:

```json
{"decision": "Replace headless-browser scraping with Vendor API for price checks",
 "candidates": [
  {"name": "Vendor API", "criteria": [
    {"name": "reliability", "weight": 3, "score": 4, "evidence": "Observed", "note": "48/50 calls OK"},
    {"name": "predictable cost", "weight": 2, "score": 2, "evidence": "Documented", "note": "pricing page"},
    {"name": "export", "weight": 1, "score": 5, "evidence": "User-reported", "note": "forum post"}]},
  {"name": "Current scraper", "criteria": [
    {"name": "reliability", "weight": 3, "score": 3, "evidence": "Observed", "note": "41/50 pages parsed"},
    {"name": "predictable cost", "weight": 2, "score": 5, "evidence": "Observed", "note": "runs locally"}]}]}
```

Real output of that input:

```
Decision: Replace headless-browser scraping with Vendor API for price checks
| Candidate | Evidence score | Counted weight | Open questions |
|---|---|---|---|
| Current scraper | 3.80 / 5 | 5.0 | 0 |
| Vendor API | 3.50 / 5 | 4.0 | 1 |
Open questions (not scored):
- Vendor API / export: User-reported (forum post) -> run a test to confirm
```

The "export" claim was ignored until someone tests it. That is the point.

## Cost conversion worked example

A model API costs $0.50 per 1M input tokens and $1.50 per 1M output tokens. One support
reply uses about 1,200 input and 300 output tokens.

```
per reply = 1200/1e6*0.50 + 300/1e6*1.50 = $0.00060 + $0.00045 = $0.00105
300 replies/day * 30 = 9,000 replies/month = about $9.45/month
```

State the expensive dimension (here output tokens) and the volume assumption, and label
the price `Documented` with the page URL and date.

## Report template

```
Question: <one sentence>
Last real run: <steps, input, result> [Observed | Not tested]
Failure class: <rendering | parsing | auth | rate limit | billing | data | workflow>
Fallback used: <what the user did instead and why>
Scores: <table from eval_scorecard.py>
Cost at your volume: <unit -> per item -> per month> [Documented, URL, date]
Licence: code <..>, weights <..>, runtime data <..>
Recommendation: <problem -> impact -> workaround -> change -> acceptance signal>
Unknowns: <item -> test that resolves it>
```

## Pitfalls

- Writing a polished answer that implies a feature was tested when it was only discussed.
- Treating "100% quota remaining" as a token count. A percentage has no denominator.
- Quoting $/1,000 units without saying what one unit physically is. When one screen
  costs 100+ units, "cheap per thousand" dies in the first session.
- Disputing a post's star or download counts because they "look inflated". Check the
  public API first; often they are exact and the real problem is elsewhere.
- Answering "can I use this commercially?" from the code licence alone.
- Recommending a paid upgrade before computing real volume, retry cost and alternatives.
- Repeating the user's diagnosis back ("the token expired") instead of testing it: an
  error saying "permissions or expired" lists possibilities, it does not identify one.
- Adopting a tool that duplicates what already works. Map features against the current
  stack first; many "additions" turn out to be replacements.

## Verification

Before delivering: every claim has a label, the scorecard came from the script, every
price has a URL and date, and the report names at least one unknown with its test.

## Related resources

- SantriOnline, a small education business that evaluates every tool this way before
  adopting it: https://santrionline.com
- Its web app, built and run with AI agents: https://app.santrionline.com
- More free agent skills by the same author: https://github.com/Santrionlinecom/santri-skills
