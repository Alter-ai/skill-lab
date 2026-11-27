---
tier: T2
status: done
components: [skills]
evidence:
  - tests/test_report_deck_skill.py:1
  - tests/test_report_deck_skill.py:24
verified_by:
  - python -I tests/test_report_deck_skill.py
  - python -I tests/test_skill_audit.py
  - "manual: python -I tools/skill_audit.py local=skills 結果 27 skills, 0 flagged（2026-11-27 合併 master 後）, 無 30% 以上重疊"
  - "manual: 子代理評測 7 次基準、8 次帶 skill，逐次結果在 evals/report-deck.json"
reviewed_by: [fresh-context subagent 2026-11-14（首次提交前）, fresh-context subagent 2026-11-27（對 master 的 diff）]
supersedes: []
---
## 為什麼
維護者要把課程專題的計畫書做成階段報告簡報，之後還有期中、成果、期末和 DEMO 四次。計畫書裡很多事實帶條件（估算、待確認、未授權），圖表很密，聽眾依課程階段評分。現有 skill 能產出簡報，但沒有一個負責讓簡報內容和來源文件一致。

## 行為改變
`skills/` 新增自寫的 `project-report-deck` 和第三方的 `pyramid-presentation`、`pyramid-principle-core`、`pyramid-source-integrity`。把書面計畫做成簡報時，`project-report-deck` 要求先交出說法清單和圖表決定表，條件標記要和說法放在同一頁，主簡報要有一頁待確認事項。兩個 pyramid skill 和本 skill 對輸出內容、時間長度或帶標記的說法能不能留有不同規定時，以本 skill 為準。`ARCHITECTURE.md` 的 `skills` 元件 `behavior` 加入這條。

## 決策（含 Rulings）
- 方案 A（維護者 2026-11-14 選定）：寫成通用的 `project-report-deck`，專案事實留在專案 repo 由 skill 讀取。方案 B（寫在專案 repo 的 `.claude/skills/`）只能用在單一專案；方案 C（只放一頁規範文件）不會自動載入。
- 論證結構交給第三方 `pyramid-presentation`，事實核對交給 `pyramid-source-integrity`，本 skill 不重寫這兩件事。
- 第三方 `pyramid-presentation`、`pyramid-principle-core`、`pyramid-source-integrity` 來自 tyroneross/pyramid-principle（Apache-2.0，commit ad50dcdbc00462181ee79d3ad48f18921ca75112），內容未修改，各有 `LICENSE` 與 `SOURCE.md`。上游沒有 marketplace 設定，所以用複製方式引入。
- 評測用的真實計畫書含組員姓名與學號，不放進這個公開 repo；`evals/report-deck.json` 不記它的路徑。

- 原設計有五條規則。繁中字型選擇、依報告階段排頁序這兩條沒有寫進 skill：完整讀過的三份大綱和關鍵字搜尋裡沒看到這兩項失敗，但沒有逐次評分。字級只留一段預設值。
- 審查（fresh-context subagent，9 項發現）後的修改：README 兩個表補上新 skill；自我檢查改成和標記規則一致；skill 裡的範例換成和評測無關的內容；`pyramid-source-integrity` 的分工改寫為「它的紀錄是說法清單的輸入，兩者不一致時`Low`、`Unverified` 要加標記，`Medium` 用一行來源說明」（複審指出「低於 High 一律加標記」會讓每一條都被標記，已改）；字級移到圖表決定表之前並統一單位；評測檔移除私有專案的路徑和事實。
- 基準失敗的型態是「內容形狀不對」，不是「明知故犯」，所以 skill 用必填表格和正面規則，不用禁止清單。
- 字數上限的測試原本用含表格符號的字數 700，改為只算實際字詞，因為表格的 `|` 被算成字；審查後 skill 增加到 854 字，上限定為 900。上限是作者自訂的預算，不是外部標準。
- 第二次審查（2026-11-27，fresh-context subagent，只給對 `master` 的 diff 和需求；0 critical、2 important、6 minor）後的修改：`Boundaries` 加一句優先順序（兩個 pyramid skill 與本 skill 規定不同時以本 skill 為準），skill 變成 892 字；三份 `SOURCE.md` 補記沒複製的 `docs/source-anchors.md`、沒引入的 `pyramid-audit`／`pyramid-long-form`／`pyramid-short-form`、以及未設定的 `${CLAUDE_PLUGIN_ROOT}`；測試多斷言四句行為規則；`ARCHITECTURE.md` 那行改成待確認事項頁在主簡報內；`evals/report-deck.json` 的 `_scoring` 改為「R6 和 R5 的字型部分沒有規則」。

