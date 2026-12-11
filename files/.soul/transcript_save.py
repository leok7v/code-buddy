#!/usr/bin/env python3
"""Save a slim copy of a session transcript under .transcripts/.

    transcript_save.py [--root <project>] <transcript.jsonl>
    transcript_save.py --hook

The transcript of the harness holds every byte the session read. The
copy keeps what was said and done, and names what was read. A segment
is the run of records between two compactions. Each segment is one
directory, .transcripts/<YYMMDD-HHMM>/, named for the local time of its
first record. The file there is transcript.jsonl.

The first line of the file is a header. The header holds the session,
the number of the segment, the first and the last time, and the path
of the source. It also holds one entry per file that the segment read
or wrote, with the `file://` URL of the file.

For a file that git tracks, the entry holds the last commit of the
file, and the unified diff against HEAD when the file differs. The
commit and the diff are those of the time of the save, not of the read.

Every other line is one record: the time, the role and the text. A
message that Human sent in the middle of a turn is a record of the
user too. A
tool call keeps its name and its input. The result of a `Read` and the
content of a `Write` become the URL of the file. The result of a web
fetch becomes its URL. Any other result is kept up to CAP characters,
half from its head and half from its tail.

A subagent leaves two records: the brief it was given, as the input of
the call, and its report, whole. The records of its own thread are not
kept. The session acted on the report, not on what the subagent read.

Every text passes through the patterns of secret_lint.py, and a secret
shape becomes its kind. Each line of tmp/redact.txt is masked as a
literal, for a secret that has no shape.

The script writes a file again only when its text differs. The files
that the agent writes beside it stay: episodes.jsonl, concepts.json
and summary.md. `--hook` reads the hook payload on stdin and takes
`transcript_path`. The root is CLAUDE_PROJECT_DIR, else the cwd. The
last line of the output names the directory of the open segment and
the files that are owed there. Exit 0.
"""

from __future__ import annotations

import datetime
import json
import os
import pathlib
import subprocess
import sys

if "--hook" in sys.argv and os.environ.get("CLAUDE_PROJECT_DIR"):
    os.chdir(os.environ["CLAUDE_PROJECT_DIR"])

import okfconf  # noqa: E402
import secret_lint  # noqa: E402

ROOT = okfconf.root(sys.argv)
OUT = ROOT / ".transcripts"
NAME = "transcript.jsonl"
OWED = ["summary.md", "episodes.jsonl", "concepts.json"]
CAP = 4000
DIFF = 400
READS = {"Read", "NotebookRead"}
WRITES = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
WEB = {"WebFetch", "WebSearch"}
REPORTS = {"Agent", "Task"}
BODY = {"content", "new_source"}
QUEUED = "queued_command"
REDACT = ROOT / "tmp" / "redact.txt"


def records(path):
    """The user and assistant records of the main thread, in file
    order, with the messages Human sent in the middle of a turn."""
    out = []
    with open(path, errors="replace") as lines:
        for line in lines:
            try:
                one = json.loads(line)
            except ValueError:
                one = {}
            queued = (one.get("attachment") or {}).get("type") == QUEUED
            if (one.get("type") in ("user", "assistant") or queued) \
                    and not one.get("isSidechain"):
                out.append(one)
    return out


def segments(found):
    """The records in runs. A compaction summary opens a new run."""
    out = [[]]
    for one in found:
        if one.get("isCompactSummary") and out[-1]:
            out.append([])
        out[-1].append(one)
    return [run for run in out if run]


def git(*args):
    """The output of one git command at the root, or an empty string."""
    run = subprocess.run(["git", *args], cwd=ROOT, capture_output=True,
                         text=True)
    return run.stdout.strip() if run.returncode == 0 else ""


def url(path):
    """The `file://` URL of an absolute path, else the path as given."""
    one = pathlib.Path(path)
    return one.as_uri() if one.is_absolute() else path


def entry(path):
    """What the header says of one file: its URL, and for a tracked file
    its last commit and its diff against HEAD."""
    out = {"url": url(path)}
    one = pathlib.Path(path)
    rel = one.relative_to(ROOT).as_posix() if one.is_relative_to(ROOT) \
        else ""
    commit = git("log", "-1", "--format=%H", "--", rel) if rel else ""
    diff = git("diff", "HEAD", "--", rel).splitlines() if commit else []
    if commit:
        out["commit"] = commit
    if diff:
        cut = [f"... {len(diff) - DIFF} lines cut ..."] \
            if len(diff) > DIFF else []
        out["diff"] = "\n".join(diff[:DIFF] + cut)
    return out


def clip(text):
    """A text of at most CAP characters, cut in the middle."""
    half = CAP // 2
    return text if len(text) <= CAP else (
        f"{text[:half]}\n... {len(text) - CAP} characters cut ...\n"
        f"{text[-half:]}")


