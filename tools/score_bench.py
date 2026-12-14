#!/usr/bin/env python3
"""Score the coach on the offline benchmark (metrics M2 Diagnosis F1, M3 Routing Accuracy, M4 FAR_neg).

Layout per case (see docs/METRICS.md §2):
  <bench>/<case>/ground_truth.yaml   kind: H|A|S|N ; defects: [{id, scope, layer}]   (N cases: defects: [])
  <bench>/<case>/match.yaml          written by the blinded matcher after the coach ran:
                                     proposals: [{proposal, defect: <id>|null, scope, layer}]
Usage:
  python score_bench.py <bench_dir> [--json out.json]
"""
import argparse
import json
import sys
from pathlib import Path

import yaml


def load(p: Path):
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("bench", type=Path)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()

    tot = {"proposed": 0, "tp": 0, "gt": 0, "found": 0, "routed_ok": 0, "neg": 0, "neg_fa": 0}
    rows = []
    for case in sorted(d for d in a.bench.iterdir() if (d / "ground_truth.yaml").exists()):
        gt = load(case / "ground_truth.yaml")
        defects = {d["id"]: d for d in gt.get("defects") or []}
        mp = case / "match.yaml"
        if not mp.exists():
            rows.append((case.name, gt.get("kind"), "NOT RUN"))
            continue
        props = load(mp).get("proposals") or []
        hits = [p for p in props if p.get("defect") in defects]
        found = {p["defect"] for p in hits}
        routed = sum(1 for p in hits if p.get("scope") == defects[p["defect"]].get("scope")
                     and (defects[p["defect"]].get("scope") != "target_role" or p.get("layer") == defects[p["defect"]].get("layer")))
        tot["proposed"] += len(props)
        tot["tp"] += len(hits)
        tot["gt"] += len(defects)
        tot["found"] += len(found)
        tot["routed_ok"] += routed
        if gt.get("kind") == "N":
            tot["neg"] += 1
            tot["neg_fa"] += bool(props)
        rows.append((case.name, gt.get("kind"), f"proposals={len(props)} hit={len(hits)} found={len(found)}/{len(defects)} routed_ok={routed}"))

    P = tot["tp"] / tot["proposed"] if tot["proposed"] else None
    R = tot["found"] / tot["gt"] if tot["gt"] else None
    F1 = 2 * P * R / (P + R) if P and R else (0.0 if P is not None and R is not None else None)
    res = {
        "M2_precision": P, "M2_recall": R, "M2_f1": F1,
        "M3_routing_acc": tot["routed_ok"] / tot["tp"] if tot["tp"] else None,
        "M4_far_neg": tot["neg_fa"] / tot["neg"] if tot["neg"] else None,
        "counts": tot,
    }
    for r in rows:
        print(f"{r[0]:<28} {r[1] or '?':<2} {r[2]}")
    print(json.dumps(res, indent=2))
    if a.json:
        a.json.write_text(json.dumps({"cases": rows, **res}, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
