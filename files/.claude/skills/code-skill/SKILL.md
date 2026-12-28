---
name: code-skill
description: "The cardinal rules of code in full: single exit, no
  control-flow flag, pure functions over structs, layout, tests, error
  handling and logging. Use before the first source edit of a session, in any
  language."
---

# code-skill

<!-- generated 2026-12-27, origin commit b73183d -->

Read this file whole before the first source edit of a session, in any
language. The file is one skill of the discipline in `AGENT.md`. The file is
generated, and its home is `github.com/leok7v/code-buddy`. Do not edit the file
here.

## Cardinal rules

## The build is confirmed before the test

The full rule, with the pipe that breaks the chain, is in
`build-skill` (build).

## Let lizard say what to decompose

Run `lizard` over what you changed. No warning does not end the step.
List the 5 functions with the highest complexity, and read each one:

    lizard --csv <paths> | sort -t, -k2 -nr | head -5

Write `python3 -m lizard` when the program is not on the PATH. When the
tool is absent, ask Human one time for a yes to install it. The line is
`pipx install lizard`. With a no, set `lizard off` in `notes.conf`, and
the session start asks no more. No gate refuses a commit for a count.

The tool reports the cyclomatic
complexity, the length and the parameter count of each function, and
warns on the ones out of band. Those warnings are not thresholds to
satisfy. No number makes a function good. A function that you rewrite
only to lower the count, with its responsibilities still mixed, is worse
than the original, whose count was true.

Read each warning and decide whether that function has ONE
responsibility or several. Split where it has several. A function you
cannot name in a few words does more than one thing, whatever it
scores. Two more signs are in
coding-philosophy: more than 3 levels
of nesting, and more than 50 lines of body. Each is a reason to look,
not a limit to meet.

One project of 156 functions had no warning at the default limits. The
list of the highest counts led to two functions at 11, and three loops
in them were one helper.

## When you cannot satisfy a rule

The case is rare but real: some C state machines, FFI bridges, hot
inner loops. Try three decompositions first. "I tried for 30 seconds and gave
up" does not count. Then:

1. STOP. Do not write the version that breaks the rule, with or without
   an apologetic comment. Do not defer it to "a later pass".

2. Report: "I considered N decompositions, each had problem X." Be
   concrete.

3. Human decides: accept the exception, or capture the missing nuance in
   the rule itself, in the origin first. Do not assume Human accepts
   the exception.

In an unattended run, leave that function unconverted and name it in
the wrap-up report. The goal does not change without Human
(ask-and-report).

## Pre-save self-check

Tick every box before you declare an edit done. If any answer is wrong,
FIX IT before you save. Do not save first and patch later.

- [ ] Can a reader at each closing `}` compute the return value from
      the locals?

- [ ] ZERO of: mid-function `return`, `guard ... else { return }`,
      `goto`, `break` out of a loop, `continue` mid-loop, `throw`
      mid-sequence?

- [ ] No `bool ok` / `int rc` / `done` flag whose only reader is the
      exit?

- [ ] Did you try to DELETE each comment by a rename or a decomposition
      first?

- [ ] Is every survivor an invariant, a named external bug, or a
      contract the types do not carry? Is each written as a concept?
      Zero WHAT-comments, zero change-narration, zero task/PR/issue/history?

- [ ] Cold-reader test: zero "replacing / was / used-to / now /
      instead-of" contrasts with a past state?

- [ ] Explanation (comment, commit, chat) sized to the change, not an
      essay?

- [ ] Matched the file's naming, braces, indent, alignment and comment
      density?

- [ ] Build confirmed before anything ran against it (chained with
      `&&`, unpiped)?

- [ ] No new dependency added without a report to Human?

- [ ] Pure functions over structs? No base class with state, and every
      interface one with two implementations or a test double?

- [ ] Over 50 lines or 3 levels of nesting: did you decide, by
      responsibility, whether to decompose?

- [ ] `lizard` run over the change, and every warning either decomposed
      or kept on purpose?

- [ ] No body that copies another one, under the same names or new
      ones? `dup_lint.py` at exit 0?

## Single entry, single exit, and no flag that shadows state in scope

HARD. These two rules apply on every source edit, in every language.
coding-philosophy says why.
converting-legacy-code-to-the-discipline
brings old code under them.

