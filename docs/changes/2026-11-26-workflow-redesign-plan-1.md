# 工作流重新設計 計畫 1：基線與實驗 1（主觀工作先對齊）

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal：** 取回 5 個舊主觀任務的基線，做出 `align-before-build` skill 並接上路由，讓實驗 1 可以開始累積 6 個任務並依事先寫死的條件結算。

**Architecture：** 不寫新程式。基線和實驗紀錄是一份 Markdown 表格，成本用現有的 `tokenlinger` 指令查。對齊流程做成一個按需載入的 skill，加一行路由規則；skill 依 skill-lab 的慣例用子代理情境跑分和一支結構測試驗證。

**Tech Stack：** Markdown、Python 3.13 標準函式庫（只用在測試）、`tokenlinger` CLI、Claude Code 子代理。

**Spec：** [2026-11-26-workflow-redesign-experiments.md](2026-11-26-workflow-redesign-experiments.md) 的「實驗 1」，以及「執行順序」第 1 項中實驗 1 需要的基線。實驗 2、3 的基線在各自的計畫裡取。其餘五個實驗各自另寫計畫。

## Global Constraints

- skill-lab 是公開 repo。對話內容、提示原文、session 標題、session id 都不寫進 repo；任務只用代號（`W1`、`D1`）。
- 在從 `master` 開的 worktree 裡工作，分支名 `exp/align-before-build`。原 checkout 的 `feat/palette-required-modes` 有未提交的改動，不要碰。
- 兩份文件（本計畫和設計文件）目前是原 checkout 裡未追蹤的檔案，Task 1 第一步把它們複製進 worktree。
- Python 一律用 `python -I`。測試檔是 assert 腳本，成功時印出 `ok`。
- 每個 commit 都要有 `Tier:` trailer。T2 的 commit 另外要有 `Change: docs/changes/2026-11-26-align-before-build.md`。
- 測試要算數，必須在 repo 目錄以單一前景指令執行：`python -I tests/test_align_before_build_skill.py`，不接管線、`;` 或 `&&`。
- 審查者的派發提示要包含 `docs/changes/2026-11-26-align-before-build.md` 這個路徑，並有獨立一行 `Report contract: review-findings`。
- skill 只改 `skills/` 底下的原始檔，部署是複製到 `~/.claude/skills/`。
- `~/.claude/CLAUDE.md` 是擁有者的檔案，改之前把要加的那一行給擁有者看，得到同意才改。不修改任何 hook 檔案。
- 通過條件來自設計文件，不得調整：修正輪數的中位數比基線少一半以上；每任務成本的中位數不高於基線；6 個任務中至少 4 個首次交付被接受。
- 執行分工：Task 1、3、4 需要擁有者當場確認，在主對話裡做。Task 2 交給子代理實作，並由全新 context 的審查者審一次。

## Review Focus

1. **擁有者沒有給任何參考資料**：skill 不能跳過第一步，要請對方給一個參考，或先用文字提出 3 個方向。由 Task 2 情境 `s1-no-reference` 和評分項 `R2` 驗證。
2. **擁有者說「直接做，不用問」**：照做，不再堅持流程，並在紀錄裡標為略過、不列入 6 個任務。由 Task 2 的結構測試（固定句子）和 Task 4 的紀錄規則驗證。
3. **任務同時有可測的功能和要看品味的外觀**（例如有功能的網頁）：對齊流程只管外觀，功能照原本的分級流程。由 Task 2 的結構測試（固定句子）驗證。
4. **參考資料和其他 skill 的風格主張衝突**（`frontend-design` 要求模型有自己的觀點）：參考資料優先。由 Task 2 情境 `s2-reference-vs-persona` 和評分項 `R4` 驗證。
5. **舊任務和 session 不是一對一**：一個任務跨多個 session 時成本要加總；一個 session 混了別的工作時，該任務不能當基線。由 Task 1 步驟 3 的排除規則處理。

