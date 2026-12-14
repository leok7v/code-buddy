#!/usr/bin/env python3
"""Fail when a diff adds prose to source instead of to notes/.

    comment_lint.py [--root <project>] [--staged]

In notes.conf `comment_prefix // .py=#`, a bare value is the default.
A `suffix=value` overrides it for that suffix. So `#` counts in Python
files and never on a C preprocessor line.

A repo with no commit has no diff to read. The first commit of a tree
is the baseline, and the gate counts nothing in it as added.

A comment line that Human ordered is not counted. One concept of the
feedback area, comments-of-human.md, holds each such line exactly as
the source carries it. The gate passes an added line that the concept
holds.
"""
import pathlib
import re
import subprocess
import sys

import okfconf

MAX_ADDED = 0
MAX_BLOCK = 4
MAX_RATIO = 0.25

ROOT = okfconf.root(sys.argv)
ORDERS = "/".join(["notes", "feedback", "comments-of-human.md"])
ORDERED = ROOT / ORDERS
CONF = okfconf.read(ROOT)
DIRS = tuple(okfconf.many(CONF, "comment_dirs"))
SUFFIXES = tuple(okfconf.many(CONF, "comment_suffix"))
PREFIXES = okfconf.many(CONF, "comment_prefix", ("//",))
DEFAULT_PREFIX = next((p for p in PREFIXES if "=" not in p), "//")
PREFIX_BY_SUFFIX = dict(p.split("=", 1) for p in PREFIXES if "=" in p)

def prefix_for(path):
    suffix = pathlib.Path(path).suffix
    return PREFIX_BY_SUFFIX.get(suffix, DEFAULT_PREFIX)
# A generated file's banner is emitted, not written, so its comment lines are
# not a choice anyone made and the budget cannot be spent on them.
GENERATED = tuple(okfconf.many(CONF, "generated"))

# Words that only appear when a comment is telling the story of how the code
# came to be, rather than what it is.
NARRATION = [
    "measured", "measurement", "the sweep", "experiment", "turns out",
    "used to", "instead of the old", "we tried", "this session",
    "revert before", "was a ", "no longer", "previously", "originally",
    "which is why it works", "the whole reason",
]

def added_lines(staged):
    cmd = ["git", "diff", "--unified=0"]
    if staged:
        cmd.append("--staged")
    out = subprocess.run(cmd, capture_output=True, encoding="utf-8",
                         cwd=ROOT).stdout
    path, rows = None, []
    for line in out.splitlines():
        if line.startswith("+++ b/"):
            path = line[6:]
        elif line.startswith("+") and not line.startswith("+++"):
            if path and path.endswith(SUFFIXES) \
                    and path not in GENERATED \
                    and any(path.startswith(d) for d in DIRS):
                rows.append((path, line[1:]))
    return rows

def ordered():
    """The comment lines that Human ordered: every line of the concept
    that holds them, stripped."""
    text = ORDERED.read_text("utf-8") if ORDERED.is_file() else ""
    return {line.strip() for line in text.splitlines()}


def main():
    rows = added_lines("--staged" in sys.argv) \
        if okfconf.committed(ROOT) else []
    permitted = ordered()
    rows = [(path, text) for path, text in rows
            if not (text.strip().startswith(prefix_for(path))
                    and text.strip() in permitted)]
    if not okfconf.committed(ROOT):
        print("comment-lint: no commit yet; the first commit is the "
              "baseline, and nothing in it counts as added")
    faults, comments, code, block, start = [], 0, 0, 0, None
    for path, text in rows:
        stripped = text.strip()
        prefix = prefix_for(path)
        if stripped.startswith(prefix) and not stripped.startswith("#!"):
            comments += 1
            block += 1
            start = start or (path, stripped)
            body = stripped.lstrip(prefix + " ").lower()
            for marker in NARRATION:
                if marker in body:
                    faults.append(f"{path}: narration ({marker!r}): {stripped}")
        else:
            if block > MAX_BLOCK and start:
                faults.append(
                    f"{start[0]}: {block}-line comment block, max {MAX_BLOCK}"
                    f" -- move the reasoning to ./notes/: {start[1]}")
            block, start = 0, None
            if stripped:
                code += 1
    if block > MAX_BLOCK and start:
        faults.append(f"{start[0]}: {block}-line comment block, max "
                      f"{MAX_BLOCK}: {start[1]}")
    ratio = comments / code if code else 0.0
    if comments > MAX_ADDED:
        faults.append(f"added {comments} comment line(s); the budget is "
                      f"{MAX_ADDED}. Delete them and write the prose as an "
                      f"./notes/ concept. Do NOT raise MAX_ADDED and do NOT "
                      f"stop to ask -- this fault is yours to clear. A "
                      f"line that Human ordered goes to {ORDERS} "
                      f"first, per comment-skill.")
    if ratio > MAX_RATIO:
        faults.append(f"added {comments} comment lines against {code} of code"
                      f" ({ratio:.0%}, max {MAX_RATIO:.0%})")
    for fault in faults:
        print("comment-lint:", fault)
    print(f"comment-lint: {len(faults)} fault(s); +{comments} comment "
          f"/ +{code} code lines")
    sys.exit(1 if faults else 0)

main()
