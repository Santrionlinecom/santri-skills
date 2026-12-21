<h1 align="center">santri-skills</h1>

<p align="center"><b>Stop your AI from inventing hadith numbers.</b><br>
9 agent skills that make Claude Code, Codex, Cursor, OpenCode and Hermes write Islamic and Indonesian content that a teacher can actually check,<br>plus 10 general workflow skills, one for each of the WEF's top 10 skills for 2027.</p>

<p align="center">
<a href="#install">Install</a> · <a href="#the-skills">Skills</a> · <a href="#workflow-skills-wef-top-10-skills-for-2027">Workflow skills</a> · <a href="#how-it-works">How it works</a> · <a href="#principles">Principles</a> · <a href="#case-study-santrionline">Case study</a> · <a href="#bahasa-indonesia">Bahasa Indonesia</a>
</p>

<p align="center">
<img alt="Agent Skills: 19" src="https://img.shields.io/badge/agent%20skills-19-047857">
<img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude%20Code-plugin-0f172a">
<img alt="Dependencies: 0" src="https://img.shields.io/badge/dependencies-0-047857">
<img alt="Code: MIT" src="https://img.shields.io/badge/code-MIT-blue">
<img alt="Content: CC BY 4.0" src="https://img.shields.io/badge/content-CC%20BY%204.0-blue">
</p>

<p align="center"><img src="docs/demo.png" alt="Before: an AI cites 'Bukhari no. 8012' narrated by Abu Hurairah, a number that does not exist. After hadith-takhrij: Sahih al-Bukhari 1 and Sahih Muslim 1907, narrated by 'Umar ibn al-Khattab." width="900"></p>

## Try a citation check / Coba periksa rujukan

