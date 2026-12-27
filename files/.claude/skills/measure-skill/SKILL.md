---
name: measure-skill
description: "The nine rules a number passes before it is cited: Release
  builds, interleaved arms, a control, and the conditions beside the number.
  Use before you cite, compare or record a number."
---

# measure-skill

<!-- generated 2026-12-26, origin commit b17144f -->

Read this file whole before you cite, compare or record a number. The file is
one skill of the discipline in `AGENT.md`. The file is generated, and its home
is `github.com/leok7v/code-buddy`. Do not edit the file here.

## A number is a measurement only under the conditions that produced it

HARD. A number that breaks one of these rules is not cited, not compared
and not written into a concept. Before you type a number into a reply or
a concept, ask which of the nine it could fail. If it could fail one,
then you owe the run again, not the sentence.

1. NEVER cite a Debug number. `swift build`, `swift test` and an Xcode
   Debug scheme are `-Onone`. Measured: 100x slower on pure-Swift
   compute and 75x on synthesis. Build Release before any timing, and
   before any behavioural session with a person. A Debug app invents
   hangs and stalls that look like bugs.

2. Interleave the arms and cool between them. A before/after taken as
   two blocks measures the temperature of the machine. Run A B A B with
   a fixed idle before every arm, 90 to 120 s on a fanless machine.
   Uncooled, the order of three prefill numbers inverted and every
   decode fell 30 percent.

3. Carry a control that must not move. An arm that changes nothing on a
   tensor the change does not touch proves the machine held still.
   Without it, a 3 percent win is a 3 percent change in the machine
   state, not an effect of the code change. The machine changes in two
   ways. Its temperature moves, on a fanless machine. Its TDP (thermal
   design power) roofline and power cutoff move, on any machine.

4. Discard the first read. The first touch of a tensor, a model or a
   page is a page-in, and it settles into a bistable pair with no
   pattern. Warm every arm. Time the later picks.

5. Compare pairs from one run only. A column recorded yesterday against
   a column measured today is two builds or two machine states. One day
   apart, the same three files read 52/30/51 and 42/43/43, and the SHAPE
   changed, which no thermal story explains.

6. A recorded number is an argument, not a fact. Two runs of one
   configuration must agree to the printed digit. Only then does a
   delta between arms mean anything. On a 27B model, llama-bench prints
   a spread of 28 to 47 percent of its own mean. That spread makes parity the
   honest reading and a win unclaimable.

7. A static count does not measure. An instruction count from a
   disassembler says what the compiler emitted, not what it costs. A
   hoist that removed 28 adds per row measured one tick slower.
   Disassembly answers registers, spills and loop size. The bench
   answers time.

8. Write the conditions beside the number: machine, build, file, prompt
   length, cooling, reps, which arm is which. A number without them
   cannot be reproduced and cannot be retracted, only believed.

9. Run nothing heavy beside an arm: no build, no test, no other model
   process, no other session on the GPU. Check for such a process before each
   arm, by the name of its command. Run an arm again when one started
   inside it.

A gain smaller than the spread of two runs of one arm is not a gain.
Write "no difference measured", and do not write the two numbers as a
win.

Two checks stand beside the nine. Before two arms are compared, compare
their first prompt byte for byte. A difference that equals one step of
the storage type, such as 2^-7 for a half float, is a rounding. Measure
it after N repeats, because a rounding that repeats adds up.

**Why:** the findings of one performance engine carry seven retractions
in five weeks, through 2026-09-12, and each traces to one rule above. A
Debug binary was read as a hang. A 2.5x gap was a recorded column
against a live one. A kernel win was an uncooled pass. In a performance
engine the measurement is the product, and a wrong one costs a week in
the wrong kernel.

- A chat template wrote the wall clock into the prompt. Two arms
  differed at turn 2, before the thing under test happened, and a model
  stayed off for six hours on that.
- A difference of 0.0078 was one step of a half float. Its error grew in
  a straight line with the repeats, and only a peer session saw it from
  the number.

A session started a Release build while its own timing arms ran on the
GPU, and the load of the build moved the arms. The same session cited
17.0 ms against 16.7 ms as a gain, from warm runs in turn, with no idle
and no control arm. The rules stood in a skill, and the one line of
`AGENT.md` named only the Debug build and the conditions.

- [ ] Release build, arms interleaved, an idle before each arm?
- [ ] A control arm that did not move?
- [ ] Two runs of one arm that agree, and the gain above their spread?
- [ ] No build and no other heavy job beside an arm?
- [ ] The conditions beside the number?
