---
name: context-skill
description: "The context: reading by tier, a function with its reach before
  an edit, the watcher, notes read with the source, and how to save a
  transcript. Use on the first trigger in a repo, and when the watcher writes
  a mark."
---

# context-skill

<!-- generated 2026-12-27, origin commit 1ccc0d2 -->

Read this file whole on the first trigger in a repo, and when the watcher
writes a mark. The file is one skill of the discipline in `AGENT.md`. The file
is generated, and its home is `github.com/leok7v/code-buddy`. Do not edit the
file here.

## What a session does on the trigger, and what the hook prints

## The watcher's lines

The watcher writes a line once each past 50, 75, 90, 95 and 99
percent, and once on a compaction, which it reads from
`isCompactSummary`. The hook writes the same mark lines, and the
SessionStart hook speaks for the compaction. A line
with nothing to do gets no prose. The harness compacts on its own near
967K of a 1M window. The 95 percent mark is the last chance to choose
what to read.

## Why the newest summary, and only that one

The summary the harness writes at a compaction is made in one pass
over a full window, and keeps conclusions. The `summary.md` of the
segment was written by the session itself, with the whole context, for
the reader who comes next. That file is at most 60 lines. The summary
before it describes work that the notes and the task list hold by now,
so `transcripts-search-skill` reaches it when a question needs it.

## The SessionStart hook

The project's `.claude/settings.json`, a seed-once stub of the
installer, registers a SessionStart hook with no matcher, so it runs on
startup, clear, resume and compact. The hook runs
`.soul/session_start.py`: four prints.

After a compaction the hook also deletes the record of what the session
read. Until the session reads `AGENT.md` again, `notes_for.py` refuses
each `Edit` and each `Write` in the project, apart from `./tmp`.

A second entry, on `UserPromptSubmit`, prints one line with each
message of Human: the length of a reply.

The first is one line that names the three files to read whole:
`AGENT.md`, `SOUL.md` and `.soul/skills.md`. The second is the brief of
`notes/tasks.md`: per open task the heading, the `Status:`, `Waits on:`
and `Next step:` lines. The third is the last 12 lines of
`tmp/STATE.md`, or one line that says the file is absent on this host.
The fourth names the newest `summary.md` under `.transcripts/`, when
one exists.

WARNING: the harness moves a hook print over about 10 KB to a file and
shows a 2 KB preview. A 17.6 KB print showed one and a half tasks
(measured 2026-10-21). Keep the print under 5 KB.

The rule stands when the hook does not run: steps 2 to 6 are the
session's duty, hook or no hook. The hook `bin/suggest` in
`~/.claude/settings.json` (matcher startup) keeps its role. Both run.

**Why:** a session went on with an edit and a commit straight after a
compaction, and read `AGENT.md` after them. The summary of the harness
says to resume directly. The record of the reads also outlived the
compaction, so no refusal came back.

A watcher that expired each 30 minutes got a reply each time. Three of
the replies repeated one open question.

A headless run did its work in one minute and then sat for
half an hour. Its watcher was a `Monitor`, and the run could not end
while the watcher ran. A session in a fresh install found that the
tool has no option that keeps a monitor for good. The watcher ends at
its timeout and needs a new start.

The harness ends a monitor at 30 minutes at the most. An orchestrator
started its watcher again about 20 times a day, each a turn of noise.
The hook needs no start and costs 24 ms a call, measured 2026-12-27
on a 1M transcript of 130K tokens.

A `/clear` emptied 32 tasks that lived only in one machine's
session store, and the bundle named them by number and nothing else.

## Read by tier on the trigger, against a tokens-per-file table

TIER 1, on the trigger, whole, one file per `Read`, before any task
work: `AGENT.md`, `.soul/skills.md`, `notes/index.md`, and the seam
files this file lists.
Of a source over 500 lines read its `File` concept and its outline, not
the file, per `context-skill`.

Then every concept `grep -rl <basename> notes/` returns for the files the
task names. The cost is about a tenth of the window. Do not trim it or
sample it. Do not delegate it to a subagent that returns a summary.

TIER 2, the moment the task enters a layer. Read the `File` concept and
the outline of each of its files. Read every `Constraint` whose
`sources:` names one of them. TIER 3, when a call site or an edit lands
in a heavy module. Read each function the task enters with its reach,
and the test that gates it.

## Tier 1: the project's seam files

