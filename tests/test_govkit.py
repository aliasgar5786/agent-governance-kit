import pathlib
import yaml
from govkit.policy import check
from govkit.__main__ import main

ROOT = pathlib.Path(__file__).resolve().parents[1]
POL = yaml.safe_load((ROOT / "policy.yaml").read_text())
BASE = {"owner": "a@x.example", "purpose": "p", "status": "production", "model": "claude-haiku-5-5",
        "data": ["internal"], "tools": [{"name": "mcp:snowflake", "actions": ["read"]}],
        "audit_logging": True, "last_review": "2026-12-01"}


def codes(**kw):
    m = {**BASE, **kw}
    return {f["rule"] for f in check(m, POL, yaml.safe_dump(m))}


def test_clean_manifest_passes():
    assert codes() == set()


def test_each_rule_fires():
    assert "G1" in codes(owner="")
    assert "G2" in codes(tools=[{"name": "mcp:jira", "actions": ["read"]}])
    assert "G3" in codes(tools=[{"name": "mcp:snowflake", "actions": ["write"]}], human_approval=["write"])
    assert "G4" in codes(data=["pii"], tools=[{"name": "slack", "actions": ["read"]}])
    assert "G5" in codes(tools=[{"name": "slack", "actions": ["send"]}])
    assert "G6" in codes(audit_logging=False)
    assert "G7" in codes(last_review="2026-09-13")
    assert "G8" in codes(model="gpt-5")
    m = {**BASE}
    assert "G9" in {f["rule"] for f in check(m, POL, 'password: "Tr4nsit!Harbor2026"')}


def test_boundaries_and_exceptions():
    assert "G7" not in codes(last_review="2026-09-14")                       # exactly 90 days is fine
    assert "G5" not in codes(tools=[{"name": "gmail", "actions": ["send"]}], human_approval=["gmail.send"])
    assert "G5" not in codes(tools=[{"name": "gmail", "actions": ["draft"]}])  # drafts are not gated
    assert "G4" not in codes(data=["pii", "ops_metrics"], tools=[{"name": "slack", "actions": ["read"], "data": ["ops_metrics"]}])
    assert "G5" not in codes(status="development", tools=[{"name": "slack", "actions": ["send"]}])
    assert "G9" not in {f["rule"] for f in check(BASE, POL, "token_budget: 4000\npurpose: password reset help")}


def test_cli_blocks_on_example_registry(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    assert main(["check", "--as-of", "2026-12-13"]) == 1


def test_blind_eval_floor():
    import subprocess, sys
    out = subprocess.run([sys.executable, str(ROOT / "evals/run_eval.py")], capture_output=True, text=True, cwd=ROOT).stdout
    row = next(l for l in out.splitlines() if l.startswith("| govkit"))
    assert row.split("|")[2].strip().startswith(("39/40", "40/40"))