One entry, one exit per function. In a function body you MUST
NOT use a `return` before the end or a `guard ... else { return }`.
You MUST NOT use `goto`, a `break` that leaves a loop, or `continue`.
You MUST make the return value computable at the closing `}` from the
local variables. Validation and failure paths are NOT exempt, in C as
in Swift. `break` inside a `switch` case is switch grammar and stays.

The rule covers every function-shaped thing: a computed property
getter, a switch-based mapping, a platform-conditional value, a test.

The dispatch exception: a body that is one top-level `if/else-if/else`
or `switch`, where each terminal arm returns its own value. Each arm is
a self-contained command, no work happens after an arm decides, and the
reader sees every outcome at one indent level. The forbidden form is
the early exit that interrupts real work:
`if (err) return -1; do_more_real_work();`.

No control-flow flag. A local boolean or status int whose ONLY
reader is the exit (`bool ok`, `int rc`, `done`) is a `goto` in data.
The lazy shape has three parts: a `bool ok = true` at the top, a
mutation on failure inside the body, and `return ok ? 0 : -1` at the
bottom. Do not write that shape.

Piggyback: find the state in scope that encodes the post-condition. A
loop counter, a pointer, an allocated handle, a buffer position, an
out-parameter. In almost every case the function already has it. If it
has no such state, then the SHAPE is wrong: decompose, do not flag. A
boolean assigned ONCE from state in scope is fine. The forbidden thing
is a flag MUTATED across branches to track control flow.

A loop body is one command applied to each element. "Skip this one"
goes before the loop: filter the iterable. Or wrap the body in
`if (predicate) { ... }`, so the loop visibly does nothing on a skipped
element. "Stop here" goes into the `while` predicate, or into a small
helper whose return value says when to stop.

## Piggyback recipes

- A loop that accumulates a count: `count == expected` is the
  post-condition.
- A pointer walk: `node != NULL` at the exit separates found from ran
  out.
- A buffer fill: `a.count == n && n < a.capacity` IS the success bit.
- A parser: position at end with no error sentinel set is success.
- A function that returns a handle or a non-zero size: the return value
  IS the success bit.
- An out-parameter: the caller checks `*out != NULL` or
  `out->count > 0`.

If none of these exists, the function shape is wrong. Four repairs come
before a flag. Extract a helper whose return value carries the answer.
Reshape the loop so its exit condition is the post-condition. Push the
decision up to the caller, who has a more meaningful "now what" in many
cases. Combine two micro-operations so their joint state is the answer.

The acquire, use, release pattern (one allocation, several operations,
one cleanup) is the one place where a guarded trailing block can be the
cleanest shape. Even there the flag is a last resort. Ask first whether
the allocated handle itself can play the flag's role.

## Forbidden patterns, with the repair

F1. An early exit (any language). WRONG:
```c
int load(...) {
    if (!a) return -1;
    do_more_real_work();
    return 0;
}
```

F2. `guard ... else { return }` (Swift). WRONG, then RIGHT:
```swift
func parse(_ s: String?) -> Int {
    guard let s = s else { return -1 }
    return Int(s) ?? -1
}
```

```swift
func parse(_ s: String?) -> Int {
    var result = -1
    if let s = s, let n = Int(s) { result = n }
    return result
}
```

F3. `break` or `continue` to leave a loop. WRONG, then RIGHT:
```c
for (int i = 0; i < n; i++) {
    if (a[i] == target) { found = 1; break; }
}
```

```c
int i = 0;
while (i < n && a[i] != target) i++;
// post: i == n  -> not found
// post: i <  n  -> found at i
```

F4. A control-flow flag. WRONG, then RIGHT:
```c
bool ok = true;
if (!load_a()) ok = false;
if (!load_b()) ok = false;
return ok ? 0 : -1;
```

```c
return (load_a() && load_b()) ? 0 : -1;
```

F5. `goto` of any kind is forbidden. Replace the C idiom `goto cleanup`
with a helper, or restructure the loop so the cleanup falls out of the
shape.

## The worked examples, per language

The same function two ways, WRONG and RIGHT, is in the skill of each
language: the C example in `c-code-skill`, the Swift example in
`swift-code-skill`. Learn the SHAPE there before you edit that
language. The discipline is language-independent. Only the construct
that breaks it changes, and each skill names the construct.