Source, the project's seam files: <!-- the project lists them here -->.
The test that a file belongs has two parts. Every task crosses it, and
a bug in it lived in a contract between two files that both looked
right alone. Read a file of up to 500 lines with the Read tool, whole,
one per call. Of a longer one read the concept and the outline.

Then read `notes/tasks.md`, and `tmp/STATE.md` when it exists. Re-create
every open task in the harness task list, the number first in the
subject (`AGENT.md`, the trigger).

## Tier 2: when the task enters the layer

Must-know detail, by layer. The moment a task names a file in a layer,
read its concept, its outline and those of its layer-mates. The
project's layers: <!-- the project lists its layers and their files
here -->. Every `notes/constraints/` concept whose `sources:` names a
file in the layer belongs to that layer.

## Tier 3: when a call site or an edit lands in the file

The heavy self-contained modules behind stable seams, each gated by its
own tests. Nothing here is read on the trigger. An edit, a debug
session or a line of reasoning can reach a call into one of them. Read
the function it enters then, with its reach. Go on into the module as the
contract demands, and read the test that gates it. The seam rule holds
inside a module.

`notes/findings/`, `notes/decisions/`, `notes/references/` and `notes/files/`
are tier 3. Read only what `grep -rl` returns for a file in hand, or a
link followed from a concept already read.

## Measure, then update the table

The tokens a Read costs are the context growth it caused, not its byte
size. Swift and Metal run 2.4 to 2.6 chars of Read output per token,
under the 3.5 that prose gets. The Read tool's cap of 25K tokens per
call refuses a 1100-line Metal chunk. After the tier 1 reads, while the
transcript still holds them one per turn:

    python3 .soul/ctx_cost.py --root . measure <transcript.jsonl>
    python3 .soul/ctx_cost.py --root . update <transcript.jsonl>

`measure` prints every whole-file Read that was the sole tool call of
its turn, with its delta and chars per token. `update` rewrites the
block below, or the file `tokens_doc` in `notes.conf` names. A measured
count wins over an estimate, and the tier column is preserved by path.
A file the table has never seen lands in tier 3 marked `?` until
someone places it. A Read issued in a parallel batch shares one usage
record with its siblings and is not attributed. Read tier 1 in sequence
and the measurement comes free.

The transcript path is `~/.claude/projects/<cwd>/<session>.jsonl`,
the same file the context watcher reads. In `<cwd>` each character
that is no letter and no digit is a `-`, on Windows too.

**Why:** a flat "read the core source"
list, written when the directories were a third of their size, read
809K into a 1M window on 2026-09-04. The task then ran in the 19
percent that was left, the state the tier 1 read exists to prevent. The
read of a function and its reach happens when the task gets there, which
is when its invariants are the ones in play.

## Tokens per file

<!-- tokens-per-file: generated by scripts/ctx_cost.py -->

Run `ctx_cost.py --root . update` against the project to fill this in.

<!-- /tokens-per-file -->

## Read what a change reaches, and watch your own context

HARD. Before you edit a function, your context holds the whole function
and its REACH. The reach is five things, each one complete:

- every data definition the function touches
- every function it calls
- every function that calls it
- every function that writes the same state
- the type that holds it, with its fields.

A source of up to 500 lines: read the file whole, then
`python3 .soul/reach.py --root . read --elsewhere <function>` for the
reach in other files.

A longer source: do not read it whole. Read its `File` concept. Run
`python3 .soul/reach.py --root . outline <file> [<word>]` to find the
functions. Then run
`python3 .soul/reach.py --root . read <function>...` with every function
you will change in one call, and read each page.

Look at each line under NOT PRINTED. Read the ones your change reaches.

The rule is recursive. When the contract of a function changes, do the
same for each of its callers. The contract is the parameters, the
result, the side effects and the order of the calls. When the change is
not clear yet, go one level deeper. When the contract holds, stop.

A new data definition, or a change of one, needs the reach of each
function that uses it. Before you add a field, a struct or a flag, name
the state that exists. Ask what would have to be wrong with it for the
new state to be needed.

A line from a `grep` locates a symbol and never justifies an edit. A
function from a summary, or from before a compaction, is not in the
context. A concept, a config and any other file that is no source is
still read whole before an edit.

## What the script cannot see

`reach.py` matches names over the spans that `lizard` finds. Three
things stay unseen:

- a call through a function pointer or a protocol
- a name that is built at run time
- a contract with no name, such as the order of the buffers of a GPU
  kernel.

