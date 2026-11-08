---
name: web-design-workflow
description: Use when a request concerns how a website or web page looks, reads or works - a new page or site, a redesign, choosing colours or fonts, building UI components, a page that feels generic or wrong, a design review, or a pre-launch check. Use before loading any other design skill.
---

# Web Design Workflow

Several design skills claim the same work. Each stage below has one owner; the others supply material. Load the owner of the stage you are in, and use the listed supporting tools in that stage.

## Find the entry stage

| The request | Enter at | Then |
|---|---|---|
| New page or site, or needs not settled | 1 | 2, 3, 4, 5, 6 in order |
| Visual direction is wrong or missing | 2 | 3, 4, 5 |
| Colours or fonts only | 3 | 5 on the result |
| Build or change a component | 4 | 5 on the result |
| "Looks generic", "make it better" | 5, `critique` first | The critique picks the next stage. Direction problem: 2. Token problem: 3. Otherwise `polish`, `layout` or `typeset` |
| "What is wrong with this design?" | 5, `critique` only | Report. Change nothing |
| Pre-launch check | 6 | Run `impeccable audit` as part of it |

## Stages

| # | Stage | Owner | Supporting, always used in this stage | Output |
|---|---|---|---|---|
| 1 | Requirements | `superpowers:brainstorming` | After approval, record the result in PRODUCT.md following impeccable's `reference/init.md`. impeccable `shape` is not used | Approved design |
| 2 | Direction | `frontend-design` | `ui-ux-pro-max --design-system`, run with 2 to 3 different keyword sets. Treat results as candidates to compare | Direction the owner picks |
| 3 | Design system | `web-visual-design` | `ui-ux-pro-max --domain typography` and `--domain color` for candidates. Every candidate passes `palette_check` | `tokens.json` |
| 4 | Build | `frontend-ui-engineering` | `ui-ux-pro-max --stack <detected stack>`; TDD | Components and pages |
| 5 | Review and refine | `impeccable`: `critique`, `audit`, then `polish`, `layout`, `typeset` | `web-visual-design` for colour and Chinese type findings | Findings and fixes |
| 6 | Verify and launch | `shipping-and-launch` | `webapp-testing`, `performance-optimization`, `impeccable audit` | Acceptance results |

A project that already has an approved direction or `tokens.json` skips the stages that made them. Stage 2 and 3 candidates are shown to the owner; the chosen one is what gets written down.

## When sources disagree

Use the first that speaks to the question:

1. The approved spec and the owner's words
2. CLAUDE.md
3. `web-visual-design`, for colour and Chinese typography
4. `frontend-design`, for direction
5. `impeccable`
6. `ui-ux-pro-max` data

Latin figures such as a 65 to 75 character measure do not apply to Chinese text.

## One source of design truth

`tokens.json` holds colours, sizes and spacing. Run `ui-ux-pro-max` without `--persist`, so no second MASTER.md exists. Generate impeccable's DESIGN.md from `tokens.json` with `document`.

## What stays the same

The project's risk tiers set the process around these stages. A T2 or T3 change starts with `superpowers:brainstorming` at its tier's path, whichever stage it enters at, then goes to that stage's owner.

`critique` and `audit` are working tools. The review the risk tier requires still runs separately.
