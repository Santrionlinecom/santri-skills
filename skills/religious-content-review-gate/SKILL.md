---
name: religious-content-review-gate
description: Use when AI-made religious content is about to be published. Draft, run checks, list uncited claims, get explicit approval from a qualified human reviewer, then publish and log.
---

# Religious content review gate

AI may draft religious content. It may never be the one who approves it. This skill turns that principle into a workflow an agent can follow and a reviewer can audit: **draft → automated checks → uncited-claims list → human approval with an explicit keyword → publish → audit log.**

## Roles

- **Agent:** drafts, runs the checks, prepares the review file, publishes only after approval.
- **Reviewer:** a qualified person (ustadz, kiai, teacher, or an editor appointed by them) who approves or rejects. The project decides who that is and writes it in the review file.
- **Owner:** decides which content types require the gate. Default: everything that quotes Qur'an, hadith, a scholar, or states a ruling.

## Workflow

### 1. Draft
Write the content. Mark every religious claim inline while drafting, e.g. `[[QS 49:6]]`, `[[HR Bukhari 1]]`, `[[kitab: Riyadh ash-Shalihin, bab ...]]`.

### 2. Automated checks
Run the relevant skills and record the result of each:

| Check | Skill | Pass condition |
|---|---|---|
| Hadith | `hadith-takhrij` | Every hadith has collection + verified number + grading with grader, or is removed |
| Qur'an | `quran-ayah-verification` | `verify_arabic.py` = IDENTICAL for every Arabic ayah; surah:ayah cited; translation attributed |
| Arabic rendering | `arabic-text-qa` | Rendered screenshot checked |
| Book citations | `kitab-citation` | Every page reference opened and speaker attributed |
| Framing | `aswaja-content-vetting` | No takfir/provocation; khilafiyah fair; teacher referral present |
| Visuals | `islamic-visual-safety` | No forbidden depictions; "Ilustrasi" labels; children protected |
| Captions | `indonesian-islamic-captions` | Platform limits, credit, 5 hashtags, no false promises |

### 3. Uncited-claims list
List every sentence that makes a religious claim without a citation. A helper script does a first pass:

```bash
python3 scripts/find_uncited.py draft.md            # human-readable
python3 scripts/find_uncited.py draft.md --json     # for pipelines
```

It flags sentences that contain religious markers (sabda, hadits, ayat, hukumnya, ulama, "the Prophet said", "it is haram", ...) but no citation pattern (QS, HR, no., a collection name, a kitab reference). It is a heuristic; the agent still reads the whole draft. For each flagged sentence: add a verified source, soften it into clearly-labelled explanation, or delete it.

### 4. Review file
Write a review file next to the draft (template in `references/review-file-template.md`): summary, check results, items removed and why, open questions, and an empty approval block. Send the reviewer a short summary and the file.

### 5. Approval with an explicit keyword
- Publishing requires the reviewer's explicit approval keyword, agreed in advance and written in the review file (e.g. `DISAHKAN` / `APPROVED`).
- "OK", "nice", a thumbs-up emoji, silence, or approval of a *different* version **is not approval**.
- Approval covers one version. Record a content hash; any edit after approval needs a new approval (typo fixes included, if they touch Arabic or a citation).
- The agent never approves its own work, never types the keyword on the reviewer's behalf, and never treats a deadline as approval.

### 6. Publish
Publish exactly the approved version. Then read it back from the live surface (page, post, app) and check the Arabic renders and citations match.

### 7. Audit log
Append one line per decision to an audit log (template in `references/review-file-template.md`). Keep rejected items too; they show the gate works.

## Enforce the gate in systems, not habits

- Store an `approved` flag (default false) and an `approved_by`, `approved_at`, `content_hash` per item. Display queries must filter on `approved = true`.
- Keep machine output (drafts, OCR, model suggestions) in a separate queue from approved content.
- Add a test proving an unapproved item exists in storage but is not returned by the public query.

## Pitfalls

- Sending the review only in chat; the approval must land in the file and the log.
- Treating the reviewer's earlier approval of a similar item as approval of this one.
- Re-asking the reviewer about class decisions they already made (e.g. transliteration convention). Record standing rulings in the review file header and apply them.
- Letting "just a caption" skip the gate when it quotes a hadith.
