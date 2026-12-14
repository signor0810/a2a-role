# 永久 skills

`a2a.py` 的 `sync_native_skills()` 只會掃描**子資料夾內含 `SKILL.md`** 的項目（例如 `skills/my-skill/SKILL.md`），並在啟動時複製到 agent 的原生 skill 資料夾（`.claude/skills/`、`.agents/skills/`、`.cursor/skills/`、`.opencode/skills/`）。

## 如何新增一個 Skill
1. 建立資料夾 `skills/<skill-name>/`（小寫英文與連字號，例如 `skills/parse-logs/`）。
2. 複製本資料夾下的 `TEMPLATE_SKILL.md` 為 `skills/<skill-name>/SKILL.md`。
3. 改寫 YAML front matter 的 `name`（須與資料夾同名）與 `description`，以及實作步驟。
4. 確認該 skill 已同步出現在 `BOOT.md` 的「永久 skills」清單中。

> 註：範本檔案故意命名為 `TEMPLATE_SKILL.md` 放在 `skills/` 根目錄，所以預設啟動 `intern` 時不會載入空白假 skill。
