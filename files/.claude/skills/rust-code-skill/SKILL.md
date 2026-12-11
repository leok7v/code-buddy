---
name: rust-code-skill
description: "Rust: functions over structs and enums, a trait with two
  implementations, one exit. Use before you write or edit Rust."
---

# rust-code-skill

<!-- generated 2026-12-10, origin commit 1cc0fe4 -->

Read this file whole before you write or edit Rust. The file is one skill of
the discipline in `AGENT.md`. The file is generated, and its home is
`github.com/leok7v/code-buddy`. Do not edit the file here.

## Rust in this discipline, as functions over structs and enums with one exit

These rules apply to every Rust source you write or edit. The HARD
rules of `code-skill` apply first: one exit, no control-flow flag,
no added comment, pure functions over structs. Match the neighbours in
an existing file. The layout defaults below are for a greenfield file
only. The formatter of Rust decides the layout.

Write free functions over structs and enums. An `impl` block is for a
constructor and for the methods that read the value. Take `&T` when the
function reads and return the new value when the function changes it.
Take `&mut T` only when the value is the state the code exists to
change. No `static mut`, and no global behind a lock for convenience.

An interface is a trait with no default method body that holds logic.
Add one when two implementations exist, or when a test needs the second
one. Prefer an enum with a `match` when the set of cases is closed.

One exit per function. A mid-function `return` is an early exit, and so
is a `?` in the middle of logic that does more work after it.

## One exit in Rust

`let result = match ...` or `if let` over a mid-function `return`
and `?` spread through the logic. Iterator adapters
(`.filter().map().sum()`) over manual flag-loops. No `unwrap()` in
library code. Propagate at the boundary.

A function that is one chain of fallible steps and nothing else may end
each step with `?`. Such a body is a dispatch: no work follows a step
that fails. The forbidden form does real work between the exits.

## Errors and logs

- A `Result` with a typed error enum at a boundary. Wrap the cause
  through `Error::source`, never a string of it.
- Rust: `tracing`, or `log` for a small project.

- [ ] Free functions over structs and enums, no global mutable state?
- [ ] Is each trait one with two implementations or a test double?
- [ ] No `unwrap()` in library code, no mid-function `return`?
