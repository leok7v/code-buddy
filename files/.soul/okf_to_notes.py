#!/usr/bin/env python3
"""Move the bundle of an older install from okf/ to notes/.

    okf_to_notes.py [--root <project>]

The script renames the directory, with `git mv` when git tracks it. Then
the script rewrites every `okf/` path to `notes/` in a fixed set of
files. The set is notes.conf, CLAUDE.md, CLAUDE.local.md, .gitignore and
.git/info/exclude. The set also holds every markdown file that the
`prose` key of notes.conf names. The `prose` key itself changes with
them, and names AGENT.md where it named SOUL.md.

The config file of an older install moves with the directory, from the
name of the format to notes.conf. The run that moves the config also
changes the names of the old layout in the same files. The names are
the config, the installer, the URL of the old public repo, and the
rules file that was SOUL.md and is AGENT.md.

A line that names a numbered section of the old rules file is printed,
for a fix by hand. The soul block of CLAUDE.md is not searched, because
the install replaces it. A later run changes no name, because SOUL.md
is then the persona.

Three things stay. The format keeps its name in okf_lint.py and in
`okf_version`. A URL keeps its path, unless it starts with the
`code_url` of notes.conf. A link into another repo then stays.
AGENT.md, SOUL.md, INSTALL.md and log.md are not rewritten. The
origin owns the first, the agent the second, and the hook writes the
last.

One line per changed file. The last lines name every tracked file that
still holds `okf/`, for a fix by hand. A kept name at any depth and a
path of `vendored` are not named. A second run changes nothing.
When the directory already moved, the script rewrites the paths only.

The table of closed tasks moves from notes/tasks.md to
notes/tasks-closed.md, because each trigger reads the task list whole.
A second run moves nothing. In the origin, which holds
template/AGENT.md, the script does that move and nothing else, because
the origin names the old layout on purpose.
When okf/ and notes/ both exist, the script changes nothing and exits
1.
"""

from __future__ import annotations

import pathlib
import re
import subprocess
import sys

import okfconf

ROOT = okfconf.root(sys.argv)
OLD, NEW = "okf", "notes"
OLD_CONF, CONF = "okf" + ".conf", "notes.conf"
NAMES = [(OLD_CONF, CONF), ("SOUL-INSTALL.md", "INSTALL.md"),
         ("SOUL.md", "AGENT.md"),
         ("github.com/leok7v/agentic.devs", "github.com/leok7v/code-buddy"),
         ("github.com/leok7v/agentic.soul", "github.com/leok7v/code-buddy")]
BLOCK = re.compile(r"<!-- soul -->\n.*?<!-- /soul -->\n", re.S)
SECTION = re.compile(r"AGENT\.md`?,? section \d+")
PATH = re.compile(r"(?<![\w-])okf/")
URL_OR_PATH = re.compile(r"https?://[^\s)\]\"'<>]+|(?<![\w-])okf/")
PROSE = re.compile(r"^prose\s.*$", re.M)
BARE = re.compile(r"(?<![\w/.-])okf(?![\w/.-])")
FIXED = [CONF, "CLAUDE.md", "CLAUDE.local.md", ".gitignore",
         ".git/info/exclude"]
KEPT = {"AGENT.md", "SOUL.md", "INSTALL.md", "SOUL-INSTALL.md", "log.md"}


def renamed(text):
    """The text with the names of the old layout replaced: the config,
    the installer, the rules file and the URL of the old public repo."""
    out = text
    for old, new in NAMES:
        out = out.replace(old, new)
    return out


def step(hit, own):
    """One match of `URL_OR_PATH` after the move. A path is renamed. A
    URL changes only when it starts with `own`, the code_url of the
    project."""
    url = hit.startswith("http")
    mine = url and bool(own) and hit.startswith(own)
    return PATH.sub(f"{NEW}/", hit) if mine else hit if url else f"{NEW}/"


def pathed(text, own):
    """The text with each bundle path renamed, and each URL into another
    repo kept."""
    return URL_OR_PATH.sub(lambda found: step(found.group(0), own), text)


def own_url():
    """The code_url of the project, or an empty text."""
    return okfconf.one(okfconf.read(ROOT), "code_url") or ""


def moved(text, conf, names):
    """The text with every bundle path renamed. In notes.conf the bare
    word is a path too, and the `prose` key names AGENT.md where it
    named the generated SOUL.md. With `names`, the names of the old
    layout change too."""
    out = renamed(text) if names else text
    out = pathed(out, own_url())
    out = BARE.sub(NEW, out) if conf else out
    out = PROSE.sub(lambda line: line.group(0).replace("SOUL.md",
                                                       "AGENT.md"), out) \
        if conf else out
    return out


