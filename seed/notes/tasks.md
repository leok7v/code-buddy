---
type: Reference
title: The task list, the record of every task open and closed
description: Open tasks with their state, what they wait on and their
  next step; the closed tasks are in tasks-closed.md. The harness task
  list is a view of this file, and tmp/STATE.md is the resume thread.
generated: { by: <who>, at: <ISO time> }
---

This file is the record. The harness task list (the Task tools, the
TUI) is a view of it, per session and per host, and a `/clear` empties
it. A session re-creates every open task there, the number first in the
subject. A task that opens, moves or closes changes this file in the
same commit. Numbering continues from the highest number in this file
and in `notes/tasks-closed.md`.

`tmp/STATE.md` is the resume thread: gitignored, host-local, the
in-flight detail (waiter ids, pids, markers, log paths). Read it on the
trigger when it exists. Keep it current before every long wait, so a
compaction loses nothing.

## Open

In the order to work them. Per task a `### #NN subject` heading, then
a `Status:` paragraph, a `Waits on:` line and a `Next step:` line.

### #1 Finish the install of the discipline

Status: the files are written. The steps that stay the agent's are
open. The `generated:` lines of the stubs still hold placeholders, so
`okf_lint.py` fails until they are filled in.

Waits on: nothing.

Next step: read `notes-skill` whole, and do its "Bootstrap" steps. Fill
in `notes.conf`: the URL prefix, the covered sources, the comment
prefix. Fill in the project sections of `CLAUDE.md`. Write one `File`
concept per covered source.

Run every gate to exit 0 and break one on purpose. Report, and close
this task. Do not commit before Human looks.

## Closed

A closed task is one row of `notes/tasks-closed.md`. That file is the
record of closed work, and the trigger does not read it.
