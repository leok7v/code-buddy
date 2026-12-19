---
name: comment-skill
description: "The comment rule and its gate: zero added comment lines, the
  three questions, what survives and where it goes. Use before you write a
  comment or move one to the bundle."
---

# comment-skill

<!-- generated 2026-12-19, origin commit 19219c3 -->

Read this file whole before you write a comment or move one to the bundle. The
file is one skill of the discipline in `AGENT.md`. The file is generated, and
its home is `github.com/leok7v/code-buddy`. Do not edit the file here.

## Delete the comment, or move it to the bundle, and comment_lint decides

Zero added comment lines, attended or unattended. The gate is
`python3 .soul/comment_lint.py --root .` at exit 0
before you declare any source edit done.

The gate fails on any added
comment line (`MAX_ADDED = 0`), a block comment and a KDoc or a Javadoc
line too. The gate also fails on a block over 4 lines, a ratio over 25
percent, or a narration marker. The markers include "measured", "used
to", "previously", "instead of the old", "this session" and "the
sweep". A fault is yours to clear: delete the comment, write the prose
as a concept, rerun. Never raise `MAX_ADDED`, and never stop to ask
about a fault.

Three questions per comment, in order. Can a fluent reader read it off
the code? Delete it. Is it the story of how the code got here? The
story is a concept, and in many cases it already is one. Is it an
invariant, a named external bug, or a contract the types do not carry?

Such a survivor becomes a concept bound to the file. Name it in your
report. Human decides in daylight whether it should have been two
lines of source. A better name beats a comment. The cold-reader test: a
comment that only lands if the reader lived through the change ("was",
"now", "replacing", "no longer") is narration. Delete it.

A value that must agree across two files is a seam defect, not a
comment. The repairs, in order: delete the duplicate, derive one from
the other, put both behind one accessor, make a gate fail on a
mismatch.

Human can order a comment line. Advise against the line one time, in
one sentence: a comment enforces nothing, and the concept holds the
text. If Human still wants the line, write it. First put each line in
a fenced block of `notes/feedback/comments-of-human.md`, exactly as
the source carries it. The gate does not count an added comment line
that the concept holds. NEVER put a line there that Human did not
order.

## Default: no comment

Code that shows its own intent needs no comment. A comment is debt: it
rots, it misleads once it is stale, and someone maintains it forever.
Write one ONLY when a fluent reader cannot recover the INTENT or a
constraint from the code. A fluent reader reads code well and is not a
beginner. If you are in doubt, leave it out. A comment that earns its
place is a few words on one line.

Before you write one, make it unnecessary. In almost every case a
comment is a failed rename or a failed decomposition. Name the value,
split the function, and the sentence has nothing left to say.

One rename of a list deleted a five-line paragraph. The rename was also
the bug fix: the list held entries that the old name no longer
described. Delete speculative machinery instead of a comment on it. An
unmeasured alternative kept "in case" is dead code plus prose.

## The cold-reader test

Write every comment for a reader who meets this code for the FIRST
time. That reader never saw the version it replaced and never watched
you write it. The edit is vivid to you and invisible to that reader. A
comment that contrasts the code with a prior state narrates DEVELOPMENT
HISTORY, which is in git. Examples: "replacing the bare ...", "was a
status bar", "now lives here", "used to prepend". More: "instead of
the old W", "moved from X", "no longer needs Y".

Ask: does this help a future engineer understand the code AS IT STANDS?
If not, delete it. Then ask whether the comment is needed at all.

## Forbidden

You MUST NOT write a comment that:

- Describes WHAT the next line does. The line already says it.

- Narrates the change ("changed X to Y", "now also handles Z",
  "refactored to use W", "removed the old loop").

