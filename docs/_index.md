# condo-fm-toolkit

A Claude Code plugin for the facilities manager of a small condominium
association, plus four case studies of the work behind it.

**Role:** Facilities Manager, boutique luxury condominium, Pacific Northwest.

The plugin adapts Anthropic's open-source **Operations** plugin (Apache-2.0)
to building operations: morning triage, bid leveling, compliance calendars,
board updates, closeout audits and more. It keeps the upstream structure so the
two can be compared side by side, and it **never sends anything**: every skill
drafts, and a hook enforces it. All example data is set in a fictional
building, Brennart Place.

## How the pieces fit

<figure><img src="assets/triage-architecture.svg" alt="Morning triage: sources flow into an open-loops ledger with a watermark; drafts go to a human who sends."><figcaption>Morning triage: a ledger and a confirmation-only watermark, with sending left to a person.</figcaption></figure>

<figure><img src="assets/bid-leveling-flow.svg" alt="Bid leveling: asset register and task library give required hours; bids pass a qualification gate, scope leveling and an hours test, then a neutral board matrix."><figcaption>Vendor review: qualify, level, test the hours, then show the board a neutral matrix.</figcaption></figure>

<figure><img src="assets/timeline-gantt.svg" alt="Illustrative timeline of a vendor transition on fictional data, in months 1 to 6."><figcaption>Illustrative timeline on fictional data (Brennart Place).</figcaption></figure>

## Case studies

{{CASE_STUDIES}}

## More

- [Plugin tour](plugin-tour.html): every skill, what it does, how to call it
- [Spec vs fork](spec-vs-fork.html): section skeletons next to the upstream plugin
