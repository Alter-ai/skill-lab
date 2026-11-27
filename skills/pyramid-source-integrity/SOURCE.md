# Source

- Upstream: https://github.com/tyroneross/pyramid-principle/tree/ad50dcdbc00462181ee79d3ad48f18921ca75112/skills/pyramid-source-integrity
- License: Apache-2.0 (see LICENSE, copied from the upstream repository root; upstream has no NOTICE file)
- Copied: 2026-11-14

## Local modifications

None. Only `pyramid-presentation`, `pyramid-principle-core` and `pyramid-source-integrity` are vendored. The upstream `workspace/` server that `pyramid-presentation/references/workspace.md` describes is not copied, so `npm run workspace` is unavailable here.

Known dangling references in this copy (left as upstream wrote them):

- `docs/source-anchors.md` (cited by `pyramid-principle-core` and `pyramid-presentation`) exists upstream and is not copied.
- The hand-off targets `pyramid-audit`, `pyramid-long-form` and `pyramid-short-form` are not vendored, so those hand-offs lead nowhere here.
- Cross-references use `${CLAUDE_PLUGIN_ROOT}/...`, which is unset when these are deployed as plain skill directories; read them as paths relative to the directory that holds the three skills.
