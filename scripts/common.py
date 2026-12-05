"""Shared guards for every runner: the seal must match and results are write-once."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")

from prt import integrity  # noqa: E402


def require_seal(pkg=PKG):
    seal = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(seal):
        sys.exit("refusing to run: results/freeze.json missing (protocol not sealed)")
    changed = integrity.check_seal(pkg)
    if changed:
        sys.exit("refusing to run: sealed files changed: " + "; ".join(changed))


def new_run_dir(name, pkg=PKG):
    path = os.path.join(pkg, "results", name)
    if os.path.exists(path):
        sys.exit(f"refusing to overwrite existing run directory {path}")
    os.makedirs(path)
    return path
