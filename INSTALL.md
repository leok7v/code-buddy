# INSTALL.md

<!-- generated 2026-12-18, origin commit 717f456 -->

You are an agent with a file tool and a shell, in the repo that will
carry the discipline of `AGENT.md`. This file installs it, through you.

The install reads the `CLAUDE.md` of the repo, or creates one, and
adds a few lines that point at `AGENT.md`. Nothing else of Human's
text changes.

Two files do the install. This file is the procedure and one block,
the block writer. `STANDALONE-INSTALL.md` is this file with every other
file behind it as a block.

Read this file whole, once. Do not read
`STANDALONE-INSTALL.md` whole past its heading "Files". The file is
thousands of lines, and the block writer reads the rest. Nothing there
is hidden from you. Before you run the block writer, you can read the
blocks that run by themselves: `.claude/settings.json`, the two hooks
of `.githooks/` and `.soul/launch.sh`.

Step 4 of the procedure downloads `STANDALONE-INSTALL.md` from the
newest release when the file is not beside this one. A clone of the
public repo makes the same file with `bin/buddy pack`. With
a clone, or with `brew install leok7v/tap/code-buddy`, the command
`buddy install` does steps 2 to 7 of the procedure for you. The
steps below are for a machine with neither.

A block is the text between two lines of four backticks. The line
before each block names the path of the file and its kind. A
`verbatim` block is written byte for byte, and its line names the line
count and the SHA-256. A `seed-once` block is written only when its
path does not exist.

The procedure is the same on macOS, Linux and Windows. The one
difference is the name of Python 3 on the machine: `python3`, `python`
or `py -3`.

This file is generated at a private origin and published at
`github.com/leok7v/code-buddy`. MIT licence. After the install, nothing
in the repo names this file, and no session reads it again until a
refresh.

## Procedure

You are the installer. Do the steps in order, in the root of the
repo. You write the first block by hand with your file tool. The
first block is the block writer, `.soul/soul_blocks.py`. The block
writer then writes every block of `STANDALONE-INSTALL.md` for you.

1. Check the base. Run `git status --short`. If the output lists a
   modified or a staged file, stop and tell Human: the install is
   reversible only over a committed tree. An untracked file the install
   does not write is permitted. Name it in the report.

   A directory with no `.git` is a valid base. Say so in the report.

WARNING: a file written from memory is not the gate. A changed byte
in a gate is a gate that does not hold. Copy from the block.

2. Write the first block, `.soul/soul_blocks.py`, to its path, byte
   for byte. The file is the lines between the two fence lines, with
   LF line endings and one newline after the last line. Do not change
   a byte and do not add a header.

3. Check that file against its marker: the line count, then the
   SHA-256. Compute the hash with this command, with your name for
   Python 3:

       python3 -c "import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" .soul/soul_blocks.py

   On Windows the name is `py -3` when `python3` opens the Store and
   runs nothing.

   Rewrite the file until it matches. A gate written from memory is
   not the gate, and this file writes every gate.

4. Get `STANDALONE-INSTALL.md` when it is not beside this file.
   Download it into `./tmp`, under the same name, from the newest
   release:

       https://github.com/leok7v/code-buddy/releases/latest/download/STANDALONE-INSTALL.md

   Use `curl -L -o <file> <URL>`. In PowerShell on Windows use
   `Invoke-WebRequest -Uri <URL> -OutFile <file>`. With no network,
   stop and ask Human for the file.

   Then run the block writer over it, from the root of the repo:

       python3 .soul/soul_blocks.py <path of STANDALONE-INSTALL.md> .

   The script writes every `verbatim` block and checks it against its
   marker. The script writes a `seed-once` block only when its path
   does not exist, with `<project>` replaced by the name of the repo's
   directory. One line per block says written, kept, seeded or HASH
   MISS. A HASH MISS is a defect of that file, not of you. Stop and
   report it. Name every kept file in the report.

5. Point `CLAUDE.md` at `AGENT.md`. When step 4 seeded the file, the
   pointer is in it. When `CLAUDE.md` existed before step 4, read it
   whole. Insert the soul block at the top of the file, under its
   title.

   The soul block is the lines between `<!-- soul -->` and
   `<!-- /soul -->` of the `CLAUDE.md` block. The block holds a heading,
   the line `@AGENT.md` and one paragraph that sends the session there. The
   harness replaces that line with the file, in each session and in
   each subagent. When the file has
   these markers, replace the lines between them. Change no other line.
   Human's text stays.

