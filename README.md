# code-buddy

A working discipline for a coding agent, installed into a repo.

`files/AGENT.md` is the discipline that applies in every session. The
file holds the order of the reads at session start, one line per rule,
and how to work with Human. An agent reads it whole at every session
start.

Each rule in full is in a skill, one per subject, under
`files/.claude/skills/`. A skill is a `SKILL.md` in the form Claude
Code loads by itself: the harness lists every skill and offers one
when the work matches. The catalog is `files/.soul/skills.md`. A
subject is the code of one language, the shell, a build, CI, debug,
notes or the context.

`seed/SOUL.md` is the persona of the agent, about 25 lines. The install
writes it once, and the agent edits its own copy.

## What is in this repo

    INSTALL.md   the procedure an agent follows by hand, and one block
    bin/buddy    the installer command: install, refresh, check, pack
    files/       every file a repo gets byte for byte, at its path
    seed/        every file a repo gets once, then owns
    MANIFEST     the files in the order of the install, with a hash each
    VERSION      the origin commit this tree came from

Everything under `files/` and `seed/` is generated at a private origin,
from an Open Knowledge Format 0.2 bundle. Do not edit those files here.
Open an issue on this repo with the edit you want. The edit goes into
the origin and comes back with the next generation.

## Requirements

Git, and Python 3.9 or later. Nothing else. On Windows the name of
Python 3 differs, `python` or `py -3`, and the hook runs under the
`sh` that comes with git.

## Install only over a safe base

Install into a new repo, or into one whose tree is clean, committed
and pushed. The installer edits `CLAUDE.md` and `.gitignore` in place
and adds files, so a clean base makes every file change reversible:

    git reset --hard && git clean -fd

The one change outside the tree is the hook path in the repo's git
config, undone with:

    git config --unset core.hooksPath

The two commands above, in that order, are the whole uninstall.

A fork that mirrors an upstream can take a local install: say so to
the agent. The soul block then goes into `CLAUDE.local.md`, every
installed path goes into `.git/info/exclude`, and nothing of the
discipline reaches a branch or a pull request.

## How to install

Three ways, and all three write the same bytes. On Windows, take the
third.

With Homebrew, on a Mac:

    brew install leok7v/tap/code-buddy
    cd <your repo> && buddy install

With a clone, on any machine with Python 3:

    git clone https://github.com/leok7v/code-buddy ~/github.com/leok7v/code-buddy
    cd <your repo> && python3 ~/github.com/leok7v/code-buddy/bin/buddy install

With no Homebrew and no clone, through Claude. See the next section.

After any of the three, the agent fills in `notes.conf` from what it
finds in the repo. The agent runs every gate, breaks one on purpose to
see it refuse, and reports. The agent does not commit. You look first.

`buddy refresh` in a repo brings it to the tree of the installed
version. `buddy check <directory>` names every repo under a directory
whose copy differs.

Then commit the install before anything else. The installed files are
untracked until you do, and a stash, a branch switch or a cancelled
`/teleport` in Claude Code removes untracked files. One session lost
an hour that way.

## On Windows, or anywhere without Homebrew

Windows has no Homebrew. You need no installer there: Claude is the
installer. You need Git for Windows and Python 3.9 or later, and
nothing else.

1. Save one file, `INSTALL.md`, from this repo:

       https://raw.githubusercontent.com/leok7v/code-buddy/main/INSTALL.md

2. Open Claude Code in the root of your repo.

3. Give Claude the file and say: read `INSTALL.md` whole and follow it.

Claude does the rest. Claude writes one small script by hand from the
file and checks the hash of what it wrote. Claude downloads the second
file, `STANDALONE-INSTALL.md`, from the newest release of this repo.
The script then writes every other file out of that second file, with
a hash check each.

Then Claude fills in `notes.conf`, runs every gate and reports. Claude
does not commit. You look first.

On Windows the name of Python 3 is `python` or `py -3`, and
`INSTALL.md` tells Claude so. Every hook runs through
`.soul/launch.sh`, under the `sh` that comes with Git for Windows. The
launcher takes the first of `python3`, `python` and `py -3` that runs,
so the Store entries of Windows for `python3` and `python` do no harm.
The scripts read and write UTF-8 on every machine.

An install into a directory with no `.git` cannot turn on the git
hooks. After `git init`, run `git config core.hooksPath .githooks`.
The next session says so when the command is owed.

A machine with no network at all needs both files. Download
`STANDALONE-INSTALL.md` on another machine, from the address below,
and put it beside `INSTALL.md`:

    https://github.com/leok7v/code-buddy/releases/latest/download/STANDALONE-INSTALL.md

The clone path works on Windows too, with the same result:

    git clone https://github.com/leok7v/code-buddy
    cd <your repo>
    py -3 <path of the clone>\bin\buddy install

