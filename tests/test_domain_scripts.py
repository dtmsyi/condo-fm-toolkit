# Copyright 2026 David Ta
# SPDX-License-Identifier: Apache-2.0
"""Tests for the four plugin scripts, run against examples/."""
import json
from pathlib import Path

import closeout_index as ci
import coverage_takeoff as ct
import labor_hours_check as lh
import spec_integrity_scan as sis

EX = Path(__file__).resolve().parent.parent / "examples"


# ---- labor_hours_check

def test_required_hours_math():
    assets = [{"asset_type": "fan-coil", "qty": "10", "asset_id": "x", "pm_contract": "hvac"}]
    tasks = [{"asset_type": "fan-coil", "minutes_per_unit": "30", "times_per_year": "4"}]
    hours, unplanned = lh.required_hours(assets, tasks)
    assert hours == {"fan-coil": 20.0} and unplanned == []


def test_undersized_bid_and_scope_gap_flagged():
    assets = [a for a in lh.read_csv(EX / "building/asset-register.csv") if a["system"] == "HVAC"]
    hours, _ = lh.required_hours(assets, lh.read_csv(EX / "building/task-library.csv"))
    res = {r["vendor"].split()[0]: r for r in lh.check_bids(hours, lh.read_csv(EX / "bids/bids.csv"), 0.8)}
    assert any("of what its own scope needs" in f for f in res["Vellumoak"]["flags"])
    assert "garage-exhaust-fan" in res["Fallowmere"]["missing_asset_types"]
    assert res["Kestrelwood"]["flags"] == []


def test_uncontracted_assets_listed():
    assert any(x.startswith("sump-pump") for x in lh.uncontracted(lh.read_csv(EX / "building/asset-register.csv")))


def test_unplanned_asset_types():
    assets = [{"asset_type": "mystery-box", "qty": "1", "asset_id": "M1"}]
    _, unplanned = lh.required_hours(assets, [])
    assert unplanned == ["mystery-box"]


# ---- coverage_takeoff

def test_parking_excluded_and_threshold_strict():
    config = json.loads((EX / "config/wa-cbps.json").read_text())
    spaces = [{"use": "residential", "area_sqft": "20000"}, {"use": "parking", "area_sqft": "9000"}]
    r = ct.takeoff(spaces, config)
    assert r["counted_sqft"] == 20000 and r["excluded_sqft"] == 9000
    assert r["likely_covered"] is False  # "more than" the threshold


def test_example_building_screens_near_threshold():
    import csv
    with (EX / "area/spaces.csv").open() as f:
        r = ct.takeoff(list(csv.DictReader(f)), json.loads((EX / "config/wa-cbps.json").read_text()))
    out = ct.render(r, {"exclude_uses": ["parking"], "jurisdiction": "x"}, 28400)
    assert "Within 10% of the threshold" in out


# ---- spec_integrity_scan

def test_seeded_spec_defects_found():
    secs = sis.load_sections(EX / "closeout/specs")
    kinds = {f["kind"] for f in sis.scan(secs, 2010)}
    assert kinds == {"placeholder", "missing-ref", "conflict", "old-standard", "or-equal"}


def test_clean_section_has_no_findings(tmp_path):
    (tmp_path / "a.txt").write_text("SECTION 01 00 00 - TEST\nA. Airflow tolerance: 10 percent.\nEND\n")
    assert sis.scan(sis.load_sections(tmp_path), 2010) == []


# ---- closeout_index

def test_index_search_and_gaps(tmp_path):
    db = tmp_path / "c.db"
    assert ci.build(EX / "closeout/received", db) == 6
    assert ci.search(db, "warranty")
    rows = {r["document"]: r for r in ci.gaps(db, EX / "closeout/expected-documents.csv")}
    tab = rows["Testing adjusting and balancing (TAB) report"]
    assert tab["status"] == "MISSING"
    assert tab["name_not_supported"] == ["TAB-report-final.txt"]  # filenames lie
    assert rows["Roofing manufacturer warranty"]["status"] == "received"
    assert rows["Commissioning (Cx) final report"]["status"] == "MISSING"