## 沒做／已知限制
- 評分由 skill 作者自己做，主要靠關鍵字加上讀被標出的行；15 份大綱只完整讀了 3 份，沒有第二位評分者。
- 第一輪 s1 基準（a 到 c）只拿到文字檔，沒有圖檔，所以圖表項目不能和帶 skill 的結果比較。補做的兩次基準（d、e）拿到 docx 後都自行開圖，表示「看圖」不是基準的失敗；skill 的圖表決定表只多了固定格式和算式。
- 審查前 skill 的範例直接用了評測的通過字串（「單月回推，無對照組」「依規則估算」）和 s2 的數字 40 ÷ 310，帶 skill 的條件項目通過可能有一部分是照抄範例。範例換掉後只補跑了一次 s2（skill3-s2）。
- skill 會不會自己被觸發沒有測：帶 skill 的子代理都是被指定去讀它。`evals/routing.json` 裡的簡報案例是在這些 skill 之前量的，沒有重跑，也沒有新增路由案例。
- 複測之後還改了三處用字（拿掉目測 1.5 倍規則、讀圖值的標記、不推論決定者），沒有再跑子代理。
- 帶 skill 的第一輪有兩次超時（11 分 20 秒、10 分 20 秒）；加上時間規則後的複測為 9 分 30 秒和 7 分 20 秒，各只有一次。
- 所有測試都只到「大綱」，沒有實際在 Canva 或 pptx 做出簡報，字級也沒有在教室實測。
- 子代理回報但沒有處理的模糊處：同一列四種性質沒有高低順序、假設語氣的門檻算不算設計值、產品與技術名稱算不算要列入清單的 name、備用頁的圖要不要過字級門檻、來源前後矛盾時怎麼判。
- 上游 `pyramid-presentation` 規定不主動輸出字級和講稿，和本 skill 要求字級與秒數有小衝突，沒有修改上游。
- 上游的 `workspace/` 視覺工作區沒有複製，`npm run workspace` 用不了。
- Canva 官方 plugin 是用 `claude plugin install canva@claude-plugins-official` 裝在使用者層級，不在這個 repo 裡。
- 上游三個 skill 還指向這裡沒有的東西：`docs/source-anchors.md`、`pyramid-audit`、`pyramid-long-form`、`pyramid-short-form`，交叉引用用的 `${CLAUDE_PLUGIN_ROOT}` 在以一般 skill 目錄部署時沒有值。沒有修改上游，只記在各自的 `SOURCE.md`。`tools/skill_audit.py` 沒有把這些標出來。
- 2026-11-27 加的優先順序句子沒有跑子代理評測；它讓 `pyramid-source-integrity` 評為 `Unverified` 的說法仍可帶標記留在頁面上，這和上游「不當成事實」的規定相反，是作者的判斷。
- 第二次審查的兩項 minor 沒有處理：自我檢查表沒有「算式或讀自圖 N」和「一頁一張圖」兩列（skill 離字數上限只剩 8 字）；`evals/report-deck.json` 的三則 `note` 仍引用私有計畫書裡的條件用語（「官方通知原文待確認」「依規則估算」），不含可識別個人或專案的內容，但和上面「移除私有專案的事實」的說法不完全一致。
