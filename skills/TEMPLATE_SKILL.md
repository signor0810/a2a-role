---
name: your-skill-name
description: 一句話說明何時應該觸發並使用這個 skill（符合 Agent Skills / agentskills.io 規範）。
---

# <Skill 名稱>

## 何時使用
- 列出明確的觸發情境（例如：收到特定格式輸入檔、需要執行固定驗證步驟時）。

## 步驟
1. 確認輸入路徑與前置條件。
2. 執行必要指令或呼叫角色工具（例如：`python <快照>/tools/tool_template.py --help`）。
   > 若工具會讀取角色資產，請依 `BOOT.md` 列出的 `<資產名稱>` 實際路徑傳入參數，不可把整個資產資料夾複製到 `work/`。
3. 檢查輸出並將中介產物存到 `work/`。

## 檢查與護欄
- 確保不修改 `<快照>` 與唯讀資產。
- Windows 下執行 Python 輸出中文時，先設定 `PYTHONIOENCODING=utf-8` 或使用檔案輸出。
