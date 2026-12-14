#!/usr/bin/env python3
"""Count, from the transcript of the harness, whether a session read the
notes of each source before the source.

    notes_count.py [--root <project>] [--last] [--since <UTC time>]
                   [<transcript.jsonl>]

With no transcript the script takes the newest one of the project,
under ~/.claude/projects. `--last` counts from the last compaction on.
`--since 2026-12-12T01:42` counts from that UTC time on, so the effect
of one release shows alone.

The script walks the tool calls in order. For each source it keeps
three places. They are the first `Read` of the source, the first
`Read` of its File concept, and the first print of the notes hook. The
script also
counts the reads of a part of a source, and the shell commands that
the source guard refuses.

One line of counts goes to stdout, then one line per source whose File
concept was not read first, the worst first. The script only reads,
and its exit status is 0.
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import sys

import notes_for
import source_guard

ROOT = notes_for.ROOT
WORST = 12
os.environ["CLAUDE_PROJECT_DIR"] = str(ROOT)


def newest():
    """The newest transcript of the project, or None."""
    name = re.sub(r"[/.]", "-", str(ROOT))
    found = sorted((pathlib.Path.home() / ".claude" / "projects" / name)
                   .glob("*.jsonl"), key=lambda p: p.stat().st_mtime)
    return found[-1] if found else None


def records(path, last, since):
    """The lines of a transcript as (text, record), from the last
    compaction on when `last`, and from the time `since` on when one is
    given. A time is the UTC text of the transcript, or a start of it."""
    out = []
    for line in path.read_text("utf-8", "replace").splitlines():
        try:
            record = json.loads(line)
        except ValueError:
            record = {}
        if last and record.get("isCompactSummary"):
            out = []
        if str(record.get("timestamp") or since) >= since:
            out.append((line, record))
    return out


def calls(record):
    """[(tool name, input)] of one record."""
    content = (record.get("message") or {}).get("content")
    return [(one.get("name", ""), one.get("input") or {})
            for one in content if isinstance(one, dict)
            and one.get("type") == "tool_use"] \
        if isinstance(content, list) else []


def parts(ranges):
    """The count of reads that took a part of a source. A run of ranges
    with no gap, from the first line to the last, is one whole-file
    read and counts as no part."""
    count = 0
    for rel, held in ranges.items():
        lines = len((ROOT / rel).read_text("utf-8", "replace").splitlines()) \
            if (ROOT / rel).is_file() else 0
        run = []
        for start, size in held + [(None, None)]:
            joined = bool(run) and start == run[-1][0] + run[-1][1]
            if run and not joined:
                whole = run[0][0] <= 1 and run[-1][0] + run[-1][1] > lines
                count += 0 if whole else len(run)
                run = []
            run += [(start, size)] if start is not None else []
    return count


def walked(found, bound):
    """What the walk of a transcript keeps: per path the index of its
    first Read and of its first hook print, and two counts."""
    first, printed, ranges = {}, {}, {}
    shell = 0
    for index, (text, record) in enumerate(found):
        for rel in (r for r in bound if r not in printed
                    and f"notes of {r};" in text):
            printed[rel] = index
        for name, tool in calls(record):
            rel = notes_for.relative(tool.get("file_path", "")) \
                if name == "Read" else ""
            if rel:
                first.setdefault(rel, index)
            if rel in bound and ("offset" in tool or "limit" in tool):
                ranges.setdefault(rel, []).append(
                    (int(tool.get("offset") or 1),
                     int(tool.get("limit") or 2000)))
            shell += name == "Bash" and bool(
                source_guard.faults(tool.get("command", ""), str(ROOT)))
    return first, printed, parts(ranges), shell


def verdicts(first, printed, bound):
    """[(order, source, verdict, hook)] for each source that was read.
    The verdict says when its File concept was read: first, later or
    never."""
    out = []
    for rel in sorted(r for r in first if r in bound):
        notes = [first[p.relative_to(ROOT).as_posix()] for p in bound[rel]
                 if p.relative_to(ROOT).as_posix() in first
                 and "/files/" in p.as_posix()]
        when = min(notes, default=None)
        verdict = "never" if when is None else \
            "first" if when < first[rel] else "later"
        hook = rel in printed and printed[rel] <= first[rel] + 1
        out.append((first[rel], rel, verdict, hook))
    return out


def report(found, partial, shell):
    """The lines of the count: one line of totals, then the worst
    sources."""
    count = {v: sum(1 for one in found if one[2] == v)
             for v in ("first", "later", "never")}
    late = [one for one in found if one[2] != "first"]
    return [f"notes-count: {len(found)} source(s) read. File concept "
            f"read first for {count['first']}, later for "
            f"{count['later']}, never for {count['never']}. The hook "
            f"printed the notes first for "
            f"{sum(1 for one in found if one[3])}. Reads of a part of "
            f"a source: {partial}. Shell reads or edits of a source: "
            f"{shell}."] + [f"  {verdict}: {rel}"
                            for _, rel, verdict, _ in late[:WORST]]


def main(argv):
    named = [a for a in argv[1:] if not a.startswith("--")
             and argv[argv.index(a) - 1] not in ("--root", "--since")]
    since = argv[argv.index("--since") + 1] if "--since" in argv else ""
    path = pathlib.Path(named[0]) if named else newest()
    lines = ["notes-count: no transcript"]
    if path is not None and path.is_file():
        bound = notes_for.bindings()
        first, printed, partial, shell = walked(
            records(path, "--last" in argv, since), bound)
        lines = report(verdicts(first, printed, bound), partial, shell)
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
