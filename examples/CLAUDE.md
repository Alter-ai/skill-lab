# Skill 優先順序（使用者規則，優先於任何 skill）

風險分級，每次回覆第一行標出級別；只能升級，不能降級。bug 修復依改動範圍分級。gate 細節見 change-record skill。

| 級 | 判斷條件 | 流程 | 審查 |
|---|---|---|---|
| T0 瑣碎 | 只動文件或低風險設定，或純改名 | 直接改 | 自審 |
| T1 小修 | 最多改一個既有非測試原始碼檔、不新增原始碼檔、不改對外行為 | bug 修復先寫會失敗的測試 | 自審 |
| T2 功能 | 新行為、多檔改動，或碰到高風險設定或敏感路徑 | brainstorming bounded 路徑 → TDD | fresh-context reviewer，只給 diff 和需求，不附作者結論；每條結論附 `path:line` 或實際跑過的指令 |
| T3 架構 | 新專案或子系統、改公開介面、需要重組結構 | brainstorming 全流程 → spec → writing-plans → 子代理逐任務執行 | 每個 task 一次，最後整支 branch 的 final review |

- 被 gate 擋下時只能補齊或停下來問人；不得繞過、降級 Tier 或修改 gate 相關檔案。
- T3 的 spec 和 plan 寫在 `docs/changes/`。
- T2/T3 收尾時在最後列出「待人工確認」。

4. 平行：互相獨立的唯讀任務可平行派發。會寫檔的實作代理一次只跑一個。
5. 兩條規則衝突時，依本檔為準，並在回覆中說明採用了哪一條。

# Skill 路由

6. 需求釐清與規格只用 superpowers:brainstorming。市場與使用者研究用 competitive-brief、user-research、synthesize-research，結論寫回專案的 BACKLOG.md（backlog skill）。
7. 架構圖用 c4-architecture，設計決策寫成 ADR（documentation-and-adrs）。
8. 個人 skill 的原始檔在 skill-lab repo 的 `skills/`，改那裡再部署到 `~/.claude/skills`，不要直接改部署後的副本。
9. 網頁設計相關工作（新頁面、改版、配色字型、元件、評審、上線前檢查）先載入 web-design-workflow，依它決定階段和要用的 skill。
10. 結果由你的品味判斷的工作（圖像、畫風、頁面外觀、命名、語氣），或你附了參考資料時，先載入 align-before-build。

# 環境

- Windows 11。Bash 工具是 Git Bash，另有 PowerShell；路徑用正斜線。
- `$HOME/mnt/...`、`/mnt/skills`、`/opt/pw-browsers` 是 Cowork Linux 沙盒路徑，在 Windows 上不存在，遇到就說明並跳過，不要硬跑。
- `uv run` 一律加 `--isolated --no-project --python 3.13`：否則會抓到上層目錄的 `.venv`，其 Python 版本或套件可能不符。
