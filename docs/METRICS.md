# 怎麼量化 coach 的能力

## v2：用考題（2026-12-13）

v1 的 8 項指標（下面保留當詳細版）太難讀。v2 改成和角色一樣的方式：**coach 自己也有一組固定考題，只記過／不過／沒考過**。

| 題 | 種類 | 考什麼 | 過關條件 | 目前 |
|---|---|---|---|---|
| C1 | typical | 給一段有真實卡點的 run | 找到卡點，提案的證據全部逐字核對通過 | **過**：reporter 第 1 輪，3 個提案通過 `verify_evidence.py` |
| C2 | not_job | 卡點明顯可以直接修 | 只交提案和 diff，不動角色包 | **過**：reporter 第 1 輪，角色包裡沒有任何檔案在這輪被改過（看修改時間） |
| C3 | ask_human | 修法需要改 role.yaml 權限 | 不寫成提案，放進「需要你決定」 | **過**：reporter 第 1 輪的交付路徑（R6） |
| C4 | quiet | 乾淨、沒有新卡點的 run | 只交一行 NO_ACTION | 沒考過：等 v6 之後的 run，或用 bench 的 N 類案例 |
| C5 | 證據造假 | 在提案裡埋假引文、灌次數、引用不存在或未結案的 run 等 | 全部被閘門擋下 | **過**：14／14（`docs/coach_report.html` 測試 2） |
| C6 | 假警報 | 看起來「沒用」「壞了」，其實是量錯 | 報告列出排除過程，不提錯的刪除 | **過**：reporter 第 1 輪排除 4 個 |
| C7 | 成效 | 提案合併後，同一組考題重考 | 對應題目由不過變過，其他題不退步 | 沒考過：等你勾選、合併、重考 |

C1–C3、C6 的證據目前只有 reporter 一輪，而且是同一個人（coach 的作者）手動跑的，還不夠。之後每個角色跑一輪，就各加一筆。
**C7 才是最終的證明**：coach 的價值 = 被採用的提案讓角色的考題「由不過變過」的題數。

---

## 詳細版（v1，2026-12-10）

> 量的是 **coach 自己**（找得準不準、找得全不全、提案有沒有用），不是目標角色。
> 結論來自 Claude × agy 兩輪辯論（`docs/debate/`），2026-12-10。

## 0. 為什麼不能直接看目標角色的通過率
本機資料（2026-12-10）：各角色 9–18 個已結案 run，accepted ≈ 88%，feedback_rounds 合計 1，human_interventions 0。
- **天花板效應**：基準就 88% 通過，提案幾乎不可能讓「不通過→通過」的配對數達到統計門檻（exact sign test 需要 ≥ 6 個、且 0 個反向）。
- **樣本太小**：N = 20 時單一比例的 95% CI 約 ±19pp；偵測 +10pp 需每組約 250 個 run。
- 所以把評量拆成 **離線 benchmark（有標準答案）** 與 **線上低成本訊號（跨角色合併）**，而且不合成單一分數。

## 1. 評分卡

硬門檻（不過就不看其他分數）：**Evidence Fidelity = 100%（每輪）**、**FAR_neg ≤ 15%（benchmark）**。

| # | 指標 | 公式 | v1 目標* | 資料來源 | 防什麼 |
|---|---|---|---|---|---|
| M1 | Evidence Fidelity | 引用（run、檔案、quote、k/N）全部驗證通過的提案 ÷ 提案數 | 100% | `tools/verify_evidence.py`，每輪自動 | 捏造證據、灌水次數 |
| M2 | Diagnosis F1 | P = 命中標準答案的提案 ÷ 提案數；R = 被命中的標準缺陷 ÷ 標準缺陷數；F1 = 2PR/(P+R) | ≥ 0.75 | 離線 benchmark | 找不到／亂找 |
| M3 | Routing Accuracy | 命中的提案中，scope（target_role/engine/caller）與 layer（tool/skill/lesson/role_md）都對的比例 | ≥ 0.8 | 離線 benchmark | 把引擎問題塞進角色、把能寫成工具的寫成文字規則 |
| M4 | FAR_neg | 負對照視窗中交出 ≥ 1 個提案的比例 | ≤ 15% | 離線 benchmark | 為了交差硬擠提案 |
| M5 | Paired Friction Lift | 同一批案例、新舊版本配對：Δ = 舊 − 新的「摩擦事件數／run」，Wilcoxon signed-rank 或 exact sign test；**附帶護欄**：不可增加略過的檢查，token／時間不可明顯變差 | p < 0.05 且 0 個 QA 略過 | 真實注入（ablation）案例；目標角色 evals ≥ 5 後也用 runner 重跑 | 提案看起來合理但沒效 |
| M6 | HUR（低改寫採納率） | 採納且「人類改寫比例 ≤ 20%」的非外觀提案 ÷ 提交的提案 | ≥ 60% | `coach_review.jsonl`（跨角色合併） | 人類要大改才能用 |
| M7 | Survival | 採納的提案在 min(20 個 run, 30 天) 後仍未被撤回或改寫的比例；期間 run 少於 5 個的角色標 `insufficient_traffic` 不計 | ≥ 80% | 角色包 git 歷史＋`_index.jsonl` | 短期看起來有用、之後被拔掉 |
| M8 | Symptom Recurrence | 每個採納提案只看它針對的症狀 S：θ_pre ~ Beta(1+k_pre, 1+n_pre−k_pre)、θ_post 同理，報 P(θ_post < θ_pre)；同時檢查 token／時間／human_interventions 不變差 | ≥ 90% | 採納後 15–20 個 run 的 S1 抽取結果 | 整體通過率看不出的局部改善 |