def targets():
    """The files to rewrite, after the move: the fixed ones, then every
    markdown file under the prose entries of notes.conf."""
    out = [ROOT / one for one in FIXED]
    prose = okfconf.many(okfconf.read(ROOT), "prose", (NEW, "CLAUDE.md"))
    for one in (ROOT / (NEW if p == OLD else p) for p in prose):
        out += sorted(one.rglob("*.md")) if one.is_dir() else [one]
    seen = dict.fromkeys(p for p in out if p.is_file()
                         and p.name not in KEPT)
    return list(seen)


def rename(old, new):
    """Move a directory or a file, with git when git tracks it."""
    run = subprocess.run(["git", "ls-files", old], cwd=ROOT,
                         capture_output=True, encoding="utf-8")
    if run.returncode == 0 and run.stdout.strip():
        subprocess.run(["git", "mv", old, new], cwd=ROOT, check=True)
    else:
        (ROOT / old).rename(ROOT / new)
    print(f"  {old} -> {new}")


def left():
    """The tracked files that still hold an `okf/` path. A kept name is
    left out at any depth, and so is each path of `vendored`."""
    vendored = okfconf.many(okfconf.read(ROOT), "vendored")
    run = subprocess.run(["git", "grep", "-lE", r"(^|[^[:alnum:]_-])okf/",
                          "--", ".",
                          *(f":(exclude,glob)**/{one}" for one in sorted(KEPT)),
                          *(f":(exclude){one}" for one in vendored),
                          ":!.soul", ":!.githooks", ":!.claude/skills"],
                         cwd=ROOT, capture_output=True, encoding="utf-8")
    own = own_url()
    texts = {one: (ROOT / one).read_text("utf-8", "replace")
             for one in run.stdout.split()}
    return [one for one, text in texts.items() if pathed(text, own) != text]


CLOSED = "## Closed"
ROW = re.compile(r"^\|\s*\d+\s*\|.*\|\s*$")
CLOSED_HEAD = "\n".join([
    '---',
    'type: Reference',
    'title: The closed tasks, one line each, the record that no trigger reads',
    'description: Each closed task of the task list with its number, subject and',
    '  date. A session searches this file and does not read it on the trigger.',
    'generated: { by: claude/opus-5.5, at: 2026-12-25T00:00:00Z }',
    '---',
    '',
    'A task that closes moves here from `notes/tasks.md`, as one row, in the',
    'commit that closes it. Search this file with `grep -n`. Numbering goes',
    'on from the highest number in either file.',
    '',
    '## Closed',
    '',
    '| # | subject | closed |',
    '|---|---|---|',
    '',
])


def closed_moved():
    """Move the rows of closed tasks out of the task list. The lines for
    the report."""
    tasks = ROOT / NEW / "tasks.md"
    target = ROOT / NEW / "tasks-closed.md"
    text = tasks.read_text("utf-8") if tasks.is_file() else ""
    head, mark, tail = text.partition(CLOSED)
    lines = tail.split("\n")
    rows = [line for line in lines if ROW.match(line)]
    kept = [line for line in lines if not line.startswith("|")]
    if rows:
        held = target.read_text("utf-8") if target.is_file() \
            else CLOSED_HEAD
        target.write_bytes((held.rstrip("\n") + "\n"
                            + "\n".join(rows) + "\n").encode("utf-8"))
        note = ("\nA closed task is one row of `notes/tasks-closed.md`. That "
                "file is the\nrecord of closed work, and the trigger does "
                "not read it.\n")
        tasks.write_bytes((head + mark + note
                           + "\n".join(kept).strip("\n") + "\n")
                          .encode("utf-8"))
    return [f"  {len(rows)} closed task(s) moved to {NEW}/tasks-closed.md"] \
        if rows else []


def main():
    status = 0
    old, new = (ROOT / OLD).is_dir(), (ROOT / NEW).exists()
    if (ROOT / "template" / "AGENT.md").is_file():
        print("okf_to_notes: the origin; only the closed tasks move")
    elif old and new:
        print(f"okf_to_notes: {OLD}/ and {NEW}/ both exist in {ROOT}; "
              "merge them by hand")
        status = 1
    else:
        names = (ROOT / OLD_CONF).is_file() and not (ROOT / CONF).exists()
        if old:
            rename(OLD, NEW)
        if names:
            rename(OLD_CONF, CONF)
        for path in targets():
            text = path.read_text("utf-8")
            fresh = moved(text, path.name == CONF, names)
            rel = path.relative_to(ROOT).as_posix()
            if fresh != text:
                path.write_bytes(fresh.encode("utf-8"))
                print(f"  {rel}")
            body = BLOCK.sub(lambda found: "\n" * found.group(0).count("\n"),
                             fresh)
            for number, line in enumerate(body.splitlines(), 1):
                if names and SECTION.search(line):
                    print(f"  names a section of the old rules file, fix "
                          f"by hand: {rel}:{number}")
        for one in left():
            print(f"  still names {OLD}/, fix by hand: {one}")
    for line in closed_moved():
        print(line)
        print("okf_to_notes: done; run .soul/okf_lint.py --root .")
    return status


if __name__ == "__main__":
    sys.exit(main())
