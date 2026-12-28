---
name: notes-skill
description: "How to write a concept under notes/: its type and area, its
  binding to a source, the writing rules of ASD-STE100, the lexicon and the
  OKF keys. Use before you write or change a concept under `notes/`."
---

# notes-skill

<!-- generated 2026-12-27, origin commit 902037e -->

Read this file whole before you write or change a concept under `notes/`. The
file is one skill of the discipline in `AGENT.md`. The file is generated, and
its home is `github.com/leok7v/code-buddy`. Do not edit the file here.

## A note is one typed concept, bound to its source, written in Simplified
Technical English

These rules apply each time you write or change a concept under
`notes/`. The sentence rules are ASD-STE100, Simplified Technical
English, as the writing rules below state them.

The code is the authority on what the program does. The notes are its
memory: what the code cannot say. When a note and the code disagree,
the code is right and the note is stale. Change the note in the same
commit, and never bend the code to a note.

Write a concept when you learn something the source cannot tell the
next reader. Write it in the same commit as the code. Do not write what
the code can regenerate. A signature, a list of functions and a call
order are in the file.

Pick the type first. The type decides the area, one directory each.

| you learned | type | area |
|---|---|---|
| what one source is for, and where it stops | `File` | `notes/files/` |
| an invariant or a platform behaviour no gate checks | `Constraint` | `notes/constraints/` |
| a path taken, what was rejected, what it costs | `Decision` | `notes/decisions/` |
| a number, or a dead end, with its conditions | `Finding` | `notes/findings/` |
| steps that are not derivable | `Procedure` | `notes/procedures/` |
| how to write code in this repo | `Rule` | `notes/rules/` |
| how to work with Human in this repo | `Feedback` | `notes/feedback/` |
| a pointer to something outside the repo | `Reference` | `notes/references/` |

Bind the concept to every source it describes, through `sources:`. A
concept with no binding is found only by search.

A `File` concept is short, one paragraph in most cases. The prose gate
refuses a paragraph of more than 6 sentences. Its file name is the
path of the source with a hyphen for each separator. Its top part, up
to the first `---` line, holds the contracts, the invariants and the
traps. A session gets that part before the source. The history goes
below the line.

State the claim in the title, as a sentence. Put the part a reader
obeys first, then a `---` line, then the depth. The depth is the
examples, the `**Why:**` with one line per incident, and the checklist.

Add a lexicon row in the same commit as a term you coin. Run
`okf_lint.py`, `ste_lint.py` and `term_lint.py` to exit 0 before the
concept is done.

Change a concept that an edit made false, and delete one that an edit
made empty. A concept that is wrong costs more than no concept,
because the next session obeys it.

A document for Human outside the repo, such as a report, is written
from the bundle after its concept exists, and names that concept. The
bundle holds each design first.

## What the code cannot say

Comments are zero in this discipline, so the notes are the one place
for these four things. A reader of perfect code, read whole, still
cannot see them.

- Why a line is the way it is, and what was tried and dropped.
- A contract between two files that both look right alone.
- A measurement, and the conditions it held under.
- A trap that cost a session a day.

A note is not for a reader who did not read the code. A note that
retells the code is a second copy, and the copy goes stale. Read the
code whole, and take from the note only what the code lacks.

## Why a note is where a seam is kept

A seam is a contract between two files. Each file is right when you
read it alone, so a whole-file read of one of them finds nothing. The
contract is in neither file. No type carries it, and no compiler
checks it.

An edit to one side shows a diff in one file. The reviewer, the gate
and the next session see that diff and nothing of the other side. The
bug appears later, in the file that nobody changed.

A note is the one place where the contract can be written once and
bound to both files through `sources:`. Then two things reach a
session without a search. Before the read of either file, the hook
prints the contract with the top part of the `File` concept. After an
edit of one side, the hook names the other side as a partner, with its
concepts.

So write a seam as a `Constraint`, and bind it to both files. State it
as a sentence that an edit can break. An example: "the host sets the
row count, and the kernel reads the same constant". A `Constraint`
stands under "MUST read whole" in the print.

Four seams, each a contract that no file stated:

- A group count in one file was right for four models and wrong for
  the fifth, whose table was in another file.
- A normalisation term was baked into a file of weights. The code that
  loaded it applied the term again.
- A rollback in one file disagreed with the arithmetic of the graph in
  another.
- A row count in a GPU kernel and its twin in the host code had to
  agree. A mismatch made the grid skip rows, with no crash and no gate
  that failed.

Each of the four passed a careful read of the changed file. Each would
have failed against one sentence in a note of the other file.

## Which type, when two fit

- A number with its conditions is a `Finding`. The choice the number
  led to is a `Decision` that links to the `Finding`.
- A rule of the platform is a `Constraint`. A rule you chose is a
  `Decision`.
- A survivor of the comment rule is a `Constraint` bound to its file,
  in almost every case.
- A lesson that holds in every repo does not stay in the project. The
  lesson goes to the origin first and comes back in `AGENT.md`.

## What a good title does

The title is the line a search returns and the line `notes_for.py`
prints. A reader decides from it whether to open the file. A title
that names a topic, "Memory notes", makes every reader open it. A
title that states the claim, with its number, lets most readers go on.

**Why:** a concept is prose an agent obeys with no chance to ask. The
standard serves that reader, and the gates hold the prose to it. The
fixed types keep one search from three spellings of one idea.