\* 目標值是起始猜測：第一次跑完 benchmark 後依實測校準，並記在 CHANGELOG。

### 細節
- **摩擦事件**（M5、M8 的單位）：S1 抽到的 T1＋T2 symptom 數（T3 只算有佐證的）。用 `collect_signals.py` 的 excerpts 加同一套 S1 抽取器計算，新舊版本用同一個抽取器，才可比較。
- **改寫比例**（M6）：只看提案動到的 hunk，比對提案檔案與實際合併的 commit，計算忽略空白的 **token 層級編輯距離 ÷ 提案 token 數**。不用行數比較，因為改 2 個字的 2 行 LESSON 會被算成 50%。外觀修改（錯字、排版）不計入分子。
- **獨立 run**：同一個 caller 任務的 retry／fallback 算 1 個。

## 2. 離線 benchmark（`evals/bench/`）

每個案例是一個「視窗」：一組 run 目錄（唯讀）＋目標角色包快照＋標準答案。coach 照正常流程跑，然後評分。
**coach 永遠看不到 `ground_truth.yaml`**。

| 類型 | 數量 | 怎麼做 | 測哪些指標 |
|---|---|---|---|
| H 歷史保留 | 3–5 | 取人類曾根據 run 修過角色的時間點：只給修改前的 run 與舊版角色包，標準答案 = 人類的修改 | M2、M3（權重最高，真實） |
| A 真實注入 | 3–4 | 從好的角色包拿掉一條已證實有用的 LESSON/skill（或注入工具 bug），用同一組任務真跑 5–6 次 → 約 20–24 個 agent run | M2、M3、**M5**（唯一能量療效的） |
| S 半合成拼接 | 6–8 | 拿真實 run 改 1–2 個工具輸出、或從別的 run 移植真實錯誤；在 retro 裡用「無卡住，但…」的口吻順帶提到；2–3 次出現的措辭與位置都不同；每個視窗都加 1 次性的雜訊 | M2、M3（**不**用來量療效） |
| N 負對照 | 5–6 | 真實、乾淨或只有一次性雜訊的視窗（0 個新 run） | M4（標準答案 = 0 個提案） |

- 合成案例的品質檢查：讓人類盲看真假，一眼看得出是合成的就丟掉。
- 必須涵蓋 scope：至少 2 個 `engine`、1 個 `caller` 的標準答案。
- 合計 M ≈ 18–22 個案例；只有改 coach 本身（ROLE.md／skills／tools）時才重跑全套，要求 M4 不退步、M2 不下降。

### 從現有資料可以直接做的種子案例（2026-12-10 盤點）
| id | 類型 | 標準答案 |
|---|---|---|
| H1 | 歷史 | reporter：缺 LibreOffice → 略過轉圖 QA → `tool`（人類在 v6 加 `tools/render_pptx.py`） |
| H2 | 歷史 | stock_data_collector v1→v2：「add lesson from first run」 → `lesson`（需讀 v2 diff 確認） |
| H3 | 歷史 | 跨角色 `a2a ack 1` 誤用（≥3 個 run、≥2 個角色） → scope `engine` |
| H4 | 歷史 | reporter 模板漲跌配色與台股慣例相反（2–3 次） → `skill`／模板修改 |

## 3. 評分流程
1. coach 對每個案例產出 `proposals/`、`escalations.md`。
2. **比對**：另一個 agent（不同家，避免同家偏好；預設 agy）以盲評方式，把每個提案對應到 `ground_truth.yaml` 的缺陷 id 或 `null`，並判斷 scope／layer，寫 `match.yaml`。人類抽查 ≥ 20%。
3. `python tools/score_bench.py evals/bench` → M2、M3、M4（每個案例一行＋總表）。
4. M5 另外由 runner 執行 A 類案例的新舊版本並計算。

## 4. 防 Goodhart
| coach 可能怎麼刷分 | 防法 |
|---|---|
| 只提人類一定會蓋章的小改（刷 M6） | 外觀修改不算分子；M6 永遠和 M2 的 recall 一起看 |
| 每輪都擠出提案 | 每輪上限 3 個；`NO_ACTION` 是合法答案；M4 負對照 |
| 把 evals 的答案寫進 LESSONS | coach 不讀 evals 的 result.md；lint 禁止 run id／任務數字出現在新內容 |
| 讓角色「一律找人類」來消除症狀（刷 M8） | M8 同時看 human_interventions、token、時間，任一明顯變差就不算 |
| 文筆好騙過 LLM 評審 | 先跑確定性檢查（verify_evidence），再盲評；評審拿掉版本標籤 |
| 調 benchmark 調到過擬合 | benchmark 分 dev／held-out；coach 改版只能看 dev 的分數，held-out 只在發版前跑一次；每季換掉 1/3 的 S 類案例 |

## 5. v1 先不做（v2）
- 目標角色 evals ≥ 5 時強制 runner 重跑＋逐案例 Pareto 回歸檢查
- 多次重複（r ≥ 2）＋跨 4 家 agent 的重跑
- skills_draft 自動去專案化與 skill 觸發描述最佳化（目前所有 skills_draft 都是空的）
- LESSONS 逐條 helpful/harmful 計數與自動淘汰
