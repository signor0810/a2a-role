# 角色包：coach

這個資料夾是一個角色的**永久定義**，自己是一個 git repo。run 執行中是唯讀的。

| 路徑 | 內容 | 誰改 |
|---|---|---|
| `role.yaml` | purpose、can_call、runtime、工作區路徑 | 你 |
| `ROLE.md` | 做事方式（第二層規範） | 你 |
| `skills/<name>/SKILL.md` | 永久 skill，啟動時同步到 agent 的原生 skill 資料夾 | 經 review 晉升 |
| `tools/` | 永久工具（腳本） | 經 review 晉升 |
| `LESSONS.md`、`memory/` | 角色記憶 | 經 review 合併 |
| `evals/` | 回歸案例（`cases/`）與量 coach 能力的 benchmark（`bench/`） | 你 |
| `docs/` | 設計紀錄（`DESIGN.md`）、指標定義（`METRICS.md`） | 你 |
| `CHANGELOG.md` | 每次版本變更的紀錄 | 你 |

改版流程（只有你會改角色包；coach 的提案放在 coach 自己的工作區）：修改 → `role.yaml` 的 `version` +1 → 寫 CHANGELOG → `git commit`。