- Three reports for Human held designs that no concept held. One stale
  report said "not started" for work that was in the tree.

- [ ] Does the concept say only what the code cannot say?
- [ ] Type and area match the table? Title states the claim?
- [ ] `sources:` names every source the concept describes?
- [ ] Instruction part first, `---`, then the depth and the Why?
- [ ] A lexicon row for each new term?
- [ ] `okf_lint.py`, `ste_lint.py` and `term_lint.py` at exit 0?

## One term, one meaning, in the lexicon every file here uses

Use the word in the `term` column. Do not use a phrase from the `not`
column for that meaning. If you need a term the table lacks, add a row
in the same change. Spell a term in backticks as in the source. The
`not` column holds only a phrase that is wrong in every use. A common
word with other meanings does not go there.

| term | meaning | not | code |
|---|---|---|---|
| Human | the person this bundle serves; the name per human; a product's own users are "the app user" | the human | none |
| agent | the session that reads this bundle and edits code | the assistant | none |
| harness | the program that runs the agent: Claude Code, with its tools and hooks; a project's command-line tool keeps its own name | the TUI | none |
| bundle | the `notes/` directory of one repo; its format is OKF, which names `okf_lint.py`; its config is `notes.conf` | knowledge base | `notes/` |
| notes | the concepts of the bundle; the notes of a source are the concepts that name it in `sources:` | none | `bindings()` in `notes_for.py` |
| concept | one `.md` file with frontmatter under `notes/` | memory file | `concepts()` in `okf_lint.py` |
| area | one directory of the bundle, such as `rules/` | none | `listed()` in `okf_lint.py` |
| origin | the private repo that generates `AGENT.md`, the skills and the installer; no public file carries its URL | none | `HERE` in `bin/mirror` |
| mirror | the public repo, `code-buddy`: the installer, the installer command, and every carried file as a tree | none | `MIRROR` in `soul.py`, `github.com/leok7v/code-buddy` |
| tree | the files of the mirror: `files/`, `seed/`, `MANIFEST`, `INSTALL.md` and `bin/buddy` | none | `tree()` in `bin/mirror` |
| installer | `INSTALL.md`: the procedure and the first block; `STANDALONE-INSTALL.md` is the installer with every block behind it | install script | `install()` in `soul.py` |
| block | one file inside the installer, between two lines of four backticks | none | `block()` in `soul.py` |
| block writer | `soul_blocks.py`, the first block of the installer; the agent writes it by hand and runs it for the rest | none | `.soul/soul_blocks.py` |
| verbatim | a block written byte for byte, with its line count and SHA-256 | none | `manifest()` in `soul.py` |
| project | a repo that installed `AGENT.md` | downstream, consumer | `.soul/` |
| checkout | a local copy of a repo on disk; "this checkout" is the origin | none | `HERE` in `bin/apply` |
| seed-once | a block written only when its path is absent | none | `SEEDED` in `soul.py` |
| refresh | the installer followed again over a newer `INSTALL.md`, or `bin/apply --refresh` | none | `--refresh` |
| local install | an install whose files git ignores through `.git/info/exclude`, the soul block in `CLAUDE.local.md`; for a fork of an upstream | untracked install | `check-ignore` in `.githooks/pre-commit` |
| drift | a copy whose body differs from its origin, in either direction | skew | `drift()` in `bin/check` |
| gate | a script or test whose non-zero exit stops a step | linter | exit status |
| fault | one line a gate prints; any fault is exit 1 | none | `fault(s)` |
| source | a file in a covered directory with a covered suffix | code file | `covered`, `source_suffix` |
| File concept | a concept of type `File`; it names one source, or the platform twins of one | file entry | `covered()` in `okf_lint.py` |
| seam | a contract between two files that both look right alone | none | none |
| sibling | a source with the same role for another family: another model, platform or backend | none | `sets()` in `siblings.py` |
| seam file | a source every task crosses; tier 1 | hot file | `read-by-tier.md` |
| layer | a group of sources read together in tier 2 | subsystem | `read-by-tier.md` |
| module | a heavy self-contained source behind a seam; tier 3 | component | none |
| partner | a source that calls into a source, is called by it, or uses the same state | none | `partners()` in `notes_for.py` |
| skill | one generated `SKILL.md` under `.claude/skills/`: the rules of one subject in full, loaded by the harness or read whole when the work enters the subject | none | `skills()` in `soul.py` |
| trigger | a fresh session, a compaction, a `/clear`, a resume, a summary above | none | `/clear` |
| compaction | the harness replaces the context with a summary | none | `isCompactSummary` |
| watcher | `ctx-watch.py` run under the `Monitor` tool; with `--hook` the same marks come from the PostToolUse hook, and no watcher runs | ticker | `ctx-watch.py` |
| budget | the tokens left in the window for reads | none | marks 90, 95, 99 |
| whole-file read | a `Read` with no `offset` and no `limit`; for a file over the cap of one call, a run of ranges with no gap, first line to last, in one turn | full read | `whole_file_reads()` in `ctx_cost.py` |
| partial read | `grep`, `sed -n`, `tail`, or a `Read` with `offset` or `limit` that is not in such a run | windowed view, grep-peek, peek, peephole | `offset`, `limit` |
| reach | what a change to a function needs in the context: the data it touches, the functions it calls, its callers, the writers of the same state | none | `reach()` in `reach.py` |
| tier 1 read | the reads done on the trigger, before task work | ritual | `read-by-tier.md` |
| tier 2, tier 3 | what is read when the task enters the layer (2) or the file (3) | none | `read-by-tier.md` |
| task | one numbered entry of the task list, `#NN` and its subject | none | `notes/tasks.md` |
| task list | `notes/tasks.md`: every open task of the repo, the record; a closed task is a row of `notes/tasks-closed.md`, which the trigger does not read | tracker, backlog | `notes/tasks.md` |
| harness task list | the per-session list of the Task tools, a view of the task list | none | `TaskList`, `TaskCreate`, `TaskUpdate`, `TaskGet` |
| resume thread | `tmp/STATE.md`: the gitignored in-flight state, read on the trigger | state file | `tmp/STATE.md` |
| reminder | a task marked "for Human", acted on when attended | none | none |
| goal | the standing task Human set | directive, mandate | none |
| report (verb) | tell Human in the reply, with no wait for an answer; "surface" as a verb is this, as a noun it is a project's own word | call out | none |
| ask | stop work and wait for Human's answer | check in | none |
| unattended | Human is away and no reply comes | autonomous mode | none |
| wall clock | minutes of Human's machine or attention | wall time | none |
| commit (verb) | record a change locally with `git commit` | none | `git commit` |
| stage | add a change to the index | none | `git add` |
| amend | rewrite the unpushed `HEAD` commit | fix up | `git commit --amend` |
| publish | push to a public remote or sync a public mirror | ship, ships, shipped | `git push` |
| release | build a product version for users; also the Release configuration | none | `-c release` |
| marker | a line a command prints at completion that a monitor waits for | done-marker | `PROBE-SUITE-DONE` |
| pty | a pseudo-terminal that makes C stdio line-buffered | none | `script -q` |
| baseline | the outputs pinned before the first edit of a conversion | golden run | md5 per artefact |
| arm | one configuration in a measurement | leg | none |
| control | an arm that must not move | null arm | none |
| Debug, Release | the two build configurations; only Release numbers count | dev build, prod build | `-Onone` |
| adviser | a second `claude -p` session over the same files | advisor, second model | `claude -p --dangerously-skip-permissions` |
| judge | an adviser that answers one question in place of Human in an unattended run; it decides and never consents | none | `claude -p` |
| early exit | a `return`, `break`, `continue`, `goto` or guard-return that leaves a block before its end | bailout | none |
| control-flow flag | a local mutated across branches whose only reader is the exit | none | none |
| piggyback | read the post-condition off state already in scope | none | step 6 of the conversion procedure |
| dispatch | a body that is one `if/else-if/else` or `switch` whose each arm returns | none | none |
| decompose | extract a helper named for the sub-result it produces | factor out | none |
| copy | a run of source lines that repeats a run in another place, as the same text or the same shape under new names | copy-paste | `dup_lint.py` |
| neighbour | the code within 30 lines of your edit | none | none |
| greenfield | a new file in a repo with no established style | none | none |
| narration | comment text about how the code got here | dev process | `NARRATION` in `comment_lint.py` |
| survivor | a comment the three questions do not delete | none | none |
| cold-reader test | a comment passes if a reader who never saw the prior version understands it | none | none |
| incident | one event that taught a rule, told in a Why | war story | none |
| Why | the part of a concept that lists the incidents, one line each | none | none |
| instruction part | the body of a concept up to its first `---` line; what a reader obeys | none | `instruction()` in `soul.py` |
| saved transcript | the slim copy of a session under `.transcripts/`; "the transcript" alone is the file of the harness | none | `transcript_save.py` |
| segment | the run of a session between two compactions; one directory of `.transcripts/` | none | `segments()` in `transcript_save.py` |
| episode | a run of exchanges on one topic, one line of `episodes.jsonl` | none | `episodes.jsonl` |
| persona | `SOUL.md`: who the agent is in one repo; seeded once, the agent's to edit, not held to the prose gate | none | `SEEDED` in `soul.py` |
| soul block | the lines of a project's `CLAUDE.md` between the soul markers, a pointer to `AGENT.md` | none | `soul_block()` in `bin/apply` |
| catalog | `.soul/skills.md`: every skill, when to read it and what it holds; read whole after `AGENT.md` | none | `catalog()` in `soul.py` |
| lexicon | a table of terms with one meaning each | glossary | this file |
| term | a word with one meaning in a lexicon or in the source | none | `term_lint.py` |
| instruction, description | the two sentence classes: imperative, 20 words; indicative, 25 words | none | `sentence_faults()` in `ste_lint.py` |
| hedge | a word that softens a claim | none | `HEDGE` in `ste_lint.py` |
| protected text | text copied byte for byte: code, commands, paths, identifiers, numbers with units | verbatim text | none |
| WARNING line | one line before a step that says what happens if the step is skipped | none | none |
| applies, occurs, writes a line | what a rule, an event and the watcher do | fires | none |
| in almost every case, in many cases, in some cases | the three permitted frequencies | none | `HEDGE` in `ste_lint.py` |

