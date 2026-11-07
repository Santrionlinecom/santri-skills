---
name: hadith-takhrij
description: Use when writing, checking or publishing any hadith. Verify collection, number, numbering edition and grading (with grader) before citing; never invent a number.
---

# Hadith takhrij for AI-written content

A hadith citation is a factual claim with four parts: **wording (matn), collection, number, grading**. Language models reassemble these from memory and get them wrong in fluent, confident ways: right hadith with the neighbouring number, right number in the wrong edition, a famous narrator attached to a different report, a weak report labelled "sahih". The Prophet ﷺ warned: "Whoever tells a lie against me intentionally, let him take his seat in the Fire" (Sahih al-Bukhari no. 108, from Anas). Treat every unverified citation as unpublishable.

This skill does not grade hadith. It makes the agent **report** what qualified scholars have already said, with a traceable source, and drop what it cannot trace.

## Hard rules

1. **Never write a hadith number from memory.** Look it up on the numbered entry itself. If you cannot open the entry, write the collection name only and mark it `(number to be checked)`, or drop the hadith.
2. **A number is meaningless without its numbering scheme.** Name the edition when it is not the common one (see `references/numbering-editions.md`).
3. **A grading always has an owner.** Write "graded sahih by at-Tirmidhi" or "Ibn Hajar: hasan", never a bare "sahih" for anything outside al-Bukhari and Muslim.
4. **Search the Arabic matn, not a transliteration or a translation.** Translations paraphrase; transliterations vary. The Arabic wording finds the collection page.
5. **Narrator, number and wording are one package.** After you find the entry, check that the companion, the wording and any described action on that entry match what you are about to publish.
6. **If in doubt, drop it.** A missing hadith costs nothing. A fabricated one, published under the Prophet's ﷺ name, cannot be fully retracted.

## Procedure

1. **Extract every hadith-like claim** in the draft: anything introduced by "the Prophet ﷺ said", "HR. ...", "in a hadith", "narrated by", or any saying presented as prophetic.
2. **Find it.** In this order:
   - sunnah.com: per-hadith pages show the collection reference, the in-book reference, and (for the Sunan) grading notes.
   - dorar.net (الموسوعة الحديثية): search the Arabic wording; each result lists the grader (المحدث), the book of the grading, and the verdict (خلاصة حكم المحدث).
   - Classical takhrij works for wording that is popular but hard to find: al-'Iraqi's takhrij of the Ihya', as-Sakhawi's *al-Maqasid al-Hasanah*, al-'Ajluni's *Kashf al-Khafa'* (both address popular sayings), az-Zayla'i's *Nasb ar-Rayah*, Ibn Hajar's *at-Talkhis al-Habir*.
   - A printed edition or a digital library with page images, when you need the edition-specific number.
3. **Record the result** in the takhrij table below, one row per hadith.
4. **Decide** using the verdict table.
5. **Rewrite the sentence** so the citation matches exactly what you found, including partial gradings.
6. **List open checks** for the human reviewer (see `religious-content-review-gate`).

### Takhrij table (put it in the review file, not in the published text)

| # | Wording used in draft | Collection + number | Numbering edition | Narrator (companion) | Grading + grader + book | Verified on (URL/edition, date) | Decision |
|---|---|---|---|---|---|---|---|

### Verdict table

| Finding | Action |
|---|---|
| In al-Bukhari or Muslim, number verified | Cite `HR. al-Bukhari no. N` / `HR. Muslim no. N`. |
| In the Sunan/Musnad, grading found with a named grader | Cite collection + number + "dinilai hasan/sahih oleh X". |
| Graders disagree | Say so briefly: "dinilai hasan oleh X, dha'if oleh Y". Do not pick the convenient one silently. |
| Partial grading, e.g. "sahih except the phrase ..." | Keep the sound part. Remove the excluded phrase (often a repetition count or an added sentence) and note why. |
| Weak (dha'if), not severely | Allowed only for encouragement (targhib/tarhib) and virtues, never for creed or rulings. Label it. See below. |
| Severely weak, "no basis" (لا أصل له), or fabricated (موضوع) | Do not publish as hadith. Mention it only to warn against it, and say plainly that it is not a hadith. |
| A real saying of a companion, scholar or poet, misattributed to the Prophet ﷺ | Re-attribute to the real speaker, or drop. Never "upgrade" it. |
| Not found anywhere | Drop it. Do not guess a collection. |

## Weak hadith for encouragement (fadha'il)

Many scholars, among them an-Nawawi in the introduction to *al-Adzkar*, permit citing a weak (not fabricated, not severely weak) hadith for virtues and encouragement. The conditions commonly reported from Ibn Hajar (via his student as-Sakhawi) are: the weakness is not severe; the content falls under a principle already established by sound evidence; and the one acting on it does not believe it is firmly established. In practice:

- Never build a ruling (wajib/haram), a creed point, or a specific reward number on it.
- Phrase it honestly: "Dalam sebuah riwayat (sanadnya dha'if) disebutkan ...", or in English "A narration with a weak chain mentions ...".
- Prefer a sahih hadith on the same theme whenever one exists.

## Wording rules for the published text

- Bahasa Indonesia: `HR. al-Bukhari no. 1 dan Muslim no. 1907`. English: `Sahih al-Bukhari 1; Sahih Muslim 1907`.
- Use "diriwayatkan" only for what the collection actually carries. If only one collection has the exact wording, credit that one, and describe the other as "riwayat yang semakna".
- Translate the meaning; do not paraphrase into a stronger promise than the text gives. "Hoped for" (يُرجى) is not "guaranteed".
- Keep the Arabic only if you copied it from the entry. Never retype or "correct" hadith Arabic by memory. Run `verify_arabic.py` (from the `quran-ayah-verification` skill) on any Arabic you keep.

## Worked example (illustrative)

Draft (typical model output): *"The Prophet ﷺ said: deeds are only by intentions (narrated by Abu Hurairah, HR. Bukhari no. 8012, sahih)."*
Check: the common numbering of Sahih al-Bukhari ends at 7563, so no. 8012 cannot exist. sunnah.com shows the hadith of intention as Sahih al-Bukhari 1, narrated by 'Umar ibn al-Khattab (not Abu Hurairah), and as Sahih Muslim 1907.
Fixed: *"Rasulullah ﷺ bersabda: 'Sesungguhnya amal itu tergantung niatnya.' (HR. al-Bukhari no. 1 dan Muslim no. 1907, dari 'Umar bin al-Khaththab)."*

Note: al-Bukhari repeats some hadith in several chapters, so one hadith can have several correct numbers (the hadith of intention also appears as no. 54). A different number is not automatically wrong; open it and see. Cite the entry you actually opened.

## Pitfalls

- A number copied from another website or another AI answer is still unverified. Open the entry.
- An image, poster or bulletin next to a quote is usually not its source.
- "Hisn al-Muslim says..." is a secondary compilation; trace the number to the primary collection.
- Popular sayings ("seek knowledge even unto China", "love of the homeland is part of faith") need the popular-sayings books above before you write anything.
- API datasets without takhrij or grading are text, not sources.

## References

- `references/numbering-editions.md`: why the same hadith has different numbers, and how to write the edition.
- `references/grading-vocabulary.md`: grading terms in Arabic, Indonesian and English, and how to phrase each.
