# CHANGELOG

## v7 (2026-12-15)
- 移除 `a2a as intern`／`a2a as --end` 的說明（引擎 2026-12-13 已移除 `as`）：intern 一律由 `a2a call intern` 啟動；`ROLE.md` 的「兩種啟動模式」改成「怎麼被啟動」。
- `role.yaml`：`purpose` 與資產註解同步（資產不存在時 `a2a call` 在派工前就拒絕，exit 2）。
- `README.md`：建立新角色改用 `a2a new-role` ＋ 引擎的 `create_role_guide.md`，不再手動複製與登記；Quick start 章節號改為 §5。
- `ROLE.md`：拿掉寫死的 `D:/Project/a2a/roles/` 路徑。

## v6 (2026-12-07)
- 刪除 `skills/a2a`：派工與驗收手冊改由引擎提供（`base/skills/a2a/`，A2A C 方案），所有可以派工的角色啟動時自動拿到。

## v5 (2026-12-07)
- `skills/a2a`：補上 A2A V5 的派工前預檢、呼叫樹預算（`a2a budget`）、`verify`、`close --recursive`、`degraded:`、usage 的「—」。

## v4 (2026-12-07)
- `ROLE.md`：拿掉「不可呼叫自己 intern」。A2A v3.3 起同名角色可以互叫（每次呼叫都是新的 instance），只受 `max_depth` 限制；不要把收到的任務原封不動轉派。

## v3 (2026-12-07)
- 新增 `skills/a2a/SKILL.md`：呼叫端（派工、收件、驗收、`a2a as`、`doctor --role`、`usage`）的指令與「在哪裡打」。
- `README.md` 開頭改成「拿到之後怎麼用」與「維護 intern」；intern 隨引擎公開。
- `role.yaml`：`vars` 改成 v3.1 的預設值字典；更正資產不存在時的行為（call → launch_failed、as → exit 2）；model 名稱註解提示用 `a2a doctor --role` 驗證。

## v2 (2026-12-06)
- `role.yaml` 移除 `can_call` 與 `callable_by`（A2A v3：省略即表示隊伍內皆可叫、任何上層皆可呼叫）。
- `ROLE.md` 精簡為「溝通、交接、記錄、retro」四件事，明確區分最上層（`a2a as`）與 worker（`a2a call`）兩種用法。
- `README.md` 同步更新 v3 權限與 `a2a as` 說明。

## v1 (2026-12-06)
- 建立基礎角色 `intern`：作為通用助手與全功能標準範本（含通訊能力、skills/mcp/assets/tools/memory/evals 可配置模板）。
