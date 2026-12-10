#!/usr/bin/env python3
# Copyright 2026 David Ta
# SPDX-License-Identifier: Apache-2.0
"""Banned-topic scan: some subjects stay out of this repo entirely.

Some topics and names are excluded from the portfolio by policy. The term
list is private: it is never committed, because a published list (even a
hashed one) tells a reader what is being hidden. The scanner finds it, in
order, from --rules, the CONDO_FM_BANNED_TOPICS environment variable, or
`git config condo-fm.banned-topics`. In CI the list comes from a repository
secret. One term per line; lines starting with # are comments.

Text is lowercased, punctuation is folded to spaces, and every 1-3 word
n-gram is compared against the terms. Scans the work tree by default, every
blob and commit message in history with --all-history, or explicit files
with --paths. PDFs are scanned through pdftotext.

Exit status: 0 clean (or skipped because no list was found and
--require-rules was not given), 1 hits, 2 required list missing.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from redact_scan import RASTER_EXT, BINARY_SKIP_EXT, pdf_text, worktree_files, _git  # noqa: E402

HERE = Path(__file__).resolve().parent
MAX_N = 3


def _norm(s: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s.lower()).split())


def find_rules(repo: Path, explicit: Path | None) -> Path | None:
    if explicit:
        return explicit
    env = os.environ.get("CONDO_FM_BANNED_TOPICS")
    if env:
        return Path(env).expanduser()
    try:
        cfg = subprocess.run(["git", "-C", str(repo), "config", "--get", "condo-fm.banned-topics"],
                             capture_output=True, text=True).stdout.strip()
    except OSError:
        cfg = ""
    return Path(cfg).expanduser() if cfg else None


def load_terms(path: Path) -> set[str]:
    terms = set()
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            terms.add(_norm(line))
    return {t for t in terms if t}


def scan_text(text: str, where: str, terms: set[str]) -> list[str]:
    hits = []
    for i, line in enumerate(text.splitlines(), 1):
        toks = _norm(line).split()
        for n in range(1, MAX_N + 1):
            for j in range(len(toks) - n + 1):
                if " ".join(toks[j : j + n]) in terms:
                    # never echo the term itself: logs may be public
                    hits.append(f"{where}:{i}: banned term ({n}-word match at word {j + 1})")
    return hits


def scan_blob(data: bytes, where: str, terms: set[str]) -> list[str]:
    ext = Path(where).suffix.lower()
    if ext in RASTER_EXT or ext in BINARY_SKIP_EXT:
        return []  # raster images are rejected by redact_scan
    if ext == ".pdf" or data[:5] == b"%PDF-":
        text = pdf_text(data) or ""
    else:
        text = data.decode("utf-8", "replace")
    return scan_text(text, where, terms)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", default=HERE.parent, type=Path)
    ap.add_argument("--rules", type=Path, help="private term list (one per line)")
    ap.add_argument("--require-rules", action="store_true", help="fail if no term list is found")
    ap.add_argument("--all-history", action="store_true")
    ap.add_argument("--paths", nargs="+", type=Path)
    a = ap.parse_args(argv)

    rules = find_rules(a.repo, a.rules)
    if not rules or not rules.is_file():
        msg = "no private term list found (set CONDO_FM_BANNED_TOPICS or git config condo-fm.banned-topics)"
        if a.require_rules:
            print(f"banned-topic-scan FAIL: {msg}")
            return 2
        print(f"banned-topic-scan SKIP: {msg}")
        return 0
    terms = load_terms(rules)

    hits: list[str] = []
    if a.paths:
        for p in a.paths:
            hits += scan_blob(p.read_bytes(), str(p), terms)
        scope = f"{len(a.paths)} path(s)"
    elif a.all_history:
        seen: set[str] = set()
        revs = _git(a.repo, "rev-list", "--all").decode().split()
        for rev in revs:
            msg = _git(a.repo, "show", "-s", "--format=%an %ae %cn %ce%n%B", rev).decode("utf-8", "replace")
            hits += scan_text(msg, f"commit {rev[:10]}", terms)
            for entry in _git(a.repo, "ls-tree", "-r", "-z", rev).decode().split("\0"):
                if not entry:
                    continue
                info, path = entry.split("\t", 1)
                _m, kind, sha = info.split()
                if kind != "blob" or sha in seen:
                    continue
                seen.add(sha)
                hits += scan_text(path, f"{rev[:10]}@path", terms)
                hits += scan_blob(_git(a.repo, "cat-file", "-p", sha), f"{rev[:10]}@{path}", terms)
        scope = f"all history ({len(revs)} commit(s))"
    else:
        files = worktree_files(a.repo)
        for p in files:
            rel = str(p.relative_to(a.repo))
            hits += scan_text(rel, f"{rel}@path", terms)
            hits += scan_blob(p.read_bytes(), rel, terms)
        scope = f"work tree ({len(files)} file(s))"

    for h in hits:
        print(h)
    print(f"banned-topic-scan {'FAIL' if hits else 'PASS'}: {len(hits)} hit(s) in {scope}; "
          f"{len(terms)} private term(s)")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