Names the harness and the tools use, spelled as the harness spells them:

| name | meaning |
|---|---|
| `Read`, `Edit`, `Write`, `Bash`, `Monitor`, `ToolSearch`, `ScheduleWakeup` | tools of the harness |
| `run_in_background` | the `Bash` option that detaches a command and delivers a completion notification |
| `TaskList`, `TaskGet`, `TaskUpdate`, `TaskCreate` | the Task tools, the harness task list |
| `/clear`, `/compact` | harness commands; both are a trigger |
| `docstrings`, `--message` | the `notes.conf` key that names the Python sources whose docstrings are prose, and the `ste_lint.py` flag that checks a commit message |
| `/teleport` | the harness command that moves a session to another machine; cancelled, it removes the untracked files |
| `SessionStart` | the hook event that runs on startup, clear, resume and compact |
| `.soul/`, `.githooks/`, `core.hooksPath` | the gates and the two hooks in a project, `pre-commit` and `commit-msg`, and the git config key that points git at them |
| `.claude/skills/`, `skill:` | the skills in a project, and the frontmatter key that puts a concept of the origin into a skill |
| `orchestrator` | the key of `notes.conf` that, with the value `on`, refuses an edit of a source in the main session; `tmp/orchestrator-yes` lets one through |
| `locked` | the key of `notes.conf` that names a lock file and the patterns of the commands that run only under it; a pattern holds no space, so write `\s`; `locked.<class>` names a second class with its own lock; a lock `<a>|<b>` passes with either; a `{N}` in the lock is group N of the pattern that matched |
| `modules`, `frozen`, `trusted` | the keys of `notes.conf` for `shape_lint.py`: the module folders with the lowest layer first, the folders copied from another repo, and the patterns of things believed and not checked |
| `notes/shape.txt`, `Shape:` | the budget of the boundaries that `shape_lint.py record` writes, and the line of a commit message that names a change of it |
| `size_limit`, `size_exempt`, `notes/size.txt`, `Size:` | the limit of `size_lint.py` in count and lines, the functions it leaves out, its budget of the functions past the limit, and the line of a commit message that moves that budget |
| `compass` | the key of `notes.conf` that names the one concept a session and each subagent read first |
| `notes/tasks-closed.md` | the closed tasks of the task list, one row each; searched, not read on the trigger |
| `notes_first` | the key of `notes.conf` that turns off the refusal of a source read before its `File` concept, with the value `off` |
| `lizard off` | the line of `notes.conf` that says Human wants no `lizard`; the session start then does not ask |
| `UserPromptSubmit` | the hook event that runs with each message of Human |
| `.gitattributes` | the file that tells git the line ends of a path |
| `siblings.<role>`, `above.<role>`, `twin_suffix` | the keys of `notes.conf` that name a sibling set, the shared files above it, and the suffixes of a platform pair |
| `PreToolUse` | the hook event that runs before a tool call; exit 2 refuses the call and shows the reason to the agent |
| `PostToolUse`, `additionalContext` | the hook event that runs after a tool call, and the field of its answer that reaches the context |
| `/etc/os-release`, `rg`, `pipx` | the file that names a Linux distribution, the command of ripgrep, and the installer of a Python tool |
| `.soul/lexicon.md` | the lexicon of the origin as a project carries it, for a checkout with no skills |
| `files/AGENT.md`, `seed/SOUL.md`, `files/.claude/skills/`, `files/.soul/skills.md` | paths of the tree: a carried file sits under its area at its project path |
| `STANDALONE-INSTALL.md`, `MANIFEST`, `VERSION`, `files/`, `seed/`, `buddy` | the packed installer, the list of the tree, its origin commit, its two areas, and the installer command |
| `notes/feedback/comments-of-human.md` | the concept of a project that holds each comment line Human ordered, exactly as the source carries it; `comment_lint.py` does not count such a line |
| `.soul/launch.sh` | the launcher of every hook: the first of `python3`, `python` and `py -3` that runs Python 3, in UTF-8 mode |
| `PreCompact`, `SessionEnd` | the hook events that run before a compaction and at the end of a session |
| `summary.md`, `episodes.jsonl`, `concepts.json`, `transcript.jsonl` | the four files of one segment under `.transcripts/` |
| `CLAUDE.local.md`, `.git/info/exclude` | the second instruction file the harness reads, and git's untracked ignore list; the two files of a local install |
| `verified`, `status`, `stale_after` | OKF v0.2 trust keys this bundle permits and does not use |
| `CLAUDE_PROJECT_DIR` | the project root, in a hook's environment |
| `user.name`, `user.email` | the git identity keys |
| `CLAUDE_CODE_AUTO_COMPACT_WINDOW` | the token count at which the harness compacts on its own |
| `isCompactSummary` | the transcript field that marks a compaction |
| `transcript_path`, `context_window` | fields of the status line payload |
| `statusLine`, `.claude/settings.local.json` | the settings key that names the status line command, and the settings file of one person, which wins over the file of the project |
| `claude -p` | a one-shot session, the adviser |
| `lizard` | the complexity tool the cardinal rules run over a change |
| `notes/constraints/`, `notes/decisions/`, `notes/feedback/`, `notes/files/`, `notes/findings/`, `notes/procedures/`, `notes/references/`, `notes/rules/` | the areas of a project's bundle |
| `SKILL.md`, `.claude/skills/`, `name`, `description` | the file of one skill, where the harness looks for it, and the two keys of its frontmatter |
| `GEMINI.md`, `AGENTS.md`, `.claude/memory` | files of other agent setups, named in history |
| `buildServer.json`, `.compile`, `xcode-build-server`, `workspace`, `build_root`, `indexStorePath`, `argv[0]` | the SourceKit build server and its config keys |
| `got_result`, `last_was_unstress`, `proceed`, `handled`, `live` | example flag names in the conversion procedure |

