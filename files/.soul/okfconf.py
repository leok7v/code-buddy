"""The one reader of notes.conf, shared by every script beside it."""

from __future__ import annotations

import importlib.util
import json
import pathlib
import re
import shutil
import subprocess
import sys

HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


def root(argv):
    """The project root: `--root <path>` in argv, else the cwd. Scripts
    run from the checkout of the origin against any project."""
    out = pathlib.Path.cwd()
    if "--root" in argv:
        out = pathlib.Path(argv[argv.index("--root") + 1])
    return out.resolve()


def read(root):
    """{key: [values]} from <root>/notes.conf. A missing file is empty.
    A comment is a whole line, so a value may contain `#`."""
    out = {}
    path = pathlib.Path(root) / "notes.conf"
    lines = path.read_text("utf-8").splitlines() if path.exists() else []
    for line in lines:
        text = line.strip()
        if text and not text.startswith("#"):
            key, _, value = text.partition(" ")
            out[key.strip()] = value.split()
    return out


def walk(path):
    """Every path under a covered entry, sorted. An entry that is a file
    is itself, for a project whose sources sit in its root."""
    path = pathlib.Path(path)
    return sorted(path.rglob("*")) if path.is_dir() \
        else [path] if path.exists() else []


def committed(root):
    """Whether the repo at the root has a commit to compare a diff
    against."""
    run = subprocess.run(["git", "rev-parse", "-q", "--verify", "HEAD"],
                         capture_output=True, cwd=root)
    return run.returncode == 0


def tracked(root, new=False):
    """The paths git tracks at the root, the index included, or None
    outside git. Scratch, a build and an ignored file are not in it.
    With `new`, a file that git does not track and does not ignore
    counts too."""
    extra = ["-co", "--exclude-standard"] if new else []
    run = subprocess.run(["git", "ls-files", "-z"] + extra,
                         capture_output=True, cwd=root)
    return set(run.stdout.decode(errors="replace").split("\0")) - {""} \
        if run.returncode == 0 else None


def added(root, staged):
    """{path: {lineno}} for each line the diff at the root adds."""
    cmd = ["git", "diff", "--unified=0"] + (["--staged"] if staged else [])
    text = subprocess.run(cmd, capture_output=True, encoding="utf-8",
                          errors="replace", cwd=root).stdout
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


def lizard():
    """The command that runs lizard here, as a list, or an empty list.
    An install with pip can leave the program outside the PATH, and the
    module still runs."""
    tool = shutil.which("lizard")
    module = [sys.executable, "-m", "lizard"] \
        if importlib.util.find_spec("lizard") else []
    return [tool] if tool else module


def payload():
    """The payload the harness gives a hook on stdin, as a dict. An
    empty or a broken payload is an empty dict, and so is a terminal."""
    try:
        out = {} if sys.stdin.isatty() else json.load(sys.stdin)
    except ValueError:
        out = {}
    return out if isinstance(out, dict) else {}


def toplevel(path):
    """The root of the checkout that holds a path: the nearest directory
    at or above it with a `.git` entry, or None. A git worktree has its
    own root, with its own sources and its own notes."""
    start = pathlib.Path(path).resolve()
    found = [one for one in [start] + list(start.parents)
             if (one / ".git").exists()]
    return found[0] if found else None


def one(conf, key, default=""):
    values = conf.get(key) or []
    return values[0] if values else default


def many(conf, key, default=()):
    return list(conf.get(key) or default)
