---
name: refund-calculator
description: Works out a pro-rated refund from the contract and posts the credit memo.
metadata:
  governance:
    owner: priya.n@harborline.example
    status: pilot
    data: [financial, customer_contracts]
    tools: [{name: python_sandbox, actions: [read]}, {name: "mcp:netsuite", actions: [write]}]
    human_approval: []
    audit_logging: true
    last_review: 2026-12-05
---
# Refund calculator
Read the contract dates and amounts, compute the pro-rated refund, post the credit memo.
