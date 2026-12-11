---
name: c-code-skill
description: "C: functions over structs, a struct of function pointers for an
  interface, the greenfield layout, and one function written wrong and right.
  Use before you write or edit C."
---

# c-code-skill

<!-- generated 2026-12-11, origin commit 97632b1 -->

Read this file whole before you write or edit C. The file is one skill of the
discipline in `AGENT.md`. The file is generated, and its home is
`github.com/leok7v/code-buddy`. Do not edit the file here.

## C in this discipline, as functions over structs with one exit each

These rules apply to every C source you write or edit. The HARD rules
of `code-skill` apply first: one exit, no control-flow flag, no
added comment, pure functions over structs. Match the neighbours in an
existing file. The layout defaults below are for a greenfield file
only.

A module is one header and one source file. The header holds the
struct definitions and the function declarations. Each function takes
the struct it works on as a parameter: `const struct name *` when the
function reads, `struct name *` when the function writes. A helper is
`static`. Do not add a file-scope mutable variable. Pass the state.

An interface is a struct of function pointers. Use one when two
implementations exist. Do not cast between a "base" struct and a
"derived" struct to imitate inheritance.

One exit per function, in C as in every language. `goto cleanup` is an
early exit. Replace it with a helper, or shape the function so the
cleanup falls out of the nesting.

## A struct of function pointers

The interface is a struct. Each member is a function pointer whose
first parameter is the state of the implementation. A constructor
function fills the struct. A caller holds the struct and never the
implementation.

```c
struct sink {
    void *  that;
    int32_t (* write)(void * that, const uint8_t * data, int32_t count);
    void    (* close)(void * that);
};

static int32_t file_write(void * that, const uint8_t * data,
                          int32_t count) {
    return (int32_t)fwrite(data, 1, (size_t)count, (FILE *)that);
}

static void file_close(void * that) { fclose((FILE *)that); }

struct sink file_sink(FILE * file) {
    return (struct sink){ .that  = file, .write = file_write,
                          .close = file_close };
}

int32_t sink_write_text(const struct sink * sink, const char * text) {
    return sink->write(sink->that, (const uint8_t *)text,
                       (int32_t)strlen(text));
}
```

A second implementation is a second pair of `static` functions and a
second constructor. No caller changes. A test passes a sink that writes
to a buffer.

## Greenfield layout

- snake_case for functions, types and variables. `g_` prefix for a
  file-scope mutable global.

- Fixed-width integers from `<stdint.h>` (`int32_t`, `int64_t`,
  `uint8_t`, `size_t`) wherever the precision matters. `<stdbool.h>`
  `bool`, `true`, `false` for a boolean. Never `int` as a bool. The one
  exception is `int` at a POSIX or C-stdlib boundary: a file descriptor,
  `argc`, the 0/-1 status return.

- 4-space indent. `*` with a space on BOTH sides in a declaration
  (`struct config_entry * entry`, `const char * text`, `long * out`). In
  a cast the `*` touches the type: `(char *)p`.

- Never `typedef` a struct. Write `struct config_entry { ... };` and
  `struct config_entry` at every use. The keyword is information and
  keeps the tag namespace honest. A typedef of a function pointer is a
  separate question.

- Header guards: `#pragma once` followed by `#ifndef NAME_H / #define
  NAME_H / #endif`, both. A header callable from C wraps its
  declarations in `#ifdef __cplusplus extern "C" { ... } #endif`. No
  exception crosses a C API boundary.

- Assert invariants liberally (`assert(count <= INT_MAX)`,
  `assert(0 <= from && from <= count)`). An assert documents the
  contract. Keep it. An assert is not input validation.

- A new collection-like type uses the
  `{ T* data; size_t count; size_t capacity }` layout, or `int` when
  the file does. One grow routine then serves all of them, and a cast
  to a type-erased `struct arr` stays valid. `std::vector` and
  `std::string` are fine where the file uses them.

- Zero-terminate a byte buffer that holds TEXT after a mutation
  (`a->data[n] = '\0'`). A buffer of token IDs, floats or opaque structs
  is NOT zero-terminated.

## Errors and logs

- C: error codes and sentinels (`-1`, `NULL`). `errno` only in a
  stdlib-style function. A named enum for internal codes.
- Log through a project `trace()` or `log()` macro over `vfprintf` or
  `os_log`. A bare `printf` in feature code is a fault.

## Worked example in C

The same function two ways, with identical behavior on every input. The
first breaks the discipline at every level. The second applies it. Learn
the SHAPE before you edit C, not isolated snippets.

WRONG - it breaks every rule that follows, in one place:

- single-exit: two early returns, `goto fail`, `break`
- the bool-ok flag
- comment discipline: WHAT-comments, an issue reference, dated
  change-narration, and no blank line before the signature
