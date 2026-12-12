---
name: swift-code-skill
description: "Swift: value types and protocols, no guard, the result-variable
  idioms, and one method written wrong and right. Use before you write or
  edit Swift."
---

# swift-code-skill

<!-- generated 2026-12-11, origin commit df8b2ed -->

Read this file whole before you write or edit Swift. The file is one skill of
the discipline in `AGENT.md`. The file is generated, and its home is
`github.com/leok7v/code-buddy`. Do not edit the file here.

## Swift in this discipline, as value types, protocols and one exit with no
guard

These rules apply to every Swift source you write or edit. The HARD
rules of `code-skill` apply first: one exit, no control-flow flag,
no added comment, pure functions over structs. Match the neighbours in
an existing file. The layout defaults below are for a greenfield file
only.

Value types by default: `struct` and `enum`. A function takes the value
as a parameter and returns the result. A `class` is for reference
semantics that the design needs, and it is `final`. Do not inherit from
a class you own. A framework base class is the one exception.

An interface is a protocol. Do not give the protocol a default
implementation that holds logic a type then overrides. Add a protocol
when two types conform, or when a test needs the second one.

`guard` is forbidden in this discipline. Restructure as a nested
`if let` over a result variable. Name every closure parameter. No
`MARK:` comment, and no in-file `extension` that fragments a type you
own.

## A protocol and a struct

```swift
protocol Sink {
    func write(_ data: Data) -> Int
}

struct FileSink: Sink {
    let handle: FileHandle
    func write(_ data: Data) -> Int {
        handle.write(data)
        return data.count
    }
}

func writeText(_ text: String, to sink: Sink) -> Int {
    return sink.write(Data(text.utf8))
}
```

`writeText` is a free function over the protocol. A test passes a
struct that appends to an array. No class, no inheritance and no mock
library is involved.

## The idioms

No early exit and no `guard let ... else { return }`. `guard` is
forbidden in this discipline. Restructure as a nested `if let` over a
result variable. Copy these idioms. Do not reinvent them:

```swift
// Switch into a result variable (NOT switch with returns)
var result: String = ""
switch self {
case .textSize:  result = "textformat.size"
case .input:     result = "keyboard"
}
return result

// Conditional compilation as var-reassignment, not let-by-branch
var base: CGFloat = 17
#if os(macOS)
base = 13
#endif
return base * scale

// Optional unwrap as nested if let into a result var
var result: DynamicTypeSize = .large
if systemTextSize {
    result = dynamicTypeSize
} else if !forcedTextSizeName.isEmpty {
    result = Fonts.sliderSizes.first(where: { size in
        "\(size)" == forcedTextSizeName
    }) ?? .large
}
return result

// WRONG - guard with return
func processItem(_ item: Item?) -> String {
    guard let id = item?.id else { return "default" }
    return "ID is \(id)"
}

// RIGHT - nested if let into a result var
func processItem(_ item: Item?) -> String {
    var result = "default"
    if let id = item?.id { result = "ID is \(id)" }
    return result
}
```

- 4-space indent. 79 columns.

- No closure shorthand (`$0`, `$1`). Name every parameter:
  `{ value in ... }`, `{ key, val in ... }`.

- No `MARK:` comment. Do not fragment a type you own into in-file
  `extension` blocks. Keep the methods in the main type body, with
  `#if os(...)` inline. A protocol conformance is a separate
  `extension` only when that is clearer.

- An extension of an Apple protocol you do not own is a different shape
  and is fine: `extension View { func pillBadge() -> some View { ... } }`,
  `extension String { var slug: String { ... } }`.

- SwiftUI: extract a view-modifier chain into a named modifier only when
  it appears at two or more call sites AND is purely visual. A chain
  that carries `.onTapGesture`, `.task` or `.onChange` stays inline.

- A one-statement `if` with no `else` goes on one line. So does a
  one-statement closure. NEVER collapse an `if/else` to one line:
  ```swift
  if newValue { forcedTextSizeName = "" }    // OK
  if newValue { q |= 1 } else { q &= ~1 }    // WRONG - multi-line
  ```