- Contrasts the code with what it replaced ("was Y", "used to Z", "now
  does W"). State only what IS.

- References the task, PR, issue, ticket, prior bug or conversation.
  Examples: "added for the upload flow", "fixes #123", "per review
  feedback", "as discussed", "previously this used a mutex".

- Restates a well-named identifier (`// increment counter` over
  `counter += 1`).

- Apologises for the code (`// hack - fix later`, `// not ideal but`).

- Documents a trivial getter or setter with a paragraph.

- States, even in WHY form, what a fluent reader sees. Example: "// two
  distinct phrases so they never match" over a loop that plainly retries
  until the two differ. Obvious intent is not a WHY.

- Tells how the line was arrived at: the experiment that settled a
  constant, the A/B table, the refuted hypothesis, "TEMPORARY, FOR THE
  <thing> TEST". Also why a value is 64 and not 4, when the reason is a
  measurement session. Source is not a lab notebook.

- Says "keep this in step with X" across files (see the seam section).

- Is a file header. What a file is FOR is one `File` concept in the
  bundle, not a preamble every reader scrolls past.

The tell: a comment that says "the test", "we measured", "this session"
or "was", or that names an experiment, is narration. The diff and the
commit message record what changed and why NOW. A concept records what
was learned. The comment is only for what the code IS.

## What survives, and where it goes

Three kinds of comment pass the test:

- An invariant or constraint a reader cannot derive from the names.
- A workaround for a named external bug.
- A unit, ownership, lifetime or concurrency contract that the types do
  not carry.

Nothing else. Rationale, measurements, what was tried and rejected, and
why the design is what it is are KNOWLEDGE, not source. They go in the
project's bundle, typed, bound to the file through `sources:`, and
checked for staleness. A reader who wants them finds them there. No
other reader pays for them.

A survivor also goes to the bundle, as a concept with the source file
in `sources:`. `MAX_ADDED = 0` admits no added comment line, attended
or not. Name the diverted survivor in your report. Human decides
whether it belongs in the source as one or two lines. A comment line
lands only on the order of Human, per the section below.

A measured number that justifies a line ("128 buys 98 percent of the
win") goes in the concept with its conditions. If Human lands it as a
comment, then the comment carries the number as a fact, never the
session.

Placement, when a comment lands: one blank line between a function's
comment and its signature. If you do not put the gap there, then the
comment reads as the first line of the body.

## A comment that Human orders

The source is Human's. When Human asks for a comment in the source,
the gate must not stand against Human. Do these steps in order.

1. Advise against the line one time, in one sentence. Say that the
   concept of the file holds the text. Say that a comment goes stale
   and no gate reads it. Do not repeat the advice.

2. If Human still wants the comment, write
   `notes/feedback/comments-of-human.md`, a `Feedback` concept. Each
   order is one entry: the date, the source, and the comment lines in
   a fenced block, exactly as the source carries them.

3. Add the lines to the source and run the gate.

When Human names a place and gives no words, the words are yours.
Keep each comment to one or two lines, and show the lines in the
reply. A line that changes later needs its new text in the concept
first. The limits on a block, on the ratio and on narration do not
apply to such a line.

The entry is the record of the order. A line there with no order of
Human behind it is a false record. Never add one to pass the gate.

## A seam beats a comment

A value that must agree across two files is a design defect. A comment
in each file is the wrong repair, because a comment enforces nothing.
The repairs, in order: delete the duplicate, derive one value from the
other, put both behind one accessor, make a gate fail on a mismatch.
Only then write the comment. The incident is in the Why
below: one definition on the host, and the comment had nothing left to
say.

## Examples

WRONG, every line is noise:
```python
# Increment counter
counter += 1
# Loop over items
for item in items:
    # Process each one
    handle(item)
```

RIGHT, the code says it:
```python
counter += 1
for item in items:
    handle(item)
```

RIGHT, a WHY a reader cannot derive:
```c
// libfoo returns the size in *bytes*, not elements, despite the name
// `count`. Verified empirically; their header docs lie.
size_t n_elems = foo_count(h) / sizeof(elem_t);
```

**Why:**

- A batch of comments narrated the experiments behind the lines. A
  comment explains a non-obvious choice. The experiment, the A/B and
  the refuted hypothesis belong in the bundle.

- One change added 82 comment lines against 161 of code. One paragraph
  narrated a measurement already in the bundle. One comment restated a
  validation the code performed in plain sight. The rule and the
  feedback were both in force and were broken anyway. A check that runs
  is worth more than a rule that is read, so the gate exists.

- A row count in a GPU kernel and its twin in the host code had to
  agree, one a multiple of the other. A mismatch made the grid skip
  output rows, with no crash and no gate that failed. The repair was a
  function constant. The host sets the value when it builds the
  pipeline, and the kernel reads it at compile time for the unroll.
  llama.cpp sets its kernel constants the same way. A comment in each
  file was the wrong repair, and a simpler seam the right one.

- The gate's message once ended "Raise MAX_ADDED only when Human has
  approved the comment". It stalled an overnight run at 3am on a
  comment, not on the experiment. The rule is hard: no approval, no
  interaction, the prose goes to `notes/` and is consulted later.

- In one project Human asked for five short comment lines in a
  source. The gate failed on the five lines and named no remedy. With
  the hook on, git refused the commit of the person who owns the
  source.

- The gate read only lines that start with `//`. A KDoc block of 7
  lines passed it with 0 faults.

- The gate is mutation-checked: five narrating lines appended to a
  source file produced five faults and exit 1
  (a-gate-that-cannot-fail-has-not-passed).

**How to apply:** three questions per comment, in order.

1. Can a fluent reader read it off the code? DELETE it. This question
   catches the most and the subtlest. A sentence that restates what the
   lines below do is noise even when every word is true.

2. Is it the story of how the code got here: a measurement, an A/B, a
   prior value, an experiment? It belongs in `notes/`, where in many cases
   it already is. Move it. Never duplicate it.

3. What survives is an invariant, a named external bug, or a contract
   the types do not carry. Write it as a concept and name it in the
   report.

Then CONSULT what you wrote: `grep -rl <basename> notes/` before you
touch a file. Prose diverted at 3am is worthless unless the session that
needs it reads it back.

- [ ] `comment_lint.py --root .` at exit 0 before the edit is declared
      done?
- [ ] Did you try to DELETE each comment by a rename or a decomposition
      first?
- [ ] Zero WHAT-comments, zero narration, zero task/PR/issue/history,
      zero rationale, zero file header, zero "keep in step with"?
- [ ] Each survivor written as a concept and named in the report?
- [ ] Each comment line that Human ordered is in
      `notes/feedback/comments-of-human.md`, and no other line is?
