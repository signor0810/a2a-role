# Coach 設計紀錄（v1 草稿，2026-12-10）

過程：agy 先查 GitHub 上的相關專案並提出立場（`debate/r1_agy.md`），Claude 用本機資料提出 7 點反駁（`debate/r2_prompt.md`），
agy 逐點讓步、辯護或修正（`debate/r2_agy.md`）。Claude 的初始立場在 `debate/claude_position.md`。本檔是收斂後的結論。

## 1. 借用了什麼

| 專案 | 借用 | 不借用 |
|---|---|---|
| [ace-agent/ace](https://github.com/ace-agent/ace)（Agentic Context Engineering） | 診斷（Reflector）與整理（Curator）分開；LESSONS 只做小幅增修、不整檔重寫 | 每個 run 後自動更新 |
| [anthropics/skills](https://github.com/anthropics/skills) `skill-creator` | skill 提案附「該觸發／不該觸發」的測試句；有／無 skill 的 A/B | 讓 coach 自己出題自己評 |
| [TransluceAI/docent](https://github.com/TransluceAI/docent) | map-reduce：逐 trace 抽結構化症狀＋原文，再跨 run 歸納 | 架 web 服務 |
| [gepa-ai/gepa](https://github.com/gepa-ai/gepa) | 用完整 trace 反思；逐案例檢查回歸，不只看平均 | 多代自動搜尋（資料太少會過擬合） |
| [LeapLabTHU/ExpeL](https://github.com/LeapLabTHU/ExpeL) | 成功／失敗對照；ADD/EDIT/MERGE/PRUNE 操作 | 無人審核的規則池 |
| [noahshinn/reflexion](https://github.com/noahshinn/reflexion) | 認清 retro.md 就是 Reflexion 式自述 → 只當線索 | 單一 run 的反思直接進 LESSONS |
| [zorazrw/agent-workflow-memory](https://github.com/zorazrw/agent-workflow-memory) | 從成功 run 抽可重用流程；去專案化 | 只出現一次的流程 |
| [MineDojo/Voyager](https://github.com/MineDojo/Voyager) | skill 驗證過才晉升 | 無限長大的 skill 庫 |
| [ShengranHu/ADAS](https://github.com/ShengranHu/ADAS) | 被退回提案的檔案（避免重提） | 整個 agent 重寫 |
| [jennyzzt/dgm](https://github.com/jennyzzt/dgm) | 在隔離副本重跑、保留 git 血緣 | 自我修改不經人類；其文件記錄了 agent 鑽評測漏洞 |
| [UKGovernmentBEIS/inspect_ai](https://github.com/UKGovernmentBEIS/inspect_ai) | 多次重複、確定性檢查與 LLM 評審分開 | 換掉我們的 runtime |
| [stanfordnlp/dspy](https://github.com/stanfordnlp/dspy)、[zou-group/textgrad](https://github.com/zou-group/textgrad)、Phoenix、Langfuse | 指令是有版本、有評測的產物；把退件追溯到負責的檔案 | 把 ROLE.md 換成程式模組或外部 prompt CMS |

星數與活躍度由 agy 於 2026-12-10 查詢（見 r1），部分為單一來源估計。

## 2. 辯論中改變的決定

| 議題 | agy 原立場 | 本機資料 | 結論 |
|---|---|---|---|
| 主要訊號 | 外部失敗訊號（退件、verdict） | 88% accepted、退件 1 次 | 三層證據：T1 外部結果、**T2 執行痕跡（v1 主力）**、T3 retro 只當線索 |
| 療效量法 | McNemar pass/fail 配對 | 基準失敗太少，配對數到不了 6 | 配對的「摩擦事件數」＋單一症狀的 Beta-Binomial；token／時間只當護欄 |
| benchmark 來源 | 10–15 個歷史案例 | 只有 3–5 個 | 3–5 歷史＋3–4 真實注入＋6–8 半合成拼接＋5–6 負對照 |
| 歸屬 | 只分角色內的層級 | `a2a ack 1` 在多個角色出現 | 先判 scope（target_role／engine／caller）再分層；benchmark 量 routing |
| 重跑驗證 | 交人類前一定要重跑 | evals 全空 | v1 選用；evals ≥ 5 時強制。確定性自檢一律強制 |
| 門檻 | ≥ 2 | ROLE_REVIEW 說 1→LESSONS；舊草稿 ≥ 3 | **≥ 2 個獨立 run**；可重現的工具／環境錯誤 1 次即可（只能提 tool）；k=1 進 watchlist |
| 改寫比例 | 未定 | — | 只看動到的 hunk、token 層級編輯距離 |

## 3. 架構
```
S0 collect_signals.py（確定性）→ inventory.json, excerpts.jsonl
S1 逐 run 抽取（LLM，map）       → s1/<run>.json（T1/T2/T3 symptom＋原文）
S2 跨 run 歸納＋成功對照（LLM）  → clusters（k/N，分版本、分 agent）
S3 歸屬＋門檻＋層級              → proposals／escalations／watchlist
S4 寫提案＋verify_evidence.py    → 0–3 個提案或 NO_ACTION
```
S0 與 S4 的檢查是程式，計數不靠 LLM，所以 M1（Evidence Fidelity）可以每輪自動量。

## 4. 還沒決定
1. coach 的 runtime：目前 claude/opus。benchmark 的比對評審預設用 agy（不同家），coach 本身要不要也允許 agy，等 benchmark 跑過兩家再決定。
2. 採納流程：人類手動合併，或 `a2a promote`（v4 設計中）。`coach_review.jsonl` 由誰寫：建議由合併工具自動寫。
3. cross-role engine 視窗：要不要另開一種「coach 看全部角色、只產 engine 轉交單」的任務模式。


## v2 補充：參考 dr eggbot（2026-12-13）

dr eggbot 是 Lauren Tan（@poteto）做的 Grok Bot，用來設計其他 bot 並定期健檢整個 bot 團隊。它公開的系統提示只有一段話（`elie222/botdirectory.ai` 的 `bots/dr-eggbot.md`），
詳細機制來自社群的拆解與補強版本。下表是 coach v2 借用的部分：

| 來源 | 借用 | coach v2 的對應 |
|---|---|---|
| dr eggbot、`botkitsdev/botkits` 的 design-a-grok-bot | 每個 bot 四段：工作、不是它的工作、語氣、何時醒；拆分測試 | `role_audit.py` 檢查 ROLE.md 四段（改成適合 worker 的：工作／不是它的工作／怎麼證明做完／何時問人） |
| botkits design-a-grok-bot 的 test-and-keep | 每個 bot 4 題固定考題（一般、該拒絕、要問人、沒事安靜），只記過／不過；一次只改一件事；真實卡點變新考題；lesson 先 TRY、第二次有效才 KEEP | `probes.yaml`＋`score_probes.py`；新 LESSON 標 [TRY] |
| botkits design-a-grok-bot 的 correct once | 被糾正一次就要改規則、寫紀錄、告訴使用者 | 糾正追蹤：每則 feedback 判斷要不要變成規則 |
| botkits transcript-healthcheck | 讀對話找卡點信號；先分類計數，重複或代價大才提；摘要 ≤ 5 點；沒事完全不出聲；使用者選了才做 | 已有（v1 的 S1–S4）；報告格式改成一頁、≤ 5 點 |
| botkits routine-healthcheck | 找浪費：太頻繁、沒事也講話、沒人用、重複；報告附可省下的量 | `role_audit.py` 的 unused；提案可以是刪除 |
| `skorten/grokbot-os` 的 fleet-ops | 發現標 NEW／REPEAT／CHANGED／RESOLVED；資料不足寫「無法判斷」，不寫「沒問題」；改完讀回比對 | 提案 `status` 欄位；`too_new_to_judge` 清單 |
| pstack（`PickleBoxer/pstack`）原則 | Subtract Before You Add、Prove It Works、Build the Lever、Explain the Number、Encode Lessons in Structure | 刪除優先；coach 先自己測工具提案；排除假警報；能用腳本擋的不寫成規則 |

不借用：eggbot 會直接建立 bot（coach 不改角色包）；「語氣」一段（a2a 的 worker 不直接面對使用者）；Grok Bot 平台專用的審核卡片與排程設定。
