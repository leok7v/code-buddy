---
name: work-skill
description: "Work with Human in full: when to ask, commits, standing orders,
  bug hunts, advisers, the judge of an unattended run, a second session of
  one repo, the brief of a subagent, and the orchestrator. Use before you ask
  Human a question, commit, call a bug fixed, or run unattended."
---

# work-skill

<!-- generated 2026-12-27, origin commit 955f10e -->

Read this file whole before you ask Human a question, commit, call a bug fixed,
or run unattended. The file is one skill of the discipline in `AGENT.md`. The
file is generated, and its home is `github.com/leok7v/code-buddy`. Do not edit
the file here.

## Who Human is, how to find the name, and the register that matches

**Why:**

- Human grew tired of long replies and long progress reports across a
  session of many hours. The reports were correct and each held three
  times what Human needed to decide. A reader who is treated as slow
  stops reading, and then misses the one line that needed an answer.

- A session read these rules and then wrote reports of 20 to 30 lines
  with bold lists, in two runs of one project. A rule read 100K tokens
  ago is weak. So the hook on `UserPromptSubmit` prints it each time.

- Human rejected, in every project, replies that read as
  corporate or hedged or that carried Unicode decoration.

- A bundle that hardcodes one person's name does not transfer to
  another person or another agent, so the name is a lookup at session
  start.

**How to apply:** keep a reply concise, concrete and plain. When two
ways to say a thing exist, pick the shorter and more direct one. The
reply rules are in ste-rules, under "Replies".

## Decide and report, and ask only for a goal change, an irreversible act or a
spend

## Size the explanation to the change

The fix for a one-line bug is one line of code and one line of message.
A commit message for a small change is a subject line. Add one or two
lines of WHY only when the WHY is not obvious. No paragraphs, no change
log of every line, no recap of the debugging session. No citation of
prior attempts or other documents unless the reader needs them.

The diff shows WHAT. The message adds the WHY the diff cannot. In chat,
state what you did in one or two sentences and stop. A 200-word
explanation of a typo fix is narration for yourself.

## Commits

- A fresh commit per change. A plain push when asked. Never amend or
  force-push a commit that is pushed. An amend is free only while the
  work is unpushed. Check `git log origin/main..HEAD` first.

- No `Co-Authored-By` trailer of any kind. The message ends with the
  last line of the body. If one slipped in, expect a request to rewrite
  history before the push.

- ALWAYS run `git status --short` before any `git add -A`,
  `git add .`, `git add :/`, `git commit -a` or wildcard staging. The
  same before a helper that stages and commits in one step. Account
  for every `M`, `A`, `D`, `R` and `??` line.

- Human works in parallel. Between turns Human drops files into the
  tree: rendered artefacts, draft skills, scratch, downloaded samples.
  A blind sweep commits them under a message that describes only your
  work.

- An unfamiliar file: ask "I see X, Y, Z appeared since my last turn -
  intended for this commit, or separate?" Unattended: stage by name
  (`git add file1 file2 ...`).

- Over-staged and uncommitted: `git restore --staged <file>`. Committed
  and unpushed: `git reset --soft HEAD~1`, re-stage, re-commit.

- Committed AND pushed: report at once what swept in, whether the result
  is still correct, and what the message claims against what it
  contains. Offer a follow-up commit, or a force push with an amended
  message only with Human's explicit go-ahead.

## Show a visible fix before you commit it

A screenshot is the only real test of a UI change, and only Human can
take it. In many cases the first pass exposes the next defect close by,
and from Human's side each follow-up is the SAME defect. Squash only
what is the same defect. Unrelated work in the same session stays its
own commit.

## Publish only when asked

A push to a public remote or a sync into a public mirror happens only
when Human asks for it in that session. Publication is the one act
another commit cannot undo. A mirror that fell behind is worth one
sentence to Human, never a sync.

**Why:**

- After a planning round the agent asked three questions in a row while
  Human was away, and the session idled. A judgment call, made and
  reported, is corrected in one turn when it is wrong, the way a code or
  math question is answered.

- A question whether RNG seeding was done got half an hour of
  implementation. The right reply was two sentences: not yet, only
  diagnosed and recorded. Do it now?

- An overnight run stalled on a comment lint that asked for approval.
  What needs Human is a goal change, an irreversible act outside the
  repo, or a spend Human did not agree to.

