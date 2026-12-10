#!/usr/bin/env python3
# Copyright 2026 David Ta
# SPDX-License-Identifier: Apache-2.0
"""Generate the README skill table from skills/*/SKILL.md so it cannot drift.

  python3 scripts/gen_readme_table.py           print the table
  python3 scripts/gen_readme_table.py --write   rewrite it in README.md
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BEGIN = "<!-- BEGIN GENERATED SKILL TABLE -->"
END = "<!-- END GENERATED SKILL TABLE -->"

sys.path.insert(0, str(ROOT / "scripts"))
from conformance_check import frontmatter  # noqa: E402


def _first_sentence(desc: str) -> str:
    return desc.split(". ")[0].rstrip(".") + "."


def render_table() -> str:
    skel_path = ROOT / "docs" / "spec" / "upstream-skeleton.json"
    mapping = json.loads(skel_path.read_text())["mapping"] if skel_path.is_file() else {}
    rows = ["| Skill | Type | What it does | Adapted from |", "|---|---|---|---|"]
    for p in sorted((ROOT / "skills").glob("*/SKILL.md")):
        text = p.read_text()
        fm, _ = frontmatter(text)
        name = p.parent.name
        kind = f"`/{name}` command" if "argument-hint" in fm else "knowledge (auto-triggers)"
        up = mapping.get(name)
        origin = ", ".join(f"`{u}`" for u in up) if up else "new"
        rows.append(f"| [{name}](skills/{name}/SKILL.md) | {kind} | {_first_sentence(fm.get('description', ''))} | {origin} |")
    return "\n".join(rows)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    table = render_table()
    if not a.write:
        print(table)
        return 0
    readme = ROOT / "README.md"
    text = readme.read_text()
    head, rest = text.split(BEGIN, 1)
    _, tail = rest.split(END, 1)
    readme.write_text(f"{head}{BEGIN}\n{table}\n{END}{tail}")
    print("README skill table updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
