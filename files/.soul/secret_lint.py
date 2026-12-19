#!/usr/bin/env python3
"""Fail when a file holds a secret: a token, a key or a password.

    secret_lint.py [--root <project>] [--staged] [<file>...]

A secret is found by its shape. The first shapes are the tokens of
GitHub, Hugging Face, Slack, Google and AWS, and a word that starts with
`sk-`. A private key block and a bearer token are shapes too. The last
shape is a quoted value of 12 characters or more, assigned to a name
such as password, secret, token or api key. The shape of a token is the
test, never the name of a variable alone.

`--staged` checks the lines that the staged diff adds, so an old line
does not block a new commit. With files named, every line of each file
is checked. A fault names the file, the line and the kind, and shows
the first 4 characters of the match and no more.

`secret_exempt` in notes.conf is a regex over `path:`. The key is for a
file that must carry such a shape, a test fixture for example.

`masked()` is the same patterns as a filter. transcript_save.py passes
every text of a saved transcript through it. Exit 1 on any fault.
"""

from __future__ import annotations

import pathlib
import re
import subprocess
import sys

import okfconf

ROOT = okfconf.root(sys.argv)
CONF = okfconf.read(ROOT)
EXEMPT = re.compile(okfconf.one(CONF, "secret_exempt", r"(?!)"))
NAMED = r"(?:pass(?:word|wd)?|secret|token|api[_-]?key|auth)"
KINDS = [
    ("github token", r"gh[pousr]_[A-Za-z0-9]{36,}"),
    ("github token", r"github_pat_[A-Za-z0-9_]{40,}"),
    ("hugging face token", r"hf_[A-Za-z0-9]{30,}"),
    ("api key", r"(?:(?<![A-Za-z0-9])|(?<=\\[nrt])|(?<=%[0-9A-Fa-f]{2}))"
                r"sk-[A-Za-z0-9_-]{20,}"),
    ("aws key", r"AKIA[0-9A-Z]{16}"),
    ("google key", r"AIza[0-9A-Za-z_-]{35}"),
    ("slack token", r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    ("private key", r"-----BEGIN [A-Z ]{0,20}PRIVATE KEY-----"),
    ("bearer token", r"Bearer [A-Za-z0-9._~+/-]{24,}=*"),
    ("assigned secret",
     NAMED + r"""["']?\s*[:=]\s*["'][^"'\s<>{}$]{12,}["']"""),
]
PATTERNS = [(kind, re.compile(shape, re.I if kind == "assigned secret"
                              else 0)) for kind, shape in KINDS]


def found(text):
    """[(kind, match)] for every secret shape in a text."""
    return [(kind, one.group(0)) for kind, pattern in PATTERNS
            for one in pattern.finditer(text)]


def masked(text):
    """The text with every secret shape replaced by its kind."""
    out = text
    for kind, pattern in PATTERNS:
        out = pattern.sub(f"<secret: {kind}>", out)
    return out


def added():
    """[(path, lineno, line)] for every line the staged diff adds."""
    run = subprocess.run(["git", "diff", "--staged", "-U0", "--no-color",
                          "--diff-filter=ACMR"], cwd=ROOT,
                         capture_output=True, encoding="utf-8",
                         errors="replace")
    out = []
    path, number = "", 0
    for line in run.stdout.splitlines():
        hunk = re.match(r"^@@ -\S+ \+(\d+)", line)
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else ""
        elif hunk:
            number = int(hunk.group(1))
        elif line.startswith("+") and path:
            out.append((path, number, line[1:]))
            number += 1
    return out


def whole(names):
    """[(path, lineno, line)] for every line of the named files."""
    out = []
    for name in names:
        path = pathlib.Path(name)
        rel = path.resolve().relative_to(ROOT).as_posix() \
            if path.resolve().is_relative_to(ROOT) else name
        text = path.read_text("utf-8", "replace") if path.is_file() else ""
        out += [(rel, number, line)
                for number, line in enumerate(text.splitlines(), 1)]
    return out


def main(argv):
    names = [a for a in argv[1:] if not a.startswith("--")
             and argv[argv.index(a) - 1] != "--root"]
    lines = whole(names) if names else added()
    total = 0
    for path, number, line in lines:
        hits = [] if EXEMPT.search(f"{path}:") else found(line)
        for kind, match in hits:
            total += 1
            print(f"  {path}:{number}: {kind}, starts `{match[:4]}`; "
                  "remove it, and revoke it if it was ever committed")
    print(f"secret: {total} fault(s) over {len(lines)} line(s)")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