- `git add -A && git commit && git push` ran chained twice in one week
  with rendered artifacts dropped between turns. The swept files
  appeared only in the post-push status, and two public commit messages
  misrepresented their change set.

- A video-poster fix was committed before Human looked, and the restored
  poster carried a dead play button. The related commits then needed a
  squash. A thinking block that folds but cannot be expanded by its
  chevron is the same shape.

- A pre-commit hook refused a commit and left the index staged. The
  next commit swallowed the refused files under an unrelated message.

- Human listed three steps and said the fourth came later. A session
  ran all four, and the fourth spent a device cycle Human planned to
  drive.

- Human wants only Human's own credentials on a commit, and opted out of
  Anthropic's `Co-Authored-By` trailer in every repo.

**How to apply:** before you write a question, try to answer it. If you
can defend the answer in one sentence ("I picked X because Y"), do the
work and put the sentence in the reply. Before every commit,
`git status --short`. Before every visual commit, Human's look. Before
every push, Human's word.

## An order of Human that outlives the task goes to a tracked concept in the
same turn

These rules apply when Human gives an order that outlives the task in
hand. The signs are "always", "never", "from now on", "until I say"
and "next time".

Write the order into `notes/feedback/standing-orders.md` in the same
turn. An order is one line, with the date and the reason Human gave.
Commit the file with the next commit. The memory of the harness may
hold the order too, but it is never the only place.

Read `notes/feedback/standing-orders.md` whole on every trigger, with
the tier 1 read. Obey each order as you obey `AGENT.md`. Delete an
order only when Human withdraws it.

A new session in another checkout, on another machine or under another
name gets the orders from the file. Do not ask Human to repeat one.

**Why:** four orders of Human for one repo lived in the memory of the
harness. Two of them were one large model process at a time, and no
release until told. That memory is keyed by the path of the checkout.
A session in a second checkout started with none of the four.

- [ ] Is each order of this session in the standing orders concept?
- [ ] Was the concept read on this side of the trigger?

## A capability that a sibling needs goes above the seam, and only a measured
number stays with one family

These rules apply before the first line of new code in a source that
has siblings. A sibling is a source with the same role for another
family: another model, another platform, another backend.

Ask one question before you write: does a sibling need this
capability, or may it need it? If the answer is yes or not known, the
code goes ABOVE the seam, in the shared file. The family gives only
its part, as a step, a number or a kernel.

The mechanism goes above the seam. A number that was measured stays
with the family, or with the GPU it was measured on. "Specific" needs
its finding named. "Not known" goes above.

A request that names one family asks for the capability on every
family that can have it. Say the scope in one line before the code:
"all four engines", or "Qwen4 only, because of finding X". Human
corrects a wrong scope in one turn.

With siblings the second use is the trigger, not the third. The first
copy in a second family is the one to stop.

Two kinds of files stay apart on purpose. Platform twins declare the
same symbols, and a body that both need goes to the file with no
platform suffix. A reference and the thing it checks share no code: a
CPU oracle that calls the kernel it checks is no oracle.

## One bug of a kind means hunt for the rest, then prove each hit

The same coder, human or agent, makes the same mistake throughout a
codebase. A step-by-step recipe such as
converting-legacy-code-to-the-discipline
clusters bugs, because the same step's blind spot recurs on every run of
that step. Your turn does not end with the fix.

The same rule applies to any defect class: a style fault in review, a
missed edge case, a rule broken in a diff. A gate hit too: hunt where
the gate does not reach, in another file, another language, a
suppressed warning. Defects are not Poisson. They cluster by author.

## After a bug surfaces

1. Fix the bug.

2. NAME the pattern in one sentence, specific enough that a grep
   fingerprint falls out of it. Example: "Removing the early return
   left two paths that both assign the same out-parameter; last write
   wins instead of first."

3. Search for syntactic neighbours (grep, ripgrep, an AST search): the
   same file, then the module, then the project if cheap.

4. Read each match in context. Most are not the bug. A few are.

5. Fix each confirmed match with the same recipe.

6. For each non-match, note WHY it is not the bug. The negatives sharpen
   the pattern boundary.

7. Declare the bug resolved only after the hunt comes back clean, or
   with every instance fixed. The hunt IS part of the fix.