def flat(content):
    """The text of a content: a string, or a list of blocks."""
    blocks = [content] if isinstance(content, str) else content or []
    return "\n".join(one if isinstance(one, str) else one.get("text", "")
                     for one in blocks)


def call(block, calls, files):
    """The record of one tool call. The call is kept by its id for its
    result, and its file is kept for the header."""
    name = block.get("name", "")
    given = dict(block.get("input") or {})
    path = given.get("file_path") or given.get("notebook_path") or ""
    calls[block.get("id")] = (name, given)
    if path and name in READS | WRITES:
        files[path] = True
    kept = {key: url(path) if key in BODY and name in WRITES else value
            for key, value in given.items()}
    return {"tool": name, "input": kept}


def result(block, calls):
    """The record of one tool result. A file or a page that was read is
    its URL. The report of a subagent is whole. Any other text is
    clipped."""
    name, given = calls.get(block.get("tool_use_id"), ("", {}))
    path = given.get("file_path") or given.get("notebook_path") or ""
    if name in READS and path:
        text = url(path)
    elif name in WEB:
        text = given.get("url") or given.get("query") or ""
    elif name in REPORTS:
        text = flat(block.get("content"))
    else:
        text = clip(flat(block.get("content")))
    return {"role": "tool", "tool": name, "result": text}


def slim(one, calls, files):
    """The records that one record of the harness becomes."""
    queued = one.get("attachment") or {}
    content = queued.get("prompt") if queued.get("type") == QUEUED \
        else (one.get("message") or {}).get("content")
    role = "summary" if one.get("isCompactSummary") \
        else "user" if queued else one.get("type")
    blocks = [{"type": "text", "text": content}] \
        if isinstance(content, str) else content or []
    out = []
    for block in blocks:
        kind = block.get("type")
        if kind == "text" and block.get("text", "").strip():
            out.append({"role": role, "text": block["text"]})
        elif kind == "tool_use":
            out.append({"role": role, **call(block, calls, files)})
        elif kind == "tool_result":
            out.append(result(block, calls))
    return [{"t": one.get("timestamp", ""), **each} for each in out]


def stamp(when):
    """YYMMDD-HHMM in local time from an ISO time, or a row of zeros."""
    try:
        at = datetime.datetime.fromisoformat(when.replace("Z", "+00:00"))
        out = at.astimezone().strftime("%y%m%d-%H%M")
    except ValueError:
        out = "000000-0000"
    return out


def place(name, session):
    """The directory of a segment. A directory that another session
    holds under the same minute is left alone."""
    out = OUT / name
    held = out / NAME
    head = json.loads(held.read_text().split("\n", 1)[0]) \
        if held.exists() else {}
    other = head.get("session", session) != session
    return OUT / f"{name}-{session[:4]}" if other else out


def clean(text):
    """The text with every secret shape masked, and every line of
    tmp/redact.txt masked as a literal."""
    out = secret_lint.masked(text)
    named = REDACT.read_text().splitlines() if REDACT.is_file() else []
    for literal in (one.strip() for one in named):
        dumped = json.dumps(literal)[1:-1]
        out = out.replace(dumped, "<redacted>") if literal else out
    return out


def saved(run, number, source):
    """Write one segment when its text differs. The directory and the
    count of its records."""
    calls, files = {}, {}
    lines = [each for one in run for each in slim(one, calls, files)]
    session = run[0].get("sessionId", "")
    head = {"session": session, "segment": number,
            "start": run[0].get("timestamp", ""),
            "end": run[-1].get("timestamp", ""), "source": str(source),
            "files": [entry(path) for path in sorted(files)]}
    text = clean("\n".join(json.dumps(one)
                           for one in [head] + lines) + "\n")
    where = place(stamp(head["start"]), session)
    target = where / NAME
    if not target.exists() or target.read_text() != text:
        where.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
    return where, len(lines)


def source(argv):
    """The path of the transcript: from the hook payload on stdin, else
    the first argument that is no flag."""
    if "--hook" in argv:
        try:
            payload = json.load(sys.stdin)
        except ValueError:
            payload = {}
        out = payload.get("transcript_path", "")
    else:
        named = [a for a in argv[1:] if not a.startswith("--")
                 and argv[argv.index(a) - 1] != "--root"]
        out = named[0] if named else ""
    return pathlib.Path(out).expanduser() if out else None


def main(argv):
    path = source(argv)
    runs = segments(records(path)) if path and path.is_file() else []
    done = [saved(run, number, path)
            for number, run in enumerate(runs, 1)]
    if done:
        where, count = done[-1]
        owed = [one for one in OWED if not (where / one).exists()]
        rel = where.relative_to(ROOT).as_posix()
        print(f"transcript: {rel}/ holds {count} records in segment "
              f"{len(done)}; owed there: {' '.join(owed) or 'nothing'}")
    else:
        print(f"transcript: no record in {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