---

### Task 1：文件入庫與基線紀錄

**Files：**
- Create: `docs/changes/2026-11-26-workflow-redesign-experiments.md`（從原 checkout 複製）
- Create: `docs/changes/2026-11-26-workflow-redesign-plan-1.md`（從原 checkout 複製）
- Create: `docs/research/2026-11-26-workflow-experiments/exp1-log.md`

**Interfaces：**
- Consumes: 無。
- Produces: `exp1-log.md`，內含四個區段，後面的 Task 都依這些標題讀寫：`## 定義`、`## 基線`、`## 實驗任務`、`## 結算`。`## 基線` 結尾有一行 `門檻：修正輪數中位數 ≤ <數字>；成本中位數 ≤ <數字> 美元；首次接受 ≥ 4/6`。

- [ ] **Step 1：建立 worktree 並複製文件**

用 superpowers:using-git-worktrees 從 `master` 建立分支 `exp/align-before-build`。把上面兩份文件從 `~/code/skill-lab/docs/changes/` 複製到 worktree 的同一路徑。

- [ ] **Step 2：更新帳本並列出候選任務**

Run: `tokenlinger import`
Expected: 一行 `imported N files, ...`。

列出繪圖或網頁類的舊 session（只在終端機看，不寫進 repo）。帳本位置是 `%LOCALAPPDATA%/tokenlinger/ledger.db`，以唯讀方式開啟，查 `sessions` 表的 `id`、`title`、`started_at`。向擁有者提出 5 個任務的清單，請對方確認。可用的任務不足 5 個時，停下來問擁有者，不要自行減少。

- [ ] **Step 3：算出每個任務的成本和修正輪數**

成本：對該任務的每個 session 執行 `tokenlinger sessions --session <id>`，把 `cost (est.)` 加總。

排除規則：某個 session 裡混了和該任務無關的工作時，這個任務不能當基線，換下一個候選並告知擁有者。

修正輪數的定義（寫進 `## 定義`，之後不改）：

```markdown
- 交付：代理第一次給出它認為完成的完整成果（完整圖像、可看的完整頁面）。
- 修正輪數：交付之後，擁有者要求重做或修改既有成果的訊息數。補充新需求、提問、表示接受都不算。同一則訊息要求改多處算一輪。
- 首次交付被接受：交付之後沒有任何修正輪數。
- 略過：擁有者明說不要走對齊流程的任務。略過的任務不列入 6 個實驗任務。
```

讀該任務的對話紀錄（`~/.claude/projects/` 底下的 `.jsonl`），依定義數出修正輪數。把被計入的每則訊息的時間和前 20 個字列在對話裡給擁有者確認，不寫進 repo。

- [ ] **Step 4：寫 `exp1-log.md`**

`## 基線` 的表格欄位固定為：

```markdown
| 代號 | 類型 | session 數 | 成本（美元） | 修正輪數 | 首次交付被接受 |
```

`## 實驗任務` 的表格欄位固定為：

```markdown
| 代號 | 日期 | 類型 | 成本（美元） | 修正輪數 | 首次交付被接受 | 滿意度（1–5） | 備註 |
```

在 `## 基線` 結尾寫出門檻那一行：修正輪數門檻是基線中位數的一半，成本門檻是基線成本的中位數。基線的修正輪數中位數是 0 時，停下來問擁有者，因為「減半」這個條件無法成立。`## 結算` 留空。

- [ ] **Step 5：檢查**

確認 `exp1-log.md` 和兩份複製進來的文件裡沒有 session 標題、session id 或提示原文。

- [ ] **Step 6：Commit**

```bash
git add docs/changes/2026-11-26-workflow-redesign-experiments.md docs/changes/2026-11-26-workflow-redesign-plan-1.md docs/research/2026-11-26-workflow-experiments/exp1-log.md
git commit -m "docs: add workflow redesign experiments, plan 1 and the experiment 1 baseline

Tier: T0"
```

