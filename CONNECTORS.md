# Connectors

<!-- Adapted from anthropics/knowledge-work-plugins operations/CONNECTORS.md (commit c71b6f3082b1), licensed Apache-2.0. Modified by David Ta, 2026: categories changed for building operations. -->

## How tool references work

Plugin files use `~~category` as a placeholder for whatever tool the user connects in that category. For example, `~~CMMS` might mean any work-order or maintenance-management system with an MCP server.

The plugin is **tool-agnostic**: skills describe work in terms of categories, never products. The `.mcp.json` pre-configures two servers with empty URLs for you to fill in; any MCP server in a category works.

**Draft-only:** whatever you connect, the plugin's never-send hook blocks tools that send, post, reply, forward, share or invite. Connect servers for reading and drafting.

## Connectors for this plugin

| Category | Placeholder | Included servers | Other options |
|----------|-------------|-----------------|---------------|
| Email | `~~email` | Gmail (URL to fill in) | Microsoft 365 |
| Calendar | `~~calendar` | Google Calendar (URL to fill in) | Microsoft 365 |
| Chat and text | `~~chat` | — | any messaging tool with a drafts feature |
| Task tracker | `~~task tracker` | — | Todoist, Asana, Linear |
| Document storage | `~~document storage` | — | Google Drive, OneDrive, Dropbox |
| Spreadsheet | `~~spreadsheet` | — | Google Sheets, Excel |
| Meeting notes | `~~meeting notes` | — | any notes or transcript tool |
| CMMS / work orders | `~~CMMS` | — | any maintenance-management system |
| Association portal | `~~association portal` | — | the management company's owner and accounting portal |
