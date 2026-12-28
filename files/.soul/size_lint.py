#!/usr/bin/env python3
"""Stop the growth of the functions that are already past the signs.

    size_lint.py [--root <project>] check [--staged | --since <rev>]
    size_lint.py [--root <project>] record

The budget in notes/size.txt lists each function over the limit today,
with its cyclomatic count and its lines of code from lizard. `check`
fails when a listed function grows, or when a function crosses the
limit for the first time. A function that shrinks is no fault. A
project with no budget yet passes, and the check says to record one. With
`--staged` the check reads the staged sources only, so a commit pays
for the files it touches.

With `--since <rev>` it reads the files that
changed since that commit, for a series that `git am` brought in with
no hook. A listed function that shrank gets one line that asks for
`record`, so its budget does not stay high.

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
        out += [f"size: {key[0]}:{key[1]} shrank to count {size[0]} and "
                f"{size[1]} lines; run record so the budget follows"] \
            if held and size < held and not grew else []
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


def changed(root, argv):
    """The paths a check reads: the staged ones, the ones changed since a
    commit, or None for the whole tree."""
    since = argv[argv.index("--since") + 1] if "--since" in argv else ""
    cmd = ["git", "diff", "--name-only", "--diff-filter=ACMR"] + \
        (["--staged"] if "--staged" in argv else [f"{since}..HEAD"])
    run = subprocess.run(cmd, cwd=root, capture_output=True,
                         encoding="utf-8") if since or "--staged" in argv \
        else None
    return set(run.stdout.split()) if run else None


def main(argv):
    root = okfconf.root(argv)
    conf = okfconf.read(root)
    numbers = okfconf.many(conf, "size_limit", ("15", "60"))
    limit = (int(numbers[0]), int(numbers[1]))
    exempt = set(okfconf.many(conf, "size_exempt"))
    picked = changed(root, argv)
    paths = sorted(one for one in reach.sources(root)
                   if picked is None or one in picked) \
        if picked is None or picked else []
    now = measured(root, paths)
    record = "record" in argv
    begun = (root / BUDGET).is_file()
    lines = written(root, now, limit) if record \
        else faults(now, recorded(root), limit, exempt) if begun \
        else ["size: no budget yet; run size_lint.py record one time and "
              "commit notes/size.txt with a Size: line"]
    record = record or not begun
    status = 1 if any("budget" in line for line in lines) and not record \
        else 0
    lines += ["size: extract first, in a commit of its own. Or run "
              "size_lint.py record in this commit and name the reason on a "
              "Size: line of the message"] if status else []
    print("\n".join(lines + [f"size: {len(now)} function(s) read"]))
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv))
