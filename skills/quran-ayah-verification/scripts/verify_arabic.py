#!/usr/bin/env python3
"""Compare two Arabic strings codepoint by codepoint.

Part of santri-skills (https://github.com/Santrionlinecom/santri-skills). MIT licence.
Standard library only.

Why: vocalised Arabic (Qur'an, hadith, du'a) is easy to mistype in ways the eye
cannot see. Two strings can look identical and still differ in one haraka, in the
order of shadda + fatha, in a tatweel, or in alef/ya variants. This tool reports
exactly where and what differs, split into:

  * letters   - the consonantal skeleton (rasm) differs  -> wrong text
  * harakat   - only diacritics differ                    -> wrong reading
  * other     - tatweel, spaces, punctuation, bidi marks  -> usually cosmetic

Usage:
  verify_arabic.py "<reference>" "<candidate>"
  verify_arabic.py --ref-file ref.txt --cand-file cand.txt
  verify_arabic.py --ayah 1:1 "<candidate>"        # fetch reference from api.quran.com
  verify_arabic.py --ayah 1:1 --script imlaei "<candidate>"
  verify_arabic.py --json ...                       # machine-readable output
  verify_arabic.py --self-test

Exit codes: 0 identical, 1 differences found, 2 usage/network error.
"""
from __future__ import annotations

import argparse
import difflib
import json
import sys
import unicodedata
import urllib.request

# Arabic diacritics: tanwin, short vowels, shadda, sukun, extra marks (U+064B-U+065F),
# superscript alef (U+0670), Qur'anic annotation signs (U+06D6-U+06ED),
# and the extended Arabic marks block used by some fonts (U+08D3-U+08FF).
def is_haraka(ch: str) -> bool:
    cp = ord(ch)
    return (
        0x064B <= cp <= 0x065F
        or cp == 0x0670
        or 0x06D6 <= cp <= 0x06ED
        or 0x08D3 <= cp <= 0x08FF
    )


TATWEEL = "\u0640"
BIDI_AND_ZW = {"\u200c", "\u200d", "\u200e", "\u200f", "\u061c", "\ufeff", "\u2066", "\u2067", "\u2068", "\u2069"}

# Letter variants folded only for the *search* skeleton, never for display.
SEARCH_FOLD = {
    "\u0623": "\u0627",  # alef with hamza above -> alef
    "\u0625": "\u0627",  # alef with hamza below -> alef
    "\u0622": "\u0627",  # alef with madda -> alef
    "\u0671": "\u0627",  # alef wasla -> alef
    "\u0649": "\u064a",  # alef maqsura -> ya
    "\u06cc": "\u064a",  # Farsi ya -> Arabic ya
    "\u0629": "\u0647",  # ta marbuta -> ha
    "\u0624": "\u0648",  # waw with hamza -> waw
    "\u0626": "\u064a",  # ya with hamza -> ya
    "\u06a9": "\u0643",  # keheh -> kaf
}


def classify(ch: str) -> str:
    if is_haraka(ch):
        return "harakat"
    if ch == TATWEEL or ch in BIDI_AND_ZW or ch.isspace():
        return "other"
    cat = unicodedata.category(ch)
    if cat.startswith("L"):
        return "letters"
    return "other"


def name(ch: str) -> str:
    try:
        return unicodedata.name(ch)
    except ValueError:
        return "UNKNOWN"


def describe(s: str) -> list[str]:
    return [f"U+{ord(c):04X} {name(c)}" for c in s]


def strip_harakat(s: str) -> str:
    return "".join(c for c in s if not is_haraka(c))


def display_clean(s: str) -> str:
    """Safe cleanup for display: NFC, drop tatweel/bidi/zero-width, collapse spaces.
    Never changes letters or harakat."""
    s = unicodedata.normalize("NFC", s)
    s = "".join(c for c in s if c != TATWEEL and c not in BIDI_AND_ZW)
    return " ".join(s.split())


def search_skeleton(s: str) -> str:
    """Aggressive normalisation for SEARCH/matching only. Never display this."""
    s = strip_harakat(display_clean(s))
    return "".join(SEARCH_FOLD.get(c, c) for c in s)


