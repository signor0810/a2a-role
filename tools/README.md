# tools

角色專屬永久工具腳本。啟動時會隨角色包複製到 `<run>/role/tools/`，`BOOT.md` 會提供快照路徑。

- 範本：`tool_template.py`（示範 Windows UTF-8 輸出設定、標準 `--help` CLI 與 JSON 結果格式）。
- 新增或修改後記得更新 `role.yaml` 的 `version`、`CHANGELOG.md` 與 `git commit`。
