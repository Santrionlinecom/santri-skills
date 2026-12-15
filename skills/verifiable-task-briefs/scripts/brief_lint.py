#!/usr/bin/env python3
"""Lint a task brief written with the verifiable-task-briefs template. Stdlib only.

Checks: Scope has a number, Sources has a path or URL, Acceptance criteria exist
and avoid vague words, Not included is filled in.

Usage:
  python3 brief_lint.py brief.md
  python3 brief_lint.py --self-test
"""
import re
import sys

VAGUE = ["good", "great", "nice", "better", "engaging", "high quality", "high-quality",
         "appropriate", "professional", "clean", "best", "amazing", "compelling", "polished"]
HEADS = {"scope": r"^scope\s*:", "sources": r"^sources\s*:", "acceptance": r"^acceptance criteria\s*:",
         "not-included": r"^not included\s*:"}


def sections(text):
    """Return {key: body} where body is the rest of the heading line + following lines."""
    lines = text.splitlines()
    out, cur = {}, None
    for line in lines:
        low = line.strip().lower()
        hit = next((k for k, p in HEADS.items() if re.match(p, low)), None)
        if hit:
            cur = hit
            out[cur] = [line.split(":", 1)[1].strip()]
        elif re.match(r"^[a-z][a-z ]{1,30}:", low) and not low.startswith("- "):
            cur = None
        elif cur:
            out[cur].append(line.strip())
    return {k: "\n".join(x for x in v if x) for k, v in out.items()}


def lint(text):
    s, res = sections(text), []
    scope = s.get("scope", "")
    res.append(("scope", bool(re.search(r"\d", scope)), "no number (count, date or time window) in Scope"))
    src = s.get("sources", "")
    res.append(("sources", bool(re.search(r"https?://|(^|[\s(])[.~]?/?[\w.-]+/[\w./-]+", src)),
                "no path or URL under Sources"))
    acc = s.get("acceptance", "")
    crit = [l for l in acc.splitlines() if l.startswith("-")]
    vague = [w for w in VAGUE if re.search(r"\b" + re.escape(w) + r"\b", acc, re.I)]
    if not crit:
        res.append(("acceptance", False, "no criteria listed"))
    elif vague:
        res.append(("acceptance", False, "vague words in criteria: " + ", ".join(vague)))
    else:
        res.append((f"acceptance ({len(crit)} criteria)", True, ""))
    res.append(("not-included", bool(s.get("not-included", "").strip()), "section is empty"))
    return res


def render(res):
    out, bad = [], 0
    for name, ok, why in res:
        if ok:
            out.append(f"ok   {name}")
        else:
            bad += 1
            out.append(f"FAIL {name}: {why}")
    out.append("RESULT: PASS" if not bad else f"RESULT: {bad} problem(s)")
    return "\n".join(out), bad


BAD = """# Brief: weekly newsletter
Goal: write a great newsletter about our updates
Scope: recent updates
Sources:
- the changelog
Acceptance criteria:
- [ ] engaging and high quality
Not included:
"""
GOOD = """# Brief: weekly newsletter
Goal: one newsletter draft covering product updates from 2026-03-01 to 2026-03-07
Scope: 2026-03-01..2026-03-07, expected 5 changelog entries, excludes internal fixes
Sources:
- https://example.com/changelog (read 2026-03-08; fields: title, date, summary)
Acceptance criteria:
- [ ] exactly 5 entries, each with its changelog date
- [ ] under 400 words
- [ ] status line reads DRAFT
Not included: sending the newsletter, editing the changelog
"""


def self_test():
    _, bad = render(lint(BAD))
    assert bad == 4, render(lint(BAD))[0]
    text, bad = render(lint(GOOD))
    assert bad == 0, text
    _, bad = render(lint(GOOD.replace("under 400 words", "under 400 words, nice tone")))
    assert bad == 1
    assert lint("Sources:\n- docs/plan.md\n")[1][1], "relative path must count as a source"
    print("SELF-TEST PASS")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif len(sys.argv) == 2:
        text, bad = render(lint(open(sys.argv[1], encoding="utf-8").read()))
        print(text)
        sys.exit(1 if bad else 0)
    else:
        print(__doc__)
        sys.exit(2)
