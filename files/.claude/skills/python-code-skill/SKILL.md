---
name: python-code-skill
description: "Python: module functions and frozen dataclasses, a Protocol
  before any hierarchy, one exit. Use before you write or edit Python."
---

# python-code-skill

<!-- generated 2026-12-11, origin commit 6449347 -->

Read this file whole before you write or edit Python. The file is one skill of
the discipline in `AGENT.md`. The file is generated, and its home is
`github.com/leok7v/code-buddy`. Do not edit the file here.

## Python in this discipline, as module functions and frozen dataclasses

These rules apply to every Python source you write or edit. The HARD
rules of `code-skill` apply first: one exit, no control-flow flag,
no added comment, pure functions over structs. Match the neighbours in
an existing file. The layout defaults below are for a greenfield file
only.

Write module-level functions over `@dataclass` values. Make a dataclass
frozen unless the value is the state the code exists to change. Do not
write a class hierarchy. Do not add a module-level variable that a
function changes. Pass the state and return the new value.

An interface is a `Protocol` class from `typing`, with no body in its
methods. Inheritance is for an exception class under `Exception` and
for a base class that a framework demands. No metaclass, no stack of
decorators.

One exit per function: a result variable, not a mid-function `return`,
`break` or `continue`. `for...else` is the one sanctioned break with
meaning.

## A Protocol and a dataclass

```python
from dataclasses import dataclass
from typing import Protocol


class Sink(Protocol):
    def write(self, data: bytes) -> int: ...


@dataclass(frozen=True)
class FileSink:
    path: str

    def write(self, data: bytes) -> int:
        with open(self.path, "ab") as file:
            count = file.write(data)
        return count


def write_text(sink: Sink, text: str) -> int:
    return sink.write(text.encode())
```

`FileSink` names no base class. The type checker accepts it as a
`Sink` by its shape. A test passes any object with a `write` method.

## One exit in Python

a result variable over a mid-function `return`, `break` or
`continue`. `for...else` is the one sanctioned break-with-meaning.
`any()`, `all()` and comprehensions over flag-loops. Specific
exceptions, never a bare `except:`. Type hints on public functions.

## Greenfield defaults

- PEP 8, snake_case, 4-space indent.
- Type hints on public functions. `from __future__ import annotations`
  is fine.
- Plain functions and `@dataclass`. No metaclass trick, no stack of
  decorators.
- f-strings, not `%` or `.format()`. `pathlib.Path`, not `os.path`
  string work.
- Single exit in spirit. `for ... else` is the one canonical
  break-with-meaning.
- When the project configures ruff, black or mypy, defer to them.

## Errors and logs

- Python: specific exception classes under `Exception`, and
  `raise X from e`.
- Python: `logging.getLogger(__name__)` per module. Handlers configured
  at the entrypoint only.

- [ ] Module functions and dataclasses, no class hierarchy, no mutable
      module global?
- [ ] One `return` per function, at the end?
- [ ] Type hints on every public function?
