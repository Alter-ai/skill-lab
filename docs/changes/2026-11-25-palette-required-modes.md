---
tier: T2
status: done
components: [skills]
evidence:
  - skills/web-visual-design/scripts/palette_check.py:103
  - skills/web-visual-design/scripts/palette_check.py:108
  - skills/web-visual-design/scripts/palette_check.py:124
verified_by:
  - python -I tests/test_palette_check.py
reviewed_by: [fresh-context subagent]
supersedes: []
---
## 為什麼

`palette_check` 一律要求 `light` 和 `dark` 兩個模式都存在。只做單一模式的設計(例如擁有者 2026-11-25 決定只做深色的個人網站)因此永遠結束碼 1,而那個專案的建置會先跑這支腳本。唯一的出路是補一套不會使用的色票,那會讓檔案說謊。

## 行為改變

- `tokens.json` 最上層可以寫 `"required_modes": ["dark"]`,宣告哪些模式必須存在。沒寫時和以前一樣,`light` 和 `dark` 都要有。
- `required_modes` 是空清單、不是清單、或含有非字串或空字串時,回報問題並結束碼 1。
- 檔案裡出現的每個模式仍然都會被檢查,不論有沒有列在 `required_modes`。
- 模式名稱前後有空白也算格式錯誤。
- JSON 巢狀太深時回報「無法讀取」並結束碼 2,不再當掉。這是原本就有的問題,審查時發現,一併修正。
- 對比門檻、顏色數量和配對規則都沒有變。

## 決策（含 Rulings）

- **宣告寫在 tokens 檔,不做成命令列參數。** 理由:單一模式是設計決定,應該和色票放在一起、進版本控制並被審查;命令列參數可以在建置指令裡悄悄加上。
- **格式錯誤時視為失敗,而且仍然要求 `light` 和 `dark`。** 理由:否則空清單會變成「什麼都不要求」,沒有任何模式的檔案也能通過。
- **不限制模式名稱。** 現有行為就會檢查任何名稱的模式,這裡沿用。
- **擁有者 2026-11-25 明確同意放寬這項檢查**,並指定在 skill-lab 的原始檔修改。

## 沒做／已知限制

- 還沒部署到 `~/.claude/skills`;個人網站專案裡的複本也還沒更新。
- 腳本無法判斷「只做一個模式」是否真的是 brief 的要求,也不限制模式名稱;這靠規格和審查把關,`references/color.md` 已寫明。
- JSON 裡重複的 `required_modes` 鍵以最後一個為準,這是 JSON 解析的行為,沒有另外處理。
- `evals/web-visual-design.json` 的評分項目仍寫「兩個模式都有」。那三個 brief 本來就需要兩個模式,所以沒有改,也沒有重跑。

## 審查紀錄

2026-11-25,獨立審查者只拿到 commit c71d731 和需求。結論:符合需求,沒有 critical 或 important,5 個 minor。

- F1 測試漏洞(格式錯誤時是否仍退回預設):已補測試,並補上命令列的測試。
- F2 名稱含空白:已修正並補測試。
- F3 模式名稱不受限制:維持原決定,已在 `references/color.md` 寫明。
- F4 這份記錄有過時的句子:已更新。
- F5 巢狀太深會當掉(原有問題):已修正並補測試。

F1、F2、F5 的修正是在審查之後做的,沒有再送審。
