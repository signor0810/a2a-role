#!/usr/bin/env python3
"""S4 gate for coach proposals (metric M1 Evidence Fidelity). Deterministic.

Checks every <proposals>/*/PROPOSAL.md front matter against the S0 inventory:
  - required fields and allowed values (scope, layer, change)
  - each evidence run is in the inventory window and eligible (not abandoned)
  - each quote appears verbatim (whitespace-normalized) in the cited file
  - support.k == number of distinct cited runs; support.n == inventory n_eligible
  - threshold: k >= 2, except deterministic tool proposals (k >= 1)
  - scope engine/caller must not ship role-package files
  - new/changed files contain no absolute paths or run ids (de-specialization lint)
  - at most 3 proposals per run
Exit 0 = all pass; 1 = failures (printed). Writes <proposals>/../verify_evidence.json.

Usage:
  python verify_evidence.py --proposals work/proposals --inventory work/s0/inventory.json [--role-pkg <pkg>]
"""
import argparse
import json
import re
import sys
from pathlib import Path

import yaml

SCOPES = {"target_role", "engine", "caller"}
LAYERS = {"tool", "skill", "lesson", "role_md"}
CHANGES = {"add", "modify", "remove"}
STATUSES = {"NEW", "REPEAT", "CHANGED"}  # v2：和上一輪比；RESOLVED 只寫在報告，不是提案
MAX_PROPOSALS = 3
ABS_PATH = re.compile(r"(\b[A-Za-z]:[\\/]|/(?:Users|home|mnt|d|c)/[^\s]+)")
RUN_ID = re.compile(r"\b20\d{6}-\d{6}_[\w.-]+")
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def front_matter(p: Path):
    text = p.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    if not text.startswith("---\n"):
        raise ValueError("no front matter")
    end = text.find("\n---", 4)
    if end < 0:
        raise ValueError("unterminated front matter")
    return yaml.safe_load(text[4:end]) or {}


def count_lessons(p: Path):
    if not p.exists():
        return 0
    return sum(1 for l in p.read_text(encoding="utf-8").splitlines() if re.match(r"^\s*(\d+\.|-)\s+\S", l))


