#!/usr/bin/env python3
"""SessionStart hook for a project. The first print names the three
files to read whole. The second is the brief of the open tasks in
notes/tasks.md. The third is the last 12 lines of tmp/STATE.md. The
fourth names the newest summary.md under .transcripts/.

Four prints, no logic, under 5 KB. The harness moves a larger print to a
file. The root is CLAUDE_PROJECT_DIR, else the cwd.
"""

from __future__ import annotations

import os
import pathlib
import sys

BRIEF = ("### #", "Status:", "Waits on:", "Next step:")
TAIL = 12


def brief(tasks):
    """The lines of every open task that say what it is and waits on."""
    out = []
    inside = False
    for line in tasks.read_text().splitlines():
        if line.startswith("## Open"):
            inside = True
        elif line.startswith("## Closed"):
            inside = False
        elif inside and line.startswith(BRIEF):
            out.append(line)
    return out


def main():
    root = pathlib.Path(os.environ.get("CLAUDE_PROJECT_DIR") or ".")
    tasks = root / "notes" / "tasks.md"
    state = root / "tmp" / "STATE.md"
    lines = ["== on the trigger: read AGENT.md, SOUL.md and "
             ".soul/skills.md whole, before any task work =="]
    if tasks.exists():
        lines.append("== notes/tasks.md, the open tasks in brief; "
                     "read the file whole ==")
        lines += brief(tasks)
    if state.exists():
        lines.append("== tmp/STATE.md, the last 12 lines; "
                     "the resume thread ==")
        lines += state.read_text().splitlines()[-TAIL:]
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
