# tools

| 腳本 | 階段 | 作用 |
|---|---|---|
| `collect_signals.py` | S0 | 讀目標工作區 `_index.jsonl` 與 run 目錄 → `inventory.json`（每 run 指標、中位數、離群）、`excerpts.jsonl`（T1/T2/T3 候選證據，附檔案:行號） |
| `verify_evidence.py` | S4 | 交件閘門（M1）：quote 逐字存在、k/N 正確、門檻、scope 與檔案相符、去專案化 lint、≤ 3 個提案 |
| `score_bench.py` | 評量 | 依 `ground_truth.yaml`＋`match.yaml` 算 M2/M3/M4 |
| `role_audit.py` | 1 盤點（v2） | ROLE.md 四段是否齊全、skill／tool 實際呼叫次數（讀 Claude session 的 tool_use，只算加入後的 run）、LESSONS TRY／KEEP、feedback 清單 → `audit.json` |
| `score_probes.py` | 4 考題（v2） | 讀 `probes.yaml`，逐字核對每題證據，印出「過／不過／沒考過」；缺基本題或證據對不上就 exit 1 |

只依賴 Python 3.10+ 與 PyYAML（`role_audit.py` 另外會呼叫 git 查某個檔案是哪一版加入的）。腳本內不寫死任何工作區路徑。