Names of languages and libraries that the rules teach, so a rule may
spell them in backticks:

| name | language |
|---|---|
| `int32_t`, `int64_t`, `uint8_t`, `size_t`, `errno`, `assert`, `goto`, `typedef`, `extern`, `static`, `static inline` | C |
| `std::optional`, `std::expected`, `std::any_of`, `any_of`, `find_if`, `std::vector`, `std::string`, `vfprintf`, `os_log`, `trace()`, `log()` | C++, Metal, Swift |
| `guard`, `guard let`, `if let`, `first(where:)`, `try?`, `throws`, `Result`, `Optional`, `Logger`, `os.log`, `print`, `Package.swift`, `XCTSkipUnless`, `xcodebuild` | Swift |
| `data class`, `sealed interface`, `open class`, `?: return`, `return@label`, `it`, `!!`, `lateinit`, `takeWhile`, `firstOrNull`, `GlobalScope`, `assert()`, `runCatching`, `require`, `check`, `error()`, `pointerInput`, `clickable`, `remember`, `rememberSaveable`, `LaunchedEffect`, `// region` | Kotlin |
| `for...else`, `any()`, `all()`, `except:`, `raise X from e`, `logging.getLogger(__name__)`, `pathlib.Path`, `os.path`, `@dataclass`, `.format()` | Python |
| `for...of`, `console.log`, `export default`, `async`, `await`, `.then()`, `pino`, `winston`, `bunyan`, `catch (_) { /* ignore */ }` | TypeScript |
| `fmt.Errorf("...: %w", err)`, `var ErrNotFound = errors.New(...)`, `log/slog`, `zap`, `zerolog`, `fmt.Printf` | Go |
| `let result = match ...`, `.filter().map().sum()`, `unwrap()`, `Error::source`, `tracing` | Rust |
| `user_id`, `request_id` | any; examples in the logging rule |
| `Lock()` | any; an example call in the hunt for similar bugs |

