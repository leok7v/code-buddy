#!/usr/bin/env python3
"""Stop the growth of the functions that are already past the signs.

    size_lint.py [--root <project>] check [--staged]
    size_lint.py [--root <project>] record

The budget in notes/size.txt lists each function over the limit today,
with its cyclomatic count and its lines of code from lizard. `check`
fails when a listed function grows, or when a function crosses the
limit for the first time. A function that shrinks is no fault. A
project with no budget yet passes, and the check says to record one. With
`--staged` the check reads the staged sources only, so a commit pays
for the files it touches.

`size_limit <count> <lines>` in notes.conf sets the limit, default 15
and 60. `size_exempt` names paths, or `<path>:<function>`, that stay
out: a flat dispatch, a table, a function that a planned step deletes.
The way out of a fault is to extract first, in a commit of its own. Or
run `record` in the commit, and name the reason on a `Size:` line of
the message.
"""

from __future__ import annotations

import subprocess
import sys

import okfconf
import reach

BUDGET = "/".join(["notes", "size.txt"])


def measured(root, paths):
    """{(path, function): (count, lines)} from lizard, the largest of a
    name that a file holds twice. A Metal source counts too."""
    tool = okfconf.lizard()
    text = {one: (root / one).read_text("utf-8", "replace").split("\n")
            for one in paths}
    out = {}
    for path, row in reach.rows_of(text, tool) if tool and paths else []:
        key = (path, row[7].split("::")[-1])
        size = (int(row[1]), int(row[0]))
        out[key] = max(size, out.get(key, size))
    return out


def recorded(root):
    """{(path, function): (count, lines)} of notes/size.txt."""
    path = root / BUDGET
    lines = path.read_text("utf-8").splitlines() if path.is_file() else []
    rows = [line.split("|") for line in lines
            if line.count("|") == 3 and not line.startswith("#")]
    return {(a, b): (int(c), int(d)) for a, b, c, d in rows}


def over(size, limit):
    """Whether a size is past the limit in count or in lines."""
    return size[0] > limit[0] or size[1] > limit[1]


def faults(now, budget, limit, exempt):
    """A line for each function that grew or newly crossed the limit."""
    out = []
    for key, size in sorted(now.items()):
        held = budget.get(key)
        free = key[0] in exempt or f"{key[0]}:{key[1]}" in exempt
        grew = held and (size[0] > held[0] or size[1] > held[1])
        fresh = not held and over(size, limit)
        out += [f"size: {key[0]}:{key[1]} has count {size[0]} and "
                f"{size[1]} lines, budget "
                f"{held if held else 'none, the limit is ' + str(limit)}"] \
            if (grew or fresh) and not free else []
    return out


def written(root, now, limit):
    """Write the functions over the limit to the budget."""
    rows = [f"{a}|{b}|{c}|{d}" for (a, b), (c, d) in sorted(now.items())
            if over((c, d), limit)]
    head = ["# Functions past the limit, written by size_lint.py record: "
            "path|function|count|lines."]
    (root / BUDGET).parent.mkdir(parents=True, exist_ok=True)
    (root / BUDGET).write_bytes(("\n".join(head + rows) + "\n")
                                .encode("utf-8"))
    return [f"size: {len(rows)} function(s) past the limit recorded"]


def staged(root):
    """The staged paths."""
    run = subprocess.run(["git", "diff", "--staged", "--name-only",
                          "--diff-filter=ACMR"], cwd=root,
                         capture_output=True, encoding="utf-8")
    return set(run.stdout.split())


def main(argv):
    root = okfconf.root(argv)
    conf = okfconf.read(root)
    numbers = okfconf.many(conf, "size_limit", ("15", "60"))
    limit = (int(numbers[0]), int(numbers[1]))
    exempt = set(okfconf.many(conf, "size_exempt"))
    paths = sorted(reach.sources(root))
    paths = [one for one in paths if one in staged(root)] \
        if "--staged" in argv else paths
    now = measured(root, paths)
    record = "record" in argv
    begun = (root / BUDGET).is_file()
    lines = written(root, now, limit) if record \
        else faults(now, recorded(root), limit, exempt) if begun \
        else ["size: no budget yet; run size_lint.py record one time and "
              "commit notes/size.txt with a Size: line"]
    record = record or not begun
    status = 1 if lines and not record else 0
    lines += ["size: extract first, in a commit of its own. Or run "
              "size_lint.py record in this commit and name the reason on a "
              "Size: line of the message"] if status else []
    print("\n".join(lines + [f"size: {len(now)} function(s) read"]))
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv))
