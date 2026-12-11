---
type: Rule
title: The project lexicon, one term with one meaning, for this repo only
description: Every term this repo uses with a special meaning, the phrases
  it rejects for that meaning, and the identifier or file that implements
  it. term_lint.py reads this table with the one in notes-skill.md.
generated: { by: <who>, at: <ISO time> }
---

Use the word in the `term` column. Do not use a phrase from the `not`
column for that meaning. A row lands in the same commit as the code
that gives an idea a name, and when Human corrects a word. The `code`
column names the identifier or file that implements the term, or says
"no code yet". `python3 .soul/term_lint.py --root . seed` ranks the
identifier words of the covered sources that no row names.

| term | meaning | not | code |
|---|---|---|---|
