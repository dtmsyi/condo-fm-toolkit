# B. Choosing a maintenance vendor the board could trust

**Role:** Facilities Manager, boutique luxury condominium, Pacific Northwest\
**Plugin skills:** [vendor-review](../skills/vendor-review/SKILL.md), [maintenance-plan](../skills/maintenance-plan/SKILL.md)

## Problem

The association needed a new preventive-maintenance contract for its
mechanical systems. The proposals were not comparable: different scopes,
different visit frequencies, different terms, and hour counts that ranged
widely for what looked like the same work. A volunteer board had to choose.

## Approach

- **Leveled the scope.** I built one table of every asset type in the
  building and marked each proposal as included, excluded or silent. Silent
  lines became written questions to the bidders, not assumptions.
- **Tested the hours.** I estimated the hours the building's equipment
  actually needs per year from an asset register and a task library, then
  compared each proposal's hours with the hours its own scope required.
  This is now `scripts/labor_hours_check.py`.
- **Gated on qualifications.** Insurance certificates (additional insured,
  limits, expiry), W-9s and contractor licenses were pass/fail before any
  comparison.
- **Stayed neutral.** The board matrix showed facts per criterion with an
  "Edge" column and no recommendation. I informed; the board decided.
- **Planned the handoff.** A transition package: last service dates, open
  issues, and a rule that no settings change without written notice.

## Outcome

The board made its choice from a side-by-side it could check line by line.
The asset register also showed equipment that no maintenance contract had
covered, and the association moved to add it to the new contract. The leveling, hours test and
qualification gate became the `vendor-review` skill.

## Who did what

| Who | Contribution |
|---|---|
| Me | Asset register, scope leveling, hours test, qualification checks, neutral board matrix, transition plan |
| Board and management company | Decision and contract execution |
| Vendors | Proposals and answers to clarifying questions |
| AI assistant | Helped draft tables and questions; I verified every figure against the proposals |

## What I'd do differently

Send every bidder the asset register with the request for proposal. Leveling
is much easier when everyone prices the same list.