The `File` concept and the constraints hold those. So the notes come
before the reach. A call can go through a protocol, a trait or a
pointer. Then ask the `LSP` tool of the harness for the implementations
and the incoming calls, where the project has a language server.

In Swift and in Kotlin the type of a value can be inferred. The script
then cannot say which type a field belongs to, and lists the field with
each type that declares it.

With no `lizard` on the machine, read the file whole, and find the
callers with `grep -rn`. Read each caller whole.

A file over the cap of one `Read` call is read as a run of ranges with
no gap, all in one turn.

## Why not the whole file

The whole file is too much and too little. A file of 2767 lines is 43K
tokens, and one function of it with its reach is 2K, the median. A
whole-file read never holds the caller in another file. Each seam bug of
one project was a contract between two files.

The compaction rule stands. A compaction empties the context as
thoroughly as a fresh start, so the reach is read again after it. The
trigger starts the tier 1 read of
read-by-tier.

## Watch your own context

Before task work, check that the marks reach you. In a project the
PostToolUse hook `ctx-watch.py --hook` writes them, and no watcher is
started. Elsewhere the watcher writes them, and the command that
starts it is step 1 of the trigger in `AGENT.md`.

The hook keeps the marks it wrote in `tmp/ctx-marks/<session>`. The record
keeps only the marks at or under the count, so a mark re-arms when a
compaction drops the count below it.

The transcript path is `~/.claude/projects/<cwd>/<session>.jsonl`. In
`<cwd>` each character that is no letter and no digit is a `-`. The
file reaches hundreds of MB, so
`ctx-watch.py` reads the LAST usage record in its tail. The record's
`input_tokens + cache_read + cache_creation` is the count. The third
argument, `5`, is unused by the script and stays for the shape of the
command.

The watcher writes these lines, and nothing else:

- `ctx NNNk NN% (watching for 90%)`, once at start, on stderr. The line
  is in the output file of the monitor and makes no event.

- `ctx NNNk NN% -- past 50%` and `past 75%`, once each, with the three
  largest kinds of the context from `ctx_cost.py share`. A large share of
  reads of notes or of sources says: give the next work to a subagent.

- `ctx NNNk NN% -- past 90%`, `past 95%`, `past 99%`, once each. The
  95 percent line also says to save the transcript. Each
  mark re-arms after a compaction. Finish the edit in hand, and start
  no new one past 95 percent.

- `ctx compact summary written: COMPACTED -- re-read per CLAUDE.md
  before further work`, once per compaction. The watcher reads it from
  `isCompactSummary` in the transcript, not from the token count. A
  count that drops below 10 percent after a mark writes the same line,
  as a backstop. Do the tier 1 read now.

- `ctx unreadable for N polls: <path>`, at 10 and at 60 polls. At 60,
  check the transcript path.

When a line arrives and no read is owed and no compaction occurred,
reply with at most one sentence, or with nothing. A paragraph on why no
action follows is the narration the one-line-per-mark design exists to
prevent. `~/.claude/statusline.py` answers the same question on demand:
pipe it a JSON object with `transcript_path` and read the `ctx NNNk NN%`
field.

`CLAUDE_CODE_AUTO_COMPACT_WINDOW` in the session environment is the
count at which the harness compacts without a question. It read 967000
on 2026-09-03. The watcher measures against the 1M window it was started
with, so its 95 percent mark (950K) lands BEFORE the auto-compaction.
That mark is the last chance to choose what to read.

## The reading budget

Swift and Metal cost 2.5 chars of a print per token. The harness cuts a
print of a command at 30K characters, so `reach.py` writes pages of 20K.
Run it alone in its command, because a second print can pass the cap. A
page is near 8K tokens. The budget decides which function you change
now. The budget never permits an edit with a part of the reach.

**Why:**

- The first rule was "read every file you edit whole". A replay of 9
  commits in two repos of C, Swift and Metal gave the reach 33 percent
  of the tokens of the whole files. Headless sessions did 3 tasks, one
  session per task and rule, and the behaviour was the same under each
  rule. Summed over the tasks, the context grew by 189K tokens under the
  first rule and by 144K under this one, measured 2026-12-18. A
  prototype that printed less gave 119K.

- The size of the set against the size of the file, in a Swift project
  of 8040 functions. In files of over 500 lines the set is smaller for
  96 percent of the functions or more. In files of up to 200 lines it
  is smaller for half of them.

- A session read lines 280 to 300 of a file with `sed -n`, a file it
  was about to edit, after a compaction. Every seam bug one project
  released came in through a partial read.

