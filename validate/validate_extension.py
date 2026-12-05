"""Separately implemented validator for the sealed SimGNN extension run.

Reads only raw outputs under results/, the dataset zip and the rules in PROTOCOL.md and AMENDMENT-1.md.
Imports nothing from src/ or scripts/.
Usage: validate_extension.py [--out results/extension-validation.json] [--runs train-v1-s0 train-v1-s1 train-v1-s2]
"""
import argparse
import copy
import hashlib
import json
import math
import os
import re
import sys
import zipfile

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIP = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "datasets", "simgnn-aids-old", "AIDS_old.zip")
ZIP_SHA = "2aedfb4d39c0d61d86b882f15623518c55e044b4a09171c3bfd081e052e2bcc0"
MODES = ("full", "s1", "mean")

# Reported in AMENDMENT-1.md: validation mse x 10^-3 per seed, and head weight norms (hist, ntn) for full.
REPORTED_VAL = {0: (14.47, 5.98, 8.62), 1: (4.34, 5.17, 7.04), 2: (5.09, 14.53, 8.66)}
REPORTED_NORMS = {0: (1.71, 1.56), 1: (3.37, 1.80), 2: (2.86, 2.04)}
REPORTED = {"graphs": 779, "pairs": 2700, "train": 1500, "val": 200, "test": 1000,
            "timeouts": 73, "timeouts_train": 41, "timeouts_val": 7, "timeouts_test": 25,
            "val_kept": 193, "test_kept": 975, "test_queries": 100, "pairs_per_query": 10,
            "ordering_seeds_passing": 1}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def node_counts():
    """Graph sizes of the GXL files with 1 to 10 nodes, sorted by file name (PROTOCOL.md Data)."""
    z = zipfile.ZipFile(ZIP)
    names = sorted(n for n in z.namelist() if n.endswith(".gxl") and not n.startswith("__MACOSX"))
    sizes = [len(re.findall(rb"<node ", z.read(n))) for n in names]
    return [s for s in sizes if 1 <= s <= 10]