Java, C#, Kotlin and every language with named functions, conditionals
and loops take the same transfer. The Swift idioms are the closest
analogue for code with types and protocols, the C idioms for procedural
code.

**Why:** Dijkstra (1968) and Hoare (1969) argued it. Their words are in
coding-philosophy. The `bool ok` flag is
the canonical letter-not-spirit failure. It satisfies "single exit" in
syntax and rebuilds the `goto` graph in data.

**How to apply:** before you write a status flag, name the post-condition
you want at the exit. Ask whether the variables in scope already express
it. If yes, shape the body so a reader reads it off them. Invent new
state only when the state in scope cannot express the post-condition.
Treat each such case as a small design failure worth a second look.
Simple functions deserve hard thought too.

- [ ] Can a reader at each closing `}` compute the return value from
      the locals?
- [ ] ZERO of: mid-function `return`, `guard ... else { return }`,
      `goto`, `break` out of a loop, `continue` mid-loop, `throw`
      mid-sequence?
- [ ] No `bool ok` / `int rc` / `done` flag whose only reader is the
      exit?
- [ ] Every helper named for the sub-result it produces?

## NEVER copy code and edit the copy; extract the shared part, then call it
from both places

HARD. NEVER copy a function, a block or a body and then edit the copy.
A copy is two bodies where one belongs. The two bodies drift, and a
fix in one never reaches the other.

These rules apply before you write code modeled on code that exists.
Examples are a new engine beside an old one, a second kernel, a second
test, and a second branch that does what the first does.

1. Find the model first. Grep for the names of the calls the model
   makes, in every file, before you write a line.
2. Extract the shared part into one function, named for the result it
   produces. Use a protocol, a pure interface or a struct of function
   pointers when the two places differ in their types.
3. Convert the model to call it, in its own commit, with the tests of
   the model before and after.
4. Write the new code as a call of the shared function. Only what
   differs stays in the new place.

The second copy is the trigger, not the third. "Match the neighbours"
is about style. The rule never permits a copy of a neighbour's body.

The gate is `python3 .soul/dup_lint.py --root .`. The pre-commit hook
runs it with `--staged`. The gate fails when 5 added lines repeat 5
lines in another place. The gate also fails when 8 added lines repeat
8 lines with only the names and the numbers changed.

A fault is yours to clear: extract, then rerun. Do not reword, reorder
or rename the copy to pass the gate. A reworded copy is the copy
still, and the next reader pays for it.

A cut from one place and a paste into another is a move, and the gate
passes it. Code in the tree that repeated before your edit does not
fail your commit. When your edit touches such a pair, extract it in
its own commit first.

## What the gate counts

A line counts when it holds a word or a number and is not a comment,
an import or a preprocessor line. A line that ends in a comma, an item
of a list, counts for the same text and not for the same shape. A run
needs 3 different lines or more in its mode. So a list of fields of
one type is data, not a copy of shapes. Every line of the run must be an
added line. Only a source that git tracks counts, so `./tmp` never
does.

## The shapes that extract well

- Several engines with one park, one save, one bookmark: a protocol
  for what differs, and the frame written once over it.
- Two kernels with one prologue: one inline function that both call.
- Two wrappers that bind buffers and dispatch: one function over a
  list of the buffers.
- Two tests with one arrange block: one helper that builds the
  subject.

**Why:**

- A session wrote the park of a new engine as a copy of the park of
  another engine, with the fields renamed. The copy repeated the write
  and the read of the live ring slot, the pool lengths and the attach
  loop. Human caught it in review. The same session held three more
  sibling copies of earlier code.

- No rule and no gate looked across files. `lizard` measures one
  function, and "match the neighbours" pushed toward the copy.

- A replay of the gate over the last 30 commits of that project found
  copies in 5 of them. The copies were an engine block in 4 files,
  kernel bodies and test blocks of 9 lines. A plant of the park copy
  gave 3 faults, and the tree without it gave 0.

**How to apply:** before the first line of a new function, ask which
existing function it resembles. If one does, the first commit is the
extraction, and the new function is the second commit.

- [ ] Was the model found by a grep before the new code?
- [ ] Is the shared part one function, called from both places?
- [ ] Was the model converted in its own commit, with its tests before
      and after?
- [ ] `dup_lint.py` at exit 0, with no copy reworded to pass?

## Shape the boundary of a module before you add to it

