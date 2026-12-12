---
name: build-skill
description: "The build: one recorded command, the chain with the test, no
  pipe on the build, long runs under a log, and dependencies. Use before you
  build, and before you run anything against a build."
---

# build-skill

<!-- generated 2026-12-11, origin commit df8b2ed -->

Read this file whole before you build, and before you run anything against a
build. The file is one skill of the discipline in `AGENT.md`. The file is
generated, and its home is `github.com/leok7v/code-buddy`. Do not edit the file
here.

## A build is confirmed before anything runs against it

These rules apply each time you build. They also apply each time you
run a test, a gate or a measurement against a build.

Take the build command from the `## Build` section of the project
`CLAUDE.md`. Do not invent a second command for the same product. When
the section lacks the command you need, add it there in the same
change.

Chain the build and what follows it with `&&`, so that a failed build
stops the sequence. Never `;`, never two separate commands, never a
pipe on the build. Never wrap a build whose exit status you need.

Build Release before a timing, and before a behavioural session with a
person. A Debug number is never cited. A Debug app invents hangs that
look like bugs.

Run a build that takes more than a few seconds under a log in `./tmp`.
Read the SUCCESS line of that log. An empty `grep` for
`error:` is not a passed build.

Follow the warnings policy of the project `CLAUDE.md`. With no policy
stated, a warning that your change added is yours to clear before the
edit is done. Do not silence a warning with a flag or a pragma.

A new dependency changes the build. The dependency rule applies before
the first `import`.

## Chain the build

Chain the build and what follows it, so that a failed build STOPS the
sequence:

```sh
swift build -c release && ./path/to/binary --gate ...   # RIGHT
swift build -c release ; ./path/to/binary --gate ...    # WRONG
```

A `;`, or two separate commands, runs the PREVIOUS binary when the build
fails. A stale binary is worse than no result: it prints plausible
numbers from stale code, and you read them as the result of your
edit. The failure is silent by construction. The output looks like a
real run.

The same rule applies to a filtered build log. If you `grep` the log,
then grep for the SUCCESS line too, not only for `error:`. An empty grep
is not a passed build.

A pipe on the build breaks the chain, and this failure is invisible:

```sh
swift build -c release | tail -3 && ./binary --gate ...   # WRONG
```

The exit status of a pipeline is the exit status of the LAST command.
`tail` returns 0, so the `&&` runs the test however badly the build
failed. Keep the build unpiped, or test `${PIPESTATUS[0]}`. The same
holds for `script` and any wrapper. Do not wrap a command whose EXIT
STATUS you need.

## What the build section of CLAUDE.md holds

One line per product: the command that builds it, the configuration,
and where the output lands. One line per test suite, already chained to
its build. A session that needs a third command adds a third line. The
next session then runs the same bytes and compares like with like.

**Why:** a stale binary is worse than no result. The binary prints
plausible numbers from stale code, and the session reads them as the result of
its edit. The failure is silent by construction.

- [ ] Build command taken from `CLAUDE.md`, or added there?
- [ ] Build and test chained with `&&`, the build unpiped and unwrapped?
- [ ] Release for every number and every session with a person?
- [ ] The SUCCESS line read, and no warning added?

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

## No new dependency without a report to Human first

Every `import`, `require`, `pip install`, `cargo add`, `go get` or new
`Package.swift` line is an architecture decision. The default is no new
dependency: write the 100 to 2000 lines yourself. Before you add one,
you MUST report four things to Human, in the plan.

- The functionality you need.
- The library's line count and its transitive dependency count.
- A one-line alternative: write it, use a dependency the project has,
  copy N lines.
- Why this dependency wins.

A 100-line function over a 39,000-line library is a 39,100-line
system, and every package is a CVE you read on a weekend.

## Why

Every dependency is code your users run. The arithmetic is approximate,
not a study. The industry defect rate is approximately 15 bugs per 1000
lines. The per-dependency annual CVE rate is approximately 1 in 200. For
N dependencies in the tree, P(at least one fresh CVE in a year) =
`1 - (1 - 0.005)^N`. Markdown rendering, two ways:

| Stack                          | Lines    | Expected defects | P(annual CVE) |
|:-------------------------------|---------:|-----------------:|--------------:|
| TypeScript with `marked`       | ~3.2 M   | ~48,000          | ~96%          |
| Same job, zero dependencies    | ~2,000   | ~30              | 0%            |

`marked` comes with approximately 636 transitive packages and 39,000
lines on its public dependency graph. A pure-Swift hand-rolled
equivalent for the same job came in near 2,000 lines and works. The
point is the multiplier. A 100-line bug-free function that depends on a
39,000-line library is, for defects and CVEs, a 39,100-line system. Your
code's quality is bounded by the worst quality in the tree, and the
single-exit discipline does not transfer to the library.

The bill comes due as bugs, CVEs, breaking-change churn and incident
response outside working hours.

## When a dependency wins

- The functionality is complex: cryptography, compression, GPU compute,
  a well-known wire format parsed from adversarial input.
- The standard library or the platform does not provide it.
- A small, stable, single-purpose library with few transitive
  dependencies exists.
- You would reimplement a battle-tested algorithm worse.

## When it does not

- You can write the 200 to 2000 lines yourself.
- The library is "popular" and pulls in 100 or more transitive
  dependencies.
- You would use 10 percent of its API.
- The cost of a CVE in it is high: auth, payments, user data.
- Its own dependency tree is unaudited.
- The library is one of N similar competitors and the choice is
  fashion.

## Heuristics

- Before you add a library, list its transitive dependencies
  (`npm ls --depth=0`, `pip show`, `cargo tree`). Audit the ones you do
  not know.

- Prefer a single-file library (the c/node `static inline` pattern) over
  a package-managed one when that is feasible.

- Vendor the dependencies you DO need, so the version is fixed and the
  supply chain does not shift under you. A lockfile helps. A vendored
  copy helps more.

- Estimate `lines(library) * 0.015`. If that exceeds your whole app's
  expected defect count, the library is the bigger risk.

- Prefer the platform's stdlib even when it is more verbose. The stdlib
  is audited and comes with the platform.

- A library with one purpose and zero dependencies is worth it in
  almost every case. A library with ten purposes and 100 dependencies is
  worth it in almost no case, even if you use one purpose.

The principle bends architecture toward hand-rolled single-purpose
implementations and single-file C, Swift and Python libraries. It
prefers pure-stdlib HTTP, JSON and regex when the API in use is
small, and a vendored copy over registry resolution. Five hundred
lines written once and audited beat an import of 50,000 lines that work
in most cases. For a project maintained for years, this trade is worth it in
almost every case.

**How to apply:** when you are about to add a dependency, write down
three things. (a) The functionality you need. (b) The library's line
count and transitive dependency count. (c) The cost to write the
equivalent yourself. Choose on purpose. The default stays "no new
dependency" until you can defend the choice to Human.
