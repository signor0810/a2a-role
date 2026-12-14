#!/usr/bin/env python3
"""role_audit.py — coach v2 的確定性體檢（不靠 LLM 判斷）。

對一個角色包＋它的工作區產出 audit.json：
  shape     ROLE.md 是否有四段：工作 / 不是它的工作 / 怎麼證明做完 / 何時問人
  usage     每個 skill、tool 在幾個 run 裡被提到（找「從沒用過」的，先減再加）
  lessons   LESSONS.md 條數與 TRY / KEEP 標記
  feedback  每一則人類 feedback（之後由 coach 判斷有沒有變成規則：correct once）
  asks      每個 run 問人的次數（needs_human / question）

用法：
  python role_audit.py --role-pkg <角色包> --ws <工作區> --inventory <s0/inventory.json> --out <dir>
"""
import argparse, json, re, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# 四段式：每段列出可接受的標題或句型（中英都收）
SHAPE = {
    "job":       [r"^#+\s*(職責|工作|Job)\b", r"^#+\s*職責"],
    "not_job":   [r"^#+\s*(不是它的工作|不做的事|Not its job|Anti-?jobs?)", r"(不做|不負責)[^\n]{0,40}(研究|補|改|下結論|發送|發佈)"],
    "done":      [r"^#+\s*(完成條件|驗證|怎麼證明|Done|Verify)"],
    "ask_human": [r"^#+\s*(何時找人類|何時問人|needs_human|When to ask)"],
}
SHAPE_LABEL = {"job": "工作", "not_job": "不是它的工作", "done": "怎麼證明做完", "ask_human": "何時問人"}
TEXT_FILES = ("journal.md", "retro.md", "result.md", "task.md")


def shape_check(role_md: str):
    out = {}
    for part, pats in SHAPE.items():
        hits = [p for p in pats if re.search(p, role_md, re.M)]
        dedicated = bool(hits) and hits[0] == pats[0]
        out[part] = {"label": SHAPE_LABEL[part],
                     "status": "ok" if dedicated else ("partial" if hits else "missing")}
    return out


def run_text(run_dir: Path):
    parts = []
    for f in TEXT_FILES:
        p = run_dir / f
        if p.exists():
            parts.append(p.read_text(encoding="utf-8", errors="replace"))
    for p in sorted((run_dir / "msgs").glob("*.md")) if (run_dir / "msgs").exists() else []:
        parts.append(p.read_text(encoding="utf-8", errors="replace"))
    return "\n".join(parts)


def session_calls(run_dir: Path):
    """回傳這個 run 所有 tool_use 的 (工具名, 輸入字串)；沒有可解析的 session 回 None。"""
    sd = run_dir / "sessions"
    files = sorted(sd.glob("*.jsonl")) if sd.exists() else []
    if not files:
        return None
    out = []
    for f in files:
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                d = json.loads(line)
            except ValueError:
                continue
            c = (d.get("message") or {}).get("content")
            if isinstance(c, list):
                for b in c:
                    if isinstance(b, dict) and b.get("type") == "tool_use":
                        out.append((b.get("name", ""), json.dumps(b.get("input", {}), ensure_ascii=False)))
    return out


def called(kind: str, name: str, call) -> bool:
    tool, inp = call
    inp = inp.replace("\\\\", "/")
    if kind == "skill":
        if tool == "Skill" and name in inp:
            return True
        # skills/*/SKILL.md 一次讀全部：分不出有沒有用到，保守算「讀過」
        return bool(re.search(rf"skills/({re.escape(name)}|\*)/", inp))
    return tool in ("Bash", "PowerShell") and bool(re.search(rf"\b{re.escape(name)}\.(py|ps1|sh|js)\b", inp))


def role_version_now(pkg: Path) -> int:
    m = re.search(r"^version:\s*(\d+)", (pkg / "role.yaml").read_text(encoding="utf-8", errors="replace"), re.M)
    return int(m.group(1)) if m else 0


