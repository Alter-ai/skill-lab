---
tier: T2
status: done
components: [skills]
evidence:
  - tests/test_align_before_build_skill.py:17
  - tests/test_align_before_build_skill.py:38
verified_by:
  - python -I tests/test_align_before_build_skill.py
  - "manual: 兩個情境、兩組的子代理回覆由協調者依 rubric 評分，回覆原文未保留"
reviewed_by: [fresh-context subagent]
supersedes: []
---
## 為什麼

結果由擁有者品味判定的工作（AI 繪圖、網頁外觀），代理常常用猜的直接做完，還用自己的風格蓋過擁有者給的參考資料，被退回後再重做。[實驗 1](2026-11-26-workflow-redesign-experiments.md) 要驗證「先對齊再做」能不能減少返工，這個變更提供實驗要用的 skill。

## 行為改變

- 新增 skill `align-before-build`：由品味判定的工作，代理先回讀參考資料的 5 到 8 個具體特徵請擁有者確認，再給 3 個明顯不同的便宜樣本讓擁有者挑，定案後才做完整版。

## 決策（含 Rulings）

- 擁有者的參考資料優先於任何 skill 的審美方向；代理有不同意見時只能標明是建議，預設仍照參考。
- 這個 skill 只管外觀；能用測試檢查的行為照原本的流程走。
- 擁有者說跳過就直接做，代理不堅持。
- 審查（一次，全新 context，只給 diff 和需求）：沒有 critical；4 個 important 都處理了。本文加了「先判斷由誰判對錯」的出口，測試補了關鍵指令和評測紀錄的檢查，s2 兩組改成同樣看兩輪評分，評測的限制寫進 `_note`。修正後沒有再派第二次審查。

## 沒做／已知限制

- 路由規則和部署到 `~/.claude/skills` 是另一個 T0 步驟（計畫的 Task 3），不在這個變更內。
- 評測只有兩個情境、每組各跑一次，只能看方向，不能當證明。兩組的差別只出現在 s2 的「三個樣本」和「參考優先」兩項；「沒問就直接做」在基線組沒有重現。其餘限制寫在 `evals/align-before-build.json` 的 `_note`。
- `description` 照計畫逐字使用。審查指出它可能在一般軟體工作誤觸發（附了連結或範例、要命名的時候）；目前只在本文開頭加了「能用測試或事實判定就不適用」的出口，`description` 本身沒有改。
- `align-before-build` 和 `web-design-workflow` 的 `description` 都說自己要先載入，兩者的先後留給路由規則處理。
- 這裡沒有測 skill 會不會自己被觸發。
