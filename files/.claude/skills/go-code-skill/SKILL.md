---
name: go-code-skill
description: "Go: functions over structs, with the error as the one exit. Use
  before you write or edit Go."
---

# go-code-skill

<!-- generated 2026-12-11, origin commit 1626a0d -->

Read this file whole before you write or edit Go. The file is one skill of the
discipline in `AGENT.md`. The file is generated, and its home is
`github.com/leok7v/code-buddy`. Do not edit the file here.

## Go in this discipline, as functions over structs with the error as the one
exit

These rules apply to every Go source you write or edit. The HARD rules
of `code-skill` apply first: one exit, no control-flow flag, no
added comment, pure functions over structs. Match the neighbours in an
existing file. The layout defaults below are for a greenfield file
only. The formatter of Go decides the layout, tabs and all.

Write functions over structs. A method is a function whose first
parameter is the receiver, so keep the receiver a plain struct. Do not
imitate inheritance with an embedded struct whose methods a wrapper
replaces. Do not add a package-level variable that a function changes.

An interface is small and is declared where a caller needs it. Add one
when two implementations exist, or when a test needs the second one.

One exit per function. The `if err != nil { return err }` ladder is a
run of early exits. The error value is state in scope, so piggyback on
it: each step runs when `err == nil`, and one `return` ends the
function.

## The error is the post-condition

```go
func load(path string) (config, error) {
	var out config
	data, err := os.ReadFile(path)
	if err == nil {
		err = json.Unmarshal(data, &out)
	}
	if err != nil {
		err = fmt.Errorf("load %s: %w", path, err)
	}
	return out, err
}
```

`err` is not a control-flow flag. `err` is the second return value,
and the caller reads it. A function with more than three such steps does
too much: decompose, and let each helper return its own error.

## Errors and logs

- Go: errors are values, `fmt.Errorf("...: %w", err)`. A check at every
  call that can fail. Sentinel errors (`var ErrNotFound = errors.New(...)`).
- Go: `log/slog`, `zap` or `zerolog`, with structured fields.

- [ ] One `return` per function, with the error as the carrier?
- [ ] Is each interface small, declared at the caller, with two
      implementations or a test double?
- [ ] Every error wrapped with what the function did, through `%w`?
