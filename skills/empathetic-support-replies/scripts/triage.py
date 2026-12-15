#!/usr/bin/env python3
"""First-pass support triage: priority, category, mirror lines, reply skeleton.
Standard library only. Suggests; never sends anything.

Usage:
  python3 triage.py message.txt
  python3 triage.py --self-test
"""
import re
import sys

RULES = [  # (regex, category, label)
    (r"\b(?:someone else'?s|another (?:user|customer|member)'?s?|other people'?s) (?:data|account|details|orders?)",
     "privacy", "privacy"),
    (r"\b(?:charged twice|double charged|charged two times|paid but|refund|overcharged|billing)\b", "billing", "billing"),
    (r"\b(?:can'?t|cannot|couldn'?t|unable to) (?:log ?in|sign ?in|open|access|enter|start)\b", "access", "access"),
    (r"\b(?:error|broken|blank page|crash(?:es|ed)?|doesn'?t work|not working|stuck)\b", "bug", "bug"),
    (r"\b(?:wrong|incorrect|typo|mistake) (?:answer|content|text|translation|price)\b", "content", "content"),
    (r"^\s*(?:how (?:do|can) i|can i|is it possible|where (?:do|can) i)\b", "how-to", "how-to"),
    (r"\b(?:would be (?:great|nice)|feature request|please add|wish)\b", "feedback", "feedback"),
]
WIDE = r"\b(?:everyone|all (?:users|students|customers)|nobody can|site is down|whole (?:site|app))\b"
DEADLINE = r"\b(?:before (?:my|the|our) [\w: ]{1,20}|today|tonight|in an hour|deadline|exam|class (?:starts|begins))"
EMOTION = {"frustrat": "frustrated", "angry": "angry", "upset": "upset", "disappoint": "disappointed",
           "worried": "worried", "confus": "confused", "annoy": "annoyed"}


def clauses(text):
    text = re.sub(r"\s+", " ", text)
    parts = re.split(r"[.!?;\n]+|,\s*(?:and\s+)?(?:now|but|so)\s+|\s+and now\s+", text)
    out = []
    for p in parts:
        p = re.sub(r"^\s*(?:hi|hello|hey)\b[^,]*,?\s*", "", p.strip(), flags=re.I)
        p = re.sub(r"^(?:and\s+)?(?:now\s+)?(?:i\s+(?:was|am|have been|got)\s+|i\s+)", "", p, flags=re.I)
        if p:
            out.append(p.strip())
    return out


def triage(text):
    low = text.lower()
    cats, signals = [], []
    for pat, cat, label in RULES:
        m = re.search(pat, low, re.I | re.M)
        if m:
            signals.append(f"{m.group(0).strip()} -> {label}")
            if cat not in cats:
                cats.append(cat)
    dl = re.search(DEADLINE, low)
    if dl:
        signals.append(f"{dl.group(0).strip()} -> deadline")
    feel = []
    for stem, word in EMOTION.items():
        m = re.search(r"\b" + stem + r"\w*", low)
        if m:
            signals.append(f"{m.group(0)} -> emotion")
            feel.append(word)
    if dl:
        feel.append("time pressure")
    wide = re.search(WIDE, low)
    if "privacy" in cats or wide:
        pri = "P1 (money or access broken for many, or a privacy incident)"
    elif ("billing" in cats and "access" in cats) or ("access" in cats and dl) or "billing" in cats:
        pri = "P2 (one user blocked from something they paid for)"
    elif "bug" in cats or "content" in cats or "access" in cats:
        pri = "P3 (bug or wrong content, workaround may exist)"
    else:
        pri = "P4 (how-to, wish or cosmetic)"
    cl = clauses(text)
    blocked = next((c for c in cl if re.search(r"\b(?:can'?t|cannot|couldn'?t|unable to)\b", c, re.I)), None)
    goal = re.sub(r"^.*?\b(?:can'?t|cannot|couldn'?t|unable to)\s+", "", blocked, flags=re.I) if blocked else None
    happened = [c for c in cl if any(re.search(p, c, re.I) for p, _, _ in RULES)]
    happened = [re.sub(r"\b(?:can'?t|couldn'?t)\b", "cannot", c, flags=re.I) for c in happened]
    return {"priority": pri, "cats": cats or ["unclear"], "signals": signals, "goal": goal,
            "happened": happened, "feel": feel, "money": "billing" in cats,
            "access_change": "access" in cats}


def render(t):
    out = [f"priority: {t['priority']}", "category: " + ", ".join(t["cats"]),
           "signals: " + ("; ".join(t["signals"]) or "none found"), "mirror:",
           f"  They tried to: {t['goal'] or 'UNCLEAR -> ask this one question'}",
           f"  What happened: {'; '.join(t['happened']) or 'UNCLEAR -> ask this one question'}",
           f"  How it feels: {', '.join(t['feel']) or 'not stated'}", "reply skeleton:"]
    ack = "; ".join(t["happened"]) if t["happened"] else "<their problem in their words>"
    out += [f"  1. Acknowledge in their words: \"{ack}\"",
            "  2. What we know / what we are checking (separate sentences)",
            "  3. Workaround now, if any",
            "  4. When you will hear back (a time you control)"]
    need = (["refund or balance change"] if t["money"] else []) + (["granting access"] if t["access_change"] and not t["money"] else [])
    if need:
        out.append("needs owner approval: " + ", ".join(need))
    return "\n".join(out)


SAMPLE = ("Hi, I was charged twice for the monthly plan this morning and now I can't open\n"
          "my course before my 7pm class. This is really frustrating.\n")


def self_test():
    t = triage(SAMPLE)
    assert t["priority"].startswith("P2") and t["cats"] == ["billing", "access"], t
    assert t["goal"].startswith("open my course"), t["goal"]
    assert "frustrated" in t["feel"] and "time pressure" in t["feel"]
    assert triage("I can see another user's data on my dashboard!")["priority"].startswith("P1")
    assert triage("Nobody can log in since 9am")["priority"].startswith("P1")
    assert triage("How do I change my avatar?")["priority"].startswith("P4")
    assert triage("The export button gives an error on mobile")["priority"].startswith("P3")
    assert "UNCLEAR" in render(triage("hello"))
    print("SELF-TEST PASS")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif len(a) == 1:
        print(render(triage(open(a[0], encoding="utf-8").read())))
    else:
        print(__doc__)
        sys.exit(2)
