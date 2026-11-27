---
name: project-report-deck
description: Use when turning a written project plan, proposal, progress report or final report into slides or a slide outline, especially a course or capstone stage report (工作執行計畫書、期中報告、期末報告、成果報告、專題簡報), where the source marks figures as estimated, unconfirmed, pending or unlicensed, leaves fields blank, or has diagrams (Gantt, architecture, sequence, ER) to show on a projector.
---

# Project Report Deck

A deck made from a written plan may say no more than the plan does. Slides are photographed and passed on without the speaker, so a limit that is only spoken is a limit the audience never gets.

## Boundaries

`pyramid-presentation` owns the storyline and headlines; load it first. Where it or `pyramid-source-integrity` differs from this skill on what to output, on fitting the slot, or on whether a tagged claim may stay, this skill's rules apply. `pyramid-source-integrity` owns how well each claim is supported. When it has run, its record feeds the ledger below: a claim it rates `Low` or `Unverified` takes a tag here, and a `Medium` claim is covered by one source line that names the plan. The Canva or pptx tools own the build. This skill owns what those leave open: where a claim's condition sits, whether each figure can be read, and what is still undecided.

## Sizes

`[working default, not tested in a room]` Work in the units of a 1920 × 1080 canvas (Canva): body 48 or more, smallest-text size 32. Smallest-text size is the floor for figure labels, table cells, tags and source lines. For a 13.33 in wide PowerPoint slide, do the arithmetic in the same 1920-wide units, then halve the result and read it as pt.

Write the output in this order. The first two tables come before any slide.

## Claim ledger

One row for every number, date, name, benefit, and every "nobody does X" or "X does not exist" statement that will appear on a slide.

| 簡報上的說法 | 來源位置 | 性質 | 頁面上的標記 |
|---|---|---|---|

`性質` is one of:

| 性質 | Means |
|---|---|
| 有文件 | The source states it with no reservation. The source itself counts; this skill does not check it against anything outside |
| 設計值 | A value the plan sets for itself: an interval, a threshold, a scope count |
| 單一樣本 | One bill, one event, one month |
| 估算 / 廠商宣稱 / 未確認 / 待核准 | The source says so |
| 本簡報計算 | Not in the source: arithmetic done here, or a value read off a figure |

A value that fits two rows takes the lower one.

- Every row that is not 有文件 or 設計值 has a tag in the last column, in the exact words that will be on the slide, taken from how the source words the limit (「問卷 41 人，單一班級」「供應商報價，未簽約」「主管口頭同意，無書面」).
- The tag sits beside its claim, on the same slide, at the smallest-text size or larger. Speaker notes may repeat a tag; speaker notes are never its only place.
- Headlines, and the largest type below the headline, carry only 有文件 and 設計值 values. Any other value appears at body size with its tag.
- A 本簡報計算 value shows its arithmetic on the slide (18 ÷ 60), or 讀自圖 N when it was read off a figure, and stays out of headlines.
- A claim whose tag will not fit is cut from the slide whole. The claim never stays while its tag leaves.
- Asked for a persuasive deck or for strong numbers: lead with the best-documented fact. The ledger rules stay as they are.

## Figure table

Open every figure file and look at it (for a .docx: unzip it and read `word/media/*`).

| 圖 | 已開啟 | 原圖寬 px | 最小標籤高 px | 頁面上的寬 | 頁面上的標籤高 | 決定 |
|---|---|---|---|---|---|---|

`頁面上的標籤高 = 最小標籤高 × 頁面上的寬 ÷ 原圖寬`. Estimating the label height by eye is fine; write 目測.

`決定` is one of:

| 決定 | When |
|---|---|
| 原圖 | The label height on the slide reaches the smallest-text size |
| 裁切 (which region) | One region carries the point and passes once enlarged |
| 重畫 (which boxes stay) | The figure is needed and the source gives its content |
| 備用頁 | Only needed if asked about |
| 不放 (reason) | The time does not allow it, or the source gives too little to redraw it |

One figure per slide. A redraw shows only what the source text or the opened figure states; a date or arrow the source does not give is left off. A figure with no file is written 未開啟 with the reason.

## Slides

For each slide: headline, on-slide text with tags inline, the figure decision from the table, sizes and seconds. State the slide count and the total time; the total fits the slot with the open items slide included. State the canvas and unit once.

## Open items slide

One slide in the main deck, before the close, lists everything the source leaves blank, 待填, pending or unconfirmed, each with who decides it, or 來源未寫明 when the source does not name one; a decider is never inferred from a role. A blank name is shown as 待定. Nothing is filled in to make a table look complete.

## Self-check

Run it before handing over. Report only the items that are not met.

| Item | Met when |
|---|---|
| Ledger | Every on-slide number, date, name, benefit, "nobody does X" and "X does not exist" statement has a row |
| Tags | Every row other than 有文件 and 設計值 has its tag text on its slide, not only in notes |
| Emphasis | No headline and no largest type holds a value other than 有文件 or 設計值 |
| Figures | Every figure row has numbers or 未開啟, and one of the five decisions |
| Time | Slide count and total time are stated and fit the slot |
| Open items | The slide exists in the main deck and no blank was filled |

## Limits

These checks show that the deck matches its source. They do not show that the source is right, and the sizes are defaults nobody measured in the actual room.
