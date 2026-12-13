# Policy rules

Every agent manifest (`registry/*.yaml`) and every Claude skill (`skills/*/SKILL.md`, governance fields under `metadata.governance`) is checked against `policy.yaml`. "Live" means status `pilot` or `production`. Retired items are only checked for secrets.

| Rule | Code | Fires when |
|---|---|---|
| G1 | MISSING_FIELD | `owner`, `purpose`, `status`, `model`, `data`, `tools` or `last_review` is missing or empty, or `last_review` is not a YYYY-MM-DD date |
| G2 | UNAPPROVED_TOOL | a tool or MCP server is not listed under `tools` in the policy |
| G3 | ACTION_NOT_ALLOWED | a tool is used for an action the policy does not list for that tool |
| G4 | DATA_EXCEEDS_TOOL | a tool sees data above the class it is cleared for (`max_class`). A tool sees all of the agent's `data` unless it lists its own narrower `data` |
| G5 | UNGATED_ACTION | a live agent has a tool action in `gated_actions` (write, send) that is not listed in `human_approval`, either as the bare action (`send`) or tool-scoped (`gmail.send`) |
| G6 | NO_AUDIT_LOG | the agent handles restricted data, or is in production, and `audit_logging` is not true |
| G7 | REVIEW_OVERDUE | a live agent's `last_review` is more than `review_every_days` before `as_of` |
| G8 | UNAPPROVED_MODEL | `model` is not in `approved_models` |
| G9 | SECRET_IN_MANIFEST | the file contains something that looks like a credential (API key, token, password value) |

Data types map to classes through `data_types` (e.g. `pii` is restricted). Classes from lowest to highest: public, internal, confidential, restricted.