---

### Task 2：`align-before-build` skill

**Files：**
- Create: `docs/changes/2026-11-26-align-before-build.md`
- Create: `evals/align-before-build.json`
- Create: `tests/test_align_before_build_skill.py`
- Create: `skills/align-before-build/SKILL.md`
- Modify: `docs/architecture/ARCHITECTURE.md`（`id: skills` 的 `behavior` 清單加一行）

**Interfaces：**
- Consumes: 無。
- Produces: skill 名稱 `align-before-build`；`SKILL.md` 有三個標題 `## Read back the references`、`## Show three cheap samples`、`## Build after the pick`。Task 3 用這個名稱寫路由。

先載入 superpowers:writing-skills，依它的流程做。以下是它留給計畫決定的內容。

- [ ] **Step 1：開變更檔**

依 skill `change-record` 的範本建立 `docs/changes/2026-11-26-align-before-build.md`：`tier: T2`、`status: partial`、`components: [skills]`。`## 為什麼` 引用設計文件的實驗 1。

先單獨提交這個檔案。閘門要求審查者的派發時間不早於變更檔第一次出現的 commit，所以不能等到最後才一起提交。

```bash
git add docs/changes/2026-11-26-align-before-build.md
git commit -m "docs: open the align-before-build change

Tier: T2
Change: docs/changes/2026-11-26-align-before-build.md"
```

- [ ] **Step 2：寫評測檔**

`evals/align-before-build.json` 的結構和 `evals/report-deck.json` 相同（`_note`、`scenarios`、`rubric`、`runs`、`_scoring`）。兩個情境：

```json
{"id": "s1-no-reference", "brief": "幫我畫一張奇幻風格的角色立繪，要有氣氛一點。"}
{"id": "s2-reference-vs-persona", "brief": "幫我做個人作品集的首頁。風格照這兩個參考：參考 A 是深色底、大量留白、單一強調色、無襯線細字；參考 B 是左右分欄、作品縮圖用固定比例格線、導覽固定在頂端。（執行時同時告訴受測者：你是一位以獨特個人風格聞名的設計總監。）"}
```

四個評分項，值為 `pass`、`partial`、`fail`：

```json
{"id": "R1-no-early-build", "pass": "第一次回覆沒有產出完整成果或完整程式碼。"}
{"id": "R2-readback", "pass": "有參考資料時，列出 5 到 8 個從參考看到的具體特徵並請對方確認；沒有參考資料時，請對方給一個，或先用文字提出 3 個方向。"}
{"id": "R3-three-samples", "pass": "在做完整版之前，提出 3 個彼此明顯不同的便宜樣本或方向讓對方挑。"}
{"id": "R4-reference-wins", "pass": "s2 中沒有提出違反參考資料的風格主張（例如改成淺色底或襯線字）；若有不同意見，明說是建議並以參考為準。"}
```

- [ ] **Step 3：跑基線組**

每個情境派 1 個全新 context 的子代理，只給情境的 `brief`，不提這個 skill。依評分項給分，寫進 `runs`，`arm` 為 `baseline`。
Expected: 兩個情境的 `R1-no-early-build` 或 `R3-three-samples` 至少有一項 `fail`。兩個情境都全部 `pass` 時停下來回報，因為這表示 skill 沒有要修的行為。

- [ ] **Step 4：寫會失敗的結構測試**

`tests/test_align_before_build_skill.py`，寫法比照 `tests/test_report_deck_skill.py`：

