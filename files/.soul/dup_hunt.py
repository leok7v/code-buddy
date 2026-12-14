#!/usr/bin/env python3
"""Hunt every copy in the whole tree, and name the commit that made it.

    dup_hunt.py [--root <project>] [--top <count>] [--suffix <.ext>]

`dup_lint.py` checks the lines one diff adds. This hunt reads every
source the same way. The hunt reports every block that repeats
another, as the same text or as the same shape under new names. A
block is a chain of runs that match in step. A key with more than MANY
places is a pattern of the language or of the project. The hunt lists
such a key once, with its count.

For each block the hunt asks `git blame` which commit wrote most of
the later place. That commit made the copy.

The report counts the blocks per commit, so the history shows who
made the most copies. When `lizard` is on the PATH, the hunt runs
`lizard -Eduplicate` over the same sources and marks each block that
it found too. The report is markdown on stdout, the largest block
first. The hunt only reads, and it exits 0. `--suffix` keeps the
sources with that suffix only.

The last table is a rough guess of the lines an extraction saves, per
area, with the tests apart from the sources. The later place of each
block is the copy. The lines of all copies count once per line, and
each block costs COST lines back for the shared function and its
calls.
"""

from __future__ import annotations

import collections
import re
import shutil
import subprocess
import sys

import dup_lint

MANY = 8
TOP = 40
COST = 3
DEPTH = 2
TEST = re.compile(r"(^|/)(tests?|\w*Tests?)(/|$)|(Tests?|_test|_spec)\.\w+$"
                  r"|(^|/)test_\w+\.\w+$", re.I)
LIZARD_PLACE = re.compile(r"^(\S+):(\d+) ~ (\d+)$")


def matches(places):
    """The pairs and the patterns of an index. A pair is
    {(mode, path a, path b): [(row a, row b)]} for two places of one key
    that are apart. A pattern is (mode, key, places) for a key with
    more than MANY places."""
    pairs = collections.defaultdict(list)
    patterns = []
    for (mode, key), where in places.items():
        size = dict(dup_lint.MODES)[mode]
        if len(where) > MANY:
            patterns.append((mode, key, where))
        elif len(where) > 1:
            for k, (a, i) in enumerate(where):
                for b, j in where[k + 1:]:
                    if dup_lint.apart((b, j), a, i, size):
                        pairs[(mode, a, b)].append((i, j))
    return pairs, patterns


def chained(steps):
    """[(row a, row b, length)] for each chain of steps in which both
    rows move by one."""
    out = []
    for i, j in sorted(steps):
        if out and out[-1][0] + out[-1][2] == i \
                and out[-1][1] + out[-1][2] == j:
            out[-1] = (out[-1][0], out[-1][1], out[-1][2] + 1)
        else:
            out.append((i, j, 1))
    return out


def blocks(pairs, rows_by_path):
    """[(lines, mode, (path, first, last), (path, first, last))] for
    each chain, with the file lines it spans."""
    out = []
    for (mode, a, b), steps in pairs.items():
        size = dict(dup_lint.MODES)[mode]
        for i, j, length in chained(steps):
            ra, rb = rows_by_path[a][mode], rows_by_path[b][mode]
            last = length + size - 2
            span_a = (a, ra[i][0], ra[i + last][0])
            span_b = (b, rb[j][0], rb[j + last][0])
            out.append((length + size - 1, mode, span_a, span_b))
    return single(sorted(out, key=lambda one: -one[0]))


def single(found):
    """The blocks with each one dropped that a larger block of the
    other mode already covers, at both places."""
    kept = []
    for one in found:
        if not any(covers(big, one) for big in kept):
            kept.append(one)
    return kept


def covers(big, small):
    """Whether one block spans both places of another."""
    return all(b[0] == s[0] and b[1] <= s[2] and s[1] <= b[2]
               for b, s in ((big[2], small[2]), (big[3], small[3])))


def author(span):
    """'hash date subject' of the commit that wrote most lines of a
    span, or '' outside git."""
    path, first, last = span
    run = subprocess.run(["git", "blame", "--porcelain", "-L",
                          f"{first},{last}", "--", path],
                         capture_output=True, encoding="utf-8",
                         cwd=dup_lint.ROOT)
    shas = [line.split()[0] for line in run.stdout.splitlines()
            if re.match(r"^[0-9a-f]{40} ", line)]
    top = collections.Counter(shas).most_common(1)
    show = subprocess.run(["git", "log", "-1", "--date=short",
                           "--format=%h %ad %<(50,trunc)%s",
                          top[0][0]],
                          capture_output=True, encoding="utf-8",
                          cwd=dup_lint.ROOT) if top else None
    return show.stdout.strip() if show else ""


