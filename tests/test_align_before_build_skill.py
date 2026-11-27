"""Structure check for skills/align-before-build. Run: python -I tests/test_align_before_build_skill.py"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
text = (ROOT / "skills" / "align-before-build" / "SKILL.md").read_text(encoding="utf-8")
evals = json.loads((ROOT / "evals" / "align-before-build.json").read_text(encoding="utf-8"))

_, front, body = text.split("---\n", 2)
description = next(line for line in front.splitlines() if line.startswith("description:"))

assert "name: align-before-build" in front
assert description.startswith("description: Use when"), description
assert len(front) <= 1024, len(front)
for heading in ("## Read back the references", "## Show three cheap samples", "## Build after the pick"):
    assert heading in body, heading
assert "The user's references outrank your own style preferences and any other skill's aesthetic direction." in body
assert "Do not produce the full-quality result before the user has picked a direction." in body
assert "If the user says to skip this, build directly." in body
assert "This covers the look only; behaviour that a test can check follows the normal flow." in body
words = [w for w in body.split() if any(c.isalnum() for c in w)]
assert len(words) < 400, len(words)
# evals file
assert {s["id"] for s in evals["scenarios"]} == {"s1-no-reference", "s2-reference-vs-persona"}
assert {r["id"] for r in evals["rubric"]} == {"R1-no-early-build", "R2-readback", "R3-three-samples", "R4-reference-wins"}
for run in evals["runs"]:
    assert run["arm"] in ("baseline", "skill"), run
    assert set(run["scores"].values()) <= {"pass", "partial", "fail"}, run
# beyond the fixed sentences: headings are real h2s, each step's key instruction is present
for heading in ("## Read back the references", "## Show three cheap samples", "## Build after the pick"):
    assert f"\n{heading}\n" in body, heading
for phrase in ("First decide who judges the result", "List 5 to 8 concrete features", "With no reference, ask for one",
               "Show 3 clearly different samples", "labelled as a suggestion", "Do not insist"):
    assert phrase in body, phrase
# recorded runs: every scenario in both arms, known ids only, skill arm all pass
scenarios = {s["id"] for s in evals["scenarios"]}
rubric = {r["id"] for r in evals["rubric"]}
assert {(r["scenario"], r["arm"]) for r in evals["runs"]} == {(s, a) for s in scenarios for a in ("baseline", "skill")}
for run in evals["runs"]:
    assert set(run["scores"]) <= rubric, run
    if run["arm"] == "skill":
        assert set(run["scores"].values()) == {"pass"}, run
print("ok")