def compare(ref: str, cand: str) -> dict:
    result = {
        "identical": ref == cand,
        "identical_after_display_clean": display_clean(ref) == display_clean(cand),
        "same_letters_ignoring_harakat": strip_harakat(display_clean(ref)) == strip_harakat(display_clean(cand)),
        "same_search_skeleton": search_skeleton(ref) == search_skeleton(cand),
        "ref_length": len(ref),
        "cand_length": len(cand),
        "differences": [],
        "counts": {"letters": 0, "harakat": 0, "other": 0},
    }
    sm = difflib.SequenceMatcher(a=ref, b=cand, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        a, b = ref[i1:i2], cand[j1:j2]
        kinds = {classify(c) for c in a + b}
        kind = "letters" if "letters" in kinds else ("harakat" if "harakat" in kinds else "other")
        result["counts"][kind] += 1
        ctx_start = max(0, i1 - 6)
        result["differences"].append(
            {
                "op": op,
                "kind": kind,
                "ref_index": i1,
                "cand_index": j1,
                "ref": describe(a),
                "cand": describe(b),
                "context": ref[ctx_start : i2 + 6],
            }
        )
    return result


def verdict(r: dict) -> str:
    if r["identical"]:
        return "IDENTICAL: every codepoint matches."
    if r["identical_after_display_clean"]:
        return ("COSMETIC ONLY: same text after NFC normalisation; differs only in mark order "
                "(e.g. shadda+fatha vs fatha+shadda), tatweel, spacing or bidi marks. "
                "Store the reference bytes to stay byte-identical.")
    if r["same_letters_ignoring_harakat"]:
        return "HARAKAT DIFFER: same letters, different diacritics. Reading changes - fix before publishing."
    if r["same_search_skeleton"]:
        return ("LETTERS DIFFER (script/orthography variant): only alef/hamza/ya/ta-marbuta forms differ, "
                "e.g. Uthmani alef wasla vs plain alef. Compare against the SAME script before judging.")
    return "LETTERS DIFFER: the consonantal text is different. Wrong text - do not publish."


def fetch_ayah(key: str, script: str = "uthmani") -> str:
    if script not in {"uthmani", "imlaei", "indopak"}:
        raise ValueError("script must be uthmani, imlaei or indopak")
    url = f"https://api.quran.com/api/v4/quran/verses/{script}?verse_key={key}"
    req = urllib.request.Request(url, headers={"User-Agent": "santri-skills/verify_arabic"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.load(resp)
    verses = data.get("verses") or []
    if not verses:
        raise ValueError(f"no verse returned for {key}")
    return verses[0][f"text_{script}"].strip()


def print_report(r: dict) -> None:
    print(verdict(r))
    print(
        f"  letters diffs: {r['counts']['letters']}  harakat diffs: {r['counts']['harakat']}  "
        f"other diffs: {r['counts']['other']}"
    )
    for d in r["differences"]:
        print(f"- [{d['kind']}] {d['op']} at ref[{d['ref_index']}] / cand[{d['cand_index']}]  context: {d['context']}")
        print(f"    ref : {', '.join(d['ref']) or '(nothing)'}")
        print(f"    cand: {', '.join(d['cand']) or '(nothing)'}")


def self_test() -> int:
    # Synthetic strings built from explicit codepoints so the test needs no network
    # and no copied scripture.
    BA, SIN, MIM = "\u0628", "\u0633", "\u0645"
    KASRA, SUKUN, FATHA, SHADDA = "\u0650", "\u0652", "\u064e", "\u0651"
    LAM, ALEF, HA = "\u0644", "\u0627", "\u0647"
    word = BA + KASRA + SIN + SUKUN + MIM + KASRA
    checks = []

    r = compare(word, word)
    checks.append(("identical", r["identical"] and verdict(r).startswith("IDENTICAL")))

    r = compare(word, BA + FATHA + SIN + SUKUN + MIM + KASRA)  # kasra -> fatha
    checks.append(("harakat change detected", r["same_letters_ignoring_harakat"] and r["counts"]["harakat"] == 1 and r["counts"]["letters"] == 0))

    r = compare(word, BA + KASRA + SIN + SUKUN + MIM)  # final kasra dropped
    checks.append(("dropped haraka detected", verdict(r).startswith("HARAKAT")))

    r = compare(word, BA + KASRA + "\u0635" + SUKUN + MIM + KASRA)  # sin -> sad
    checks.append(("letter change detected", verdict(r).startswith("LETTERS")))

    r = compare(word, BA + KASRA + TATWEEL + SIN + SUKUN + MIM + KASRA)
    checks.append(("tatweel is cosmetic", verdict(r).startswith("COSMETIC")))

    a = ALEF + LAM + LAM + SHADDA + FATHA + HA  # shadda then fatha
    b = ALEF + LAM + LAM + FATHA + SHADDA + HA  # fatha then shadda
    r = compare(a, b)
    checks.append(("mark order: NFC treats as same", r["identical_after_display_clean"] and not r["identical"]))

    r = compare(ALEF + LAM + LAM + HA, "\u0671" + LAM + LAM + HA)  # plain alef vs alef wasla
    checks.append(("script variant flagged", "script/orthography variant" in verdict(r)))

    checks.append(("search fold alef/ta marbuta", search_skeleton("\u0623\u0629") == search_skeleton("\u0627\u0647")))
    checks.append(("display clean keeps harakat", display_clean(word) == word))

    ok = True
    for label, passed in checks:
        print(f"{'PASS' if passed else 'FAIL'}  {label}")
        ok &= passed
    print("self-test:", "OK" if ok else "FAILED")
    return 0 if ok else 1


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description="Codepoint diff for Arabic text (letters vs harakat).")
    p.add_argument("texts", nargs="*", help="reference and candidate (or only candidate with --ayah)")
    p.add_argument("--ref-file")
    p.add_argument("--cand-file")
    p.add_argument("--ayah", help="surah:ayah, fetch reference from api.quran.com")
    p.add_argument("--script", default="uthmani", help="uthmani (default), imlaei or indopak")
    p.add_argument("--json", action="store_true")
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args(argv)

    if a.self_test:
        return self_test()

    try:
        texts = list(a.texts)
        if a.ref_file:
            texts.insert(0, open(a.ref_file, encoding="utf-8").read().strip())
        if a.cand_file:
            texts.append(open(a.cand_file, encoding="utf-8").read().strip())
        if a.ayah:
            texts.insert(0, fetch_ayah(a.ayah, a.script))
    except Exception as e:  # network or file problems
        print(f"error: {e}", file=sys.stderr)
        return 2

    if len(texts) != 2:
        p.print_usage(sys.stderr)
        print("error: need exactly one reference and one candidate", file=sys.stderr)
        return 2

    r = compare(texts[0], texts[1])
    if a.json:
        r["verdict"] = verdict(r)
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print_report(r)
    return 0 if r["identical"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
