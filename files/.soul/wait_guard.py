#!/usr/bin/env python3
"""Refuse a shell command that waits with a sleep loop or a `pgrep -f`.

    wait_guard.py --hook          the PreToolUse hook of the harness
    wait_guard.py <command text>  check one command by hand
    wait_guard.py --file <path>   check the command in a file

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

A line `locked <lock file> <pattern>...` in notes.conf names the heavy
commands of a project, and `locked.<class>` names one more class with
its own lock. A lock of the form `<a>|<b>` passes with either
file. A command that matches a pattern is refused
unless its text names the lock file, in the main session and in a
subagent alike. A pattern is a regular expression.

A `{N}` in the lock file is group N of the pattern that matched. So
`locked.phone tmp/gate/{1}.lock --device\\s+(\\S+)` asks for the lock
of each device by its name.

A rule is tested with `--file`, because a command line that holds the
text of a pattern is itself checked by the hook.
"""

from __future__ import annotations

import os
import pathlib
import re
import sys

import okfconf
import source_guard

LOOP = re.compile(r"\b(?:while|until)\b.*?\bdo\b.*?\bsleep\b.*?\bdone\b",
                  re.S)
START = r"(?:^|[;&|(!`]|\$\(|\b(?:do|then|else|if|while|until)\b)\s*"
PGREP = re.compile(START + r"pgrep\b((?:\s+-\w+)*)\s+"
                   r"(?:'([^']*)'|\"([^\"]*)\"|([^\s|;&)]+))", re.M)
TAILED = re.compile(r"<\(\s*tail\b[^)]*\s-[a-zA-Z]*[fF]")
TAIL_WAIT = (
    "wait-guard: `tail -f` inside `<( )` never ends after the match, and "
    "each such wait leaves one tail behind. Wait for the marker with the "
    "Monitor tool, or start the job with run_in_background and take the "
    "completion notice. Read shell-skill.")
SLEEP_LOOP = (
    "wait-guard: this command waits with a sleep loop. NEVER wait that "
    "way. End the long command with a marker line and wait for the "
    "marker with the Monitor tool, or start the command with "
    "run_in_background and take the completion notice. Read "
    "shell-skill.")
UNLOCKED = (
    "wait-guard: a command that matches `{pattern}` runs only under the "
    "lock {lock} of this project, so that two heavy jobs never share the "
    "machine. Run it the way the CLAUDE.md of the project names, with the "
    "lock in the command.")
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


def filled(lock, found):
    """The lock with each `{N}` replaced by group N of the match."""
    return re.sub(r"\{(\d+)\}",
                  lambda one: found.group(int(one.group(1))) or "", lock)


def unlocked(text, root):
    """The reason to refuse a command that runs without its lock, one
    line for each class of `locked` keys that it breaks. A lock counts
    as the end of a path. In a worktree the absolute path of the lock of
    the main checkout counts. A second lock that holds the first as a
    prefix is not the first. A `{N}` in the lock is group N of the first
    pattern that matches, so one class holds one lock per device."""
    conf = okfconf.read(root)
    out = []
    for key in sorted(one for one in conf if one.split(".")[0] == "locked"):
        lock, *patterns = conf[key] or [""]
        found = next(filter(None, (re.search(one, text)
                                   for one in patterns)), None)
        wanted = filled(lock, found) if found else lock
        named = any(re.search(rf"(?<![\w.-]){re.escape(one)}(?![\w/.-])",
                              text) for one in wanted.split("|"))
        out += [UNLOCKED.format(lock=wanted, pattern=found.re.pattern)] \
            if found and not named else []
    return out


def faults(text, root="."):
    """The reasons to refuse a command, as lines."""
    out = [SLEEP_LOOP] if LOOP.search(text) else []
    out += [TAIL_WAIT] if TAILED.search(text) else []
    return out + [SELF_MATCH.format(pattern=p) for p in self_matches(text)] \
        + unlocked(text, pathlib.Path(root))


def command(argv):
    """(command text, its directory): from the hook payload on stdin, or
    from argv and the cwd."""
    out = " ".join(argv[1:]), "."
    if argv[1:2] == ["--file"]:
        out = pathlib.Path(argv[2]).read_text("utf-8"), "."
    if "--hook" in argv:
        payload = okfconf.payload()
        tool = payload.get("tool_input") or {}
        out = tool.get("command") or "", payload.get("cwd") or "."
    return out


def main(argv):
    text, base = command(argv)
    root = os.environ.get("CLAUDE_PROJECT_DIR") or "."
    found = faults(text, root) + source_guard.faults(text, base)
    for line in found:
        print(line, file=sys.stderr)
    return 2 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