HARD. Shape the boundary before you add to it. Move the seam, pack the
values again, and make the third special case one general part. The
rule has four parts.

1. A seam can move up, down or across. Code can go to the upper layer,
   to the lower layer, or to another module of the same dispatch. Move
   it when the boundary gets smaller or its callers get simpler, and at
   no other time. A move has a price, a full gate or a new proof. So ask
   first whether the contract gets shorter. When the contract gets
   longer, the seam was in the better place before.
2. The values that cross can be packed again. Three packs serve well:
   - a new kind of value in a call that exists
   - a struct in place of five parameters
   - one ordered stream in place of several callbacks.
3. An experiment can hold a copy under a boundary, in its own worktree.
   The commit that settles the idea lifts the shared part. A near copy
   that lands before that gets a line in the task list, with the step
   that removes it.
4. The third special case of a small piece of code is the sign to
   change the boundary. Put one general part above, with one arm for
   each case.

Part 4 does not change the rule of the second copy. That rule counts a
copied body, and its trigger stays the second copy. A capability that a
sibling needs still goes above the seam at its second use. Part 4
counts special cases in an interface: a parameter, a flag or a call for
one case alone. When both apply, extract the copied body first. Then
count the cases that are left.

A frozen copy of code from another repo is no seam of this repo. The
boundary rule skips it, and a check that the copy equals its origin
stands beside the gate.

A base that is trusted and not checked is a boundary too. Examples are
a skipped test, an expected failure and a function that a proof takes
as true. Count such things. The count has a budget of its own, and a
rise of it needs the word of Human, not only a line in a commit.

The gate is `python3 .soul/shape_lint.py --root . check`, and the hook
runs it before each commit. A count over its budget fails. Take the use
back. Or run `record` in that commit, and name the change on a `Shape:`
line of the message.

NO HACKING: a special case at a boundary that makes one caller work is
a hack. A commit that adds a new kind or a new field to a boundary
names each one in its message. A count of calls does not see them.

**Why:** the evidence is one night of work in one project.

- Tests reached into the pools of an engine. One read call with kinds
  took their place, and two later questions added no call.
- A source stood one folder too low. Its move up removed 8 uses that
  went up.
- A protocol was made of the storage of three engines. A split into a
  general part and a storage part let a fourth engine conform.
- Seven callbacks of a turn became one ordered stream of typed events.
- A stop flag had 15 places that cleared it. The stop became a value
  that a call carries, and no place clears it.

- A repo of proofs had 17 functions that it trusted and did not check.
  Each one is a belief with no proof, and the count of them is the
  boundary that matters there.

The rule is Human's, from a list of 2026-12-26. The wording and the
evidence came from the sessions of two projects.

- [ ] Before code that crosses a boundary, was each move weighed?
- [ ] Do the values that cross need a new pack?
- [ ] Is a third special case one general part above?
- [ ] Is each experiment copy lifted, or named in the task list?
- [ ] Does the commit message name each new kind and each new field?
- [ ] Did the count of trusted, unchecked things stay within its budget?

## A capability that a sibling needs goes above the seam, and only a measured
number stays with one family

These rules apply before the first line of new code in a source that
has siblings. A sibling is a source with the same role for another
family: another model, another platform, another backend.

Ask one question before you write: does a sibling need this
capability, or may it need it? If the answer is yes or not known, the
code goes ABOVE the seam, in the shared file. The family gives only
its part, as a step, a number or a kernel.

The mechanism goes above the seam. A number that was measured stays
with the family, or with the GPU it was measured on. "Specific" needs
its finding named. "Not known" goes above.

A request that names one family asks for the capability on every
family that can have it. Say the scope in one line before the code:
"all four engines", or "Qwen4 only, because of finding X". Human
corrects a wrong scope in one turn.

With siblings the second use is the trigger, not the third. The first
copy in a second family is the one to stop.

Two kinds of files stay apart on purpose. Platform twins declare the
same symbols, and a body that both need goes to the file with no
platform suffix. A reference and the thing it checks share no code: a
CPU oracle that calls the kernel it checks is no oracle.

## The sibling sets of a project

`notes.conf` names each set and the shared files above it, one line
each. A set is a list of files or globs, since one directory can hold
two families.

```
siblings.engine   src/a/EngineA.swift src/b/EngineB.swift
above.engine      src/base/Engine.swift src/base/Pool.swift
twin_suffix       -iOS.swift -macOS.swift
```

