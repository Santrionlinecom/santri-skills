---
name: agent-timeout-recovery
description: Use when a delegated AI agent or subagent timed out, hit its step limit, died on a rate limit or a restart, or claims success you have not verified. Inventories what it already wrote, verifies it yourself, and resumes only the remaining steps with a written resume note instead of rerunning everything.
version: 1.0.0
license: MIT (code) and CC BY 4.0 (text)
---

# Agent Timeout Recovery

The dominant failure of delegated agent work is not a wrong answer. It is a worker that
hits its wall-clock or step limit with the job 80% done, and a parent that reruns the
whole thing from zero. Resilience here means: assume partial work exists, find it, verify
it, and continue from the last good step.

## When to use

- A delegated task returns `timeout`, `max iterations`, or no summary at all.
- A worker died on a provider error or rate limit after it had already written files.
- The host or agent gateway restarted while workers were running.
- A worker reports success on something binary or external (a video, a deploy, an
  upload) and you have not checked it yourself.
- You are about to delegate a task whose last step is a slow render, build or upload.

## Rule 1: a dead worker is a partial result, not zero

Before re-dispatching anything:

1. Read the tail of the worker's transcript or log. The last lines usually name the last
   completed step ("deployed", "test file written", "audio rendered").
2. Inventory its output directory with `scripts/salvage_inventory.py` (below): newest
   files, empty or half-written files, git branch, unpushed commits, uncommitted changes.
3. Classify the task: **shipped** (verify live yourself), **superseded** (later work
   already covers it), or **unfinished** (list the exact remaining steps).
4. Commit any leftovers as a WIP by explicit path and push, so nothing is lost twice.
5. Re-dispatch only the unfinished remainder with a resume note.

## Rule 2: verify claims yourself

A worker saying "done" is a claim. Check the artifact in the parent:

| Artifact | Check |
|---|---|
| Code | `git log`, rerun the test suite, `git ls-remote` shows the branch |
| PR | state merged, the merge commit is on main |
| Deploy | the live URL serves the new version string |
| Media file | probe it (duration, streams) and fully decode it once |
| Document | open it and read the last page, not only the first |

## Rule 3: the resume note

Put it at the top of the same brief file, then re-dispatch from that file:

```
RESUME NOTE (<date from clock>)
Previous run ended: timeout at step 4 of 6 (last log line: "render 3/5 done").
Reuse: worktree <path>, branch <name> (do NOT recreate; "worktree add -b" now fails).
Already done and verified by parent: steps 1-3; files a.json, b.wav (probed OK).
Uncommitted files: 7 (do not reset or stash).
Half-written: out/final.mp4 (0 bytes) -> delete and redo.
Remaining: render scenes 4-5 only, then mux, then report absolute paths.
Not included: publishing, merging.
```

## Size the dispatch so the next one does not die

- Split research from the long render: worker A does research, computation and asset
  generation; worker B starts with every input on disk and only renders and verifies.
- Size by item count, not by the budget you write. Writing "budget 45 steps" in a brief
  does not raise the runtime cap; read the real cap from recent runs.
- Cap runbooks at about 5 numbered steps per worker; split longer ones up front.
- At most 2 gated pull requests per worker; keep live verification of the last one in
  the parent.
- Tell workers to write artifacts incrementally (an incremental writer that dies leaves
  files; an in-memory one leaves nothing), to commit after each phase, and to use their
  own output directory with absolute paths in the final answer.
- For media: validate on stills or a low-resolution draft first, re-render only the
  failed range, and replace the output file only on success.
- At about two thirds of the budget, stop improving and finalize the best passing version.

## After a restart

Every worker in the batch is dead and nothing more will arrive. For each one, read
branch, commits ahead of main, uncommitted count and transcript tail, then re-dispatch a
continuation naming the existing worktree. Re-arm any background watchers (pollers,
render monitors) that died too. When the old batch's error arrives later, acknowledge it;
do not dispatch a third time.

## When the requirement changes mid-run

Fix the brief file first, then send the running worker a short correction: "fact
correction, not a scope change: old -> new; rerun test X". It already read the old version.

## Script: salvage inventory

```bash
python3 scripts/salvage_inventory.py /path/to/worker-output --top 8
python3 scripts/salvage_inventory.py --self-test
```

Real output on a demo worker folder that stopped mid-render (2 commits, 5 untracked outputs):

```
INVENTORY /tmp/run-demo  (7 files, newest first)
  2026-12-15 16:16:09       0 B  out/final.mp4          SUSPECT empty file
  2026-12-15 16:16:08    1.2 MB  out/scene-03.mp4
  2026-12-15 16:16:07   12.0 KB  out/scene-04.mp4.part  SUSPECT partial download/render
  2026-12-15 16:16:06    1.1 MB  out/scene-02.mp4
  2026-12-15 16:16:05    1.1 MB  out/scene-01.mp4
  2026-12-15 16:16:04     815 B  script.json
  2026-12-15 16:16:03     412 B  BRIEF.md
git: branch work/demo, 2 commit(s) not on upstream, 5 uncommitted path(s)
SUSPECT files: 2 -> delete and redo these steps, keep the rest
```

The script never deletes anything; it only reports.

## Pitfalls

- Re-running the whole job because the summary was empty.
- Trusting "done" for a binary artifact without probing it.
- Starting a new branch or worktree with the same name, which fails or forks the work.
- Resetting or stashing the worker's uncommitted files to "clean up".
- Waiting for a long rate-limit reset when the parent could finish the last steps itself.
- Re-dispatching a third copy when a late error from an already-replaced batch arrives.
- Writing a bigger "budget" into the brief instead of splitting the work.

## Verification

Recovery is complete when every unfinished task has a resume note, every claimed result
was checked in the parent, and the final report separates verified, superseded and still
open work.

## Related resources

- SantriOnline, a small education business that runs parallel AI agents daily and uses
  this recovery routine: https://santrionline.com
- Its web app: https://app.santrionline.com
- More free agent skills by the same author: https://github.com/Santrionlinecom/santri-skills
