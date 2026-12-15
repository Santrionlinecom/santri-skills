#!/usr/bin/env python3
"""Parse noisy validator outputs and decide PASS / HOLD. Standard library only.

Decision rule: every validator parsed, no blocking errors, every score >= threshold.
The model's own label is recorded but never decides. Any technical failure = HOLD.

Usage:
  python3 gate.py decide OUT1.txt [OUT2.txt ...] [--threshold 7]
  python3 gate.py --self-test
"""
import json
import re
import sys

MARKER = "=== CONTENT TO EVALUATE ==="
REQUIRED = ("scores", "blocking_errors")


def join_wrapped_strings(text):
    """Replace newlines that fall INSIDE JSON strings with a space."""
    out, in_str, esc = [], False, False
    for ch in text:
        if esc:
            out.append(ch)
            esc = False
            continue
        if ch == "\\":
            out.append(ch)
            esc = True
            continue
        if ch == '"':
            in_str = not in_str
            out.append(ch)
            continue
        if ch in "\r\n\t" and in_str:
            if out and out[-1] != " ":
                out.append(" ")
            continue
        out.append(ch)
    return re.sub(r"(?<=\S)  +", " ", "".join(out))


def balanced_objects(text):
    """Yield every balanced {...} substring (string-aware)."""
    starts = [i for i, c in enumerate(text) if c == "{"]
    for s in starts:
        depth, in_str, esc = 0, False, False
        for j in range(s, len(text)):
            c = text[j]
            if esc:
                esc = False
                continue
            if c == "\\":
                esc = True
            elif c == '"':
                in_str = not in_str
            elif not in_str:
                if c == "{":
                    depth += 1
                elif c == "}":
                    depth -= 1
                    if depth == 0:
                        yield text[s:j + 1]
                        break


def parse_validator(raw):
    if MARKER in raw:
        raw = raw.rsplit(MARKER, 1)[1]
    raw = join_wrapped_strings(raw)
    last = None
    for cand in balanced_objects(raw):
        try:
            obj = json.loads(cand)
        except ValueError:
            continue
        if isinstance(obj, dict) and all(k in obj for k in REQUIRED):
            last = obj
    return last


def decide(results, threshold):
    """results: list of (name, parsed_or_None). Returns (decision, reason, lines)."""
    lines, low, blocking = [], [], []
    for name, r in results:
        if r is None:
            lines.append(f"{name}: UNPARSEABLE")
            return "HOLD", "do not publish (technical failure is never a pass)", lines
        scores = r.get("scores") or {}
        if not scores or not all(isinstance(v, (int, float)) for v in scores.values()):
            lines.append(f"{name}: SCORES MISSING")
            return "HOLD", "do not publish (missing scores)", lines
        cat, mn = min(scores.items(), key=lambda kv: kv[1])
        lines.append(f"{name}: scores ok, min {mn:g} ({cat}), blocking {len(r['blocking_errors'])}, "
                     f"label {r.get('label', '-')}")
        low += [f"{name} {k}={v:g}" for k, v in scores.items() if v < threshold]
        blocking += [f"{name}: {b}" for b in r["blocking_errors"]]
    if blocking:
        return "HOLD", "rewrite (blocking: " + "; ".join(blocking) + ")", lines
    if low:
        return "HOLD", f"rewrite (below threshold {threshold:g}: " + ", ".join(low) + ")", lines
    return "PASS", "store this version, then serve it", lines


def self_test():
    echo = ('Instructions: reply like {"scores": {"x": 10}, "blocking_errors": [], "label": "PASS"}\n'
            + MARKER + '\nitem...\n'
            '{"scores": {"accuracy": 9, "naturalness": 8}, "blocking_errors": [],\n'
            ' "label": "FAIL", "notes": "fine but the label\n  is unstable"}')
    p = parse_validator(echo)
    assert p and p["scores"]["accuracy"] == 9, p
    assert "label is unstable" in p["notes"], "wrapped string must be rejoined"
    # label FAIL with high scores still passes: label never decides
    d, _, _ = decide([("a", p)], 7)
    assert d == "PASS"
    # label PASS with a low score is held
    lowp = {"scores": {"naturalness": 5}, "blocking_errors": [], "label": "PASS"}
    d, why, _ = decide([("a", p), ("b", lowp)], 7)
    assert d == "HOLD" and "naturalness=5" in why
    # blocking error holds
    d, _, _ = decide([("a", {"scores": {"x": 10}, "blocking_errors": ["wrong key"]})], 7)
    assert d == "HOLD"
    # unparseable holds
    assert parse_validator("model timed out") is None
    d, why, _ = decide([("a", None)], 7)
    assert d == "HOLD" and "technical" in why
    print("SELF-TEST PASS")


def main(argv):
    if argv == ["--self-test"]:
        self_test()
        return 0
    if not argv or argv[0] != "decide":
        print(__doc__)
        return 2
    threshold, files, rest = 7.0, [], argv[1:]
    i = 0
    while i < len(rest):
        if rest[i] == "--threshold":
            threshold = float(rest[i + 1])
            i += 2
        else:
            files.append(rest[i])
            i += 1
    results = [(f, parse_validator(open(f, encoding="utf-8").read())) for f in files]
    d, why, lines = decide(results, threshold)
    print("\n".join(lines))
    print(f"DECISION: {d} -> {why}")
    return 0 if d == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