Before a read or an edit of a member, the hook prints its siblings.
The hook also prints each file above the seam, with the functions that
file already offers. Read that list before you write. A capability
written a second time has other names and another shape, so the copy
gate does not see it.

At a commit, the hook prints one line when the commit changes exactly
one member of a set and no file above the seam. The line asks whether
the capability is specific. Answer it in the commit message, with the
finding, or move the code.

## The File concept of a family file

Start the `File` concept of a family file with a short list, under
the words "Specific here". The list holds what only
this family has, each item with its measured reason. What is not on
the list belongs above the seam.

## When specific is right

- A layout that was measured faster or smaller for one family.
- One step that a family fuses for a measured gain.
- A cost that only one platform has, such as a copy on a phone with
  little free memory.

Each of these has a number on record. A line of code that is specific
with no number is a guess.

**Why:**

- Human caught the same habit five times in one day in one session. A
  park, a bench, a ladder probe and a count of memory were each written
  inside one model family. Each was a capability of every family.

- The tool of that project had 11 modes with the prefix of one family.

- The copy gate was silent each time. Of 36 helper names that stood in
  two or more engines, 6 were copies and 22 had a body of their own.
  The large repeats had no common name at all.

- A count written inside one family at 01:34 had a shared file one
  minute later, after one question of Human. A question before the
  first line is forgotten in a long task, so the commit asks it again.

- A request to make one family faster ended the right way once. The
  trigger was a shape of that family, and the fix went into a shared
  function.

- [ ] Was the question asked before the first line: does a sibling need
      this?
- [ ] Is the scope said in one line?
- [ ] Is each specific line backed by a finding?
- [ ] Did the commit print "one sibling only", and is it answered?

## Pure functions over structs, and an interface before any inheritance

Write a pure function over a struct, in every language. The data is a
struct with plain fields. The behaviour is a function that takes the
struct as a parameter and returns the result, or writes the result to
an out-parameter. A pure function reads its parameters and nothing
else: no global, no singleton, no hidden state of an object.

Keep each side effect in a thin outer function: a file, the network,
the clock, the screen. The outer function reads the world, calls the
pure functions and writes the world. The logic stays where a test
reaches it with no mock.

Use the OOP of a language as little as the language permits, down to
none. A language with v-tables does not need them for a simple case.

Four shapes, in the order of preference. First a free function. Then
a function over a struct. Then a value type whose few methods read only
its own fields. Last a type behind an interface.

Prefer an interface with no implementation to any kind of inheritance.
In Swift the interface is a protocol. In C++, and in a language like
it, the interface is a pure abstract interface. In C the interface is a
struct of function pointers. A struct that holds another struct
replaces a base class that carries state.

Inheritance of state or of behaviour is the last choice. A framework
or a language that demands a base class gets one, as thin as possible:
the subclass forwards to functions. Report every other use of
inheritance to Human, with the shape you rejected.

Add an interface when two implementations exist, or when a test needs
the second one. One implementation behind an interface is indirection
with no use.

## How the shape reads

A pure function is the smallest unit the single-exit rule describes.
Its pre-condition is over its parameters and its post-condition is over
its result. A method of an object with hidden state has a wider
pre-condition: every field of the object and of each base class. An
overridden method hides which body runs, so the reader cannot name the
post-condition at the call.

The signs that a design left the shape, each a reason to look:

- a function that reads or writes a file-scope variable
- a type whose methods call each other through mutable fields
- a base class with a method body that a subclass replaces
- a subclass that exists to change one value
- an interface with one implementation and no test double
- a test that needs a mock of a type the project owns.

The repairs, in order. Pass the state as a parameter. Return the new
value and let the caller store it. Split the type into a struct and the
functions over it. Replace the base class with an interface and a
struct that both implementations hold.

## State that is real

Some state is the subject of the code: a parser position, a cache, a
connection, a view model that a UI framework observes. Keep such state
in one struct with one owner. Pass the struct to the functions that
change it.

A function that changes its parameter says so in its
signature. In C the sign is a pointer that is not `const`. In Swift the
sign is `inout`. Elsewhere the function returns the new value.

**Why:** the reasons are the ones behind single exit, one level up.
A reader checks a pure function alone, from its signature and its body.
A test calls it with values and compares values. An agent that extends
it adds a parameter or a field, with no hierarchy to re-read. A change
in a base class changes every subclass, and the concept of each
subclass goes stale without a diff in its file.

