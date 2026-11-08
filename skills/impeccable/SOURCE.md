# Source

- Upstream: https://github.com/pbakaus/impeccable/tree/924bbd194d02e5e15a227e75b5901fb0d7a4ecad/.claude/skills/impeccable
- License: Apache-2.0 (see LICENSE and NOTICE.md, copied from the upstream repository root)
- Copied: 2026-11-08

## Local modifications

- `SKILL.md`: added an "Engine check" paragraph at the top of Setup. The upstream launcher downloads a binary on first run; here the owner installs it, so the agent must not trigger that download.
- `scripts/impeccable`, `scripts/impeccable.cmd`: stop before the download unless `IMPECCABLE_ALLOW_DOWNLOAD=1` is set, so a missing or failed-verification engine cannot start one.