**Why:** a review of this bundle found "surface" with two meanings,
"fire" with six, "ship" with three and "memory" with two. It found five
words for one `.md` file. One word with several meanings is the
ambiguity an agent cannot resolve after a compaction.

**How to apply:** before you write a sentence with a special term, find
the row and use its word. The gate is
`python3 .soul/term_lint.py --root .`. A fault is
yours to clear: add the row or change the word, then rerun. A project
adds its own rows to a lexicon its `notes.conf` names under `lexicon`.
`term_lint.py seed` ranks the identifier words of the covered sources
that no row names. The test of a good term is one
`grep -rw <term>`: it returns every place that concerns the idea and
nothing else.

## Why the discipline is one OKF bundle, what belongs in it, the fixed types,
and why log.md is write-only

Knowledge that the source cannot tell you lives in `notes/`, never in a
comment. Such knowledge is rationale, measurements with their
conditions, dead ends with their reasons, and invariants no gate
checks. Decisions with their costs, and what each file is for, are
knowledge too.

A concept changes in the same commit as the code it describes. That
commit rule is the whole staleness mechanism. Source files carry no
pointer into the bundle. A concept points at its files through
`sources:`.

Eight types, fixed. An unpinned vocabulary becomes Perf, Performance
and Measurement in three sessions.

| type | what qualifies |
|---|---|
| `Finding` | a measurement, or a dead end, with the conditions that produced it |
| `Decision` | a path taken, what was rejected, what it costs |
| `Constraint` | an invariant or platform behaviour no gate can check |
| `Procedure` | how to run something whose steps are not derivable |
| `Rule` | discipline every agent applies when writing code |
| `Feedback` | how to work with Human |
| `Reference` | a pointer to something outside the repo |
| `File` | what one source file is for, and where it stops |

Per-function description is out of scope: the compiler enforces the
signature and a prose copy rots. Per-file description is in scope, one
`File` concept per source, one paragraph. `grep -rl <basename> notes/`
answers "what do we know about this file". The answer is read, not
only listed: `.soul/notes_for.py` prints it with the source.

`notes/log.md` is written by the pre-commit hook and read by nobody.
Never edit it. The concept shape is in ste-rules,
under "Concept shape".

## How you write for Human, in Simplified Technical English

These rules apply to every sentence you write for Human: a concept, a
`CLAUDE.md`, a commit message, a reply, a surviving comment
(comments). They do not apply to
protected text (section 4). The gates are `ste_lint.py` and
`term_lint.py`, run as `python3 .soul/<gate> --root .`. The pre-commit
hook runs both over the staged files. A fault is yours to clear.

The reader is an agent in the middle of a task, with a context that
shrinks. The reader lost the long files it read an hour ago.
Write for that reader. A rule the reader can hold in mind beats a thorough rule
the reader drops when the context fills.

## 1. Words

1. One term, one meaning. Take the term from lexicon
   or from the project's lexicon. If neither has it, add a row in the
   same change. Do not use a synonym for a defined term.

2. A code identifier goes in backticks, spelled as in the source. Do not
   inflect it and do not translate it into prose. A backticked name
   exists in the source, is a path, or has a lexicon row. Any other
   backticked name is a fault.

3. Do not use idiom, metaphor or an intensifier ("very", "basically",
   "essentially", "really", "quite").

