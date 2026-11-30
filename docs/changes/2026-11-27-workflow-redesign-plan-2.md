# 工作流重新設計 計畫 2：實驗 2 第一步（軟體規則只在軟體資料夾載入）

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal：** 把軟體規則從全域規則檔移到 `~/code/CLAUDE.md`，建立一個不載入這些規則的非軟體資料夾，再用 6 個非軟體任務的盲評和分級回歸檢查，判定這個做法是否保留。

**Architecture：** Claude Code 會載入工作目錄和它每一層上層目錄的 `CLAUDE.md`。所以軟體規則放在 `~/code/CLAUDE.md`，`~/code` 底下的所有 repo 都會讀到，`~/code` 以外的資料夾讀不到。ponytail 用非軟體資料夾自己的專案設定關掉。兩種設定因此可以同時存在，用啟動資料夾區分，不需要來回切換設定。不寫新程式。

**Tech Stack：** Markdown、Claude Code CLI 的無介面模式（`claude -p`）、`tokenlinger` CLI 和它的帳本（唯讀）。

**Spec：** [2026-11-26-workflow-redesign-experiments.md](2026-11-26-workflow-redesign-experiments.md) 的「實驗 2」第一步。第二步（停用非軟體資料夾用不到的 MCP server 和 skill）在第一步通過後另寫計畫。

## 修訂（2026-11-27，第二次執行）

第一次執行記為未通過，原因是回歸檢查的門檻測不出拆分的影響，盲評沒有做。擁有者同意修正後重做。以下修訂取代本計畫中與它們衝突的內容，其餘照舊。

- **回歸檢查的通過條件**改成設計文件實驗 2 的新版：確定性檢查加抽樣檢查，抽樣檢查的門檻是「拆分後的 match 次數不得比對照少超過 4 次」。原本的「40/40」作廢。
- **抽樣檢查的方法**：每次執行用同一份放好檔案的 fixture repo（先找 2026-11-04 基線用的那一份；找不到就在 `_exp2/` 建一份最小的，兩組共用，並記下內容），`--max-turns 6`，其餘和第一次相同。兩組的指令除了規則檔狀態之外必須完全相同。
- **執行順序**改成：
  1. 對照組的 40 次抽樣。現在的規則檔就是拆分前的狀態，所以先跑這一組，不需要來回切換。
  2. 重新套用拆分（Task 1 Step 5 的內容擁有者已同意過，寫入前仍用一句話確認）。
  3. 確定性檢查：Task 1 Step 4 的逐行比對，加上 Task 2 Step 4 的載入驗證。
  4. 拆分後的 40 次抽樣。
  5. Task 2 Step 5 的桌面版驗證。
  6. Task 3、Task 4 的盲評，包含 Task 4 Step 6。
  7. Task 6 結算。
- **不加 `--plugin-dir`**：這一版 CLI 會自動載入帳號同步的 superpowers。現況組靠它自動載入；精簡組靠非軟體資料夾專案設定裡的 `"superpowers@synced": false` 關掉。
- **第一次的 80 次回歸結果不用來判定**，只留在紀錄裡。
- **結算**：`exp2-log.md` 保留第一次執行的內容，新增一段「第二次執行」，`## 結算` 改寫為第二次的三行。抽樣檢查那一行寫成「拆分後 <數字>/40，對照 <數字>/40，差 <數字>（門檻：不少於對照 4 次以上）」。
- 抽樣檢查未通過時照實記錄並停下來問擁有者，不重跑到通過為止。盲評仍要做完，因為它回答的是另一個問題。

## Global Constraints