def check_all(labels, summary, runs, sizes):
    """Return a list of (name, ok, detail). Pure function of its inputs so corruptions can be replayed."""
    out = []

    def add(name, ok, detail):
        out.append((name, bool(ok), detail))

    add("graph count", len(sizes) == REPORTED["graphs"] == summary.get("graphs"),
        f"{len(sizes)} graphs with 1 to 10 nodes; summary {summary.get('graphs')}; reported {REPORTED['graphs']}")
    add("pair count", len(labels) == REPORTED["pairs"] == summary.get("pairs"), f"{len(labels)} label rows")

    by = {s: [r for r in labels if r["split"] == s] for s in ("train", "val", "test")}
    for s in ("train", "val", "test"):
        dead = sum(r["ged"] is None for r in by[s])
        add(f"{s} pairs and timeouts", len(by[s]) == REPORTED[s] and dead == REPORTED[f"timeouts_{s}"],
            f"{len(by[s])} pairs, {dead} timeouts")
    add("total timeouts under 10%", sum(r["ged"] is None for r in labels) == REPORTED["timeouts"]
        and REPORTED["timeouts"] / REPORTED["pairs"] < 0.10, f"{REPORTED['timeouts']} of {REPORTED['pairs']}")
    add("timeouts hit the 60 s limit", all(r["seconds"] >= 60 for r in labels if r["ged"] is None)
        and all(r["seconds"] < 60.5 for r in labels if r["ged"] is not None), "null GED only at >= 60 s")

    bad_n = [r for r in labels if not (0 <= r["i"] < len(sizes) and 0 <= r["j"] < len(sizes))
             or sizes[r["i"]] != r["n_i"] or sizes[r["j"]] != r["n_j"]]
    add("node counts match the dataset", not bad_n, f"{len(bad_n)} rows disagree with GXL node counts")

    train_g = {r["i"] for r in by["train"]} | {r["j"] for r in by["train"]}
    val_q = {r["i"] for r in by["val"]}
    test_q = {r["i"] for r in by["test"]}
    refs_ok = not any(r["j"] in val_q or r["j"] in test_q for r in by["val"] + by["test"])
    disjoint = not (train_g & val_q or train_g & test_q or val_q & test_q)
    caps = len(train_g) <= round(0.6 * len(sizes)) and len(val_q) <= round(0.2 * len(sizes)) + 1 \
        and len(test_q) <= round(0.2 * len(sizes)) + 1
    add("split disjointness", disjoint and refs_ok and caps,
        f"train graphs {len(train_g)}, val queries {len(val_q)}, test queries {len(test_q)}; no partner is a val or test query: {refs_ok}")
    per_q = {}
    for r in by["test"]:
        per_q[r["i"]] = per_q.get(r["i"], 0) + 1
    add("test cohort shape", len(per_q) == REPORTED["test_queries"]
        and all(v == REPORTED["pairs_per_query"] for v in per_q.values()), f"{len(per_q)} queries")
    def unordered(rows):
        return [(min(r["i"], r["j"]), max(r["i"], r["j"])) for r in rows]
    held = unordered(by["val"]) + unordered(by["test"])
    tr = unordered(by["train"])
    add("no duplicate validation or test pairs", len(set(held)) == len(held) and not {r["i"] for r in by["train"]} & (val_q | test_q),
        f"{len(held) - len(set(held))} duplicates in validation and test; training pairs are sampled with replacement "
        f"and repeat {len(tr) - len(set(tr))} of {len(tr)} times (PROTOCOL.md does not require unique training pairs)")
    add("GED bounds", all(r["ged"] is None or (r["ged"] >= abs(r["n_i"] - r["n_j"]) and r["ged"] == int(r["ged"]))
                          for r in labels), "GED integer and at least the node-count difference")

    test_kept = [r for r in by["test"] if r["ged"] is not None]
    val_kept = [r for r in by["val"] if r["ged"] is not None]
    add("kept validation and test pairs", len(val_kept) == REPORTED["val_kept"] and len(test_kept) == REPORTED["test_kept"],
        f"{len(val_kept)} validation, {len(test_kept)} test")
    expect = [(r["i"], r["j"], math.exp(-r["ged"] / ((r["n_i"] + r["n_j"]) / 2))) for r in test_kept]

    passing = 0
    for seed, (preds, prog) in sorted(runs.items()):
        for mode in MODES:
            rows = [p for p in preds if p["seed"] == seed and p["mode"] == mode]
            same = len(rows) == len(expect) and all(
                (p["i"], p["j"]) == (e[0], e[1]) and abs(p["sim"] - e[2]) < 1e-12 for p, e in zip(rows, expect))
            add(f"seed {seed} {mode}: membership, order and similarity", same,
                f"{len(rows)} rows against {len(expect)} kept test pairs; sim = exp(-GED / mean node count)")
            add(f"seed {seed} {mode}: prediction range", rows and all(0.0 <= p["pred"] <= 1.0 for p in rows), "sigmoid output")
        add(f"seed {seed}: no rows from other seeds", all(p["seed"] == seed for p in preds), f"{len(preds)} rows")
        vm = {p["mode"]: p["val_mse"] * 1e3 for p in prog if p.get("seed") == seed}
        rep = dict(zip(MODES, REPORTED_VAL[seed]))
        add(f"seed {seed}: validation mse matches AMENDMENT-1 table",
            set(vm) == set(MODES) and all(abs(vm[m] - rep[m]) <= 0.0051 for m in MODES),
            ", ".join(f"{m} {vm.get(m, float('nan')):.4f}" for m in MODES))
        full = [p for p in prog if p.get("seed") == seed and p.get("mode") == "full"]
        hn, nn = REPORTED_NORMS[seed]
        add(f"seed {seed}: head weight norms match", len(full) == 1 and abs(full[0]["hist_weight_norm"] - hn) <= 0.0051
            and abs(full[0]["ntn_weight_norm"] - nn) <= 0.0051, f"hist {full[0]['hist_weight_norm']:.4f}, ntn {full[0]['ntn_weight_norm']:.4f}" if full else "missing")
        if set(vm) == set(MODES) and vm["mean"] > vm["full"] and vm["mean"] > vm["s1"]:
            passing += 1
    add("ordering check (SimpleMean worse than both attention models)", passing == REPORTED["ordering_seeds_passing"],
        f"{passing} of {len(runs)} seeds pass; rule needs 2 of 3, so the sealed run stops")
    return out, passing


def load(runs_names):
    labels = jsonl(os.path.join(PKG, "results/labels-v1/labels.jsonl"))
    summary = json.load(open(os.path.join(PKG, "results/labels-v1/labels-summary.json")))
    runs = {}
    for name in runs_names:
        preds = jsonl(os.path.join(PKG, "results", name, "predictions.jsonl"))
        prog = jsonl(os.path.join(PKG, "results", name, "progress.jsonl"))
        runs[preds[0]["seed"]] = (preds, prog)
    return labels, summary, runs


