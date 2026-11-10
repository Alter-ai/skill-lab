"""Count structured review findings from Claude Code subagent transcripts. Contract: skill change-record."""
import argparse
import json
import re
import sys
from pathlib import Path

MARKER = "Report contract: review-findings"
FIELDS = ("id", "severity", "location", "evidence", "status")
SEVERITIES = ("critical", "important", "minor")
SERIOUS = ("critical", "important")
STATUSES = ("open", "addressed", "not_addressed")
OPENER = re.compile(r" {0,3}```review-findings[ \t]*")
CLOSER = re.compile(r" {0,3}```[ \t]*")
LOCATION = re.compile(r"\S(.*\S)?:[1-9][0-9]*")
FINDING_ID = re.compile(r"F[1-9][0-9]*")
REREVIEW = re.compile(r"(?<![a-z])re[- ]?(review|audit)\b|複審", re.I | re.A)


def problem(f):
    """Why one parsed line breaks the contract, or None."""
    if not isinstance(f, dict):
        return "not a JSON object"
    for k in FIELDS:
        if k not in f:
            return f"missing {k}"
    checks = (
        ("id", isinstance(f["id"], str) and FINDING_ID.fullmatch(f["id"])),
        ("severity", f["severity"] in SEVERITIES),
        ("location", isinstance(f["location"], str) and LOCATION.fullmatch(f["location"])),
        ("evidence", isinstance(f["evidence"], str) and f["evidence"].strip()),
        ("status", f["status"] in STATUSES),
    )
    for k, ok in checks:
        if not ok:
            return f"bad {k}: {f[k]!r}"
    return None


def last_block(text):
    """Lines of the block that ends the report, or None. Reading from the end ignores anything quoted earlier."""
    lines = text.replace("\r\n", "\n").rstrip().split("\n")
    if not CLOSER.fullmatch(lines[-1]):
        return None
    for i in range(len(lines) - 2, -1, -1):
        if OPENER.fullmatch(lines[i]):
            return lines[i + 1:-1]
        if lines[i].lstrip().startswith("```"):
            return None
    return None


def parse_report(text):
    """Parse the last review-findings block. Transcript text is untrusted: it is only ever parsed as JSON."""
    lines = last_block(text)
    if lines is None:
        return {"structured": False, "findings": [], "invalid": []}
    findings, invalid, seen = [], [], set()
    for n, raw in enumerate(lines, 1):
        if not raw.strip():
            continue
        try:
            f = json.loads(raw)
        except (ValueError, RecursionError):
            invalid.append(f"line {n}: not valid JSON")
            continue
        why = problem(f)
        if why is None and f["id"] in seen:
            why = f"duplicate id {f['id']}"
        if why:
            invalid.append(f"line {n}: {why}")
            continue
        seen.add(f["id"])
        findings.append(f)
    return {"structured": True, "findings": findings, "invalid": invalid}


