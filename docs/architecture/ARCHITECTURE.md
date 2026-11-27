# skill-lab Architecture

## How to read this
Humans: diagrams and descriptions below. AI agents: the YAML in "AI structured data" lists every element and relation and is authoritative; `id` equals the Mermaid alias.

## 1. System Context
```mermaid
C4Context
  title System Context - skill-lab

  Person(dev, "Developer", "Writes and deploys personal skills")
  System(skilllab, "skill-lab", "Source repo for personal Claude Code skills and tools")
  System_Ext(claude, "Claude Code", "Loads deployed skills, runs hooks")

  Rel(dev, skilllab, "Edits and tests")
  Rel(skilllab, claude, "Deploys skills and hooks to", "~/.claude copy")
```
**Scope:** one developer, one repo, one consumer (Claude Code). Other plugins (superpowers, ponytail) are out of scope.
**Key decisions:** source of truth stays in this repo; `~/.claude` holds copies only (CLAUDE.md rule 8). Design: `docs/changes/2026-11-04-personal-workflow-design.md`.

## 2. Container
```mermaid
C4Container
  title Container Diagram - skill-lab

  Person(dev, "Developer", "Writes and deploys personal skills")
  System_Ext(claude, "Claude Code", "Loads deployed skills, runs hooks")

  System_Boundary(skilllab, "skill-lab") {
    Container(skills, "Skills", "Markdown", "SKILL.md sources under skills/")
    Container(audit, "Skill audit", "Python 3.13", "Static checks for SKILL.md files")
    Container(gate, "Tier gate", "Python 3.13", "commit-msg, pretool and evidence hooks")
    Container(reviewstats, "Review stats", "Python 3.13", "Counts structured review findings from local transcripts")
  }

  Rel(dev, audit, "Runs")
  Rel(audit, skills, "Checks")
  Rel(claude, skills, "Loads deployed copies of")
  Rel(claude, gate, "Calls on tool use and commit")
  Rel(dev, reviewstats, "Runs")
  Rel(reviewstats, claude, "Reads subagent transcripts of")
```
**Scope:** containers are the four things that are edited and shipped separately. Tests and docs are not shown.
**Key decisions:** the gate is one stdlib-only file so deployment is a single copy. Web design work is routed by one skill, `web-design-workflow`, because several imported design skills claim the same requests.

## AI structured data
```yaml
elements:
  - id: dev
    level: context
    type: person
    name: Developer
    description: Writes and deploys personal skills
  - id: claude
    level: context
    type: system_ext
    name: Claude Code
    description: Loads deployed skills, runs hooks
  - id: skilllab
    level: context
    type: system
    name: skill-lab
    description: Source repo for personal Claude Code skills and tools
    code: ./
  - id: skills
    level: container
    type: container
    name: Skills
    tech: Markdown
    description: SKILL.md sources under skills/
    behavior:
      - Each skill directory has a SKILL.md with name and description frontmatter
      - Imported third-party skills carry LICENSE and a SOURCE.md recording upstream commit, copied date and local modifications
      - web-visual-design holds graded colour, Chinese-Latin type and layout knowledge in references/; its procedure keeps the spec to the brief's length with working in an appendix
      - web-visual-design/scripts/palette_check.py checks tokens.json for WCAG 2.2 contrast on declared pairs; exits 0 pass, 1 problems, 2 unreadable or bad usage; empty pairs and malformed input are problems, not crashes; light and dark are both required unless tokens.json declares required_modes
      - oss-release-readiness/scripts/release_check.py scans HEAD and all refs of a git repo for forbidden strings (in file contents, commit messages, annotated tags, file names, ref names, and author and committer names and emails), a shallow clone, sensitive paths, notebook outputs, files over 5 MiB, missing LICENSE/README.md/SECURITY.md and missing skill attribution; findings never echo the forbidden text; exits 0 clean, 1 findings, 2 not a git repo, no commits, bad usage or a git failure
      - project-report-deck makes a deck built from a written plan carry each claim's condition on the slide; it requires a claim ledger and a figure table before the slides and an open items slide in the main deck, leaves storyline to pyramid-presentation, and its output rules win where the two differ
      - align-before-build makes taste-judged work start with a read-back of the user's references and three cheap samples; the user's references outrank any skill's aesthetic direction
    code: skills/
    parent: skilllab
  - id: audit
    level: container
    type: container
    name: Skill audit
    tech: Python 3.13
    description: Static checks for SKILL.md files
    behavior:
      - Flags size, frontmatter limits, dangling references and body overlap
      - Exits 1 when any skill is flagged, 2 when no skills are found in any root
      - "--json prints skills, flagged count and overlap pairs as JSON"
      - Roots are given as prefix=dir; with none it reads only the ponytail marketplace under the home directory, so no machine path is hard-coded
    code: tools/skill_audit.py
    parent: skilllab
  - id: gate
    level: container
    type: container
    name: Tier gate
    tech: Python 3.13
    description: commit-msg, pretool and evidence hooks
    behavior:
      - Only acts in repos with .agent-gate and for Claude sessions
      - Blocks commits whose Tier/Change trailers or change files fail the rules in skill change-record
    code: tools/gate.py
    parent: skilllab
  - id: reviewstats
    level: container
    type: container
    name: Review stats
    tech: Python 3.13
    description: Counts structured review findings from local transcripts
    behavior:
      - Reads each review agent's last report and its final review-findings block, format defined in skill change-record
      - Counts an agent only if its report ends with a block or its dispatch prompt carries the marker line; a marked agent with no block is unstructured
      - Lists every invalid line with its reason
      - Transcript text is parsed as data only; malformed transcript lines are skipped
      - Exits 0 after reporting, 2 when the transcript root does not exist
    code: tools/review_stats.py
    parent: skilllab
relations:
  - from: dev
    to: skilllab
    label: Edits and tests
  - from: skilllab
    to: claude
    label: Deploys skills and hooks to
    protocol: ~/.claude copy
  - from: dev
    to: audit
    label: Runs
  - from: audit
    to: skills
    label: Checks
  - from: claude
    to: skills
    label: Loads deployed copies of
  - from: claude
    to: gate
    label: Calls on tool use and commit
  - from: dev
    to: reviewstats
    label: Runs
  - from: reviewstats
    to: claude
    label: Reads subagent transcripts of
```
