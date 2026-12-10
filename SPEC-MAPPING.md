# Spec mapping: upstream Operations plugin → condo-fm-toolkit

This plugin is an adaptation of the open-source **Operations** plugin in
[anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins/tree/c71b6f3082b1e5ace3d1a9e30ac9205934134c9c/operations)
(Apache-2.0), pinned at commit `c71b6f3082b1` (plugin version 1.3.0).

**What "adaptation" means here.** The layout, the `~~category` connector
convention, the SKILL.md frontmatter and the section order are kept, so the
two can be compared side by side. Every skill body is rewritten for the
facilities manager of a small condominium association. Nothing is sent: every
skill drafts, and a hook enforces it.

## The nine upstream skills

| Upstream | Decision | Ours | Why |
|---|---|---|---|
| `vendor-review` | **Keep name, rewrite** | [vendor-review](skills/vendor-review/SKILL.md) | A condo compares maintenance bids, not software licenses. Added scope leveling, a labor-hours sanity test (`scripts/labor_hours_check.py`) and a pass/fail insurance, W-9 and license gate. **Replaced "Recommendation: Proceed / Negotiate / Pass" with a neutral per-criterion Edge column**, because the board decides and the facilities manager informs. Added a vendor-transition mode. |
| `compliance-tracking` | **Keep name, promote to command skill** | [compliance-tracking](skills/compliance-tracking/SKILL.md) | SOC 2 / ISO / GDPR replaced with building obligations: backflow tests, fire inspections, the elevator certificate, roof anchors, energy benchmarking, a building-performance-standard coverage check (`scripts/coverage_takeoff.py`), warranty clocks and vendor insurance expiries. It needs inputs and produces a calendar, so it became a command skill. |
| `status-report` | **Rename** | [board-update](skills/board-update/SKILL.md) | A volunteer board needs decisions first. The RAG/KPI layout became three tiers — Needs Board Decision, Work in Progress, Completed Since Last Meeting — with a neutral brief per decision and three audience modes (board, management company, owners). |
| `runbook` | **Merge** | [building-sop](skills/building-sop/SKILL.md) `procedure` mode | Kept the runbook skeleton (prerequisites → steps → verification → rollback → escalation) for field procedures: shutoffs, leak response, equipment lockouts. |
| `process-doc` | **Merge** | [building-sop](skills/building-sop/SKILL.md) `policy` mode | Kept the RACI, recast as Board / management company / FM / vendor, with dollar limits beside each approver. It separates who does the work from who may approve it. Merged with `runbook` because a small association keeps one SOP binder, not two systems. |
| `change-request` | **Rename, reframe** | [change-order](skills/change-order/SKILL.md) | Impact analysis became cost, schedule and **resident impact plus required notices**; approval routing follows the spending-authority policy; "rollback" became fallback and stop-work conditions. |
| `capacity-plan` | **Rename, reframe** | [maintenance-plan](skills/maintenance-plan/SKILL.md) | Headcount and utilization became asset load against contracted vendor hours, plus coverage gaps (assets no contract services) and a no-backlog PM calendar. Budget points to `capex-reserve`. |
| `risk-assessment` | **Absorbed, not standalone** | — | Its likelihood × impact matrix now lives inside `vendor-review`, `change-order` and `compliance-tracking`. In a small building a separate risk skill would duplicate them. |
| `process-optimization` | **Rename, reframe** | [after-action](skills/after-action/SKILL.md) | Lean waste analysis became an incident after-action review: timeline, process gap (not blame), and the specific SOP or PM change. Kept as a knowledge skill, as upstream. |

**Result:** 7 skills adapted from the 9 upstream (one absorbed, two merged) + 5 new = **12 skills**.

## New skills the upstream spec lacks

| Skill | What it does |
|---|---|
| [morning-triage](skills/morning-triage/SKILL.md) | Email, texts and meeting notes → a ledger of open loops with a `reviewed_through` watermark that moves only on confirmation; drafted replies. |
| [closeout-audit](skills/closeout-audit/SKILL.md) | Closeout package vs what the specs required; reads content not file names ("filenames lie"); spec defect scan. Scripts: `closeout_index.py`, `spec_integrity_scan.py`. |
| [field-investigation](skills/field-investigation/SKILL.md) | Recurring complaint → evidence dossier: measured vs assumed, ranked hypotheses, logging plan, escalation to an independent engineer. |
| [capex-reserve](skills/capex-reserve/SKILL.md) | Reserve components vs planned and actual capital spending; reserve-study prep; plain-language owner explainer. |
| [resident-notice](skills/resident-notice/SKILL.md) | Notices in email, chat and posted-sign formats from one set of facts. |

## Plugin-level changes

| Upstream | Ours | Why |
|---|---|---|
| `.claude-plugin/plugin.json` | same fields; new name, description, author | The plugin is not named after the upstream vendor or plugin. |
| `.mcp.json` (Slack, Notion, Atlassian, Asana, Gmail, Calendar) | Gmail and Calendar only, empty URLs | Read and draft only; fewer write-capable servers by default. |
| `CONNECTORS.md` (ITSM, procurement, knowledge base…) | email, calendar, chat, task tracker, document storage, spreadsheet, meeting notes, CMMS, association portal | The categories a building actually uses. |
| no hooks | `hooks/never-send.sh` (PreToolUse) | Draft-only is enforced, not just requested. Tested in `tests/test_never_send.py`. |
| no scripts | `scripts/` with four domain scripts + tests | Methods that should give the same answer every time are code, not prose. |
| README lists commands that don't match the skills folder | README skill table generated from `skills/` | Checked in CI (`scripts/conformance_check.py`), so it cannot drift. |

## Section skeleton, side by side

`python3 scripts/conformance_check.py --report` prints every skill's section
sequence next to the upstream skill it adapts. The check enforces the upstream
skeleton: command skills open with `Usage` and close with `Output` →
`If Connectors Available` → `Tips`; knowledge skills close with `Output`. Each
skill adds one blockquote, the draft-only hard rule, and ends its output
template with the same fixed closing line. The current report is in
[docs/spec-vs-fork.md](docs/spec-vs-fork.md).
