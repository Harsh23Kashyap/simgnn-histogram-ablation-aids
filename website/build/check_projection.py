"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")

    labels_path = os.path.join(PKG, "results", "labels-v1", "labels.jsonl")
    if hashlib.sha256(open(labels_path, "rb").read()).hexdigest() != data["labels_sha256"]:
        problems.append("labels sha256 differs")
    labels = {}
    for line in open(labels_path):
        row = json.loads(line)
        if row["split"] == "val" and row["ged"] is not None:
            labels[(row["i"], row["j"])] = row
    if len(data["pairs"]) != len(labels):
        problems.append(f"{len(data['pairs'])} pairs projected, {len(labels)} kept validation pairs in labels")
    for p in data["pairs"]:
        row = labels.get((p["i"], p["j"]))
        if row is None:
            problems.append(f"pair {p['i']},{p['j']} not a kept validation pair")
            continue
        if p["ged"] != row["ged"] or p["seconds"] != row["seconds"]:
            problems.append(f"pair {p['i']},{p['j']} ged or seconds differ")
        if len(p["a"]["nodes"]) != row["n_i"] or len(p["b"]["nodes"]) != row["n_j"]:
            problems.append(f"pair {p['i']},{p['j']} node counts differ")
        if abs(p["sim"] - math.exp(-row["ged"] / ((row["n_i"] + row["n_j"]) / 2.0))) > 1e-6:
            problems.append(f"pair {p['i']},{p['j']} similarity differs")

    per_seed = json.load(open(os.path.join(PKG, "results", "rerun.json")))["per_seed"]
    if len(data["runs"]) != len(per_seed):
        problems.append("run count differs")
    for r in data["runs"]:
        src = per_seed.get(f"seed {r['seed']} {r['mode']}")
        if src is None or src["original_val_mse"] != r["val_mse"]:
            problems.append(f"run seed {r['seed']} {r['mode']} differs")

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")

    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
