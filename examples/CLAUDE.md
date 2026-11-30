# 通用規則

- 需求或想要的結果不明確時先問，不要猜。提出選項時，每個選項都附理由和證據。
- 要我自己執行的指令用 PowerShell 5.1 寫，先 `Set-Location` 到正確的資料夾。
- 軟體開發的分級和 skill 路由規則在 `~/code/CLAUDE.md`，只在 `~/code` 底下生效。

# Skill 路由

10. 結果由你的品味判斷的工作（圖像、畫風、頁面外觀、命名、語氣），或你附了參考資料時，先載入 align-before-build。

# 環境

- Windows 11。Bash 工具是 Git Bash，另有 PowerShell；路徑用正斜線。
- `$HOME/mnt/...`、`/mnt/skills`、`/opt/pw-browsers` 是 Cowork Linux 沙盒路徑，在 Windows 上不存在，遇到就說明並跳過，不要硬跑。
- `uv run` 一律加 `--isolated --no-project --python 3.13`：否則會抓到上層目錄的 `.venv`，其 Python 版本或套件可能不符。