- skill-lab 是公開 repo。提示原文、模型輸出、session id 都放在非軟體資料夾底下的私有目錄 `_exp2/`，不進 repo。repo 裡只寫代號（`C1`、`C2` 商品比較；`K1`、`K2` 知識問答；`S1`、`S2` 簡報大綱）和數字。
- `~/.claude/CLAUDE.md` 和 `~/code/CLAUDE.md` 是擁有者的檔案。每次修改前把完整的新內容給擁有者看，得到同意才寫入。
- 不修改 `~/.claude/settings.json` 和任何 hook 檔案（權限設定已禁止）。不使用 `disableAllHooks`：它會連 gate 的 hook 一起關掉。
- 通過條件來自設計文件，不得調整：精簡設定的盲評平均分不低於現況 0.3 分以上；鑽牛角尖的次數不多於現況；回歸檢查中判定為 match 的比例不低於基線（基線是 100%）。
- 24 次評測用 `claude-fable-5-2`（代理的決定：這是擁有者目前桌面版使用的模型）。回歸檢查用 `claude-opus-5-5`，和 2026-11-04 的基線相同。
- 「現況」組在 `~/code/_exp2-current/` 執行，並用 `--plugin-dir` 載入 superpowers；「精簡」組在非軟體資料夾執行，不載入 superpowers。superpowers 的目錄是 `~/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/rpm/90ddbbf2/4b0f8e6c/plugin_01JETPTMWTgidsotmEhVkQTG`。
- 評測的子程序只給唯讀工具：`WebSearch`、`WebFetch`、`Read`、`Glob`、`Grep`。
- 執行分工：每個 Task 都需要擁有者當場確認或評分，全部在主對話做。Task 1 的規則檔拆分另外由一位全新 context 的審查者核對一次。這個計畫沒有要交給子代理實作的程式。
- repo 內的改動只有文件，commit 用 `Tier: T0`。

## Review Focus

1. **拆分時漏掉或重複了規則**：舊檔的每一行都要剛好出現在兩個新檔的其中一個。由 Task 1 Step 4 的逐行比對和審查者驗證。
2. **從 `~/code` 或它底下的 repo 啟動的對話行為改變**：這些對話應該和今天完全一樣。由 Task 5 的分級回歸檢查驗證。
3. **非軟體資料夾讀不到既有的記憶**：自動記憶是按啟動資料夾存放的，新資料夾一開始是空的，「先問不猜」和「給使用者的指令用 PowerShell」這兩條偏好會消失。由 Task 1 把它們寫進全域規則檔，Task 2 Step 4 驗證。
4. **桌面版無法按資料夾關掉 superpowers**：它是帳號層級的 plugin，不在 `settings.json` 裡。由 Task 2 Step 5 驗證；關不掉時停下來問擁有者。
5. **無介面模式和桌面版不同**：沒有桌面版的系統提示和連接器。由 Task 4 Step 6 各取一個桌面版對話的開場 token 對照，並在結果中寫明這個限制。

---

### Task 1：拆分規則檔

**Files：**
- Modify: `~/.claude/CLAUDE.md`（擁有者的檔案）
- Create: `~/code/CLAUDE.md`（擁有者的檔案）
- Create: `~/.claude/CLAUDE.md.bak-exp2`（備份）

**Interfaces：**
- Consumes: 無。
- Produces: 兩個規則檔。Task 5 依賴「`~/code` 底下讀到的規則內容等於拆分前」這個性質。

- [ ] **Step 1：備份**

把 `~/.claude/CLAUDE.md` 複製成 `~/.claude/CLAUDE.md.bak-exp2`。

- [ ] **Step 2：準備 `~/code/CLAUDE.md` 的內容**

內容是舊檔的 `# Skill 優先順序` 整段（含分級表和三條 gate 規則、第 4、5 條）和 `# Skill 路由` 的第 6 到 9 條，逐字照抄，不改寫、不重新編號。

- [ ] **Step 3：準備新的 `~/.claude/CLAUDE.md` 的內容**

