---
name: maintenance-plan
description: Plan preventive maintenance against the building's real asset load — required hours versus contracted vendor hours, assets no contract covers, and a no-backlog PM calendar. Use when setting up or renewing PM contracts, when quiet items keep dropping off, or when deciding whether the contracted hours fit the building.
argument-hint: "[--system <trade>] [asset register]"
---
<!-- Adapted from anthropics/knowledge-work-plugins operations/skills/capacity-plan (commit c71b6f3082b1), licensed Apache-2.0. Modified by David Ta, 2026: renamed maintenance-plan; people capacity reframed as asset load against contracted vendor hours, plus PM coverage gaps. See NOTICE and SPEC-MAPPING.md. -->

# /maintenance-plan

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../../CONNECTORS.md).

> **Hard rule: draft only.** Scheduling requests to vendors are drafted, never sent.

Capacity planning for a building: does the maintenance the building needs fit the hours the contracts buy, and is every asset somebody's job?

## Usage

```
/maintenance-plan $ARGUMENTS
```

## What I Need From You

- **Asset register**: `examples/building/asset-register.csv` (asset, type, quantity, PM contract, source, confidence)
- **Task library**: minutes and frequency per asset type (`examples/building/task-library.csv`)
- **Contracts**: hours or visits each PM contract buys
- **Current schedule**: `examples/maintenance/pm-schedule.md`

## Planning Dimensions

### Asset Load
- Required hours = quantity × minutes per task × times per year, summed by type
- `python3 "${CLAUDE_PLUGIN_ROOT}"/scripts/labor_hours_check.py --assets <register> --tasks <library> [--system HVAC]`

### Contracted Hours
- Hours each contract buys versus the hours its scope needs
- Unit-entry time is real time: count it in the task minutes

### Coverage Gaps
- Assets in the register that no contract services (`pm_contract = none`)
- Asset types with no task in the library — nobody has planned how to maintain them

### Budget
- PM contract cost belongs in the operating budget; replacements belong in `/capex-reserve`

## No-Backlog Rule

- Every recurring item has a month, an owner and an evidence location
- A missed item is moved to a new month with a reason, never silently dropped
- Review the schedule monthly; anything unassigned is a finding

## Output

```markdown
## Maintenance Plan: [Building] — [Year]

### Asset Load
| Asset type | Qty | Hours/yr needed | Contract | Hours/yr bought |
|-----------|-----|-----------------|----------|-----------------|

### Coverage Summary
- Needed: [N] h/yr | Bought: [N] h/yr | Ratio: [x%]
- Assets no contract covers: [list]
- Asset types with no planned task: [list]

### PM Calendar
| Item | Frequency | Months | Owner | Evidence |
|------|-----------|--------|-------|----------|

### Bottlenecks
- [Unit-entry days, specialty vendors, seasonal limits]

### Recommendations
- [Assign owner / add to contract / add task] — options for the board where money is involved

### Scenarios
| Scenario | Hours/yr | Effect |
|----------|----------|--------|
| Current contracts | | |
| Add uncovered assets to HVAC contract | | |

Review and send manually — I have not sent this.
```

## If Connectors Available

If **~~CMMS** is connected:
- Pull the asset list and last service dates; write the PM calendar back as unassigned draft work orders that notify no one, for a person to assign

If **~~spreadsheet** is connected:
- Keep the asset register and task library in a shared sheet

If **~~calendar** is connected:
- Put PM months on your own calendar as reminders (no attendees)

## Tips

1. **Source and confidence per row** — "From the O&M, high" beats a number nobody can trace.
2. **Watch the quiet assets** — Sump pumps, branch controllers and dampers rarely complain until they fail.
3. **Hours, then price** — Decide what the building needs before comparing what vendors charge.