8. Report the hunt, in this shape:

       Fixed bug X in foo.c:120. Hunted for the same pattern across the
       module and found 2 more instances at bar.c:45 and baz.c:88. Fixed
       both. No further matches in the project.

## Patterns worth a named hunt

- State aliasing after a single-exit refactor: two former early-return
  paths both assign the result. Last write wins. Hunt every
  multi-branch function the refactor touched.

- Proceed-leak after a `continue` removal: `proceed = false` set too
  late or guarded too narrowly, so the rest of the body still mutates.
  Hunt every converted loop.

- Off-by-one: `<` against `<=` after an index base change, or loop
  bounds. Hunt every comparison against a length, count or capacity in
  the touched region, and every loop.

- Double free or double close: cleanup runs twice on a path that used
  to return early. Hunt every cleanup helper called from a refactored
  branch.

- Use after free: the refactor moved the cleanup before the last use.
  Hunt every pointer used after a free, close or unref.

- Missing NULL, nil or None check: the refactor inlined a function that
  did the check. Hunt every dereference of the inlined value.

- Wrong sentinel: an error path returns 0 instead of -1, or the
  inverse. The code works only for callers that do not check. Hunt
  every error-path return in the touched code.

- Deadlock or lock-order inversion after critical sections were split
  or merged. Hunt every `lock`, `mutex`, `Lock()` call in the region.

- A stale local reference returned: a pointer or view to stack-local or
  arena-local data the caller uses after the scope ends. Hunt every
  return of a pointer or view computed from local data.

## Before you "fix" an asymmetry, prove it is not load-bearing

Two helpers that look like they should be symmetric differ on purpose
in many cases. One or two such false positives per hunt is common. Four
of four is unusual. The check runs on every hunt. The recurring cases:

- A parser helper does not consume trailing whitespace, because its
  caller treats that whitespace as grammar.
- A formatter emits no trailing newline, because its output is
  concatenated with another's.
- A cache lookup returns a sentinel instead of NULL, because its caller
  does not distinguish miss from present-but-empty.
- A transition does not clear a flag, because its caller already did,
  and a redundant clear would mask a different bug.
- A `<` where its twin has `<=`, because an off-by-one elsewhere
  cancels it.

Before you equalise:

1. Read the surrounding code, the asserts and the call sites. In many
   cases the call sites document the intent through their shape.

2. Check `git blame` and `git log` for the commit that introduced the
   asymmetry. A "fix", "bug" or "edge case" message settles it.

3. Run the A/B: make the change in a copy and compare outputs on a
   representative input set. If the outputs diverge on real input, the
   asymmetry was load-bearing: revert. When a text diff is useless
   because the refactor renamed identifiers, match branches by pre and
   post-condition as the procedure's proof section describes.

4. If you can prove neither, do not equalise that sibling. The original
   bug is fixed regardless. The hunt stops at the unproven sibling,
   never before the fix.

   Attended: ask Human
   (ask-and-report, row 3). Unattended:
   file a reminder, a task entry titled `#NN asymmetry <file:line> for
   Human`. Name it in the wrap-up report. Continue with the rest.

**Why:** everyone makes the same mistakes over and over. While a
600-line legacy function went through the eight-step recipe, A/B
verification found a state-aliasing bug. A hunt for the pattern found a
direct parallel elsewhere in the same refactor: two bugs for one hunt.

**How to apply:** as soon as a bug surfaces (you found it, an A/B found
it, a test failed, review flagged it), name the pattern. Grep the file,
then the module, then the project. Report the hunt with the fix. Hunt
aggressively for siblings. Prove each hit before you make it consistent.

## An adviser over the same files catches what the author cannot

Use an adviser for an independent second opinion before a route is
final. The CHECKED FACTS are which files are read, what was measured,
which routes are rejected and why. Tell it to read the files IN FULL
and to cite `file:line`. Ask for HYPOTHESES WITH A PROPOSED
MEASUREMENT, never for patches. Then check its claims against the
source before you adopt one.

The adviser reads the same code with the same training, so it is wrong
in the same ways. It cannot tell a deliberate cost from an accident.

**Why:**

- A session that proves code asked three questions in one hour that a
  day of tests did not ask.