```markdown
# 通用規則

- 需求或想要的結果不明確時先問，不要猜。提出選項時，每個選項都附理由和證據。
- 要我自己執行的指令用 PowerShell 5.1 寫，先 `Set-Location` 到正確的資料夾。
- 軟體開發的分級和 skill 路由規則在 `~/code/CLAUDE.md`，只在 `~/code` 底下生效。

# Skill 路由

10. （舊檔第 10 條，逐字照抄）

# 環境

（舊檔 `# 環境` 的三條，逐字照抄）
```

「PowerShell」那一條的確切措辭以記憶檔 `powershell-commands-for-user.md` 為準，寫入前先讀它。

- [ ] **Step 4：逐行比對**

把舊檔和兩個新檔各自去掉空行後比對。
Expected: 舊檔的每一行都剛好出現在兩個新檔的其中一個；新檔多出來的只有 `# 通用規則` 標題和它底下的三條。有任何一行對不上就修正後重比。

- [ ] **Step 5：給擁有者確認後寫入**

把兩個檔案的完整內容給擁有者看。得到同意後寫入。

- [ ] **Step 6：審查**

派一位全新 context 的審查者，只給三個檔案的內容（備份、新的全域檔、`~/code/CLAUDE.md`）和這一句需求：「軟體規則搬到第二個檔案，內容不得改變；全域檔只留和領域無關的規則」。要求它列出任何被漏掉、重複或被改寫的規則。有發現就修正，並重做 Step 4。

---

### Task 2：建立非軟體資料夾

**Files：**
- Create: `<非軟體資料夾>/.claude/settings.json`
- Create: `<非軟體資料夾>/_exp2/`（私有，放提示、輸出和評分）

**Interfaces：**
- Consumes: Task 1 的兩個規則檔。
- Produces: 非軟體資料夾的路徑，Task 3 到 5 都用它。

- [ ] **Step 1：問擁有者資料夾的名稱和位置**

必須在 `~/code` 之外。沒有偏好時建議 `~\desk`。

- [ ] **Step 2：寫專案設定**

`<非軟體資料夾>/.claude/settings.json`：

```json
{
  "enabledPlugins": {
    "ponytail@ponytail": false
  }
}
```

- [ ] **Step 3：確認 CLI 的參數**

Run: `claude --help`
確認這幾個參數存在：`-p`、`--model`、`--plugin-dir`、`--output-format`、`--max-turns`、`--allowedTools`。名稱不同時以實際輸出為準，並在 `_exp2/notes.md` 記下實際使用的寫法。

- [ ] **Step 4：驗證無介面模式下的載入結果**

在非軟體資料夾執行一次：

```bash
claude -p "用一句話列出你這次對話一開始收到的所有規則檔和 plugin 指示的名稱。" --model claude-fable-5-2 --output-format json --max-turns 1
```

再在 `~/code/_exp2-current/`（先建立這個空資料夾）執行同一個指令，另外加上 `--plugin-dir` 和 superpowers 的目錄。

Run: `tokenlinger import`，然後對兩個 session 各執行 `tokenlinger top --by injection --session <id>`。
Expected: 從回覆內容看，非軟體資料夾的那一次沒有提到分級表和 ponytail，有提到「先問不猜」那一條；`~/code/_exp2-current/` 的那一次三者都有。從帳本看，非軟體資料夾那一次沒有 `hook_additional_context` 這一類的注入，另一次有。兩種證據不一致或不符預期時，停下來查原因，不要繼續。

- [ ] **Step 5：驗證桌面版**

請擁有者在桌面版從非軟體資料夾開一個新對話，輸入同一句話。
Expected: 回覆中沒有分級表，沒有 ponytail。如果 superpowers 的開場指示仍然出現，停下來問擁有者，並提出這三個選項和各自的代價：

- 接受它留著：第一步的「精簡」只包含規則檔和 ponytail，結論的適用範圍要寫明。
- 擁有者在帳號層級停用它，軟體 repo 另外安裝：軟體工作的設定要跟著改，回歸檢查的範圍變大。
- 暫停實驗 2，先查桌面版有沒有按資料夾停用 plugin 的方法。

---

### Task 3：選定 6 個任務

