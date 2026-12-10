# Copyright 2026 David Ta
# SPDX-License-Identifier: Apache-2.0
"""Tests for scripts/redact_scan.py.

Leak samples are assembled at run time from fragments, so this file never
contains a string the scanner would flag.
"""
import os
import subprocess
from pathlib import Path

import pytest

import redact_scan as rs

PRIVATE_DENYLIST = Path(os.environ.get("CONDO_FM_DENYLIST", "/nonexistent")).expanduser()
PRIVATE_SEEDED = Path(os.environ.get("CONDO_FM_SEEDED", "/nonexistent")).expanduser()


def j(*parts):
    return "".join(parts)


GENERIC_SEEDS = {
    "phone": j("Call (", "206", ") 3", "41-", "7788 today"),
    "phone-dots": j("text 425", ".", "818", ".", "2299"),
    "email": j("write to jane", ".doe@", "realmail", ".com"),
    "jwt": j("ey", "JhbGciOiJIUzI1NiJ9", ".", "eyJzdWIiOiIxMjM0NTY3", ".", "sig"),
    "sb-key": j("sb_", "secret_", "abcDEF123"),
    "api-key": j("s", "k-", "A" * 24),
    "google-doc-url": j("https://docs.", "google.com/document/d/", "1AbCdEfGhIjKlMnOp", "QrStUvWx", "Yz012345/edit"),
    "drive-id": j("file ", "1", "Zq9_xY8wV7uT6sR5qP4oN3mL2kJ1iH0gF"),
    "gmail-hex-id": j("thread ", "1", "8a7b6c5d4e3f2a1"),
    "todoist-id": j("project ", "6g", "Hk2Lm9Np4Qr7St"),
    "local-path": j("/Us", "ers/", "someone/notes"),
    "file-url": j("see fi", "le:///", "tmp/x.html"),
    "tailnet-host": j("box.tail", "9.ts", ".net"),
    "code-near-number": j("the gate ", "code", " is ", "12", "345"),
}


def test_every_generic_seed_is_caught():
    missed = [k for k, line in GENERIC_SEEDS.items() if not rs.scan_text(line, "seed", [])]
    assert missed == [], f"scanner missed: {missed}"
    assert len(GENERIC_SEEDS) >= len(rs.GENERIC_RULES)


def test_each_rule_fires_on_its_own_seed():
    for name, line in GENERIC_SEEDS.items():
        rule = name.split("-dots")[0]
        hits = {f.rule for f in rs.scan_text(line, "seed", [])}
        assert rule in hits, (name, hits)


@pytest.mark.parametrize(
    "clean",
    [
        "Call the front desk at 206-555-0142.",
        "Email board@brennart.example.com or treasurer@example.org.",
        "Co-Authored-By: someone <noreply@anthropic.com>",
        "Version 1.3.0 shipped 2026-09-21; asset VRF-03 serviced.",
        "Run pytest and expect exit code 0.",
    ],
)
def test_fictional_text_is_clean(clean):
    assert rs.scan_text(clean, "clean", []) == []


def test_allow_marker_skips_generic_only(tmp_path):
    deny = tmp_path / "deny.txt"
    deny.write_text("Zebulon Quarry\n")
    rules = rs.load_denylist(str(deny))
    line = j("/Us", "ers/x Zebulon Quarry  # redact-scan: ", "allow-generic")
    hits = rs.scan_text(line, "x", rules)
    assert [f.layer for f in hits] == ["denylist"]


def test_denylist_variants(tmp_path):
    deny = tmp_path / "deny.txt"
    deny.write_text("# comment\nZebulon Quarry\nre:\\bzeb\\s*(?:-|and)\\s*quarry\\b\n")
    rules = rs.load_denylist(str(deny))
    for text in ["zebulon  quarry", "ZEBULON-QUARRY", "Zeb-Quarry", "zeb and quarry", "ZEB - QUARRY"]:
        assert rs.scan_text(text, "x", rules), text
    assert not rs.scan_text("zebulonquarryish", "x", rules)


def test_raster_images_rejected(tmp_path):
    png = tmp_path / "shot.png"
    png.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\0" * 16)
    assert rs.main(["--paths", str(png), "-q"]) == 1


def test_history_mode_finds_removed_leak(tmp_path):
    repo = tmp_path / "r"
    repo.mkdir()
    g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True)
    g("init", "-q")
    g("config", "user.name", "Test")
    g("config", "user.email", "test@example.com")
    (repo / "a.txt").write_text(GENERIC_SEEDS["email"] + "\n")
    g("add", ".")
    g("commit", "-qm", "add")
    (repo / "a.txt").write_text("clean now\n")
    g("commit", "-qam", "scrub")
    assert rs.main(["--repo", str(repo), "-q"]) == 0  # work tree is clean
    assert rs.main(["--repo", str(repo), "--all-history", "-q"]) == 1  # history is not


def test_history_mode_checks_author_identity(tmp_path):
    repo = tmp_path / "r"
    repo.mkdir()
    g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True)
    g("init", "-q")
    g("config", "user.name", "Test")
    g("config", "user.email", j("me@", "personalmail", ".com"))
    (repo / "a.txt").write_text("fine\n")
    g("add", ".")
    g("commit", "-qm", "x")
    assert rs.main(["--repo", str(repo), "--all-history", "-q"]) == 1


@pytest.mark.skipif(not (PRIVATE_DENYLIST.is_file() and PRIVATE_SEEDED.is_file()),
                    reason="private denylist/seeded file only exist on the author's machine")
def test_private_seeded_file_caught_100_percent():
    rules = rs.load_denylist(str(PRIVATE_DENYLIST))
    lines = [l for l in PRIVATE_SEEDED.read_text().splitlines() if l.strip() and not l.startswith("#")]
    missed = [i for i, l in enumerate(lines, 1) if not rs.scan_text(l, "seed", rules)]
    assert lines and missed == [], f"{len(missed)}/{len(lines)} seeded lines missed (line numbers {missed})"


def test_pdf_link_targets_are_scanned():
    # pdftotext never prints link targets; a local file link must still be caught
    fake = b"%PDF-1.4\n1 0 obj << /A << /S /URI /URI (" + j("fi", "le:///", "x/y.html").encode() + b") >> >>\nendobj\n"
    hits = rs.scan_blob(fake, "doc.pdf", [])
    assert any(f.rule == "file-url" for f in hits), hits
