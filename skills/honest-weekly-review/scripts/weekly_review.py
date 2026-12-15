#!/usr/bin/env python3
"""Weekly project review: strongest signal, verdict and hours. Stdlib only.

Signal ladder: 1 money > 2 buyer_questions > 3 usage > 4 attention.
Verdicts: KEEP (level 1-2), FIX ONE THING (level 3), PAUSE (attention only for
>= 4 weeks), STOP (no signal for >= 3 weeks), WATCH (too early to judge).

Usage:
  python3 weekly_review.py week.json
  python3 weekly_review.py --self-test
"""
import json
import sys

LADDER = [(1, "money"), (2, "buyer_questions"), (3, "usage"), (4, "attention")]
LABEL = {"money": "money", "buyer_questions": "buyer questions", "usage": "usage", "attention": "attention"}
ORDER = {"KEEP": 0, "FIX ONE THING": 1, "WATCH": 2, "PAUSE": 3, "STOP": 4}


def strongest(p):
    for lvl, key in LADDER:
        v = p.get(key)
        if isinstance(v, (int, float)) and v > 0:
            return lvl, key, v
    return None


def verdict(p):
    s = strongest(p)
    if s and s[0] <= 2:
        return "KEEP"
    if s and s[0] == 3:
        return "FIX ONE THING"
    if s and s[0] == 4:
        return "PAUSE" if p.get("weeks_attention_only", 0) >= 4 else "WATCH"
    return "STOP" if p.get("weeks_without_signal", 0) >= 3 else "WATCH"


def review(week):
    rows = []
    for p in week["projects"]:
        s = strongest(p)
        sig = f"{s[0]} {LABEL[s[1]]} ({s[2]:g})" if s else "none"
        v = verdict(p)
        h, b = p.get("hours", 0), p.get("budget_hours")
        hrs = f"{h:g} ({b:g})" + (" OVER" if b is not None and h > b else "") if b is not None else f"{h:g}"
        rows.append((ORDER[v], s[0] if s else 9, p["name"], sig, v, hrs, h))
    rows.sort()
    total = sum(r[6] for r in rows)
    wasted = sum(r[6] for r in rows if r[4] in ("PAUSE", "STOP"))
    return rows, total, wasted


def render(week):
    rows, total, wasted = review(week)
    out = ["| Project | Strongest signal | Verdict | Hours (budget) |", "|---|---|---|---|"]
    out += [f"| {r[2]} | {r[3]} | {r[4]} | {r[5]} |" for r in rows]
    cap = week.get("capacity_hours")
    line = f"Hours: {total:g}" + (f" of {cap:g} capacity" if cap else "")
    if wasted:
        line += f"; {wasted:g} h went to PAUSE/STOP projects -> move them first."
    out.append(line)
    out.append("Next: answer every buyer question with an offer; for FIX projects add one ask\n"
               "(price, call button or \"what would you pay for\" email) and re-measure next week.")
    return "\n".join(out)


EXAMPLE = {"capacity_hours": 30, "projects": [
    {"name": "Template shop", "budget_hours": 8, "hours": 6, "weeks_running": 10, "money": 2,
     "buyer_questions": 1, "usage": 40, "attention": 120, "weeks_without_signal": 0},
    {"name": "Newsletter", "budget_hours": 5, "hours": 9, "weeks_running": 8, "money": 0,
     "buyer_questions": 0, "usage": 0, "attention": 2300, "weeks_attention_only": 6},
    {"name": "Study app", "budget_hours": 10, "hours": 12, "weeks_running": 5, "money": 0,
     "buyer_questions": 0, "usage": 35, "attention": 15},
    {"name": "Podcast idea", "budget_hours": 3, "hours": 4, "weeks_running": 4, "money": 0,
     "buyer_questions": 0, "usage": 0, "attention": 0, "weeks_without_signal": 4}]}


def self_test():
    v = {p["name"]: verdict(p) for p in EXAMPLE["projects"]}
    assert v == {"Template shop": "KEEP", "Newsletter": "PAUSE", "Study app": "FIX ONE THING",
                 "Podcast idea": "STOP"}, v
    # one buyer question beats any amount of attention
    assert verdict({"buyer_questions": 1, "attention": 10 ** 6}) == "KEEP"
    # attention-only for 2 weeks is too early to pause
    assert verdict({"attention": 500, "weeks_attention_only": 2}) == "WATCH"
    # no signal for 1 week is too early to stop
    assert verdict({"weeks_without_signal": 1}) == "WATCH"
    rows, total, wasted = review(EXAMPLE)
    assert total == 31 and wasted == 13 and rows[0][2] == "Template shop"
    print("SELF-TEST PASS")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif len(a) == 1:
        print(render(json.load(open(a[0], encoding="utf-8"))))
    else:
        print(__doc__)
        sys.exit(2)