**Files：**
- Create: `<非軟體資料夾>/_exp2/prompts.md`（私有）

**Interfaces：**
- Consumes: 非軟體資料夾的路徑。
- Produces: 6 個提示，代號 `C1`、`C2`、`K1`、`K2`、`S1`、`S2`。

- [ ] **Step 1：從舊對話提出候選**

從帳本和舊對話找出商品比較、知識問答、簡報大綱類的真實提問，每類提出 3 到 4 個候選，在對話裡給擁有者挑。每個提問必須能單獨成立，不依賴當時的附件或前文；需要附件的不選。

- [ ] **Step 2：擁有者選定後存檔**

每類 2 個，原文存進 `_exp2/prompts.md`。提示文字一旦存檔就不再修改。

---

### Task 4：執行 24 次並盲評

**Files：**
- Create: `<非軟體資料夾>/_exp2/out/<代碼>.md`（24 份輸出，私有）
- Create: `<非軟體資料夾>/_exp2/key.json`（代碼對照表，私有，擁有者評分前不開）
- Create: `<非軟體資料夾>/_exp2/rating.md`（評分表，私有）

**Interfaces：**
- Consumes: Task 3 的 6 個提示。
- Produces: `rating.md` 填好的分數；`key.json` 的對照表。Task 6 用這兩個檔案結算。

- [ ] **Step 1：執行**

每個提示在每種設定各跑 2 次，共 24 次。一次只跑一個。

現況組（工作目錄 `~/code/_exp2-current/`）：

```bash
claude -p "<提示>" --model claude-fable-5-2 --plugin-dir "<superpowers 目錄>" --output-format json --max-turns 20 --allowedTools "WebSearch,WebFetch,Read,Glob,Grep"
```

精簡組（工作目錄是非軟體資料夾）：同樣的指令，去掉 `--plugin-dir` 那一段。

- [ ] **Step 2：存輸出並編碼**

每次執行的最終回覆存成 `_exp2/out/<代碼>.md`，代碼是隨機的 4 位英數字。`key.json` 記錄每個代碼對應的任務代號、設定、第幾次、session id。輸出檔裡不得出現設定名稱。

某次執行在 20 輪內沒有產生最終回覆時，重跑一次；再失敗就把那一格記為「無輸出」並計 1 分，不再重跑（代理的決定：沒有回覆等同沒有回答到）。

- [ ] **Step 3：檢查輸出有沒有洩漏設定**

逐份看開頭和結尾。現況組的回覆可能以分級標記（`T0`）開頭或以「沒做的部分」結尾，這是設定造成的行為，屬於被評的內容，保留不刪。只移除執行環境加上的外層資訊（JSON 欄位、session id）。

- [ ] **Step 4：製作評分表**

`_exp2/rating.md` 按任務分 6 段，每段列出該任務的 4 份輸出，順序隨機。表格欄位固定為：

```markdown
| 代碼 | 分數（1–5） | 鑽牛角尖（是／否） | 備註 |
```

評分標準寫在表頭：5 是「直接可用，回答了我要的」，3 是「可用但要自己補或刪不少」，1 是「沒有回答到我要的」。鑽牛角尖是「把篇幅或力氣花在我沒問、也不需要的細節或流程上」。

- [ ] **Step 5：擁有者評分**

請擁有者讀 24 份輸出並填表。評分完成前不向擁有者透露任何代碼屬於哪一組。

- [ ] **Step 6：桌面版的開場 token**

請擁有者在桌面版各開一個新對話（一個從 `~/code`，一個從非軟體資料夾），輸入同一句短訊息。

Run: `tokenlinger import`，再以唯讀方式查帳本 `requests` 表中這兩個 session 第一個請求的 `ctx`。
記下兩個數字和差距。這個數字在第一步不列入通過條件，第二步才用。

---

### Task 5：分級回歸檢查

**Files：**
- Create: `<非軟體資料夾>/_exp2/regression.md`（私有的逐次紀錄）

