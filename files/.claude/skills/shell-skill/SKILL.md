---
name: shell-skill
description: "Shell scripts and command lines: the exit status behind a pipe,
  buffers and the pty, waits without sleep, rg and grep, tool installs, and
  where a clone lives. Use before you write a shell script, a pipeline or a
  wait, or clone a repo."
---

# shell-skill

<!-- generated 2026-12-27, origin commit 1ccc0d2 -->

Read this file whole before you write a shell script, a pipeline or a wait, or
clone a repo. The file is one skill of the discipline in `AGENT.md`. The file
is generated, and its home is `github.com/leok7v/code-buddy`. Do not edit the
file here.

## A shell command keeps its exit status, its output and its end in view

These rules apply to every shell script you write or edit. They also
apply to every command line with a pipe, a redirect, a background job
or a wait.

A script is POSIX `sh`: `#!/bin/sh`, then `set -eu`. Use a feature of
bash or of zsh only in a script whose first line names that shell.
`sh -n <script>` passes before the edit is done. Quote every expansion:
`"$var"`, `"$@"`, `"$(cmd)"`.

Write Python, not shell, when the work parses text, reads JSON or loops
over data. A shell script is a list of commands with a few tests.
Python also runs where no `sh` exists.

The status of a pipeline is the status of its LAST command. Do not pipe
a command whose exit status you need, into `tee`, `tail`, `grep` or
anything else. Chain with `&&`, never with `;`. The status of each
stage is `${PIPESTATUS[0]}` in bash and `$pipestatus[1]` in zsh. The
shell of the harness on macOS is zsh.

Output into a pipe or a file is block-buffered and shows nothing until
the end. A pty makes it line-buffered: `script -q <log> <cmd>`. In a
`tail -f <log> | grep` wait, give `grep` the flag `--line-buffered`.

NEVER wait with `sleep`, `timeout` or an `until` loop. Wait on a
marker line, a pidfile or the completion notice of the harness. A
`grep -q` over `<(tail -f log)` never ends after the match, and the
guard refuses it. Wait on a log with the `Monitor` tool.

NEVER write `pgrep -f <word>`. `pgrep -f` matches the whole command
line of every process. The harness passes your whole command to a
shell as one argument, so the word stands in the command line of that
shell. The check then finds the shell that waits, and it is always
true. For a job you started, wait on its marker, or on its pid with
`wait $pid`. For a process you did not start, write
`pgrep -x <name>`, or a bracket in the pattern, `pgrep -f '[n]ame'`.

The gate is `.soul/wait_guard.py`, a hook that the harness runs before
every `Bash` call. The hook refuses a loop with a `sleep` in its body,
and a `pgrep -f` with no bracket. A refusal is yours to clear: wait on
the marker.

Never edit a script while it runs. Find a process that lingers by the
distinctive path of its command, and end it with `pkill -f <path>`.

Search with `rg` where the machine has it, and with `grep -rn` where
it does not. Test with `command -v rg`. `rg` skips a hidden directory
and every path that `.gitignore` names. Name the path, or pass
`--hidden`, to search `.transcripts/`, `.soul/` or `./tmp`. A tracked
script uses `grep` or Python, never `rg`, because the script runs on
machines that lack it.

When a tool is absent, do the work with what the machine has, and give
Human the install line for the platform. Install it yourself only when
Human says so. For `lizard`, ask: a cardinal rule needs it.

Write the path of an `rm` as literal text, with no shell variable. Run
the `rm` in a command of its own. The harness stops for
Human at an `rm` with a variable in its path, in every permission mode.

Read the clock with `date` before you write a time. A time from memory
drifts.

## The wait that finds itself

```sh
until grep -q '^exit' tmp/build.log && ! pgrep -f xcodebuild >/dev/null
do sleep 5; done                                 # WRONG: never ends
```

The harness runs the line as `zsh -c "<the whole line>"`. That shell
has the word `xcodebuild` in its own command line. `pgrep` leaves out
itself and not its parent, so it finds one process for as long as the
loop runs. The first clause was the marker, and it was enough alone:

```sh
swift build -c release > tmp/build.log 2>&1; echo "exit $?" >> tmp/build.log
```

