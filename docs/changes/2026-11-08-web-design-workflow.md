---
tier: T2
status: partial
components: [skills]
evidence:
  - skills/ui-ux-pro-max/scripts/search.py:1
  - skills/impeccable/scripts/impeccable:1
verified_by:
  - C:/Python313/python.exe -I tests/test_skill_audit.py
reviewed_by: []
supersedes: []
---
## 為什麼
維護者要把 `anthropics/skills`、`addyosmani/agent-skills`、`ui-ux-pro-max`、`impeccable` 放進網頁設計的工作流。這些 skill 的觸發條件重疊，沒有路由時 18 次自然請求裡 `ui-ux-pro-max` 被選用 0 次，`impeccable` 6 次，而且集中在同一組。

## 行為改變
`skills/` 新增三個 skill：`ui-ux-pro-max`（MIT，commit 4f2dbb67e64969a9a30ab00742f2d55d66ddec2b）、`impeccable`（Apache-2.0，commit 924bbd194d02e5e15a227e75b5901fb0d7a4ecad）和自寫的 `web-design-workflow`。`examples/CLAUDE.md` 新增第 9 條路由規則。網頁設計工作會先載入 `web-design-workflow`，由它指定階段和負責的 skill。

## 決策（含 Rulings）
- 每個階段只有一個負責的 skill，其他 skill 只提供素材；衝突時依 spec、CLAUDE.md、`web-visual-design`、`frontend-design`、`impeccable`、`ui-ux-pro-max` 的順序。
- `tokens.json` 是設計的唯一來源，不使用 `ui-ux-pro-max --persist`。
- `impeccable` 的二進位檔由維護者自己安裝。上游 Setup 第一步會執行下載器，所以 `SKILL.md` 加了一段 Engine check，記錄在 `SOURCE.md`。
- `ui-ux-pro-max` 只取主 skill，不取 slides、banner、brand 等和網頁工作流無關的部分。

## 沒做／已知限制
- 路由評測只跑 `wd-1` 到 `wd-6`，既有 37 條沒有重跑，因為每條都要一個新 session。維護者已知道這偏離 D9「每加一個就重跑」，代價是其他領域的路由退步可能不會被發現。
- `impeccable` 參考文件和腳本的審查結果見審查紀錄；上游二進位檔沒有審查。
