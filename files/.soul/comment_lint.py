#!/usr/bin/env python3
"""Fail when a diff adds prose to source instead of to notes/.

    comment_lint.py [--root <project>] [--staged]

In notes.conf `comment_prefix // .py=#`, a bare value is the default.
A `suffix=value` overrides it for that suffix. So `#` counts in Python
files and never on a C preprocessor line.

A source of `//` also has block comments, and each line of a block
counts, a KDoc or a Javadoc block too. The gate reads the whole file to
know which added line stands inside a block.

A repo with no commit has no diff to read. The first commit of a tree
is the baseline, and the gate counts nothing in it as added.

A comment line that Human ordered is not counted. One concept of the
feedback area, comments-of-human.md, holds each such line exactly as
the source carries it. The gate passes an added line that the concept
holds.
"""
import itertools
import pathlib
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
BLOCKED = ("//", "/*")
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

def text_of(path, staged):
    """The lines of one source: the staged copy, or the file on disk."""
    run = subprocess.run(["git", "show", f":{path}"], capture_output=True,
                         cwd=ROOT) if staged else None
    data = run.stdout if run else (ROOT / path).read_bytes()
    return [line.rstrip("\r")
            for line in data.decode("utf-8", "replace").split("\n")]


def commented(path, lines):
    """Whether each line is a comment line. A source of `//` also has
    block comments: a line that starts with `/*`, and each line after it
    up to `*/`. A line with code after the end of a block is code."""
    prefix = prefix_for(path)
    out = []
    inside = False
    for line in lines:
        text = line.strip()
        block = inside or (prefix in BLOCKED and text.startswith("/*"))
        body = text if inside else text[2:]
        closed = block and "*/" in body
        out.append(not body.partition("*/")[2].strip() if closed
                   else block or (text.startswith(prefix)
                                  and not text.startswith("#!")))
        inside = block and not closed
    return out


def added_lines(staged):
    """[(path, line, whether it is a comment)] for each added line of a
    source that the gate covers."""
    rows = []
    for path, numbers in sorted(okfconf.added(ROOT, staged).items()):
        if path.endswith(SUFFIXES) and path.startswith(DIRS) \
                and path not in GENERATED:
            lines = text_of(path, staged)
            marks = commented(path, lines)
            rows += [(path, lines[n - 1], marks[n - 1])
                     for n in sorted(numbers) if n <= len(lines)]
    return rows


def ordered():
    """The comment lines that Human ordered: every line of the concept
    that holds them, stripped."""
    text = ORDERED.read_text("utf-8") if ORDERED.is_file() else ""
    return {line.strip() for line in text.splitlines()}


def narrated(rows):
    """A fault for each comment line that tells a story."""
    return [f"{path}: narration ({marker!r}): {text.strip()}"
            for path, text, comment in rows if comment
            for marker in NARRATION if marker in text.lower()]


def towering(rows):
    """A fault for each run of more than MAX_BLOCK comment lines."""
    runs = [list(run) for comment, run in
            itertools.groupby(rows, key=lambda row: row[2]) if comment]
    return [f"{run[0][0]}: {len(run)}-line comment block, max {MAX_BLOCK}"
            f" -- move the reasoning to ./notes/: {run[0][1].strip()}"
            for run in runs if len(run) > MAX_BLOCK]


def spent(comments, code):
    """The faults of the budget: the count of the comment lines, and
    their ratio to the code."""
    ratio = comments / code if code else 0.0
    out = [f"added {comments} comment line(s); the budget is "
           f"{MAX_ADDED}. Delete them and write the prose as an "
           f"./notes/ concept. Do NOT raise MAX_ADDED and do NOT "
           f"stop to ask -- this fault is yours to clear. A "
           f"line that Human ordered goes to {ORDERS} "
           f"first, per comment-skill."] if comments > MAX_ADDED else []
    return out + ([f"added {comments} comment lines against {code} of code"
                   f" ({ratio:.0%}, max {MAX_RATIO:.0%})"]
                  if ratio > MAX_RATIO else [])


def main(argv):
    committed = okfconf.committed(ROOT)
    if not committed:
        print("comment-lint: no commit yet; the first commit is the "
              "baseline, and nothing in it counts as added")
    permitted = ordered()
    rows = [(path, text, comment) for path, text, comment in
            (added_lines("--staged" in argv) if committed else [])
            if not (comment and text.strip() in permitted)]
    comments = sum(1 for row in rows if row[2])
    code = sum(1 for row in rows if not row[2] and row[1].strip())
    faults = narrated(rows) + towering(rows) + spent(comments, code)
    for fault in faults:
        print("comment-lint:", fault)
    print(f"comment-lint: {len(faults)} fault(s); +{comments} comment "
          f"/ +{code} code lines")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
