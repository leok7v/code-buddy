#!/usr/bin/env python3
"""SessionStart hook for a project, four prints with no logic.

The first print names the three files to read whole. A line after it
names the standing orders of Human when the bundle has them. The
second print is the brief of the open tasks in the task list. The
third is the last 12 lines of tmp/STATE.md. The fourth names the newest
summary.md under .transcripts/.

A checkout with AGENT.md and no skills gets one line before the four:
a refresh is owed. A repo whose git does not run the hooks of
.githooks/ gets one line that names the command. The prints stay
under 5 KB, because the harness moves a larger print to a file. The
root is CLAUDE_PROJECT_DIR, else the cwd.
"""

from __future__ import annotations

import os
import pathlib
import subprocess
import sys

BRIEF = ("### #", "Status:", "Waits on:", "Next step:")
TAIL = 12
SKILL = ".claude/skills/code-skill/SKILL.md"
ORDERS = "/".join(["notes", "feedback", "standing-orders.md"])
OWED = ("== THE SKILLS ARE ABSENT IN THIS CHECKOUT. AGENT.md orders you "
        "to read them. Run `buddy refresh` here before any task work, "
        "or tell Human that a refresh is owed ==")
UNHOOKED = ("== GIT DOES NOT RUN THE HOOKS OF .githooks/ HERE, so no gate "
            "reads a commit. Run `git config core.hooksPath .githooks`, "
            "then tell Human ==")


def brief(tasks):
    """The lines of every open task that say what it is and waits on."""
    out = []
    inside = False
    for line in tasks.read_text("utf-8").splitlines():
        if line.startswith("## Open"):
            inside = True
        elif line.startswith("## Closed"):
            inside = False
        elif inside and line.startswith(BRIEF):
            out.append(line)
    return out


def unhooked(root):
    """Whether the repo has the two hooks and git is not pointed at
    them."""
    out = False
    if (root / ".git").exists() and (root / ".githooks").is_dir():
        run = subprocess.run(["git", "config", "--get", "core.hooksPath"],
                             capture_output=True, encoding="utf-8", cwd=root)
        out = run.stdout.strip() != ".githooks"
    return out


def main():
    root = pathlib.Path(os.environ.get("CLAUDE_PROJECT_DIR") or ".")
    tasks = root / "notes" / "tasks.md"
    state = root / "tmp" / "STATE.md"
    owed = (root / "AGENT.md").exists() and not (root / SKILL).exists()
    lines = [OWED] if owed else []
    lines += [UNHOOKED] if unhooked(root) else []
    lines.append("== on the trigger: read AGENT.md, SOUL.md and "
                 ".soul/skills.md whole, before any task work ==")
    if (root / ORDERS).exists():
        lines.append(f"== read {ORDERS} whole: the orders of Human that "
                     "outlive a task ==")
    if tasks.exists():
        lines.append("== notes/tasks.md, the open tasks in brief; "
                     "read the file whole ==")
        lines += brief(tasks)
    if state.exists():
        lines.append("== tmp/STATE.md, the last 12 lines; "
                     "the resume thread ==")
        lines += state.read_text("utf-8").splitlines()[-TAIL:]
    else:
        lines.append("== tmp/STATE.md is absent on this host ==")
    newest = sorted((root / ".transcripts").glob("*/summary.md"))[-1:]
    lines += [f"== the newest summary of a past segment: "
              f"{one.relative_to(root).as_posix()}; read it whole =="
              for one in newest]
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