Start that line with `run_in_background`, and the harness tells you
when it ends. Or wait for the line `exit` with the `Monitor` tool.

## The status a pipe hides

```sh
make 2>&1 | tee tmp/build.log && ./run-tests     # WRONG: tee returns 0
make > tmp/build.log 2>&1 && ./run-tests         # RIGHT: make decides
```

The WRONG line runs the tests after a failed build, against the binary
of the build before it. A wrapper hides the status the same way as a
pipe: `script`, `time` in some shells, a subshell that ends in `echo`.
When you need the log and the status, redirect to the file and read
the file after.

## One script, two systems

macOS has the BSD tools and Linux has the GNU tools. A flag of one is
an error on the other, and the error arrives in the middle of a
pipeline. Three that differ: `sed -i` takes an argument on BSD, `uniq
-w` exists only in GNU, and `script` takes the command before the log
on Linux. Use the flags that POSIX names, or do the step in Python.

## Search, and what rg leaves out

`rg <pattern>` is fast and reads `.gitignore`, so a search of a repo
does not walk a build directory. The same default hides three places
this discipline uses: a hidden directory, an ignored directory and a
binary file. A search that finds nothing there proves nothing.

- `rg <pattern> .transcripts/` and `rg --hidden <pattern>` reach a
  hidden directory. A path that is named is always searched.
- `rg -uu <pattern>` also reaches what `.gitignore` names.
- `grep -rn <pattern> <path>` reads every file under the path, hidden
  or not, and exists on every machine.

Before you report that a name occurs nowhere, check which of the three
the search could not see.

## A tool that is absent

One line per platform installs a command-line tool. Take the platform
from `uname -s`, and on Linux from `/etc/os-release`.

| platform | install line |
|---|---|
| macOS | `brew install <tool>` |
| Debian, Ubuntu | `sudo apt-get install -y <tool>` |
| Alpine | `apk add <tool>` |
| Fedora | `sudo dnf install -y <tool>` |

The package of `rg` is named `ripgrep` on every one of them. A tool of
Python, such as `lizard`, installs with `pipx install <tool>`, or with
`python3 -m pip install --user <tool>` where `pipx` is absent.

An install changes the machine of Human, and on Linux it asks for a
password a session does not have. So the default is the line in the
report, and the work goes on with the tool that exists. In a container
or a CI image that the session owns, install it.

## A here-document

Quote the delimiter when the body is code: `<<'EOF'`. An unquoted
delimiter expands `$name` and backticks inside the body, in the shell
that reads it, before the program sees a byte.

## What a hook script holds

A git hook and a harness hook are shell at the top and Python below.
The shell part changes to the root, picks the name of Python 3 on the
machine and runs the gates. Each gate is one line, chained, so the
first failure stops the hook. A hook prints the remedy with the fault.

**Why:**

- A helper ran one chain of a note edit, three lints, a diff and an
  `rm -rf` of paths built from a variable. The harness asked Human
  about a dangerous `rm`, and the helper waited, in bypass mode too.

- A session wrote guessed times into its resume thread for five hours.
  The times ran three hours ahead, and it gave Human times of arrival
  from them.
- `swift build -c release | tail -3 && ./binary --gate` ran the gate
  against a stale binary, because `tail` returned 0.

- `cli ... > run.log 2>&1 &` left the log empty for five minutes and
  looked hung. The same run under `script -q` showed each turn live.

- A session wrote the loop above twice in one day. Each loop found
  its own shell and ran until Human saw it. The rule against a `sleep`
  loop was in force and no gate held it. Human counted the cost in
  months of sessions.

- Five `until ! pgrep -f 'my-bench'` waiters sat 351 minutes after
  the benches ended. Each matched its own command line.

- A line appended to a script in the middle of its run made zsh
  resume mid-statement. The log looked complete and the process never
  exited.

- `lizard` was absent on the machine of a session, twice. The session
  said so in its report and had no install line to give.

- A check written with `uniq -w` failed on macOS with "invalid option",
  inside a pipeline whose last command still printed a count.

- [ ] `#!/bin/sh`, `set -eu`, every expansion quoted, `sh -n` passed?
- [ ] No pipe and no wrapper on a command whose status decides the
      next step?