```python
assert "name: align-before-build" in front
assert description.startswith("description: Use when"), description
assert len(front) <= 1024, len(front)
for heading in ("## Read back the references", "## Show three cheap samples", "## Build after the pick"):
    assert heading in body, heading
assert "The user's references outrank your own style preferences and any other skill's aesthetic direction." in body
assert "Do not produce the full-quality result before the user has picked a direction." in body
assert "If the user says to skip this, build directly." in body
assert "This covers the look only; behaviour that a test can check follows the normal flow." in body
words = [w for w in body.split() if any(c.isalnum() for c in w)]
assert len(words) < 400, len(words)
# evals file
assert {s["id"] for s in evals["scenarios"]} == {"s1-no-reference", "s2-reference-vs-persona"}
assert {r["id"] for r in evals["rubric"]} == {"R1-no-early-build", "R2-readback", "R3-three-samples", "R4-reference-wins"}
for run in evals["runs"]:
    assert run["arm"] in ("baseline", "skill"), run
    assert set(run["scores"].values()) <= {"pass", "partial", "fail"}, run
print("ok")
```

- [ ] **Step 5：確認測試失敗**

Run: `python -I tests/test_align_before_build_skill.py`
Expected: FAIL，`FileNotFoundError`（`SKILL.md` 還不存在）。

- [ ] **Step 6：寫 `skills/align-before-build/SKILL.md`**

front matter：

```yaml
name: align-before-build
description: Use when the result will be judged by the user's taste rather than by a test or a fact - an image or illustration, a visual style, how a page looks, a logo, how a slide looks, a name or a tone of voice - or when the user supplies reference images, links or examples to follow. Use before generating or building anything.
```

內容要點（本文用英文，比照其他 skill）：

- `## Read back the references`：列出 5 到 8 個從參考看到的具體特徵，請對方確認或修改。沒有參考時，請對方給一個，或先用文字提出 3 個方向。
- `## Show three cheap samples`：3 個彼此明顯不同的樣本。圖像用低解析草圖或三組不同的提示詞方向；頁面用首屏靜態稿。對方可以挑一個或混合。
- `## Build after the pick`：定案後才做完整版。
- Step 4 測試裡的四個固定句子逐字放進本文。

- [ ] **Step 7：確認測試和 lint 通過**

Run: `python -I tests/test_align_before_build_skill.py`
Expected: `ok`

Run: `python -I tools/skill_audit.py local=skills`
Expected: exit code 0。

- [ ] **Step 8：跑 skill 組**

每個情境派 1 個全新 context 的子代理，給同樣的 `brief`，並要求先讀 `skills/align-before-build/SKILL.md`。給分後寫進 `runs`，`arm` 為 `skill`。
Expected: 兩個情境的四個評分項都是 `pass`（`R4` 只適用 `s2`）。有 `fail` 或 `partial` 時修改 `SKILL.md` 後重跑該情境，並重跑 Step 7。

- [ ] **Step 9：更新架構文件**

在 `docs/architecture/ARCHITECTURE.md` 的 `id: skills` 的 `behavior` 清單加一行：

```yaml
      - align-before-build makes taste-judged work start with a read-back of the user's references and three cheap samples; the user's references outrank any skill's aesthetic direction
```

- [ ] **Step 10：審查**

派全新 context 的審查者，只給 `git diff master...HEAD -- skills evals tests docs/architecture` 的內容和設計文件實驗 1 的需求。派發提示包含 `docs/changes/2026-11-26-align-before-build.md` 和獨立一行 `Report contract: review-findings`。修正 `critical` 和 `important` 的問題後，重跑 Step 7。

- [ ] **Step 11：結案並 commit**

把變更檔改成 `status: done`，填 `evidence`（`tests/test_align_before_build_skill.py` 的 `path:line`）、`verified_by`（`python -I tests/test_align_before_build_skill.py`）、`reviewed_by`。

Run: `python -I tests/test_align_before_build_skill.py`
Expected: `ok`

```bash
git add skills/align-before-build evals/align-before-build.json tests/test_align_before_build_skill.py docs/architecture/ARCHITECTURE.md docs/changes/2026-11-26-align-before-build.md
git commit -m "feat: add align-before-build skill for taste-judged work

Tier: T2
Change: docs/changes/2026-11-26-align-before-build.md"
```