- A hardcoded group count was right for four models and wrong for the
  fifth. A normalisation term the file already baked in was added again
  by the code. A rollback disagreed with the graph's own arithmetic.
  Each was a contract between two files that both looked right alone.
  A grep finds text, not contracts.

- A list of models through a 20-line window shows the line to add.
  Whole, the file also shows that three entries gate on the memory of
  the machine. The order of the list IS the order of the picker. The
  whole file shows that the start function prefers one family whatever
  is appended.

- An edit from a grep and tail view of a callsite balloons state and
  breeds more bugs than it fixes. The meta-turn append needed three
  facts about the end of the last answer. Those facts were the KV
  position, the tokens committed past the turn's feed, and the token
  that stopped it. The first draft added a new struct, a field, and
  eleven lines that cleared it at every KV move.

- A metrics struct of the last turn already held the position and the
  reason, and was already reset, restored and overwritten at exactly
  those places. The fix put the two missing facts into that struct and
  deleted the new struct and every clearing line. The bug avoided: one
  KV-moving path without a clear, and a meta turn appended onto the
  wrong tail.

- A session read a file of 1900 lines in three ranges, because one
  call refused it. The rule had no word for that read, so the session
  could not obey it. The session then edited other files from what it
  wrote hours before, and a later review found seven defects.

- The re-read instruction had no sensor. A session learned of a
  compaction when a summary happened to appear above. The first
  watcher wrote a line per 5-point band and spent a whole session on
  moves nobody acts on. Such noise trains the reader to skip the line
  that matters. A watch on the token count alone writes its line only after
  the work it exists to interrupt begins. That delay was measured at
  7.5 minutes on 2026-08-31, because an assistant turn writes the count
  and a compaction writes none.

- This concept names no watcher file in `sources:`. The key is an
  existence-checked binding, and the watcher lives under `~/.claude/`,
  not in the tree. A file only a few machines have broke this bundle's
  CI on every push until someone noticed.

**How to apply:** start the watcher first. Name the functions the change
touches, and run `reach.py read` over all of them in one call. Before a
new field or flag, name the state that already carries the fact.

- [ ] Is each function you change in the context whole, with its reach?
- [ ] Were the lines under NOT PRINTED looked at?
- [ ] Did a contract change? Then was the reach of each caller read?
- [ ] Is each file of up to 500 lines, and each file that is no source,
      read whole before its edit?

## The notes of a source are read before the source, and checked with every
change to it or to its partners

HARD. The notes of a source are its concepts under `notes/`. They hold
the comments that did not go into the source. Read them BEFORE the
source, each time the source enters the context. A search that returns
their paths is not a read.

Read a source with the `Read` tool or with `.soul/reach.py`, per
read-in-full, and change it with the `Edit`
tool. Do not run `cat`, `sed`, `head` or `tail` on it. Do not run
`sed -i` on it or redirect into it.

Such a shell read brings no notes and a part of a function. The
hook refuses it. `grep -n` may locate a symbol.

The hook refuses the first `Read` and the first `Edit` of a source until
you read its `File` concept whole. The refusal names the path of the
concept. Read the concept, then make the call again. A project turns
the refusal off with `notes_first off` in `notes.conf`.

Before a `Read` of a source the hook prints the top part of its `File`
concept.

Then it lists each `Constraint` and each `Rule` that names the source,
under "MUST read". The hook prints the instruction part of each one, and
that print counts as the read. Read a cut one whole before the source,
and the `File` concept whole before an edit. The other concepts follow
under "may read". Read one of those when its title meets the task. By
hand, `python3 .soul/notes_for.py --root . <source>` prints the same.

The top part of a `File` concept is its body up to the first `---`
line. Write there what a reader needs before the source: the
contracts, the invariants and the traps. Dated history and
measurements go below the `---` line.

The top part is at most 40 lines for a source of up to 1000 lines.
Each further 1000 lines of the source permit 20 lines more.
`okf_lint.py` fails on a longer top part. The hook prints the notes of
a file once in a session, and again with each whole-file `Read`.

After a change to a source, check the concepts of that source and of
each partner. A partner calls into the changed source, is called by it,
or uses the same state. `python3 .soul/notes_for.py --root . --partners
<source>` prints the partners and their concepts.

Check each sentence of each concept against the edit. A sentence that
is no longer true changes in the same commit. Delete a sentence that
describes behaviour the edit removed. Write the `File` concept of a new
source in the same commit.