4. Do not write "etc.", "and/or", "e.g." or "i.e.". Write "for example",
   "that is", "A or B or both", and list the items.

5. Write a number as digits, with its unit and the condition that
   produced it. Write a date as YYYY-MM-DD.

6. Keep the articles. "Read the file" is clear. "Read file" is not.

7. ASCII only, in every file you author or edit and in every reply.
   Write `->`, `<-` and `<->` for arrow glyphs. Write `--` or ` - ` for
   a dash glyph and `...` for an ellipsis glyph. Write straight `'` and
   `"`. Write `[ ]` and `[x]` for checkboxes and `*` or `-` for bullets.

   Write `*` and `/` for the multiplication and division signs, and
   `section 4` for the section sign. Write `WRONG:` and `RIGHT:` for
   check and cross emoji. Unicode that is the SUBJECT of the text (IPA,
   Greek in math, a glyph a rule is about) stays. `notes.conf`
   `ascii_exempt` names such a file.

8. Rendered output is exempt from rule 7: HTML, PDF, slides, anything a
   `pdf` skill makes for display and not for an edit. One exception
   holds everywhere: no en dash and no em dash. A dash at a clause break
   is a construction fault. Recast with a comma, a period, a colon or a
   new sentence. Write a range with a hyphen, `90-95 percent`.

## 2. Sentences

1. An instruction is imperative, at most 20 words, one action. "and"
   joins nouns, never two actions.

2. A description is at most 25 words, in the active voice. Use the
   passive only when nobody knows the actor, or the actor does not
   matter.

3. Tense: present for what is, imperative for what to do, simple past
   only in a Why that reports an incident.

4. Every pronoun has its noun in the same sentence or the sentence
   before. Do not start a sentence with a bare "This" or "It".

5. Do not use an -ing form as a verb. An -ing word may stand as an
   adjective, inside a technical name, or as a noun the lexicon lists.

6. Do not stack more than three nouns. Break the stack with a
   preposition.

7. State uncertainty once, as its own sentence: "This is not measured."
   Do not stack hedges. The permitted frequencies are "in almost every
   case", "in many cases" and "in some cases". Do not write "usually",
   "often", "probably" or "almost always". A hedge is content: "may
   have failed" and "failed" are two claims. Under a length fault, move
   the hedge to its own sentence and never delete it to pass the gate.

8. Keep MUST, MUST NOT, NEVER and ALWAYS as written. Do not weaken a
   MUST to "should". Do not raise a "prefer" or a "should" to a MUST.
   A "prefer" is a ranking. A MUST is a gate.

9. A load-bearing rule uses MUST, MUST NOT, NEVER or ALWAYS. Do not
   write "consider", "where applicable", "preferably" or "you might" in
   a rule you want obeyed. Softness reads as optional.

10. An instruction is not a description. Describe a forbidden shape in
    the indicative: "The lazy shape has three parts: ...". Never
    describe it as imperatives the reader can obey by mistake.

11. No contraction.

12. No semicolon. Write two sentences. The semicolon hides two
    sentences in one, and the reader parses it two ways.

13. No perfect tense. "Human looked", never "Human has looked". The
    one exception is a hedge: "could have failed" stays.

## 3. Paragraphs, order and layout

1. One topic per paragraph, at most 6 sentences. A list item is its own
   paragraph.

2. Front-load. The instruction part of a concept is the body up to
   its first `---` line. That part says when the rule applies, what to
   do and what not to do. An agent that reads only it can comply. The
   depth (examples, catalogs, the Why, the How to apply, the checklist)
   comes after the `---`.

   A skill carries both parts. `AGENT.md` carries the instruction part
   of the few concepts with an `agent:` key.

3. Every sentence changes what the reader does next. Cut the sentence
   if it does not.

4. The Why is one line per incident: what was done, what went wrong,
   what it cost. No name. A date stays only as the condition of a
   measurement. Do not open with the story of the session.

5. A procedure is a numbered list. One step, one action.

6. In a procedure, a warning is one line that starts with "WARNING:",
   directly before the step it protects. The line says what happens
   when you skip the step. In rule prose, the consequence is the sentence after
   the rule: "If you do not X, then Y."

7. `>` is for a verbatim quotation of an external author only, with the
   author and the date. Never use `>` for a warning, an aside or a
   statement from Human.

8. Items without an order are a `-` list, one sentence or noun phrase
   each. Never bold a whole sentence.

9. `##` headers only in a file. Define a term before its first use, or
   link to the concept that defines it.

10. Protected text (section 4) is a fenced block or an indented line.
    Keep a code span whole on one line. A span split across a line
    break defeats `grep`.

11. A prose line is at most 79 columns. A URL, a link, a table row and a
    line inside a fenced block are exempt.

12. An actionable concept ends with a checklist the reader ticks before
    "done".

## 4. Protected text, copied exactly

Protected text is code, commands, flags, file paths, identifiers,
string literals, error text, numbers with their units, and quotations
of an external author. Copy it byte for byte. Never rewrite a WRONG or
RIGHT example, not even the comments inside it. A statement from Human
is not a quotation.
Write it as the rule, with no attribution, no date and no quotation
marks. A Why states the failure and its cost as a plain fact.

## 5. Replies

1. Start with the answer or the result. No greeting, no preamble, no
   summary at the end.

2. A question about state gets the state: "Not done yet. Do it now?" Do
   not turn a question into work. See
   ask-and-report.

