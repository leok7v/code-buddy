---
name: js-code-skill
description: "JavaScript and TypeScript: functions over plain objects, an
  interface before any class, one exit. Use before you write or edit
  JavaScript or TypeScript."
---

# js-code-skill

<!-- generated 2026-12-11, origin commit 6449347 -->

Read this file whole before you write or edit JavaScript or TypeScript. The
file is one skill of the discipline in `AGENT.md`. The file is generated, and
its home is `github.com/leok7v/code-buddy`. Do not edit the file here.

## JavaScript and TypeScript in this discipline, as functions over plain
objects

These rules apply to every JavaScript and TypeScript source you write
or edit. The HARD rules of `code-skill` apply first: one exit, no
control-flow flag, no added comment, pure functions over structs. Match
the neighbours in an existing file. The layout defaults below are for a
greenfield file only.

Write exported functions over plain objects. Describe the object with a
`type` or an `interface`. Do not write a class hierarchy. A function
takes its state as a parameter and does not read it from `this`. Do not
add a module-level `let` that a function changes.

An interface is a TypeScript `interface` with no implementation. An
object literal or a function that returns one implements it.
Inheritance is for a domain error under `Error` and for a base class
that a framework demands.

One exit per function: a `const result`, not an early `return` or a
`continue`.

## An interface and an object

```ts
export interface Sink {
  write(data: Uint8Array): number;
}

export function memorySink(chunks: Uint8Array[]): Sink {
  return {
    write: (data) => {
      chunks.push(data);
      return data.length;
    },
  };
}

export function writeText(sink: Sink, text: string): number {
  return sink.write(new TextEncoder().encode(text));
}
```

`memorySink` is the test double and a real implementation at once. No
class is written, and no `this` is read.

## One exit in JavaScript and TypeScript

a `const result` single exit over an early
`return` or `continue`. Named callback parameters over one-letter
`x => ...` arrow functions. `for...of` over index arithmetic. Ternary,
`??` and `?.` instead of guard clauses. No `any` without a
justification.

## Greenfield defaults

- Prefer TypeScript. No `any` without a comment that justifies it.
- Named exports. `export default` only where a framework demands it
  (Next.js pages).
- `async`/`await` over `.then()` chains.
- `const` by default. `let` only for a real reassignment. No `var`.
- 2-space indent unless the project says otherwise.
- camelCase for variables and functions, PascalCase for types and
  components.
- Narrow structural types over deep class hierarchies.
- Single exit applies: limit early `return` and `continue`. The
  expression style (ternary, `??`, `?.`) replaces them in many cases.

## Errors and logs

- TypeScript: subclass `Error` for a domain error. Result or Either at a
  boundary. Never `catch (_) { /* ignore */ }`.
- TypeScript: the project's logger (`pino`, `winston`, `bunyan`) or the
  framework's.

- [ ] Exported functions over plain objects, no class hierarchy, no
      `this` in new code?
- [ ] One `return` per function, at the end?
- [ ] No `any` without its reason, named exports, `const` by default?
