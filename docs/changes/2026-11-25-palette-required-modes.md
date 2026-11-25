---
tier: T2
status: partial
components: [skills]
evidence:
  - skills/web-visual-design/scripts/palette_check.py:103
  - skills/web-visual-design/scripts/palette_check.py:108
verified_by:
  - python -I tests/test_palette_check.py
reviewed_by: []
supersedes: []
---
## 為什麼

`palette_check` 一律要求 `light` 和 `dark` 兩個模式都存在。只做單一模式的設計(例如擁有者 2026-11-25 決定只做深色的個人網站)因此永遠結束碼 1,而那個專案的建置會先跑這支腳本。唯一的出路是補一套不會使用的色票,那會讓檔案說謊。

## 行為改變

- `tokens.json` 最上層可以寫 `"required_modes": ["dark"]`,宣告哪些模式必須存在。沒寫時和以前一樣,`light` 和 `dark` 都要有。
- `required_modes` 是空清單、不是清單、或含有非字串或空字串時,回報問題並結束碼 1。
- 檔案裡出現的每個模式仍然都會被檢查,不論有沒有列在 `required_modes`。
- 對比門檻、顏色數量和配對規則都沒有變。

## 決策（含 Rulings）

- **宣告寫在 tokens 檔,不做成命令列參數。** 理由:單一模式是設計決定,應該和色票放在一起、進版本控制並被審查;命令列參數可以在建置指令裡悄悄加上。
- **格式錯誤時視為失敗,不退回預設。** 理由:否則空清單會變成「什麼都不要求」,沒有任何模式的檔案也能通過。
- **不限制模式名稱。** 現有行為就會檢查任何名稱的模式,這裡沿用。
- **擁有者 2026-11-25 明確同意放寬這項檢查**,並指定在 skill-lab 的原始檔修改。

## 沒做／已知限制

- 還沒 commit,也還沒部署到 `~/.claude/skills`;個人網站專案裡的複本也還沒更新。
- 獨立審查還沒做,要等這份文件進了 commit 之後派發才會被 gate 計入。
- 腳本無法判斷「只做一個模式」是否真的是 brief 的要求;這靠規格和審查把關。參考文件 `references/color.md` 已寫明只在 brief 指定單一模式時使用。
- `evals/web-visual-design.json` 的三個 brief 沒有重跑;這次沒有改動 skill 的流程,只改了自我檢查表的一列文字。
