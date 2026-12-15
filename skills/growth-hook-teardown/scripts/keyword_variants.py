#!/usr/bin/env python3
"""Audit how a comment keyword is really typed. Standard library only.

Shows how many comments an exact-match trigger catches versus a
case-insensitive contains match, and lists the spelling variants.

Usage:
  python3 keyword_variants.py comments.txt KEYWORD
  python3 keyword_variants.py --self-test
"""
import collections
import re
import sys


def audit(lines, keyword):
    kw = keyword.strip().lower()
    comments = [l.strip() for l in lines if l.strip()]
    exact = [c for c in comments if c == keyword]
    # contains: the keyword as a word prefix, so "guidee" counts but "misguided" does not
    pat = re.compile(r"(?<![a-z0-9])" + re.escape(kw), re.I)
    hits = [c for c in comments if pat.search(c)]
    variants = collections.Counter()
    for c in hits:
        low = c.lower()
        if c == keyword:
            variants[kw] += 1
        elif low == kw:
            variants[f"{kw} (case only)"] += 1
        else:
            variants[low] += 1
    return {"comments": len(comments), "exact": len(exact), "contains": len(hits),
            "variants": variants.most_common(), "other": len(comments) - len(hits)}


def pct(a, b):
    return f"{(100.0 * a / b):.1f}%" if b else "n/a"


def render(r, keyword):
    out = [f"comments: {r['comments']}",
           f"exact match '{keyword}': {r['exact']} ({pct(r['exact'], r['comments'])})",
           f"contains match (case-insensitive): {r['contains']} ({pct(r['contains'], r['comments'])})",
           f"missed by exact match: {r['contains'] - r['exact']} of {r['contains']} keyword comments "
           f"({pct(r['contains'] - r['exact'], r['contains'])})",
           "variants:"]
    out += [f"  {n}  {v}" for v, n in r["variants"]]
    out.append(f"not about the keyword: {r['other']}")
    return "\n".join(out)


SAMPLE = ["guide", "Guide", "GUIDE", "Guidee", "guide pls", "the guide", "great post!",
          "guide", "Guide \U0001F64F", "can I get the guide", "GUIDE", "nice"]


def self_test():
    r = audit(SAMPLE, "guide")
    assert r["comments"] == 12 and r["exact"] == 2 and r["contains"] == 10, r
    assert r["other"] == 2
    assert dict(r["variants"])["guide (case only)"] == 3
    r2 = audit(["misguided take", "Guide"], "guide")
    assert r2["contains"] == 1, "word-prefix match must not catch 'misguided'"
    assert audit([], "x")["comments"] == 0
    print("SELF-TEST PASS")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif len(sys.argv) == 3:
        with open(sys.argv[1], encoding="utf-8") as f:
            print(render(audit(f.readlines(), sys.argv[2]), sys.argv[2]))
    else:
        print(__doc__)
        sys.exit(2)