def later(span_a, span_b):
    """The span of the two that the newer commit wrote."""
    stamp = [subprocess.run(["git", "log", "-1", "--format=%ct", "--",
                             span[0]], capture_output=True, encoding="utf-8",
                            cwd=dup_lint.ROOT).stdout.strip() or "0"
             for span in (span_a, span_b)]
    return span_b if int(stamp[1]) >= int(stamp[0]) else span_a


def lizard_spans(paths):
    """{path: [(first, last)]} of every block `lizard -Eduplicate`
    reports, or None when the tool is absent."""
    tool = shutil.which("lizard")
    run = subprocess.run([tool, "-Eduplicate"] + paths,
                         capture_output=True, encoding="utf-8",
                         cwd=dup_lint.ROOT) if tool else None
    out = collections.defaultdict(list) if run else None
    for line in run.stdout.splitlines() if run else []:
        place = LIZARD_PLACE.match(line.strip())
        if place:
            out[place.group(1)].append((int(place.group(2)),
                                        int(place.group(3))))
    return out


def agrees(spans, span):
    """Whether a lizard block overlaps the span, '?' without lizard."""
    path, first, last = span
    return "?" if spans is None else \
        "yes" if any(a <= last and first <= b
                     for a, b in spans.get(path, [])) else "no"


def rows(found, spans, top):
    """(table lines, {commit: [lines of copy]}) for the top blocks."""
    lines_out = []
    made = collections.defaultdict(list)
    for lines, mode, a, b in found[:top]:
        new = later(a, b)
        who = author(new)
        made[who].append(lines)
        lines_out.append(f"| {lines} | {mode} | {a[0]}:{a[1]}-{a[2]} | "
                         f"{b[0]}:{b[1]}-{b[2]} | {agrees(spans, new)} | "
                         f"{who} |")
    return lines_out, made


def report(found, patterns, spans, top):
    """The markdown report, as lines."""
    table_lines, made = rows(found, spans, top)
    out = [f"# Copies: {len(found)} block(s), {len(patterns)} pattern(s)",
           "", "| lines | mode | place | other place | lizard | made by |",
           "|---|---|---|---|---|---|"] + table_lines
    out += ["", f"## The commits that made the top {top} blocks", ""]
    out += [f"- {len(sizes)} block(s), {sum(sizes)} lines: {who}"
            for who, sizes in sorted(made.items(),
                                     key=lambda m: -sum(m[1]))]
    out += ["", "## Patterns, more than MANY places each", ""]
    out += [f"- {len(where)} places, {mode}: first at "
            f"{where[0][0]}, `{key[0][:60]}`"
            for mode, key, where in sorted(patterns,
                                           key=lambda p: -len(p[2]))[:top]]
    return out


def area(path):
    """(kind, name) of a path: `test` or `source`, and the first DEPTH
    parts of its directory."""
    return ("test" if TEST.search(path) else "source",
            "/".join(path.split("/")[:-1][:DEPTH]) or ".")


def saved(lines, blocks_count):
    """The lines an extraction saves, never below 0."""
    return max(lines - COST * blocks_count, 0)


def line(kind, name, total, lines, count):
    """One row of the savings table."""
    gain = saved(lines, count)
    return (f"| {kind} | {name} | {total} | {lines} | {count} | {gain} | "
            f"{100 * gain / max(total, 1):.1f} |")


def savings(found, paths):
    """The table of the lines an extraction saves, per area, as lines."""
    copied = collections.defaultdict(set)
    count = collections.Counter()
    for _, _, _, (path, first, last) in found:
        copied[path].update(range(first, last + 1))
        count[area(path)] += 1
    total = collections.Counter()
    for path in paths:
        total[area(path)] += len((dup_lint.ROOT / path)
                                 .read_text("utf-8", "replace").splitlines())
    lines = collections.Counter()
    for path, numbers in copied.items():
        lines[area(path)] += len(numbers)
    out = ["", "## Possible savings, a rough guess", "",
           "| kind | area | lines | copied lines | blocks | saved | percent |",
           "|---|---|---|---|---|---|---|"]
    order = sorted(total, key=lambda k: (k[0] == "test",
                                         -saved(lines[k], count[k])))
    out += [line(k[0], k[1], total[k], lines[k], count[k]) for k in order]
    for kind in ("source", "test"):
        keys = [k for k in total if k[0] == kind]
        out.append(line(kind, "all", sum(total[k] for k in keys),
                        sum(lines[k] for k in keys),
                        sum(count[k] for k in keys)))
    return out


def main(argv):
    top = int(argv[argv.index("--top") + 1]) if "--top" in argv else TOP
    suffix = argv[argv.index("--suffix") + 1] if "--suffix" in argv \
        else ""
    paths = [p for p in dup_lint.sources() if p.endswith(suffix)]
    rows_by_path = dup_lint.table(paths)
    pairs, patterns = matches(dup_lint.index(rows_by_path))
    found = blocks(pairs, rows_by_path)
    spans = lizard_spans(paths)
    print("\n".join(report(found, patterns, spans, top)
                    + savings(found, paths)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
