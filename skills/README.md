# 永久 skills

每個 skill 一個資料夾：`skills/<name>/SKILL.md`（Agent Skills 格式：YAML front matter 有 `name`、`description`）。
啟動 run 時，a2a 把這裡的 skill **複製**到角色工作區裡 agent 認得的原生位置（例如 `.claude/skills/`），所以 agent 改到的只會是副本。

run 途中想要新的 skill，或想改既有的 skill：在該 run 的 `skills_draft/<name>/SKILL.md` 寫新版本並直接使用，不要改這裡。
