"""Check a pair comparison exported by the site against data.json, claims.json and the sealed GED labels. Exit 1 on any problem."""
import hashlib
import json
import math
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)


def main(path):
    exp = json.load(open(path))
    data_path = next(p for p in (os.path.join(SITE, "dist", "data.json"), os.path.join(SITE, "public", "data.json")) if os.path.exists(p))
    data = json.load(open(data_path))
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    labels_path = os.path.join(PKG, "results", "labels-v1", "labels.jsonl")
    labels = {}
    for line in open(labels_path):
        row = json.loads(line)
        if row["split"] == "val" and row["ged"] is not None:
            labels[(row["i"], row["j"])] = row
    problems = []
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the site data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    if exp.get("labels_sha256") != hashlib.sha256(open(labels_path, "rb").read()).hexdigest():
        problems.append("labels_sha256 does not match results/labels-v1/labels.jsonl")
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= claim_ids:
        problems.append("claim_ids missing or unknown")
    pairs = exp.get("pairs") or []
    if not 1 <= len(pairs) <= 2:
        problems.append("expected one or two pairs")
    for p in pairs:
        row = labels.get((p.get("i"), p.get("j")))
        if row is None:
            problems.append(f"pair {p.get('i')},{p.get('j')} is not a kept validation pair")
            continue
        if p.get("ged") != row["ged"] or p.get("n_i") != row["n_i"] or p.get("n_j") != row["n_j"]:
            problems.append(f"pair {p['i']},{p['j']}: ged or node counts differ from the labels")
        sim = math.exp(-row["ged"] / ((row["n_i"] + row["n_j"]) / 2.0))
        if abs(p.get("sim", -1) - sim) > 1e-6:
            problems.append(f"pair {p['i']},{p['j']}: similarity {p.get('sim')} differs from exp(-GED / mean nodes) = {sim:.6f}")
    if len(pairs) == 2 and abs(exp.get("ged_difference", 1e9) - (pairs[1]["ged"] - pairs[0]["ged"])) > 1e-9:
        problems.append("ged_difference is not pair B minus pair A")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(pairs)} pairs)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
