# condo-fm-toolkit

A Claude Code plugin for the facilities manager of a small condominium
association: morning triage, bid leveling, compliance calendars, board
updates, closeout audits and more. **It drafts and never sends.**

It is an adaptation of the open-source **Operations** plugin from
[anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins/tree/c71b6f3082b1e5ace3d1a9e30ac9205934134c9c/operations)
(Apache-2.0). It keeps the upstream layout, connector convention and section
order so the two can be read side by side; [SPEC-MAPPING.md](SPEC-MAPPING.md)
records what was kept, renamed, merged or dropped, and why.

**Built by:** David Ta — Facilities Manager, boutique luxury condominium, Pacific Northwest.
The plugin runs on a fictional building, Brennart Place ([examples/](examples/)).
The [case studies](case-studies/) describe the real work behind it, without
names.

## Skills

<!-- BEGIN GENERATED SKILL TABLE -->
| Skill | Type | What it does | Adapted from |
|---|---|---|---|
| [after-action](skills/after-action/SKILL.md) | knowledge (auto-triggers) | Run an after-action review on a building incident or near miss. | `process-optimization` |
| [board-update](skills/board-update/SKILL.md) | `/board-update` command | Write a three-tier update for a condo board — Needs Board Decision, Work in Progress, Completed Since Last Meeting — with neutral decision briefs. | `status-report` |
| [building-sop](skills/building-sop/SKILL.md) | `/building-sop` command | Write a building procedure (shutoffs, leak response, equipment lockouts) or a policy (spending approvals, who decides what) for a condo association. | `runbook`, `process-doc` |
| [capex-reserve](skills/capex-reserve/SKILL.md) | `/capex-reserve` command | Track reserve components against planned and actual capital spending, show variance in board-ready form, and explain it to owners in plain language. | new |
| [change-order](skills/change-order/SKILL.md) | `/change-order` command | Analyze a scope or price change on building work — cost, schedule, resident impact, required notices, approval routing, and stop-work conditions. | `change-request`, `risk-assessment` |
| [closeout-audit](skills/closeout-audit/SKILL.md) | `/closeout-audit` command | Audit a building's construction closeout package against what should exist — commissioning, balancing, O&M manuals, warranties, record drawings, training — and check the specs themselves for defects. | new |
| [compliance-tracking](skills/compliance-tracking/SKILL.md) | `/compliance-tracking` command | Build and maintain a building compliance calendar — inspections, certifications, tests, warranty clocks, vendor insurance expiries, and energy-law coverage checks. | `compliance-tracking` |
| [field-investigation](skills/field-investigation/SKILL.md) | `/field-investigation` command | Build an evidence dossier for a recurring technical complaint — symptoms, ranked hypotheses, what has been ruled out, a logging and test plan, and when to bring in an independent engineer. | new |
| [maintenance-plan](skills/maintenance-plan/SKILL.md) | `/maintenance-plan` command | Plan preventive maintenance against the building's real asset load — required hours versus contracted vendor hours, assets no contract covers, and a no-backlog PM calendar. | `capacity-plan` |
| [morning-triage](skills/morning-triage/SKILL.md) | `/morning-triage` command | Turn the morning's email, texts and meeting notes into a ledger of open loops with drafted replies. | new |
| [resident-notice](skills/resident-notice/SKILL.md) | `/resident-notice` command | Draft resident notices — water shutoffs, filter changes, window washing, inspections, elevator outages — in email, chat and posted-sign formats. | new |
| [vendor-review](skills/vendor-review/SKILL.md) | `/vendor-review` command | Evaluate maintenance vendors and bids for a condo association — scope leveling, labor-hours sanity test, insurance and license gate, and a neutral side-by-side for the board. | `vendor-review` |
<!-- END GENERATED SKILL TABLE -->

_This table is generated from `skills/` by `scripts/gen_readme_table.py`, and CI
fails if it drifts._

## Try it

Run the scripts on the fictional building (Python 3.10+, standard library only):

