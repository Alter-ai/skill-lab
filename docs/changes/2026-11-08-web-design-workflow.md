---
tier: T2
status: done
components: [skills]
evidence:
  - skills/ui-ux-pro-max/scripts/search.py:1
  - skills/impeccable/scripts/impeccable:1
  - tests/test_impeccable_guard.py:1
verified_by:
  - C:/Python313/python.exe -I tests/test_impeccable_guard.py
  - C:/Python313/python.exe -I tests/test_skill_audit.py
  - "manual: python -I tools/skill_audit.py local=skills 結果 22 skills, 0 flagged"
  - "manual: wd-1 到 wd-6 無介面路由測試，每條 3 次，結果在 evals/routing.json"
reviewed_by: [fresh-context subagent]
supersedes: []
---
## 為什麼
維護者要把 `anthropics/skills`、`addyosmani/agent-skills`、`ui-ux-pro-max`、`impeccable` 放進網頁設計的工作流。這些 skill 的觸發條件重疊，沒有路由時 18 次自然請求裡 `ui-ux-pro-max` 被選用 0 次，`impeccable` 6 次，而且集中在同一組。

## 行為改變
`skills/` 新增三個 skill：`ui-ux-pro-max`（MIT，commit 4f2dbb67e64969a9a30ab00742f2d55d66ddec2b）、`impeccable`（Apache-2.0，commit 924bbd194d02e5e15a227e75b5901fb0d7a4ecad）和自寫的 `web-design-workflow`。`examples/CLAUDE.md` 新增第 9 條路由規則。網頁設計工作會先載入 `web-design-workflow`，由它指定階段和負責的 skill。

## 決策（含 Rulings）
- 每個階段只有一個負責的 skill，其他 skill 只提供素材；衝突時依 spec、CLAUDE.md、`web-visual-design`、`frontend-design`、`impeccable`、`ui-ux-pro-max` 的順序。
- `tokens.json` 是設計的唯一來源，不使用 `ui-ux-pro-max --persist`。
- `impeccable` 的二進位檔由維護者自己安裝。上游 Setup 第一步會執行下載器，所以 `SKILL.md` 加了一段 Engine check；兩個啟動腳本在下載前停止，除非維護者設定 `IMPECCABLE_ALLOW_DOWNLOAD=1`。都記錄在 `SOURCE.md`。
- PRODUCT.md 由核准的設計直接寫成，不跑 `init` 的訪談，避免和 brainstorming 重複，也避免經 `init` 觸發下載器。
- `ui-ux-pro-max` 只取主 skill，不取 slides、banner、brand 等和網頁工作流無關的部分。

## 沒做／已知限制
- `wd-1` 到 `wd-6` 全部判定為 partial：真實 session 驗證了先載入 workflow 和下一個 skill，但回合上限內沒有看到 `critique` 實際跑完，`ui-ux-pro-max` 也沒有被實際執行。基準和加上 skill 後的比較，是用子代理依 skill 描述作答，不是真實 session；真實 session 只跑了加上 skill 之後。
- 路由評測只跑 `wd-1` 到 `wd-6`，既有 37 條沒有重跑，因為每條都要一個新 session。維護者已知道這偏離 D9「每加一個就重跑」，代價是其他領域的路由退步可能不會被發現。
- 上游二進位檔沒有審查。維護者安裝並開啟 hook 之後，它的輸出會被當成指示（`SKILL.md` 的 follow its directives、`live.md` 的 `_instructions`），hook 也會自動執行它；`new-work.md` 提到 telemetry，`visualize.md` 有影像 API 退路。
- `live-browser.js`、`modern-screenshot.umd.js`、`ui-ux-pro-max` 的 `data/` 和 `scripts/tests/` 只做掃描，沒有逐行閱讀。
- 上游的 `.claude/agents/impeccable-*` 沒有引入，`new-work.md` 要派發它們；本工作流不走 `new-work`。
