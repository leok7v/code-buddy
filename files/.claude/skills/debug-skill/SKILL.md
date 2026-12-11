---
name: debug-skill
description: "How to find a defect: read the log first, one gated diag sink,
  flush, transcripts, knobs on argv, and a UI app driven by a script. Use
  when a behaviour differs from the intent, and before you add a log line."
---

# debug-skill

<!-- generated 2026-12-11, origin commit 1626a0d -->

Read this file whole when a behaviour differs from the intent, and before you
add a log line. The file is one skill of the discipline in `AGENT.md`. The file
is generated, and its home is `github.com/leok7v/code-buddy`. Do not edit the
file here.

## Debug from what the product wrote, with a log that is gated, flushed and
driven from argv

These rules apply when a behaviour differs from the intent. They also
apply before you add a diagnostic, a log line or a launch knob to a
product.

Read before you run. A log, a transcript or a crash report that
already exists costs seconds. Read it whole before the first
hypothesis. Check that the file is of this run: compare the time of
its first line with the launch.

Reproduce in the configuration of the product. Use the Release build,
the launcher of the OS and the settings the product runs with. A
debugger, an IDE launch and a bare tool each change the behaviour under
test. A repro in a command-line tool carries the configuration of the
app, or it tests another program.

One sink for diagnostics, shared by the app and its tool. Every line
carries a category, a time and its file and line. A master switch and
the category gate each line. A fault ignores the gate and always
prints. With the switch off the product writes no file.

Flush a diagnostic line whole before the next step runs, so a crash
does not take the last line with it. Do not write a line per item on a
hot path. Count there, and write one line per turn.

A knob is a registered flag on argv. The order is argv, then the
stored preference, then the default in the registry. Do not read a
knob from an environment variable. A Release build on a device, or one
launched by hand, has no environment to set.

Give a UI app a script on argv that drives it with no hand on it. Each
step writes one line to the log, and the last line is a marker. Launch
with the launcher of the OS, wait for the marker, then read the log
and capture the screen yourself.

## The order of a hunt

1. Read what exists: the log of the failed run, the transcript, the
   crash report. Name the last line that is right and the first that is
   wrong.

2. Reproduce with the smallest script that still fails, in Release,
   through the launcher of the OS.

3. Prove the run is live before you read its log. A healthy launch
   writes a known line soon after its first line. Without that line the
   instance is inert: launch again.

4. State one hypothesis and the line of the log that would refute it.
   Add that line under a category if the log lacks it.

5. Change one thing. Run the same script. Compare the two logs.

6. Fix the cause, then hunt the siblings of the defect.

7. Keep the diagnostic under its category, or remove it. Remove every
   scratch print before the commit.

## The log

- One file with a stable name holds the latest run. The run before it
  is archived under its time and pruned after a day. A stable name is
  what a script, a device pull and a `Read` can find.

- A launch that fails leaves the file of the run before it. That file
  reads like a fresh result. The time in its first line says which run
  wrote it.

- A burst of lines can be one event that several reporters saw. Count
  events, not lines. Place an event by its report time less its
  duration.

- A hook that a switch turns on is installed always and tests its gate
  inside. A hook installed under an `if` reads the gate once, at launch.

- A write to stderr from a UI app can fail. On some systems the
  failure is an exception that no handler of the language catches. Use
  the write that returns its error, and ignore the error.

- Two test runs, or a test run beside a scripted run, share one log
  folder. One archives the file the other polls. Run them one after
  the other.

## The transcript

The transcript is the verbatim record of what crossed a boundary: what
the model wrote, what the server sent, what the parser was given. Keep
it apart from the diag log and under its own category. A defect on the
screen is then one of two kinds. The transcript is wrong, and the
producer is at fault. The transcript is right, and the renderer is at
fault. Read the transcript before you open either source.

## Flush

Output into a pipe or a file is block-buffered. The lines of the last
block are in memory when the process dies, so the log ends before the
defect. Three repairs, in the order of preference. Write each line
with one unbuffered write. Flush after each line. Run under a pty,
which makes stdio line-buffered.

The cost is one system call per line. On a path that runs per token,
per frame or per sample that cost is the defect. Keep a counter there
and report it once, from the code that ends the turn.

## Knobs on argv

A registry declares each knob once: its name, whether it takes a value,
its default and one line of help. Every reader asks the registry. The
app and its tool share the registry, so both answer the same names. A
settings switch writes the stored preference under the name of the
flag, so a launch argument outranks the switch for one run.

An environment variable is right in one place: a test runner that
passes an environment cleanly and argv badly. Such a variable is for
tests only, and the registry does not know it.

## A UI app that a script drives

The script is a list of steps on argv. A step sends a text, opens a
new document, reopens the last one, opens a screen or waits N seconds.
The app waits until it is ready, then runs the steps in order. Each step
writes a line with its number, its text, its time and the state after
it. The last step writes the marker.

- Launch through the launcher of the OS, on macOS `open -n <app> --args
  <knobs>`. An exec of the binary brings up no window in some apps, and
  a run with no window proves nothing.

- Choose the configuration with a knob, never with an edit of the
  preferences file. An app rewrites that file from memory when it
  exits.

- A UI app whose window is minimized or absent can sit idle with no
  crash and no error. The live-run line of step 3 catches it.

- End the instance before by its process id or by the path of its
  build. A kill by name also ends a test host that shares the name.

- Capture the screen after the marker, then `Read` the picture. A
  capture before the marker shows half of an answer.

- On a device, pull the log as one file by its exact name. Read the
  exit status of the copy tool itself, not of a wrapper.

**Why:**

- Seven stall lines in one log were read as seven stalls. They were
  one stall of 888 ms, reported once per queued ping.

- A launch stall of up to 888 ms was chased as a defect. Every run
  with the stall was a launch from the IDE. Four launches through
  `open -n` showed none.

- Ten runs of the exec'd binary showed no stall and proved nothing,
  because no window came up.

- A model made no tool call in the tool and every wrong call in the
  app. The tool ran with a system text of 30 characters and the app
  with one of 490.

- About 25 knobs were environment variables. Only an IDE scheme or a
  shell `export` reached them, so the instrument could not be aimed at
  a Release build on a device.

- A decode path reported memory per token: 86 synchronous writes a
  second at 43 tokens a second. The reports were the cost they
  measured.

- A debug write to stderr killed an app on a device at its 32nd token.
  The old write call raised an exception that the language cannot
  catch.

- A test run archived the log of a scripted run from under the loop
  that polled it. A five-model run sat twenty minutes on a model that
  was long finished.

- Two launches ran the old model after the preferences file was pushed
  with a new one. The app rewrote the file when it exited.

- A background run with its output in a file showed an empty log for
  five minutes and looked hung. The lines were in a buffer.

- [ ] The existing log and transcript read whole, and their time
      checked against the run?
- [ ] Reproduced in Release, through the launcher of the OS, with the
      configuration of the product?
- [ ] One hypothesis, one change, the same script before and after?
- [ ] Each new diagnostic under a category, flushed per line, and off
      every hot path? No scratch print left?
- [ ] Each new knob in the registry and on argv, none in the
      environment?
