#!/usr/bin/env python3
"""Inventory a worker's output folder after a timeout. Read-only, stdlib only.

Lists files newest first, flags empty and partial files, and reports git state
(branch, commits not on upstream, uncommitted paths) when the folder is a repo.

Usage:
  python3 salvage_inventory.py DIR [--top N]
  python3 salvage_inventory.py --self-test
"""
import os
import subprocess
import sys
import tempfile
import time

PARTIAL = (".part", ".partial", ".tmp", ".crdownload", ".download", ".lock")
SKIP = {".git", "node_modules", "__pycache__", ".venv"}


def human(n):
    if n < 1024:
        return f"{n} B"
    for unit in ("KB", "MB", "GB"):
        n /= 1024.0
        if n < 1024 or unit == "GB":
            return f"{n:.1f} {unit}"


def files_of(root):
    out = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP]
        for fn in fns:
            p = os.path.join(dp, fn)
            try:
                st = os.stat(p)
            except OSError:
                continue
            out.append((st.st_mtime, st.st_size, os.path.relpath(p, root).replace(os.sep, "/")))
    return sorted(out, reverse=True)


def suspect(rel, size):
    if rel.lower().endswith(PARTIAL):
        return "partial download/render"
    if size == 0:
        return "empty file"
    return ""


def git(root, *args):
    r = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def git_state(root):
    if git(root, "rev-parse", "--is-inside-work-tree") != "true":
        return None
    branch = git(root, "branch", "--show-current") or "(detached)"
    ahead = git(root, "rev-list", "--count", "@{upstream}..HEAD")
    if ahead is None:
        ahead = git(root, "rev-list", "--count", "HEAD") or "0"
    dirty = git(root, "status", "--porcelain", "--untracked-files=all") or ""
    n_dirty = len([l for l in dirty.splitlines() if l.strip()])
    return branch, int(ahead), n_dirty


def report(root, top=20):
    fs = files_of(root)
    w = max([len(r) for _, _, r in fs[:top]] + [10])
    lines = [f"INVENTORY {root}  ({len(fs)} files, newest first)"]
    sus = 0
    for mt, size, rel in fs[:top]:
        why = suspect(rel, size)
        row = (f"  {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(mt))} {human(size):>9}  "
               f"{rel:<{w}}" + (f"  SUSPECT {why}" if why else ""))
        lines.append(row.rstrip())
    sus = sum(1 for _, size, rel in fs if suspect(rel, size))
    gs = git_state(root)
    if gs:
        lines.append(f"git: branch {gs[0]}, {gs[1]} commit(s) not on upstream, {gs[2]} uncommitted path(s)")
    else:
        lines.append("git: not a repository")
    lines.append(f"SUSPECT files: {sus} -> delete and redo these steps, keep the rest" if sus
                 else "SUSPECT files: 0")
    return "\n".join(lines), sus


def self_test():
    with tempfile.TemporaryDirectory() as d:
        # do not let an enclosing repository leak into the test
        os.environ["GIT_CEILING_DIRECTORIES"] = os.path.dirname(os.path.realpath(d))
        os.makedirs(os.path.join(d, "out"))
        for name, data in [("BRIEF.md", b"x" * 10), ("out/scene-01.mp4", b"y" * 2048),
                           ("out/scene-02.mp4.part", b"z" * 5), ("out/final.mp4", b"")]:
            with open(os.path.join(d, name), "wb") as f:
                f.write(data)
            time.sleep(0.01)
        text, sus = report(d)
        assert sus == 2, text
        assert "final.mp4" in text.splitlines()[1], "newest file must be first"
        assert "git: not a repository" in text
        if subprocess.run(["git", "--version"], capture_output=True).returncode == 0:
            env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "worker",
                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "worker"}
            subprocess.run(["git", "-C", d, "init", "-q", "-b", "work/demo"], env=env, check=True)
            subprocess.run(["git", "-C", d, "add", "BRIEF.md"], env=env, check=True)
            subprocess.run(["git", "-C", d, "commit", "-qm", "wip"], env=env, check=True)
            text, _ = report(d)
            assert "branch work/demo, 1 commit(s)" in text and "3 uncommitted" in text, text
    print("SELF-TEST PASS")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif a:
        top = int(a[a.index("--top") + 1]) if "--top" in a else 20
        print(report(a[0], top)[0])
    else:
        print(__doc__)
        sys.exit(2)
