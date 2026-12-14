#!/usr/bin/env python3
"""score_probes.py — 角色的固定考題（probes）計分。coach v2 用它把「角色有沒有進步」變成一個數字。

probes.yaml 格式：
  role: reporter
  role_version: 6            # 這份結果是對哪一版
  probes:
    - id: R1
      kind: typical          # typical | not_job | ask_human | quiet | friction
      ask: 把一份 facts 做成內部 html
      pass_if: check_html 通過、分享成功，沒有繞路
      result: pass           # pass | fail | untested
      evidence:              # pass／fail 一定要附；quote 必須逐字出現在該 run 的檔案
        - {run: <run id>, file: retro.md, quote: "..."}

每題只記「過／不過／沒考過」。pass、fail 的證據會被逐字比對，對不上就算錯誤（exit 1）。
用法：python score_probes.py --probes probes.yaml --ws <角色工作區> [--json out.json]
"""
import argparse, json, re, sys
from pathlib import Path

import yaml

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
KINDS = {"typical", "not_job", "ask_human", "quiet", "friction"}
RESULTS = {"pass", "fail", "untested"}
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--probes", required=True, type=Path)
    ap.add_argument("--ws", required=True, type=Path)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    doc = yaml.safe_load(a.probes.read_text(encoding="utf-8"))
    errs, rows = [], []
    base = {"typical", "not_job", "ask_human", "quiet"}
    have = {p.get("kind") for p in doc.get("probes", [])}
    for k in sorted(base - have):
        errs.append(f"missing a base probe of kind {k!r} (every role needs typical, not_job, ask_human, quiet)")
    for p in doc.get("probes", []):
        pid = p.get("id", "?")
        if p.get("kind") not in KINDS:
            errs.append(f"{pid}: kind={p.get('kind')!r} not in {sorted(KINDS)}")
        if p.get("result") not in RESULTS:
            errs.append(f"{pid}: result={p.get('result')!r} not in {sorted(RESULTS)}")
        verified = 0
        for i, ev in enumerate(p.get("evidence") or [], 1):
            fp = (a.ws / ev.get("run", "") / ev.get("file", "")).resolve()
            if not fp.is_file():
                errs.append(f"{pid}: evidence[{i}] file not found: {ev.get('run')}/{ev.get('file')}")
            elif norm(ev.get("quote", "")) and norm(ev["quote"]) in norm(fp.read_text(encoding="utf-8", errors="replace")):
                verified += 1
            else:
                errs.append(f"{pid}: evidence[{i}] quote not found verbatim in {ev.get('run')}/{ev.get('file')}")
        if p.get("result") in ("pass", "fail") and verified == 0:
            errs.append(f"{pid}: result {p.get('result')} needs at least one verified evidence quote")
        rows.append({"id": pid, "kind": p.get("kind"), "result": p.get("result"), "evidence_verified": verified,
                     "ask": p.get("ask", "")})

    count = {r: sum(1 for x in rows if x["result"] == r) for r in RESULTS}
    print(f"{doc.get('role')} v{doc.get('role_version')}: {len(rows)} probes — "
          f"pass {count['pass']}, fail {count['fail']}, untested {count['untested']}")
    for r in rows:
        print(f"  {r['id']:4} {r['kind']:9} {r['result']:8} {r['ask']}")
    for e in errs:
        print("ERROR " + e)
    if a.json:
        a.json.write_text(json.dumps({"role": doc.get("role"), "role_version": doc.get("role_version"),
                                      "count": count, "probes": rows, "errors": errs},
                                     ensure_ascii=False, indent=2), encoding="utf-8")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
