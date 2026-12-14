# CHANGELOG

## v2（2026-12-13，草稿，未登記）
參考 dr eggbot（Lauren Tan）與社群拆解（botkits 的 design-a-grok-bot、transcript／routine healthcheck，grokbot-os 的 fleet-ops，pstack 原則）。
- **考題（probes）**取代 M1–M8 當主要的進步指標：每個角色 4 題基本題（一般／不該做／該問人／材料不足），加上每個卡點一題；只記過／不過／沒考過，結果要有逐字證據。新工具 `score_probes.py`。
- **體檢**：新工具 `role_audit.py`。檢查 ROLE.md 四段（工作／不是它的工作／怎麼證明做完／何時問人）、skill／tool 實際呼叫次數（只算加入後的 run）、LESSONS TRY／KEEP、feedback 清單。
- **先減再加**：提案可以是 `change: remove`，證據來自 audit；排序時刪除優先。
- **糾正追蹤**：每則 feedback 判斷要不要變成規則。
- **狀態標籤**：提案標 NEW／REPEAT／CHANGED，報告寫 RESOLVED。新 LESSON 先標 [TRY]。
- **排除假警報**：說「沒用」「壞了」之前先排除量錯，寫進報告。
- **一頁報告**取代長報告：分數一行、重點 ≤ 5、提案 ≤ 3 附勾選框、需要你決定、下一步。沒事只交一行 NO_ACTION。
- `verify_evidence.py`：新增 `status` 必填、`change: remove`、`--audit` 的刪除類證據。
- 第一次實跑：reporter（`D:/scratch/coach_temp/20261213-manual_reporter/`）。8 題過 2、不過 4、沒考過 2；3 個提案通過閘門；排除 4 個假警報。
  人類決定：採用 02-sibling-links、交付路徑選 B（都進 reporter v7）；01、03 未選。下次要在 v7 的 run 重考 R6、R7。

## v1（2026-12-10，草稿，未登記）
- ROLE.md 改寫成 S0–S4 流程：確定性盤點 → 逐 run 抽取（T1 外部結果／T2 執行痕跡／T3 retro 只當線索）→ 歸納＋成功對照
  → 歸屬（target_role／engine／caller）＋門檻（≥ 2 個獨立 run；可重現工具錯誤 1 次）＋層級（tool→skill→lesson→role_md）
  → 0–3 個提案或 NO_ACTION，交件前跑 `verify_evidence.py`。
- 新工具：`collect_signals.py`、`verify_evidence.py`、`score_bench.py`。
- 新文件：`docs/DESIGN.md`（借用的 GitHub 專案與決定）、`docs/METRICS.md`（量化 coach 的 8 項指標與 benchmark）、`docs/debate/`（Claude × agy 兩輪辯論原文）。
- 根據：本機 2026-12-10 盤點，各角色 9–18 個 run、88% accepted、退件 1 次 → 以執行摩擦為主要訊號、不用通過率量療效。
  門檻從 ≥ 3 改為 ≥ 2：reporter 台股配色問題在 11 個 run 中出現 3 次，≥ 3 在其他角色會漏掉。

## v0
- 從 a2a_base/role_template 建立