def check(pdir: Path, inv: dict, ws: Path, role_pkg: Path | None, audit: dict | None = None):
    errs = []
    try:
        fm = front_matter(pdir / "PROPOSAL.md")
    except (OSError, ValueError, yaml.YAMLError) as e:
        return [f"PROPOSAL.md: {e}"], {}
    if fm.get("scope") not in SCOPES:
        errs.append(f"scope={fm.get('scope')!r} not in {sorted(SCOPES)}")
    if fm.get("scope") == "target_role":  # engine/caller tickets have no layer/change
        for key, allowed in (("layer", LAYERS), ("change", CHANGES)):
            if fm.get(key) not in allowed:
                errs.append(f"{key}={fm.get(key)!r} not in {sorted(allowed)}")
    for key in ("id", "symptom", "support", "evidence", "expected_effect", "verify"):
        if not fm.get(key):
            errs.append(f"missing {key}")
    if fm.get("status") not in STATUSES:
        errs.append(f"status={fm.get('status')!r} not in {sorted(STATUSES)}")

    runs = {r["run"]: r for r in inv["runs"]}
    cited = set()
    audit_ok = 0
    for i, ev in enumerate(fm.get("evidence") or [], 1):
        if "audit" in ev:  # v2「先減再加」：證據是 role_audit.py 的 unused 清單
            unused = {u["name"] for u in (audit or {}).get("unused", [])}
            if ev["audit"] not in unused:
                errs.append(f"evidence[{i}] audit item {ev['audit']!r} not in audit.json unused list")
            else:
                audit_ok += 1
            continue
        run, f, q = ev.get("run"), ev.get("file"), ev.get("quote", "")
        if run not in runs:
            errs.append(f"evidence[{i}] run {run} not in inventory window")
            continue
        if not runs[run]["eligible"]:
            errs.append(f"evidence[{i}] run {run} is not eligible (verdict={runs[run]['verdict']})")
        fp = (ws / run / (f or "")).resolve()
        if not str(fp).startswith(str((ws / run).resolve())) or not fp.is_file():
            errs.append(f"evidence[{i}] file {f!r} not found in {run}")
            continue
        if not q or norm(q) not in norm(fp.read_text(encoding="utf-8", errors="replace")):
            errs.append(f"evidence[{i}] quote not found verbatim in {run}/{f}")
            continue
        cited.add(run)

    sup = fm.get("support") or {}
    k, n = sup.get("k"), sup.get("n")
    if k != len(cited):
        errs.append(f"support.k={k} but {len(cited)} distinct runs verified")
    if n != inv["n_eligible"]:
        errs.append(f"support.n={n} but inventory has {inv['n_eligible']} eligible runs")
    det_tool = fm.get("deterministic") is True and fm.get("layer") == "tool"
    audit_removal = fm.get("change") == "remove" and audit_ok > 0 and not cited
    if not audit_removal and len(cited) < (1 if det_tool else 2):
        errs.append(f"threshold: {len(cited)} run(s); need >=2 (or >=1 for deterministic tool)")

    payload = [p for p in pdir.rglob("*") if p.is_file() and p.name != "PROPOSAL.md"]
    if fm.get("scope") in ("engine", "caller") and payload:
        errs.append(f"scope {fm.get('scope')} must not ship role files: {[p.name for p in payload]}")
    for p in payload:
        text = p.read_text(encoding="utf-8", errors="replace")
        added = [l[1:] for l in text.splitlines() if l.startswith("+") and not l.startswith("+++")] if p.suffix in (".diff", ".patch") else text.splitlines()
        for l in added:
            if ABS_PATH.search(l):
                errs.append(f"{p.name}: absolute path in new content: {l.strip()[:80]}")
            if RUN_ID.search(l):
                errs.append(f"{p.name}: run id in new content: {l.strip()[:80]}")
    if fm.get("layer") == "lesson" and fm.get("change") == "add" and role_pkg:
        if count_lessons(role_pkg / "LESSONS.md") + 1 > 30:
            errs.append("LESSONS.md would exceed 30 rules; propose MERGE/PRUNE instead")
    return errs, fm


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--proposals", required=True, type=Path)
    ap.add_argument("--inventory", required=True, type=Path)
    ap.add_argument("--role-pkg", type=Path)
    ap.add_argument("--audit", type=Path, help="role_audit.py 的 audit.json（刪除類提案需要）")
    a = ap.parse_args()

    inv = json.loads(a.inventory.read_text(encoding="utf-8"))
    ws = Path(inv["ws"])
    dirs = sorted(d for d in a.proposals.iterdir() if d.is_dir()) if a.proposals.is_dir() else []
    report, failed = {"n_proposals": len(dirs), "proposals": {}}, False
    if len(dirs) > MAX_PROPOSALS:
        print(f"FAIL: {len(dirs)} proposals > max {MAX_PROPOSALS}")
        failed = True
    if not dirs:
        print("NO_ACTION (0 proposals)")
    for d in dirs:
        errs, fm = check(d, inv, ws, a.role_pkg, json.loads(a.audit.read_text(encoding='utf-8')) if a.audit else None)
        report["proposals"][d.name] = {"ok": not errs, "errors": errs, "scope": fm.get("scope"), "layer": fm.get("layer")}
        print(f"{'PASS' if not errs else 'FAIL'}  {d.name}")
        for e in errs:
            print(f"      - {e}")
        failed |= bool(errs)
    ok = sum(1 for v in report["proposals"].values() if v["ok"])
    report["evidence_fidelity"] = ok / len(dirs) if dirs else None
    (a.proposals.parent / "verify_evidence.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"evidence_fidelity={report['evidence_fidelity']}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
