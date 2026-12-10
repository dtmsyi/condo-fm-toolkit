---
name: change-order
description: Analyze a scope or price change on building work — cost, schedule, resident impact, required notices, approval routing, and stop-work conditions. Use when a contractor proposes a change order, a new quote differs from a prior bid, scope grows mid-project, or you need to show the board what a change really costs.
argument-hint: "<change description or quote>"
---
<!-- Adapted from anthropics/knowledge-work-plugins operations/skills/change-request and operations/skills/risk-assessment (commit c71b6f3082b1), licensed Apache-2.0. Modified by David Ta, 2026: renamed change-order and reframed for building projects (resident impact, notices, spending-authority routing, stop-work conditions); absorbs the upstream risk matrix. See NOTICE and SPEC-MAPPING.md. -->

# /change-order

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../../CONNECTORS.md).

> **Hard rule: draft only.** Questions to the contractor and notices to residents are drafted, never sent.

Turn a change order or a revised quote into a decision record: what changed, what it costs in money, time and resident disruption, who must approve it, and when work should stop.

## Usage

```
/change-order $ARGUMENTS
```

## Change Framework

### 1. Compare
- Line up the new quote against the original bid or contract, line by line
- Separate true scope additions from price changes on the same scope

### 2. Assess Impact
- **Cost**: amount, which budget (operating or reserve), remaining contingency
- **Schedule**: days added, seasonal limits (coatings, roofing, exterior work)
- **Residents**: unit entry, water or elevator outages, noise, parking; which notices and how much lead time

### 3. Route
- Use the spending-approval matrix from `/building-sop policy spending-approvals`; if none exists yet, route every change to the management company and say the policy is missing
- Within the FM's authority → document and proceed; above → management company or board

### 4. Control
- Fallback: what happens if the change is rejected
- Stop-work conditions: hidden damage, safety, cost over approved amount by more than an agreed margin

## Risk Matrix

| | Low impact | Medium impact | High impact |
|---|---|---|---|
| **Likely** | Medium | High | Critical |
| **Possible** | Low | Medium | High |
| **Unlikely** | Low | Low | Medium |

## Output

```markdown
## Change Order Review: [Project] — [CO #]
**Requested by:** [Contractor] | **Date:** [Date] | **Approver needed:** [FM / Management / Board]

### Description
[What changes and why the contractor says it is needed]

### Comparison to Original
| Line | Original | Revised | Difference | Scope change or price change? |
|------|----------|---------|------------|-------------------------------|

### Impact Analysis
| Dimension | Impact | Notes |
|-----------|--------|-------|
| Cost | [$, budget source] | |
| Schedule | [days] | |
| Resident impact | [entry, outages, noise] | |
| Required notices | [which, lead time] | see /resident-notice |

### Risk Assessment
| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|

### Approval Routing
| Approver | Authority limit | Status |
|----------|-----------------|--------|

### Fallback and Stop-Work Conditions
- Fallback if rejected: [plan]
- Stop work if: [conditions]

### Questions for the Contractor (drafted)
- [Question]

Review and send manually — I have not sent this.
```

## If Connectors Available

If **~~document storage** is connected:
- Pull the original bid and contract to compare line by line

If **~~email** is connected:
- Find the thread where the change was raised; draft questions as a reply (never send)

If **~~association portal** is connected:
- Check the approved budget and remaining contingency

## Tips

1. **Same scope, new price is not a change order** — Ask why the price moved before treating it as added work.
2. **Count the residents' cost** — A day of water shutoff across a building is a real cost even if it is not on the invoice.
3. **Agree stop-work rules up front** — It is easier before the wall is open.
