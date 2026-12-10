# Copyright 2026 David Ta
# SPDX-License-Identifier: Apache-2.0
"""The term list is private, so these tests use a synthetic one."""
import os
from pathlib import Path

import pytest

import banned_topic_scan as bt

PRIVATE_RULES = os.environ.get("CONDO_FM_BANNED_TOPICS")


@pytest.fixture
def rules(tmp_path):
    p = tmp_path / "terms.txt"
    p.write_text("# synthetic terms\nwidget door\nzorblax corp\nquux\n")
    return p


def test_terms_match_ngrams_case_and_punctuation(rules):
    terms = bt.load_terms(rules)
    assert bt.scan_text("The Widget-Door was open", "x", terms)
    assert bt.scan_text("Called ZORBLAX  Corp.", "x", terms)
    assert bt.scan_text("a quux appeared", "x", terms)
    assert not bt.scan_text("a widget and a door", "x", terms)


def test_hit_lines_never_echo_the_term(rules):
    hits = bt.scan_text("zorblax corp", "x", bt.load_terms(rules))
    assert hits and all("zorblax" not in h for h in hits)


def test_missing_list_skips_or_fails(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("CONDO_FM_BANNED_TOPICS", raising=False)
    missing = tmp_path / "nope.txt"
    assert bt.main(["--repo", str(tmp_path), "--rules", str(missing)]) == 0
    assert "SKIP" in capsys.readouterr().out
    assert bt.main(["--repo", str(tmp_path), "--rules", str(missing), "--require-rules"]) == 2


def test_paths_mode_flags_a_file(tmp_path, rules):
    f = tmp_path / "note.md"
    f.write_text("nothing here\nwe met zorblax corp today\n")
    assert bt.main(["--rules", str(rules), "--paths", str(f)]) == 1


def test_no_term_list_is_committed():
    repo = Path(__file__).resolve().parent.parent
    assert not (repo / "scripts" / "banned_topics.json").exists()


@pytest.mark.skipif(not PRIVATE_RULES or not Path(PRIVATE_RULES).is_file(),
                    reason="private term list not available")
def test_clean_condo_text_passes_private_list():
    terms = bt.load_terms(Path(PRIVATE_RULES))
    text = "Schedule the backflow test and renew the elevator annual certificate."
    assert bt.scan_text(text, "x", terms) == []
