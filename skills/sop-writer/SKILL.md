---
name: sop-writer
description: Turns a recorded walkthrough or rough notes into a numbered SOP in the company template.
metadata:
  governance:
    owner: sam.k@harborline.example
    status: production
    data: [internal]
    tools: [{name: google_drive, actions: [read, write]}]
    human_approval: [write]
    audit_logging: true
    last_review: 2026-11-10
---
# SOP writer
Write the SOP with numbered steps, an owner per step and a "when it goes wrong" section.
