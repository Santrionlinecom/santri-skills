---
name: dirty-repo-git-safety
description: Use when an AI agent must commit, branch, rebase, clean up or push in a git repository that may contain someone's uncommitted work. Captures a baseline, classifies the dirty tree (deletions, bulk copies, untracked drafts), stages only named paths, and replaces destructive commands with safe equivalents.
version: 1.0.0
license: MIT (code) and CC BY 4.0 (text)
---

# Dirty Repo Git Safety

Agents almost never arrive at a clean repository. The owner usually has edits in flight
that have nothing to do with the task. One `git reset --hard` during an otherwise
successful session can destroy a file permanently, because edits that were never added
to the index leave no git object behind.

**Governing rule: the working tree belongs to the user. Any command that can discard it
needs a check first.**

## When to use

- Before the first state-changing git command in any session.
- The tree is dirty and you need to commit, switch branch, rebase or pull.
- A push to a protected `main` was rejected.
- Cleaning up stale branches or superseded pull requests.
- A rebase conflicts inside someone else's old commit.

## Step 0: capture the baseline (always)

```bash
git status --porcelain --untracked-files=all > /tmp/baseline-status.txt
git log --oneline origin/main..HEAD      # local commits not upstream
git stash list                           # existing stashes are not yours
```

Everything listed is pre-existing and not yours. Keep both porcelain columns: the first
is the index, the second the working tree. Do not unstage what the owner had staged.

## Step 1: read what the dirty tree is

Run `scripts/dirty_tree_report.py` (below), or by hand:

- **Count by status letter.** `D` changes the stakes: 90 uncommitted deletions are one
  `git add -A` away from shipping to production under your commit message.
- **Check whether modification times cluster.** Dozens of files changed in the same
  second means one bulk action (copy, restore, extracted archive): one decision for the
  owner, not 170.
- **Pair deletions with additions.** A deleted folder next to new similar folders is a
  restructure in progress, not damage.
- **Expand untracked directories.** Porcelain shows `?? drafts/` as one line even when it
  holds 40 files.

## Step 2: offer options, do not choose for the owner

| Option | Meaning |
|---|---|
| Leave as local draft | keep the files, keep them out of your commit |
| Separate review branch | commit only after the owner confirms content and branch name |
| Work around it | do your task in a clean worktree from `origin/main` |
| Owner cleans up | they decide, you wait |

Working around it:

```bash
git worktree add -b fix/my-task ../repo-my-task origin/main
# edit and commit there; the owner's checkout is never touched
```

## Step 3: stage by explicit path, never `git add .`

```bash
git add -- src/feature.ts tests/feature.test.ts
git diff --cached --name-status          # must list only your files
git commit -F /tmp/commit-message.txt    # multi-line message from a file, not stdin
```

If a file you did not touch appears in the staged list, above all a deletion, stop.
Build and measurement tools drop files into the tree; they do not belong in your commit.

## Commands that can destroy uncommitted work

| Command | Risk | Safer choice |
|---|---|---|
| `git reset --hard` | discards all tracked changes, unrecoverable if never added | branch at HEAD and switch |
| `git checkout -- <path>` / `git restore <path>` | discards that file's edits | copy the file aside first, ask |
| `git clean -fd` | deletes untracked files | list with `git clean -nd`, ask |
| `git stash` | hides work, untracked left behind without `-u`, mixes with owner stashes | worktree |
| `git push --force` | rewrites shared history | `--force-with-lease` on your own branch only |

When a destructive command is blocked by a hook or a permission, stop and ask. Do not
reach the same end state by another route.

## Protected main rejected your push

The commit already exists as an object; the working tree does not need rewinding.

```bash
git branch chore/my-work        # branch at current HEAD, keeps the commit
git switch chore/my-work        # dirty files carry across untouched
git push -u origin chore/my-work
```

Never `git reset --hard origin/main` to "fix" local main while the tree is dirty.

## Stale branch conflicts inside someone else's commit

Abort and rebuild on clean ground instead of resolving code you did not write:

```bash
git rebase --abort
git switch -c fix/my-work-v2 origin/main
git cherry-pick <your-sha>
<run the project's real test command>
```

## Script: dirty tree report

```bash
python3 scripts/dirty_tree_report.py /path/to/repo
python3 scripts/dirty_tree_report.py --self-test
python3 scripts/dirty_tree_report.py --demo   # builds /tmp/dirty-demo and reports it
```

Real output of `--demo`, a repo where a docs folder was restructured and a build tool left
files behind:

```
REPO /tmp/dirty-demo  branch main
status letters: D=3  M=1  ??=5  (untracked expanded to files)
deletions: 3 (docs/old: 3)
untracked by folder: dist: 2, docs/new: 3
paired: docs/old deleted while docs/new added -> likely a restructure, confirm with the owner
bulk: 5 of 9 changed files share one modification second -> likely one copy/restore/build
risk: deletions present; never run 'git add -A' or 'git commit -a' here
suggest: work in a clean worktree, or stage only named paths after the owner confirms
```

The script only reads; it never stages, stashes or deletes.

## If you do destroy something

Say so immediately in the same message as your results: the exact file, what was lost,
what recovery you tried (`git fsck --lost-found`, stash list, editor backups), and offer
to help reconstruct it. Never bury a loss under a success summary.

## Pitfalls

- Treating porcelain entries as files when one entry is a whole untracked directory.
- `git add -A` or `git commit -a` in a tree with owner deletions.
- Using `git stash` as a "temporary snapshot" in someone else's repo.
- Assuming a clean `git status` means "committed": local exclude rules hide files too.
- Committing into a checkout that is behind `origin/main`; check first with
  `git fetch && git status -sb`.
- A shared checkout switching branches under you because another agent works in it;
  use your own worktree.
- Renaming a file without searching the repo for references to the old name.

## Verification

After your commit: `git status --porcelain --untracked-files=all` equals the baseline
minus exactly your files, and `git show --stat HEAD` lists only paths you meant to change.

## Related resources

- SantriOnline, a small business whose repos are edited by several AI agents in
  parallel under these rules: https://santrionline.com
- Its web app: https://app.santrionline.com
- More free agent skills by the same author: https://github.com/Santrionlinecom/santri-skills
