# Two-minute demo script

1. **The problem (15 s).** "Every team now has agents and Claude skills. Ask a company who owns them, what data they touch and which ones can send email on their own, and nobody knows. AI enablement job posts now ask for exactly this: a register and a governance policy."
2. **The register (25 s).** Open REGISTER.md: every agent and skill, owner, status, data, tools, last review, findings.
3. **The checks (40 s).** `python -m govkit check --as-of 2026-12-13`. Walk through vendor-onboarding: it collects bank details, emails vendors with no human approval, and has no audit log. Then the contract summarizer with an API key pasted in the manifest.
4. **The gate (15 s).** Show examples/governance-check.yml: a pull request that adds a risky agent cannot merge.
5. **The honest part (25 s).** evals/RESULTS.md: blind test of 40 manifests. Schema check 4 of 36 violations, govkit 35 of 36 on the first blind run, the one miss and its fix, and why the LLM reviewer helps write rules but should not be the merge gate.