6. Add the lines `tmp/`, `__pycache__/` and `.transcripts/` to
   `.gitignore` when they are absent. No repo tracks its saved
   transcripts.

   Add the lines `.githooks/* text eol=lf` and `.soul/* text eol=lf` to
   `.gitattributes` when they are absent. Git for Windows writes a
   checkout with line ends of two bytes, and a hook with such line ends
   does not run.

7. Run `git config core.hooksPath .githooks`. Skip this step when
   there is no `.git`, and say so in the report. Tell Human that the
   command is owed after `git init`. Until then no gate reads a
   commit.

8. Fill in `notes.conf`. Take `code_url` from `git remote -v`. Take
   `covered`, `source_suffix`, `comment_dirs`, `comment_suffix` and
   `comment_prefix` from the source directories and the languages you
   find in the repo. Leave `docstrings` empty. Human turns it on for a
   Python tree when the docstrings are ready for the prose gate.

9. Check `lizard`: run `lizard --version`, then
   `python3 -m lizard --version`. When both fail, ask Human one time
   for a yes to install it. With a yes, run `pipx install lizard`, or
   `python3 -m pip install --user lizard` where `pipx` is absent. With
   a no, set `lizard off` in `notes.conf`.

10. Run every gate with `--root .` and get exit 0: `okf_lint.py`,
   `comment_lint.py`, `dup_lint.py`, `ste_lint.py`, `term_lint.py`,
   each as
   `python3 .soul/<gate> --root .`. A fault is yours to clear. The
   remedy is in the fault line. A source with no `File` entry gets
   one: a `File` concept in `notes/files/`, one paragraph, bound to the
   source by its URL in `sources:`.

11. Break one gate on purpose. Add a comment line to a covered source
    and stage the file. Run `.githooks/pre-commit` and see the
    refusal. Then run `git restore --staged --worktree <file>`.

12. Break the message gate on purpose. Write a commit message with a
    semicolon to a file under `tmp/`. Run `.githooks/commit-msg` with
    the path of that file, and see the refusal.

13. Report to Human: the files written, the files kept and the values
    you chose in `notes.conf`. Report the refusals of steps 11 and 12.
    Do not commit. Human looks first, then commits.

14. Tell Human to start a new session for the next task. The session
    that did the install did no trigger, so no rule of `AGENT.md` is
    in its context. If Human gives a task in this session, do the
    trigger of `AGENT.md` first, whole.

A refresh is the same procedure over a newer `INSTALL.md` and its
`STANDALONE-INSTALL.md`. Steps
2 to 5 write again, and step 4 keeps every stub that exists. The rest
holds. A `.git/hooks/pre-commit` an older install wrote is removed,
because `core.hooksPath` makes git ignore it.

WARNING: a refresh over a repo that has `okf/`, or a `SOUL.md` with a
generated line, keeps the old layout beside the new one. Follow
"Upgrade an older install" below before step 4.

A refresh keeps a `.claude/settings.json` that exists. Compare the file
with its block under "Files". Add each hook entry that the file lacks.

A local install is the same procedure with three substitutions, when
Human asks for one. A fork that mirrors an upstream is the case. Step
5 writes the soul block into `CLAUDE.local.md`, which the harness reads
beside `CLAUDE.md`. Step 6 writes every installed path, `tmp/`, `.transcripts/`
and `__pycache__/` into `.git/info/exclude` instead of `.gitignore`,
whatever the name of the repo. The
hook then appends `notes/log.md` and does not stage it, because git
ignores the path. A refresh of a local install keeps the substitutions.

## Upgrade an older install

An install from before 2026-12-10 differs in four ways. Its bundle is
in `okf/`, and the bundle now lives in `notes/`. Its config file is
named for the format, and the file is now `notes.conf`. Its `SOUL.md` is the
generated rules file, and that file is now `AGENT.md`. Its `CLAUDE.md`
carries the rules between the soul markers, and that block is now a
pointer to `AGENT.md`. Do the upgrade inside a refresh, in this order.

1. Do steps 1 to 3 of the procedure above.

WARNING: the block writer seeds `notes/index.md`, `notes.conf` and
`SOUL.md` when the path is absent, and keeps a file that exists. On
the old layout the writer makes a second, empty bundle and an empty
config. The writer also keeps the old rules file as the persona.

2. Move the bundle and its config before step 4. Run
   `git mv okf notes`, then `git mv` of the old config file to
   `notes.conf`. In a local install, where git ignores both, use `mv`.

3. Look at the third line of `SOUL.md`. When the line starts with
   `<!-- generated`, the file is the old rules file. Delete it before
   step 4. A `SOUL.md` without that line is a persona. Keep it.

