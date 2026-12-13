# Results

- **Headline:** on 40 agent and skill records written blind by a separate session, the policy checks got **38 of 40** right on first run (39 of 40 after one disclosed fix).
- **What it means:** a pull request that adds a risky agent (unapproved model, customer data sent to the wrong tool, no human approval before sending email) is blocked automatically, with the reason in plain words.
- **Compared with:** checking only that the record is filled in correctly (schema checks) got **16 of 40**.
- **Caveat:** fictional company; the one remaining miss is a deliberate fail-safe (unknown data types are treated as the most sensitive).

Full write-up: [README](../README.md#results-in-plain-english).
[Detailed results](RESULTS.md) The files in this folder are the raw outputs behind these numbers.
