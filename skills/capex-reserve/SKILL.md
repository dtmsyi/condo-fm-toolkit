---
name: capex-reserve
description: Track reserve components against planned and actual capital spending, show variance in board-ready form, and explain it to owners in plain language. Use when preparing for a reserve study update, when an unplanned repair hits, when the board asks how a project affects reserves, or when owners ask why assessments change.
argument-hint: "[board | owners] [component or year]"
---
<!-- Copyright 2026 David Ta. SPDX-License-Identifier: Apache-2.0 -->

# /capex-reserve

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../../CONNECTORS.md).

> **Hard rule: draft only.** Board and owner materials are drafts for your review.

The reserve study is the association's long-range plan for replacing big components. Real life drifts from it: components fail early, projects slip, repairs land in the operating budget. This skill keeps the drift visible.

## Usage

```
/capex-reserve $ARGUMENTS
```

## What I Need From You

- **Reserve components**: useful life, remaining life, replacement cost, planned year (`examples/reserve/reserve-components.csv`)
- **Actuals**: capital and major-repair spending by component (`examples/reserve/capex-actuals.csv`)
- **Context**: is a reserve study update coming? What did the last study assume?

## Framework

### Component Health
- Remaining life versus observed condition: flag components the field says are ahead of or behind the study
- Major repairs on a component often signal earlier replacement

### Plan vs Actual
- Budgeted vs actual by component and year; unplanned spending named
- Repairs paid from operating funds on reserve components are still reserve information

### Study Prep
- Condition notes, photos and vendor reports for each component, ready for the reserve specialist
- Questions for the specialist about components the field disagrees with

### Owner Explainer
- What reserves are, what changed, what it means per owner, in plain language

## Output

```markdown
## Reserve and Capex: [Building] — [Year]

### Variance
| Component | Budgeted | Actual | Variance | Note |
|-----------|----------|--------|----------|------|

### Components to Revisit
| Component | Study remaining life | Field view | Evidence |
|-----------|---------------------|------------|----------|

### Next 5 Years (from the study)
| Year | Components | Planned cost |
|------|-----------|--------------|

### Questions for the Reserve Specialist
- [Question]

### Owner Explainer (plain language)
[Three short paragraphs]

Review and send manually — I have not sent this.
```

## If Connectors Available

If **~~association portal** is connected:
- Pull reserve balances and capital spending by GL line

If **~~spreadsheet** is connected:
- Keep the component table in a sheet; add the variance view

If **~~document storage** is connected:
- Gather condition evidence per component for the study update

## Tips

1. **Early repairs are signals** — Two major repairs on one component usually move its replacement year.
2. **Operating-paid repairs count** — Track them against the component even if the money came from elsewhere.
3. **Owners want one number** — Lead the explainer with what it means for them.
