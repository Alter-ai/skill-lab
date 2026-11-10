"""Self-check for tools/review_stats.py. Run: python -I tests/test_review_stats.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import review_stats as rs  # noqa: E402

GOOD = {"id": "F1", "severity": "important", "location": "app.py:42", "evidence": "pytest tests/test_x.py", "status": "open"}


def line(**over):
    return json.dumps({**GOOD, **over})


def block(*lines):
    return "# Report\n\nprose\n\n```review-findings\n" + "\n".join(lines) + "\n```\n"


# a complete finding is kept with its fields intact
r = rs.parse_report(block(line()))
assert r["structured"] is True and r["invalid"] == [], r
assert r["findings"] == [GOOD], r

# every field is required; the reason names the field
for field in GOOD:
    r = rs.parse_report(block(json.dumps({k: v for k, v in GOOD.items() if k != field})))
    assert r["findings"] == [] and len(r["invalid"]) == 1 and field in r["invalid"][0], (field, r)

# values outside the contract are invalid
for over, word in [({"severity": "high"}, "severity"), ({"location": "app.py"}, "location"), ({"location": "app.py:x"}, "location"),
                   ({"status": "done"}, "status"), ({"evidence": ""}, "evidence"), ({"evidence": 7}, "evidence"), ({"id": "1"}, "id"),
                   ({"id": 7}, "id"), ({"location": 7}, "location"), ({"evidence": "  "}, "evidence"), ({"id": "F0"}, "id"), ({"location": "a.py:0"}, "location")]:
    r = rs.parse_report(block(line(**over)))
    assert r["findings"] == [] and len(r["invalid"]) == 1 and word in r["invalid"][0], (over, r)

# a Windows path still has a valid location
assert len(rs.parse_report(block(line(location="C:/x/app.py:7")))["findings"]) == 1

# a broken line is reported and does not lose its neighbours
r = rs.parse_report(block("{not json", "[1]", line()))
assert len(r["findings"]) == 1 and len(r["invalid"]) == 2, r

# a repeated id is invalid, the first stays
r = rs.parse_report(block(line(), line(severity="minor")))
assert [f["severity"] for f in r["findings"]] == ["important"] and len(r["invalid"]) == 1, r

# no block differs from an empty block
assert rs.parse_report("# Report\nno findings section")["structured"] is False
r = rs.parse_report(block())
assert r["structured"] is True and r["findings"] == [] and r["invalid"] == [], r

# the block must be a real fence, not a mention in a sentence
assert rs.parse_report("add a ```review-findings block at the end\n")["structured"] is False

# CRLF reports, blank lines, and the last block when a report quotes an earlier one
assert len(rs.parse_report(block(line(), "").replace("\n", "\r\n"))["findings"]) == 1
r = rs.parse_report(block(line(severity="critical")) + "\nlater\n" + block(line(severity="minor")))
assert [f["severity"] for f in r["findings"]] == ["minor"], r


PROMPT = "Review this diff.\n\nReport contract: review-findings\n"


def user_row(content):
    return json.dumps({"type": "user", "message": {"role": "user", "content": content}})


def agent(root, session, stem, description, *messages, extra_lines=(), project="proj", prompt=None):
    d = root / project / session / "subagents"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{stem}.meta.json").write_text(json.dumps({"description": description}), encoding="utf-8")
    rows = ([user_row(prompt)] if prompt else []) + list(extra_lines)
    for m in messages:
        rows.append(json.dumps({"type": "assistant", "message": {"role": "assistant", "content": [
            {"type": "tool_use", "id": "t", "name": "SubagentHandback", "input": {"message": m}}]}}))
    (d / f"{stem}.jsonl").write_text("\n".join(rows) + "\n", encoding="utf-8")


with tempfile.TemporaryDirectory() as t:
    root = Path(t)
    first = block(line(id="F1"), line(id="F2", severity="minor"))
    agent(root, "s1", "agent-a", "Review Task 1 (spec + quality)", "draft without block", first, extra_lines=["{corrupt", '{"type":"assistant","message":null}', '"just a string"',
                '{"type":"assistant","message":{"content":[{"type":"tool_use","name":"SubagentHandback","input":"oops"}]}}'])
    agent(root, "s2", "agent-a", "Review Task 1 (spec + quality)", first)  # the copy a forked session keeps
    agent(root, "s1", "agent-b", "Review Task 2", block())
    agent(root, "s1", "agent-c", "Review Task 3", "only prose", prompt=PROMPT)
    agent(root, "s1", "agent-d", "Re-review Task 1 fix round 1", block(line(id="F1", status="addressed"), line(id="F2", severity="minor", status="not_addressed")))
    agent(root, "s1", "agent-e", "Re-review Task 2 fix round 1", block(line(id="F1", status="addressed")))
    agent(root, "s1", "agent-f", "Final review fix wave", "fixed everything")
    agent(root, "s1", "agent-g", "Implement Task 1", "done")
    agent(root, "s1", "agent-h", "Review Task 4 \u5be9\u67e5 \u2705", block(line(id="F1", severity="minor"), line(id="F2", severity="high")))

    reports = rs.collect(root)
    assert sorted(x["agent"] for x in reports) == ["agent-a", "agent-b", "agent-c", "agent-d", "agent-e", "agent-h"], reports
    a = next(x for x in reports if x["agent"] == "agent-a")
    assert len(a["findings"]) == 2, a  # the last handback wins over the earlier draft

    s = rs.summarize(reports)
    assert s["reports"] == 6 and s["structured"] == 5 and s["unstructured"] == 1, s
    assert s["valid"] == 6 and s["invalid"] == 1, s
    assert s["first_pass"] == {"reports": 3, "hit": 1}, s  # agents a, b, h; only a has an important finding
    assert s["severity"] == {"critical": 0, "important": 1, "minor": 2}, s  # only findings still open; re-reviews repeat the ones they verify
    assert s["rereview"] == {"reports": 2, "with_problems": 1, "addressed": 2, "not_addressed": 1}, s

    # a re-review that opens a new important finding counts as a problem
    extra = root / "extra"
    agent(extra, "s1", "agent-x", "Re-review Task 9", block(line(id="F1", status="addressed"), line(id="F2", status="open")))
    assert rs.summarize(rs.collect(extra))["rereview"]["with_problems"] == 1

    cli = [sys.executable, "-I", str(REPO / "tools" / "review_stats.py")]
    out = subprocess.run(cli + ["--root", str(root)], capture_output=True)
    text = out.stdout.decode("utf-8")
    assert out.returncode == 0, out
    assert "1/3" in text and "severity" in text, text
    assert "\u5be9\u67e5 \u2705" in text, text  # invalid items name their report, even on a non-UTF-8 console

    missing = subprocess.run(cli + ["--root", str(root / "nope")], capture_output=True)
    assert missing.returncode == 2, missing

# fences: a quoted example is not a block, and an unclosed last block must not fall back to an older one
assert rs.parse_report("````\n```review-findings\n" + line() + "\n```\n````\n")["structured"] is False
assert rs.parse_report(block(line(severity="critical")) + "\n```review-findings\n" + line(severity="minor") + "\n")["structured"] is False
assert len(rs.parse_report("  ```review-findings\n" + line() + "\n  ```\n")["findings"]) == 1

# a line separator inside a JSON string does not split the finding
assert len(rs.parse_report(block(json.dumps({**GOOD, "evidence": "a b"}, ensure_ascii=False)))["findings"]) == 1

# extreme nesting is one invalid line, not a crash
r = rs.parse_report(block("[" * 5000))
assert r["findings"] == [] and len(r["invalid"]) == 1, r

# locations and ids use ASCII digits and a real path
for over in ({"location": " :1"}, {"location": "a.py:٤٢"}, {"id": "F٣"}, {"location": "a.py:1٤"}, {"id": "F1٣"}):
    assert rs.parse_report(block(line(**over)))["findings"] == [], over

# invalid items say which line they are
assert "line 2" in rs.parse_report(block(line(), "{x"))["invalid"][0]

EXPECTED_KINDS = {
    "Review fixture loader": "first_pass",
    "Review the fix for Task 3": "first_pass",
    "Final whole-branch review": "first_pass",
    "Fresh review of plan": "first_pass",
    "Pre-review checks": "first_pass",
    "審查資料隔離": "first_pass",
    "Audit auth flow": "first_pass",
    "Re-review Task 3 fix round 1": "rereview",
    "Re-audit auth": "rereview",
    "re review task 2": "rereview",
    "複審 Task 2": "rereview",
    "re-review第二輪": "rereview",
}


def text_row(t):
    return json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": t}]}})


with tempfile.TemporaryDirectory() as t:
    root = Path(t)
    for i, d in enumerate(EXPECTED_KINDS):
        agent(root, "s1", f"agent-{i}", d, "only prose", prompt=PROMPT)
    # no marker and no block: not counted, whatever the title says
    agent(root, "s1", "agent-n", "Review Task 5", "only prose", prompt="Review this diff.")
    agent(root, "s1", "agent-o", "Implement audit log", "done")
    agent(root, "s1", "agent-q", "Fix the findings", "fixed", prompt=block(line()))  # a fixer's prompt can quote a report
    agent(root, "s1", "agent-r", "Review R", "only prose", prompt="Review this diff.", extra_lines=[user_row(PROMPT)])  # only the dispatch counts
    agent(root, "s1", "agent-u", "Review U", "only prose", extra_lines=['{"type":"user","message":null}'])
    # the prompt can be a list of parts and can follow a damaged line
    agent(root, "s1", "agent-s", "Review S", "only prose", extra_lines=[user_row([{"type": "text", "text": PROMPT}])])
    agent(root, "s1", "agent-t", "Review T", "only prose", extra_lines=["{bad", user_row(PROMPT)])
    agent(root, "s1", "agent-w", "Review W", "only prose", extra_lines=[user_row([]), user_row(PROMPT)])  # a first row with no text is not the prompt
    # the marker must be a whole line, so a prompt that merely discusses it does not count
    for i, p in enumerate(("Please add Report contract: review-findings to it", "+Report contract: review-findings",
                           "> Report contract: review-findings", "Report contract: review-findings-v2", "    Report contract: review-findings")):
        agent(root, "s1", f"agent-m{i}", f"Fix the findings {i}", "fixed", prompt=p)
    agent(root, "s1", "agent-y", "Review Y", prompt=PROMPT)  # never reported: still running or crashed, not a forgotten block
    agent(root, "s1", "agent-v", "Review V", prompt=PROMPT, extra_lines=[  # narration with a tool call pending is not a finished report
        '{"type":"assistant","message":{"content":[{"type":"text","text":"I will start."},{"type":"tool_use","name":"Read","input":{}}]}}'])
    pending = '{"type":"assistant","message":{"content":[{"type":"text","text":"I will start."},{"type":"tool_use","name":"Read","input":{}}]}}'
    for name, row in (("thinking", '{"type":"assistant","message":{"content":[{"type":"thinking","thinking":"hm"}]}}'),
                      ("empty", '{"type":"assistant","message":{"content":[]}}'), ("blank", text_row("  "))):
        agent(root, "s1", f"agent-{name}", f"Review {name}", prompt=PROMPT, extra_lines=[pending, row])  # a contentless row does not end a pending call
    agent(root, "s1", "agent-crlf", "Review C", "only prose", prompt=PROMPT.replace("\n", "\r\n"))
    got = rs.collect(root)
    assert {x["description"]: x["kind"] for x in got} == {**EXPECTED_KINDS, "Review S": "first_pass", "Review T": "first_pass", "Review W": "first_pass", "Review C": "first_pass"}, got
    assert all(x["structured"] is False for x in got), got

with tempfile.TemporaryDirectory() as t:
    root = Path(t)
    agent(root, "s1", "agent-a", "Check Task 3 again", block(line(status="addressed")))  # status alone marks a re-review
    agent(root, "s1", "agent-b", "Re-review Task 4", block())  # the title alone marks a re-review
    agent(root, "s1", "agent-c", "Implement Task 1", block(line()))  # a block always counts
    agent(root, "s1", "agent-d", "Review D", extra_lines=[text_row(block()), text_row("   ")])  # last non-blank text
    agent(root, "s1", "agent-e", "Review E", extra_lines=[text_row(block()), '{"type":"assistant","message":{"content":[{"type":"text","text":5}]}}'])
    agent(root, "s1", "agent-f", "Review F", extra_lines=[text_row(block()), '{"type":"assistant","message":{"content":[{"type":"tool_use","name":"SubagentHandback","input":{"message":null}}]}}'])
    agent(root, "s1", "agent-g", "Review G", block(), extra_lines=["[" * 5000])
    agent(root, "s1", "agent-h", "Review H", "prose", prompt=PROMPT)
    agent(root, "s1", "agent-i", "Review I", block())
    d = root / "proj" / "s1" / "subagents"
    (d / "agent-h.meta.json").write_text("[" * 5000, encoding="utf-8")
    with open(d / "agent-i.jsonl", "ab") as fh:
        fh.write(b"\xff\xfe\n")
    (d / "x.jsonl").mkdir()
    got = {x["agent"]: x for x in rs.collect(root)}
    assert got["agent-a"]["kind"] == "rereview" and got["agent-b"]["kind"] == "rereview", got
    assert got["agent-c"]["kind"] == "first_pass", got
    assert all(got[a]["structured"] for a in ("agent-d", "agent-e", "agent-f", "agent-g", "agent-i")), got
    assert got["agent-h"]["description"] == "" and got["agent-h"]["structured"] is False, got  # a damaged title loses only the title

with tempfile.TemporaryDirectory() as t:
    root = Path(t)
    agent(root, "s1", "agent-f", "Review F", "draft")  # a fork can hold an older copy; the longer transcript is the final one
    agent(root, "s2", "agent-f", "Review F", block(line()))
    agent(root, "s1", "agent-p", "Review P", block(), project="p1")
    agent(root, "s1", "agent-p", "Review Q", block(), project="p2")  # same file name in another project is another agent
    got = rs.collect(root)
    assert len(next(x for x in got if x["agent"] == "agent-f")["findings"]) == 1, got
    assert sorted(x["description"] for x in got if x["agent"] == "agent-p") == ["Review P", "Review Q"], got

with tempfile.TemporaryDirectory() as t:
    root = Path(t)
    agent(root, "s1", "agent-x", "Re-review X", block(line(id="F1", status="addressed"), line(id="F2", severity="critical", status="open")))
    assert rs.summarize(rs.collect(root))["severity"]["critical"] == 1  # a new finding on re-review is still a finding

with tempfile.TemporaryDirectory() as t:
    root = Path(t)
    agent(root, "s1", "agent-z", "Review \x1b[31mred\nforged \ud800", block("{x"))
    out = subprocess.run([sys.executable, "-I", str(REPO / "tools" / "review_stats.py"), "--root", str(root)], capture_output=True)
    assert out.returncode == 0, out
    assert b"\x1b" not in out.stdout and b"\nforged" not in out.stdout, out.stdout
    assert b"agent-z" in out.stdout and b"line 1" in out.stdout, out.stdout

with tempfile.TemporaryDirectory() as t:
    root = Path(t)
    agent(root, "s1", "agent-l", "Review L", block(line(id="F1"), line(id="F2", severity="minor")))  # the longer copy sorts first here
    agent(root, "s2", "agent-l", "Review L", "draft")
    assert len(rs.collect(root)[0]["findings"]) == 2

with tempfile.TemporaryDirectory() as t:
    root = Path(t)
    handback = json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "SubagentHandback", "input": {"message": block(line())}}]}})
    agent(root, "s1", "agent-j", "Review J", extra_lines=[text_row("narration"), handback, text_row("a closing remark")])  # the handback is the report
    agent(root, "s1", "agent-k", "Review K", "prose", prompt=PROMPT)
    (root / "proj" / "s1" / "subagents" / "agent-k.meta.json").write_text("[]", encoding="utf-8")  # valid JSON, wrong shape
    agent(root, "s1", "agent-x", "Re-review X", block(line(id="F1", severity="minor", status="open")))
    got = {x["agent"]: x for x in rs.collect(root)}
    assert len(got["agent-j"]["findings"]) == 1, got
    assert got["agent-k"]["description"] == "", got
    assert rs.summarize([got["agent-x"]])["rereview"]["with_problems"] == 0  # a new minor is not a problem

with tempfile.TemporaryDirectory() as t:
    out = subprocess.run([sys.executable, "-I", str(REPO / "tools" / "review_stats.py"), "--root", t], capture_output=True)
    assert out.returncode == 0 and b"0/0" in out.stdout, out  # no reports must not divide by zero

# only the block that ends the report counts, so earlier fence-like text cannot hide it
ending = block(line())
for earlier in ("```foo``` is unsafe here\n", "```review-findings is required by the contract\n", "```python\nprint(1)\n",
                "```diff\n+```review-findings\n+```\n```\n"):
    assert len(rs.parse_report(earlier + ending)["findings"]) == 1, earlier

# a quoted example at the end, or prose after the block, is not a report block
assert rs.parse_report("~~~\n```review-findings\n" + line() + "\n```\n~~~\n")["structured"] is False
assert rs.parse_report(ending + "\none more thought\n")["structured"] is False
assert len(rs.parse_report(ending + "\n\n")["findings"]) == 1
assert rs.parse_report(ending + "\n```\nplain code\n```\n")["structured"] is False  # the report ends in another fence

print("ok")
