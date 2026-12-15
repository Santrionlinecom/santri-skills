#!/usr/bin/env python3
"""Read-only report on a dirty git working tree. Stdlib only.

Counts status letters, expands untracked folders, pairs deleted folders with new
ones, detects bulk changes that share one modification second, and prints the
risk and a suggestion. Never stages, stashes or deletes.

Usage:
  python3 dirty_tree_report.py REPO
  python3 dirty_tree_report.py --self-test
"""
import collections
import os
import subprocess
import sys
import tempfile


def git(repo, *args):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip())
    return r.stdout


def folder(path):
    parts = path.split("/")
    return "/".join(parts[:2]) if len(parts) > 2 else (parts[0] if len(parts) > 1 else ".")


def analyse(repo):
    out = git(repo, "status", "--porcelain", "--untracked-files=all")
    entries = []
    for line in out.splitlines():
        if not line.strip():
            continue
        code, path = line[:2], line[3:].strip().strip('"')
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        letter = "??" if code == "??" else (code.strip()[:1] or "?")
        entries.append((letter, path))
    letters = collections.Counter(l for l, _ in entries)
    deleted = collections.Counter(folder(p) for l, p in entries if l == "D")
    untracked = collections.Counter(folder(p) for l, p in entries if l == "??")
    pairs = []
    for d in deleted:
        parent = d.rsplit("/", 1)[0] if "/" in d else ""
        for u in untracked:
            if u != d and (u.rsplit("/", 1)[0] if "/" in u else "") == parent and parent:
                pairs.append((d, u))
    seconds = collections.Counter()
    for l, p in entries:
        full = os.path.join(repo, p)
        if l != "D" and os.path.exists(full):
            seconds[int(os.stat(full).st_mtime)] += 1
    bulk = seconds.most_common(1)[0][1] if seconds else 0
    branch = git(repo, "branch", "--show-current").strip() or "(detached)"
    return {"branch": branch, "n": len(entries), "letters": letters, "deleted": deleted,
            "untracked": untracked, "pairs": pairs, "bulk": bulk}


def render(repo, a):
    fmt = lambda c: ", ".join(f"{k}: {v}" for k, v in sorted(c.items()))
    order = sorted(a["letters"].items(), key=lambda kv: (kv[0] == "??", kv[0]))
    lines = [f"REPO {repo}  branch {a['branch']}"]
    if not a["n"]:
        lines.append("clean: nothing uncommitted")
        return "\n".join(lines)
    lines.append("status letters: " + "  ".join(f"{k}={v}" for k, v in order) + "  (untracked expanded to files)")
    if a["deleted"]:
        lines.append(f"deletions: {sum(a['deleted'].values())} ({fmt(a['deleted'])})")
    if a["untracked"]:
        lines.append(f"untracked by folder: {fmt(a['untracked'])}")
    for d, u in a["pairs"]:
        lines.append(f"paired: {d} deleted while {u} added -> likely a restructure, confirm with the owner")
    if a["bulk"] >= 5:
        lines.append(f"bulk: {a['bulk']} of {a['n']} changed files share one modification second "
                     "-> likely one copy/restore/build")
    if a["deleted"]:
        lines.append("risk: deletions present; never run 'git add -A' or 'git commit -a' here")
    lines.append("suggest: work in a clean worktree, or stage only named paths after the owner confirms")
    return "\n".join(lines)


def build_demo(d):
    env = {**os.environ, "GIT_AUTHOR_NAME": "demo", "GIT_AUTHOR_EMAIL": "demo",
           "GIT_COMMITTER_NAME": "demo", "GIT_COMMITTER_EMAIL": "demo"}
    run = lambda *a: subprocess.run(["git", "-C", d, *a], env=env, check=True, capture_output=True)
    run("init", "-q", "-b", "main")
    os.makedirs(os.path.join(d, "docs/old"))
    for i in range(3):
        open(os.path.join(d, f"docs/old/p{i}.md"), "w").write(f"page {i}\n")
    open(os.path.join(d, "README.md"), "w").write("readme\n")
    run("add", ".")
    run("commit", "-qm", "init")
    for i in range(3):
        os.remove(os.path.join(d, f"docs/old/p{i}.md"))
    os.makedirs(os.path.join(d, "docs/new"))
    os.makedirs(os.path.join(d, "dist"))
    for p in ["docs/new/a.md", "docs/new/b.md", "docs/new/c.md", "dist/app.js", "dist/app.css"]:
        open(os.path.join(d, p), "w").write("x\n")
        os.utime(os.path.join(d, p), (1700000000, 1700000000))
    open(os.path.join(d, "README.md"), "a").write("edit\n")


def self_test():
    with tempfile.TemporaryDirectory() as d:
        os.environ["GIT_CEILING_DIRECTORIES"] = os.path.dirname(os.path.realpath(d))
        build_demo(d)
        a = analyse(d)
        assert a["letters"]["D"] == 3 and a["letters"]["??"] == 5 and a["letters"]["M"] == 1, a
        assert ("docs/old", "docs/new") in a["pairs"], a["pairs"]
        assert a["bulk"] == 5
        text = render(d, a)
        assert "never run 'git add -A'" in text
        # the report must not change the tree
        before = git(d, "status", "--porcelain", "--untracked-files=all")
        render(d, analyse(d))
        assert git(d, "status", "--porcelain", "--untracked-files=all") == before
    print("SELF-TEST PASS")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif a == ["--demo"]:
        d = "/tmp/dirty-demo"
        if os.path.exists(d):
            sys.exit(f"{d} exists; remove it first")
        os.makedirs(d)
        build_demo(d)
        print(render(d, analyse(d)))
    elif len(a) == 1:
        print(render(a[0], analyse(a[0])))
    else:
        print(__doc__)
        sys.exit(2)
