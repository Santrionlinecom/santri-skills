#!/usr/bin/env python3
"""Evidence-weighted scorecard for tool evaluations. Standard library only.

Only Observed (full weight) and Documented (half weight) evidence moves a score.
User-reported, Inferred and Unknown criteria are listed as open questions.

Usage:
  python3 eval_scorecard.py candidates.json
  python3 eval_scorecard.py --self-test
"""
import json
import sys

FACTOR = {"Observed": 1.0, "Documented": 0.5}
LABELS = {"Observed", "Documented", "User-reported", "Inferred", "Unknown"}


def score(data):
    rows, questions, errors = [], [], []
    for c in data.get("candidates", []):
        num = den = 0.0
        open_q = 0
        for k in c.get("criteria", []):
            ev = k.get("evidence")
            if ev not in LABELS:
                errors.append(f"{c['name']} / {k.get('name')}: missing or unknown evidence label {ev!r}")
                continue
            s, w = float(k.get("score", 0)), float(k.get("weight", 1))
            if not 0 <= s <= 5:
                errors.append(f"{c['name']} / {k['name']}: score {s} outside 0-5")
                continue
            f = FACTOR.get(ev)
            if f is None:
                open_q += 1
                questions.append(f"{c['name']} / {k['name']}: {ev} ({k.get('note', '')}) -> run a test to confirm")
                continue
            num += s * w * f
            den += w * f
        rows.append((c["name"], num / den if den else None, den, open_q))
    rows.sort(key=lambda r: -(r[1] or -1))
    return rows, questions, errors


def render(data):
    rows, questions, errors = score(data)
    out = [f"Decision: {data.get('decision', '(not stated)')}",
           "| Candidate | Evidence score | Counted weight | Open questions |",
           "|---|---|---|---|"]
    for name, s, den, oq in rows:
        out.append(f"| {name} | {'n/a (no evidence)' if s is None else f'{s:.2f} / 5'} | {den:.1f} | {oq} |")
    if questions:
        out.append("Open questions (not scored):")
        out += [f"- {q}" for q in questions]
    if errors:
        out.append("Errors (fix the input):")
        out += [f"- {e}" for e in errors]
    return "\n".join(out), bool(errors)


EXAMPLE = {"decision": "Replace headless-browser scraping with Vendor API for price checks",
           "candidates": [
               {"name": "Vendor API", "criteria": [
                   {"name": "reliability", "weight": 3, "score": 4, "evidence": "Observed", "note": "48/50 calls OK"},
                   {"name": "predictable cost", "weight": 2, "score": 2, "evidence": "Documented", "note": "pricing page"},
                   {"name": "export", "weight": 1, "score": 5, "evidence": "User-reported", "note": "forum post"}]},
               {"name": "Current scraper", "criteria": [
                   {"name": "reliability", "weight": 3, "score": 3, "evidence": "Observed", "note": "41/50 pages parsed"},
                   {"name": "predictable cost", "weight": 2, "score": 5, "evidence": "Observed", "note": "runs locally"}]}]}


def self_test():
    rows, q, e = score(EXAMPLE)
    assert not e, e
    d = {r[0]: r for r in rows}
    assert abs(d["Current scraper"][1] - 3.8) < 1e-9
    assert abs(d["Vendor API"][1] - 3.5) < 1e-9  # (12 + 2) / 4
    assert len(q) == 1 and "export" in q[0]
    _, _, e2 = score({"candidates": [{"name": "X", "criteria": [{"name": "a", "score": 3, "weight": 1}]}]})
    assert e2, "unlabelled claim must be an error"
    rows3, _, _ = score({"candidates": [{"name": "Y", "criteria": [
        {"name": "a", "score": 5, "weight": 1, "evidence": "Inferred"}]}]})
    assert rows3[0][1] is None, "inferred-only candidate must have no score"
    print("SELF-TEST PASS")


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--self-test":
        self_test()
    elif len(sys.argv) == 2:
        text, bad = render(json.load(open(sys.argv[1], encoding="utf-8")))
        print(text)
        sys.exit(1 if bad else 0)
    else:
        print(__doc__)
        sys.exit(2)
