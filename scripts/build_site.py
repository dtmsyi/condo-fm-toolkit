#!/usr/bin/env python3
# Copyright 2026 David Ta
# SPDX-License-Identifier: Apache-2.0
"""Build the GitHub Pages site in docs/ and one-page PDFs in docs/pdf/.

Needs pandoc (markdown → HTML) and WeasyPrint (HTML → PDF). The built files
are committed; CI does not rebuild them.

  python3 scripts/build_site.py          build everything
  python3 scripts/build_site.py --check  build, then verify each PDF is one page
"""
from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
CASES = sorted((ROOT / "case-studies").glob("*.md"))
NAV = [("index.html", "Home"), ("plugin-tour.html", "Plugin tour"), ("spec-vs-fork.html", "Spec vs fork")]


def md_to_html(md: str) -> str:
    out = subprocess.run(["pandoc", "-f", "gfm", "-t", "html5"], input=md, capture_output=True, text=True, check=True)
    return out.stdout


def fix_links(body: str) -> str:
    body = re.sub(r'href="\.\./skills/([\w-]+)/SKILL\.md"', r'href="../plugin-tour.html#\1"', body)
    body = re.sub(r'href="skills/([\w-]+)/SKILL\.md"', r'href="plugin-tour.html#\1"', body)
    return body


def page(title: str, body: str, depth: int = 0, print_mode: bool = False) -> str:
    up = "../" * depth
    nav = " · ".join(f'<a href="{up}{href}">{label}</a>' for href, label in NAV)
    css = f"{up}assets/style.css"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="author" content="David Ta">
<title>{html.escape(title)} — condo-fm-toolkit</title>
<link rel="stylesheet" href="{css}"></head>
<body class="{'print' if print_mode else 'web'}">
<header><a class="brand" href="{up}index.html">condo-fm-toolkit</a><nav>{nav}</nav></header>
<main>
{body}
</main>
<footer>Facilities Manager, boutique luxury condominium, Pacific Northwest · Apache-2.0 · Example data is fictional.</footer>
</body></html>
"""


def build_cases() -> list[tuple[str, str, Path]]:
    (DOCS / "case-studies").mkdir(parents=True, exist_ok=True)
    built = []
    for md in CASES:
        text = md.read_text()
        title = text.splitlines()[0].lstrip("# ").strip()
        body = fix_links(md_to_html(text))
        out = DOCS / "case-studies" / (md.stem + ".html")
        out.write_text(page(title, body, depth=1))
        built.append((md.stem, title, out))
    return built


def build_pdfs(cases: list[tuple[str, str, Path]]) -> list[Path]:
    (DOCS / "pdf").mkdir(parents=True, exist_ok=True)
    tmp = DOCS / "case-studies" / "_print"
    tmp.mkdir(exist_ok=True)
    pdfs = []
    try:
        for stem, title, _ in cases:
            body = fix_links(md_to_html((ROOT / "case-studies" / f"{stem}.md").read_text()))
            src = tmp / f"{stem}.html"
            # WeasyPrint turns relative links into local-file URLs that expose the
            # build machine's paths. Keep https links; unwrap the rest to text.
            doc = page(title, body, depth=2, print_mode=True)
            doc = re.sub(r'<a\s+href="(?!https://)[^"]*"[^>]*>(.*?)</a>', r"\1", doc, flags=re.S)
            src.write_text(doc)
            out = DOCS / "pdf" / f"{stem}.pdf"
            subprocess.run(["weasyprint", "-q", str(src), str(out)], check=True)
            pdfs.append(out)
    finally:
        shutil.rmtree(tmp)
    return pdfs


def build_pages(cases) -> None:
    sys.path.insert(0, str(ROOT / "scripts"))
    from gen_readme_table import render_table  # noqa: E402
    from conformance_check import frontmatter  # noqa: E402

    case_list = "\n".join(
        f'<li><a href="case-studies/{s}.html">{html.escape(t)}</a> · <a href="pdf/{s}.pdf">PDF</a></li>' for s, t, _ in cases)
    index = (DOCS / "_index.md").read_text()
    body = md_to_html(index).replace("<p>{{CASE_STUDIES}}</p>", f"<ul>{case_list}</ul>")
    (DOCS / "index.html").write_text(page("Home", fix_links(body)))

    tour = ["# Plugin tour", "", (DOCS / "_tour-intro.md").read_text(), "", render_table(), ""]
    for p in sorted((ROOT / "skills").glob("*/SKILL.md")):
        fm, _ = frontmatter(p.read_text())
        name = p.parent.name
        hint = fm.get("argument-hint", "")
        tour += [f'<h2 id="{name}">{name}</h2>', "", fm.get("description", ""), ""]
        if hint:
            tour += [f"Usage: `/{name} {hint}`", ""]
    (DOCS / "plugin-tour.html").write_text(page("Plugin tour", fix_links(md_to_html("\n".join(tour)))))

    svf = (DOCS / "spec-vs-fork.md").read_text()
    (DOCS / "spec-vs-fork.html").write_text(page("Spec vs fork", fix_links(md_to_html(svf))))


def pdf_pages(p: Path) -> int:
    out = subprocess.run(["pdfinfo", str(p)], capture_output=True, text=True).stdout
    m = re.search(r"^Pages:\s+(\d+)", out, re.M)
    return int(m.group(1)) if m else -1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    for tool in ("pandoc", "weasyprint"):
        if not shutil.which(tool):
            print(f"build_site: {tool} not installed", file=sys.stderr)
            return 2
    cases = build_cases()
    build_pages(cases)
    pdfs = build_pdfs(cases)
    print(f"built {len(cases)} case-study page(s), 3 site page(s), {len(pdfs)} PDF(s)")
    if a.check:
        bad = [(p.name, n) for p in pdfs if (n := pdf_pages(p)) != 1]
        for name, n in bad:
            print(f"build_site: {name} has {n} pages (want 1)")
        print(f"pdf-check {'FAIL' if bad else 'PASS'}: {len(pdfs) - len(bad)}/{len(pdfs)} one-page PDFs")
        return 1 if bad else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
