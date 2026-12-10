#!/usr/bin/env python3
# Copyright 2026 David Ta
# SPDX-License-Identifier: Apache-2.0
"""Full-text index of a closeout package, plus a gap check.

  build  FOLDER DB        index every .txt/.md/.pdf (pdftotext; tesseract OCR
                          as a fallback for scanned PDFs, if installed)
  search DB QUERY         SQLite FTS5 query, ranked, with snippets
  gaps   DB EXPECTED.csv  compare what should exist with what was received

Only extracted text is stored, so the index can be kept without the PDFs.

"Filenames lie": the gap check matches on document CONTENT, not file name.
A file whose name claims a document type its text does not support is
listed as "name not supported by content".
"""
from __future__ import annotations

import argparse
import csv
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

TEXT_EXT = {".txt", ".md"}


def extract(path: Path) -> str:
    if path.suffix.lower() in TEXT_EXT:
        return path.read_text(encoding="utf-8", errors="replace")
    if path.suffix.lower() == ".pdf" and shutil.which("pdftotext"):
        text = subprocess.run(["pdftotext", "-q", str(path), "-"], capture_output=True).stdout.decode("utf-8", "replace")
        if text.strip() or not (shutil.which("tesseract") and shutil.which("pdftoppm")):
            return text
        with tempfile.TemporaryDirectory() as d:  # scanned PDF: OCR each page
            subprocess.run(["pdftoppm", "-r", "200", "-png", str(path), f"{d}/p"], check=False)
            pages = sorted(Path(d).glob("p*.png"))
            return "\n".join(subprocess.run(["tesseract", str(p), "-"], capture_output=True).stdout.decode()
                             for p in pages)
    return ""


def build(folder: Path, db: Path) -> int:
    con = sqlite3.connect(db)
    con.execute("DROP TABLE IF EXISTS docs")
    con.execute("CREATE VIRTUAL TABLE docs USING fts5(name, body)")
    n = 0
    for p in sorted(folder.rglob("*")):
        if p.is_file():
            text = extract(p)
            if text.strip():
                con.execute("INSERT INTO docs(name, body) VALUES (?, ?)", (str(p.relative_to(folder)), text))
                n += 1
    con.commit()
    con.close()
    return n


def search(db: Path, query: str, limit: int = 10) -> list[tuple[str, str]]:
    con = sqlite3.connect(db)
    rows = con.execute(
        "SELECT name, snippet(docs, 1, '[', ']', ' … ', 12) FROM docs WHERE docs MATCH ? ORDER BY rank LIMIT ?",
        (query, limit),
    ).fetchall()
    con.close()
    return rows


def _norm(s: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s.lower()).split())


def gaps(db: Path, expected_csv: Path) -> list[dict]:
    con = sqlite3.connect(db)
    docs = [(name, _norm(body), _norm(name)) for name, body in con.execute("SELECT name, body FROM docs")]
    con.close()
    with expected_csv.open(newline="") as f:
        expected = list(csv.DictReader(f))
    out = []
    for e in expected:
        alts = [_norm(a) for a in e["match_terms"].split("|")]

        def hit(text: str) -> bool:
            return any(all(w in text.split() for w in alt.split()) for alt in alts)

        by_content = [n for n, body, _ in docs if hit(body)]
        by_name_only = [n for n, body, nm in docs if hit(nm) and not hit(body)]
        status = "received" if by_content else "MISSING"
        out.append({"category": e["category"], "document": e["document"], "required_by": e["required_by"],
                    "status": status, "found_in": by_content, "name_not_supported": by_name_only})
    return out


def render_gaps(rows: list[dict]) -> str:
    missing = sum(r["status"] == "MISSING" for r in rows)
    lines = [f"## Closeout gap check — {len(rows)} expected, {missing} missing", "",
             "| Category | Document | Required by | Status | Evidence |", "|---|---|---|---|---|"]
    for r in rows:
        ev = ", ".join(r["found_in"]) or "—"
        if r["name_not_supported"]:
            ev += " · name not supported by content: " + ", ".join(r["name_not_supported"])
        lines.append(f"| {r['category']} | {r['document']} | {r['required_by']} | {r['status']} | {ev} |")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("folder", type=Path); b.add_argument("db", type=Path)
    s = sub.add_parser("search"); s.add_argument("db", type=Path); s.add_argument("query")
    g = sub.add_parser("gaps"); g.add_argument("db", type=Path); g.add_argument("expected", type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "build":
        print(f"indexed {build(a.folder, a.db)} document(s) into {a.db.name}")
    elif a.cmd == "search":
        for name, snip in search(a.db, a.query):
            print(f"- {name}: {snip}")
    else:
        print(render_gaps(gaps(a.db, a.expected)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