```bash
python3 scripts/labor_hours_check.py --assets examples/building/asset-register.csv \
  --tasks examples/building/task-library.csv --bids examples/bids/bids.csv --system HVAC
python3 scripts/spec_integrity_scan.py examples/closeout/specs
python3 scripts/closeout_index.py build examples/closeout/received closeout.db
python3 scripts/closeout_index.py gaps closeout.db examples/closeout/expected-documents.csv
python3 scripts/coverage_takeoff.py --spaces examples/area/spaces.csv \
  --config examples/config/wa-cbps.json --assessor-sqft 28400
```

Load the plugin for one session without installing it:

```bash
claude --plugin-dir /path/to/condo-fm-toolkit
```

Then, for example: `/condo-fm-toolkit:vendor-review compare examples/bids/` or
`/condo-fm-toolkit:morning-triage since 2026-11-01` against `examples/inbox/`.

To install from the marketplace manifest in this repo:

```
/plugin marketplace add <owner>/condo-fm-toolkit
/plugin install condo-fm-toolkit@condo-fm-toolkit
```

Connectors are optional. See [CONNECTORS.md](CONNECTORS.md); `.mcp.json` ships
two servers with empty URLs for you to fill in.

## Draft-only, enforced

Facilities messages go to residents, owners, vendors and a volunteer board. A
wrong message cannot be unsent. So:

- every skill drafts and ends its output with "Review and send manually — I have not sent this."
- [`hooks/never-send.sh`](hooks/never-send.sh) is a PreToolUse hook that blocks any
  connector tool that sends, posts, replies, forwards, shares, invites or comments,
  any calendar event with attendees, and shell commands that send mail;
- [`tests/test_never_send.py`](tests/test_never_send.py) asserts the blocks.

## Case studies

| | Case study | PDF |
|---|---|---|
| A | [A comfort complaint that kept coming back](case-studies/A-comfort-investigation.md) | [PDF](docs/pdf/A-comfort-investigation.pdf) |
| B | [Choosing a maintenance vendor the board could trust](case-studies/B-vendor-selection.md) | [PDF](docs/pdf/B-vendor-selection.pdf) |
| C | [Auditing what the building was handed](case-studies/C-closeout-and-compliance.md) | [PDF](docs/pdf/C-closeout-and-compliance.pdf) |
| D | [AI-assisted operations with a human in control](case-studies/D-ai-ops-with-human-control.md) | [PDF](docs/pdf/D-ai-ops-with-human-control.pdf) |

A small site with diagrams lives in [docs/](docs/) (GitHub Pages from `/docs`).

## How this repo protects privacy

Everything here was written fresh on fictional data. Guards run on every commit:

- **Two-layer redaction scan** ([`scripts/redact_scan.py`](scripts/redact_scan.py)):
  a public pattern layer (phone numbers, personal email addresses, tokens,
  cloud document IDs, local paths) that runs in CI over the full history, and
  a private denylist of real names that runs only in the local pre-commit and
  pre-push hooks and is never stored in the repo.
- **Banned-topic scan** ([`scripts/banned_topic_scan.py`](scripts/banned_topic_scan.py)):
  whole subjects stay out. Its term list is private (local git config, or a
  CI secret), because a published list, even a hashed one, tells a reader
  what is being hidden.
- **Conformance check** ([`scripts/conformance_check.py`](scripts/conformance_check.py)):
  license headers, the upstream section skeleton, and this README's skill table.
- Secret scanning with gitleaks in CI.

## Development

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest
python3 scripts/conformance_check.py --report
python3 scripts/build_site.py --check     # needs pandoc and WeasyPrint
git config core.hooksPath .githooks       # enable the local scans
```

## Roadmap

- **Planned (v2):** an expense-reconciliation skill that matches a card
  statement to receipts and expense entries, on fictional data, and never submits.

## License

Apache-2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE). Adapted files say so at
the top. This project is not affiliated with or endorsed by the upstream
authors. All names in `examples/` are invented.
