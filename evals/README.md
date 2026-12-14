# evals

兩種東西：
- `cases/<slug>/`：coach 自己的回歸案例（task.md＋已驗收的 result.md），格式同其他角色。
- `bench/<case>/`：**量 coach 能力的離線 benchmark**（M2 Diagnosis F1、M3 Routing、M4 FAR_neg）。設計見 `docs/METRICS.md` §2。

## bench 案例格式
```
bench/<case>/
  window.yaml         # 給 coach 的輸入：target role、角色包 commit、ws 路徑或 runs/ 快照、since/until
  runs/               # （S、A 類）拼接或注入後的 run 目錄；H、N 類可直接指向真實工作區
  ground_truth.yaml   # kind: H|A|S|N；defects: [{id, scope, layer, note}]；N 類 defects: []
  match.yaml          # coach 跑完後由盲評者（預設 agy）寫：proposals: [{proposal, defect|null, scope, layer}]
```
`ground_truth.yaml` 不可放進 coach run 讀得到的路徑（給 coach 的 task.md 只列 window.yaml 與 runs/）。

評分：`python tools/score_bench.py evals/bench`

## 待建的種子案例（2026-12-10）
H1 reporter 缺 LibreOffice（tool）、H2 stock_data_collector v2 lesson、H3 跨角色 `a2a ack 1`（engine）、
H4 reporter 台股漲跌配色（skill）。詳見 METRICS.md。