def added_in_version(pkg: Path, kind: str, name: str):
    """git 裡第一次加入這個 skill／tool 的 commit 當時 role.yaml 的 version；還沒 commit 回 None。"""
    import subprocess
    rel = f"skills/{name}" if kind == "skill" else f"tools/{name}.*"
    try:
        shas = subprocess.run(["git", "-C", str(pkg), "log", "--diff-filter=A", "--format=%H", "--", rel],
                              capture_output=True, text=True, encoding="utf-8").stdout.split()
        if not shas:
            return None
        y = subprocess.run(["git", "-C", str(pkg), "show", f"{shas[-1]}:role.yaml"],
                           capture_output=True, text=True, encoding="utf-8").stdout
        m = re.search(r"^version:\s*(\d+)", y, re.M)
        return int(m.group(1)) if m else None
    except OSError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--role-pkg", required=True, type=Path)
    ap.add_argument("--ws", required=True, type=Path)
    ap.add_argument("--inventory", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()

    inv = json.loads(a.inventory.read_text(encoding="utf-8"))
    runs = inv["runs"]
    run_ids = list(runs.keys()) if isinstance(runs, dict) else [r["run"] for r in runs]
    rinfo = runs if isinstance(runs, dict) else {r["run"]: r for r in runs}
    eligible = [r for r in run_ids if rinfo[r].get("eligible")]

    role_md = (a.role_pkg / "ROLE.md").read_text(encoding="utf-8", errors="replace")
    texts = {r: run_text(a.ws / r) for r in eligible}

    # usage：看「真的呼叫」而不是「有提到」。來源是 Claude 的 sessions/*.jsonl 的 tool_use：
    #   skill 算用過 = Skill 工具點名它，或單獨讀／cat 它的 skills/<name>/ 檔（萬用字元 * 一次讀全部的不算）
    #   tool  算用過 = Bash／PowerShell 指令執行了它
    # 其他 agent 的 session（例如 agy 的 SQLite）讀不了，那些 run 不進分母。
    items = []
    sk = a.role_pkg / "skills"
    if sk.exists():
        items += [("skill", d.name) for d in sorted(sk.iterdir()) if d.is_dir() and not d.name.startswith((".", "_"))]
    tl = a.role_pkg / "tools"
    if tl.exists():
        seen = set()
        for f in sorted(tl.iterdir()):
            if f.is_file() and f.suffix in (".py", ".ps1", ".sh", ".js") and f.stem not in seen:
                seen.add(f.stem)
                items.append(("tool", f.stem))
    calls = {r: session_calls(a.ws / r) for r in eligible}
    parsable = [r for r in eligible if calls[r] is not None]
    cur_ver = role_version_now(a.role_pkg)
    usage = []
    for kind, name in items:
        # 只算「這個東西已經存在」之後的 run，新加的東西不會被誤判成沒用
        since = added_in_version(a.role_pkg, kind, name) or cur_ver
        pool = [r for r in parsable if int(rinfo[r].get("role_version") or 0) >= since]
        used = [r for r in pool if any(called(kind, name, c) for c in calls[r])]
        usage.append({"kind": kind, "name": name, "added_in_version": since,
                      "runs_used": len(used), "n_parsable": len(pool)})

    # lessons
    lp = a.role_pkg / "LESSONS.md"
    lessons = []
    if lp.exists():
        for l in lp.read_text(encoding="utf-8", errors="replace").splitlines():
            if re.match(r"^\s*(\d+\.|-)\s+\S", l):
                tag = "KEEP" if "[KEEP]" in l else "TRY" if "[TRY]" in l else "untagged"
                lessons.append({"text": l.strip()[:120], "tag": tag})

    # feedback 與 asks
    feedback, asks = [], {}
    for r in run_ids:
        md = a.ws / r / "msgs"
        if not md.exists():
            continue
        for p in sorted(md.glob("*-feedback.md")):
            body = p.read_text(encoding="utf-8", errors="replace").strip()
            feedback.append({"run": r, "file": f"msgs/{p.name}", "text": re.sub(r"\s+", " ", body)[:300]})
        n_ask = len(list(md.glob("*-needs_human.md"))) + len(list(md.glob("*-question.md")))
        if n_ask:
            asks[r] = n_ask

    report = {
        "role": a.role_pkg.name,
        "n_eligible": len(eligible),
        "shape": shape_check(role_md),
        "role_md_lines": role_md.count("\n") + 1,
        "usage": usage,
        # 至少 5 個可讀的 run 都沒用到才算「沒用過」；不到 5 個標成資料不足
        "unused": [u for u in usage if u["runs_used"] == 0 and u["n_parsable"] >= 5],
        "too_new_to_judge": [u for u in usage if u["n_parsable"] < 5],
        "lessons": {"count": len(lessons), "cap": 30, "items": lessons},
        "feedback": feedback,
        "asks": asks,
    }
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"role={report['role']}  eligible runs={len(eligible)}  ROLE.md lines={report['role_md_lines']}")
    print("shape: " + ", ".join(f"{v['label']}={v['status']}" for v in report["shape"].values()))
    print("usage (runs that called it / runs with a readable session): "
          + ", ".join(f"{u['name']}({u['runs_used']}/{u['n_parsable']})" for u in usage))
    print(f"unused: {[u['name'] for u in report['unused']] or 'none'}")
    print(f"too new to judge (<5 readable runs since added): {[u['name'] for u in report['too_new_to_judge']] or 'none'}")
    print(f"lessons: {len(lessons)}/30  feedback: {len(feedback)}  runs that asked a human: {len(asks)}")


if __name__ == "__main__":
    main()
