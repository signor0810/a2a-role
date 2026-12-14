#!/usr/bin/env python3
"""S0 inventory for the coach: deterministic, no LLM.

Reads one role workspace (<ws>/_index.jsonl + run dirs) and writes:
  <out>/inventory.json   per-run metrics + role medians + counts
  <out>/excerpts.jsonl   candidate evidence lines, each with run, file, line, tier, kind, text

Usage:
  python collect_signals.py --ws D:/scratch/reporter_temp [--since 20261205] [--until 20261210] --out work/s0
"""
import argparse
import json
import re
import statistics
import sys
from pathlib import Path

# retro.md section headings (prefix match) -> excerpt kind
RETRO_SECTIONS = {
    "卡住或繞路": "friction",
    "人類介入": "human",
    "建議寫進 LESSONS": "suggest_lesson",
    "建議加進 skill": "suggest_skill",
}
EMPTY = re.compile(r"^\s*[-*]?\s*(無|none|n/?a)[。.]?\s*$", re.I)
# journal lines that look like execution friction (T2)
FRICTION = re.compile(
    r"(error|exception|traceback|failed|failure|not found|timeout|timed out|retry|重試|失敗|錯誤|"
    r"找不到|略過|跳過|繞路|改用|fallback|exit code [1-9]|exit=[1-9]|\[人類介入\])",
    re.I,
)


def load_index(ws: Path):
    starts, closes = {}, {}
    idx = ws / "_index.jsonl"
    if not idx.exists():
        sys.exit(f"no _index.jsonl in {ws}")
    for n, line in enumerate(idx.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            print(f"warn: bad json at _index.jsonl:{n}", file=sys.stderr)
            continue
        (starts if e.get("event") == "start" else closes if e.get("event") == "close" else {})[e.get("run")] = e
    return starts, closes


def in_window(run: str, since: str, until: str) -> bool:
    day = run[:8]
    return (not since or day >= since) and (not until or day <= until)


def read_lines(p: Path):
    try:
        return p.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []


def retro_excerpts(run: str, rd: Path):
    out, kind = [], None
    for i, line in enumerate(read_lines(rd / "retro.md"), 1):
        if line.startswith("## "):
            kind = next((k for h, k in RETRO_SECTIONS.items() if line[3:].startswith(h)), None)
            continue
        if kind and line.strip() and not EMPTY.match(line):
            out.append({"run": run, "file": "retro.md", "line": i, "tier": "T3", "kind": kind, "text": line.strip()})
    return out


def journal_excerpts(run: str, rd: Path):
    out = []
    for i, line in enumerate(read_lines(rd / "journal.md"), 1):
        if FRICTION.search(line):
            tier = "T1" if "[人類介入]" in line else "T2"
            out.append({"run": run, "file": "journal.md", "line": i, "tier": tier, "kind": "journal", "text": line.strip()[:500]})
    return out


def feedback_excerpts(run: str, rd: Path):
    out = []
    for f in sorted((rd / "msgs").glob("*feedback*.md")) + sorted((rd / "msgs").glob("*failed*.md")):
        rel = f"msgs/{f.name}"
        for i, line in enumerate(read_lines(f), 1):
            if line.strip() and not line.startswith("---"):
                out.append({"run": run, "file": rel, "line": i, "tier": "T1", "kind": "feedback", "text": line.strip()[:500]})
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ws", required=True, type=Path, help="target role workspace")
    ap.add_argument("--since", default="", help="YYYYMMDD inclusive")
    ap.add_argument("--until", default="", help="YYYYMMDD inclusive")
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()

    starts, closes = load_index(a.ws)
    runs, excerpts = [], []
    for run in sorted(set(starts) | set(closes)):
        if not run or not in_window(run, a.since, a.until):
            continue
        s, c = starts.get(run, {}), closes.get(run, {})
        rd = a.ws / run
        usage = c.get("usage") or {}
        attempts = c.get("attempts") or []
        rec = {
            "run": run,
            "dir_exists": rd.is_dir(),
            "verdict": c.get("verdict", "open"),
            "eligible": bool(c) and c.get("verdict") != "abandoned",
            "role_version": c.get("role_version", s.get("role_version")),
            "agent": s.get("agent") or (attempts[0].get("agent") if attempts else None),
            "model": s.get("model") or (attempts[0].get("model") if attempts else None),
            "attempts": len(attempts),
            "fallback_used": len(attempts) > 1,
            "feedback_rounds": c.get("feedback_rounds"),
            "human_interventions": c.get("human_interventions"),
            "violations": c.get("violations"),
            "duration_s": c.get("duration_s"),
            "tokens_out": usage.get("output"),
            "tokens_in": usage.get("input"),
            "has_retro": (rd / "retro.md").exists(),
        }
        ex = []
        if rd.is_dir():
            ex = retro_excerpts(run, rd) + journal_excerpts(run, rd) + feedback_excerpts(run, rd)
        rec["friction_t1t2"] = sum(1 for e in ex if e["tier"] in ("T1", "T2"))
        rec["retro_claims"] = sum(1 for e in ex if e["tier"] == "T3" and e["kind"] in ("friction", "human"))
        runs.append(rec)
        if rec["eligible"]:
            excerpts += ex

    elig = [r for r in runs if r["eligible"]]

    def med(key):
        vals = [r[key] for r in elig if isinstance(r[key], (int, float))]
        return statistics.median(vals) if vals else None

    medians = {k: med(k) for k in ("duration_s", "tokens_out", "friction_t1t2")}
    for r in elig:
        for k in ("duration_s", "tokens_out"):
            m = medians[k]
            r[f"{k}_x_median"] = round(r[k] / m, 2) if m and isinstance(r[k], (int, float)) else None
        r["outlier"] = any((r.get(f"{k}_x_median") or 0) >= 2 for k in ("duration_s", "tokens_out"))

    by = lambda key: {v: sum(1 for r in runs if str(r[key]) == v) for v in sorted({str(r[key]) for r in runs})}
    inv = {
        "ws": str(a.ws),
        "window": {"since": a.since or None, "until": a.until or None},
        "n_runs": len(runs),
        "n_eligible": len(elig),
        "verdicts": by("verdict"),
        "role_versions": by("role_version"),
        "agents": by("agent"),
        "medians": medians,
        "runs": runs,
    }
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "inventory.json").write_text(json.dumps(inv, ensure_ascii=False, indent=2), encoding="utf-8")
    with (a.out / "excerpts.jsonl").open("w", encoding="utf-8") as f:
        for e in excerpts:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    print(f"runs={len(runs)} eligible={len(elig)} excerpts={len(excerpts)} verdicts={inv['verdicts']} -> {a.out}")


if __name__ == "__main__":
    main()
