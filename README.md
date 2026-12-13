# Agent Governance Kit

## Results in plain English

- **Headline:** on 40 agent and skill records written blind by a separate session, the policy checks got **38 of 40** right on first run (39 of 40 after one disclosed fix).
- **What it means:** a pull request that adds a risky agent (unapproved model, customer data sent to the wrong tool, no human approval before sending email) is blocked automatically, with the reason in plain words.
- **Compared with:** checking only that the record is filled in correctly (schema checks) got **16 of 40**.
- **Caveat:** fictional company; the one remaining miss is a deliberate fail-safe (unknown data types are treated as the most sensitive).

A register of every AI agent and Claude skill a company runs, plus policy checks that block a pull request when a live agent breaks the rules. Built for the job that AI enablement and AI operations leads are now asked to do: "publish a register of every agent, skill and automated flow, with owners and status" and "write the AI governance policy: approved tools, which data each tool may touch, access controls for agents and MCP, and audit logging."

All examples are for a fictional company, Harborline Logistics. No real company data is used.

## What it does

1. **One manifest per agent** (`registry/*.yaml`) and governance fields in each skill's `SKILL.md` front matter: owner, purpose, status, model, data handled, tools and MCP servers with the actions they take, which actions need a human, audit logging, last review.
2. **Policy as data** (`policy.yaml`): approved models, approved tools with the highest data class each is cleared for and the actions allowed, which actions must be approved by a person, review cadence.
3. **Checks** (`python -m govkit check`): nine rules, each finding with plain evidence. Exit code 1 when a pilot or production agent breaks policy, so CI blocks the merge. See [RULES.md](RULES.md).
4. **The register** (`python -m govkit register`): [REGISTER.md](REGISTER.md) and `register.csv`, every agent and skill with owner, status, data, tools, last review and open findings.

```
$ python -m govkit check --as-of 2026-12-13
registry/vendor-onboarding.yaml: G4 DATA_EXCEEDS_TOOL: 'gmail' sees restricted data but is cleared only to confidential
registry/vendor-onboarding.yaml: G5 UNGATED_ACTION: 'gmail' can send with no human approval step
registry/vendor-onboarding.yaml: G6 NO_AUDIT_LOG: restricted data without audit logging
registry/weekly-ops-digest.yaml: G7 REVIEW_OVERDUE: last reviewed 2026-07-30 (136 days ago, limit 90)
registry/contract-summarizer.yaml: G9 SECRET_IN_MANIFEST: text that looks like a credential; move it to the secrets manager
...
11 items checked against policy as of 2026-12-13: 7 with findings, 17 blocking
```

To use it in your own repo, copy [examples/governance-check.yml](examples/governance-check.yml) into `.github/workflows/`.

## Results on a blind test

A separate agent that saw only `policy.yaml` and `RULES.md` (never this code) wrote 40 manifests in varied real-world styles: 13 compliant, 27 with 1 to 3 planted violations, including deliberate edge cases (a review exactly 90 days old, a draft action that is not gated, a tool-level data list that narrows exposure, a retired agent with problems, "token budget: 4000" that is not a credential). It also wrote the answer key. Full tables: [evals/RESULTS.md](evals/RESULTS.md).

| Checker | Files exactly right | Violations found | False alarms |
|---|---|---|---|
| Schema-only check (required fields present) | 16/40 (40%) | 4/36 | 0 |
| **govkit v0.1, first blind run** | **38/40 (95%)** | **35/36** | **1** |
| govkit v0.2, after one fix (no longer blind) | 39/40 | 36/36 | 1 |
| Claude reviewing each file by reading the policy (preview) | 40/40 | 36/36 | 0 |

What this shows:

- **A schema check is not governance.** Checking that fields are filled caught 4 of 36 violations. The real risks (a tool seeing data above its clearance, a send action with no human in the loop, a stale review) need the policy logic.
- **Deterministic checks get you most of the way, for free, on every commit.** The one v0.1 miss was a password with a `!` in it that the secret pattern did not cover; v0.2 fixes the pattern. The fix was made after seeing the blind result, so the v0.2 row is not a blind number.
- **The remaining disagreement is a design choice.** For a data type the policy does not define (`yard_telemetry`), govkit assumes the strictest class and flags a tool cleared only to restricted. The key writer and the Claude reviewer said nothing should fire. Failing safe is deliberate; the fix in a real company is to add the type to `policy.yaml`.
- **Claude read the policy and got all 40 right.** That is useful for writing and stress-testing rules, but a model run is not free and not reproducible enough to be the merge gate. The intended setup: govkit in CI on every change, an LLM reviewer for new rule drafts and odd cases.

## Read these numbers honestly

- The blind set and its key were written by a Claude agent, and the Claude reviewer is also Claude: that comparison may flatter Claude. The key was checked by hand only where checkers disagreed.
- RULES.md did not say how `human_approval` is written. The test writer used `gmail.send`; govkit originally only read `send`. Both forms are now accepted and RULES.md says so. This was fixed before the first scored run.
- The Claude row is a preview from a Claude agent run inside Claude Code, not from the API.
- n = 40. The 95% interval on 38/40 is 83% to 99%.

Every credential in the examples and test files is a fake placeholder marked FAKE (GitHub push protection rightly blocks realistic-looking ones). They were swapped in after scoring; results are unchanged.

## Run it

```bash
pip install -e .           # pyyaml only
python -m govkit check --as-of 2026-12-13
python -m govkit register --as-of 2026-12-13
python evals/run_eval.py   # blind eval -> evals/RESULTS.md
pip install pytest && python -m pytest -q
```

## Rolling this out at a real company

1. **Week 1, inventory:** ask every team for the agents, GPTs, Claude skills and automations they run. Write one manifest each, even rough. The register alone answers "what AI do we run, who owns it, what does it touch."
2. **Week 2, policy:** agree the data classes and the approved tool list with security and legal, then encode them in `policy.yaml`.
3. **Week 3, warn only:** run the checks in CI without blocking. Fix the findings with each owner.
4. **Week 4, enforce:** block merges for live agents; review cadence and the register go to the monthly risk review.

MIT licence. Built by Aliasgar Ahmedali with Claude Code.
