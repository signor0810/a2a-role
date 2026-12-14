# evals（回歸測試集）

每個子資料夾代表一個可重跑驗證的回歸測試案例，通常包含：
- `task.md`：當時指派給本角色的標準任務檔（對齊 `BASE_AGENT.md` §8）
- `result.md`：人類已驗收通過的基準輸出（對齊 `BASE_AGENT.md` §9）
- `verify.py`（選用）：檢查產出格式與不變量的自動化腳本

角色改版（修改 `ROLE.md`、`skills/`、`tools/`）後，重跑 `evals/` 確認沒有退步。
`_template/` 提供一組空白範例供複製。
