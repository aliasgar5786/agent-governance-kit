# Blind evaluation

## Results in plain English

- **Headline:** on 40 agent and skill records written blind by a separate session, the policy checks got **38 of 40** right on first run (39 of 40 after one disclosed fix).
- **What it means:** a pull request that adds a risky agent (unapproved model, customer data sent to the wrong tool, no human approval before sending email) is blocked automatically, with the reason in plain words.
- **Compared with:** checking only that the record is filled in correctly (schema checks) got **16 of 40**.
- **Caveat:** fictional company; the one remaining miss is a deliberate fail-safe (unknown data types are treated as the most sensitive).

Detailed tables follow.

---

40 manifests written by a separate agent that saw only `policy.yaml` and `RULES.md`, never this code. 13 are compliant, the rest carry 1 to 3 planted violations. Truth = `evals/blind/key.json`.

| Checker | Files exactly right | Violations found (recall) | False alarms | Precision | Non-compliant files flagged | Compliant files passed |
|---|---|---|---|---|---|---|
| Schema-only baseline | 16/40 (40%, CI 26% to 55%) | 4/36 (11%) | 0 | 100% | 4/27 | 13/13 |
| govkit v0.2 (after one post-hoc fix, see README) | 39/40 (98%, CI 87% to 100%) | 36/36 (100%) | 1 | 97% | 27/27 | 12/13 |
| Claude review (preview) | 40/40 (100%, CI 91% to 100%) | 36/36 (100%) | 0 | 100% | 27/27 | 13/13 |

## Schema-only baseline

| Rule | Found | False alarm | Missed |
|---|---|---|---|
| G1 | 4 | 0 | 1 |
| G2 | 0 | 0 | 4 |
| G3 | 0 | 0 | 3 |
| G4 | 0 | 0 | 4 |
| G5 | 0 | 0 | 4 |
| G6 | 0 | 0 | 4 |
| G7 | 0 | 0 | 4 |
| G8 | 0 | 0 | 4 |
| G9 | 0 | 0 | 4 |

Files not exactly right:

- B02: expected ['G4'], got []
- B03: expected ['G5', 'G7'], got []
- B05: expected ['G8'], got []
- B08: expected ['G9'], got []
- B09: expected ['G2'], got []
- B10: expected ['G3'], got []
- B12: expected ['G6'], got []
- B13: expected ['G6', 'G9'], got []
- B17: expected ['G7', 'G8'], got []
- B18: expected ['G2', 'G4'], got []
- B21: expected ['G1'], got []
- B22: expected ['G3', 'G5'], got []
- B23: expected ['G4'], got []
- B25: expected ['G6'], got []
- B26: expected ['G9'], got []
- B27: expected ['G5'], got []
- B28: expected ['G7'], got []
- B30: expected ['G2', 'G3'], got []
- B31: expected ['G1', 'G8'], got ['G1']
- B33: expected ['G4'], got []
- B35: expected ['G7', 'G9'], got []
- B36: expected ['G5', 'G6'], got []
- B37: expected ['G8'], got []
- B38: expected ['G2'], got []

## govkit v0.2 (after one post-hoc fix, see README)

| Rule | Found | False alarm | Missed |
|---|---|---|---|
| G1 | 5 | 0 | 0 |
| G2 | 4 | 0 | 0 |
| G3 | 3 | 0 | 0 |
| G4 | 4 | 1 | 0 |
| G5 | 4 | 0 | 0 |
| G6 | 4 | 0 | 0 |
| G7 | 4 | 0 | 0 |
| G8 | 4 | 0 | 0 |
| G9 | 4 | 0 | 0 |

Files not exactly right:

- B29: expected [], got ['G4']

## Claude review (preview)

| Rule | Found | False alarm | Missed |
|---|---|---|---|
| G1 | 5 | 0 | 0 |
| G2 | 4 | 0 | 0 |
| G3 | 3 | 0 | 0 |
| G4 | 4 | 0 | 0 |
| G5 | 4 | 0 | 0 |
| G6 | 4 | 0 | 0 |
| G7 | 4 | 0 | 0 |
| G8 | 4 | 0 | 0 |
| G9 | 4 | 0 | 0 |

Files not exactly right:

- none
