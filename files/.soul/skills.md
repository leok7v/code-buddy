# skills.md

<!-- generated 2026-12-27, origin commit 947cf81 -->

A skill holds the rules of one subject in full, with the examples and
the incidents. `AGENT.md` names each rule in one line. This file is
the catalog.

A skill is a file the harness loads by itself:
`.claude/skills/<name>/SKILL.md`. The harness holds the name and the
description of every skill in the context, and offers the skill when
the work matches. Invoke the skill, or read its `SKILL.md` whole, one
`Read`, the first time in a session that the work enters its subject.
Do so again after a compaction, before the next edit in that subject.

Do not wait for the harness to offer a skill. The table says when each
one is owed. Do not edit a skill in a project. The origin generates it.

The harness and its plugins bring skills of their own, for a review, a
debug session or a document. Use one when Human asks for it. Where such
a skill and this discipline both speak, this discipline wins. The
discipline wins on the code rules, zero added comments, the reply
rules, the task list and the bundle. Take the method of the other
skill, and not its output format.

Five built-in skills touch this discipline:

- `code-review` reads `CLAUDE.md`, and `REVIEW.md` of the default
  branch. Only the effort `max` verifies its findings. At any other
  effort prove each one before a fix, per `work-skill`.
- `simplify` changes the code by itself. Commit first. Then split its
  result: one extraction, one commit, every gate at exit 0.
- `loop` is an unattended run. Its text permits a push that follows a
  pattern. Here a push needs the word of Human.
- `init` fills the project sections of `CLAUDE.md`. Keep the soul block.
- `run` starts the app and drives it. Its examples wait in a loop with a
  `sleep`, a short one under `timeout` too. The guard refuses each one.
  Wait with the `Monitor` tool.

| skill | what it holds | read it whole |
|---|---|---|
| `code-skill` | The cardinal rules of code in full: single exit, no control-flow flag, pure functions over structs, layout, tests, error handling and logging | before the first source edit of a session, in any language |
| `c-code-skill` | C: functions over structs, a struct of function pointers for an interface, the greenfield layout, and one function written wrong and right | before you write or edit C |
| `cpp-code-skill` | C++: free functions and structs, a pure interface before any base class, and what is left out | before you write or edit C++ |
| `swift-code-skill` | Swift: value types and protocols, no guard, the result-variable idioms, and one method written wrong and right | before you write or edit Swift |
| `kotlin-code-skill` | Kotlin: data classes and top-level functions, an interface before any open class, one exit through expressions, Compose and the view model as thin layers, and one function written wrong and right | before you write or edit Kotlin |
| `python-code-skill` | Python: module functions and frozen dataclasses, a Protocol before any hierarchy, one exit | before you write or edit Python |
| `js-code-skill` | JavaScript and TypeScript: functions over plain objects, an interface before any class, one exit | before you write or edit JavaScript or TypeScript |
| `go-code-skill` | Go: functions over structs, with the error as the one exit | before you write or edit Go |
| `rust-code-skill` | Rust: functions over structs and enums, a trait with two implementations, one exit | before you write or edit Rust |
| `comment-skill` | The comment rule and its gate: zero added comment lines, the three questions, what survives and where it goes | before you write a comment or move one to the bundle |
| `notes-skill` | How to write a concept under notes/: its type and area, its binding to a source, the writing rules of ASD-STE100, the lexicon and the OKF keys | before you write or change a concept under `notes/` |
| `dup-hunt-skill` | The hunt for copies over a whole tree and its history: run it, sort a real copy from data and boilerplate, extract one block per commit, read the savings | before you hunt the copies of a whole tree |
| `legacy-code-skill` | The eight steps that convert a function with early exits or flags, and the bugs the conversion breeds | before you convert a function that has an early exit or a flag |
| `shell-skill` | Shell scripts and command lines: the exit status behind a pipe, buffers and the pty, waits without sleep, rg and grep, tool installs, and where a clone lives | before you write a shell script, a pipeline or a wait, or clone a repo |
| `debug-skill` | How to find a defect: read the log first, one gated diag sink, flush, transcripts, knobs on argv, and a UI app driven by a script | when a behaviour differs from the intent, and before you add a log line |
| `measure-skill` | The nine rules a number passes before it is cited: Release builds, interleaved arms, a control, and the conditions beside the number | before you cite, compare or record a number |
| `build-skill` | The build: one recorded command, the chain with the test, no pipe on the build, long runs under a log, and dependencies | before you build, and before you run anything against a build |
| `ci-skill` | Gates and CI: what the hooks run, the secret gate, how a gate is proven, and what to do when a job fails | before you write a gate, a test or a CI job, and when one fails |
| `transcripts-search-skill` | How to search .transcripts/ for what an earlier session said or decided: summaries, episodes, concepts, then records | before you ask Human what an earlier session said or decided |
| `work-skill` | Work with Human in full: when to ask, commits, standing orders, bug hunts, advisers, the judge of an unattended run, a second session of one repo, the brief of a subagent, and the orchestrator | before you ask Human a question, commit, call a bug fixed, or run unattended |
| `context-skill` | The context: reading by tier, a function with its reach before an edit, the watcher, notes read with the source, and how to save a transcript | on the first trigger in a repo, and when the watcher writes a mark |

