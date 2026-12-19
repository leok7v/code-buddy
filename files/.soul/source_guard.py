"""Refuse a shell command that reads or changes a covered source.

`wait_guard.py` calls `faults()` from the PreToolUse hook of the
harness, so one hook serves both guards. By hand,
`wait_guard.py <command text>` checks one command with both. A source
is a file under `covered` with a suffix of `source_suffix` in
notes.conf.

A source read through the shell arrives with no notes, and in most
cases as a part of the file. So `cat`, `head`, `tail`, `sed`, `awk`
and their kind are refused on a source. The agent reads the file whole
with the `Read` tool, and the notes of the file come with it.

A source changed through the shell skips the notes too. So `sed -i`,
`perl -i`, `tee` and a redirect into a source are refused. The agent
changes the file with the `Edit` tool. `grep` and `wc` stay free: a
search locates a symbol and reads nothing.

The check reads the words of each simple command. A program that opens
a source by itself, such as a Python script, is not seen.
"""

from __future__ import annotations

import functools
import os
import pathlib
import re
import shlex

import okfconf

READERS = {"cat", "head", "tail", "sed", "awk", "less", "more", "nl",
           "bat", "tac"}
WRITERS = {"tee"}
IN_PLACE = {"sed", "perl", "ruby"}
SKIPPED = {"sudo", "command", "exec", "time", "nice", "env"}
SPLIT = re.compile(r"\|\||&&|[;|\n&]|\$\(|`|\)")
REDIRECT = re.compile(r"(?<![0-9&<])>{1,2}\s*([^\s;&|<>()]+)")
READ = ("source-guard: `{tool}` reads {path}, a source, through the "
        "shell. Use `python3 .soul/reach.py --root . read <function>`, "
        "or the Read tool for a file of up to 500 lines. Its notes come "
        "with it, and a part of a file never justifies an edit. `grep "
        "-n` may locate a symbol. Read context-skill.")
WRITE = ("source-guard: this command changes {path}, a source, through "
         "the shell. Read the function with its reach, then change "
         "it with the Edit tool, so that its notes and its partners come "
         "with the change. Read context-skill.")


def root():
    """The project root: CLAUDE_PROJECT_DIR, else the cwd."""
    return pathlib.Path(os.environ.get("CLAUDE_PROJECT_DIR") or ".").resolve()


@functools.lru_cache(maxsize=None)
def conf_of(top):
    """The notes.conf of one checkout."""
    return okfconf.read(top)


def source(token, base):
    """The path of a token relative to its checkout when the token names
    a covered source that exists, else ''. The checkout is the one that
    holds the file, so a source in a git worktree counts too."""
    path = (pathlib.Path(base) / token).resolve()
    top = okfconf.toplevel(path.parent) or root()
    conf = conf_of(top)
    rel = path.relative_to(top).as_posix() if path.is_relative_to(top) \
        else ""
    suffixes = tuple(okfconf.many(conf, "source_suffix"))
    inside = any(a == "." or rel == a or rel.startswith(a.rstrip("/") + "/")
                 for a in okfconf.many(conf, "covered"))
    held = bool(token) and inside and bool(suffixes) \
        and rel.endswith(suffixes) and not rel.startswith(("tmp/", "."))
    return rel if held and path.is_file() else ""


def words(part):
    """The words of one simple command, with no leading assignment and
    no wrapper such as `sudo`. A part that does not parse is empty."""
    try:
        found = shlex.split(part, comments=False, posix=True)
    except ValueError:
        found = []
    while found and (found[0] in SKIPPED or "=" in found[0]):
        found = found[1:]
    return found


def in_place(found):
    """Whether the words are an editor that changes its file in place:
    `sed -i`, or `perl` and `ruby` with an `i` among their short flags."""
    tool = pathlib.PurePath(found[0]).name if found else ""
    flags = [w for w in found[1:] if w.startswith("-")
             and not w.startswith("--")]
    return tool in IN_PLACE and any(
        w.startswith("-i") if tool == "sed" else "i" in w for w in flags)


def redirected(text, base):
    """{source: reason} for each redirect of a command into a source."""
    rels = (source(target.strip("'\""), base)
            for target in REDIRECT.findall(text))
    return {rel: WRITE.format(path=rel) for rel in rels if rel}


def reason(found, rel):
    """Why one simple command may not name a source, or ''."""
    tool = pathlib.PurePath(found[0]).name
    return WRITE.format(path=rel) if tool in WRITERS or in_place(found) \
        else READ.format(tool=tool, path=rel) if tool in READERS else ""


def moved(found, base):
    """The directory after one simple command: a `cd` changes it."""
    return str(pathlib.Path(base) / found[1]) \
        if len(found) > 1 and found[0] == "cd" else base


def faults(text, base="."):
    """The reasons to refuse a command, as lines, each source once."""
    out = redirected(text, base)
    for found in filter(None, (words(part) for part in SPLIT.split(text))):
        base = moved(found, base)
        rels = [source(w, base) for w in found[1:]
                if not w.startswith("-")]
        for rel in (r for r in rels if r and reason(found, r)):
            out.setdefault(rel, reason(found, rel))
    return list(out.values())
