---
name: board-update
description: Write a three-tier update for a condo board — Needs Board Decision, Work in Progress, Completed Since Last Meeting — with neutral decision briefs. Use when preparing a board packet, a management-company check-in, or a plain-language owners newsletter.
argument-hint: "[board | management | owners] [period or meeting date]"
---
<!-- Adapted from anthropics/knowledge-work-plugins operations/skills/status-report (commit c71b6f3082b1), licensed Apache-2.0. Modified by David Ta, 2026: renamed board-update; RAG/KPI layout replaced by a three-tier board format with neutral decision briefs and audience modes. See NOTICE and SPEC-MAPPING.md. -->

# /board-update

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../../CONNECTORS.md).

> **Hard rule: draft only.** The update is a draft for your review. It is never sent or posted to owners or the board.

Write the update a volunteer board can read in five minutes. Decisions come first, each with a neutral brief; then work in progress; then what got done. Risk terms come from the register used in `/change-order` and `/vendor-review`.

## Usage

```
/board-update $ARGUMENTS
```

## Audience Modes

| Mode | Reader | Style |
|------|--------|-------|
| `board` | board members | structured, bold headers, decisions first, neutral briefs |
| `management` | management company | operational, owners named, dates and dollar authority explicit |
| `owners` | all owners | plain language, no jargon, no vendor disputes, what it means for them |

## Output

```markdown
## Board Update: [Building] — [Meeting date]
**Prepared by:** Facilities Manager | **Period:** [since last meeting]

### Needs Board Decision
| # | Decision | Why now | Options (see brief) | Deadline |
|---|----------|---------|---------------------|----------|
| 1 | [Decision] | [Cost of waiting] | [A / B / C] | [Date] |

#### Brief 1: [Decision]
- **Question:** [one sentence]
- **Facts:** [bullets with sources]
- **Options:**

| Criterion | Option A | Option B | Edge |
|-----------|----------|----------|------|
| [Criterion] | [fact] | [fact] | [stronger on this criterion, or "even"] |

- **Unknowns:** [what we still don't know and when we will]
- _No recommendation: the board decides._

### Work in Progress
| Item | Owner | Status | Next step | Expected |
|------|-------|--------|-----------|----------|

### Completed Since Last Meeting
- [Item] — [result, cost vs approved]

### Risks to Watch
| Risk | Likelihood | Impact | Mitigation | Owner |
|------|-----------|--------|------------|-------|

### Upcoming (next 90 days)
- [Inspection, renewal, project milestone]

Review and send manually — I have not sent this.
```

## If Connectors Available

If **~~task tracker** is connected:
- Pull open and completed items since the last meeting; flag anything overdue

If **~~meeting notes** is connected:
- Carry forward decisions and action items from the last board meeting

If **~~association portal** is connected:
- Pull approved budget lines so completed work shows cost against approval

If **~~calendar** is connected:
- List inspections and renewals in the next 90 days

## Tips

1. **Decisions first** — The board's scarce resource is attention; spend it on decisions.
2. **Neutral briefs build trust** — An Edge column per criterion lets the board see you are not steering.
3. **Owners mode is not a summary** — Rewrite for people who never read the board packet.