Name in the report the concepts you read and the concepts you changed.
"No concept changed" is a result only after the read.

`python3 .soul/notes_count.py --root .` counts, from the transcript of
the harness, for how many sources the `File` concept was read first.
Run it before a wrap-up report, and give Human its first line.

## The hook

The seeded `.claude/settings.json` of a project registers
`.soul/notes_for.py --hook` twice. Before every `Read`, `Edit` and
`Write` the hook prints the notes of the file into the context. After
an `Edit` or a `Write` the hook prints the partners and the skills of
the source. The pre-commit hook prints the same list for the staged
sources and fails nothing. The rule stands when no hook runs: run the
script by hand.

A second hook, `.soul/wait_guard.py`, runs before every `Bash` call and
asks `source_guard.py`. That guard refuses a shell command that reads
or changes a covered source.

## How a partner is found

`notes_for.py` finds a partner three ways. The changed source names the
stem of another source of the repo as a whole word. Such a word is an
include, an import, or a type named for its file. Another source
names the stem of the changed one. One concept binds both files
in its `sources:`.

The match is by word and not by call graph. The list can hold a source
that only shares a word, and can miss a call through a function
pointer or a protocol. State that two
files share and no name shows is in their concepts, or in a read of
both.

**Why:** a session read 126 sources in one day. For 0 of them the note
of the file came before the first read. The note came after it for 51,
and never for 75. About 9 of 10 source reads went through the shell, where no
hook saw them, and half of the reads with the tool were partial. Some
notes held 200 lines of dated paragraphs, too long to read before each
source.

The print alone did not hold. Over three periods of one session, the
`File` concept was opened first for 1 of 65 sources, then 11 of 33,
then 0 of 10. The session took the printed top part for the read, and
asked for the refusal itself. So the first `Read` of a source is
refused, once, with the path of the one file to read.

A session under the hook read the top part and opened 1 of the
listed concepts. A seam file had 91 of them, and a rule that says
"read all 91 whole" is not obeyed. So the list is ranked, and only a
constraint is a MUST.

A search returns paths, and a path in a list is not a concept
in the context. The commit rule covers the concept of the file that
changed. A contract between two files lives in the concept of the
other file, which no diff touches. Every seam bug was a contract of
that kind: two files that both looked right alone.

**How to apply:** read the notes, then the source, before you form a
plan. After the edit, run the script with `--partners` and read each
concept it lists against the diff. A concept you cannot check without
its source means you read the reach of that function too.

- [ ] Every concept of each source you loaded, read whole, before the
      source?
- [ ] No source read or changed through the shell?
- [ ] The top part of each `File` concept you wrote under its cap,
      with the history below the `---` line?
- [ ] After the edit, the concepts of the source and of each partner
      checked sentence by sentence?
- [ ] Each stale sentence changed or deleted in the same commit?
- [ ] The concepts read and changed named in the report?

## Save the transcript at the 95 percent mark, as four files per segment

Save the transcript when the watcher writes its 95 percent line, before
any other work. A compaction keeps a summary and drops what was said.
The saved transcript keeps what was said, in `.transcripts/`, where a
later session can search it. Save also when Human asks, and before a
`/clear`.

A segment is the run of the session between two compactions. Each
segment is one directory, `.transcripts/<YYMMDD-HHMM>/`, named for the
local time of its first exchange. The directory holds four files.

1. Run `python3 .soul/transcript_save.py --root . <transcript.jsonl>`.
   The script writes `transcript.jsonl` and names the directory of the
   open segment and the files that are owed there.

2. Write `summary.md` there: what was discussed, what was done and
   why, what was decided, and what is open. A decision that a judge
   made goes under the heading "Judged without Human". At most 60 lines. Start
   with one line that states the subject of the segment. The next
   session reads this one file on its trigger, so write it for a
   reader who lost the context.

   A list that the segment produced, of
   findings or of seams, is too long for the summary. Say that the
   list exists, how many items it has, and which episode holds it.
   Give each item you do name its file and line.

3. Write `episodes.jsonl` there, one line per episode. An episode is
   a run of exchanges on one topic.

4. Write `concepts.json` there. The file names every concept that the
   segment read, wrote, changed or deleted. It also names every idea
   that no concept holds yet.

5. Judge the segment for secrets. The script masked each secret that
   has a shape. You hold the context, so name what has no shape: a
   password in a sentence, a private host, the name of a customer.
   Write each as one line of `tmp/redact.txt` and run the script again.
   Keep them out of the three files you wrote.

