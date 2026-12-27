#!/usr/bin/env python3
"""Hold the boundaries of the modules to a recorded budget.

    shape_lint.py [--root <project>] check     compare the tree to the budget
    shape_lint.py [--root <project>] record    write the budget of the tree

`modules` in notes.conf names the folders of the modules, the lowest
layer first. A source belongs to the module of the longest folder that
holds it. `frozen` names folders that are copies of another repo, and
the lint skips them. `trusted` names regular expressions of things that
are believed and not checked. Examples are a skipped test, an expected
failure and a function that a proof takes as true.

A name that one module defines is a function or a type of it, and a
name that two modules define is left out. A use is a source of one
module that holds the name of another module. The budget lives in
notes/shape.txt and has four counts:

- the uses of each pair of modules
- the uses that go up the order of the layers
- the names of each module that others use
- the trusted things.

`check` prints a fault for each count over its budget and exits 1.
Take the use back. Or run `record` in the same commit, and name the
change on a `Shape:` line of the message. A count under its
budget is no fault. With no `modules` key the lint does nothing.
"""

from __future__ import annotations

import collections
import re
import sys

import okfconf
import reach

BUDGET = "/".join(["notes", "shape.txt"])
KINDS = {"reach": "uses of the names of {2} in {1}",
         "up": "uses that go up from {1} to {2}",
         "api": "names of {1} that another module uses",
         "trusted": "things trusted and not checked"}


def module_of(path, modules):
    """The module of a path: the longest folder of `modules` that holds
    it, or ''."""
    held = [one for one in modules
            if path == one or path.startswith(one.rstrip("/") + "/")]
    return max(held, key=len) if held else ""


def owners(tree, modules):
    """{name: module} for each name that exactly one module defines."""
    found = collections.defaultdict(set)
    for path, name, _ in tree.spans:
        found[name].add(module_of(path, modules))
    for one in tree.blocks:
        for name in one.names:
            found[name].add(module_of(one.path, modules))
    return {name: next(iter(held)) for name, held in found.items()
            if len(held) == 1 and "" not in held}


def counts(root, conf):
    """({key: count} of the tree, with a key such as `reach|A|B`, and a
    line for each trusted pattern that matches nothing). A pattern reads
    each line on its own, so `^` starts a line."""
    modules = okfconf.many(conf, "modules")
    frozen = tuple(okfconf.many(conf, "frozen"))
    marks = [re.compile(one, re.M) for one in okfconf.many(conf, "trusted")]
    text = {path: lines for path, lines in reach.sources(root).items()
            if not path.startswith(frozen) and module_of(path, modules)}
    tree = reach.tree_of(text, okfconf.lizard())
    named = owners(tree, modules)
    out = collections.Counter()
    used = collections.defaultdict(set)
    for path, lines in text.items():
        mine = module_of(path, modules)
        words = set(reach.WORD.findall(reach.code(lines, range(1, len(lines)
                                                                + 1))))
        for word in words:
            other = named.get(word, mine)
            if other != mine:
                out[f"reach|{mine}|{other}"] += 1
                used[other].add(word)
                if modules.index(other) > modules.index(mine):
                    out[f"up|{mine}|{other}"] += 1
        for mark in marks:
            out[f"mark|{mark.pattern}"] += len(mark.findall("\n".join(lines)))
    for module, names in used.items():
        out[f"api|{module}"] = len(names)
    out["trusted"] = sum(out.pop(f"mark|{mark.pattern}", 0) for mark in marks)
    return out, [f"shape: the trusted pattern {mark.pattern} matches nothing"
                 for mark in marks if not any(
                     mark.search("\n".join(lines)) for lines in text.values())]


def recorded(root):
    """{key: count} of notes/shape.txt."""
    path = root / BUDGET
    lines = path.read_text("utf-8").splitlines() if path.is_file() else []
    return {line.rpartition("|")[0]: int(line.rpartition("|")[2])
            for line in lines if "|" in line and not line.startswith("#")}


def faults(now, budget):
    """A line for each count over its budget."""
    out = []
    for key, count in sorted(now.items()):
        held = budget.get(key, 0)
        parts = key.split("|")
        what = KINDS[parts[0]].format(*parts, "", "")
        out += [f"shape: {what}: {count}, budget {held}"] \
            if count > held else []
    return out


def written(root, now):
    """Write the budget, one line a key. The lines for the report."""
    old = recorded(root)
    lines = ["# The budget of the boundaries, written by shape_lint.py "
             "record."]
    lines += [f"{key}|{count}" for key, count in sorted(now.items())]
    (root / BUDGET).parent.mkdir(parents=True, exist_ok=True)
    (root / BUDGET).write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    return [f"shape: {key} {old.get(key, 0)} -> {now.get(key, 0)}"
            for key in sorted(set(old) | set(now))
            if old.get(key, 0) != now.get(key, 0)]


def main(argv):
    root = okfconf.root(argv)
    conf = okfconf.read(root)
    verb = next((one for one in argv[1:] if one in ("check", "record")),
                "check")
    status = 0
    if okfconf.many(conf, "modules") and okfconf.lizard():
        now, unmatched = counts(root, conf)
        lines = written(root, now) if verb == "record" \
            else faults(now, recorded(root))
        lines = unmatched + lines
        status = 1 if verb == "check" and lines else 0
        lines += ["shape: a count is over its budget. Take the use back, or "
                  "run shape_lint.py record in this commit and name the "
                  "change on a Shape: line of the message"] if status else []
        print("\n".join(lines + [f"shape: {len(now)} count(s), "
                                 f"{verb} done"]))
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv))
