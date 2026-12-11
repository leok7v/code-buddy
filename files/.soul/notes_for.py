#!/usr/bin/env python3
"""Print the concepts that name a source, so a session reads them with
the source.

    notes_for.py [--root <project>] <source>...
    notes_for.py [--root <project>] --partners <source>...
    notes_for.py [--root <project>] --staged
    notes_for.py --hook

A concept names a source through a `sources:` entry under the
`code_url` of notes.conf. The File concept of a source is printed whole.
Every other concept is one line: its path, its type and its title.

`--partners` adds the partners of each source and the paths of their
concepts. A partner is a source of the repo that the file names by
stem, or one that names the file by stem. Every tracked file with a
source suffix is searched, covered or not. A source that one concept binds
beside the file is a partner too. The match is by word, so the list can
hold a file that only shares a word. `--staged` takes the staged
sources and implies `--partners`.

`--hook` is the PostToolUse hook of the harness. The script reads the
hook payload on stdin and takes the file of a `Read`, an `Edit` or a
`Write`. An edit implies `--partners`. The print goes back to the
session as context. With the partners comes one line that names the
skills of the source: the code skill and the skill of its language.

The root is CLAUDE_PROJECT_DIR, else the cwd. The script prints nothing
for a file that is not a source, and the exit status is 0 in every
mode.
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess
import sys

if "--hook" in sys.argv and os.environ.get("CLAUDE_PROJECT_DIR"):
    os.chdir(os.environ["CLAUDE_PROJECT_DIR"])

import okf_lint  # noqa: E402
import okfconf  # noqa: E402

ROOT = okf_lint.ROOT
BUNDLE = ROOT / "notes"
EDITS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
SKILLS = {".c": "c-code", ".h": "c-code", ".m": "c-code",
          ".cpp": "cpp-code", ".cc": "cpp-code", ".hpp": "cpp-code",
          ".mm": "cpp-code", ".swift": "swift-code", ".py": "python-code",
          ".js": "js-code", ".ts": "js-code", ".jsx": "js-code",
          ".tsx": "js-code", ".go": "go-code", ".rs": "rust-code",
          ".sh": "shell"}
STEM = 3
CAP = 40
PARTNERS = 12


def bindings():
    """{relative source path: [concept path]} over the bundle."""
    out = {}
    url = okf_lint.CODE_URL
    for path in okf_lint.concepts(BUNDLE) if BUNDLE.is_dir() else []:
        front = okf_lint.frontmatter(path.read_text())
        for one in front.get("sources") or []:
            if url and one.startswith(url):
                out.setdefault(one[len(url):], []).append(path)
    return out


def covered(rel):
    """Whether a relative path is a source of a covered area."""
    inside = any(rel == area or rel.startswith(area.rstrip("/") + "/")
                 for area in okf_lint.COVERED)
    return inside and not okf_lint.scratch(rel) \
        and pathlib.PurePath(rel).suffix in okf_lint.SOURCE_SUFFIX


def source(rel, bound):
    """Whether the notes of a path are owed: a covered source, or a file
    outside the bundle that a concept names."""
    return bool(rel) and not rel.startswith("notes/") \
        and (rel in bound or covered(rel))


def texts():
    """{relative path: text} of every source of the repo: each tracked
    file with a source suffix, and each covered source. A partner can
    sit outside the covered areas."""
    run = subprocess.run(["git", "ls-files"], cwd=ROOT,
                         capture_output=True, text=True)
    tracked = [rel for rel in run.stdout.split("\n")
               if pathlib.PurePath(rel).suffix in okf_lint.SOURCE_SUFFIX
               and not okf_lint.scratch(rel)]
    walked = [one.relative_to(ROOT).as_posix()
              for area in okf_lint.COVERED
              for one in okfconf.walk(ROOT / area)]
    return {rel: (ROOT / rel).read_text(errors="replace")
            for rel in sorted(set(tracked) | {w for w in walked if covered(w)})
            if (ROOT / rel).is_file()}


def word(stem, text):
    """Whether a stem of STEM characters or more stands in a text as a
    whole word."""
    return len(stem) >= STEM and re.search(
        rf"(?<!\w){re.escape(stem)}(?!\w)", text) is not None


def partners(rel, bound):
    """The partners of one source, sorted: by stem word in either
    direction, and by a concept that binds both."""
    found = texts()
    stem = pathlib.PurePath(rel).stem
    mine = found.get(rel, "")
    out = {other for other, text in found.items()
           if word(pathlib.PurePath(other).stem, mine) or word(stem, text)
           or pathlib.PurePath(other).stem == stem}
    for path in bound.get(rel, []):
        out |= {one for one, paths in bound.items() if path in paths}
    return sorted(out - {rel})


def concept(path):
    """The lines for one concept: its path, type and title, and the body
    of a File concept, at most CAP lines."""
    text = path.read_text()
    front = okf_lint.frontmatter(text)
    kind = front.get("type", "?")
    out = [f"  {path.relative_to(ROOT).as_posix()} ({kind}): "
           f"{front.get('title', '')}"]
    if kind == "File":
        body = text.partition("\n---\n")[2].strip().splitlines()
        out += [f"    {one}" for one in body[:CAP]]
    return out


def near(rel, bound):
    """The lines for the partners of one source."""
    found = partners(rel, bound)
    out = [f"partners of {rel}; after the edit, check that every "
           "sentence of each concept below is still true:"] if found \
        else [f"{rel} has no partner"]
    for other in found[:PARTNERS]:
        names = " ".join(p.relative_to(ROOT).as_posix()
                         for p in bound.get(other, []))
        out.append(f"  {other}: {names or 'no concept'}")
    if len(found) > PARTNERS:
        out.append(f"  and {len(found) - PARTNERS} more; run "
                   f".soul/notes_for.py --root . --partners {rel}")
    return out


def skills(rel):
    """The line that names the skills of one source, for an edit. A skill
    the project does not carry is left out."""
    names = ["code", SKILLS.get(pathlib.PurePath(rel).suffix, "")]
    held = [f"{name}-skill" for name in names
            if (ROOT / ".claude" / "skills" / f"{name}-skill"
                / "SKILL.md").is_file()]
    return [f"skills of {rel}; invoke each, or read its SKILL.md whole, "
            f"once in a session, before the first edit: {' '.join(held)}"] \
        if held else []


def notes(rel, bound, deep):
    """The lines for one source."""
    found = bound.get(rel, [])
    out = [f"notes of {rel}; read each concept whole:"] if found \
        else [f"no concept names {rel}; write its File concept in the "
              "same commit"]
    for path in found:
        out += concept(path)
    return out + (near(rel, bound) + skills(rel) if deep else [])


def relative(name):
    """A path as given, relative to the root when the path is inside."""
    path = pathlib.Path(name).resolve()
    return path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) \
        else ""


def hooked():
    """(relative path, deep) from the hook payload on stdin. The path is
    empty for a file outside the root and for a payload with no file."""
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        payload = {}
    name = (payload.get("tool_input") or {}).get("file_path", "")
    return relative(name) if name else "", payload.get("tool_name") in EDITS


def staged():
    """The staged paths, relative to the root."""
    run = subprocess.run(["git", "diff", "--staged", "--name-only",
                          "--diff-filter=ACMR"], cwd=ROOT,
                         capture_output=True, text=True)
    return run.stdout.split()


def main(argv):
    bound = bindings()
    deep = "--partners" in argv or "--staged" in argv
    if "--hook" in argv:
        rel, deep = hooked()
        rels = [rel]
    elif "--staged" in argv:
        rels = staged()
    else:
        rels = [relative(a) for a in argv[1:] if not a.startswith("--")
                and argv[argv.index(a) - 1] != "--root"]
    lines = [line for rel in rels if source(rel, bound)
             for line in notes(rel, bound, deep)]
    text = "\n".join(lines)
    if lines and "--hook" in argv:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PostToolUse", "additionalContext": text}}))
    elif lines:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