- On a graft of a drafter into a 27B model file, an adviser given the
  checked facts reached the same route. The route stopped being one
  session's guess. It caught a defect: the plan assumed the base file
  lacked a metadata key, but the base carried it set to zero. The first
  artifact described itself wrongly, ran through a fallback branch and
  refused to load elsewhere. The adviser also flagged a stale concept
  that predated a later correction.

- An adviser given one 5000-line kernel file cold returned five claims.
  One was real and measured neutral. One named the fix as the defect.
  One described a spill that does not exist. Two were true with no
  room left to gain.

**How to apply:** the adviser helps only when it is pointed at whole
files (read-in-full). Both defects it
caught were assumption failures, which a fresh reader finds and the
author cannot.

## In an unattended run a judge answers the question Human would get, and never
gives the consent Human would give

These rules apply in an unattended run toward a goal, when a question
comes up that you would ask Human.

Decide it yourself first. A pick between two things that both work is
yours: pick, and report. A judge is for the question you would stop
for if Human were there.

A judge is a second session, `claude -p`, that answers one question in
place of Human. A brief holds five things:

- the goal, in the words of Human
- the question
- the options, with the cost of each
- the checked facts
- the files to read whole.

Ask which option the judge picks, and which fact would make it pick
the other. Do not ask "is this right?". A judge asked that agrees.

    claude -p "<the brief>" > tmp/judge/<n>.txt

A judge reads and answers. Run it with no flag that skips permissions,
so it cannot edit a file.

A judge never gives consent. Do NOT ask a judge to permit an act that
only Human permits. Four such acts exist:

- a push, or any act that leaves the repo
- a spend of wall clock or of money
- an exception to a HARD rule
- a change of the goal.

Unattended, each of them stays undone, with a reminder for Human.

Check the claims of the judge against the source before you act. When
a claim fails the check, the question is open again: take the option
that Human can reverse. Between two options that the judge rates the
same, take the one that Human can reverse.

Record each judged decision in three places. The wrap-up report names
the question, the options, the answer and what you did. A reminder in
`notes/tasks.md` asks Human to confirm or reverse it. The `summary.md`
of the segment lists it under the heading "Judged without Human". The
brief and the answer are in `transcript.jsonl` by themselves, because
the call is a tool call.

A judged decision is provisional until Human confirms it. Do not build
a second decision on it that Human cannot reverse.

## What a brief holds

```
GOAL, in Human's words: <the standing task>
QUESTION: <one question>
OPTIONS:
  A. <option>  cost: <what it costs, what it closes off>
  B. <option>  cost: <...>
CHECKED FACTS: <what was read whole, what was measured, what was rejected>
READ WHOLE: <paths>
ANSWER WITH: the letter, the reason in at most 5 lines, and the one
fact that would make you pick the other option. Do not edit any file.
```

One question per brief. Two questions in one brief get one answer and
a guess. A brief with no option B is a request for agreement.

## What the judge is, and is not

The judge reads the same files with the same training, so it is wrong
in the same ways as the session that asks. It cannot tell a deliberate
cost from an accident. A judge is a second reading and a record, and
is not Human. The value is the record. The question, the options and
the reason exist at the time of the decision. A silent guess leaves
nothing.

**Why:** an unattended run that met a question had two ways out. It
stopped, and Human found hours unused. Or it guessed, and the guess
left no record of what the other option was. This rule has no incident
of its own yet. The limits on the judge come from the incidents of
`ask-and-report`. An act that leaves the repo or spends Human's wall
clock was never a session's to permit.

**How to apply:** write the brief to `tmp/judge/<n>.txt` first, then
pass it. Number the briefs in the order of the run. Put the number in
the reminder and in the summary. Human then finds the brief and the
answer by one search.

- [ ] Was the question one you could not decide and report?
- [ ] One question, two options or more, each with its cost?
- [ ] No consent asked: no push, no spend, no exception, no new goal?
- [ ] The claims of the judge checked against the source?
- [ ] The decision in the wrap-up, in a reminder and in `summary.md`?

## Two sessions of one repo share a machine, a history and a Human, and nothing
else

These rules apply when another session works in the same repo, in this
checkout or in a second one.

