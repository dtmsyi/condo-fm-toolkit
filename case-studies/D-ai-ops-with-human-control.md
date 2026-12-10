# D. AI-assisted operations with a human in control

**Role:** Facilities Manager, boutique luxury condominium, Pacific Northwest\
**Plugin skills:** [morning-triage](../skills/morning-triage/SKILL.md), [board-update](../skills/board-update/SKILL.md), [resident-notice](../skills/resident-notice/SKILL.md)

## Problem

A part-time facilities role sits on several inboxes, text threads, vendor
portals and meeting notes. Two things went wrong in that setting: "read" was
mistaken for "handled", and recurring reports took hours of copying between
systems. AI tools could help with both, but an assistant that can send a
message on your behalf to a resident, a vendor or the board is a liability.

## Approach

- **A ledger, not an inbox.** Each morning, new messages become rows in an
  open-loops ledger. A `reviewed_through` watermark moves forward only when I
  confirm the items before it are dealt with, so nothing is skipped because
  it was merely opened.
- **Draft only, enforced.** Replies, notices and reports are drafts. A hook
  blocks any tool call that would send, post, reply, forward or invite, and
  every draft records which session created it.
- **Reports assembled, then reviewed.** Recurring reports are assembled from
  the systems where the facts already live; I review and send.
- **Methods as code.** Anything that should give the same answer twice —
  hours tests, gap checks, spec scans — is a tested script, not a prompt.

## Outcome

Preparing a recurring report went from about three hours to about fifteen
minutes, with every outbound message still sent by a person. The triage ledger
and the never-send guard are the core of this plugin.

## Who did what

| Who | Contribution |
|---|---|
| Me | Requirements, the human-approval boundary, ledger and watermark design, acceptance tests, daily operation |
| AI coding agents | Generated much of the implementation under my specifications and review |
| Management company and board | Received the reports; approval authority stayed with them |

## What I'd do differently

Write the acceptance tests before the first automation went live, not after.
The never-send guard should have been day-one infrastructure.
