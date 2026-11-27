"""Structural contract of skills/project-report-deck and its eval file.

Behaviour is measured by the subagent runs recorded in evals/report-deck.json;
this only keeps the parts those runs depend on from being edited away.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
skill = (ROOT / "skills" / "project-report-deck" / "SKILL.md").read_text(encoding="utf-8")

_, front, body = skill.split("---", 2)
assert "name: project-report-deck" in front
description = next(l for l in front.splitlines() if l.startswith("description:"))
assert description.startswith("description: Use when"), description
assert len(front) <= 1024, len(front)

# The three required output slots the baseline runs left out or weakened.
for heading in ("## Claim ledger", "## Figure table", "## Open items slide"):
    assert heading in body, heading
# The rule most baseline runs broke (5 of 7): a condition kept only in speaker notes.
assert "speaker notes are never its only place" in body
# The three behaviours the change record promises, and who wins against the pyramid skills.
for rule in ("come before any slide", "on the same slide", "in the main deck", "this skill's rules apply"):
    assert rule in body, rule
# Size budget: table pipes and rules are not words.
words = [w for w in body.split() if any(c.isalnum() for c in w)]
assert len(words) < 900, len(words)

evals = json.loads((ROOT / "evals" / "report-deck.json").read_text(encoding="utf-8"))
rubric_ids = {r["id"] for r in evals["rubric"]}
assert len(evals["scenarios"]) >= 2
for run in evals["runs"]:
    assert run["arm"] in ("baseline", "skill"), run
    assert run["scenario"] in {s["id"] for s in evals["scenarios"]}, run
    assert set(run["scores"]) <= rubric_ids, run
    assert set(run["scores"].values()) <= {"pass", "partial", "fail"}, run

print("ok")
