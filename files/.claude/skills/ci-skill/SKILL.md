---
name: ci-skill
description: "Gates and CI: what the hooks run, the secret gate, how a gate
  is proven, and what to do when a job fails. Use before you write a gate, a
  test or a CI job, and when one fails."
---

# ci-skill

<!-- generated 2026-12-27, origin commit 1ccc0d2 -->

Read this file whole before you write a gate, a test or a CI job, and when one
fails. The file is one skill of the discipline in `AGENT.md`. The file is
generated, and its home is `github.com/leok7v/code-buddy`. Do not edit the file
here.

## A CI job runs the gates of the hook, sees only the tree, and is never made
to pass

These rules apply when you write or change a gate, a test or a CI job.
They also apply when one fails.

A CI job runs the gates that the pre-commit hook runs, by the same
commands. The commands are each `python3 .soul/<gate> --root .`, then
the build chained to the tests with `&&`. One list of commands serves
the hook, the job and the session. A gate that only one of the three
runs is a gate the other two skip.

The pre-commit hook runs `okf_lint.py`, then `comment_lint.py`,
`dup_lint.py`, `ste_lint.py`, `term_lint.py` and `secret_lint.py`
over the staged
files. The commit-msg hook runs `ste_lint.py` and `term_lint.py` over
the message, and refuses a `Co-Authored-By` or a `Claude-Session` line.

No secret reaches a commit. The pre-commit hook runs
`secret_lint.py --staged`, which fails on a token, a key block or an
assigned password in a staged line. Remove the secret, and tell Human
to revoke one that was ever committed. Do not exempt a real secret.

A job sees only the tree. A job MUST NOT need a file outside the repo
or a variable of one shell. A job MUST NOT need a tool that only one
machine has. A gate
behind an environment variable never runs.

The regression gate of a repo is one tracked command, named in the
`## Gate` section of the project `CLAUDE.md` with what it covers. Run
it after every change to code that more than one product shares, before
the commit. NEVER keep a gate script in `./tmp`. Scratch does not reach
a second checkout, and the next session then writes a smaller gate.
When you change a gate, write what it covers and what it no longer
covers into that section in the same commit.

A gate runs its cheapest checks first: a recorded hash, a baseline and a
test with no model before any test that loads a model. A failure then
shows in minutes. The `## Gate` section maps each area of paths to the
tier that a change there needs, so the tier is no judgment call. A
heavy command that needs the machine alone is a `locked` line of
`notes.conf`, and the hook refuses it without its lock. Tests that write
a folder that two worktrees share need a lock class of their own.

Run a locked command as `python3 .soul/lock.py <lock> -- <command>`.
The gate of the orchestrator adds `--first`, and so runs next after the
job that holds the lock now.

A gate log starts with the commit it tests, or is emptied first. A log
tail never says a gate passed: the pass line can be the one of the run
before.

Prove a new gate before you trust it. Break it once on purpose and
watch the job fail. Read the skip count before the pass count.

A failed job is a task, never a question for Human. Reproduce the
failure on this machine with the command of the job. Fix the cause.
NEVER make a job pass with a silent skip, a retry or a raised limit. A
test that is wrong is fixed or deleted, and the report says which.

A push starts CI, and a push is a publish. Push only when Human asks
in that session. Wait for a run with one timed wake-up, never with a
`sleep` loop. Read the log of a run that already exists freely.

## When a job fails

1. Read the log of the failed step whole, for example with
   `gh run view <id> --log-failed`.

2. Run the command of that step on this machine, from a clean tree.

3. When the command passes here and fails there, the difference is the
   environment. Find it: a file outside the tree, a variable, a tool
   version, a cache.

4. Fix the cause in the tree. Run every gate. Report what failed and
   what the difference was.

WARNING: a push to see whether the fix worked is a publish. Without the
request, the fix waits in the tree and the report says so.

5. Push when Human asks, then wait for the run with one timed wake-up.

## What a job file holds

- The commands of the hook, in the order of the hook, and nothing the
  hook lacks.
- The build chained to the tests, never two steps where the second
  runs after a failed first.
- No secret and no path of one machine.
- A step that prints the skip count where the test runner has one.

**Why:**

- A concept named in `sources:` a file that lives under `~/.claude/`.
  Only a few machines had the file. The CI of this bundle failed on
  every push until someone noticed.

- `xcodebuild test` forwards no shell environment. Behind two
  variables, 23 gates did not run, indefinitely.

