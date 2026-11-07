# Review file and audit log templates

## Review file (`<slug>-REVIEW.md`)

```markdown
# Review: <title>

- Content id / slug: <slug>
- Version hash (sha256 of the draft file): <hash>
- Drafted by: <agent/model + date>
- Reviewer: <name and role, set by the project>
- Approval keyword: DISAHKAN
- Standing rulings applied: <e.g. transliteration follows pronunciation; doa without sanad labelled "doa ma'tsur, tanpa sanad tertentu">

## Summary
<3 lines: what this is, where it will be published, audience>

## Automated checks
| Check | Result | Notes |
|---|---|---|
| Hadith (hadith-takhrij) | pass / fail | <n verified, n removed> |
| Qur'an (quran-ayah-verification) | pass / fail | <verify_arabic verdicts> |
| Arabic rendering (arabic-text-qa) | pass / fail | <screenshot path> |
| Kitab citations (kitab-citation) | pass / fail | |
| Framing (aswaja-content-vetting) | pass / fail | |
| Visuals (islamic-visual-safety) | pass / fail / n.a. | |
| Captions (indonesian-islamic-captions) | pass / fail / n.a. | |

## Takhrij table
| # | Text | Source | Edition | Grading + grader | Verified at | Decision |
|---|---|---|---|---|---|---|

## Removed or changed (and why)
- <item>: <reason in one line>

## Uncited sentences remaining
- <none> / <list with proposed fix>

## Open questions for the reviewer
1. <question>

## Approval
- Decision: <empty until the reviewer writes it>
- Reviewer's words (verbatim): <quote>
- Date/time:
- Approved version hash:
```

## Audit log (`review-log.csv` or `.jsonl`)

CSV header:

```
timestamp,content_id,version_hash,decision,reviewer,keyword_seen,checks_passed,removed_items,published_url,notes
```

JSONL line:

```json
{"timestamp":"2026-01-01T09:00:00+07:00","content_id":"niat-amal","version_hash":"<sha256>","decision":"approved","reviewer":"<name>","keyword_seen":"DISAHKAN","checks_passed":["hadith","quran","framing"],"removed_items":1,"published_url":null,"notes":"removed one weak narration used as ruling"}
```

Decisions: `approved`, `rejected`, `changes_requested`, `published`, `unpublished`.
