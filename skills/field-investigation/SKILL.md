---
name: field-investigation
description: Build an evidence dossier for a recurring technical complaint — symptoms, ranked hypotheses, what has been ruled out, a logging and test plan, and when to bring in an independent engineer. Use when a comfort, noise, leak or performance complaint keeps coming back after vendor visits found "no fault".
argument-hint: "<complaint or incident file>"
---
<!-- Copyright 2026 David Ta. SPDX-License-Identifier: Apache-2.0 -->

# /field-investigation

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../../CONNECTORS.md).

> **Hard rule: draft only.** Requests to vendors, the engineer or residents are drafted, never sent.

When a complaint survives several "no fault found" visits, the problem is usually that nobody measured. This skill organizes what is known, separates measured facts from assumptions, and plans the cheapest test that would tell hypotheses apart. The facilities manager runs the process; diagnosis belongs to the qualified professional.

## Usage

```
/field-investigation $ARGUMENTS
```

## What I Need From You

- **The complaint history**: dates, who reported, what they described, what each visit found (`examples/incidents/6b-comfort-complaint.md`)
- **Relevant documents**: drawings, equipment schedules, balancing data if any (`/closeout-audit` finds out what exists)
- **Constraints**: unit entry, budget authority, season

## Investigation Framework

### 1. Symptoms, Precisely
- When (time of day, season, weather), where (room, side of building), how much (measured, not felt)

### 2. Measured vs Assumed
| Statement | Measured? | Source |
|---|---|---|
| "Room hits 80°F" | no — resident report | message |
| "Fan coil airflow is per design" | no — no balancing record | closeout audit |

### 3. Hypotheses, Ranked
- For each: what it predicts, what would rule it out, cheapest test
- Rank by likelihood and by how cheap the test is

### 4. Logging and Test Plan
- Temperature/humidity loggers for at least a week covering the bad conditions
- Spot measurements by a vendor (airflow, supply temperature) with the method written down

### 5. Escalation to an Independent Engineer
- When tests point at design rather than maintenance, or vendors disagree
- Send the dossier, not a summary: the engineer's time is expensive; your evidence makes it cheap

## Output

```markdown
## Field Investigation: [Location] — [Complaint]
**Opened:** [Date] | **Reports:** [N] | **Visits so far:** [N]

### Symptoms
| When | Where | What | Measured? |
|------|-------|------|-----------|

### What Has Been Ruled Out
| Hypothesis | How it was ruled out | Evidence |
|-----------|----------------------|----------|

### Open Hypotheses (ranked)
| # | Hypothesis | Predicts | Test | Cost/effort |
|---|-----------|----------|------|-------------|

### Test Plan
- [Logger placement, duration, what success looks like]

### Escalation
- Engineer needed: [yes/no, why] | Scope of review: [questions for the engineer]

### Requests (drafted)
- To [vendor/engineer/resident]: [request]

Review and send manually — I have not sent this.
```

## If Connectors Available

If **~~email** is connected:
- Collect every report and vendor visit note on the topic into the timeline

If **~~document storage** is connected:
- Pull drawings and equipment schedules for the affected area

If **~~spreadsheet** is connected:
- Load logger exports and chart them against outdoor temperature

## Tips

1. **Measure before you argue** — A week of logger data ends most debates.
2. **Keep roles clear** — You run the investigation; the engineer makes the diagnosis.
3. **Write down what was ruled out** — It stops the next vendor from repeating the last visit.
