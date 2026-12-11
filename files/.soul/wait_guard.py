#!/usr/bin/env python3
"""Refuse a shell command that waits with a sleep loop or a `pgrep -f`.

    wait_guard.py --hook          the PreToolUse hook of the harness
    wait_guard.py <command text>  check one command by hand

The hook reads the payload of a `Bash` call on stdin. A refused command
exits 2 with the reason on stderr. The harness then does not run the
command and shows the reason to the agent. Every other command exits 0
with no output.

Two shapes are refused. The first is a `while` or `until` loop with a
`sleep` in its body. The second is `pgrep -f` with a pattern that has
no bracket. The harness runs a command as the argument of a shell, so
the pattern stands in the command line of that shell. `pgrep -f` then
finds the shell that waits, and the wait never ends.

The check reads the text of the command, not its meaning. A loop inside
a quoted string or a here-document is refused too. Put such text in a
file and run the file. A `pgrep` counts only where a command can
start, so the word in a commit message is not refused.

The same hook asks `source_guard.py`, which refuses a shell read and a
shell edit of a covered source.
"""

from __future__ import annotations

import re
import sys

import okfconf
import source_guard

LOOP = re.compile(r"\b(?:while|until)\b.*?\bdo\b.*?\bsleep\b.*?\bdone\b",
                  re.S)
START = r"(?:^|[;&|(!`]|\$\(|\b(?:do|then|else|if|while|until)\b)\s*"
PGREP = re.compile(START + r"pgrep\b((?:\s+-\w+)*)\s+"
                   r"(?:'([^']*)'|\"([^\"]*)\"|([^\s|;&)]+))", re.M)
SLEEP_LOOP = (
    "wait-guard: this command waits with a sleep loop. NEVER wait that "
    "way. End the long command with a marker line and wait for the "
    "marker with the Monitor tool, or start the command with "
    "run_in_background and take the completion notice. Read "
    "shell-skill.")
SELF_MATCH = (
    "wait-guard: `pgrep -f {pattern}` matches the shell that runs this "
    "command, because the whole command is in the command line of that "
    "shell. The check is then always true, and a wait on it never ends. "
    "Wait on the marker of the job you started, or on its pid with "
    "`wait $pid`. For a process you did not start, use `pgrep -x "
    "<name>`, or a bracket in the pattern: `pgrep -f '[x]codebuild'`. "
    "Read shell-skill.")


def self_matches(text):
    """The pattern of each `pgrep -f` in a command that has no bracket."""
    out = []
    for flags, single, double, bare in PGREP.findall(text):
        pattern = single or double or bare
        full = any("f" in flag.lstrip("-") for flag in flags.split())
        if full and "[" not in pattern:
            out.append(pattern)
    return out


def faults(text):
    """The reasons to refuse a command, as lines."""
    out = [SLEEP_LOOP] if LOOP.search(text) else []
    return out + [SELF_MATCH.format(pattern=p) for p in self_matches(text)]


def command(argv):
    """(command text, its directory): from the hook payload on stdin, or
    from argv and the cwd."""
    out = " ".join(argv[1:]), "."
    if "--hook" in argv:
        payload = okfconf.payload()
        tool = payload.get("tool_input") or {}
        out = tool.get("command") or "", payload.get("cwd") or "."
    return out


def main(argv):
    text, base = command(argv)
    found = faults(text) + source_guard.faults(text, base)
    for line in found:
        print(line, file=sys.stderr)
    return 2 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
