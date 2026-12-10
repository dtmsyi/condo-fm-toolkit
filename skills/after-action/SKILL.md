---
name: after-action
description: Run an after-action review on a building incident or near miss. Trigger with "after-action", "what went wrong", "root cause", "post-mortem", "why did this happen again", or when the user describes a leak, outage or failure they want to stop recurring.
---
<!-- Adapted from anthropics/knowledge-work-plugins operations/skills/process-optimization (commit c71b6f3082b1), licensed Apache-2.0. Modified by David Ta, 2026: renamed after-action; lean waste analysis reframed as an incident after-action review that ends in SOP and PM changes. See NOTICE and SPEC-MAPPING.md. -->

# After-Action Review

Turn an incident into a process fix. The question is not who made the mistake but which step was missing, so the same failure cannot recur quietly.

> **Hard rule: draft only.** Any notice or vendor follow-up this produces is a draft.

## Analysis Framework

### 1. Reconstruct the Timeline
- Times, observations, actions, who was there; facts separated from interpretation
- Example input: `examples/incidents/garage-leak-timeline.md`

### 2. Find the Process Gap
- **Missing step**: a check that should exist and doesn't (e.g. no leak check after drain work)
- **Missing owner**: an item on nobody's list
- **Missing signal**: the condition existed but nobody could see it
- **Handoff**: information lost between vendor, FM and management company

### 3. Design the Fix
- Change a document, not a person: an SOP step (`/building-sop`), a PM entry (`/maintenance-plan`), a vendor work-order requirement
- Prefer checks that are cheap and close to the work

### 4. Verify
- How you will know the fix held: the next occurrence of the triggering work shows the new step done

## Output

```markdown
## After-Action Review: [Incident] — [Date]

**Impact:** [who was affected, for how long, what it cost or risked]

### Timeline
| Time | What happened | Fact or interpretation |
|---|---|---|

### Process Gap (not blame)
- **Gap type:** missing step / missing owner / missing signal / handoff
- **What was missing:** [the check, owner or signal]

### Fix
| Change | Where it lives | Owner | By when |
|---|---|---|---|
| [new SOP step or PM entry] | `/building-sop` or `/maintenance-plan` | | |

### How We Will Know It Held
[the next time the triggering work happens, the new step is done and recorded]

Review and send manually — I have not sent this.
```
