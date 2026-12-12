---
name: cpp-code-skill
description: "C++: free functions and structs, a pure interface before any
  base class, and what is left out. Use before you write or edit C++."
---

# cpp-code-skill

<!-- generated 2026-12-11, origin commit 9ed1a77 -->

Read this file whole before you write or edit C++. The file is one skill of the
discipline in `AGENT.md`. The file is generated, and its home is
`github.com/leok7v/code-buddy`. Do not edit the file here.

## C++ in this discipline, as free functions and structs with a pure interface

These rules apply to every C++ source you write or edit. The HARD rules
of `code-skill` apply first: one exit, no control-flow flag, no
added comment, pure functions over structs. Match the neighbours in an
existing file. The layout defaults below are for a greenfield file
only.

Read `c-code-skill` first. Its layout applies to C++ unchanged: the
names, the fixed-width integers, the pointer spacing, the header
guards, the asserts.

Prefer a free function over a class. The data is a `struct` with public
fields. A member function is for a constructor, a destructor and an
operator the standard library expects. RAII for cleanup is fine and
replaces `goto cleanup`.

An interface is a struct of pure virtual functions and a virtual
destructor, with no field and no function body. An implementation is
`final`. Do not write a base class that carries state or a function
body. Do not inherit from two classes unless both are pure interfaces.

Left out: template metaprogramming, SFINAE, deep inheritance, operator
overloading beyond what the standard library expects.

## A pure interface

```cpp
struct sink {
    virtual ~sink() = default;
    virtual int32_t write(const uint8_t * data, int32_t count) = 0;
};

struct file_sink final : sink {
    FILE * file = nullptr;
    int32_t write(const uint8_t * data, int32_t count) override {
        return (int32_t)fwrite(data, 1, (size_t)count, file);
    }
};

int32_t write_text(sink & out, const std::string & text) {
    return out.write((const uint8_t *)text.data(), (int32_t)text.size());
}
```

`write_text` is a free function over the interface. A v-table exists
here because two sinks exist. With one sink, `write_text` takes the
`FILE *` and the interface is not written.

## One exit in C++

no `goto`, one `return`, RAII over manual cleanup.
`std::optional` / `std::expected` over sentinel-plus-flag.
`std::any_of` / `find_if` over flag-loops. No template metaprogramming.

## Errors and logs

- C++: `std::expected` or `std::optional` across a stable boundary.
  Exceptions inside one TU, never across `extern "C"`.
- Log through a project `trace()` or `log()` macro over `vfprintf` or
  `os_log`.
- `std::vector` and `std::string` are fine where the file uses them.

- [ ] Is each new type a `struct` with public fields and free functions
      over it?
- [ ] Is each base type a pure interface, and each implementation
      `final`?
- [ ] One `return` per function, no flag, cleanup through a destructor?
