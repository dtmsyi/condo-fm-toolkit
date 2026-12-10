---
name: closeout-audit
description: Audit a building's construction closeout package against what should exist — commissioning, balancing, O&M manuals, warranties, record drawings, training — and check the specs themselves for defects. Use when taking over a building, before a warranty expires, when a vendor needs a document nobody can find, or when a dispute turns on what the specs say.
argument-hint: "<closeout folder> [--specs <spec folder>] [--expected <expected-documents.csv>]"
---
<!-- Copyright 2026 David Ta. SPDX-License-Identifier: Apache-2.0 -->

# /closeout-audit

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../../CONNECTORS.md).

> **Hard rule: draft only.** Requests for missing documents are drafted, never sent.

Most small associations inherit a closeout package that nobody audited. This skill compares what was delivered with what the specs required, reads document content rather than trusting file names, and scans the specs for defects.

## Usage

```
/closeout-audit $ARGUMENTS
```

## What I Need From You

- **The closeout package**: a folder of text or PDF files (`examples/closeout/received/`)
- **Expected documents**: what the specs required (`examples/closeout/expected-documents.csv`)
- **Spec sections**: plain text, one file per section (`examples/closeout/specs/`)

## Audit Method

### 1. Index the package
- `python3 "${CLAUDE_PLUGIN_ROOT}"/scripts/closeout_index.py build <folder> closeout.db` (PDF text via pdftotext; OCR fallback for scans)
- Only extracted text is kept, so the index survives without the original files

### 2. Compare with what should exist
- `python3 "${CLAUDE_PLUGIN_ROOT}"/scripts/closeout_index.py gaps closeout.db <expected-documents.csv>`
- Categories: commissioning (Cx), testing/adjusting/balancing (TAB), O&M manuals, warranties, record drawings, training records, attic stock

### 3. Filenames lie
- A file named "TAB report" that contains a startup checklist is not a TAB report
- Keep a register: document, where found, verified by content (yes/no), date verified

### 4. Scan the specs
- `python3 "${CLAUDE_PLUGIN_ROOT}"/scripts/spec_integrity_scan.py <spec folder>`
- Placeholders, references to sections not in the set, conflicting values for the same parameter, outdated standard editions, "or approved equal" with no product named

### 5. Prioritize
- Missing items tied to a running warranty clock or a safety system come first

## Output

```markdown
## Closeout Audit: [Building] — [Date]
**Package:** [N] documents indexed | **Expected:** [N] | **Missing:** [N]

### Missing or Unverified
| Category | Document | Required by | Status | Why it matters |
|----------|----------|-------------|--------|----------------|

### Filenames That Lie
| File | Claims to be | Actually contains |
|------|--------------|-------------------|

### Spec Defects
| Kind | Section | Detail |
|------|---------|--------|

### Document Register
| Document | Location | Verified by content | Date verified |
|----------|----------|---------------------|---------------|

### Requests (drafted)
- To [party]: [document], citing [spec section]

Review and send manually — I have not sent this.
```

## If Connectors Available

If **~~document storage** is connected:
- Read the closeout folder in place; write the register beside it

If **~~email** is connected:
- Search for transmittals that mention each missing document; draft requests (never send)

If **~~CMMS** is connected:
- Link each verified O&M manual and warranty to its asset record

## Tips

1. **Content over names** — Open the file. The name is someone's guess.
2. **Start with warranty clocks** — A missing warranty document is cheapest to chase before it expires.
3. **Specs can be wrong** — A conflicting tolerance in two sections is a finding, not a typo to ignore.
