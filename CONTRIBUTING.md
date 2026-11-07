# Contributing to santri-skills

Jazakumullah khairan for helping. This pack is only useful if it stays **accurate, sourced and calm**. Please read this page before opening a pull request.

## What we welcome

- Fixes to wrong or outdated facts (with a source).
- Better procedures, checklists and pitfalls that you have seen in real AI output.
- New skills that help agents produce trustworthy Islamic or Indonesian content.
- Translations of skill text (keep the English original as the reference).
- Tests and self-tests for the scripts.

## What we do not accept

- **Religious rulings without sources.** Every claim about a ruling, a hadith, an ayah or a scholar's view needs a reference a reviewer can open.
- Hadith numbers, page numbers or gradings typed from memory. Open the entry, then cite it.
- Arabic text typed by hand when a trusted digital source exists. Copy it, then check it with `verify_arabic.py`.
- Takfir, sectarian attacks, mockery of any group, or polemic framing (see `CODE_OF_CONDUCT.md`).
- Private data: local paths, server names, account ids, client names, phone numbers, keys.
- Code with third-party dependencies in `scripts/`. Python standard library only.

## Add a skill

1. Create `skills/<kebab-case-name>/SKILL.md`:
   ```markdown
   ---
   name: <kebab-case-name>          # must equal the folder name
   description: Use when <trigger>. <what the skill makes the agent do>.
   ---

   # Title
   ...
   ```
   - `description` starts with "Use when", stays under ~200 characters (hard limit 1024), and contains no `: ` sequence (keeps the YAML simple).
   - Body: why it matters, hard rules, procedure, checklist, pitfalls. Prefer short rules with their reason.
2. Optional: `references/*.md` for long tables, and `scripts/*.py` (stdlib only). Give every script a `--self-test` flag; the validator runs it.
3. Link only to files inside the same skill folder (skills are installed one folder at a time). Refer to other skills by name in backticks.
4. Add the skill to the table in `README.md` (both languages).
5. Run the checks below.

## Required checks

```bash
python3 scripts/validate.py
```

It verifies frontmatter, links, private strings, plugin JSON and script self-tests. CI runs the same command on every push and pull request.

If you have Claude Code installed, also run:

```bash
claude plugin validate .
```

## Sources and citations

- Qur'an: surah name, surah number and ayah (`QS. Al-Hujurat [49]: 6`), Arabic text fetched from a trusted source.
- Hadith: collection, number, numbering edition if not the common one, and grading with the grader's name.
- Books: author, title, edition, volume/page or chapter; say whether you quote the matn, a sharh, a hasyiyah or an editor's note.
- In your pull request description, list every reference you added and where you verified it.

## Review

Pull requests that touch religious content are reviewed by a maintainer and, where needed, by a qualified teacher before merge. A maintainer may ask you to remove a passage rather than fix it: *if in doubt, drop it*.

## Licence of contributions

By contributing you agree that your code is released under the MIT License (`LICENSE`) and your text under CC BY 4.0 (`LICENSE-CONTENT`).