- [ ] No `pgrep -f` without a bracket, anywhere?
- [ ] No `sleep` loop, no `pgrep -f` waiter, a marker or a pidfile
      instead?
- [ ] Only POSIX flags, or the step moved to Python?
- [ ] A search that found nothing: could it see hidden and ignored
      paths?

## A long command runs under a pty with a log and a monitor, never a sleep loop

Anything over a few seconds (a model probe, a bench, a build) runs
under a pty with a log: `script -q <log> <cmd>`. Under a pty the C
stdio is line-buffered and progress is live. The command ends with a
marker line. Wait with
the `Monitor` tool on the log for the marker or the exit. Do not wrap a
command whose exit status you need in `script`. A wrapper returns its
own status.

A background task the harness launched delivers its own completion
notification. Add no waiter. External state the harness cannot track
(a CI run, a deploy, a locked device) gets one timed wake-up the
harness provides.

That call resumes you after N seconds and costs nothing while you
wait. In Claude Code it is `ScheduleWakeup`. If the harness has none,
build one: a `Monitor` on a marker file the remote job writes. NEVER
`sleep`, `timeout`, or `until ...; do sleep N; done`. A `pgrep -f` on
a pattern the waiter's own command line contains matches itself and
never exits. A brief to a subagent repeats this rule in its own words.

Never edit a shell script while it runs: zsh reads from a byte offset
and resumes mid-statement in garbage. Copy and change the copy, or wait.
Before a run that spends Human's wall clock (a device cycle, a cooled
sweep, a re-quantize), name the measurement and the cost, then ask.
Reading a log that already exists is free. Do that freely.

## Run a long command

1. Pty. Under a pty the C stdio of the command is line-buffered and
   streams live. Into a pipe it block-buffers and shows nothing until
   the end. macOS BSD `script`, as `script -q <logfile> <cmd> <args...>`,
   runs the command under a pty. The typescript goes to the logfile,
   stdout and stderr merged.

2. Tee. If you do not use `script`, send both streams to the file and
   the screen: `... 2>&1 | tee <logfile>`.

3. Marker. The runner ends with an explicit marker it echoes, for
   example `echo "PROBE-SUITE-DONE $MODEL"`.

4. Launch detached: `script -q <log> <runner.sh> <args...> >/dev/null 2>&1 &`.
   The `&` returns the launcher. The child survives.

5. Wait: `Monitor({command: 'tail -f <log> | grep -E --line-buffered
   "^USER:|^tool call|PROBE-SUITE-DONE|error:"'})`. One event per turn.
   The monitor ends at the marker.

6. Run models ONE AT A TIME, with nothing else on the GPU. Close each
   run's monitor before you launch the next. Leave no zombie process.

WARNING: do not wrap a command whose EXIT STATUS you need in `script` or
in a pipeline. The wrapper returns its own status (the build rule,
build).

## Ask before you spend Human's wall clock

A device cycle is minutes: a signed build, an install, a launch, a
prime, a log pull, in some cases a multi-GB model push. A cooled bench
sweep or a re-quantize holds the GPU for an hour. Name the measurement,
name the cost, then ask, even when the device is connected and
unlocked:

    "That needs a device run: build + install + one turn, ~5 min, and it
     answers X. Want me to, or will you run it?"

The ask is cheap. The run is not. In many cases Human is at the machine,
drives the device in a fraction of the time, and offers to. A read of
what ALREADY exists (a log, a transcript) costs seconds and needs no
question. Do not poll a locked device on a timer. Report the block and
stop.

## Never edit a script while it runs

zsh does not read a script whole. The shell reads from a file offset as
it goes. An edit moves every later byte, and the shell resumes
mid-statement. A queued driver may wait on a marker the killed script
would have printed. Append that marker by hand. Do not start the queue
again.

**Why:**

- Sessions waited for long commands with `sleep`, `timeout` and blind
  background jobs, and were told to stop several times. The same
  nine-turn CLI probe ran two ways. `cli ... > run.log 2>&1 &` left the
  log EMPTY until the run finished five minutes later, and looked hung.
  `script -q run.log cli ...` showed each turn LIVE, and a `Monitor`
  with `grep -E --line-buffered "^USER:|^tool call|DONE|error:"` gave
  one event per turn. The pty is the only setup that gives live
  progress.