def ged_spot_check(labels, n=15):
    """Recompute exact GED for the fastest kept pairs with networkx (unit cost, symbol match), from the zip."""
    try:
        import networkx as nx
    except ImportError:
        return None, "networkx not importable"
    z = zipfile.ZipFile(ZIP)
    names = sorted(x for x in z.namelist() if x.endswith(".gxl") and not x.startswith("__MACOSX"))
    graphs = []
    for name in names:
        text = z.read(name).decode()
        nodes = re.findall(r'<node id="([^"]+)"><attr name="symbol"><string>([^<]*)</string>', text)
        if not 1 <= len(nodes) <= 10:
            continue
        g = nx.Graph()
        for nid, sym in nodes:
            g.add_node(nid, symbol=sym.strip())
        for a, b in re.findall(r'<edge from="([^"]+)" to="([^"]+)"', text):
            g.add_edge(a, b)
        graphs.append(g)
    kept = sorted((r for r in labels if r["ged"] is not None), key=lambda r: r["seconds"])[:n]
    bad = []
    for r in kept:
        got = nx.graph_edit_distance(graphs[r["i"]], graphs[r["j"]], node_match=lambda a, b: a["symbol"] == b["symbol"], timeout=60)
        if got != r["ged"]:
            bad.append((r["i"], r["j"], r["ged"], got))
    return not bad, f"{n - len(bad)} of {n} fastest pairs recomputed exactly; mismatches {bad}"


def corruptions(labels, summary, runs, sizes):
    seed0 = min(runs)
    preds0 = runs[seed0][0]

    def with_preds(fn):
        r = copy.deepcopy(runs)
        r[seed0] = (fn(copy.deepcopy(preds0)), r[seed0][1])
        return labels, summary, r, sizes

    def reorder(p):
        p[0], p[1] = p[1], p[0]
        return p

    def score_change(p):
        p[5]["sim"] += 0.01
        return p

    def membership(p):
        rows = [x for x in p if x["mode"] == "s1"]
        p.remove(rows[3])
        return p

    def val_score_change():
        r = copy.deepcopy(runs)
        for x in r[seed0][1]:
            if x["mode"] == "mean":
                x["val_mse"] += 0.01
        return labels, summary, r, sizes

    def label_flip():
        lab = copy.deepcopy(labels)
        next(x for x in lab if x["split"] == "test")["split"] = "train"
        return lab, summary, runs, sizes

    def ged_change():
        lab = copy.deepcopy(labels)
        next(x for x in lab if x["split"] == "test" and x["ged"] is not None)["ged"] += 1.0
        return lab, summary, runs, sizes

    cases = [("reorder two prediction rows", lambda: with_preds(reorder)),
             ("change one test similarity score", lambda: with_preds(score_change)),
             ("change one validation mse score", val_score_change),
             ("drop one pair from s1 membership", lambda: with_preds(membership)),
             ("flip one test pair split label to train", label_flip),
             ("change one test GED label", ged_change)]
    out = []
    for name, make in cases:
        checks, _ = check_all(*make())
        out.append({"name": name, "rejected": not all(ok for _, ok, _ in checks)})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/extension-validation.json")
    ap.add_argument("--runs", nargs="+", default=["train-v1-s0", "train-v1-s1", "train-v1-s2"])
    a = ap.parse_args()
    labels, summary, runs = load(a.runs)
    sizes = node_counts()
    checks, passing = check_all(labels, summary, runs, sizes)
    zip_sha = sha256(ZIP)
    checks.append(("dataset sha256 matches PROTOCOL.md", zip_sha == ZIP_SHA, zip_sha))
    ok, detail = ged_spot_check(labels)
    checks.append(("exact GED spot check", ok is True, detail))
    files = ["results/labels-v1/labels.jsonl", "results/labels-v1/labels-summary.json"]
    for name in a.runs:
        files += [f"results/{name}/predictions.jsonl", f"results/{name}/progress.jsonl"]
    rec = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": {f: sha256(os.path.join(PKG, f)) for f in files},
        "dataset": {"path": "cache/datasets/simgnn-aids-old/AIDS_old.zip", "sha256": zip_sha},
        "checks": [{"name": n, "ok": o, "detail": d} for n, o, d in checks],
        "corruption_tests": corruptions(labels, summary, runs, sizes),
        "recomputed": {
            "primary_endpoint": None,
            "primary_endpoint_status": "not computed: the sealed ordering check stops the run before analysis "
                                       f"({passing} of 3 seeds pass, 2 needed); test mse was not aggregated",
            "ordering_seeds_passing": passing,
            "decision_category": "stop (ordering check failed)" if passing < 2 else "proceed to analysis",
        },
    }
    rec["passed"] = all(c["ok"] for c in rec["checks"]) and all(t["rejected"] for t in rec["corruption_tests"])
    path = os.path.join(PKG, a.out)
    with open(path, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "failed": [c for c in rec["checks"] if not c["ok"]],
                      "corruption_tests": rec["corruption_tests"]}, indent=1))
    return 0 if rec["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