4. Do steps 4 and 5 of the procedure above. Step 4 writes `AGENT.md`
   and seeds the persona `SOUL.md`. Step 5 replaces the old block of
   `CLAUDE.md` with the pointer.

5. Run `python3 .soul/okf_to_notes.py --root .`. The script rewrites
   every `okf/` path in `notes.conf`, `CLAUDE.md`, `CLAUDE.local.md`,
   `.gitignore`, `.git/info/exclude` and the concepts. One line names
   each changed file. Run by hand after step 2, the script finds the
   config already moved and changes no name. So do the name changes
   of step 8 for every `SOUL.md` that means the rules file.

6. Fix by hand each file the script names as "still names okf/". Such
   a file is a CI job, a script or a document outside the bundle.

7. Check the `prose` key of `notes.conf`. The script made it name
   `AGENT.md` where it named `SOUL.md`. The persona is not held to the
   prose gate.

8. Fix each line the script names as "names a section of the old
   rules file". The script changed `SOUL.md` to `AGENT.md` there, but
   the numbered sections are gone. Name the skill that holds the rule
   instead, from `.soul/skills.md`.

9. Add the hook entries that `.claude/settings.json` lacks, when the
   file was kept: `PreToolUse`, `PostToolUse`, `PreCompact` and
   `SessionEnd`. Copy
   them from the block of that file under "Files". `buddy refresh` adds
   them itself.

10. Do steps 6 to 12 of the procedure above. Every gate exits 0 over
    `notes/`.

11. Name the upgrade in the report. Human commits the refresh and the
    upgrade as one commit.

`notes/log.md` keeps its old lines, and the hook appends to it under
the new path. A second run of the script changes nothing. No rule is
lost: every rule of the old `SOUL.md` and of the old block is in
`AGENT.md` or in a skill.

## Files

The first block. `STANDALONE-INSTALL.md` holds every block.

<!-- file: .soul/soul_blocks.py | verbatim | 84 lines | sha256 9695902a89c119e9cd6c221098439d74c542a47b3675e1a1e6767567f788c3c9 -->
````
#!/usr/bin/env python3
"""Write every file block of INSTALL.md into a repo, byte for byte.

    soul_blocks.py <INSTALL.md> <repo root> [--skip <path> ...]

This file is the first block of the installer. The agent writes it by
hand, checks its line count and SHA-256, then runs it for the rest.

A verbatim block is written and checked against its marker. A seed-once
block is written only when its path is absent, with `<project>`
replaced by the name of the root. A file under `.githooks/` is made
executable. One line per block: written, kept, seeded, skipped, or
HASH MISS. Exit 1 on any miss.
"""

import hashlib
import pathlib
import re
import stat
import sys

HEAD = re.compile(r"^<!-- file: (\S+) \| (verbatim|seed-once)"
                  r"(?: \| (\d+) lines \| sha256 ([0-9a-f]{64}))? -->$")
FENCE = "````"


def blocks(text):
    """(path, kind, count, sha, body) per block, in file order."""
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        head = HEAD.match(lines[i])
        if head and i + 1 < len(lines) and lines[i + 1] == FENCE:
            j = i + 2
            while lines[j] != FENCE:
                j += 1
            body = "\n".join(lines[i + 2:j]) + "\n" if j > i + 2 else ""
            yield head.group(1), head.group(2), head.group(3), \
                head.group(4), body
            i = j + 1
        else:
            i += 1


def write(target, body):
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(body.encode())
    if ".githooks" in target.parts:
        target.chmod(target.stat().st_mode | stat.S_IXUSR)


def verbatim(target, body, count, sha):
    """Write the file and tell whether it matches its marker."""
    write(target, body)
    got = target.read_bytes()
    return got.count(b"\n") == count \
        and hashlib.sha256(got).hexdigest() == sha


def main(argv):
    text = pathlib.Path(argv[1]).read_bytes().decode().replace("\r\n", "\n")
    root = pathlib.Path(argv[2]).resolve()
    skip = set(argv[argv.index("--skip") + 1:]) if "--skip" in argv \
        else set()
    bad = 0
    for path, kind, count, sha, body in blocks(text):
        target = root / path
        if path in skip:
            line = f"skipped    {path}"
        elif kind == "verbatim":
            ok = verbatim(target, body, int(count), sha)
            bad += 0 if ok else 1
            line = f"{'written' if ok else 'HASH MISS'}    {path}"
        elif target.exists():
            line = f"kept       {path}"
        else:
            write(target, body.replace("<project>", root.name))
            line = f"seeded     {path}"
        print(line)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
````