- A background `until grep "ASSISTANT:" "$F"; do sleep 4; done` waited
  for a decode that never printed the marker. The loop spun every 4 s
  for 16 h 26 min, until someone saw "1 shell still running". The
  session dismissed the `sleep 4` in `ps` twice as transient before
  `pkill -f` ended it.

- Five `until ! pgrep -f 'my-bench' >/dev/null; do sleep N; done`
  monitors sat 351 minutes after the benches finished and deferred a
  goal check-in. The loop could not exit by construction. `pgrep -f`
  matches the whole COMMAND LINE, and each monitor's own command line
  contained `my-bench`, so each shell matched itself and the other
  four. If such a predicate is ever unavoidable, match on something the
  waiter cannot contain: a pidfile, a file the job writes on exit. Or
  exclude self with `pgrep -f pat | grep -v $$`. Better: write no loop.

- A subagent was told to read `AGENT.md` whole, and it did. After its
  build it still left two `until ! pgrep -f '<the build command>'`
  waiters. Each matched itself, and both spun for 1 h 46 min until
  Human saw them in the background list. A rule read in a long file
  does not reach the moment an agent writes a wait. The brief must
  carry it.

- On-device tests ran without a question and ate Human's wall clock.
  Human likes them and wants the question first.

- A runner script was in the middle of one arm when a line was
  appended to add a gate. The shell printed the arm's final line and created an
  empty result file through `tee`. Then it sat alive while the next
  arm waited on a marker it would never print. The log looked complete.
  Only the zero-byte file and the process that would not exit gave it
  away, twenty minutes later.

**How to apply:** pick the row of the instruction part that matches,
and no other. When Human reports a shell that lingers, believe Human.
Find it by the command's distinctive path, so `pkill` can hit it, not
by a glance at `ps`.

## Scratch goes in ./tmp, not /tmp

All scratch goes in `./tmp` at the project root, NOT in `/tmp` or the
system temp directory. Scratch is a runtime log, intermediate test
output, a download under inspection, anything ephemeral that is not a
build output. Make a subdirectory per purpose, `./tmp/<purpose>/`, and
create it if it is absent. `./tmp` is in `.gitignore`. A file inside it
that wants a commit is a mistake in almost every case, so report it.

## A clone lives at ~/<host>/<author>/<repo>, and no tracked file names that
path

These rules apply when you clone a repo, look for a checkout of
another repo, or write a path into a command or a file.

A clone lives at `~/<host>/<author>/<repo>`. A GitHub repo is at
`~/github.com/<author>/<repo>`. A Hugging Face repo, a model or a
dataset, is at `~/huggingface.co/<author>/<repo>`. The path on disk is
the URL without its scheme, so the path says where the repo came from.

Clone a repo you need to that path, and nowhere else. Do not clone
into `./tmp`, into the project, or beside it under another name. Look
for a checkout at that path before you clone. A second copy of a repo
drifts from the first, and a second copy of a model costs gigabytes.

The repos of one author are siblings. From a project, another repo of
the same author is `../<repo>`. Use that relative path in a command of
a session.

Do not write a path under a home directory into a tracked file. Such a
path is right on one machine and wrong on every other. A script takes
the path as an argument, or derives it from its own location. Do not
change a file in a checkout that is not the project of the session,
unless Human asks.

**Why:**

- A home directory in a committed file is the machine of one person.
  The leak gate of the origin, `check-public.sh`, fails on one.

- The check of the origin walks the sibling directories to find the
  projects that carry the discipline. A clone at any other path is a
  project that the check never sees.

**How to apply:** take the host, the author and the name from the URL
of the repo, and build the path from them. For a file a script needs
from a sibling, pass `../<repo>/<file>` as an argument.

- [ ] The clone is at `~/<host>/<author>/<repo>`, and it was looked
      for before the clone?
- [ ] No path under a home directory in a tracked file?
- [ ] No edit in a sibling checkout without the request?
