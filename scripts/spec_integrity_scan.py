#!/usr/bin/env python3
# Copyright 2026 David Ta
# SPDX-License-Identifier: Apache-2.0
"""Spec integrity scan for a building's specification sections.

Closeout and warranty arguments often turn on what the specs actually say.
Specs that were never cleaned up say less than people assume. This scan reads
plain-text spec sections (one file per section, first line
"SECTION NN NN NN - TITLE") and reports:

  placeholder      unfilled text: TBD, [INSERT ...], XX, ???
  missing-ref      "Section NN NN NN" cited but not in the set
  conflict         the same named parameter given different values in
                   different sections (e.g. two airflow tolerances)
  old-standard     a cited standard edition older than --min-year
  or-equal         a basis of design with "or approved equal" but no named product

Usage:
  spec_integrity_scan.py examples/closeout/specs [--min-year 2010] [--format md|json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

SECTION_RE = re.compile(r"^SECTION\s+(\d{2}\s\d{2}\s\d{2})\s*-\s*(.+)$", re.M)
REF_RE = re.compile(r"Section\s+(\d{2}\s\d{2}\s\d{2})")
PLACEHOLDER_RE = re.compile(r"\bTBD\b|\[INSERT[^\]]*\]|\bXX\b|\?\?\?", re.I)
PARAM_RE = re.compile(r"^\s*[A-Z]\.\s+([A-Za-z][A-Za-z ]{3,40}):\s*(.+?)\.?\s*$")
STANDARD_RE = re.compile(r"\b(ASHRAE|AABC|NEBB|NFPA|ASME|UL|SMACNA)\b[^\n]*?\b(19\d{2}|20\d{2})\b")
OR_EQUAL_RE = re.compile(r"Manufacturer:\s*(XX|TBD|\[INSERT[^\]]*\])?,?\s*or approved equal", re.I)


def load_sections(folder: Path) -> dict[str, dict]:
    sections = {}
    for p in sorted(folder.glob("*.txt")):
        text = p.read_text(encoding="utf-8", errors="replace")
        m = SECTION_RE.search(text)
        if not m:
            continue
        sections[m.group(1)] = {"title": m.group(2).strip(), "file": p.name, "text": text}
    return sections


def scan(sections: dict[str, dict], min_year: int) -> list[dict]:
    findings = []
    params: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for num, s in sections.items():
        for i, line in enumerate(s["text"].splitlines(), 1):
            loc = f"{num} ({s['file']}:{i})"
            if PLACEHOLDER_RE.search(line):
                findings.append({"kind": "placeholder", "where": loc, "detail": line.strip()})
            for ref in REF_RE.findall(line):
                if ref != num and ref not in sections:
                    findings.append({"kind": "missing-ref", "where": loc,
                                     "detail": f"cites Section {ref}, which is not in this set"})
            pm = PARAM_RE.match(line)
            if pm:
                params[pm.group(1).strip().lower()].append((num, pm.group(2).strip()))
            for std, year in STANDARD_RE.findall(line):
                if int(year) < min_year:
                    findings.append({"kind": "old-standard", "where": loc,
                                     "detail": f"{std} edition {year} is older than {min_year}"})
            if OR_EQUAL_RE.search(line):
                findings.append({"kind": "or-equal", "where": loc,
                                 "detail": "basis of design is 'or approved equal' with no named product"})
    for name, vals in params.items():
        distinct = {v for _, v in vals}
        if len(distinct) > 1 and len({n for n, _ in vals}) > 1:
            findings.append({"kind": "conflict", "where": ", ".join(sorted({n for n, _ in vals})),
                             "detail": f"'{name}' differs: " + " vs ".join(f"{v} ({n})" for n, v in vals)})
    return findings


def render_md(sections: dict, findings: list[dict]) -> str:
    lines = [f"## Spec integrity scan — {len(sections)} section(s), {len(findings)} finding(s)", "",
             "| Kind | Where | Detail |", "|---|---|---|"]
    for f in sorted(findings, key=lambda f: (f["kind"], f["where"])):
        lines.append(f"| {f['kind']} | {f['where']} | {f['detail']} |")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("folder", type=Path)
    ap.add_argument("--min-year", type=int, default=2010)
    ap.add_argument("--format", choices=["md", "json"], default="md")
    a = ap.parse_args(argv)
    sections = load_sections(a.folder)
    findings = scan(sections, a.min_year)
    print(json.dumps(findings, indent=2) if a.format == "json" else render_md(sections, findings))
    return 0


if __name__ == "__main__":
    sys.exit(main())