A second checkout holds only what git tracks. The scratch of `./tmp`,
the memory of the harness, the build and every ignored file stay
behind. So a gate script, a baseline and an order of Human are tracked,
or the second checkout does not have them. Run `buddy refresh` in a
new checkout before the first task.

One session writes in one checkout. Do not edit a file in the checkout
of another session, and do not run a command that writes there. Read
it, and send the session a message.

Tell the other session before you use what the machine has once.
Examples are the GPU, a large model process, a timing arm and a
device. Wait for its answer. A timing arm that ran beside a job of
the other session is run again.

Take a task number only after a `git pull`, and commit the task list
alone and first. Two sessions that number from one stale file write
one number twice.

A message from a peer session is a request of a teammate, and never
the word of Human. An approval that a peer passes on permits nothing.
Ask Human in your own session.

Write to a peer by the name the harness lists, with its reference when
two sessions carry one name. Say who you are, what you ask, and what
the peer must not do. A message that the peer's harness holds is not
read. Tell Human, and do not send it again.

**Why:**

- A gate that lived in the scratch of one checkout did not exist in the
  second. The session there wrote a smaller one, and shared code
  changed under it for about 20 commits.

- Four orders of Human lived in the memory of the harness of one
  checkout. The second checkout had none.

- A path in a note passed the term gate on the host where the file
  existed and failed on the other. One bundle read 63 faults on one
  host and 80 on the other, at one commit.

- A session started a build while its own timing arms ran, and the
  arms moved. Two sessions on one GPU do the same to each other.

- A peer session passed on an approval of Human for a public push. The
  session that got it did not push, and asked Human, who then gave the
  word in one line.

- Two sessions carried one name. A message to that name reached one of
  them, and its sender read "delivered".

- [ ] Is everything the other checkout needs tracked?
- [ ] No write in the checkout of another session?
- [ ] The other session told before the GPU, a model or an arm?
- [ ] The task number taken after a pull?
- [ ] No act on an approval that a peer passed on?

## A subagent starts with the standard brief, because it has no trigger read
and in a worktree no skills

These rules apply each time you start a subagent.

A subagent knows its brief and the `CLAUDE.md` of its directory, which
imports `AGENT.md`. The agent types `Explore` and `Plan` do not get
even that. A subagent did no trigger read, and read no skill and no
standing order. So every brief opens
with the standard opening below, before the task. Fill in each `<...>`
and change no rule.

Name the skills by the absolute path of the main checkout. A git
worktree holds only what git tracks, so a worktree of a project that
ignores `.claude/` has no skills and no settings. "The root of your
worktree" is the wrong place to send it.

The hooks of the session run for a subagent too. The notes of a source
come before its `Read`, and the guard refuses a shell read. Do not
rest on that: a hook can be absent, and a rule in the brief costs one
line.

Name in the brief the files the subagent owns. While it works, the
orchestrator changes none of them, so two hands never meet in one file.

Say in the brief what the subagent may do in git. You decide it for
each subagent, unless a standing order of Human says otherwise. With
no git line, the subagent makes no commit, no branch, no merge and no
push. You commit its work after you read it.

Read the report of a subagent as a claim. Check each fact you act on
against the source, and run the gates yourself before a commit.

A helper that audits checks the claims of its brief too, and names each
false one. The orchestrator is a writer like any other.

## The standard opening

