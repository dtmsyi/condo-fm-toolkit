---
name: morning-triage
description: Turn the morning's email, texts and meeting notes into a ledger of open loops with drafted replies. Use when starting the day, after time away, when the inbox has piled up, or when you need to know what is actually still open versus merely unread.
argument-hint: "[since <date/time>] [--confirm <ledger IDs>]"
---
<!-- Copyright 2026 David Ta. SPDX-License-Identifier: Apache-2.0 -->

# /morning-triage

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../../CONNECTORS.md).

> **Hard rule: draft only.** This skill never sends, posts, replies, forwards or invites. It writes drafts and a ledger; a person reviews and sends. The plugin's never-send hook is a safety net that blocks tools which would send; it is not a guarantee, so the rule stands on its own.

"Unread" is not the same as "handled". This skill keeps a ledger of open loops and a `reviewed_through` watermark, and it moves the watermark forward only when you confirm the items before it are dealt with.

## Usage

```
/morning-triage $ARGUMENTS
```

## What I Need From You

- **The ledger**: where the open-loops file lives (example: `examples/state/ledger.md`)
- **Sources**: which inbox, which text threads, which meeting notes to read (sample inputs: `examples/inbox/`, `examples/meetings/`)
- **Your authority**: the spending and approval limits you can act on alone (from `/building-sop policy spending-approvals`; if no such policy exists yet, treat every spend as needing approval)

## How the Ledger Works

### 1. Read only what is new
- Read every message received after `reviewed_through` — email, texts, chat, meeting notes
- Never re-triage items already on the ledger; update them instead

### 2. Classify each item
| Class | Meaning | Goes to |
|---|---|---|
| **Act** | needs you, now | ledger + drafted reply |
| **Decide** | needs the board or management company | ledger + note for `/board-update` |
| **Track** | someone else owes the next step | ledger, owner named |
| **File** | information only | no ledger row |
| **Noise** | newsletters, promotions | nothing |

### 3. Match before adding
- Search the ledger for the same unit, vendor, equipment or person before creating a row
- Same issue, new message → update that row's next step; never create a duplicate

### 4. Draft, don't send
- Draft each reply in your voice: short, specific, cooperative with vendors, plain with residents
- Anything that commits money, schedules unit entry or goes to the board is drafted and flagged for review

### 5. Advance the watermark only on confirmation
- Propose a new `reviewed_through` time; write it only after you confirm (`--confirm L-41,L-43`)
- If an item before the proposed watermark is unconfirmed, the watermark stops just before it

## Output

```markdown
## Morning Triage — [Date]
**Read:** [N] new since [reviewed_through] | **Proposed watermark:** [time] (pending your confirmation)

### Act Now
| ID | Item | Why now | Draft |
|----|------|---------|-------|
| L-[n] | [What] | [Deadline, safety, cost] | [Link to draft] |

### Needs a Decision (board / management company)
| ID | Item | Who decides | By when |
|----|------|-------------|---------|

### Waiting On Others
| ID | Item | Owner | Next check |
|----|------|-------|------------|

### Ledger Changes
- Updated: [IDs and what changed]
- New: [IDs]
- Closed (pending your confirmation): [IDs]

### Drafts Created
| Subject | To | Why |
|---------|----|-----|

Review and send manually — I have not sent this.
```

## If Connectors Available

If **~~email** is connected:
- Read messages after the watermark and create reply drafts in the thread (never send)

If **~~chat** is connected:
- Read resident and vendor text threads since the watermark; write reply text into the composer as a draft only where the tool supports drafts, otherwise to a file

If **~~meeting notes** is connected:
- Pull action items assigned to you from meetings since the watermark

If **~~task tracker** is connected:
- Match ledger rows to existing tasks by slug before creating anything

## Tips

1. **Confirm in batches** — Confirm the items you finished at the end of the morning; the watermark follows.
2. **Safety first** — Water, fire, elevator entrapment and lockouts jump to the top regardless of sender.
3. **Run it after time off** — The watermark makes catching up after a few days mechanical, not a memory test.
