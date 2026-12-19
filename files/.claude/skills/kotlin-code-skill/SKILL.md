---
name: kotlin-code-skill
description: "Kotlin: data classes and top-level functions, an interface
  before any open class, one exit through expressions, Compose and the view
  model as thin layers, and one function written wrong and right. Use before
  you write or edit Kotlin."
---

# kotlin-code-skill

<!-- generated 2026-12-18, origin commit 02d6fc0 -->

Read this file whole before you write or edit Kotlin. The file is one skill of
the discipline in `AGENT.md`. The file is generated, and its home is
`github.com/leok7v/code-buddy`. Do not edit the file here.

## Kotlin in this discipline, as data classes, top-level functions and one exit
through expressions

These rules apply to every Kotlin source you write or edit. The HARD
rules of `code-skill` apply first: one exit, no control-flow flag,
no added comment, no copy, pure functions over structs. Match the
neighbours in an existing file. The layout defaults below are for a
greenfield file only.

Data is a `data class`, an `enum class` or a `sealed interface`, with
`val` fields. The behaviour is a top-level function that takes the
data as a parameter and returns the result. A `class` is for state
that the design needs: a buffer, a cache, a view model. Never write
`open class` or `abstract class` for a type you own. A base class of
the framework is the one exception.

An interface is an `interface` with no default method body that holds
logic. Add one when two types implement it, or when a test needs the
second one.

One exit per function. `if`, `when` and `try` are expressions in
Kotlin, so the result of a branch is the value of the function. A
`return` before the last line is an early exit. So are `?: return`,
`return@label`, `break` and `continue`. Name every lambda parameter.
The implicit `it` is forbidden.

## An interface and a data class

```kotlin
interface Sink {
    fun write(bytes: ByteArray): Int
}

data class FileSink(val file: File) : Sink {
    override fun write(bytes: ByteArray): Int {
        file.appendBytes(bytes)
        return bytes.size
    }
}

fun writeText(text: String, sink: Sink): Int =
    sink.write(text.toByteArray())
```

`writeText` is a top-level function over the interface. A test passes
a class that appends to a list. No `open class`, no inheritance and no
mock library is involved.

## The idioms

Copy these idioms. Do not reinvent them:

```kotlin
// when as the value (NOT when with a return in each arm)
fun icon(kind: Kind): String = when (kind) {
    Kind.TextSize -> "format_size"
    Kind.Input -> "keyboard"
}

// a nullable chain as the value (NOT ?: return)
fun digitAt(value: String, cursor: Int): Char? =
    value.getOrNull(cursor)?.takeIf { char -> char.isDigit() }

// try as the value, with the narrowest catch
fun parsed(text: String): Int? =
    try {
        text.trim().toInt()
    } catch (fault: NumberFormatException) {
        null
    }

// a search (NOT a loop with break and a found flag)
val known = table.firstOrNull { entry -> entry.id == id }

// a skip (NOT continue, NOT return@forEach)
lines.filter { line -> line.isNotBlank() }
    .forEach { line -> sink.write(line.toByteArray()) }

// WRONG - elvis with return, and an early return
fun label(item: Item?): String {
    val id = item?.id ?: return "default"
    if (id.isEmpty()) return "empty"
    return "ID is $id"
}

// RIGHT - one when, one exit
fun label(item: Item?): String {
    val id = item?.id
    return when {
        id == null -> "default"
        id.isEmpty() -> "empty"
        else -> "ID is $id"
    }
}
```

- 4-space indent. 79 columns. The names follow the Kotlin coding
  conventions.

- No implicit `it`. Name every lambda parameter:
  `{ value -> ... }`, `{ key, value -> ... }`.

- A function with one expression takes the `=` form. A function with
  statements ends with one `return`, of a `val` or of a `when`.

- A loop that stops before its end puts the stop in its condition:
  `while (found == null && next != null)`. Prefer `firstOrNull`, `any`,
  `all` and `takeWhile` to a loop with a flag.

- `?.let { value -> ... }` is for one use of a value that can be
  null. Do not chain `let`, `also`, `apply` and `run` to hide a
  sequence of statements.

- No `!!`. A value that cannot be null gets a type that says so. A
  value that can be null gets a branch.

- `lateinit` is for a field that the framework fills. Do not use it to
  skip a constructor parameter.

- A top-level function is the default. An extension function is for a
  type you do not own: `fun String.slug(): String`. Do not move the
  methods of a type you own into extension functions in other files.

- No `companion object` as a name space. A constant is a top-level
  `const val`, or a `val` of the `object` that owns it.

