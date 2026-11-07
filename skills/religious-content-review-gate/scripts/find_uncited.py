#!/usr/bin/env python3
"""Flag sentences that make a religious claim without a citation.

Part of santri-skills. MIT licence. Standard library only.
Heuristic first pass for the religious-content-review-gate skill: it finds
sentences with religious markers (Indonesian, English, Arabic) and no citation
pattern. A human or agent must still read the whole draft.

Usage:
  find_uncited.py draft.md [--json]
  find_uncited.py --self-test
Exit codes: 0 nothing flagged, 1 sentences flagged, 2 usage error.
"""
from __future__ import annotations

import json
import re
import sys

MARKERS = [
    # Indonesian
    r"\bsabda\b", r"\bbersabda\b", r"\bhadi(?:ts|th|s)\b", r"\bayat\b", r"\bfirman\b",
    r"\bhukumnya\b", r"\bharam\b", r"\bwajib\b", r"\bsunnah\b", r"\bmakruh\b", r"\bbid'?ah\b",
    r"\bpara ulama\b", r"\bijma'?\b", r"\bpahala\b", r"\bdosa\b", r"\brasulullah\b", r"\bnabi\b",
    r"\bimam\s+\w+\s+(?:berkata|mengatakan|menyebutkan)\b", r"\bdiriwayatkan\b",
    # English
    r"\bthe prophet\b", r"\bprophet muhammad\b", r"\bhadith\b", r"\bquran\b", r"\bqur'an\b",
    r"\bscholars (?:say|agree)\b", r"\bit is (?:haram|forbidden|obligatory)\b", r"\breward\b",
    # Arabic
    r"قال رسول الله", r"صلى الله عليه وسلم", r"قال تعالى", "\ufdfa",
]

CITATION = [
    r"\bQS\.?\s*[\w'\- ]*\[?\d+\]?\s*:\s*\d+",       # QS. Al-Baqarah [2]: 255 / QS 2:255
    r"\b\d{1,3}\s*:\s*\d{1,3}\b",                     # 2:255
    r"\bHR\.?\s+\w+",                                  # HR. Bukhari
    r"\bno\.\s*\d+",                                    # no. 1907
    r"\b(?:Bukhari|Muslim|Abu Dawud|Abu Daud|Tirmidzi|Tirmidhi|Nasa'?i|Ibnu? Majah|Ahmad|Malik)\b\s*(?:no\.?\s*)?\d+",
    r"\b(?:juz|jilid|vol\.?|hlm\.?|p\.)\s*\d+",
    r"\bbab\b",
    r"\[\[[^\]]+\]\]",                                  # inline [[source]] markers
]

MARKER_RE = re.compile("|".join(MARKERS), re.IGNORECASE)
CITE_RE = re.compile("|".join(CITATION), re.IGNORECASE)
ABBREV_GUARD = "".join(
    f"(?<!{a})" for a in [r"\bHR\.", r"\bhr\.", r"\bno\.", r"\bNo\.", r"\bQS\.", r"hlm\.", r"vol\.", r"\bed\.", r"\bw\.", r"\bp\.", r"\bdkk\.", r"\bdll\."]
)
SPLIT_RE = re.compile(ABBREV_GUARD + r"(?<=[.!?\u061f])\s+|\n{2,}")


def sentences(text: str) -> list[tuple[int, str]]:
    out = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith(("#", "```", "|---")):
            continue
        for s in SPLIT_RE.split(line):
            s = s.strip()
            if s:
                out.append((lineno, s))
    return out


def find(text: str) -> list[dict]:
    flagged = []
    for lineno, s in sentences(text):
        m = MARKER_RE.search(s)
        if m and not CITE_RE.search(s):
            flagged.append({"line": lineno, "marker": m.group(0), "sentence": s})
    return flagged


def self_test() -> int:
    sample = (
        "Rasulullah bersabda bahwa amal tergantung niat (HR. al-Bukhari no. 1).\n"
        "Para ulama sepakat bahwa ini haram.\n"
        "Allah berfirman dalam QS. Al-Hujurat [49]: 6 agar kita memeriksa berita.\n"
        "Cuaca hari ini cerah.\n"
        "The Prophet said to smile at your brother.\n"
    )
    res = find(sample)
    lines = sorted(r["line"] for r in res)
    ok = lines == [2, 5]
    print("PASS" if ok else f"FAIL (flagged lines {lines}, expected [2, 5])", " find_uncited self-test")
    return 0 if ok else 1


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        return self_test()
    files = [a for a in argv if not a.startswith("--")]
    if len(files) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    text = open(files[0], encoding="utf-8").read()
    res = find(text)
    if "--json" in argv:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        for r in res:
            print(f"line {r['line']}: [{r['marker']}] {r['sentence']}")
        print(f"{len(res)} sentence(s) need a source, a rewrite, or removal.")
    return 1 if res else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
