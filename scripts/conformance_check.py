#!/usr/bin/env python3
# Copyright 2026 David Ta
# SPDX-License-Identifier: Apache-2.0
"""Spec and license conformance checks.

1. LICENSE (Apache-2.0) and NOTICE exist; NOTICE carries the pinned upstream SHA.
2. Every source file (py, sh, yml, json-free) has an SPDX header.
3. Every skill adapted from upstream starts with the "Adapted from ..." notice;
   every new skill carries an SPDX header.
4. Every skill follows the upstream section skeleton for its kind
   (command skill or knowledge skill) and has matching frontmatter.
5. The README skill table matches what scripts/gen_readme_table.py generates.
6. The plugin is not named after the upstream vendor.

  --report   also print the side-by-side heading diff against upstream (markdown)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM_SHA = "c71b6f3082b1"
SKELETON = ROOT / "docs" / "spec" / "upstream-skeleton.json"
COMMAND_TAIL = ["Output", "If Connectors Available", "Tips"]

errors: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def frontmatter(text: str) -> tuple[dict, str]:
    """Parse the simple YAML frontmatter used by SKILL.md files (key: value)."""
    m = re.search(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, text
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"')
    return fm, text[m.end():]


def headings(body: str, level: int) -> list[str]:
    """Headings outside fenced code blocks (the Output templates contain headings)."""
    out, fenced = [], False
    for line in body.splitlines():
        if line.startswith("```"):
            fenced = not fenced
            continue
        if not fenced and line.startswith("#" * level + " ") and not line.startswith("#" * (level + 1)):
            out.append(line[level + 1:].strip())
    return out


def skill_kind(fm: dict) -> str:
    return "command" if "argument-hint" in fm else "knowledge"


def check_files() -> None:
    lic = ROOT / "LICENSE"
    if not lic.is_file() or "Apache License" not in lic.read_text():
        err("LICENSE missing or not Apache-2.0")
    notice = ROOT / "NOTICE"
    if not notice.is_file():
        err("NOTICE missing")
    elif UPSTREAM_SHA not in notice.read_text():
        err(f"NOTICE does not carry pinned upstream SHA {UPSTREAM_SHA}")
    for p in sorted(ROOT.glob("**/*")):
        if ".venv" in p.parts or ".git" in p.parts or not p.is_file():
            continue
        if p.suffix in {".py", ".sh", ".yml", ".yaml"} or p.parent.name == ".githooks":
            if "SPDX-License-Identifier: Apache-2.0" not in p.read_text(errors="replace")[:600]:
                err(f"{p.relative_to(ROOT)}: missing SPDX header")


def check_skills(report: bool) -> None:
    skel = json.loads(SKELETON.read_text()) if SKELETON.is_file() else {}
    mapping = skel.get("mapping", {})  # ours -> upstream skill it adapts (or null)
    skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
    rows = []
    for path in skills:
        name = path.parent.name
        text = path.read_text()
        header = text.split("\n---\n", 1)[0] if text.startswith("<!--") else ""
        fm, body = frontmatter(text[text.index("---"):] if "---" in text else text)
        if fm.get("name") != name:
            err(f"{name}: frontmatter name '{fm.get('name')}' does not match folder")
        if not fm.get("description"):
            err(f"{name}: missing description")
        upstream = mapping.get(name)
        if upstream:
            if not re.search(r"Adapted from .*operations/skills/" + "(" + "|".join(upstream) + ")" + r".*Apache-2\.0.*[Mm]odified", text[:1500], re.S):
                err(f"{name}: missing 'Adapted from ... (Apache-2.0), modified' header")
        elif "SPDX-License-Identifier: Apache-2.0" not in text[:1500]:
            err(f"{name}: new skill missing SPDX header")
        kind = skill_kind(fm)
        h1 = headings(body, 1)
        h2 = headings(body, 2)
        if kind == "command":
            if h1 != [f"/{name}"]:
                err(f"{name}: H1 should be '/{name}', got {h1}")
            if not h2 or h2[0] != "Usage":
                err(f"{name}: first section must be 'Usage'")
            if h2[-3:] != COMMAND_TAIL:
                err(f"{name}: last sections must be {COMMAND_TAIL}, got {h2[-3:]}")
            if "CONNECTORS.md" not in body:
                err(f"{name}: command skill should point at CONNECTORS.md")
        else:
            if len(h1) != 1:
                err(f"{name}: knowledge skill needs exactly one H1")
            if not h2 or h2[-1] != "Output":
                err(f"{name}: knowledge skill must end with 'Output'")
        if "Review and send manually" not in body:
            err(f"{name}: missing the fixed draft-only closing line")
        if report:
            for up in upstream or [None]:
                ups = skel.get("skills", {}).get(up, {}).get("h2", []) if up else []
                rows.append((name, kind, up or "—", " → ".join(ups) or "—", " → ".join(h2)))
    if report:
        print("| Ours | Kind | Upstream | Upstream sections | Our sections |")
        print("|---|---|---|---|---|")
        for r in rows:
            print("| " + " | ".join(r) + " |")


def check_readme() -> None:
    sys.path.insert(0, str(ROOT / "scripts"))
    from gen_readme_table import render_table, BEGIN, END  # noqa: E402

    readme = (ROOT / "README.md").read_text()
    if BEGIN not in readme:
        err("README.md missing generated skill table markers")
        return
    current = readme.split(BEGIN, 1)[1].split(END, 1)[0].strip()
    if current != render_table().strip():
        err("README skill table is stale: run scripts/gen_readme_table.py --write")


def check_manifest() -> None:
    pj = ROOT / ".claude-plugin" / "plugin.json"
    if not pj.is_file():
        err("missing .claude-plugin/plugin.json")
        return
    data = json.loads(pj.read_text())
    if re.search(r"anthropic|^operations$", data.get("name", ""), re.I):
        err("plugin name must not reuse the upstream vendor or plugin name")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args(argv)
    check_files()
    check_manifest()
    if (ROOT / "skills").is_dir() and any((ROOT / "skills").iterdir()):
        check_skills(a.report)
        check_readme()
    for e in errors:
        print("conformance:", e)
    n = len(list((ROOT / "skills").glob("*/SKILL.md")))
    print(f"conformance-check {'FAIL' if errors else 'PASS'}: {len(errors)} problem(s); {n} skill(s) checked")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