6. Write the in-flight detail to `tmp/STATE.md`, as before every long
   wait.

Write the three files from the context, not from memory of a summary.
Never edit `transcript.jsonl`. The script owns it. A fact that is still
true and that the source cannot tell goes to a concept under `notes/`,
in this same step. The transcript is the record. The notes are the
knowledge.

## What the script keeps

The transcript of the harness holds every byte the session read, and
runs to megabytes. The script keeps each user text, each reply and
each tool call with its input. The result of a `Read` becomes the
`file://` URL of the file. The result of a web fetch becomes its URL.
Any other result is cut to 4000 characters, head and tail.

A subagent leaves two records: its brief, as the input of the call,
and its report, whole. The thread of the subagent is not kept. The
session acted on the report alone, and the brief says what was asked.
A judge leaves the same two: the command with its brief, and the
answer.

The first line is a header. The header names the session, the number
of the segment, its first and last time, and each file the segment
read or wrote. A file that git tracks carries its last commit, and its
diff against HEAD when it differs. The commit and the diff are those
of the time of the save.

The hooks `PreCompact` and `SessionEnd` of the seeded
`.claude/settings.json` run the script too. So `transcript.jsonl` is
written even when the session did not reach step 1. The three other
files are the agent's, and no hook writes them.

## Secrets, in two layers

The first layer is patterns. `transcript_save.py` passes every text
through the patterns of `secret_lint.py`, and a token, a key block or
an assigned password becomes the name of its kind. The pre-commit hook
runs the same patterns over every staged line, in every repo.

The second layer is judgment, and no hook runs it. A model in a commit
hook is slow, needs a network, and can pass a line once and fail it
the next time. The session that saves the transcript is the judge,
because it saw what a tool printed and knows what Human would not
show a stranger. `tmp/redact.txt` holds its findings, one literal per
line, and the script masks each. The file is under `./tmp`, so git
never sees it.

No repo tracks `.transcripts/`, so a saved transcript leaves the
machine only when Human copies it. The masks are for that copy, and
for a reader at the same machine who is not Human.

## The shape of an episode

One JSON object per line of `episodes.jsonl`:

```json
{"n": 3, "from": "2026-12-10T21:40:00Z", "to": "2026-12-10T22:05:00Z",
 "topic": "the okf/ directory moves to notes/",
 "asked": "rename the directory, keep OKF as the format",
 "done": "moved the bundle, rewrote the paths, wrote the mover script",
 "why": "the name said the format and not the content",
 "files": ["scripts/okf_to_notes.py"],
 "concepts": ["notes/procedures/upgrade-an-older-install.md"],
 "open": "the siblings are not refreshed"}
```

`from` and `to` are the times of the first and the last record of the
episode, copied from `transcript.jsonl`. A search finds the episode by
a word of its topic, and the two times lead to the records.

## The shape of concepts.json

```json
{"concepts": [
  {"path": "notes/rules/shell.md", "act": "written", "episodes": [5],
   "claim": "a pipe hides the exit status of the build"}],
 "ideas": [
  {"text": "a PreToolUse hook could refuse an edit before the skill is read",
   "episodes": [9], "state": "offered, not built"}]}
```

`act` is one of `read`, `written`, `changed`, `deleted`. An idea is a
thing the segment learned or proposed that no concept holds. An idea
that is true and settled does not stay an idea: write the concept.

## A segment whose files are owed

A session that ended without the three files leaves a directory with
`transcript.jsonl` alone. The script names such a directory in its
last line. Write the three files from `transcript.jsonl` when the work
permits. Say in `summary.md` that the summary came from the saved
transcript and not from the session.

**Why:** a session saved a segment and then ran a compaction. It
answered three questions from the summary and one episode, with the
file and the line of each fact. The summary held "seven seams" and "ten
findings" as counts. The lists were in the records, and nothing in the
summary said so.

A compaction replaces hours of exchange with one summary, and
the summary keeps conclusions without the reasons Human gave. The
transcript of the harness stays on one machine, in megabytes, under a
path no project names. Nothing a later session could search held what
was said.

- [ ] `transcript_save.py` run, and its directory named?
- [ ] `summary.md`, `episodes.jsonl` and `concepts.json` written from
      the context?
- [ ] The segment judged for a secret with no shape, and each one in
      `tmp/redact.txt`?
- [ ] Each settled fact moved to a concept under `notes/`?
- [ ] `tmp/STATE.md` current?
