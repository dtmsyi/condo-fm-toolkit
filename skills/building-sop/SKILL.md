---
name: building-sop
description: Write a building procedure (shutoffs, leak response, equipment lockouts) or a policy (spending approvals, who decides what) for a condo association. Use when a field task lives in one person's head, when a vendor or new staff member needs exact steps, or when it is unclear who may approve what.
argument-hint: "<procedure | policy> <name>"
---
<!-- Adapted from anthropics/knowledge-work-plugins operations/skills/runbook and operations/skills/process-doc (commit c71b6f3082b1), licensed Apache-2.0. Modified by David Ta, 2026: the two upstream skills merged into one with two modes and rewritten for building field procedures and association approval authority. See NOTICE and SPEC-MAPPING.md. -->

# /building-sop

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../../CONNECTORS.md).

> **Hard rule: draft only.** The SOP is a document. Sharing it with vendors, staff or residents is your call.

Two modes. **Procedure** keeps the runbook skeleton for field work: prerequisites, exact steps, verification, rollback, escalation. **Policy** keeps the process-doc RACI, recast for an association, so that who does the work is separate from who holds approval authority.

## Usage

```
/building-sop $ARGUMENTS
```

## What I Need From You

- **Mode and name**: `procedure water-heater-lockout` or `policy spending-approvals`
- **What you know**: notes, a vendor's explanation, photos of labels, the fact sheet (`examples/building/fact-sheet.md`)
- **For policies**: the association's approval limits and who sits on the board

## Modes

### Procedure (from runbook)
- Prerequisites: tools, keys, permissions, notices that must go out first
- Steps with the exact valve, breaker or panel label, the expected result, and what to do if it fails
- Verification, rollback ("how to put it back"), escalation (who, how, after how long)

### Policy (from process-doc)
- RACI across **Board**, **Management company**, **Facilities Manager**, **Vendor**
- Approval authority is the "A": write the dollar or scope limit next to each approver
- Exceptions: emergencies (life safety, active water) and how they are ratified afterwards

## Output

```markdown
## [Procedure | Policy]: [Name] — [Building]
**Owner:** [Role] | **Last reviewed:** [Date] | **Review cycle:** [annual]

### Purpose
[When to use this]

### Prerequisites            (procedure)
- [ ] [Notice sent to affected units — see /resident-notice]
- [ ] [Tool / key / PPE]

### Procedure                (procedure)
1. **[Step]** — [exact action, label, location]
   - Expected: [what you should see]
   - If not: [what to do]

### Verification             (procedure)
- [ ] [How you know it worked]

### Rollback                 (procedure)
[How to restore normal operation]

### Escalation
| Condition | Call | Within |
|-----------|------|--------|

### RACI and Approval Authority   (policy)
| Step | Responsible | Accountable (approves, limit) | Consulted | Informed |
|------|-------------|-------------------------------|-----------|----------|
| [Step] | [Role] | [Role, up to $X] | [Role] | [Role] |

### Exceptions               (policy)
- [Emergency rule and how it is ratified]

### History
| Date | Change | By |
|------|--------|----|

Review and send manually — I have not sent this.
```

## If Connectors Available

If **~~document storage** is connected:
- Look for an existing SOP to update before writing a new one; save beside the others

If **~~CMMS** is connected:
- Attach the procedure to the equipment it covers

If **~~association portal** is connected:
- Pull the board-approved spending limits for the policy mode

## Tips

1. **Labels, not descriptions** — "Close valve V-12 (red tag, P1 mechanical room, left wall)" beats "close the main".
2. **Test it with someone new** — Hand it to a vendor tech who has never been on site; fix where they stop.
3. **Authority is not effort** — The person who does the work is rarely the one who approves it. Write both.
