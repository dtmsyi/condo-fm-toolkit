---
name: compliance-tracking
description: Build and maintain a building compliance calendar — inspections, certifications, tests, warranty clocks, vendor insurance expiries, and energy-law coverage checks. Use when setting up the year's obligations, when a notice arrives, when checking what is overdue, or when testing whether a building-performance law applies.
argument-hint: "[calendar | gaps | coverage <spaces.csv> <config.json>]"
---
<!-- Adapted from anthropics/knowledge-work-plugins operations/skills/compliance-tracking (commit c71b6f3082b1), licensed Apache-2.0. Modified by David Ta, 2026: promoted from a knowledge skill to a command skill and rewritten for building obligations. See NOTICE and SPEC-MAPPING.md. -->

# /compliance-tracking

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../../CONNECTORS.md).

> **Hard rule: draft only.** Scheduling requests to vendors and notices to residents are drafted, never sent.

Quiet obligations are the ones that drop off: a notice that arrives once a year, a certification nobody owns. This skill keeps every recurring obligation on one calendar with an owner and evidence.

## Usage

```
/compliance-tracking $ARGUMENTS
```

## What I Need From You

- **Obligations list**: `examples/compliance/obligations.csv` format (obligation, authority, frequency, last done, evidence, owner)
- **Warranties**: start dates and terms (`examples/compliance/warranties.csv`)
- **Vendor documents**: certificate of insurance expiries (`examples/compliance/vendor-documents.csv`)
- **For coverage mode**: a space list and a jurisdiction config (`examples/area/`, `examples/config/`)

## Common Building Obligations

| Obligation | Typical authority | Typical cycle | Evidence |
|-----------|-------------------|---------------|----------|
| Backflow assembly tests | water utility | annual | test report filed with the utility |
| Sprinkler and fire alarm inspection | fire marshal | annual (some items quarterly) | inspection report, deficiencies closed |
| Elevator certificate | state elevator program | annual | certificate posted in the car |
| Roof fall-protection anchors | workplace safety rules | annual | certification letter |
| Energy benchmarking | state or city energy office | annual | portal confirmation |
| Building performance standard | state energy law | one-time coverage check, then cycles | coverage takeoff, compliance filing |

## Compliance Tracking Components

### Obligation Calendar
- Next due = last done + cycle; anything with no last-done date is **unknown**, not current
- Each row has one owner and one evidence location

### Warranty Clocks
- Start at substantial completion unless the warranty says otherwise
- Flag anything expiring in the next 6 months: schedule a warranty walk before expiry

### Vendor Insurance Expiries
- Certificate expiry dates for every active vendor; flag 30 days ahead and any vendor with no certificate

### Coverage Mode
- Run `python3 "${CLAUDE_PLUGIN_ROOT}"/scripts/coverage_takeoff.py --spaces <spaces.csv> --config <config.json> [--assessor-sqft N]`
- Uses the law's own definition of floor area (e.g. parking excluded), not the assessor's total
- Within 10% of the threshold → confirm areas against drawings before relying on it

### Gap Analysis
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Obligation with no owner | high | fines, insurance issues | assign in the PM schedule |
| Unknown last-done date | medium | overdue unnoticed | ask the vendor for the last report |

## Output

```markdown
## Compliance Calendar — [Building] — [as of Date]

### Overdue or Unknown
| Obligation | Last done | Due | Owner | Next step (draft) |
|-----------|-----------|-----|-------|-------------------|

### Due in the Next 90 Days
| Obligation | Due | Owner | Evidence expected |
|-----------|-----|-------|-------------------|

### Warranty Clocks
| Item | Expires | Months left | Action |
|------|---------|-------------|--------|

### Vendor Insurance
| Vendor | Certificate expires | Additional insured | Status |
|--------|--------------------|--------------------|--------|

### Coverage Check (if run)
[Counted floor area vs threshold, margin, screening result, what to confirm]

### Gaps
- [Obligation with no owner / no evidence / unknown date]

Review and send manually — I have not sent this.
```

## If Connectors Available

If **~~calendar** is connected:
- Add due dates as reminders on your own calendar (no attendees, so nothing is sent)

If **~~document storage** is connected:
- Check each evidence location actually holds the latest report

If **~~email** is connected:
- Search for utility, fire marshal and state notices; draft scheduling requests to the right vendor

## Tips

1. **Unknown is a status** — Never assume current; ask for the last report.
2. **Notices arrive once** — When a notice comes in, put the next cycle on the calendar the same day.
3. **Screen, then confirm** — The coverage takeoff tells you where to look; the program office gives the answer.