A language with no row takes `code-skill` and a skill that you write
for it, in the project, from the two nearest language skills.
`code-skill` says how. The C skill is nearest for procedural code. The
Swift skill is nearest for code with types and protocols.

## What each skill holds

- `code-skill`, 962 lines:
  - "Cardinal rules"
  - "Single entry, single exit, and no flag that shadows state in scope"
  - "NEVER copy code and edit the copy; extract the shared part, then call it
    from both places"
  - "Shape the boundary of a module before you add to it"
  - "A capability that a sibling needs goes above the seam, and only a measured
    number stays with one family"
  - "Pure functions over structs, and an interface before any inheritance"
  - "Match the neighbours first, and the defaults for a greenfield file"
  - "Why the discipline is what it is"

- `c-code-skill`, 261 lines:
  - "C in this discipline, as functions over structs with one exit each"

- `cpp-code-skill`, 82 lines:
  - "C++ in this discipline, as free functions and structs with a pure
    interface"

- `swift-code-skill`, 250 lines:
  - "Swift in this discipline, as value types, protocols and one exit with no
    guard"

- `kotlin-code-skill`, 275 lines:
  - "Kotlin in this discipline, as data classes, top-level functions and one
    exit through expressions"

- `python-code-skill`, 95 lines:
  - "Python in this discipline, as module functions and frozen dataclasses"

- `js-code-skill`, 94 lines:
  - "JavaScript and TypeScript in this discipline, as functions over plain
    objects"

- `go-code-skill`, 66 lines:
  - "Go in this discipline, as functions over structs with the error as the one
    exit"

- `rust-code-skill`, 55 lines:
  - "Rust in this discipline, as functions over structs and enums with one
    exit"

- `comment-skill`, 282 lines:
  - "Delete the comment, or move it to the bundle, and comment_lint decides"

- `notes-skill`, 787 lines:
  - "A note is one typed concept, bound to its source, written in Simplified
    Technical English"
  - "One term, one meaning, in the lexicon every file here uses"
  - "Why the discipline is one OKF bundle, what belongs in it, the fixed types,
    and why log.md is write-only"
  - "How you write for Human, in Simplified Technical English"
  - "ASD-STE100, the writing standard behind the writing rules, and what this
    bundle takes from it"
  - "Open Knowledge Format 0.2, the spec every bundle here follows"
  - "Bootstrap the discipline in a repo that has none, then grow the bundle"

- `dup-hunt-skill`, 81 lines:
  - "Hunt the copies of a whole tree, sort them, and extract one block per
    commit"

- `legacy-code-skill`, 318 lines:
  - "Converting legacy code to the discipline without a change in behaviour"
  - "Take a long function apart by its state first, then one pure function a
    commit"

- `shell-skill`, 395 lines:
  - "A shell command keeps its exit status, its output and its end in view"
  - "A long command runs under a pty with a log and a monitor, never a sleep
    loop"
  - "Scratch goes in ./tmp, not /tmp"
  - "A clone lives at ~/<host>/<author>/<repo>, and no tracked file names that
    path"

- `debug-skill`, 209 lines:
  - "Debug from what the product wrote, with a log that is gated, flushed and
    driven from argv"

- `measure-skill`, 105 lines:
  - "A number is a measurement only under the conditions that produced it"

- `build-skill`, 217 lines:
  - "A build is confirmed before anything runs against it"
  - "A long command runs under a pty with a log and a monitor, never a sleep
    loop"
  - "No new dependency without a report to Human first"

- `ci-skill`, 236 lines:
  - "A CI job runs the gates of the hook, sees only the tree, and is never made
    to pass"
  - "A gate that cannot fail has not passed"
  - "A long command runs under a pty with a log and a monitor, never a sleep
    loop"

- `transcripts-search-skill`, 107 lines:
  - "Search the saved transcripts before you ask Human what was said"

- `work-skill`, 694 lines:
  - "Who Human is, how to find the name, and the register that matches"
  - "Decide and report, and ask only for a goal change, an irreversible act or
    a spend"
  - "An order of Human that outlives the task goes to a tracked concept in the
    same turn"
  - "A capability that a sibling needs goes above the seam, and only a measured
    number stays with one family"
  - "One bug of a kind means hunt for the rest, then prove each hit"
  - "An adviser over the same files catches what the author cannot"
  - "In an unattended run a judge answers the question Human would get, and
    never gives the consent Human would give"
  - "Two sessions of one repo share a machine, a history and a Human, and
    nothing else"
  - "A subagent starts with the standard brief, because it has no trigger read
    and in a worktree no skills"
  - "A long session orchestrates, a subagent writes the code, and work in the
    main session has a price first"

- `context-skill`, 659 lines:
  - "What a session does on the trigger, and what the hook prints"
  - "Read by tier on the trigger, against a tokens-per-file table"
  - "Read what a change reaches, and watch your own context"
  - "The notes of a source are read before the source, and checked with every
    change to it or to its partners"
  - "Save the transcript at the 95 percent mark, as four files per segment"
