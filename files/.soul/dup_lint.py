#!/usr/bin/env python3
"""Fail when a diff adds source lines that already stand elsewhere.

    dup_lint.py [--root <project>] [--staged]

A copy and an edit leave two bodies where one function belongs. The
gate reads the lines that the diff adds to the sources of `covered`
and `source_suffix` in notes.conf. A path that `vendored` or
`generated` names is not read.

A source counts when git tracks it, so the scratch of `./tmp` and a
build never count.

A line counts when it holds a word or a number and is not a comment,
an import or a preprocessor line. A run of SAME counted lines that
equals a run in another place is a fault. A run of SHAPE counted lines
is a fault when the two runs differ only in their names and numbers.
Every line of the run must be an added line. A run needs VARIED
different lines or more in its mode. So a list of fields of one shape
is not a run of shapes.

A run cut from one place and put in another is a move. The old place
no longer holds the run, so the gate finds one copy and passes. A repo
with no commit has no diff, and the first commit is the baseline.
"""

from __future__ import annotations

import re
import subprocess
import sys

import okfconf

SAME = 5
SHAPE = 8
VARIED = 3
ROOT = okfconf.root(sys.argv)
CONF = okfconf.read(ROOT)
COVERED = okfconf.many(CONF, "covered")
SUFFIX = tuple(okfconf.many(CONF, "source_suffix"))
SKIPPED = tuple(okfconf.many(CONF, "vendored") + okfconf.many(CONF,
                                                              "generated"))
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
TOKEN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*|\d+(?:\.\d+)?")
WORDY = re.compile(r"[A-Za-z0-9]")
SPACE = re.compile(r"\s+")
NOT_CODE = ("#", "//", "/*", "*", "--", "import ", "from ", "using ",
            "use ", "package ", "@import", "require ")
KEYWORDS = set("""
    if else elif for while do return let var val func fn def class struct
    enum static const try throw throws catch in switch case default break
    public private internal final self nil null None true false void int
    float double guard async await new and or not is as with yield lambda
    match impl pub mut""".split())
MODES = (("same text", SAME), ("same shape, new names", SHAPE))


def shaped(text):
    """The line with each name and number that is not a keyword as `w`."""
    return TOKEN.sub(lambda m: m.group(0) if m.group(0) in KEYWORDS
                     else "w", text)


def counted(lines):
    """{mode: [(lineno, key)]} for each line that counts in each mode. A
    line that ends in a comma is an item of a list, and its shape alone
    says nothing."""
    texts = [(number, SPACE.sub(" ", line.strip()))
             for number, line in enumerate(lines, 1)]
    code = [(number, text) for number, text in texts
            if WORDY.search(text) and not text.startswith(NOT_CODE)]
    return {MODES[0][0]: code,
            MODES[1][0]: [(number, shaped(text)) for number, text in code
                          if not text.endswith(",")]}


def runs(rows, size):
    """[(index, key)] for each run of `size` counted rows that holds
    VARIED different lines or more. A list of fields of one shape is
    data."""
    keys = ((i, tuple(row[1] for row in rows[i:i + size]))
            for i in range(len(rows) - size + 1))
    return [(i, key) for i, key in keys if len(set(key)) >= VARIED]


def sources():
    """Every covered source that git tracks, as a path relative to the
    root. Outside git, every covered source on disk."""
    held = okfconf.tracked(ROOT)
    found = (p for area in COVERED for p in okfconf.walk(ROOT / area)
             if p.is_file() and p.name.endswith(SUFFIX))
    rels = (p.relative_to(ROOT).as_posix() for p in found)
    return sorted(r for r in rels
                  if not any(part.startswith(".") for part in r.split("/"))
                  and not r.startswith(SKIPPED)
                  and (held is None or r in held))


def table(paths):
    """{path: {mode: rows}} for each source."""
    return {path: counted((ROOT / path).read_text("utf-8", "replace")
                          .splitlines()) for path in paths}


def index(rows_by_path):
    """{(mode, key): [(path, index)]} over every run of every source."""
    out = {}
    for path, rows in rows_by_path.items():
        for mode, size in MODES:
            for i, key in runs(rows[mode], size):
                out.setdefault((mode, key), []).append((path, i))
    return out


def added(staged):
    """{path: {lineno}} for each line the diff adds."""
    cmd = ["git", "diff", "--unified=0"] + (["--staged"] if staged else [])
    text = subprocess.run(cmd, capture_output=True, encoding="utf-8",
                          cwd=ROOT).stdout
    out = {}
    path = None
    for line in text.splitlines():
        hunk = HUNK.match(line)
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
        elif hunk and path:
            first, count = int(hunk.group(1)), int(hunk.group(2) or "1")
            out.setdefault(path, set()).update(range(first, first + count))
    return out


def apart(where, path, i, size):
    """Whether a place is another run than the one at `path`, `i`."""
    return where[0] != path or abs(where[1] - i) >= size


def found(path, rows, new, places):
    """[(first, last, mode, other path, other line)] for each run of
    added lines that repeats another place."""
    out = []
    for mode, size in MODES:
        lines = rows[mode]
        for i, key in runs(lines, size):
            others = [w for w in places.get((mode, key), [])
                      if apart(w, path, i, size)]
            fresh = all(row[0] in new for row in lines[i:i + size])
            if fresh and others:
                out.append((lines[i][0], lines[i + size - 1][0], mode,
                            others[0]))
    return out


def merged(hits):
    """The hits of one file with each overlap folded into the first."""
    kept = []
    for hit in sorted(hits):
        if kept and hit[0] <= kept[-1][1]:
            kept[-1] = (kept[-1][0], max(kept[-1][1], hit[1])) + kept[-1][2:]
        else:
            kept.append(hit)
    return kept


def main(argv):
    paths = sources()
    diff = added("--staged" in argv) if okfconf.committed(ROOT) else {}
    touched = [p for p in paths if p in diff]
    rows_by_path = table(paths) if touched else {}
    places = index(rows_by_path)
    faults = []
    for path in touched:
        lines = [(path,) + hit for hit in merged(
            found(path, rows_by_path[path], diff[path], places))]
        faults += lines
    for path, first, last, mode, (other, i) in faults:
        line = rows_by_path[other][mode][i][0]
        print(f"dup-lint: {path}:{first}-{last} repeats {other}:{line} "
              f"({mode}). Extract one function that both places call. "
              "Do NOT raise SAME or SHAPE, do NOT reword the copy to "
              "pass, and do NOT stop to ask: this fault is yours to clear.")
    count = sum(len(diff[p]) for p in touched)
    print(f"dup-lint: {len(faults)} fault(s) over {count} added line(s) "
          f"in {len(touched)} source(s)")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
