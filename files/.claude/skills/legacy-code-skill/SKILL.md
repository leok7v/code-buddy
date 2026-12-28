---
name: legacy-code-skill
description: "The eight steps that convert a function with early exits or
  flags, and the bugs the conversion breeds. Use before you convert a
  function that has an early exit or a flag."
---

# legacy-code-skill

<!-- generated 2026-12-27, origin commit 947cf81 -->

Read this file whole before you convert a function that has an early exit or a
flag. The file is one skill of the discipline in `AGENT.md`. The file is
generated, and its home is `github.com/leok7v/code-buddy`. Do not edit the file
here.

## Converting legacy code to the discipline without a change in behaviour

Legacy code with early exits, flags or deep nesting: pin a baseline
(tests, golden files, md5 of every artefact). Break the gate once on
purpose. Then the eight steps, in order.

1. Strip every comment.
2. Decompose.
3. `continue` becomes a predicate.
4. `return` becomes an assignment and a fall-through.
5. Check one exit.
6. Piggyback every flag onto existing state.
7. Decompose again to a fixed point.
8. Restore only the WHY comments still true.

One commit per function under rigour. Keep a flag only when it is
real state. Real state is a search predicate, a parser state, a
pending marker, or three accumulators in one scan. Hunt the bugs the
conversion breeds: fall-through after a guard, last-write-wins
aliasing, a double increment from a live flag. Also a stale key across
a remap, and a cleanup that runs twice.

TRIGGER: a function with early exits, mid-loop `break` or `continue`,
`goto`, a control-flow flag, or more than three levels of nesting. The
job is to bring it under single-exit with no
change in behaviour. SKIP
for new code (write it in shape) and for a rename or a dead-code
deletion (do it). SKIP for code whose algorithm is also wrong: fix the
algorithm first, because a faithful refactor preserves the bug.

Two levels, one recipe. LIGHT: the steps below, an A/B against the old
function on real inputs, one commit. RIGOROUS is for a load-bearing
path where a regression costs an incident. That level adds a baseline
pinned BEFORE the first edit, one commit per function, the gate run
between commits, and a written per-branch proof. Pick the level from the cost
of a mistake, not from the size of the function.

## Before the first edit

1. Tree clean, or ABORT. The recipe commits per function and reverts on
   failure. Both need a clean base.

2. PIN THE BASELINE. Run the tests, the golden files, the bench. Store
   the md5 of every output artefact, the pass set, the seed. No
   baseline, no gate, no refactor. Then BREAK the gate on purpose once
   (a-gate-that-cannot-fail-has-not-passed
   item 1).

   A 36-formula golden set was too narrow to justify an 800-line
   change. That conversion was also A/B'd over 218 generated formulas,
   metrics and pixels, zero differing.

3. Read the whole function, and one call deep into anything it calls.
   Write its purpose in one sentence. If you cannot, it does too much:
   decompose first.

4. Classify every `goto`, `break`, `continue`, `return` and
   `bool X = false` against the catalog below BEFORE you write code. If
   you remove a flag the function needs, then you change behaviour
   under the name of a refactor.

5. Find the result variable the function ALREADY has: the value it
   builds, the accumulator, the handle, the position. Its terminal
   value is the post-condition. Do not invent `bool ok`.

## The eight steps, in order

1. STRIP EVERY COMMENT. Paste them aside. They mix what, why and a TODO
   from another year, and the eye no longer sees the structure. WHY
   comments return in step 8. Most will not.

2. DECOMPOSE. Extract helpers for the sub-tasks that have a name and a
   small interface: approximately four inputs, three outputs, a few of
   the enclosing locals. A 200-line block that reads twelve locals is a
   tangle, not a sub-task, so untangle it or leave it inline. A helper
   may still carry an early exit here, and the steps recurse into each.
   A decomposition that adds lines is wrong.

3. `continue` becomes a per-iteration predicate: `var live = true`,
   each skip sets it false, the rest of the body is `if live { }`. With
   one skip and one work block this collapses to `if !skip { }` and the
   flag never exists.

4. Early `return` becomes an assignment to the result variable and a
   fall-through to the one bottom return. Validation and failure paths
   are NOT exempt, in C as in Swift.

