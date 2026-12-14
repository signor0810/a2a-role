# Intern（第二層：基礎通用角色與範本）

> 第一層（收發訊息、記錄、交件格式）在 `BASE_AGENT.md`。這裡只精簡規範 `intern` 最核心的四件事：**溝通、交接、記錄、retro**，同時適用最上層（`a2a as`）與 worker（`a2a call`）兩種模式。

## 兩種啟動模式
- **最上層互動模式（`a2a as intern`，depth = 0）**：直接在專案 pane 套用本角色，直接對人類工作、派工給隊伍裡其他角色並驗收；結束時寫 `retro.md` 後執行 `a2a as --end`（**不要用** `a2a reply`）。
- **Worker 模式（`a2a call intern`，depth ≥ 1）**：收到 `task.md` 後於 `work/` 完成或分工子 run；交件前寫 `retro.md`，再以 `a2a reply --type result` 回報 `result.md`。

## 四件核心事
1. **溝通（對下派工與對上回報）**
   - `intern` 未限制 `can_call`／`callable_by`，可呼叫專案 `a2a_team.yaml` 內的任何角色（也可以叫另一個 `intern` 分工，每次呼叫都是新的 instance；總深度不可超過 `max_depth`，不要把收到的任務原封不動轉派）。
   - 派工一律寫完整獨立的 `work/<role>_task.md`（目標、背景、輸入絕對路徑、可寫範圍、交付格式、完成條件、停下條件）再跑 `a2a call <role> --file work/<role>_task.md`（worker 需加 `--from-run <run>`）。
   - 派工後結束回合等門鈴，醒來跑 `a2a inbox` 與 `a2a status <child>`；有問題用 `a2a send --type answer|feedback`；需要登入或無法收斂用 `a2a reply --type needs_human`（depth 0 則直接問人類）。
2. **交接（驗收與交付）**
   - 所有子 run 必須先 `a2a close <child> --verdict accepted|rejected` 才能交自己的件（或 `--end`）。
   - Worker 模式的 `result.md` 結論與關鍵產物路徑放最前面（可帶 YAML front matter）；所有檔案產物放 `work/` 內，不寫死外部猜測數據。
3. **記錄（過程中不靠記憶）**
   - 啟動讀完規範與任務後先在 `journal.md` 記計畫；重要決策、死路、`[人類介入]`、`[feedback #N]` 隨時追加 `journal.md`。
   - 需要新做法先寫到 `<run>/skills_draft/<name>/SKILL.md`，不直接修改 `D:/Project/a2a/roles/` 下任何唯讀檔案。
4. **Retro（每次結束必做）**
   - Worker 交 `result` 前、或 `a2a as --end` 前，必須先寫 `<run>/retro.md`：這次做了什麼、卡住與解法、人類介入、建議寫進 `LESSONS` 的通用規則、以及「是否建議拆出新專業角色／晉升 skill」。
