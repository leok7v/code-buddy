---
name: dup-hunt-skill
description: "The hunt for copies over a whole tree and its history: run it,
  sort a real copy from data and boilerplate, extract one block per commit,
  read the savings. Use before you hunt the copies of a whole tree."
---

# dup-hunt-skill

<!-- generated 2026-12-11, origin commit 9ed1a77 -->

Read this file whole before you hunt the copies of a whole tree. The file is
one skill of the discipline in `AGENT.md`. The file is generated, and its home
is `github.com/leok7v/code-buddy`. Do not edit the file here.

## Hunt the copies of a whole tree, sort them, and extract one block per commit

These rules apply when you hunt the copies of a whole tree. `dup_lint.py`
guards one commit. The hunt finds what the tree held before the gate.

1. Make the directory hunt under the scratch of the repo, then run
   `python3 .soul/dup_hunt.py --root . > tmp/hunt/report.md`. Add
   `--suffix <.ext>` for one language and `--top <count>` for a longer
   table.
2. Read the report whole. Read the two places of each block you judge,
   whole, before the verdict.
3. Sort each block into one of three kinds, and write the kind beside
   it in your report.
4. Extract each real copy in its own commit, per
   one-body. Run the tests of both places before
   and after the extraction.
5. Report the savings table, with the blocks you extracted and the
   ones you left.

The three kinds:

- A real copy: two bodies that do one job. Extract it.
- Data: a table, a list of fields, a set of test vectors. Leave it, or
  make it one table that both places read.
- Boilerplate of the language or of a platform: a kernel signature, a
  file for each platform that the build demands. Leave it, and name the
  reason in one line.

Do not extract a block only because the tool lists it. Two places with
one text and two meanings stay apart. The test is the question: does a
fix in one place belong in the other?

## What the columns say

- `lines`: the length of the block in counted lines.
- `mode`: `same text`, or `same shape, new names`. A shape block under
  new names hides best from a reader.
- `lizard`: `yes` when `lizard -Eduplicate` found the block too, `no`
  when it did not, `?` when the tool is absent. A `no` is not a doubt.
  The two tools read differently, and `lizard` does not read a source
  held in a Swift string.
- `made by`: the commit that wrote most lines of the later place. The
  section after the table counts the blocks per commit.

## The savings table

The table counts, per area, the lines of the later places, once per
line. Each block costs 3 lines back for the shared function and its
calls. The tests stand apart from the sources, in rows of their own
and a total of their own. A copy in a test is cheaper to keep than a
copy in a source, so report the two totals apart.

The guess is a floor, because a copy under 5 lines of text or 8 lines
of shape is not a block. The guess is not a measurement.

**Why:** a session copied the park of one engine into another. The
hunt over that project found 470 blocks in its Swift, 279 in the
sources and 191 in the tests. Most of the largest came from its first
commit. The diff gate alone never sees the copies a tree held before
the gate existed.

- [ ] The report read whole, and both places of each judged block?
- [ ] Each block sorted as a real copy, data or boilerplate?
- [ ] Each extraction in its own commit, with the tests before and
      after?
- [ ] The savings table in the report, with what was left and why?
