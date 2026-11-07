---
name: arabic-text-qa
description: Use when generating, storing, searching or rendering Arabic text (harakat, tatweel, letter variants, RTL, fonts, OCR). Keep display text exact; normalise only for search.
---

# Arabic text QA

Arabic breaks in three places: in the **bytes** (wrong or reordered codepoints), in the **pipeline** (normalisation, OCR, model "corrections"), and in the **rendering** (fonts, shaping, direction). Check all three. For Qur'an text also follow `quran-ayah-verification`, whose `verify_arabic.py` script does the byte-level diff used below.

## 1. Bytes: know what you are looking at

| Item | Codepoints | Trap |
|---|---|---|
| Harakat (fatha, damma, kasra, sukun, shadda, tanwin) | U+064B–U+0652 | Dropped, shifted to the next letter, or reordered (shadda+fatha vs fatha+shadda look identical). |
| Superscript (dagger) alef | U+0670 | Silently deleted by "cleanup" code; it changes the word in Uthmani text. |
| Qur'anic annotation marks | U+06D6–U+06ED | Pause signs and small letters; part of Uthmani text, not decoration. |
| Tatweel (kashida) | U+0640 | Stretches letters for layout. Breaks search and exact comparison. Never store it inside scripture you did not copy that way. |
| Alef forms | ا أ إ آ ٱ (U+0627, 0623, 0625, 0622, 0671) | Hamza placement is spelling, not style. ٱ (wasla) belongs to Uthmani script. |
| Ya / alef maqsura | ي (U+064A) vs ى (U+0649) vs Farsi ی (U+06CC) | Persian/Urdu keyboards insert U+06CC; it looks right and fails search. |
| Ta marbuta / ha | ة (U+0629) vs ه (U+0647) | Different letters. Fold only for search. |
| Kaf | ك (U+0643) vs Persian ک (U+06A9) | Same as the ya trap. |
| Invisible controls | U+200C/200D, U+200E/200F, U+061C, U+FEFF | Pasted from apps; break matching and sometimes shaping. |

Inspect unknown text by codepoint, not by eye:

```bash
python3 -c "import sys,unicodedata;[print(f'U+{ord(c):04X}',unicodedata.name(c,'?')) for c in sys.argv[1]]" "<text>"
```

## 2. Pipeline: two copies, two purposes

- **Display copy:** exactly the source bytes. Allowed changes: Unicode NFC, removing zero-width/bidi controls, collapsing spaces. Nothing else.
- **Search copy:** a separate field. Strip harakat and tatweel, fold أإآٱ→ا, ى→ي, ة→ه, ؤ→و, ئ→ي, ی→ي, ک→ك. Never show the search copy to readers.
- Never let a language model "fix", re-vocalise or re-spell religious Arabic in place. If a model adds harakat (tashkil) to unvocalised text, compare the bare letters of output vs input and **reject** any output whose letters changed; label machine-added harakat as such until a qualified reader approves.
- Reject Latin letters inside Arabic model output; it signals a broken generation.

## 3. OCR from scanned kitab

- Arabic OCR is unreliable for harakat. Marks drop, shift, or are invented. Promise faster correction, not automatic ingestion.
- Typical noise: running headers and page numbers mixed into text, footnote numbers glued to words, broken ligatures (لا), confusions between ة/ه, ى/ي, dotted letters (ب ت ث ن ي), and marginal notes (hawasyi) merged into the main text.
- Keep raw OCR in a quarantine field, mark rows `reviewed=false`, and display only reviewed rows.
- Mark every page with its source page number so a reviewer can check it against the scan.

## 4. Rendering: HTML, SVG, images, video

- HTML: set `lang="ar"` and `dir="rtl"` on the Arabic element (not only CSS `direction`). For mixed lines use `<bdi>` or `unicode-bidi: isolate` so numbers and Latin do not jump around.
- Use a font that supports full vocalisation and Qur'anic marks (e.g. Amiri, Scheherazade New, Noto Naskh Arabic; KFGQPC fonts for mushaf style). Many UI fonts render harakat on top of each other or drop U+0670.
- Give Arabic a larger `line-height` (1.8–2.2) so stacked marks are not clipped.
- Never use `letter-spacing` on Arabic; it disconnects letters. Do not justify scripture with inserted tatweel.
- SVG: some renderers do not shape Arabic in `<text>`. Render the text in a browser and screenshot, or convert text to paths with a shaping-aware tool.
- Video and image tools (ffmpeg drawtext, older PIL) may draw Arabic unshaped and left-to-right: isolated, reversed letters. Render the caption as an HTML/PNG overlay in a real browser instead, or use a shaping-capable pipeline (HarfBuzz/libraqm).
- **Always check the rendered output**, zoomed in: letters joined, harakat on the correct letter, nothing clipped at the edges, correct reading order.

## Checklist

- [ ] Display text byte-identical to source (`verify_arabic.py` = IDENTICAL).
- [ ] No tatweel, Farsi ya/kaf, or invisible controls unless the source has them.
- [ ] Search field normalised separately.
- [ ] `lang="ar" dir="rtl"`, vocalisation-capable font, generous line-height.
- [ ] Rendered screenshot checked at 200 % zoom.
- [ ] Machine-vocalised or OCR text labelled until reviewed.
