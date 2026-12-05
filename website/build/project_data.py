"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import glob
import hashlib
import json
import math
import os
import xml.etree.ElementTree as ET

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
AIDS_DIR = os.path.join(PKG, "..", "..", "cache", "datasets", "simgnn-aids-old", "AIDS", "data")
RUN_ORDER = ["full", "s1", "mean"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def read_graph(path):
    graph = ET.parse(path).getroot().find("graph")
    nodes, ids = [], {}
    for k, node in enumerate(graph.findall("node")):
        ids[node.get("id")] = k
        nodes.append({
            "s": node.find("attr[@name='symbol']/string").text.strip(),
            "x": float(node.find("attr[@name='x']/float").text),
            "y": float(node.find("attr[@name='y']/float").text),
        })
    edges = [[ids[e.get("from")], ids[e.get("to")]] for e in graph.findall("edge")]
    return {"id": graph.get("id"), "nodes": nodes, "edges": edges}


def small_graphs():
    """Same order and filter as src/data.py load_small_graphs: sorted file names, 1 to 10 nodes."""
    out = []
    for path in sorted(glob.glob(os.path.join(AIDS_DIR, "*.gxl"))):
        g = read_graph(path)
        if 0 < len(g["nodes"]) <= 10:
            out.append(g)
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    rerun = json.load(open(os.path.join(PKG, "results", "rerun.json")))
    assert rerun["matched"] is True, "clean rerun did not match"

    graphs = small_graphs()
    assert len(graphs) == 779, len(graphs)
    pairs = []
    for line in open(os.path.join(PKG, "results", "labels-v1", "labels.jsonl")):
        row = json.loads(line)
        if row["split"] != "val" or row["ged"] is None:
            continue
        gi, gj = graphs[row["i"]], graphs[row["j"]]
        assert len(gi["nodes"]) == row["n_i"] and len(gj["nodes"]) == row["n_j"]
        sim = math.exp(-row["ged"] / ((row["n_i"] + row["n_j"]) / 2.0))
        pairs.append({"i": row["i"], "j": row["j"], "ged": row["ged"], "seconds": row["seconds"], "sim": round(sim, 6), "a": gi, "b": gj})
    assert len(pairs) == 193, len(pairs)

    runs = []
    for seed in (0, 1, 2):
        for mode in RUN_ORDER:
            runs.append({"seed": seed, "mode": mode, "val_mse": rerun["per_seed"][f"seed {seed} {mode}"]["original_val_mse"]})

    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "labels_sha256": sha256(os.path.join(PKG, "results", "labels-v1", "labels.jsonl")),
        "saved_pair": 0,
        "pairs": pairs,
        "runs": runs,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG), len(pairs), "pairs")


if __name__ == "__main__":
    main()
