---
name: quran-ayah-verification
description: Use when quoting, translating or displaying any Qur'an ayah. Fetch the text from a trusted source, diff it per codepoint, cite surah:ayah, and attribute translations.
---

# Qur'an ayah verification

Never type an ayah from memory, and never let a model "fix" one. Qur'anic Arabic is fixed text: one wrong letter is a misquotation of the Qur'an, and one wrong haraka changes the reading. Fetch, compare, cite.

## Hard rules

1. **Fetch the Arabic from a trusted source**, copy it programmatically, and keep it byte-for-byte.
2. **Diff every codepoint** between what you will publish and the source with `scripts/verify_arabic.py`. "Looks the same" is not a check: mark order, alef forms and invisible characters differ while looking identical.
3. **Cite `QS. Surah Name: ayah`** with the surah number (`QS. Al-Hujurat [49]: 6`). Use the standard Kufan count (6,236 ayat), which is what Tanzil, quran.com and Indonesian mushaf use.
4. **Attribute every translation** to its translator/publisher. Do not present a translation as the Qur'an itself; call it "terjemah" / "translation of the meaning".
5. **Check the licence of the text and the translation** before redistributing them in a dataset or app (see `references/sources-and-licences.md`).
6. **Context before quoting.** Read the ayat before and after. Do not use a fragment whose meaning completes in the next ayah, or an ayah whose context contradicts the use you are making of it.

## Procedure

1. **Identify the ayah** by its Arabic wording, not by a remembered translation. Near-identical phrases occur in several surahs.
2. **Fetch the reference text**, for example from the quran.com API:
   ```bash
   curl -s "https://api.quran.com/api/v4/quran/verses/uthmani?verse_key=49:6"
   # scripts: uthmani | imlaei | indopak
   ```
   or from the Tanzil text files (choose the script: Uthmani, Simple, etc.).
3. **Pick one script and stay with it.** Uthmani (rasm 'uthmani, with alef wasla ٱ and small marks) and Imla'i/simple script spell some words differently. Comparing across scripts produces false alarms; the tool labels those as "script/orthography variant".
4. **Verify** what you will publish:
   ```bash
   python3 scripts/verify_arabic.py --ayah 49:6 "<the Arabic you plan to publish>"
   python3 scripts/verify_arabic.py --ref-file ref.txt --cand-file draft.txt --json
   ```
   Verdicts: `IDENTICAL` (ship), `COSMETIC ONLY` (mark order / tatweel / spaces: replace with the reference bytes), `HARAKAT DIFFER` (fix), `LETTERS DIFFER` (wrong text: replace from source).
5. **Render-check.** After the text is in HTML, an image or a video, look at the rendered output (see `arabic-text-qa`). Correct bytes can still render broken.
6. **Translation.** Take it from the named edition, unchanged, with attribution. If you shorten or explain it, mark that as your explanation, outside the quotation marks.

## Partial ayah

- Quote a partial ayah only when the fragment is self-contained in meaning.
- Mark the omission with an ellipsis (…) in both the Arabic and the translation, and cite it as part of the ayah (`QS. Al-Baqarah [2]: 286, sebagian`).
- Never cut an ayah so that it says the opposite of its whole (classic example: quoting "do not approach prayer" without "while you are intoxicated", QS. An-Nisa' [4]: 43).
- When the comfort or answer is in the next ayah, quote the range (`QS. Al-Insyirah [94]: 5–6`).

## Tafsir and explanation

- Separate four layers: literal wording, a named tafsir's explanation, reported occasion of revelation (asbab an-nuzul), and present-day application. One does not prove another.
- Attribute explanations to the tafsir that gives them (at-Tabari, Ibn Kathir, al-Qurtubi, al-Jalalayn, etc.) with volume/page or surah:ayah location (see `kitab-citation`).
- Asbab an-nuzul reports are narrations: they need the same care as hadith (see `hadith-takhrij`).

## Transliteration

A transliteration is not the Qur'an and should not be presented as a substitute for reading the Arabic. If you add one, decide once whether it follows pronunciation (tajwid: idgham, hamzat al-wasl) or spelling, apply that everywhere, and have a qualified reader approve it. Never approve a transliteration you composed yourself.

## Pitfalls

- Copying from a Qur'an app screenshot via OCR: harakat drift. Always re-fetch from the source.
- Search-and-replace "cleanups" that turn ٱ into ا or remove small marks in Uthmani text: that changes scripture. Normalise only a separate search index (see `arabic-text-qa`).
- Mixing ayah numbering from another count: always use the surah:ayah key of the source you fetched.
- Keyword-picked ayat: an ayah that contains the word "healing" or "patience" may be about something else entirely. Judge by context and audience.

## References

- `references/sources-and-licences.md`: open Qur'an text sources, their terms, and the Indonesian translation caution.
- `scripts/verify_arabic.py`: codepoint diff (stdlib only). `--self-test` runs offline.
