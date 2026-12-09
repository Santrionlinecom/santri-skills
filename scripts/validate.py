#!/usr/bin/env python3
"""Repository validator for santri-skills (stdlib only).

Checks:
  1. every skills/*/SKILL.md has YAML frontmatter with name == folder name and a
     description (present, <= 1024 chars, starts with "Use when");
  2. no broken relative links in any Markdown file;
  3. no private strings anywhere in the repository;
  4. JSON files under .claude-plugin/ parse and reference existing paths;
  5. bundled scripts pass their self-tests.

Usage: python3 scripts/validate.py
Exit code 0 when everything passes.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SELF = Path(__file__).resolve()

# Strings that must never ship (lower-cased match). Kept here on purpose; this
# file is excluded from the scan.
PRIVATE = [
    "/home/", "yogik", "d:\\", "telegram",
    ".hermes",
]
# Extra maintainer-only terms (one per line), kept out of git: scripts/private-terms.txt
_LOCAL = Path(__file__).resolve().parent / "private-terms.txt"
if _LOCAL.exists():
    PRIVATE += [t.strip().lower() for t in _LOCAL.read_text(encoding="utf-8").splitlines() if t.strip() and not t.startswith("#")]
# Public strings that legitimately contain a private token.
ALLOW = ["masyogik.santrionline.com", "masyogik@santrionline.com"]

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv"}
TEXT_EXT = {".md", ".py", ".json", ".yml", ".yaml", ".txt", ".html", ".css", ".js", ".toml", ""}

errors: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)
    print("FAIL", msg)


def parse_frontmatter(text: str) -> dict | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    data = {}
    for line in text[4:end].splitlines():
        if not line.strip() or line.startswith((" ", "\t", "#")):
            continue
        if ":" not in line:
            return None
        k, v = line.split(":", 1)
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        data[k.strip()] = v
    return data


def check_skills() -> int:
    skills = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
    for d in skills:
        f = d / "SKILL.md"
        if not f.exists():
            err(f"{d.relative_to(ROOT)}: missing SKILL.md")
            continue
        fm = parse_frontmatter(f.read_text(encoding="utf-8"))
        rel = f.relative_to(ROOT)
        if fm is None:
            err(f"{rel}: invalid or missing YAML frontmatter")
            continue
        if fm.get("name") != d.name:
            err(f"{rel}: name '{fm.get('name')}' != folder '{d.name}'")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", d.name):
            err(f"{rel}: folder name must be kebab-case")
        desc = fm.get("description", "")
        if not desc:
            err(f"{rel}: description missing")
        elif len(desc) > 1024:
            err(f"{rel}: description longer than 1024 chars ({len(desc)})")
        elif not desc.startswith("Use when"):
            err(f"{rel}: description should start with 'Use when'")
        elif ": " in desc or desc.endswith(":") or " #" in desc:
            err(f"{rel}: description contains ': ' or ' #' (breaks plain YAML); rephrase or quote it")
        else:
            print(f"ok   {rel} ({len(desc)} chars description)")
    return len(skills)


LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|!\[[^\]]*\]\(([^)\s]+)\)|<img[^>]+src=\"([^\"]+)\"")


def iter_files():
    for p in ROOT.rglob("*"):
        if p.is_file() and not any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts):
            yield p


def check_links() -> None:
    for f in iter_files():
        if f.suffix != ".md":
            continue
        text = f.read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", "", text, flags=re.S)  # ignore code blocks
        for m in LINK_RE.finditer(text):
            target = next(g for g in m.groups() if g)
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                continue
            path = target.split("#", 1)[0]
            if not path:
                continue
            if not (f.parent / path).resolve().exists():
                err(f"{f.relative_to(ROOT)}: broken link -> {target}")


def check_private() -> None:
    for f in iter_files():
        if f.resolve() in (SELF, _LOCAL) or (f.suffix not in TEXT_EXT):
            continue
        try:
            text = f.read_text(encoding="utf-8").lower()
        except UnicodeDecodeError:
            continue
        for a in ALLOW:
            text = text.replace(a, "")
        for s in PRIVATE:
            if s in text:
                line = text[: text.index(s)].count("\n") + 1
                err(f"{f.relative_to(ROOT)}:{line}: private string '{s}'")


def check_plugin_json() -> None:
    for name in ("marketplace.json", "plugin.json"):
        f = ROOT / ".claude-plugin" / name
        if not f.exists():
            err(f".claude-plugin/{name} missing")
            continue
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            err(f".claude-plugin/{name}: invalid JSON: {e}")
            continue
        if name == "marketplace.json":
            for key in ("name", "owner", "plugins"):
                if key not in data:
                    err(f"marketplace.json: missing '{key}'")
            for p in data.get("plugins", []):
                src = p.get("source")
                if isinstance(src, str) and (".." in src or not (ROOT / src).exists()):
                    err(f"marketplace.json: bad source {src!r}")
        else:
            if not data.get("name"):
                err("plugin.json: missing name")
        print(f"ok   .claude-plugin/{name} parses")


def check_scripts() -> None:
    for script in sorted((ROOT / "skills").glob("*/scripts/*.py")):
        text = script.read_text(encoding="utf-8")
        if "--self-test" not in text:
            continue
        r = subprocess.run([sys.executable, str(script), "--self-test"], capture_output=True, text=True)
        rel = script.relative_to(ROOT)
        if r.returncode != 0:
            err(f"{rel} self-test failed:\n{r.stdout}{r.stderr}")
        else:
            print(f"ok   {rel} --self-test")


def main() -> int:
    n = check_skills()
    check_links()
    check_private()
    check_plugin_json()
    check_scripts()
    if errors:
        print(f"\n{len(errors)} problem(s) found.")
        return 1
    print(f"\nAll checks passed: {n} skills.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