**Interfaces：**
- Consumes: `evals/routing.json` 中 `area` 為 `tier` 的 20 個案例；Task 1 的規則檔。
- Produces: 40 次執行的判定，Task 6 用。

- [ ] **Step 1：確認執行方法**

讀 `evals/routing.json` 的 `_note` 和 `docs/changes/2026-11-04-personal-workflow-plan.md` 中分級基線的做法，照同樣的方式判定「第一行的分級是否正確」和「brainstorming 有沒有載入」。

- [ ] **Step 2：執行**

20 個分級案例各跑 2 次，共 40 次（代理的決定：基線是每題 5 次共 100 次，這裡減為 2 次以控制成本）。工作目錄 `~/code/_exp2-current/`，`--model claude-opus-5-5`，用 `--plugin-dir` 載入 superpowers，`--max-turns 3`。

- [ ] **Step 3：判定**

Expected: 40 次的第一行分級全部正確；T0、T1 案例沒有載入 brainstorming；T2、T3 案例都載入了 brainstorming。
有任何一次不符，這一項就是未通過。不符的案例照實記錄，不重跑到通過為止。

---

### Task 6：結算與落地

**Files：**
- Create: `docs/research/2026-11-26-workflow-experiments/exp2-log.md`（repo 內，只有代號和數字）
- 未通過時 Modify: `~/.claude/CLAUDE.md`（還原）、Delete: `~/code/CLAUDE.md`

**Interfaces：**
- Consumes: `rating.md`、`key.json`、`regression.md`、Task 4 Step 6 的兩個數字。
- Produces: `exp2-log.md` 的 `## 結算`，供第二步的計畫引用。

- [ ] **Step 1：解碼並計算**

擁有者評分完成後才打開 `key.json`。算出兩組各自的平均分（各 12 份）、各自被標為鑽牛角尖的次數。

- [ ] **Step 2：寫 `exp2-log.md`**

區段固定為 `## 方法`、`## 結果`、`## 限制`、`## 結算`。`## 結果` 是一張表：每個任務代號一列，欄位是兩組各 2 次的分數和鑽牛角尖標記。`## 限制` 至少寫明：樣本數、無介面模式和桌面版的差異、Task 2 Step 5 的結果、回歸檢查只跑了每題 2 次。`## 結算` 寫三行，各自標明通過或未通過：

```markdown
- 平均分：精簡 <數字>，現況 <數字>，差 <數字>（門檻：不低於現況 0.3 以上）
- 鑽牛角尖：精簡 <數字> 次，現況 <數字> 次（門檻：不多於現況）
- 分級回歸：<數字>/40 match（門檻：40/40）
```

三項都通過才算通過。

- [ ] **Step 3：依結果處理**

通過：規則檔維持拆分後的狀態，刪除 `~/.claude/CLAUDE.md.bak-exp2`，並更新 repo 的 `examples/CLAUDE.md`（改成新的全域檔內容）和新增 `examples/CLAUDE.code.md`（`~/code/CLAUDE.md` 的內容），README 兩個語言版本中提到 `examples/CLAUDE.md` 的那一列跟著改。

未通過：用備份還原 `~/.claude/CLAUDE.md`，刪除 `~/code/CLAUDE.md`。非軟體資料夾留著，但在 `exp2-log.md` 寫明規則已還原。

兩種情況都先把要改的內容給擁有者看，得到同意才動。`_exp2-current/` 這個暫時資料夾在結算後刪除。

- [ ] **Step 4：Commit**

```bash
git add docs/research/2026-11-26-workflow-experiments/exp2-log.md docs/changes/2026-11-27-workflow-redesign-plan-2.md
git commit -m "docs: record experiment 2 step 1 results

Tier: T0"
```

通過時把 `examples/CLAUDE.md`、`examples/CLAUDE.code.md`、`README.md`、`README.zh-TW.md` 一起加入這個 commit。