5. Check: one entry, one exit, no `goto`, no loop `break` or
   `continue`. A miss here is a step 3 or 4 you skipped.

6. PIGGYBACK. Examine every flag from steps 3 and 4 against state
   already in scope. `count < limit` replaces a `proceed`, the handle's
   nil replaces `got_result`, and the position at end replaces `ok`.
   This step separates the refactor from a mechanical one. The catalog
   says which flags stay.

7. Decompose again where step 6 left three or more levels of `if`.
   Iterate 6 and 7 to a fixed point.

8. Restore the comments that state a WHY still true of the NEW shape.
   Drop the ones that restate the code, that referenced control flow
   that is gone, or that narrate the conversion.

Then the idiom pass, each transform free of semantics. A flag-flip
loop becomes `any_of` / `first(where:)` / `find_if`.
`bool x = false; if c { x = true }` becomes `bool x = c`. A `handled`
flag over an if chain becomes an `else`. A wrap that now fits the
column limit is collapsed. A single-statement `if` goes on one line.

## The catalog: which flags are state, which are goto in data

KEEP, the flag IS the state:

- The loop predicate uses it and the body sets it once beside the
  result: `!found` search state. If you remove it, the loop runs to the
  end or the rewrite needs side effects.

- A parser or state machine sets it true and false from different token
  classes and consumes it where it was not set (`last_was_unstress`).

- A pending marker carried from punctuation to the next vowel, where it
  is consumed.

- Three or more single-pass accumulators over one scan, where the
  alternative is three scans.

- A real output of an early phase that gates a later one, two hundred
  lines apart. The only alternative is a helper that returns the bool,
  and in some cases that is worth it.

- A first-iteration-different flag whose transitions matter and whose
  terminal value does not.

REMOVE, the flag shadows state that exists:

- `handled` over an if/else-if chain: the chain already encodes it. Add
  the `else`.
- "Take everything before the first marker": the marker's POSITION is
  the answer, `find_if` plus a range.
- `bool x = false; if c { x = true }`: it is `bool x = c`.
- A loop that is an `any_of` followed by a synthetic `if`: the `any_of`
  stays, the flag becomes one expression.
- Anything whose only reader is the exit: the goto graph rebuilt in
  data.

## The bugs the conversion introduces

Each of these passed a compile and a read, and the gate caught it. When
one appears, hunt its shape across the whole refactor
(hunt-similar-bugs).

- FALL-THROUGH AFTER A GUARD. An early return wrapped as `if !guard {
  body }` leaves the blocks BELOW the body to run for the guard case
  too. Every block that was under the guard moves inside the wrap.

- STATE ALIASING. Two former early-return paths now both assign the
  result. Last write wins where first was meant.

- DOUBLE INCREMENT FROM A LIVE FLAG. `if a { pos += n; live = false }`
  then `if live && b { pos += n }` advances twice when `a` and `b` are
  not exclusive as the flag implied. `else if` makes the exclusivity
  syntactic.

- A STALE FLAG OR KEY ACROSS A REMAP. A predicate computed for `stem`
  re-read after the iterator moved to `stem + "e"`. Track the matched
  key, not the original.

- CROSS-CONTAINER ITERATOR ALIASING. Two maps of one type do not share
  iterators. A release build works by accident. Cross a container
  boundary with values.

- RESTORED SYMMETRY. Two helpers that look like a pair and differ by one
  guard differ on purpose in many cases. They run on different input
  populations. Prove the guard is not load-bearing with real input
  before you equalise.

- A CLEANUP THAT NOW RUNS TWICE, or before its last use, on a path that
  used to return early.

## The proof, and what counts as one

The baseline is the empirical gate, not the proof. The proof is the
case analysis you write. Every terminal branch of the old function has
a partner in the new one with the same precondition and postcondition.
Every branch of the new one maps back. The precondition is the
conjunction of the predicates on the path in. The postcondition is the
writes and the return along it.

A branch with no partner is a divergence. State read or written on one
side only is a divergence. An extraction is proven when you inline it
back. A captured-by-value lambda over a mutated variable is a
divergence.

