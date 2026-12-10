#!/usr/bin/env python3
# Copyright 2026 David Ta
# SPDX-License-Identifier: Apache-2.0
"""Labor-hours sanity test for preventive-maintenance (PM) bids.

A PM bid quotes a price and (sometimes) an hour count. Neither means much
until you compare it with the work the building actually needs. This script:

1. Builds the required annual hours from an asset register (what you have)
   and a task library (what each asset type needs, how long, how often).
2. For each bid, sums the required hours for the asset types it covers and
   compares that with the hours the vendor proposed.
3. Flags bids that propose fewer hours than their own scope needs, and lists
   asset types the bid leaves out.
4. Flags asset types in the register that no task in the library covers,
   and assets the register says no PM contract services (pm_contract = none).

Use --system to limit the check to one trade (e.g. HVAC) when bids cover
only that trade.

Usage:
  labor_hours_check.py --assets examples/building/asset-register.csv \
      --tasks examples/building/task-library.csv --bids examples/bids/bids.csv --system HVAC
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def uncontracted(assets: list[dict]) -> list[str]:
    return sorted({f"{a['asset_type']} ({a['asset_id']})" for a in assets if a.get("pm_contract", "").strip() == "none"})


def required_hours(assets: list[dict], tasks: list[dict]) -> tuple[dict[str, float], list[str]]:
    qty: dict[str, int] = defaultdict(int)
    for a in assets:
        qty[a["asset_type"]] += int(a["qty"])
    per_type: dict[str, float] = defaultdict(float)
    for t in tasks:
        per_type[t["asset_type"]] += float(t["minutes_per_unit"]) * float(t["times_per_year"]) / 60.0
    hours = {k: round(per_type[k] * n, 1) for k, n in qty.items() if k in per_type}
    unplanned = sorted(k for k in qty if k not in per_type)
    return hours, unplanned


def check_bids(hours: dict[str, float], bids: list[dict], floor: float) -> list[dict]:
    out = []
    for b in bids:
        scope = [s.strip() for s in b["included_asset_types"].split(";") if s.strip()]
        needed = round(sum(hours.get(s, 0.0) for s in scope), 1)
        proposed = float(b["proposed_hours"]) if b.get("proposed_hours") else None
        ratio = round(proposed / needed, 2) if proposed and needed else None
        missing = sorted(k for k in hours if k not in scope)
        flags = []
        if ratio is not None and ratio < floor:
            flags.append(f"proposed hours are {ratio:.0%} of what its own scope needs")
        if proposed is None:
            flags.append("no hours stated")
        if missing:
            flags.append("leaves out: " + ", ".join(missing))
        out.append({"vendor": b["vendor"], "scope_hours_needed": needed, "proposed_hours": proposed,
                    "ratio": ratio, "missing_asset_types": missing, "flags": flags})
    return out


def render(hours: dict[str, float], unplanned: list[str], results: list[dict], no_contract: list[str] = ()) -> str:
    lines = ["## Required annual PM hours by asset type", "", "| Asset type | Hours/yr |", "|---|---|"]
    for k in sorted(hours):
        lines.append(f"| {k} | {hours[k]} |")
    lines.append(f"| **Total** | **{round(sum(hours.values()), 1)}** |")
    if unplanned:
        lines += ["", "**Assets with no PM task in the library:** " + ", ".join(unplanned)]
    if no_contract:
        lines += ["", "**Assets no PM contract services:** " + ", ".join(no_contract)]
    lines += ["", "## Bids against their own scope", "",
              "| Vendor | Hours needed for its scope | Hours proposed | Ratio | Flags |", "|---|---|---|---|---|"]
    for r in results:
        ratio = f"{r['ratio']:.0%}" if r["ratio"] is not None else "—"
        lines.append(f"| {r['vendor']} | {r['scope_hours_needed']} | {r['proposed_hours'] or '—'} | {ratio} | "
                     + ("; ".join(r["flags"]) or "none") + " |")
    lines += ["", "_Method check only. It shows whether hours are plausible; it does not rank vendors._"]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--assets", type=Path, required=True)
    ap.add_argument("--tasks", type=Path, required=True)
    ap.add_argument("--bids", type=Path)
    ap.add_argument("--floor", type=float, default=0.8, help="flag bids below this share of needed hours")
    ap.add_argument("--system", help="only assets whose 'system' column equals this (e.g. HVAC)")
    a = ap.parse_args(argv)
    assets = read_csv(a.assets)
    if a.system:
        assets = [x for x in assets if x.get("system", "").lower() == a.system.lower()]
    hours, unplanned = required_hours(assets, read_csv(a.tasks))
    results = check_bids(hours, read_csv(a.bids), a.floor) if a.bids else []
    print(render(hours, unplanned, results, uncontracted(read_csv(a.assets))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
