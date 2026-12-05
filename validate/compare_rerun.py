"""Compare the clean rerun (results/rerun-v1-s*) with the sealed run (results/train-v1-s*) by the PROTOCOL.md rerun rule.

Rule: per-seed mse within 5% relative and the same decision category. The sealed run stopped at the ordering
check on validation mse, so the compared mse is validation mse and the category is the ordering-check outcome.
Test predictions are compared row by row for identity only; no test mse is computed.
Usage: compare_rerun.py <command> [<command> ...]   (the commands that produced the rerun, recorded verbatim)
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODES = ("full", "s1", "mean")
REL_TOL = 0.05


def jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def stats(prefix):
    val, norms, preds = {}, {}, {}
    for s in (0, 1, 2):
        d = os.path.join(PKG, "results", f"{prefix}-s{s}")
        for r in jsonl(os.path.join(d, "progress.jsonl")):
            val[(s, r["mode"])] = r["val_mse"]
            norms[(s, r["mode"])] = (r["ntn_weight_norm"], r.get("hist_weight_norm"))
        preds[s] = jsonl(os.path.join(d, "predictions.jsonl"))
    passing = sum(val[(s, "mean")] > val[(s, "full")] and val[(s, "mean")] > val[(s, "s1")] for s in (0, 1, 2))
    return val, norms, preds, passing


def main():
    a_val, a_norm, a_pred, a_pass = stats("train-v1")
    b_val, b_norm, b_pred, b_pass = stats("rerun-v1")
    diffs, per = [], {}
    for key in sorted(a_val):
        rel = abs(b_val[key] - a_val[key]) / a_val[key]
        per[f"seed {key[0]} {key[1]}"] = {"original_val_mse": a_val[key], "rerun_val_mse": b_val[key], "relative_difference": rel}
        if rel > REL_TOL:
            diffs.append(f"seed {key[0]} {key[1]} validation mse differs by {rel:.4f} relative")
    cat = {p: "stop (ordering check failed)" if p < 2 else "proceed to analysis" for p in (a_pass, b_pass)}
    if cat[a_pass] != cat[b_pass]:
        diffs.append(f"decision category {cat[a_pass]} against {cat[b_pass]}")
    rows = sum(len(a_pred[s]) for s in a_pred)
    same_rows = sum(x == y for s in a_pred for x, y in zip(a_pred[s], b_pred[s]))
    if any(len(a_pred[s]) != len(b_pred[s]) for s in a_pred):
        diffs.append("prediction row counts differ")
    norm_max = max(abs(x - y) for k in a_norm for x, y in zip(a_norm[k], b_norm[k]) if x is not None)
    rec = {
        "label": "clean rerun",
        "environment": "same locked environment (environment/.venv from uv.lock, no new build); "
                       "PYTHONDONTWRITEBYTECODE=1, python -B, empty PYTHONPYCACHEPREFIX and XDG_CACHE_HOME, PYTHONNOUSERSITE=1",
        "commands": sys.argv[1:],
        "scope": "train_eval.py for seeds 0 1 2 and all three modes (full, s1 control, mean ordering check) on the sealed "
                 "labels-v1, as PROTOCOL.md Rerun tolerance specifies. analyze.py not rerun: the sealed stop rule blocks it in "
                 "both runs. GED labels not regenerated, so the exact-match rule for labels was not exercised.",
        "compared": ["progress.jsonl[seed, mode].val_mse", "ordering-check decision category",
                     "predictions.jsonl rows (identity, informational)", "progress.jsonl weight norms (informational)"],
        "excluded_fields": ["timings", "test mse (not computed: protocol stop)"],
        "tolerances": {"val_mse": "5% relative", "decision_category": "exact"},
        "per_seed": per,
        "decision_category": {"original": cat[a_pass], "rerun": cat[b_pass], "seeds_passing_ordering": [a_pass, b_pass]},
        "identical_prediction_rows": f"{same_rows} of {rows}",
        "max_weight_norm_difference": norm_max,
        "matched": not diffs,
        "differences": diffs,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: rec[k] for k in ("matched", "differences", "decision_category", "identical_prediction_rows")}, indent=1))


if __name__ == "__main__":
    main()