Open [Tuhfatul Muhtaj in the SantriOnline library](https://app.santrionline.com/kitab/syamilah-3226) and use [kitab-citation](skills/kitab-citation/SKILL.md) with this prompt:

> Pisahkan judul kitab dari nama penulis catatan pinggir. Sebutkan hanya data yang terlihat. Jika edisi, jilid, atau halaman belum diketahui, tandai “belum terverifikasi”.

Check the result against the source. A catalogue record alone cannot verify a quotation. [Browse other books](https://app.santrionline.com/kitab).

## Install

**Any agent (skills CLI):**

```bash
npx skills add Santrionlinecom/santri-skills
```

Add `-a claude-code`, `-a codex`, `-a cursor`, `-a opencode` or `-a hermes-agent` to pick agents, `-g` to install for your user, or `--skill hadith-takhrij` for a single skill. `--list` shows what is inside without installing.

**Claude Code (plugin marketplace):**

```
/plugin marketplace add Santrionlinecom/santri-skills
/plugin install santri-skills@santri-skills
```

**Hermes Agent (portable plugin):**

```bash
hermes plugins install Santrionlinecom/santri-skills --no-enable
hermes plugins enable santri-skills
```

The repository root carries an Agent Plugins v1 `plugin.json`, so Hermes loads every skill as
`santri-skills:<skill>` (for example `santri-skills:hadith-takhrij`). There is no plugin code, no MCP
server and no credential: only `SKILL.md` files, references and two stdlib scripts the agent can run
on request. The only script that goes online is `verify_arabic.py --ayah`, which fetches that ayah
from `api.quran.com` to compare it.

**Manual:** copy the folders you want from `skills/` into `~/.claude/skills/` (Claude Code), `~/.agents/skills/` (agents that read the shared directory), or your agent's skills directory (Hermes, OpenCode, Cursor and others that read `SKILL.md`).

```bash
git clone https://github.com/Santrionlinecom/santri-skills
cp -r santri-skills/skills/* ~/.claude/skills/
```

## Before / after

Illustrative example. The model output on the left is the kind of answer language models commonly produce; the right side is what the `hadith-takhrij` skill requires.

| Without santri-skills | With `hadith-takhrij` |
|---|---|
| "The Prophet ﷺ said: *Deeds are only by intentions.* (Narrated by Abu Hurairah, **Bukhari no. 8012**, sahih)" | "The Prophet ﷺ said: *Deeds are only by intentions.* (**Sahih al-Bukhari 1; Sahih Muslim 1907**, narrated by **'Umar ibn al-Khattab**)" |
| ✗ No. 8012 does not exist: the common numbering of Sahih al-Bukhari ends at 7563 | ✓ Each number opened on its entry (sunnah.com) |
| ✗ Wrong narrator | ✓ Narrator matches the entry |
| ✗ Published straight away | ✓ Takhrij table + human approval before publishing |

## The skills

| Skill | Use it when | What it makes the agent do |
|---|---|---|
| [`hadith-takhrij`](skills/hadith-takhrij/SKILL.md) | A hadith appears anywhere | Verify collection, number, numbering edition and grading with the grader's name; label weak narrations; drop what cannot be traced |
| [`quran-ayah-verification`](skills/quran-ayah-verification/SKILL.md) | Quoting or displaying an ayah | Fetch the Arabic from a trusted source, diff it per codepoint with `verify_arabic.py`, cite surah:ayah, attribute translations |
| [`arabic-text-qa`](skills/arabic-text-qa/SKILL.md) | Storing, searching or rendering Arabic | Keep display text exact, normalise only for search, fix RTL/font/shaping in HTML, SVG and video, handle OCR noise |
| [`aswaja-content-vetting`](skills/aswaja-content-vetting/SKILL.md) | Writing for Indonesian / Aswaja audiences | Asy'ari-Maturidi creed, four madhhab with Syafi'i first, fair khilafiyah, no takfir, calm handling of sensitive topics, "ask your teacher" |
| [`kitab-citation`](skills/kitab-citation/SKILL.md) | Citing classical books | Author, title, edition, volume/page; separate matn, sharh, hasyiyah and editor notes; verify AI-supplied page numbers |
| [`islamic-visual-safety`](skills/islamic-visual-safety/SKILL.md) | Images, thumbnails, video | No depiction of prophets, angels, Companions or named scholars in any form; correct mosques; no AI-drawn Arabic; protect children |
| [`islamic-claim-assessment`](skills/islamic-claim-assessment/SKILL.md) | "Is this viral post true?" | Split into claims, trace sources, compare with primary texts, verdict per claim, respectful reply template |
| [`indonesian-islamic-captions`](skills/indonesian-islamic-captions/SKILL.md) | Social captions in Bahasa Indonesia | Warm hook, verified facts, one comment invitation, credit, 5 hashtags, per-platform limits, no clickbait or income/medical promises |
| [`religious-content-review-gate`](skills/religious-content-review-gate/SKILL.md) | Before anything religious is published | Draft → checks → uncited-claims list (`find_uncited.py`) → explicit approval keyword from a human reviewer → publish → audit log |

## Workflow skills (WEF top 10 skills for 2027)

The World Economic Forum's *Future of Jobs Report 2023* lists the skills businesses rank as rising most in importance by 2027. Each skill below turns one of them into a procedure an AI agent can follow, rewritten from workflows SantriOnline runs every day. Every skill ships a stdlib Python script with `--self-test`; none of them contains religious content.

| WEF skill | Skill | Use it when | What it makes the agent do |
|---|---|---|---|
| Analytical thinking | [`evidence-based-tool-evaluation`](skills/evidence-based-tool-evaluation/SKILL.md) | Deciding whether a tool, API or AI model fits | Label every claim Observed/Documented/User-reported/Inferred/Unknown, score only on evidence, convert prices to cost per unit of work (`eval_scorecard.py`) |
| Creative thinking | [`growth-hook-teardown`](skills/growth-hook-teardown/SKILL.md) | Adapting a viral post or funnel | Read the real evidence, name the mechanism, count extra hops, design one small experiment (`keyword_variants.py`) |
| AI and big data | [`multi-llm-quality-gate`](skills/multi-llm-quality-gate/SKILL.md) | AI-written content must pass a bar | Two independent validators, rewrite, recheck; scores decide, labels never; technical errors hold (`gate.py`) |
| Leadership and social influence | [`verifiable-task-briefs`](skills/verifiable-task-briefs/SKILL.md) | Delegating to an agent or a teammate | Numeric scope, source manifest, facts vs assumptions, testable criteria, explicit not-included list (`brief_lint.py`) |
| Resilience, flexibility and agility | [`agent-timeout-recovery`](skills/agent-timeout-recovery/SKILL.md) | A delegated agent timed out or died | Inventory partial work, verify claims, resume only the remaining steps (`salvage_inventory.py`) |
| Curiosity and lifelong learning | [`daily-learning-streaks`](skills/daily-learning-streaks/SKILL.md) | Building daily lessons and streaks | Fair unlock contract, local-date conversion, submit-time checks, behavior tests (`streak.py`) |
| Technological literacy | [`dirty-repo-git-safety`](skills/dirty-repo-git-safety/SKILL.md) | An agent runs git in a repo with unsaved work | Baseline, read the dirty tree, stage named paths only, safe replacements for reset/clean/stash (`dirty_tree_report.py`) |
| Design and user experience | [`annotated-app-screenshots`](skills/annotated-app-screenshots/SKILL.md) | Writing app guides with phone screenshots | Features from code, fake data, numbered badges that never cover text, visual QA (`badge_placer.py`) |
| Motivation and self-awareness | [`honest-weekly-review`](skills/honest-weekly-review/SKILL.md) | Weekly review of several projects | Money > buyer questions > usage > likes; keep, fix, pause or stop; hours vs signal (`weekly_review.py`) |
| Empathy and active listening | [`empathetic-support-replies`](skills/empathetic-support-replies/SKILL.md) | A customer complaint arrives | Mirror the problem, triage P1-P4, known vs checking, never 'fixed' without proof (`triage.py`) |

Install only these, for example: `npx skills add Santrionlinecom/santri-skills --skill verifiable-task-briefs`.

## How it works

Each skill is a folder with a `SKILL.md` (YAML `name` + `description`, then instructions), optional `references/` and optional stdlib-only `scripts/`. Agents read the short description all the time and load the full skill only when the task matches, so the pack costs almost nothing until you write about a hadith, an ayah or a kitab.

A typical flow for one article:

1. You ask for content. The agent drafts it and tags every religious claim.
2. `hadith-takhrij`, `quran-ayah-verification` and `kitab-citation` verify each reference or remove it.
3. `arabic-text-qa` and `islamic-visual-safety` check what readers will see.
4. `aswaja-content-vetting` checks framing and tone; `indonesian-islamic-captions` writes the per-platform captions.
5. `religious-content-review-gate` produces a review file and waits for a human reviewer's explicit approval.

Scripts:

```bash
python3 skills/quran-ayah-verification/scripts/verify_arabic.py --ayah 112:1 "<Arabic you plan to publish>"
python3 skills/religious-content-review-gate/scripts/find_uncited.py draft.md
```

## Principles

- **Not a fatwa engine.** The skills make an agent report what sources say and show its work. Rulings belong to qualified scholars; every guidance text ends with "consult your teacher".
- **Human scholars decide.** Nothing religious is published without an explicit approval from a qualified reviewer.
- **If in doubt, drop it.** A missing hadith costs nothing; a fabricated one cannot be fully retracted.
- **Show the source.** Collection + number + edition, surah:ayah, author + title + page.
- **Adab over virality.** No takfir, no sectarian provocation, no clickbait that misrepresents.

## Case study: SantriOnline

santri-skills is maintained by [SantriOnline](https://santrionline.com), a one-person Islamic
education business in Batu, Indonesia. Its web app, [app.santrionline.com](https://app.santrionline.com),
has a library of vowelled kitab, a Qur'an reader, *Cari Isi Kitab* (questions answered from quotes of
the kitab, with their references) and Arabic tools such as automatic harakat and i'rab. Much of the
site's content is drafted with AI agents, including a Hermes profile, so the mistakes this pack
targets come up there every day.

What the live site does that these skills ask of an agent:

| On app.santrionline.com | Skill |
|---|---|
| Every dalil is shown with the kitab name and its number or page | `kitab-citation`, `hadith-takhrij` |
| Religious material is published only after the site's manager reviews it | `religious-content-review-gate` |
| The harakat tool rejects AI output that changes any letter of the input | `arabic-text-qa`, `quran-ayah-verification` |
| Answers quote the kitab and tell readers to settle rulings with a teacher | `aswaja-content-vetting`, "not a fatwa engine" |

The SantriOnline Hermes profile runs its own, more specific versions of these checks, tied to the
site's private database. This pack is the general part, with nothing private in it. It does not make
the site error-free: corrections with sources are welcome (see [Contributing](#contributing)).

## Limits

- The skills reduce errors; they do not guarantee correctness. Models can still misread a source.
- Gradings, editions and platform limits change. Check the live source.
- The Aswaja framing reflects mainstream Indonesian pesantren tradition. Other communities can fork and adapt the framing skill.

## Contributing

Corrections with sources are the most valuable contribution. See [CONTRIBUTING.md](CONTRIBUTING.md): how to add a skill, required checks (`python3 scripts/validate.py`), and the rule that no religious claim enters without a reference. Please read the [Code of Conduct](CODE_OF_CONDUCT.md).

## Licence

- **Code** (scripts, CI, configuration): [MIT](LICENSE).
- **Skill text** (SKILL.md files, references, README, docs): [CC BY 4.0](LICENSE-CONTENT). Use, adapt and sell it; credit "santri-skills by SantriOnline" with a link.
- **Third-party material** quoted or fetched by the skills (Qur'an text, translations, hadith collections, classical books) stays under its own terms. `quran-ayah-verification` explains the Tanzil and translation terms.

## Credits

Built by **SantriOnline** — https://santrionline.com

Need help building trustworthy Islamic AI? https://masyogik.santrionline.com

---

<a id="bahasa-indonesia"></a>

## Bahasa Indonesia

**Hentikan AI Anda mengarang nomor hadits.** santri-skills berisi 9 *agent skill* yang membuat Claude Code, Codex, Cursor, OpenCode dan Hermes menulis konten Islam dan konten berbahasa Indonesia yang bisa diperiksa oleh guru, ditambah 10 skill alur kerja umum (satu untuk tiap keterampilan teratas 2027 versi WEF, lihat [Workflow skills](#workflow-skills-wef-top-10-skills-for-2027)).

### Pasang

```bash
npx skills add Santrionlinecom/santri-skills
```

Claude Code:

```
/plugin marketplace add Santrionlinecom/santri-skills
/plugin install santri-skills@santri-skills
```

Manual: salin folder dari `skills/` ke `~/.claude/skills/`, `~/.agents/skills/`, atau folder skills milik agent Anda.

### Sebelum / sesudah (contoh ilustrasi)

- **Sebelum:** "Amal tergantung niatnya (HR. Bukhari no. 8012, dari Abu Hurairah, sahih)". Nomor 8012 tidak ada (penomoran umum Shahih al-Bukhari berakhir di 7563) dan perawinya keliru.
- **Sesudah `hadith-takhrij`:** "Sesungguhnya amal itu tergantung niatnya (HR. al-Bukhari no. 1 dan Muslim no. 1907, dari 'Umar bin al-Khaththab)". Nomor dibuka dan dicek langsung pada entrinya, lalu dikirim ke peninjau manusia.

### Daftar skill

| Skill | Fungsi singkat |
|---|---|
| `hadith-takhrij` | Cek kitab, nomor, edisi penomoran dan derajat hadits beserta nama penilainya. Hadits lemah diberi label, yang tidak jelas sumbernya dibuang. |
| `quran-ayah-verification` | Ambil teks ayat dari sumber tepercaya, bandingkan per *codepoint* dengan `verify_arabic.py`, tulis QS. Surah [no]: ayat, sebutkan penerjemah. |
| `arabic-text-qa` | Harakat, tatweel, varian alif/ya/ta marbuthah, RTL dan font di HTML/SVG/video, derau OCR kitab, normalisasi untuk pencarian saja. |
| `aswaja-content-vetting` | Bingkai Ahlussunnah wal Jama'ah: akidah Asy'ari-Maturidi, empat mazhab dengan Syafi'i didahulukan, khilafiyah yang adil, tanpa takfir, selalu "tanyakan kepada guru". |
| `kitab-citation` | Kutip kitab dengan pengarang, judul, cetakan, juz/halaman; bedakan matan, syarah, hasyiyah dan catatan muhaqqiq. |
| `islamic-visual-safety` | Tidak menggambarkan nabi, malaikat, sahabat atau ulama bernama dalam bentuk apa pun; label "Ilustrasi"; masjid dan kaligrafi benar; lindungi anak. |
| `islamic-claim-assessment` | Menilai postingan/video viral: pecah klaim, telusuri sumber, bandingkan dengan dalil, beri kategori putusan dan template balasan yang santun. |
| `indonesian-islamic-captions` | Caption TikTok/IG/FB/Threads/YouTube/LinkedIn: hook hangat, fakta terverifikasi, satu ajakan komentar, kredit, 5 hashtag, batas per platform. |
| `religious-content-review-gate` | Alur draf → cek otomatis → daftar kalimat tanpa sumber → pengesahan ustadz dengan kata kunci eksplisit → terbit → log audit. |

### Prinsip

- **Bukan mesin fatwa.** Skill ini membuat AI melaporkan isi sumber dan menunjukkan rujukannya. Hukum diputuskan oleh ulama yang berkompeten.
- **Manusia yang mengesahkan.** Tidak ada konten agama yang terbit tanpa pengesahan eksplisit dari peninjau yang berkompeten.
- **Jika ragu, tinggalkan.**
- **Tunjukkan sumber**, jaga adab, hindari provokasi dan judul yang menyesatkan.

### Kontribusi dan lisensi

Koreksi yang disertai sumber sangat kami harapkan; lihat [CONTRIBUTING.md](CONTRIBUTING.md). Kode berlisensi MIT, teks skill berlisensi CC BY 4.0 (wajib mencantumkan "santri-skills oleh SantriOnline" beserta tautan). Teks Al-Qur'an, terjemahan dan kitab yang dikutip tetap mengikuti lisensinya masing-masing.

Dibuat oleh **SantriOnline** — https://santrionline.com · Butuh bantuan membangun AI Islami yang tepercaya? https://masyogik.santrionline.com
