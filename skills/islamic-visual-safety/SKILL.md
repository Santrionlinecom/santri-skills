---
name: islamic-visual-safety
description: Use when creating or prompting images, thumbnails or video for Islamic content. No depiction of prophets, companions or named scholars; correct mosques and calligraphy; protect children.
---

# Islamic visual safety

Visuals travel further than text and cannot be footnoted. A single wrong image (a drawn prophet, a mirrored calligraphy, a church dome labelled "masjid") discredits the whole piece and offends the audience it was made for. Apply these rules to AI image prompts, stock picks, thumbnails, slides and video.

## Never depict

- **Allah**, in any form, symbol presented as Him, or light presented as His form.
- **Prophets and messengers** (including the Prophet Muhammad ﷺ, Ibrahim, Musa, 'Isa and all others), **in any form**: realistic, cartoon, silhouette, back view, face covered by light or veil, glowing figure, shadow, hands only, or "a man in white robes" captioned as a prophet.
- **Angels** as figures (winged people, glowing beings presented as Jibril, etc.).
- **The family of the Prophet ﷺ and the Companions** (e.g. the four caliphs, the Mothers of the Believers), in any form.
- **Named classical scholars and saints** (the four imams, al-Ghazali, the Walisongo, etc.) as invented portraits. A real, verifiable photograph of a modern scholar may be used only with the right to use it.

What to show instead: scenery (desert, sky, night, a road), objects (a book, a lamp, a prayer mat, a well, dates), architecture, calligraphy of a name *as text*, a map, or generic people with no claim to be anyone.

## Generic people

- Generic characters (a student, a family, a teacher) are allowed when they are clearly ordinary people, not historical figures.
- Caption scenes that dramatise history as **"Ilustrasi"** and never name a generic figure as a prophet, companion or scholar.
- Dress modestly and appropriately for the context: covered aurat, no tight or transparent clothing, no mixed-gender intimacy.
- Do not use a recognisable real person (a public figure, a stranger in a stock photo) in a way that implies endorsement or a statement they did not make.

## Mosques, Ka'bah and places

- A mosque should look like a mosque: no crosses, bells, church naves, or temple roofs. AI generators often blend these; inspect domes and finials.
- The Ka'bah: black kiswah with the gold band, correct proportions, Hajar Aswad corner; no invented doors or text. Prefer real licensed photographs to AI renders.
- Masjid an-Nabawi and the green dome: do not alter, and do not add figures near the grave area.
- Indonesian mosques have their own heritage (joglo/tajug tiered roofs, e.g. older Javanese mosques). Do not "Arabise" a named Indonesian mosque.
- Do not label a picture as a specific named place unless it is that place.

## Arabic and calligraphy in images

- Image generators cannot write Arabic. Generated "calligraphy" is usually meaningless or mirrored. **Never** let a model render Qur'anic text or Allah's names inside an image.
- Put Arabic in as real text: an HTML/SVG overlay in a shaping-capable renderer, or a licensed calligraphy file. Check direction, joining and harakat on the final render (see `arabic-text-qa`).
- Never place Qur'anic text or the names of Allah and the Prophet ﷺ where the design implies disrespect (on the floor, on shoes, under feet, on items meant for the bathroom, as a background behind jokes).

## AI image prompt rules

Add to every prompt for religious content:

```
No human figures representing prophets, angels, companions or named historical religious figures.
No faces glowing with light, no silhouettes of holy figures. No text, no letters, no calligraphy.
No crosses, bells, church or temple elements. Modest clothing. Respectful tone.
```

Then **inspect the output**: zoom into faces, hands, domes, finials and any letter-like marks. Regenerate rather than retouch when a forbidden element appears. Tell the reader when an image is AI-generated if your platform or audience expects it.

## Children and privacy

- Do not post identifiable children (face plus name, school, location) without explicit consent from a parent or guardian; blur faces when consent is unclear.
- Do not use children's images in fundraising appeals that exploit pity.
- Remove name tags, school badges, house numbers and location metadata (EXIF GPS) from photos.
- Do not show minors in contexts that could embarrass them later (crying, being punished, unwell).

## Footage owned by others

- Credit the owner on screen or in the caption ("Sumber video: ..."); get permission before re-uploading whole clips.
- Do not crop out watermarks.

## Checklist

- [ ] No depiction of Allah, prophets, angels, the Prophet's family, Companions or named scholars, in any form.
- [ ] Dramatised scenes captioned "Ilustrasi", generic characters only.
- [ ] Mosque/Ka'bah visuals correct; no mixed religious symbols.
- [ ] No AI-rendered Arabic; overlaid Arabic verified on the final render.
- [ ] Sacred text never placed disrespectfully.
- [ ] Children unidentifiable or consented; metadata stripped.
- [ ] Third-party footage credited and permitted.
