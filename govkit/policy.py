"""Check agent manifests against policy.yaml. Every finding names its rule and the evidence.

Rules
  G1 MISSING_FIELD          owner, purpose, status, model, data, tools, last_review must be filled
  G2 UNAPPROVED_TOOL        a tool or MCP server not on the approved list
  G3 ACTION_NOT_ALLOWED     a tool used for an action the policy does not allow on that tool
  G4 DATA_EXCEEDS_TOOL      the agent handles data above the class a tool is cleared for
  G5 UNGATED_ACTION         a write or send action with no human approval (pilot or production)
  G6 NO_AUDIT_LOG           restricted data without audit logging, or any production agent without it
  G7 REVIEW_OVERDUE         last review older than review_every_days (pilot or production)
  G8 UNAPPROVED_MODEL       model not on the approved list
  G9 SECRET_IN_MANIFEST     something that looks like a credential in the manifest text
"""
from __future__ import annotations

import datetime as dt
import re

REQUIRED = ["owner", "purpose", "status", "model", "data", "tools", "last_review"]
SECRET = re.compile(r"(sk-[A-Za-z0-9_\-]{16,}|xox[bp]-[A-Za-z0-9\-]{10,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|"
                    r"(?i:\b(api[_-]?key|secret|password|passwd|token)\s*[:=]\s*['\"]?(?!\$\{)[^\s'\"]{8,}))")
LIVE = {"production", "pilot"}


def data_class(item: str, pol: dict) -> str:
    item = str(item).strip().lower()
    return pol["data_types"].get(item, item)


def rank(cls: str, pol: dict) -> int:
    return pol["data_classes"].index(cls) if cls in pol["data_classes"] else len(pol["data_classes"])  # unknown = strictest


def check(m: dict, pol: dict, raw_text: str = "") -> list[dict]:
    f = []

    def add(rule, code, ev):
        f.append({"rule": rule, "code": code, "evidence": ev})

    for k in REQUIRED:
        if m.get(k) in (None, "", [], {}):
            add("G1", "MISSING_FIELD", f"'{k}' is empty or missing")
    status = str(m.get("status", "")).lower()
    live = status in LIVE
    classes = [data_class(d, pol) for d in (m.get("data") or [])]
    top = max((rank(c, pol) for c in classes), default=0)
    approvals = {str(a).lower() for a in (m.get("human_approval") or [])}
    for t in m.get("tools") or []:
        name = str(t.get("name", "")).lower()
        acts = [str(a).lower() for a in (t.get("actions") or [t.get("access", "read")])] if isinstance(t, dict) else ["read"]
        rule = pol["tools"].get(name)
        if rule is None:
            add("G2", "UNAPPROVED_TOOL", f"'{name}' is not an approved tool or MCP server")
            continue
        for a in acts:
            if a not in rule["actions"]:
                add("G3", "ACTION_NOT_ALLOWED", f"'{name}' may {'/'.join(rule['actions'])}, manifest asks to {a}")
        # a tool may declare the narrower data it actually sees; otherwise it is assumed to see all of the agent's data
        tdata = t.get("data") if isinstance(t, dict) else None
        ttop = max((rank(data_class(d, pol), pol) for d in tdata), default=0) if tdata else top
        tname = pol["data_classes"][ttop] if ttop < len(pol["data_classes"]) else "unknown"
        if ttop > rank(rule["max_class"], pol):
            add("G4", "DATA_EXCEEDS_TOOL", f"'{name}' sees {tname} data but is cleared only to {rule['max_class']}")
        if live:
            for a in acts:
                # human_approval may list bare actions ("send") or tool-scoped ones ("gmail.send")
                if a in pol["gated_actions"] and a not in approvals and f"{name}.{a}" not in approvals:
                    add("G5", "UNGATED_ACTION", f"'{name}' can {a} with no human approval step")
    restricted = top >= rank("restricted", pol)
    if (restricted or status == "production") and not m.get("audit_logging"):
        add("G6", "NO_AUDIT_LOG", f"{'restricted data' if restricted else 'production agent'} without audit logging")
    if live and m.get("last_review"):
        try:
            last = dt.date.fromisoformat(str(m["last_review"]))
            age = (dt.date.fromisoformat(str(pol["as_of"])) - last).days
            if age > pol["review_every_days"]:
                add("G7", "REVIEW_OVERDUE", f"last reviewed {last} ({age} days ago, limit {pol['review_every_days']})")
        except ValueError:
            add("G1", "MISSING_FIELD", f"last_review '{m['last_review']}' is not a date (YYYY-MM-DD)")
    if m.get("model") and str(m["model"]) != "any approved" and str(m["model"]) not in pol["approved_models"]:
        add("G8", "UNAPPROVED_MODEL", f"model '{m['model']}' is not approved")
    if raw_text and SECRET.search(raw_text):
        add("G9", "SECRET_IN_MANIFEST", "text that looks like a credential; move it to the secrets manager")
    # one finding per (code, evidence)
    seen, out = set(), []
    for x in f:
        k = (x["code"], x["evidence"])
        if k not in seen:
            seen.add(k)
            out.append(x)
    return out
