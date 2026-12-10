---
name: vendor-review
description: Evaluate maintenance vendors and bids for a condo association — scope leveling, labor-hours sanity test, insurance and license gate, and a neutral side-by-side for the board. Use when comparing bids, reviewing a renewal, checking whether a proposal's hours can cover the scope, or handing a building over from one vendor to another.
argument-hint: "<vendor, bid folder, or 'compare'> [--transition]"
---
<!-- Adapted from anthropics/knowledge-work-plugins operations/skills/vendor-review (commit c71b6f3082b1), licensed Apache-2.0. Modified by David Ta, 2026: rewritten for condominium facilities management (scope leveling, labor-hours test, insurance gate, neutral board format, transition mode). See NOTICE and SPEC-MAPPING.md. -->

# /vendor-review

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../../CONNECTORS.md).

> **Hard rule: draft only.** Nothing is sent to vendors or the board. Questions to vendors are drafted for your review.

Level bids so they can be compared, test whether the hours are plausible, gate on insurance and licensing, and present the facts neutrally. Boards decide; the facilities manager informs.

## Usage

```
/vendor-review $ARGUMENTS
```

## What I Need From You

- **Bids or proposal**: files or a folder (example: `examples/bids/`)
- **Asset register and task library**: what the building has and what it needs (`examples/building/`)
- **Context**: new contract, renewal, comparison, or vendor transition
- **Insurance documents**: certificates (ACORD 25) and W-9s on file (`examples/compliance/vendor-documents.csv`)

## Evaluation Framework

### Scope Normalization
- List every asset type in the register and mark which each bid includes, excludes or is silent on
- Silence is not inclusion: ask, in a drafted question, before scoring
- Normalize frequency (quarterly vs semi-annual) and term (1 vs 3 years, termination notice)

### Labor-Hours Sanity Test
- Run `python3 "${CLAUDE_PLUGIN_ROOT}"/scripts/labor_hours_check.py --assets <register> --tasks <library> --bids <bids.csv> --system HVAC`
- A bid that proposes well under the hours its own scope needs will either skip work or bill extras
- Report the ratio, never a verdict

### Qualification Gate (pass/fail before comparison)
- **Certificate of insurance (ACORD 25):** association named as additional insured; general liability, auto, umbrella and workers' compensation limits meet the association's minimums; not expired before the contract start
- **W-9** on file before the first payment
- **Contractor license and bond:** active, in the right specialty, checked on the state lookup with the date checked

### Risk Register
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Hours too low for scope | from the labor test | missed PM, extras | require visit-level hour breakdown |
| Long term, long notice | from the contract | lock-in | ask for a 30-day termination clause |

### Transition Mode (`--transition`)
- Handoff package from the outgoing vendor: last service dates per asset, open issues, settings changed, spare parts
- A "no settings changes for the first 30 days without written notice" rule for the incoming vendor
- First-visit walkthrough with the asset register

## Output

```markdown
## Vendor Review: [Scope] — [Bidders]
**Date:** [Date] | **Type:** [New / Renewal / Comparison / Transition]

### Summary
[3 neutral sentences: what was bid, what differs, what is still unknown]

### Qualification Gate
| Vendor | COI (AI / limits / expiry) | W-9 | License + bond | Gate |
|--------|---------------------------|-----|----------------|------|
| [Vendor] | [✓/✗ each] | [✓/✗] | [status, date checked] | Pass / Hold |

### Scope Leveling
| Asset type | [Vendor A] | [Vendor B] | [Vendor C] |
|-----------|------------|------------|------------|
| [type] | Included / Excluded / Silent | | |

### Labor-Hours Test
| Vendor | Hours needed for its scope | Hours proposed | Ratio |
|--------|---------------------------|----------------|-------|

### Cost and Terms
| Item | [Vendor A] | [Vendor B] | [Vendor C] |
|------|------------|------------|------------|
| Annual price | | | |
| Term / termination notice | | | |
| After-hours rate basis | | | |

### Side-by-Side (neutral)
| Criterion | [Vendor A] | [Vendor B] | [Vendor C] | Edge |
|-----------|------------|------------|------------|------|
| [Criterion] | [fact] | [fact] | [fact] | [which is stronger on THIS criterion, or "even"] |

### Open Questions for Vendors (drafted)
- [Vendor]: [question]

### Risk Assessment
| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|

_No recommendation: the board weighs the criteria. The Edge column compares one criterion at a time._

Review and send manually — I have not sent this.
```

## If Connectors Available

If **~~document storage** is connected:
- Pull bids, certificates and W-9s from the vendor folder; save the review beside them

If **~~email** is connected:
- Find each vendor's latest proposal thread; draft clarifying questions as replies (never send)

If **~~spreadsheet** is connected:
- Write the leveling and labor tables to a sheet the board can sort

## Tips

1. **Ask before you score** — A silent bid line is a question, not a zero.
2. **Hours beat adjectives** — "Comprehensive maintenance" means nothing until it is hours per asset per year.
3. **Stay neutral** — Put the edge per criterion; let the board weigh them. Your credibility is the asset.