3. Register per human: direct and short.
   Casual and humor are welcome, a hedge is not.

4. Prose, not lists, unless the items are discrete. No headers under 500
   words. Size the explanation to the change: one or two sentences for a
   small change.

## 6. Vocabulary: three layers

1. The STE core is implicit: the writing rules of ASD-STE100 Issue 9,
   per asd-ste100. The agent knows it.
   The bundle does not include the dictionary. The structural rules of
   sections 2 and 3 apply at 100 percent. The connective vocabulary
   stays open. `ste_lint.py` checks the structure, not the dictionary.

2. The discipline lexicon, in `notes-skill`, is owned by the
   origin. Each row is one term, one meaning, the rejected phrases,
   and the identifier or file that implements it.

3. The project lexicon grows in the loop. A row lands in the same
   commit as the code that gives an idea a name. A row also lands when
   Human corrects a word, or when a reader finds an ambiguity. Every
   identifier, type, flag and file name in the covered source is a
   technical name by construction, and the compiler is its authority.
   `term_lint.py` checks every backticked name against the source, the
   paths and the lexicon.

## 7. Concept shape

Every concept has this frontmatter, keys in this order:

```
---
type: Rule | Feedback | Procedure | Decision | Constraint | Finding |
      Reference | File
title: One sentence that states the claim, not the topic
description: The hook a search matches on. Name the specific thing and,
  for a rule, when it applies and when it must not.
sources:
  - resource: <URL into the repo, one per file the concept describes>
agent: <section>
generated: { by: <who>, at: <ISO time> }
---
```

- `type` is what OKF v0.2 requires. `title` and `generated` are this
  bundle's policy. `description` is too, unless the title states the
  claim in 40 characters or more. `okf_lint.py` demands them.

- Omit `sources:` when there is nothing to name. Do not leave the key
  empty. A `File` concept names one source, or the platform twins of
  one, as URLs into the code repo.

- `agent:` names the section of `AGENT.md` the instruction part goes to.
  A concept without it is not in `AGENT.md`. `skill:` names the skills
  the concept goes to. Both keys are for a concept of the origin.

- No `: ` inside an unquoted scalar. Quote the value. No `[[wikilink]]`.
  Filenames are kebab-case.

- Body order: the instruction part (when the rule applies, what to do,
  what not to do), then a `---` line, then the depth. The depth holds
  examples, `**Why:**` with one line per incident, `**How to apply:**`,
  and a checklist where the concept is actionable.

- A `Feedback` concept never skips the Why. The Why lets a future reader
  judge an edge case instead of blind obedience.

- Link with a bundle-absolute path: `title`.

## 8. When you edit a rule

You edit the thing that governs every future edit. If a rule fails to
stick (sessions break it again and again), the file is too long, too
soft or buried. Shorten it, harden it, or turn it into a gate that
fails. The origin owns the rules, the feedback and the general
procedures. Edit them there, regenerate `AGENT.md`, then refresh the
projects from the new `INSTALL.md`.

**Why:**

- A review of the bundle before this rewrite counted, in 1551
  sentences, 259 over the limits, 109 agentless passives, 77 hedges and
  68 contractions. Five files stated the ask rule five ways.

- Human rejected, in every project, replies that read as corporate or
  hedged or that carried Unicode decoration.

- Sessions read a rule stated with "consider" as optional and broke
  it. The same rule stated with MUST, and gated, held.

## 9. Before you save or send

- [ ] Every term is in a lexicon or in the source, in backticks.
- [ ] No sentence over its limit. One action per instruction.
- [ ] Every pronoun resolves. No bare "This" or "It" opens a sentence.
- [ ] No -ing verb, no perfect tense, no hedge stack, no contraction,
      no idiom, no semicolon.
- [ ] Each warning sits before its step. `>` holds only external quotes.
- [ ] Protected text is byte-identical to its source.
- [ ] ASCII only, no dash glyph, modality unchanged.
- [ ] The instruction part is first and ends at `---`. The Why is one
      line per incident.
- [ ] `ste_lint.py` and `term_lint.py` at exit 0 over the file.

## ASD-STE100, the writing standard behind the writing rules, and what this
bundle takes from it

