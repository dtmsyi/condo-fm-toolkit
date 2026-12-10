---
name: resident-notice
description: Draft resident notices — water shutoffs, filter changes, window washing, inspections, elevator outages — in email, chat and posted-sign formats. Use when work will affect residents, when unit entry is needed, or when a building-wide announcement must be clear and short.
argument-hint: "<event> [date/time] [affected units]"
---
<!-- Copyright 2026 David Ta. SPDX-License-Identifier: Apache-2.0 -->

# /resident-notice

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../../CONNECTORS.md).

> **Hard rule: draft only.** Notices are drafts. You choose when and where they go out.

Residents need four things: what is happening, when, what they must do, and who to contact. Everything else is noise.

## Usage

```
/resident-notice $ARGUMENTS
```

## What I Need From You

- **Event**: what work, which vendor, which systems
- **When**: date, start and end time, rain or backup date
- **Who is affected**: all units, a stack, a floor, specific units
- **What residents must do**: clear access to fan coils, move cars, expect no hot water

## Notice Rules

### Timing
- Unit entry and water shutoffs: at least 72 hours ahead, plus a reminder the day before
- Emergencies: notice as soon as safe, then a follow-up when resolved

### Language
- Plain words, short sentences, no vendor disputes, no blame
- Date with weekday ("Thursday, March 12"), time window with end time
- One action per bullet

### Residents vs owners
- Day-to-day notices go to occupants; governance notices go to owners. Check which before drafting.

## Output

```markdown
## Notice: [Event] — [Date]

### Email / newsletter version
**Subject:** [What] — [Weekday, Date], [time window]

Hello neighbors,

[One sentence: what and why.]

**When:** [Weekday, Date], [start]–[end]
**Who:** [affected units]
**What to do:**
- [Action]

Questions: [contact]

Thank you,
Facilities Manager

### Chat version (≤ 300 characters)
[What] [Weekday, Date] [time]. [Action]. Questions: [contact].

### Posted sign (lobby / elevator)
[WHAT] — [WEEKDAY, DATE], [TIME]
[One-line action]

Review and send manually — I have not sent this.
```

## If Connectors Available

If **~~email** is connected:
- Create the email as a draft addressed to the right list (occupants or owners)

If **~~chat** is connected:
- Place the chat version as an unsent draft where the tool supports drafts; otherwise save it to a file

If **~~calendar** is connected:
- Add the work window to your own calendar as a reminder (no attendees)

## Tips

1. **End times matter** — "Water off 9–12" lets people plan; "water off Thursday morning" does not.
2. **Say the action first** — If residents must do something, it goes in the subject or first line.
3. **Same facts, three formats** — Draft all three at once so they never disagree.
