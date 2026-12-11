---
name: transcripts-search-skill
description: "How to search .transcripts/ for what an earlier session said or
  decided: summaries, episodes, concepts, then records. Use before you ask
  Human what an earlier session said or decided."
---

# transcripts-search-skill

<!-- generated 2026-12-10, origin commit c66e031 -->

Read this file whole before you ask Human what an earlier session said or
decided. The file is one skill of the discipline in `AGENT.md`. The file is
generated, and its home is `github.com/leok7v/code-buddy`. Do not edit the file
here.

## Search the saved transcripts before you ask Human what was said

These rules apply when the work needs what an earlier session said,
decided or tried. Search `.transcripts/` before you ask Human to say it
again. Search too when a concept states a rule and not its reason, and
when Human says "we discussed this".

Search from the small file to the large one, and stop at the first
that answers. Name the path in each command: `rg` skips a hidden
directory unless the path is named.

1. The summaries: `grep -il <word> .transcripts/*/summary.md`. Read
   each summary that matches, whole. A summary is at most 60 lines.

2. The episodes: `grep -ih <word> .transcripts/*/episodes.jsonl`. One
   line is one episode, with its topic, what was asked, what was done
   and why.

3. The concepts: `grep -l <path of the concept> .transcripts/*/concepts.json`.
   The answer is every segment that read or changed the concept.

4. The records: take `from` and `to` of the episode, and read the
   lines of `transcript.jsonl` between those two times. Do not read a
   whole `transcript.jsonl`. It can run to a megabyte.

A transcript says what was said at that time, and does not say what
is true now. Check a claim against the source and the notes before you
act on it. A decision in a transcript that no concept holds is a gap:
write the concept, with the incident in its Why.

Never edit a file under `.transcripts/` of a closed segment. Quote a
transcript to Human with its directory and its time.

## The files of one segment

- `transcript.jsonl`: the header, then one record per line with its
  time `t`, its `role`, and a `text`, a `tool` with its `input`, or a
  `result`. A file that was read is a URL in the record and an entry in
  the header, with its commit.
- `summary.md`: the subject, what was done and why, what is open.
- `episodes.jsonl`: one episode per line.
- `concepts.json`: the concepts the segment touched, and the ideas no
  concept holds yet.

The directory name is the local time of the first exchange,
`YYMMDD-HHMM`, so `ls .transcripts/` is in the order of time. The
newest directory is the segment before this one, or this one.

## Find the lines of one episode

The records carry the time in `t`, in the order of the file. One
command prints the records of an episode:

```sh
python3 -c "import json,sys;[print(l,end='') for l in open(sys.argv[1]) if sys.argv[2] <= json.loads(l).get('t','') <= sys.argv[3]]" .transcripts/<dir>/transcript.jsonl <from> <to>
```

To read a file as the session saw it, take its commit from the header
and run `git show <commit>:<path>`. When the entry has a diff, the
session saw the commit with that diff applied, as of the save.

## What a transcript is not

A transcript is not a concept. No gate reads it, no `sources:` binds
it, and its prose is not held to the writing rules.

## Which repo tracks its transcripts

A transcript holds paths of one machine and whatever a tool printed.
So the name of the repo decides. A repo whose directory name ends in
`.devs` is private by convention, and git tracks its `.transcripts/`.
Commit a segment with the work it records. The save masked its
secrets, and the hook checks every staged line again.

Every other repo has
`.transcripts/` in `.gitignore`, and its pre-commit hook refuses a
staged file under it. The public mirror of a `.devs` repo never
carries the directory.

The suffix is the test because a session can read it offline. The
visibility of a remote needs a network, a login and one command per
host. When the suffix and the remote disagree, a `.devs` repo with a
public remote, report it to Human before the next commit.

**Why:** what an earlier session said was on record in one place: a
file of megabytes under the home directory of one machine. No session
searched it, so Human said a decision again. A summary after a
compaction keeps what was concluded and drops why.

- [ ] Summaries searched before episodes, episodes before records?
- [ ] No whole `transcript.jsonl` read?
- [ ] Each claim checked against the source as it is now?
- [ ] A decision that no concept holds written as a concept?
