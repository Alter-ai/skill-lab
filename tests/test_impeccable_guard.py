"""The vendored impeccable launchers must never download the engine unless the owner opts in."""
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "impeccable" / "scripts"
# Unroutable base: if the guard ever fails, nothing can actually be fetched.
DEAD_BASE = "http://127.0.0.1:9"


def run(cmd, home):
    env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home), "IMPECCABLE_HOME": str(home / ".impeccable"),
           "IMPECCABLE_DOWNLOAD_BASE": DEAD_BASE}
    env.pop("IMPECCABLE_ALLOW_DOWNLOAD", None)
    return subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=60)


def check_launcher(cmd):
    with tempfile.TemporaryDirectory() as d:
        home = pathlib.Path(d)
        r = run(cmd, home)
        assert r.returncode == 127, (cmd, r.returncode, r.stderr)
        assert "IMPECCABLE_ALLOW_DOWNLOAD" in r.stderr, r.stderr
        assert not any(p.is_file() for p in (home / ".impeccable").rglob("*")), "launcher wrote to the cache"


def check_no_control_chars():
    for rel in ("impeccable/SKILL.md", "web-design-workflow/SKILL.md", "ui-ux-pro-max/SKILL.md"):
        text = (ROOT / "skills" / rel).read_text(encoding="utf-8")
        bad = [hex(ord(c)) for c in text if ord(c) < 32 and c not in "\t\r\n"]
        assert not bad, (rel, bad)


if __name__ == "__main__":
    check_launcher([shutil.which("bash") or "bash", str(SCRIPTS / "impeccable"), "--version"])
    if sys.platform == "win32":
        check_launcher(["cmd", "/c", str(SCRIPTS / "impeccable.cmd"), "--version"])
    check_no_control_chars()
    print("ok")