## What to expect after the install

- `AGENT.md` at the root, about 250 lines: the rules of every session,
  one line each. The agent reads it on every trigger, then the catalog
  `.soul/skills.md`, about 130 lines.
- `SOUL.md` at the root, about 25 lines: the persona of the agent. The
  file is seeded once. The agent edits it over time and tells you when
  it does.
- `.soul/` with the block writer, the gates and the two context tools,
  Python 3 only.
- `.claude/skills/` with one skill per subject: the code of each
  language, the shell, the build, CI, debug, notes, the context. A
  skill holds its rules in full. The agent reads one whole when the
  work enters its subject.
- `.githooks/` with the `pre-commit` and `commit-msg` hooks, and
  `core.hooksPath` set to it.
- `CLAUDE.md` with one short block between `<!-- soul -->` markers
  that imports `AGENT.md`. A new repo gets a stub, an existing file
  keeps every line of its text.
- `REVIEW.md`, the checks that the code review skill of Claude Code
  makes beside its own. The file is yours to edit.
- `notes/` with `index.md`, `tasks.md`, `log.md`, an empty project
  lexicon, the type table and the read-by-tier procedure. The bundle
  grows from there, in the same commit as the code it describes.
- `notes.conf`, the values the gates read, and `tmp/` in `.gitignore`.
- A status line, `.soul/statusline.py`: the model, the directory, the
  branch, the context and the rate limits. Its second line holds the
  statistics of the talk. They are the rates at which you read and write,
  the rate of the agent, and the count of the turns. The log is
  `tmp/talkstats.tsv` and stays on your disk. Empty the file
  `tmp/talkstats.start` to turn the second line off. A `statusLine` of
  your own in `.claude/settings.local.json` wins over this one.
- `.transcripts/`, once a session is long. Near the end of its context
  the agent saves what was said: a slim transcript, a summary, the
  episodes and the concepts they touched. A later session searches
  them. The directory stays on your disk: it is in `.gitignore`, and
  the hook refuses to commit it.
- `.claude/settings.json` with seven hooks. The `SessionStart` hook
  prints the open tasks. The `UserPromptSubmit` hook prints the length
  of a reply. One `PreToolUse` hook refuses a shell command
  that waits with a `sleep` loop or a `pgrep -f`, or that reads or
  changes a source. A second one prints the notes of a source before
  the agent reads it. It refuses the first read of a source until the
  agent read its note, and an edit until it read `AGENT.md`, also after
  a compaction.

  The `PostToolUse` hook prints the partners of a source after an
  edit. The `PreCompact` and `SessionEnd` hooks save the transcript. A
  repo that ignores `.claude/` loses all six.

  A hook in `~/.claude/settings.json` does the first job for such a
  repo. The hook runs `.soul/session_start.py` when the project has
  one and its own settings do not:

      sh -c 'd="${CLAUDE_PROJECT_DIR:-.}"; f="$d/.soul/session_start.py"; if [ -f "$f" ] && ! grep -qs session_start.py "$d/.claude/settings.json"; then exec python3 "$f"; fi; exit 0'

Then every commit runs the gates, and a commit is refused on:

- an added comment line in a covered source
- added source lines that repeat a run of lines in another place
- a prose fault
- a term the lexicon rejects
- a bundle that is not well formed
- a token, a key or a password in a staged line
- a prose fault in the commit message, its subject exempt from the
  word limit
- a `Co-Authored-By` or a `Claude-Session` line in the commit message.

Rationale and measurements go into `notes/`, not into comments.

## An install from before 2026-12-10

An older install keeps its bundle in `okf/` and its rules in a
generated `SOUL.md`. Run `buddy refresh` in the repo. Or give the agent
the new `INSTALL.md` and say: refresh, and follow the section "Upgrade
an older install".
The config file becomes `notes.conf`. The format is still OKF.

## How to experiment

Clone a throwaway repo and install. Start a session and give one small
task. Then break a gate on purpose: add a comment line to a covered
file, stage it, and watch the hook refuse the commit. Run each gate by
hand, `python3 .soul/<gate> --root .`, and the prose gate with
`--report` for the counts without a failure. Fill in `notes.conf` before
you judge the comment gate. Its `covered` and `comment_dirs` keys
decide what it reads.

## Provenance

The bundle format is Open Knowledge Format 0.2 from Google Cloud: a
directory of markdown files with YAML frontmatter and no required
tool. The spec is
[SPEC.md in GoogleCloudPlatform/knowledge-catalog](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md).
The writing rules are ASD-STE100, Simplified Technical English, the
controlled language of aerospace maintenance manuals, at
[asd-ste100.org](https://www.asd-ste100.org/). The structural rules and
the sentence limits are taken. The dictionary is not.

## Licence

MIT. See `LICENSE`.
