#!/usr/bin/env python3
# Copyright 2026 David Ta
# SPDX-License-Identifier: Apache-2.0
"""Floor-area takeoff against a building-performance-standard threshold.

Some energy laws cover a building only above a floor-area threshold, and they
define "gross floor area" in their own way (often excluding parking). A
county assessor's figure usually counts everything. This script totals a
space list the way the jurisdiction config says, compares the result with the
threshold, and shows how far an assessor figure is from it.

Usage:
  coverage_takeoff.py --spaces examples/area/spaces.csv \
      --config examples/config/wa-cbps.json [--assessor-sqft 28400]

The result is a screening estimate to take to the program office, not a
determination.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path


def takeoff(spaces: list[dict], config: dict) -> dict:
    excluded_uses = {u.lower() for u in config.get("exclude_uses", [])}
    counted = excluded = 0.0
    by_use: dict[str, float] = {}
    for s in spaces:
        area = float(s["area_sqft"])
        use = s["use"].strip().lower()
        by_use[use] = by_use.get(use, 0.0) + area
        if use in excluded_uses:
            excluded += area
        else:
            counted += area
    threshold = float(config["threshold_sqft"])
    if config.get("covered_if", "greater_than") == "greater_than":
        covered = counted > threshold
    else:
        covered = counted >= threshold
    return {"counted_sqft": counted, "excluded_sqft": excluded, "total_sqft": counted + excluded,
            "threshold_sqft": threshold, "margin_sqft": counted - threshold, "likely_covered": covered,
            "by_use": by_use}


def render(r: dict, config: dict, assessor: float | None) -> str:
    lines = [f"## Coverage takeoff — {config.get('jurisdiction', 'jurisdiction')}", "",
             "| Use | Area (sq ft) | Counted? |", "|---|---|---|"]
    excl = {u.lower() for u in config.get("exclude_uses", [])}
    for use, area in sorted(r["by_use"].items()):
        lines.append(f"| {use} | {area:,.0f} | {'no' if use in excl else 'yes'} |")
    lines += ["", f"- Counted gross floor area: **{r['counted_sqft']:,.0f} sq ft**",
              f"- Threshold: {r['threshold_sqft']:,.0f} sq ft → margin {r['margin_sqft']:+,.0f} sq ft",
              f"- Screening result: **{'likely covered' if r['likely_covered'] else 'likely not covered'}**"]
    if assessor:
        lines.append(f"- Assessor figure {assessor:,.0f} sq ft differs by {assessor - r['counted_sqft']:+,.0f} sq ft "
                     "(assessor totals usually include parking)")
    if abs(r["margin_sqft"]) < 0.1 * r["threshold_sqft"]:
        lines.append("- **Within 10% of the threshold:** confirm areas against drawings before relying on this.")
    lines += ["", f"_{config.get('verify_note', 'Screening estimate only.')}_"]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--spaces", type=Path, required=True)
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--assessor-sqft", type=float)
    a = ap.parse_args(argv)
    with a.spaces.open(newline="") as f:
        spaces = list(csv.DictReader(f))
    config = json.loads(a.config.read_text())
    print(render(takeoff(spaces, config), config, a.assessor_sqft))
    return 0


if __name__ == "__main__":
    sys.exit(main())