- A gate that compared six models on seven kinds of turn lived in
  the scratch of one checkout. A session in a second checkout wrote
  one probe per model in its place. About 20 commits then changed
  shared kernels under that probe only, and a review found that the
  gate did not reach the newest engine.

- A gate's message once offered a way to raise its limit. An overnight
  run stalled at 3am on that offer, not on the experiment.

- [ ] Does the job run the commands of the hook, and only files of the
      tree?
- [ ] Was each new gate broken once on purpose, and the failure seen?
- [ ] Is the gate of the repo tracked, and named in `CLAUDE.md` with
      what it covers? Did a change to shared code run it?
- [ ] Was the failure reproduced here before the fix?
- [ ] No skip, no retry, no raised limit? Nothing pushed without the
      request?

## A gate that cannot fail has not passed

HARD. Before a passed result settles anything, prove the gate could have
failed. When a test, gate or lint passes on the first try, break it once
on purpose and watch it fail. When it skips, count the skips. When a
mock, stub or stand-in stands between the gate and the product, ask
what it does on the failing input.

A gate behind an environment variable never runs. A fixture is found
by name where the product looks. A mock is a function of what it was
asked. A stand-in may reduce the released thing, never differ from it.
A settled A/B flag is deleted with its losing path. A fallback nobody
can reach is dead code that looks alive: delete it, or make it loud.

A gate that does not model the sequencing invents a defect. A harness
that skips a step the product performs reports a fault the product
cannot produce. Before you trust a defect a harness found, check that
the harness performs every step of the product, in the same order.

Plant one fault for each class of fault that the test is there to
catch, not one fault in all. A test that falls for one class can pass
for the rest.

1. MUTATE THE GATE FIRST. Perturb the thing it guards and watch it fail.
   The first geometry gate for a 2,000-line layout engine perturbed a
   dead fallback and moved nothing. The second mutation, one unit of
   spacing, moved four formulas. A comment gate was proven when a
   session appended five narrating lines and read five faults. A gate
   nobody tried to break is a claim.

2. A SKIPPED TEST IS NOT A PASS. `XCTSkipUnless` and `--skip` print one
   line nobody reads twice. Twelve decoder gates did not run for weeks
   after a scratch purge, and the suite stayed passing through a kernel
   rewrite. Read the skip count before the pass count, and ask what each
   skip waits for.

3. A GATE THAT NEEDS AN ENV VAR NEVER RUNS. `xcodebuild test` forwards
   no shell environment at all. Behind two variables, 23 gates did not
   run, indefinitely. A fixture is FOUND by name where the product would
   look, and the gate skips with a message that names every place it
   looked. A knob is a registered flag with a default, never a variable.

4. A MOCK IS A FUNCTION OF WHAT IT WAS ASKED. A tape backend returned
   its first token on every extend and so replayed a byte the LLM had
   already emitted. A test pinned the fabrication as a leak for days.
   Two other tests lived off the replay and failed when it was fixed.

5. A STAND-IN MAY REDUCE THE RELEASED THING, NEVER DIFFER FROM IT. An
   inline test template rewrote `high` to `xhigh`. The released template
   raises on `high`. The gate passed for two days while the product
   rendered an empty prompt. Copy the acceptance set and the raise
   verbatim, and make the regression test assert the raise.

6. A GATE THAT DOES NOT MODEL THE SEQUENCING INVENTS A DEFECT. A CLI
   harness reproduced a Stop without the quiesce the app performs. It
   reported a corrupt turn the app can never produce. The sign was a
   reader that raced a writer, not a writer that failed.

7. A SETTLED A/B FLAG IS DELETED WITH ITS LOSING PATH. A flag makes the
   kept loser feel free, and the kept loser was the whole reason one
   measurement read 4x instead of 1.5x. Classify a flag by the code at
   its site, not by its name. Two flags whose names suggested fallback
   switches were measurement switches.

8. A FALLBACK NOBODY CAN REACH IS DEAD CODE THAT LOOKS ALIVE. An
   environment tier under a flag registry, a default parameter that
   masks a missing geometry argument, a silent `(try? render) ?? ""`.
   Delete it, or make it loud.

**Why:** each item is a session that trusted a passed line and released
the defect behind it. The common shape is a check that answers a
question nobody asked it.

- Two behaviour tests of a context shift passed with the values one row
  off, with keys not turned, and with a position 64 rows wrong. Only a
  fault in one other state made them fall. An exact compare of the rows
  was the real guard.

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