Where a function is too large to hold, cut it at landmarks: a top-level
loop, an opcode dispatch, a phase comment. Prove each block over its own
reads and writes, and compose. Never declare equivalence on partial
coverage. An unproven leaf gets a written caveat, not a pass.

Under RIGOROUS: one commit per function, the gate between commits, no
amend, no squash until asked. On a parity failure, `git restore .` and
REDO the proof. If you patch until the gate passes, then you bury a
one-line bug under three lines of compensation. Every five to ten
commits re-read the cumulative diff. A renamed helper called from a
function committed three commits ago is how a mistake propagates.

## What the pass is not

Not a correctness audit: note a bug, fix it in its own commit. Not an
optimisation: if the shaped form is slower, revert and record the
exception. Not a rename pass, a comment pass, a test pass or a file
move. A commit that converts, renames three variables and fixes a bug
cannot be reviewed or reverted.

## Checklist

- [ ] Tree clean, baseline pinned, gate broken once on purpose
- [ ] Every construct classified against the catalog before the edit
- [ ] Steps 1 to 8 in order, 6 and 7 to a fixed point
- [ ] Every surviving flag named in the catalog's KEEP list
- [ ] A/B identical on the baseline, pinned as a test where feasible
- [ ] One bug found means the whole refactor hunted for its shape
- [ ] Under RIGOROUS: per-function commits, gate between each, proof written

## Take a long function apart by its state first, then one pure function a
commit

These steps apply to a function far past the signs. Each commit builds
and passes the gate.

1. Map it first, in `./tmp`. Cut the body into segments. For each
   local, list the segments that write it and the segments that read
   it. Mark each wait, and list each path that no test names.
2. Write a test for each such path before any move. The tests are a
   commit of their own, green on the old code. Plant a fault for each
   class of fault,
   and see each test fail.
3. Give each name one meaning. Then group ALL the locals, constants
   too, into plain structs by the segments that use them. Move no
   function in this step.
4. Move one pure function per commit, the most gain for the least risk
   first. The function takes the structs as parameters and returns a
   result, and a table test reaches it with no session.
5. Read the small functions together. Merge two that are one. Rename
   one whose name says how and not what.
6. Expect a second pass. Once the structs stand, more parts show, and
   the second pass costs less than the first.

The rules of step 4:

- Leave each wait, the clock, a lock and the log in the long function.
  A small function gives back the value that the log line prints.
- Pass a struct that grows as `inout`. A copy per item is quadratic.
- Build nothing per item that is the same for every item.
- More than five parameters means a struct is missing. Make it in its
  own commit.
- A chain after a loop that computes again what the loop knew: let the
  loop keep the answer as a value.
- After three failed tries at purity, leave the part and say so.

Leave four kinds of function alone:

- a flat dispatch
- a table of data
- a function that a planned step deletes
- a function whose test needs a model.

The proofs, before the refactor counts:

- A gate that runs THROUGH the function. Ask which gate does.
- A rate check of a hot loop, as interleaved pairs, not one run.
- A planted fault through the `Edit` tool, restored from git.

Give one function to a helper per brief. Start a fresh helper after
about two functions, because the context of the first one fills.

A report gives the lines and the count before and after, and each part
that stayed with its reason. A note that the code contradicts is a
finding, reported apart from the move.

**Why:** one function of 494 lines with a count of 173 went to 156
lines and 46. That took about 45 commits, and its tests of parts went
from 3 to 43. Four
more functions shrank by half or more, and the behaviour stayed.

- Two locals shadowed two others of the same name. A moved line read
  the wrong one, and the compiler said nothing.
- The first gate named for the proof never ran the function.
- One extraction built a list for each token, and the loop got 8
  percent slower. Rate pairs found it. After the repair the loop was 6
  percent faster than before.
- The first structs missed a group of eight constants, so a struct came
  in the middle of step 4.
- The first pass took the function from 494 to 212 lines. Only then
  did seven more parts show, and a second pass took it to 156.
- 9 planted faults made 12 tests fail, and one plant passed. A check
  was missing, and only the plant showed it.

- [ ] Was the map made, with every local grouped?
- [ ] Did each path get a test before the first move?
- [ ] Did each commit build and pass, with one pure function each?
- [ ] Did a gate run through the function, with a rate pair for a hot
      loop?
