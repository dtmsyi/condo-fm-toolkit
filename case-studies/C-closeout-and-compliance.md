# C. Auditing what the building was handed

**Role:** Facilities Manager, boutique luxury condominium, Pacific Northwest\
**Plugin skills:** [closeout-audit](../skills/closeout-audit/SKILL.md), [compliance-tracking](../skills/compliance-tracking/SKILL.md)

## Problem

Like many small associations, this one inherited its construction closeout
package — drawings, operation and maintenance manuals, warranties — without
anyone checking it against what the specifications required. Questions kept
coming up that the package should have answered: is this still under
warranty, what was the design airflow, who certified this. Separately,
recurring obligations such as tests and certifications lived in different
places with no single owner.

## Approach

- **Built an expected-documents list from the specs.** Commissioning,
  balancing, O&M manuals, warranties, record drawings, training records.
- **Indexed the package by content.** Hundreds of drawings and thousands of
  manual pages went into a full-text index (OCR for scans), so the package
  could be searched without opening files one at a time.
- **Read content, not file names.** Several files were not what their names
  said. Each document got a register row: where it was, whether its content
  was verified, and when.
- **Scanned the specs themselves.** A rule-based scan for placeholders,
  references to missing sections, conflicting values and outdated standards
  found several times more defects than a manual read had.
- **Put every obligation on one calendar.** Tests, inspections and
  certifications got a due date, an owner and an evidence location. Warranty
  clocks ran from substantial completion. A floor-area takeoff, done the way
  the energy law defines area, screened whether a building-performance
  standard applied.

## Outcome

The association learned which core records were missing and which warranties
were still running. Quiet
obligations stopped depending on someone remembering. The methods became the
`closeout-audit` and `compliance-tracking` skills and three scripts.

## Who did what

| Who | Contribution |
|---|---|
| Me | Expected-documents list, document register, spec review, compliance calendar, floor-area takeoff |
| Design and construction team | Produced the original package |
| AI assistant | Helped build the index and scan scripts and draft the register; I checked findings against the documents |

## What I'd do differently

Start with the warranty clocks. They are the only part of a closeout audit
with a deadline that cannot be moved.