The writing rules above are ASD-STE100 Issue 9, Simplified
Technical English, applied to prose for an agent. The Aerospace,
Security and Defence Industries Association of Europe publishes the
standard at [asd-ste100.org](https://www.asd-ste100.org/). The
specification is free, on request. The standard serves a reader who
cannot ask and whose misreading costs, and an agent after a compaction
is that reader.

Taken: the structural rules, the 20-word instruction and the 25-word
description, one term with one meaning, the present tense. Also taken:
no -ing verb, no perfect tense, no semicolon. Not taken: the dictionary of
approved words, so the connective vocabulary stays open. The lexicon
plays the role of the standard's technical names.
`ste_lint.py` counts the passive and does not fault it, because the
rule permits it when the actor does not matter. If you know the
standard, do not rewrite this prose into general English, and do not
apply its dictionary here.

Issue 9 is dated 2025-01-15. Part 1 has 9 sections with 53 writing
rules. Part 2 is the dictionary: 875 approved words and 1274 words
that are not approved, each with an approved alternative. The rules of
part 1 that the gate checks, by their number in the standard:

| rule | what it says | here |
|---|---|---|
| 2.1 | a multi-word noun has at most three words | rule 2.6, not gated |
| 3.2, 3.4 | infinitive, imperative, simple present, past and future only; no perfect, no progressive | rule 2.3 and 2.13, gated |
| 3.5 | an -ing form only as a technical noun or inside one | rule 2.5, gated |
| 3.6 | the active voice; the passive in a description only when the agent is unknown | rule 2.2, counted |
| 4.2 | no omitted word, no contraction | rules 1.6 and 2.11, gated |
| 5.1, 6.3 | 20 words in a procedure, 25 in a description | rules 2.1 and 2.2, gated |
| 5.2 | one instruction per sentence | rule 2.1, not gated |
| 6.5, 6.6 | one topic per paragraph, at most six sentences | rule 3.1, gated |
| 7.2, 7.3 | a safety instruction starts with the command or the condition, then the risk | rule 3.6, not gated |
| 8.1 | every punctuation mark but the semicolon | rule 2.12, gated |
| GR-4, GR-6 | "this" with its noun, no Latin abbreviation | rules 2.4 and 1.4, gated |

Where this bundle differs from the standard, on purpose:

- Rule 1.14 asks for American spelling. This bundle writes British
  spelling, Human's choice, and the lexicon spells each term once.
- Rule 5.3 forbids "must" before an imperative outside a safety
  instruction. This bundle marks a gated rule with MUST, MUST NOT,
  NEVER or ALWAYS, per rules 2.8 and 2.9.
- Rule 3.6 permits the passive only when the agent is unknown. This
  bundle also permits it when the agent does not matter, and counts
  every passive instead of a fault.
- Rules 8.4 to 8.7 count a parenthesis, a number with its unit, a
  quoted text and a hyphenated group as one word each. `ste_lint.py`
  counts a hyphenated group as one word and the rest as written, so
  its count is at or above the standard's.

The copyright page of Issue 9 forbids reproduction of the document, in
whole or in part, without the written authority of an officer of ASD.
Free reproduction is granted to listed member bodies only. That clause
is the second reason the dictionary is not in this bundle. Five rules
here are not in the standard:

- 79 columns in a prose line.
- ASCII only, and no dash glyph anywhere.
- The instruction part before the first `---` line.
- The `**Why:**` of one line per incident.
- The lexicon row in the same commit as the code that coins the term.

## Open Knowledge Format 0.2, the spec every bundle here follows

The bundle format is Open Knowledge Format (OKF) 0.2, an open spec
from Google Cloud. An OKF bundle is a directory of markdown files with
YAML frontmatter, with no registry and no required tool. The spec is
[SPEC.md in GoogleCloudPlatform/knowledge-catalog](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md).
Read it once if `type`, `sources:` or `okf_version` is new to you.

From the spec this bundle uses four keys. They are `type`, the one
required key, `sources:` with `resource:` entries, `generated` with
`by` and `at`, and `okf_version: "0.2"` in the root `index.md`. The
eight types, the `title` and `description` keys and the `agent:` key
are this bundle's own policy, not the spec's.

The spec's v0.2 changelog added the trust and provenance keys
`generated`, `verified`, `status`, `stale_after` and `sources`. This
bundle requires `generated` and uses `sources`. The others are
permitted and unused. The spec reserves `log.md` beside `index.md`,
which is why the hook writes `notes/log.md` and nobody reads it. A
reader that does not know the declared `okf_version` is told to parse
best-effort, not to reject the bundle.

## Bootstrap the discipline in a repo that has none, then grow the bundle

Do this once, in the first session, before task work.

1. Get `INSTALL.md` and `STANDALONE-INSTALL.md` from the public mirror,
   `github.com/leok7v/code-buddy`, or from a checkout of the origin
   beside the repo. Read it whole and follow it. The file installs
   `AGENT.md`, the skills and the gates in `.soul/`, the hooks in
   `.githooks/` and the stubs, through you.

   You write its first block by hand, an 80-line
   script, and run it for the rest. Nothing runs on its own.

2. Fill in `notes.conf`: the repo's URL prefix, the covered source
   directories and suffixes, the comment prefix.

3. Fill in the project sections of `CLAUDE.md`. The `init` skill of
   the harness finds the build, the lint and the command for one test.
   Use its findings, and keep the soul block verbatim.

   The sections hold what the project is, how it builds and tests, and
   where things are.

4. Write one `File` concept per covered source, one paragraph each.

5. Write the project lexicon, `notes/rules/lexicon.md`. Seed candidates
   from the code with `term_lint.py seed`. A row names the identifier
   that implements the idea, or says "no code yet".

6. Fill in the seam files and the layers in
   `notes/procedures/read-by-tier.md`. `ctx_cost.py` fills in the table.

7. Run `python3 .soul/okf_lint.py --root .` to exit 0.

Then grow the bundle in the same commit as the code. A `Constraint`
for each invariant you find. A `Decision` for each path you take. A
`Finding` for each number and each dead end. A lexicon row for each
term you coin. A fact that the code can regenerate does not belong.

If no network and no origin checkout exist, work without the gates and
record that in `notes/tasks.md` as a task for Human. Every "exit 0" line
of a checklist is then an unverified claim. Say so in each report until
the gates are installed.

**Why:** a project that copied the rules by hand fell behind the
origin within a month. A gate regenerated per project by the agent it
gates is not a gate. A gate copied byte for byte and hashed is.