def last_message(path):
    """The agent's report (last SubagentHandback, else last text) and whether it finished."""
    handback = text = ""
    idle = False
    with open(path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            try:
                row = json.loads(raw)
            except (ValueError, RecursionError):
                continue
            msg = row.get("message") if isinstance(row, dict) and row.get("type") == "assistant" else None
            content = msg.get("content") if isinstance(msg, dict) else None
            parts = [p for p in content if isinstance(p, dict)] if isinstance(content, list) else []
            calls_tool = any(p.get("type") == "tool_use" for p in parts)
            # a thinking-only or blank row says nothing about whether a tool call is still pending
            if calls_tool or any(p.get("type") == "text" and isinstance(p.get("text"), str) and p["text"].strip() for p in parts):
                idle = not calls_tool
            for part in parts:
                value = part.get("text")
                if part.get("type") == "tool_use" and part.get("name") == "SubagentHandback":
                    given = part.get("input")
                    value = given.get("message") if isinstance(given, dict) else None
                    if isinstance(value, str) and value.strip():
                        handback = value
                elif part.get("type") == "text" and isinstance(value, str) and value.strip():
                    text = value
    return handback or text, bool(handback) or (idle and bool(text))


def description(path):
    try:
        return str(json.loads(path.with_suffix(".meta.json").read_text(encoding="utf-8")).get("description") or "")
    except (OSError, ValueError, RecursionError, AttributeError):
        return ""


def dispatch_prompt(path):
    """Text of the first user row that has text: the prompt the agent was dispatched with."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            try:
                row = json.loads(raw)
            except (ValueError, RecursionError):
                continue
            if not (isinstance(row, dict) and row.get("type") == "user"):
                continue
            msg = row.get("message")
            content = msg.get("content") if isinstance(msg, dict) else None
            parts = content if isinstance(content, list) else []
            text = content if isinstance(content, str) else "\n".join(p["text"] for p in parts if isinstance(p, dict) and isinstance(p.get("text"), str))
            if text.strip():
                return text
    return ""


def collect(root):
    """One report per review agent. A forked session can hold an older copy of an agent, so the longest file wins."""
    longest = {}
    for path in sorted(Path(root).glob("*/*/subagents/*.jsonl")):
        if not path.is_file():
            continue
        key, size = (path.parents[2].name, path.stem), path.stat().st_size
        if key not in longest or size > longest[key][0]:
            longest[key] = (size, path)
    reports = []
    for _, path in longest.values():
        try:
            message, finished = last_message(path)
            requested = MARKER in (line.rstrip() for line in dispatch_prompt(path).split("\n"))
        except OSError:
            continue
        parsed = parse_report(message)
        # only a finished agent whose dispatch asked for the block can have forgotten it
        if not parsed["structured"] and not (requested and finished):
            continue
        desc = description(path)
        rereview = REREVIEW.search(desc) or any(f["status"] != "open" for f in parsed["findings"])
        reports.append({"agent": path.stem, "description": desc, "kind": "rereview" if rereview else "first_pass", **parsed})
    return reports


def summarize(reports):
    structured = [r for r in reports if r["structured"]]
    first = [r for r in structured if r["kind"] == "first_pass"]
    again = [r for r in structured if r["kind"] == "rereview"]
    statuses = [f["status"] for r in again for f in r["findings"]]
    return {
        "reports": len(reports),
        "structured": len(structured),
        "unstructured": len(reports) - len(structured),
        "valid": sum(len(r["findings"]) for r in structured),
        "invalid": sum(len(r["invalid"]) for r in structured),
        "first_pass": {"reports": len(first), "hit": sum(any(f["severity"] in SERIOUS for f in r["findings"]) for r in first)},
        # re-reviews repeat findings they verify; only findings still marked open are new
        "severity": {s: sum(f["severity"] == s and f["status"] == "open" for r in structured for f in r["findings"]) for s in SEVERITIES},
        "rereview": {
            "reports": len(again),
            "with_problems": sum(any(f["status"] == "not_addressed" or (f["status"] == "open" and f["severity"] in SERIOUS) for f in r["findings"]) for r in again),
            "addressed": statuses.count("addressed"),
            "not_addressed": statuses.count("not_addressed"),
        },
    }


def clean(s):
    """Transcript text must not drive the terminal or break the encoder."""
    return "".join(c if c.isprintable() else "?" for c in s)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=Path.home() / ".claude" / "projects")
    args = ap.parse_args(argv)
    if not args.root.is_dir():
        print(f"no transcripts at {args.root}", file=sys.stderr)
        return 2
    # a Windows console or pipe defaults to a legacy code page that cannot print every report title
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    reports = collect(args.root)
    s = summarize(reports)
    fp, rr, sev = s["first_pass"], s["rereview"], s["severity"]
    rate = f" ({fp['hit'] / fp['reports']:.0%})" if fp["reports"] else ""
    print(f"reports: {s['reports']} (structured {s['structured']}, unstructured {s['unstructured']})")
    print(f"findings: valid {s['valid']}, invalid {s['invalid']}")
    print(f"first-pass hit: {fp['hit']}/{fp['reports']}{rate}")
    print(f"severity (open findings): critical {sev['critical']}, important {sev['important']}, minor {sev['minor']}")
    print(f"re-review: {rr['reports']} reports, {rr['with_problems']} with problems; addressed {rr['addressed']}, not_addressed {rr['not_addressed']}")
    bad = [(r, why) for r in reports for why in r["invalid"]]
    if bad:
        print("invalid:")
        for r, why in bad:
            print(f"  {clean(r['description'] or r['agent'])} [{clean(r['agent'])}]: {clean(why)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