- `val` over `var`. A `var` in a function is a result that the code
  builds in steps. A `var done = false` that only the exit reads is a
  control-flow flag: extract a helper named for what it finds.

- No `// region` comment and no KDoc block that restates a signature.
  The comment rule of `comment-skill` applies to KDoc too.

- Coroutines: a `suspend` function has one exit too. Start a coroutine
  in a scope that the owner cancels. Never use `GlobalScope`.

- A dependency is a line of the version catalog and a line of the
  build file. Both need a report to Human first, per `build-skill`.

## Errors and logs

- An expected failure is a nullable result or a `sealed interface` of
  results. An exception is for a failure the caller cannot plan for.
  Do not throw an exception to leave a sequence early.

- An invariant is `require` for an argument, `check` for a state and
  `error()` for a branch that cannot occur. Never use `assert()` on
  Android, because the runtime does not run it.

- Catch the narrowest type. Never write `catch (e: Exception)` with an
  empty body, and never `runCatching` to silence a failure.

- Log through the logger of the project. Never `println` in feature
  code.

## Compose and the view model

The framework demands base classes: an activity, a view model, a node
of a modifier. Keep each one thin. A base class of the framework holds
state and forwards to functions that a unit test on the JVM reaches
with no Android runtime.

- A composable reads state and calls the view model. The logic of a
  key, an edit or a layout calculation is a top-level function with
  no Compose type in its signature.

- Extract a modifier chain into a named function only when it occurs
  at two call sites or more and is visual only. A chain with
  `pointerInput` or `clickable` stays inline.

- `remember` for a value that survives recomposition,
  `rememberSaveable` for local view state, the view model for the
  state of the screen.

- One `LaunchedEffect` writes one state. Two effects that write the
  same state cancel each other.

## The same discipline in Kotlin

A different idiom, an identical discipline. Both versions behave the
same on every input.

WRONG - `?: return`, three returns, the implicit `it`, a `// region`,
an extension on a type the project owns, a narration comment against
the signature, a single-line `if` that is too long:

```kotlin
// region Lookup

// Returns the symbol for a tab, or a default. Changed for issue #88
// to fall back to "circle" instead of a crash on unknown tabs.
fun Tab?.sym(): String {
    val t = this ?: return "circle"
    if (t.isCustom) return t.customSymbols.firstOrNull { it.isValid }?.name ?: "star"
    val known = table.firstOrNull { it.id == t.id } ?: return "circle"
    return known.symbol
}

// endregion
```

RIGHT - it applies every rule:

- one exit, a `when` that is the value of the function
- a branch for null, and no `?: return`
- named lambda parameters
- a top-level function, with no `// region` and no extension
- no comment: the name and the branches say it.

```kotlin
fun symbol(tab: Tab?): String = when {
    tab == null -> "circle"
    tab.isCustom ->
        tab.customSymbols.firstOrNull { candidate ->
            candidate.isValid
        }?.name ?: "star"
    else ->
        table.firstOrNull { entry -> entry.id == tab.id }?.symbol
            ?: "circle"
}
```

The Kotlin-specific points:

- Removal of the early exits: the two `?: return` and the early
  `if ... return` become three arms of one `when`. Each arm is a
  value, so no arm needs a `return`.

- No `it`: `{ it.isValid }` and `{ it.id == t.id }` get named
  parameters, `{ candidate -> candidate.isValid }` and
  `{ entry -> entry.id == tab.id }`.

- The compiler knows that `tab` is not null after the first arm. No
  `!!` and no second name for the same value is needed.

- The function takes the tab as a parameter. An extension on `Tab?`
  hid the test for null inside the receiver.

**Why:**

- The origin had no Kotlin skill. An agent in a Kotlin project on
  Android wrote one from the Swift skill before its first edit. That
  skill held on five fixes and one refactor: a `?: return@collect`
  became a pure function with five unit tests.

- That skill permitted the implicit `it` in a one-line lambda. The
  Swift skill forbids its twin, the closure shorthand. One rule for
  both languages is easier to hold than an exception for one.

- [ ] Zero mid-function `return`, zero `?: return`, zero `return@label`,
      zero `break`, zero `continue`, zero `it`, zero `!!`?
- [ ] Is each new type a `data class`, an `enum class`, a
      `sealed interface` or an `object`, and does each `class` hold
      state that the design needs?
- [ ] Is each `interface` one with two implementations or a test
      double?
- [ ] Does a unit test on the JVM reach the logic, with no Android
      runtime?
- [ ] Is every new dependency reported to Human first?
