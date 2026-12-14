# 角色包：intern（基礎角色 ＋ 全功能標準範本）

`intern` 隨 A2A 引擎一起公開，是唯一內建的角色。它有兩個用途：
1. **直接用**：當最上層（`a2a as intern`）或被派工的 worker（`a2a call intern --file task.md`）做一般任務，也能在專案隊伍內派工給其他角色。
2. **當範本**：每個專業角色都從 intern 複製出來，再加上自己的 skill、工具、MCP、資產。

## 拿到之後怎麼用（5 分鐘）

前提：已有 A2A 引擎（`<a2a_base>`）、Herdr、至少一種 agent CLI（claude / agy / cursor-agent / opencode）並已登入。

```bash
# 1. 放好角色包並登記（clone 下來的話用 install-role，它會自動登記）
a2a install-role <這個 repo 的 git URL 或本機路徑> --name intern
a2a roles                                   # 看到 intern v3，沒有 MISSING / DIRTY

# 2. 確認它設定的 agent/model 真的能用（不開 pane，幾秒）
a2a doctor --role intern --fallbacks

# 3. 在你的專案資料夾組隊
cd <你的專案>
a2a team init --roles intern --project <名稱>   # 寫出 a2a_team.yaml、A2A.md、/a2a 指令檔
#   想讓 intern 用 agy：在 a2a_team.yaml 寫 overrides: {intern: {agent: agy, model: "Gemini 4 Hydrogen (Medium)"}}

# 4. 在 Herdr pane 裡開你的 agent（例如 claude），在對話框打：
/a2a intern 把 README.md 摘要成三點，存成 summary.md
#   最上層會寫任務檔、執行 a2a call intern、等門鈴、讀 result.md，再 a2a close
```

更完整的步驟與每一步的實際輸出，見引擎的 `ARCHITECTURE_v3.html` §1 Quick start。
派工、收件、驗收的手冊由引擎提供（`base/skills/a2a/SKILL.md`），啟動時自動放進可以派工的角色；角色包裡不要放自己的 `skills/a2a`。

## 維護 intern

- intern 是所有角色的共同起點：只放**每個角色都該有**的東西（溝通、交接、記錄、retro、a2a 指令）。專業內容放在專業角色裡，不要加回 intern。
- 改版流程：改檔 → `role.yaml` 的 `version` +1 → `CHANGELOG.md` 記一筆 → `git commit` → 在引擎跑一次 `a2a doctor --role intern` 與一次 `a2a call intern`。
- 執行中的 run 用的是快照，改 intern 不影響正在跑的工作；已經從 intern 複製出去的角色不會自動跟著改，要各自手動合併。

---

## 目錄結構與配置方式

| 路徑 | 用途 | 預設狀態 | 如何配置 |
|---|---|---|---|
| `role.yaml` | 角色身分、通訊權限、`mcp`、`assets`、`vars`、`runtime`、`limits` | 已可開機執行 | 編輯對應欄位；詳見檔內逐段註解 |
| `ROLE.md` | 第二層規範（做事方式、溝通流程、完成條件、護欄） | 已備妥通用版 | 依專業領域覆寫職責、護欄與驗收標準 |
| `mcp.json` | 角色專屬 MCP Server 設定 | `{"mcpServers": {}}`（空） | 參考 `mcp.json.example` 複製條目進 `mcpServers`；若用到 `{uv}` / `{mcp_root}` 等變數，記得在 `role.yaml` `vars:` 宣告 |
| `skills/` | Agent Skills（啟動時自動同步到 agent 原生 skill 目錄） | 空（僅含說明與範本） | 建立 `skills/<skill-name>/SKILL.md`（可複製 `skills/TEMPLATE_SKILL.md`） |
| `assets/` | 大型資料庫、外部工具、模型檔（不進 git、不進 run 快照） | 只有 `README.md`（`role.yaml` 設 `assets: {}`） | 放入檔案後，取消 `role.yaml` `assets:` 註解並填入相對路徑；**確認檔案已存在再啟動** |
| `tools/` | 角色專屬永久腳本（進快照，BOOT 會給路徑） | 含 `tool_template.py` | 依需求新增或改寫腳本 |
| `memory/` | 跨專案唯讀角色記憶 | 含 `TEMPLATE.md` | 累積通用參考知識，於 `role.yaml` `memory.read` 引用 |
| `evals/` | 回歸測試集（過去的 `task.md` 與已驗收 `result.md`） | 含 `_template/` | 每個回歸案例建一個子資料夾放 `task.md` 與 `result.md` |
| `LESSONS.md` | 跨專案經驗規則（≤30 條「遇到 X 時做 Y」） | 空 | 由人類審核 worker 的 `retro.md` 後合併 |
| `CHANGELOG.md` | 每次改版的版本紀錄 | `v1` | 修改角色包時同步 `role.yaml` `version` +1 並補紀錄 |

---

## 如何以 `intern` 為範本打造新專業角色

1. 複製本資料夾到 `D:/Project/a2a/roles/<new_role>/`（不要複製 `.git/`）。
2. 修改 `role.yaml`：
   - `name: <new_role>`、`version: 1`、`purpose: ...`
   - `workspace: D:/scratch/<new_role>_temp`
   - 按需求設定 `can_call` 與 `callable_by`（省略 `can_call` = 隊伍內皆可叫；`can_call: []` = 單向 worker；`callable_by` 不可使用 `master`，無角色最上層一律放行）
   - 按需填入 `mcp.json`、`assets:`、`vars:`、`runtime:`
3. 改寫 `ROLE.md`、加入所需 `skills/<name>/SKILL.md` 與 `tools/`。
4. 在新資料夾初始化 git 並登記到 `D:/Project/a2a/base/registry.yaml`：
   ```powershell
   git -C D:/Project/a2a/roles/<new_role> init -q
   git -C D:/Project/a2a/roles/<new_role> add -A
   git -C D:/Project/a2a/roles/<new_role> commit -q -m "Create role <new_role> from intern template"
   ```
   接著在 `D:/Project/a2a/base/registry.yaml` 的 `roles:` 下新增一行：
   ```yaml
     <new_role>: D:/Project/a2a/roles/<new_role>
   ```
5. 驗證設定：執行 `a2a roles`、`a2a doctor --role <new_role>`，再 `a2a setup <new_role>`。