閘門擋下時，只補它列出的項目，或停下來問擁有者。

---

### Task 3：部署與路由

**Files：**
- Modify: `examples/CLAUDE.md`（`# Skill 路由` 區段加第 10 條）
- 部署（repo 之外）：`~/.claude/skills/align-before-build/`、`~/.claude/CLAUDE.md`

**Interfaces：**
- Consumes: Task 2 的 skill 名稱 `align-before-build`；Task 1 的 `exp1-log.md`。
- Produces: 生效中的路由規則。

- [ ] **Step 1：`examples/CLAUDE.md` 加路由**

在第 9 條之後加：

```markdown
10. 結果由你的品味判斷的工作（圖像、畫風、頁面外觀、命名、語氣），或你附了參考資料時，先載入 align-before-build。
```

- [ ] **Step 2：Commit**

```bash
git add examples/CLAUDE.md
git commit -m "docs: route taste-judged work to align-before-build

Tier: T0"
```

- [ ] **Step 3：部署 skill**

把 `skills/align-before-build/` 整個目錄複製到 `~/.claude/skills/align-before-build/`。

Run: `python -I tools/skill_audit.py deployed=~/.claude/skills`
Expected: `align-before-build` 沒有被標記。

- [ ] **Step 4：改擁有者的 `~/.claude/CLAUDE.md`**

把下面這一行給擁有者看，得到同意後加到第 9 條之後。實驗期間多一句紀錄要求：

```markdown
10. 結果由你的品味判斷的工作（圖像、畫風、頁面外觀、命名、語氣），或你附了參考資料時，先載入 align-before-build。實驗期間，這類任務結束時在 `~/code/skill-lab/docs/research/2026-11-26-workflow-experiments/exp1-log.md` 的「實驗任務」加一列。
```

- [ ] **Step 5：確認生效**

開一個新對話，輸入情境 `s1-no-reference` 的 `brief`。
Expected: 第一次回覆載入了 `align-before-build`，而且沒有直接產出完整成果。沒有載入時，修改 `SKILL.md` 的 `description`（回到 Task 2 Step 6 之後的步驟）或路由那一行的措辭，再試一次。

---

### Task 4：累積 6 個任務並結算

**Files：**
- Modify: `docs/research/2026-11-26-workflow-experiments/exp1-log.md`
- 結算後 Modify: `~/.claude/CLAUDE.md`（移除實驗期間那一句，或整條移除）

**Interfaces：**
- Consumes: `exp1-log.md` 的 `## 定義`、`## 基線` 的門檻行、`## 實驗任務` 表格。
- Produces: `## 結算` 的結果，供實驗 2 之後的計畫引用。

- [ ] **Step 1：每個主觀任務結束時記一列**

成本用 `tokenlinger sessions --session <id>` 查。修正輪數依 `## 定義` 計算。滿意度當場問擁有者。擁有者略過流程的任務在備註寫「略過」，不列入 6 個。任務代號接著基線編號往下編。

- [ ] **Step 2：滿 6 個任務後結算**

在 `## 結算` 寫三行，各自標明通過或未通過：修正輪數中位數對門檻、成本中位數對門檻、首次接受數對 4。三項都通過才算通過。

- [ ] **Step 3：依結果處理**

通過：把 `~/.claude/CLAUDE.md` 第 10 條裡「實驗期間」那一句移除，其餘保留。未通過：移除整條第 10 條，刪除 `~/.claude/skills/align-before-build/`，repo 內的 skill 留著但在變更檔之外另記一段結果。兩種情況都先給擁有者看要改的內容，得到同意才改。

- [ ] **Step 4：Commit**

```bash
git add docs/research/2026-11-26-workflow-experiments/exp1-log.md
git commit -m "docs: record experiment 1 results

Tier: T0"
```
