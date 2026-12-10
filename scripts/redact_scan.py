#!/usr/bin/env python3
# Copyright 2026 David Ta
# SPDX-License-Identifier: Apache-2.0
"""Two-layer redaction scanner for this repository.

Layer 1 (generic, public, runs in CI): pattern rules for things that must
never appear in a public portfolio repo — phone numbers, personal email
addresses, tokens, cloud document IDs, local machine paths, tailnet hostnames. Personal domains and
hostnames belong in the private denylist.

Layer 2 (denylist, private, runs in the local pre-push hook): a list of real
names, domains, addresses and identifiers kept OUTSIDE the repo and passed
with --denylist (or the CONDO_FM_DENYLIST environment variable). The list is
never committed, because it is itself sensitive.

Scope:
  default          tracked + untracked (not ignored) files in the work tree
  --all-history    every blob reachable from any ref, plus every commit
                   message and author/committer identity
  --paths P...     only the given files (used by tests)

PDFs are scanned through `pdftotext` (text and metadata). Raster images are
rejected outright: diagrams in this repo are SVG, and a raster image of a
real document is the easiest way to leak one.

Exit status: 0 clean, 1 findings, 2 usage error.

A line containing the marker  redact-scan: allow-generic  skips layer 1 for
that line only (used where the scanner's own rules are written down). The
denylist layer has no bypass.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

ALLOW_MARKER = "redact-scan: " + "allow-generic"

# Fictional-use ranges and documentation domains that are always allowed.
SAFE_EMAIL_DOMAINS = re.compile(
    r"(?:^|\.)(?:example\.(?:com|org|net)|example|test|invalid|localhost)$"
    r"|^users\.noreply\.github\.com$|^anthropic\.com$",
    re.I,
)
FICTIONAL_PHONE = re.compile(r"555[-. ]?01\d\d")

RASTER_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".heic", ".heif", ".tif", ".tiff", ".bmp"}
BINARY_SKIP_EXT = {".ico", ".woff", ".woff2", ".ttf", ".otf", ".zip", ".gz", ".sqlite", ".db"}


@dataclass(frozen=True)
class Rule:
    name: str
    pattern: re.Pattern


def _r(name: str, rx: str, flags: int = 0) -> Rule:
    return Rule(name, re.compile(rx, flags))


GENERIC_RULES: list[Rule] = [  # redact-scan: allow-generic
    _r("phone", r"(?<![\w.])(?:\+?1[-. ]?)?\(?\b[2-9]\d{2}\)?[-. ]\d{3}[-. ]\d{4}\b"),
    _r("email", r"\b[\w.+-]+@([\w-]+(?:\.[\w-]+)+)\b"),
    _r("jwt", r"\beyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]*"),
    _r("sb-key", r"\bsb_(?:publishable|secret)_[\w-]+", re.I),
    _r("api-key", r"\b(?:sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|xox[abpr]-[\w-]{10,}|AKIA[0-9A-Z]{16})\b"),
    _r("google-doc-url", r"docs\.google\.com/\S+/d/[\w-]{20,}|drive\.google\.com/\S*(?:/d/|id=)[\w-]{20,}"),
    _r("drive-id", r"(?<![\w-])1[A-Za-z0-9_-]{32,43}(?![\w-])"),
    _r("gmail-hex-id", r"(?<![\w-])1[0-9a-f]{15}(?![\w-])"),
    _r("todoist-id", r"(?<![\w-])(?=[A-Za-z0-9]{16}(?![\w-]))(?=[A-Za-z0-9]*[a-z])(?=[A-Za-z0-9]*[A-Z])(?=[A-Za-z0-9]*\d)[A-Za-z0-9]{16}"),
    _r("local-path", r"/Users/|/home/[a-z]"),  # redact-scan: allow-generic
    _r("file-url", r"\bfile:/{2,3}", re.I),  # redact-scan: allow-generic
    _r("tailnet-host", r"\.ts\.net\b", re.I),
    _r("code-near-number", r"\b(?:code|pin|passcode|combo)\b[^\n]{0,20}?\b\d{4,6}\b|\b\d{4,6}\b[^\n]{0,12}?\b(?:code|pin|passcode)\b", re.I),
]


@dataclass
class Finding:
    where: str
    line: int
    layer: str
    rule: str
    excerpt: str

    def __str__(self) -> str:
        return f"{self.where}:{self.line}: [{self.layer}:{self.rule}] {self.excerpt}"


# ---------------------------------------------------------------- denylist

def _term_to_regex(term: str) -> re.Pattern:
    if term.startswith("re:"):
        return re.compile(term[3:], re.I)
    parts = [re.escape(p) for p in re.split(r"\s+", term.strip()) if p]
    body = r"[\s_-]*".join(parts) if len(parts) > 1 else parts[0]
    left = r"(?<![A-Za-z0-9])" if term[0].isalnum() else ""
    right = r"(?![A-Za-z0-9])" if term[-1].isalnum() else ""
    return re.compile(left + body + right, re.I)


def load_denylist(path: str | None) -> list[Rule]:
    if not path:
        return []
    p = Path(path).expanduser()
    if not p.is_file():
        raise SystemExit(f"denylist not found: {p}")
    rules = []
    for raw in p.read_text(encoding="utf-8").splitlines():
        term = raw.strip()
        if not term or term.startswith("#"):
            continue
        rules.append(Rule(f"denylist#{len(rules) + 1}", _term_to_regex(term)))
    return rules


# ---------------------------------------------------------------- scanning

def _mask(s: str) -> str:
    """Show enough of a hit to find it, not enough to re-leak it in CI logs."""
    s = s.strip()
    if len(s) <= 4:
        return s[0] + "*" * (len(s) - 1)
    return s[:2] + "*" * (len(s) - 4) + s[-2:]


def scan_text(text: str, where: str, deny: list[Rule], generic: bool = True) -> list[Finding]:
    out: list[Finding] = []
    for i, line in enumerate(text.splitlines(), 1):
        if generic and ALLOW_MARKER not in line:
            for rule in GENERIC_RULES:
                for m in rule.pattern.finditer(line):
                    if rule.name == "email" and SAFE_EMAIL_DOMAINS.search(m.group(1)):
                        continue
                    if rule.name == "phone" and FICTIONAL_PHONE.search(m.group(0)):
                        continue
                    out.append(Finding(where, i, "generic", rule.name, _mask(m.group(0))))
        for rule in deny:
            for m in rule.pattern.finditer(line):
                out.append(Finding(where, i, "denylist", rule.name, _mask(m.group(0))))
    return out


def pdf_text(data: bytes) -> str | None:
    exe = shutil.which("pdftotext")
    if not exe:
        return None
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(data)
        f.flush()
        text = subprocess.run([exe, "-q", f.name, "-"], capture_output=True).stdout.decode("utf-8", "replace")
        info = shutil.which("pdfinfo")
        if info:
            text += "\n" + subprocess.run([info, f.name], capture_output=True).stdout.decode("utf-8", "replace")
            # link targets are not page text; pdftotext never shows them
            text += "\n" + subprocess.run([info, "-url", f.name], capture_output=True).stdout.decode("utf-8", "replace")
    # raw fallback for link targets in uncompressed objects
    text += "\n" + "\n".join(m.decode("latin-1") for m in re.findall(rb"/URI\s*\(([^)]*)\)", data))
    return text


def scan_blob(data: bytes, where: str, deny: list[Rule]) -> list[Finding]:
    ext = Path(where.split("@")[-1] if "@" in where else where).suffix.lower()
    if ext in RASTER_EXT:
        return [Finding(where, 0, "policy", "raster-image", "raster images are not allowed; use SVG")]
    if ext in BINARY_SKIP_EXT:
        return []
    if ext == ".pdf" or data[:5] == b"%PDF-":
        text = pdf_text(data)
        if text is None:
            return [Finding(where, 0, "policy", "pdf-unscanned", "pdftotext not installed; cannot scan PDF")]
        return scan_text(text, where, deny)
    if b"\x00" in data[:8192]:
        return [Finding(where, 0, "policy", "unknown-binary", "binary file of unknown type")]
    return scan_text(data.decode("utf-8", "replace"), where, deny)


def _git(repo: Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True).stdout


def worktree_files(repo: Path) -> list[Path]:
    raw = _git(repo, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    return [repo / p for p in raw.decode().split("\0") if p and (repo / p).is_file()]


def scan_history(repo: Path, deny: list[Rule]) -> list[Finding]:
    out: list[Finding] = []
    revs = _git(repo, "rev-list", "--all").decode().split()
    seen: set[str] = set()
    for rev in revs:
        meta = _git(repo, "show", "-s", "--format=%an <%ae>%n%cn <%ce>%n%B", rev).decode("utf-8", "replace")
        out += scan_text(meta, f"commit {rev[:10]}", deny)
        for entry in _git(repo, "ls-tree", "-r", "-z", rev).decode().split("\0"):
            if not entry:
                continue
            info, path = entry.split("\t", 1)
            _mode, kind, sha = info.split()
            if kind != "blob" or sha in seen:
                continue
            seen.add(sha)
            data = _git(repo, "cat-file", "-p", sha)
            out += scan_blob(data, f"{rev[:10]}@{path}", deny)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", default=Path(__file__).resolve().parent.parent, type=Path)
    ap.add_argument("--denylist", default=os.environ.get("CONDO_FM_DENYLIST"))
    ap.add_argument("--all-history", action="store_true")
    ap.add_argument("--require-denylist", action="store_true", help="fail if no denylist is given")
    ap.add_argument("--paths", nargs="+", type=Path)
    ap.add_argument("-q", "--quiet", action="store_true")
    a = ap.parse_args(argv)

    if a.require_denylist and not a.denylist:
        print("redact-scan: --require-denylist set but no denylist given", file=sys.stderr)
        return 2
    deny = load_denylist(a.denylist)

    findings: list[Finding] = []
    if a.paths:
        for p in a.paths:
            findings += scan_blob(p.read_bytes(), str(p), deny)
        scope = f"{len(a.paths)} path(s)"
    elif a.all_history:
        findings = scan_history(a.repo, deny)
        n = len(_git(a.repo, "rev-list", "--all").split())
        scope = f"all history ({n} commit(s))"
    else:
        files = worktree_files(a.repo)
        for p in files:
            findings += scan_blob(p.read_bytes(), str(p.relative_to(a.repo)), deny)
        scope = f"work tree ({len(files)} file(s))"

    layers = "generic+denylist" if deny else "generic only"
    if not a.quiet:
        for f in findings:
            print(f)
    status = "FAIL" if findings else "PASS"
    print(f"redact-scan {status}: {len(findings)} finding(s) in {scope}; layers: {layers} ({len(deny)} denylist rules)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