**How to apply:** before you write a class, write the struct and the
function signatures first. If the signatures are enough, stop there.
Before you write a base class, write the interface and count its
implementations.

- [ ] Does each function read only its parameters?
- [ ] Is each side effect in an outer function, away from the logic?
- [ ] Is each interface a protocol, a pure interface or a struct of
      function pointers, with two implementations or a test double?
- [ ] Zero base classes with state or a method body, apart from the
      ones a framework demands? Each exception reported?

## Match the neighbours first, and the defaults for a greenfield file

Match the neighbours first. A file's local conventions outrank every
default below: naming, indent, brace style, alignment, import style,
comment density, error handling. Read approximately 30 lines around
your edit and conform. If the existing style breaks a default below,
follow the existing style and note the conflict in your report.
Foreign style stands out in a diff and makes a reviewer ask, every
time, whether the difference is intentional.

The defaults below are for a greenfield file only. The HARD rules are
not style: single-exit and
comments apply to the code you write in every
file. An existing break of them is converted by
converting-legacy-code-to-the-discipline
in its own commit, never inside another change. Keep existing comments that a
person wrote, and keep any vertical alignment that depends on them.
Never reformat for cosmetics in an unrelated change.

79 columns, hard, in every language and in prose. Wrap with the
operator at the END of the line, the continuation under the opening
token. Collapse a wrap that now fits. Align related assignments on `=`
when the file does, so a one-value change lights one cell in a
side-by-side diff.

No empty line inside a function body. Braces on every body. One blank
line between a function's leading comment and its signature.

Greenfield defaults in one line each. C: snake_case, `struct name`,
`int32_t`, `type * ptr`, asserts for invariants. Swift: no `guard`, no
`$0`, no `MARK:`, no extension fragments of a type you own, a result
variable over early returns. Python: PEP 8, `pathlib`, f-strings,
`for ... else` as the one sanctioned break. TypeScript: named exports,
no `any` without a reason. The full defaults of a language, with its
worked example, are in its skill (skills).

A language or a framework with no skill gets one, written by you.
Java on a server and C# on Windows are two such cases. Before the
first source in it, write `.claude/skills/<language>-code-skill/SKILL.md`
in the project. Follow the shape of the language skills that exist.
Derive each rule from `code-skill`, and do not take an idiom of the
language that breaks a HARD rule.

## A skill for a language that has none

The skills cover C, C++, Swift, Kotlin, Python, JavaScript and
TypeScript, Go and Rust. Every other language is yours to cover, in
the project, the first time the work enters it. Read the two nearest
language skills whole first. The C skill is nearest for procedural
code, and the Swift skill for code with types and protocols.

The file has the parts of those skills, in their order:

1. A frontmatter with `name` and `description`. The description says
   what the skill holds and when to use it, so the harness offers it.
2. When the skill applies, and that `code-skill` applies first.
3. The shape: data as a plain type, behaviour as a function over it,
   and the interface of that language with no implementation in it.
   One short example of an interface and one type that fits it.
4. One exit in that language: which construct is the early exit, and
   what replaces it. A `return` in the middle, a `break`, a `continue`,
   an exception used as a jump.
5. The greenfield layout: names, indent, the formatter of the language
   when it has one.
6. Errors and logs in the idiom of the language.
7. A checklist.

Take the conventions of the language where no HARD rule speaks. The
conventions are its names, its formatter, its package layout and its
test runner. Where an
idiom of the language breaks a HARD rule, the rule wins, and the skill
says which idiom and what stands in its place. A framework that
demands a base class or a lifecycle method gets a thin one that
forwards to functions.

The project owns the file, and a refresh does not touch it. Name the
new skill in your report. The origin takes it when it holds for every
project.

## Column limit

Set the project's formatter to 79. Wrap a log string or a `printf`
format that pushes past the limit. Wrap ONLY because the line exceeds
the limit. Collapse a wrap that now fits.

Put the operator at the END of the wrapped line, never at the start of
the next. A trailing `&&`, `||`, `+` or `,` signals more to come. Align
the continuation under the opening token:

```c
bool ready = is_open(h) && buffer_count(h) > 0 &&
             !is_draining(h);
```

## All languages

