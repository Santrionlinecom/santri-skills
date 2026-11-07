---
name: kitab-citation
description: Use when citing classical Islamic books (kitab kuning, tafsir, sharh). Give author, title, edition, volume/page, and separate matn, sharh, hasyiyah and editor notes.
---

# Citing classical books (kitab)

A citation must let a reader open the same book and find the same sentence. "As mentioned in Ihya'" is not a citation. AI assistants, including those built into digital libraries, routinely produce page numbers that point to the wrong page, the wrong edition, or a sentence spoken by someone else. Treat every page reference you did not open yourself as a claim to verify.

## The full citation

```
Author (death year AH), Title, ed./tahqiq: Editor, Publisher, City, Year, vol. X, p. Y.
```

Bahasa Indonesia, short form used in articles:

```
An-Nawawi (w. 676 H), al-Majmu' Syarh al-Muhadzdzab, Dar al-Fikr, juz 5, hlm. Y.
```

Minimum when space is tight: **author + title + juz/page or chapter (bab/fasl)**, with the edition named in a source list or footnote. If you have only a chapter, cite the chapter: `kitab ash-Shalah, bab ...`. A chapter reference survives across editions; a page number does not.

## Whose words are these?

Classical books are layered. Attribute each sentence to the layer it belongs to.

| Layer | What it is | How to cite |
|---|---|---|
| **Matn** | The base text | Author of the matn |
| **Sharh** | Commentary that quotes and explains the matn | Commentator, "in his commentary on X" |
| **Hasyiyah** | Gloss on the sharh (often printed in the margin or under it) | Glossator, "Hasyiyah of Y on Z" |
| **Taqrirat / ta'liqat** | Further notes | The note's author |
| **Tahqiq notes** | Modern editor's (muhaqqiq) footnotes and introduction | The editor by name, never the classical author |

Rules:
- In printed sharh-with-hasyiyah, lines that begin `قوله` quote the base text. Lines the glossator quotes from other books ("qala fi al-Mughni ...") are cited as "Mughni, quoted in Hasyiyah X".
- A muhaqqiq's footnote that grades a hadith, criticises a position, or adds a creed comment is the editor's view. Name the editor.
- The editor's introduction is modern writing. Do not cite it as the classical author.

## Tarjih vocabulary: whose opinion is it?

In Syafi'i works especially, the wording signals whose preference you are reading:
- *al-mu'tamad*, *al-ashahh*, *al-azhar*, *al-madzhab*: the position relied upon in the school (with nuances between the terms).
- *al-mukhtar*, *ash-shawab*, *qultu* (in an-Nawawi's *Minhaj*): often the author's own preference, which may differ from the school's relied-upon position.
- So write "pendapat yang dipilih Imam an-Nawawi" for *al-mukhtar*, not "pendapat mazhab Syafi'i".

## Procedure

1. Open the book (printed copy, scan, or a digital library with the same edition) at the cited place.
2. Confirm three things: the statement is there; the speaker is who you say (matn/sharh/hasyiyah/editor); the preference is attributed correctly.
3. Copy the Arabic you quote programmatically from a digital text, or from the scan by careful typing, then run `verify_arabic.py` (from `quran-ayah-verification`) against the digital source. Say if harakat were added by you.
4. Record edition details once in a source list; cite short forms in the text.
5. Link to the passage when a stable public link exists (a page of a digital library, a scan viewer with page number). Give the page shown in the print, not the PDF page index.
6. Never cite a book older than the opinion attributed to it (an author cannot quote someone who died after him). Check death years when you combine sources.

## Quoting length and rights

- Quote briefly: a sentence or a short passage, enough to support the point.
- Classical texts are public domain, but modern **editions** (tahqiq, footnotes, typesetting, translations) may be protected. Quote the classical text; do not republish an editor's apparatus or a modern translation in bulk without permission.

## Pitfalls

- Page numbers from an AI answer, a forwarded message, or another article: verify every one.
- Different editions of the same title (e.g. Dar al-Fikr vs Dar al-Kutub al-'Ilmiyyah) have different pagination.
- PDF page index ≠ printed page number.
- Popular quotes "from Imam Syafi'i" or "from al-Ghazali" are often misattributed. Mark unsourced ones "dinisbatkan kepada" (attributed to) or drop them.

## Template for a source list

```markdown
## Sumber
1. An-Nawawi (w. 676 H). *Riyadh ash-Shalihin*. Ed. ..., Penerbit, Kota, Tahun. Bab ..., hlm. ...
2. Ibn Hajar al-'Asqalani (w. 852 H). *Fath al-Bari*. Penerbit, Tahun, juz ..., hlm. ...
```