- Omit an external label with `_` when the type makes the purpose
  clear: `decode(_ data: Data)`, not `decode(data: Data)`.

- Preserve vertical alignment of assignments and struct initializers
  when it is present:
  ```swift
  self.id    = id
  self.label = label
  ```

- Value types (`struct`, `enum`) by default. A class only when
  reference semantics are needed.

- `@Observable` for a model type, `@AppStorage` for a persisted
  preference, `@State` for local view state.

- Log through the project's `trace(...)`. Never `print` in feature code.

- Minimize `#if os(...)` blocks. Prefer one platform helper over
  scattered conditionals.

- Prefer `let` over `var`. Prefer a small named helper over a
  `var done = false` flag.

- `Result` and `throws` only where the project already uses them. Do
  not introduce them where the pattern is result variable plus sentinel.

## Errors and logs

- Swift: `throws` with a typed enum for a recoverable error. `Result`
  to store or thread one. `Optional` for absence. Never `try?` to
  silence an error.
- Swift: `trace()` or `Logger` from `os.log`.

## The same discipline in Swift

A different idiom, an identical discipline. Both versions behave the
same on every input.

WRONG - `guard ... else { return }`, multiple returns, `$0` shorthand,
`// MARK:`, a type fragmented into an `extension`, a WHAT/issue/narration
comment jammed against the signature, an over-long single-line `if`:

```swift
extension IconResolver {

    // MARK: - Lookup

    // Returns the SF Symbol for a tab, or a default. Changed for issue
    // #88 to fall back to "circle" instead of crashing on unknown tabs.
    func sym(_ t: Tab?) -> String {
        guard let t = t else { return "circle" }
        if t.isCustom { return t.customSymbols.first(where: { $0.isValid })?.name ?? "star" }
        guard let known = Self.table.first(where: { $0.id == t.id }) else { return "circle" }
        return known.symbol
    }
}
```

RIGHT - it applies every rule:

- one exit via a `result` var defaulted to the fallback
- nested `if let`
- named closure params
- method in the main type body, no `MARK`, no `extension`
- one WHY comment with a blank line before the signature.

```swift
// Unknown tabs, and custom tabs with no valid symbol, fall back to a
// neutral glyph rather than crashing.

func symbol(_ tab: Tab?) -> String {
    var result = "circle"
    if let tab = tab {
        if tab.isCustom {
            let chosen = tab.customSymbols.first(where: { candidate in
                candidate.isValid
            })
            result = chosen?.name ?? "star"
        } else if let known = Self.table.first(where: { entry in
            entry.id == tab.id
        }) {
            result = known.symbol
        }
    }
    return result
}
```

The single-exit, no-flag, WHY-comment, blank-line and alignment points
carry over from the C example unchanged. The Swift-specific points:

- Guard removal: the two `guard let ... else { return }` and the early
  `if ... { return }` become a nested `if let` over `var result`.
  `result` starts as the `"circle"` fallback, so every path that is not
  handled already holds the right answer at the exit.

- No `$0`: `{ $0.isValid }` and `{ $0.id == t.id }` get named parameters,
  `{ candidate in candidate.isValid }` and
  `{ entry in entry.id == tab.id }`.

- No `MARK:`, no `extension` that fragments a type you own: the method
  is in the main type body.

- A one-statement `if` with no `else` goes on one line. An `if/else`
  NEVER does:
  ```swift
  if newValue { forcedName = "" }       // RIGHT: one statement, no else
  if on { q |= 1 } else { q &= ~1 }     // WRONG: if/else stays multi-line
  ```

- [ ] Zero `guard`, zero mid-function `return`, zero `$0`, zero `MARK:`?
- [ ] Is each new type a `struct` or an `enum`, and each `class` `final`
      with a reason for reference semantics?
- [ ] Is each abstraction a protocol with two conformers or a test
      double?
