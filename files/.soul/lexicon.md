---
type: Rule
title: One term, one meaning, in the lexicon every file here uses
description: Every term this bundle uses with a special meaning, one
  meaning each, the phrases it rejects for that meaning, and the code or
  file that implements it. term_lint.py reads these tables; a rejected
  phrase in prose is a fault, and a backticked name that is nowhere is a
  fault.
skill: notes 1.2
generated: { by: claude/fable, at: 2026-10-22T22:00:00Z }
---

Use the word in the `term` column. Do not use a phrase from the `not`
column for that meaning. If you need a term the table lacks, add a row
in the same change. Spell a term in backticks as in the source. The
`not` column holds only a phrase that is wrong in every use. A common
word with other meanings does not go there.

| term | meaning | not | code |
|---|---|---|---|
| Human | the person this bundle serves; the name per [human](/feedback/human.md); a product's own users are "the app user" | the human | none |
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

---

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