- No empty line inside a function body. Empty lines separate top-level
  declarations, and methods at type scope.
- One blank line between a function's leading comment and its
  signature, the one blank line permitted near a function.
- Braces on every body, even a single statement.
- Align related assignments and struct initializers on `=` when the
  file does. A one-value change then lights one cell of a diff.

## Tests, all languages

A test is a function. Its result variable is the assert chain, and its
post-condition at the closing brace is "this behavior holds".

- Arrange, Act, Assert in three visible blocks. Do not interleave them.

- Name by behavior, not by mechanism:
  ```
  test_user_search_returns_empty_when_no_match   # RIGHT
  test_userSearch_emptyArray                     # WRONG
  ```

- One logical assertion per test. Several lines that check facets of
  one outcome are fine. Unrelated facts are a split.

- Do not mock what you own. If you must, the design wants a smaller
  seam. Mock the external boundary: network, filesystem, clock, RNG.
  Prefer the real subject when it is cheap to build.

- A test is documentation: the name plus the body must say what the
  code does.

- A failing test stays red until it is fixed or deleted. A skip is
  dated debt, never silent.

## Error handling, all languages

An error carries the why, not only the that: which precondition, which
state, which sub-step.

- Validate at the boundary: user input, external API responses,
  deserialised wire data. Trust internal callers. A defensive check on
  validated input bloats the code and catches nothing.

- Do not catch and rethrow as a generic error. Wrap with the original as
  the cause: Java `cause`, Python `raise X from e`, Swift `underlying`,
  Rust `Error::source`.

- Do not swallow. A bare `try { ... } catch { }` is wrong in almost
  every case. Log, propagate, or convert to a sentinel the caller knows.

- Error modes are part of the API. Document them in the docstring or in
  the type: Swift `throws`, Rust `Result`, Go `error`, Python typed
  exceptions.

- Catch the narrowest type you can handle. Never `except Exception:`,
  `catch (Exception e)` or `catch err {}` without specific handling.

- At a system boundary an error becomes a user-facing message: no stack
  trace, raw query, internal path or framework vocabulary.

The line for each language is in its skill.

## Logging, all languages

Logs are the second-most-read artifact after the source. Treat them as
an interface.

- One logging mechanism per project. Bare `print`, `println`,
  `console.log` or `printf` in feature code is a fault.

- A scratch print is bracketed with a TODO comment and removed before
  the commit. The reviewer flags any unbracketed one.

- Levels, from fine to severe. TRACE: step by step, off in production.
  DEBUG: developer detail, off in production in most cases. INFO:
  lifecycle (started, stopped, request handled, retry succeeded).
  WARN: a recoverable problem the operator should notice. ERROR:
  unrecoverable, needs action.

- INFO is not the default. Most "I did a thing" lines are DEBUG.

- Never log a secret: token, password, API key, a request body with
  user data, raw PII. Log `user_id`, `request_id` or a hashed token
  prefix. Audit before the commit.

- Do not log and throw. The catcher logs once.

- Prefer structured key=value or JSON when logs go to a queryable
  backend (Loki, Datadog, Splunk, ELK). Free text is fine for a terminal
  and for tests. Never mix the two.

- A line says why: route, `user_id`, underlying code. "request failed"
  alone is dead weight.

The mechanism for each language is in its skill.

**How to apply:** read the function with its reach, skim 30 lines around
the edit, match what you see. Apply a default only where there is
nothing to match. When a rule pushes you toward deep nesting or a long
function, decompose by responsibility
(coding-philosophy).

## Why the discipline is what it is

Why: a block with one entry and one exit has a pre-condition at the
opening brace and a post-condition at the closing brace. Dijkstra
(1968) and Hoare (1969) argued it. Five early exits are 32 execution
prefixes to hold in mind. One exit is one. Code in this shape is what
the next agent can extend by one more branch, with no new reasoning
about the prior exits.

When the discipline fights you, decompose. The answer is never to relax
single exit. The function does too much. Extract a helper whose return
value is the next piece of state the outer function needs, and name it
for the sub-result it produces.

Four signs ask for a look, and none is a limit to meet. More than three
levels of indentation. More than 50 lines of body. A name with "and" in
it. A pull toward an early exit.

## The goal

Each small function is a tiny state problem: an input, a desired output,
and a body that is the most elegant transformation between them. The pre
and post-conditions are the spec. The body is the proof.

