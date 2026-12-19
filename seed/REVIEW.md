# REVIEW.md

Checks for a code review of this repo, beside the correctness bugs.
Make each check on the whole change, by reading. Quote the line.

## Report as important

- A guard, an error path or a test that the change deletes, and that no
  new code replaces.
- A changed function whose callers were not changed with it: another
  precondition, another result, another order.
- A value that must agree in two files, with nothing that fails when
  the two differ.
- A block that copies another block of the repo, under the same names
  or under new names. Name both places.

## Report as nit

- A function with more than one exit: a `return` before its last line,
  a `break`, a `continue`, a `goto`, or a guard that returns. A body
  that is one `switch` whose arms each return is permitted.
- A local flag whose only reader is the exit of a loop or a function.
- An added comment line that `notes/feedback/comments-of-human.md` does
  not hold.
- A new base class with state, or an interface with one implementation
  and no test double.
- A new dependency that the description of the change does not name.
- A source that changed while a sentence of its concept under
  `notes/files/` is now false. Quote the sentence.

## Do not report

- Anything in `AGENT.md`, `.soul/`, `.githooks/` and the skills under
  `.claude/skills/`. Another repo writes them.
- `notes/log.md`. A hook writes it.
- A missing comment or a missing doc comment. The text belongs in
  `notes/`, not in the source.
- An early exit in lines that the change does not touch.