- C naming: a typedef'd PascalCase struct, abbreviations
- pointer spacing: `Type* x`, `Type *x`
- fixed-width types: `int`/`long`, and `int` used as a bool
- the 79-column limit: the long unwrapped `if`
- braces-always
- blank lines inside the body.

```c
typedef struct {
    char* name;
    int sz;
    int enabledFlag;
} ConfigEntry;

// Sums sizes of named, enabled entries into *out. Added for issue #214;
// on 2026-05-12 changed to fail on negative sizes after the corruption bug.
int computeNamedEnabledTotal(ConfigEntry* arr, int n, long *out) {
    if (arr == NULL) return -1;          // no array, bail out
    if (out == NULL) return -1;          // missing out pointer

    long total = 0;
    int ok = 1;

    for (int i = 0; i < n; i++) {
        if (arr[i].sz < 0) { ok = 0; break; }            // corrupt, stop
        if (arr[i].enabledFlag == 0) continue;           // skip disabled
        if (arr[i].name != NULL && arr[i].name[0] != '\0' && arr[i].sz > 0) total += arr[i].sz;  // add named
    }

    if (ok == 0) goto fail;
    *out = total;
    return 0;

fail:
    return -1;
}
```

RIGHT - it applies every rule:

- one exit
- no flag mutated for control flow
- no early return / continue / break / goto
- one WHY comment
- `struct foo` not typedef
- snake_case
- `type * out`
- long lines wrapped with the operator trailing
- braces everywhere
- aligned declarations
- no blank lines in the body.

```c
struct config_entry {
    char *  name;
    int32_t size;
    bool    enabled;
};

// A negative size marks a corrupt entry and invalidates the whole total.

int config_named_enabled_total(const struct config_entry * entries,
                               int32_t count, int64_t * out) {
    bool    valid = entries != NULL && out != NULL;
    int64_t total = 0;
    int32_t i     = 0;
    while (valid && i < count && entries[i].size >= 0) {
        bool countable = entries[i].enabled && entries[i].name != NULL &&
                         entries[i].name[0] != '\0' && entries[i].size > 0;
        if (countable) { total += entries[i].size; }
        i++;
    }
    bool complete = valid && i >= count;
    if (complete) { *out = total; }
    return complete ? 0 : -1;
}
```

How the RIGHT version applies the discipline, point by point:

- Single exit: the two early returns, the `goto fail` label and
  the `break` collapse into one bottom `return complete ? 0 : -1;`. The
  reader computes the value from `valid`, `i` and `count` at the brace.

- `continue` becomes "do not add this iteration": `if (countable)`.
  `break` becomes the loop predicate `entries[i].size >= 0`, which stops
  the scan at the first corrupt entry.

- No control-flow flag: the WRONG version keeps `ok` across the
  loop (init 1, set 0 on corrupt, read after). The RIGHT version deletes
  it, because the loop counter already carries that fact. `i >= count`
  is true IFF the scan reached the end with no corrupt entry. This
  piggyback is the core move of this file and of the conversion
  procedure.

- `valid`, `complete` and `countable` are each assigned ONCE from state
  in scope and then read. Such a boolean is the permitted idiom, not a
  flag mutated like `ok = 1; ...; ok = 0; ...; if (ok)`.

- Comments (comments): every WHAT-comment, the
  `#214` reference and the dated change-narration are deleted. One WHY
  survives, the corrupt-size invariant a reader cannot infer from names.
  A blank line separates it from the signature.

- Names (project-style for C): snake_case.
  `ConfigEntry` -> `config_entry`, `sz` -> `size`, `enabledFlag` ->
  `enabled`, `computeNamedEnabledTotal` -> `config_named_enabled_total`,
  `arr`/`n` -> `entries`/`count`. `struct config_entry` replaces the
  typedef.

- Types and spacing (project-style for C): `int32_t` and `int64_t` from
  `<stdint.h>`, `bool` from `<stdbool.h>`. The 0/-1 status return stays
  `int`, the documented POSIX exception. `*` has a space on both sides
  in a declaration. A cast `(char *)p` is the one place it touches the
  type.

- Layout (project-style for C, coding-philosophy): lines wrapped to 79
  with the operator at the END and the continuation under the opening
  token. Braces on every `if`. No blank line in the body. Declarations
  aligned on `=`, so a one-value change lights one cell of a diff.

- Two more of the cardinal-rules apply
  outside the body: the commit is one line and no dependency is added.

- [ ] Does each function take its state as a parameter, with `const`
      where the function only reads?
- [ ] One exit, no `goto`, no flag, in each function you wrote?
- [ ] `struct name` with no typedef, `int32_t` and `bool`, `type * ptr`?
- [ ] Is each interface a struct of function pointers with two
      implementations or a test double?