An estimate, not a measurement: code in this shape is 10x to 100x more
maintainable than the "do this, maybe break out, early return" style. A
reader understands it once, and an agent extends it with no hidden path
to re-route. The discipline costs seconds per function. Apply it on
every function, including the small ones, where it is cheapest and
where the habit forms.

The rules in single-exit and
project-style are not preferences of
layout. They are one stance on how to make code reasonable to read,
review, modify and check, without the whole file in your head. Read this
file until the rules feel obvious. An agent that follows them without
the reason produces the `bool ok` flag, which obeys the letter and
defeats the spirit.

## Pre and post-conditions are the whole game

Dijkstra's argument against `goto` (CACM, March 1968) was about the cost
of reasoning, not about taste:

> The unbridled use of the go to statement has as an immediate
> consequence that it becomes terribly hard to find a meaningful set
> of coordinates in which to describe the process progress.

A structured block has a clear pre-condition at the opening brace and a
clear post-condition at the closing brace. `goto` destroys that. Anyone
could have jumped into the middle, so the post-condition becomes
whatever is true after an unknowable subset of the surrounding code.
Hoare (1969) made the same intuition formal:

> An axiomatic basis for computer programming requires that each
> command have a known effect, expressible as a relation between
> pre- and post-states.

A block with one entry and one exit IS such a command. A block with
several exits is N commands that pretend to be one. The cost of
reasoning grows as a product, not a sum.

## Early exits are micro-gotos

A `return` in the middle, a `break`, a `continue`, a guard-return: each
is a hidden exit. Everything below it gets the implicit pre-condition
"the exit was not taken". A 50-line function with five early exits has
2^5 = 32 execution prefixes the reader must hold. The same function with
one exit has one.

## When the discipline fights you, decompose

Applied mechanically, the rules produce five levels of indentation and
80-line bodies. That shape is a different failure. The answer is never
to relax single exit. The function does too much, so extract a helper
whose return value is the next piece of state the outer function needs.

The signs, each a reason to look and not a limit to meet:

- more than three levels of indentation
- more than 50 lines of body
- the result variable mutated in branches that share no variables
- a loop body that does two things gated by a condition
- a name with "and" in it
- a local that one part of the body writes and a part three parts later
  reads
- a pull toward `break`, `continue` or an early exit because the shape
  is unwieldy.

Decomposition is creative work. A naive extraction moves indentation
and nothing else. A useful one finds a sub-computation that deserves a
name, and in many cases that name is reusable elsewhere. The question
"what do I call this helper?" exposes an abstraction two or three
functions share, so DRY improves as a side effect.

Name the helper for the sub-result it produces, not the action. If you
cannot name it cleanly, the cut is wrong. Try another.

A single-exit helper preserves pre and post reasoning across the
boundary. The outer reader treats the call as one atomic step. The inner
reader checks a small context alone. Helpers stay local (`static` in C,
`private` in Swift, file scope elsewhere) until a second caller appears.
Promotion to a public interface on the first caller's hope is a design
failure.

## Side-by-side diffs change how code looks

A side-by-side diff puts old and new in two columns. The eye moves
horizontally between matched lines, so matched lines must look as alike
as possible. Four consequences follow.

- Align related assignments on `=`, so a one-value change lights one
  cell.
- Keep the column limit of project-style,
  because each side has half a screen.
- No blank line inside a function body, because a blank line shifts the
  matched halves. The next function's blank line IS the section break.
- Keep one predictable shape (declare the result, mutate through
  `if/else`, return the result), so a diff touches one branch.

All four are about cognitive load during review, where bugs are
caught.

## Why this matters for agents

Agents (Claude Code, Codex, Gemini-CLI) write code that works. They are
less good at code that is easy to modify next month by a different agent
or a tired human. A function in the result-var, nested `if/else`, single
return shape takes another branch without new reasoning about prior
exits. A function with five early returns and three guards gets its
sixth branch in the wrong place. The rules look like formatting. They
are about reasoning.

## References

- Dijkstra, "Go To Statement Considered Harmful" (CACM, March 1968).
  Three pages. Read it.
- Hoare, "An Axiomatic Basis for Computer Programming" (CACM, October
  1969). The first three pages contain the intuition.
- dependency-discipline: the same
  argument one level up, for the code your users run.