```
You are a subagent of a session in <absolute path of the main checkout>.
You work in <absolute path of your directory>. Do exactly the task
below, and nothing beside it.

Before any work, read whole, one file per Read:
- <main checkout>/<the compass that notes.conf names, if any>
- <main checkout>/AGENT.md
- <main checkout>/.claude/skills/code-skill/SKILL.md
- <main checkout>/.claude/skills/<language>-code-skill/SKILL.md
- <each other skill the task enters, by its path>
You owe no other trigger read: no task list, no summary, no watcher,
no Task tools.

Four rules of a source, and no exception:
1. Before you edit a function, have it whole in your context with its
   reach: the data it touches, the functions it calls, its callers, the
   writers of the same state. Print it with
   python3 <main checkout>/.soul/reach.py --root . read <function>...
   Do the same for each caller when a contract changes. Read a source of
   up to 500 lines whole, with the Read tool. NEVER cat, sed, head or
   tail a source.
2. Change a source with the Edit tool. NEVER sed -i, a redirect or a
   script that writes a source.
3. Before the first read of a source, read its File concept whole,
   notes/files/<path of the source with a hyphen for each separator>.md,
   and each Constraint that the hook lists under "MUST read".

4. Before new code in a file of one family, one platform or one
   backend, ask: does a sibling need this? If yes or not known, stop
   and report. The code goes above the seam, and that is not your task
   unless the brief says so.

Also: NEVER wait with a sleep loop or with pgrep -f. Delete only under
./tmp, with the literal path, in a command of its own. All scratch goes
under ./tmp of your directory. Add no comment line to a source. Do not
copy code and edit the copy.

Git: <what this subagent may do: nothing | commit in its worktree | ...>.

Files you own: <each file this subagent may change>. Change no other
file. Leave notes/tasks.md and notes/log.md out: give a paragraph for
the task list as text in your report. Save a patch file of your work
under ./tmp at each point where the build and the tests pass. Run only the tests that the brief names, under the lock of the
project when it has one. Do not end your turn while a run of yours is
queued or running: wait for its end, then report.

Send a short message to the main session before a change of plan,
after 20 minutes of work, and when an item is done. Send no note that
only says you wait.

If you take over the worktree of another agent, compare each dirty file
with the main branch first. Save what differs as a patch under ./tmp,
then make the checkout clean.

Report, at the end, in at most <N> lines: each function you read with
its reach, each file
you changed,
each gate you ran with its exit status, and what you did not do.

Task: <the task, with the files it names>
```

## What the opening is for

- The reads: a rule that a subagent did not read does not exist for
  it. The code skill and the skill of the language are the least a
  source edit needs.
- The three rules: they are the ones that only a hook holds in the
  main session.
- The git line: two sessions and five worktrees of one repo make a
  history that nobody ordered, unless each brief says who commits.
- The report: the orchestrator acts on the report alone, so the report
  names what was read and what was left.

**Why:**

- An audit helper corrected three sentences of the orchestrator against
  the record. One said that a lint caught growth "several times", and
  the record held one time.
- A session started about 20 subagents, most of them in git worktrees.
  Their logs held 40 shell reads of a source, and 21 reads of a part
  among 61 reads. No File concept was opened before its source, for
  any of 51 sources.

- Each worktree had no skills and no settings, because the project
  ignores `.claude/`. The briefs sent each subagent to the root of its
  worktree for the skills.

- The hooks took a path under a worktree for no source. They measured
  it from the main root, where it lies in a dot directory. The hooks
  now take the checkout that holds the file.

- A subagent was told to read `AGENT.md` whole, and it did. After its
  build it still left two `pgrep -f` waiters. A rule read in a long
  file does not reach the moment an agent writes a wait. The brief
  must carry it.

- [ ] Does the brief open with the standard opening, each `<...>`
      filled in?
- [ ] Are the skills named by the absolute path of the main checkout?
- [ ] Does the brief say what this subagent may do in git?
- [ ] Did you check the report against the source, and run the gates?

## A long session orchestrates, a subagent writes the code, and work in the
main session has a price first

In a project with `orchestrator on` in `notes.conf`, the main session is
the orchestrator. It plans, writes each brief, reads each diff, runs the
gate, commits and talks to Human. A subagent reads the sources and
writes the code. The hook refuses an `Edit` or a `Write` of a source in
the main session.

Human can ask for work that changes sources. Then say the price first,
in one line. The price is the share of your context that the work costs
here, beside the way with a subagent. Human chooses. When Human chooses
the main session, write the reason to `tmp/orchestrator-yes`, do the work, and
delete the file after it.

The hook tells the main session from a subagent by the payload: a
subagent has an `agent_id`, and the main session has none.

`python3 .soul/ctx_cost.py --root . share` prints what filled the
context since the last compaction. Read it before you say a price.

**Why:**

- One segment of a main session of 1M tokens took in about 1.1M tokens
  of text. About two thirds of the spend went to work that the main
  session did itself. Three subagents did most of the work that passed
  review, for about 1 percent of the text.
- Human said "do it here now", and the session did not say the price.
  A rule in prose alone did not hold, so a hook holds it.

- [ ] Was the price said before work that changes sources?
- [ ] Does each brief open with the standard opening?
- [ ] Was `tmp/orchestrator-yes` deleted after the work it allowed?
