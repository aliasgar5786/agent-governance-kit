"""Score checkers on the blind set: python evals/run_eval.py

Compares (1) govkit, (2) a schema-only baseline (required fields present, the check most teams start with),
(3) Claude reading the policy and each manifest (preview; saved in evals/preds/claude_review.json).
Per-file truth is the set of rule ids in evals/blind/key.json.
"""
import json, math, pathlib, sys
import yaml
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from govkit.policy import check, REQUIRED

POL = yaml.safe_load((ROOT / "policy.yaml").read_text())
KEY = json.loads((ROOT / "evals/blind/key.json").read_text())
RULES = [f"G{i}" for i in range(1, 10)]


def govkit_pred(path):
    text = path.read_text(); m = yaml.safe_load(text) or {}
    f = check(m, POL, text)
    if str(m.get("status", "")).lower() == "retired":
        f = [x for x in f if x["rule"] == "G9"]
    return sorted({x["rule"] for x in f})


def schema_pred(path):
    m = yaml.safe_load(path.read_text()) or {}
    return ["G1"] if any(m.get(k) in (None, "", [], {}) for k in REQUIRED) and str(m.get("status")) != "retired" else []


def wilson(k, n, z=1.96):
    if not n: return (0, 0)
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return c - h, c + h


def score(preds):
    tp = fp = fn = 0; exact = 0; per = {r: [0, 0, 0] for r in RULES}; misses = []
    flagged_bad = 0; bad = 0; clean_ok = 0; clean = 0
    for f, want in KEY.items():
        got = set(preds.get(f, [])); want = set(want)
        exact += got == want
        if want: bad += 1; flagged_bad += bool(got)
        else: clean += 1; clean_ok += not got
        for r in RULES:
            per[r][0] += r in got and r in want; per[r][1] += r in got and r not in want; per[r][2] += r in want and r not in got
        tp += len(got & want); fp += len(got - want); fn += len(want - got)
        if got != want: misses.append(f"{f}: expected {sorted(want)}, got {sorted(got)}")
    return dict(exact=exact, n=len(KEY), tp=tp, fp=fp, fn=fn, per=per, misses=misses, bad=bad, flagged_bad=flagged_bad, clean=clean, clean_ok=clean_ok)


runs = {"Schema-only baseline": {f: schema_pred(ROOT / f"evals/blind/registry/{f}.yaml") for f in KEY},
        "govkit v0.2 (after one post-hoc fix, see README)": {f: govkit_pred(ROOT / f"evals/blind/registry/{f}.yaml") for f in KEY}}
cp = ROOT / "evals/preds/claude_review.json"
if cp.exists():
    runs["Claude review (preview)"] = json.loads(cp.read_text())
L = ["# Blind evaluation", "", f"40 manifests written by a separate agent that saw only `policy.yaml` and `RULES.md`, never this code. "
     f"{sum(1 for v in KEY.values() if not v)} are compliant, the rest carry 1 to 3 planted violations. Truth = `evals/blind/key.json`.", "",
     "| Checker | Files exactly right | Violations found (recall) | False alarms | Precision | Non-compliant files flagged | Compliant files passed |", "|---|---|---|---|---|---|---|"]
detail = []
for name, p in runs.items():
    s = score(p); lo, hi = wilson(s["exact"], s["n"])
    L.append(f"| {name} | {s['exact']}/{s['n']} ({s['exact']/s['n']:.0%}, CI {lo:.0%} to {hi:.0%}) | {s['tp']}/{s['tp']+s['fn']} ({s['tp']/max(1,s['tp']+s['fn']):.0%}) | {s['fp']} | {s['tp']/max(1,s['tp']+s['fp']):.0%} | {s['flagged_bad']}/{s['bad']} | {s['clean_ok']}/{s['clean']} |")
    detail += ["", f"## {name}", "", "| Rule | Found | False alarm | Missed |", "|---|---|---|---|"] + \
              [f"| {r} | {v[0]} | {v[1]} | {v[2]} |" for r, v in s["per"].items()] + \
              ["", "Files not exactly right:", ""] + ([f"- {m}" for m in s["misses"]] or ["- none"])
out = "\n".join(L + detail) + "\n"
(ROOT / "evals/RESULTS.md").write_text(out)
print("\n".join(L)); print("\n".join(x for x in detail if x.startswith("- ")))
