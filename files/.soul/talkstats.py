#!/usr/bin/env python3
"""Talk statistics of a session, for the status line and a log.

    talkstats.py <transcript.jsonl> <project dir>     print the report

A project opts in with <project>/tmp/talkstats.start, one ISO time.
The tool counts the exchanges after that time. An exchange is one human
message and the agent work that answers it.

Human: read is the agent text since the previous human message. Write
is the own text without pasted blocks. Gap is the time from the last
agent row to the message.

Agent: out is the output tokens of the usage records. Visible is the
text blocks, and hidden is the rest, thinking and tool arguments. Work
is the time from the message to the last agent row.

The rates come from a least squares fit, gap = a*read + b*write + c,
with a, b and c held at zero or above.
The fit shows once there are 5 exchanges. A gap of 1800 s or more is a
break, not a turn, and stays out of the rates. A closed exchange has a later
human message. Each closed exchange goes to <project>/tmp/talkstats.tsv
once, keyed by the message uuid.
"""

import json
import os
import re
import sys
from datetime import datetime

DIM = "\033[2m"
RESET = "\033[0m"
PASTED = re.compile(r"<pasted_content[^>]*>.*?</pasted_content[^>]*>", re.S)
REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
MACHINE = ("<task-notification", "[SYSTEM NOTIFICATION", "<command-",
           "<local-command")
BREAK = 1800
HEAD = "uuid\ttime\tgap_s\tread_tok\twrite_tok\tpasted_tok\t" \
       "work_s\tout_tok\tvisible_tok\thidden_tok\n"


def stamp(text):
    return datetime.fromisoformat(text.strip().replace("Z", "+00:00"))


def texts(message):
    content = message.get("content")
    parts = [content] if isinstance(content, str) else \
        [p.get("text", "") for p in (content or [])
         if isinstance(p, dict) and p.get("type") == "text"]
    return [REMINDER.sub("", p).strip() for p in parts]


def rows(path, since):
    """(kind, time, row) for the messages of Human and agent rows after
    since, in order."""
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            row = json.loads(line) if '"timestamp"' in line else {}
            kind = row.get("type")
            when = stamp(row["timestamp"]) if "timestamp" in row else None
            said = [t for t in texts(row.get("message") or {})
                    if t and not t.startswith(MACHINE)]
            human = kind == "user" and not row.get("isMeta") and bool(said)
            if when and when >= since and (human or kind == "assistant"):
                out.append(("human" if human else "agent", when, row))
    return out


def tokens(chars):
    return chars // 4


def exchanges(events):
    """One dict per human message that has agent work after it."""
    out = []
    marks = [i for i, e in enumerate(events) if e[0] == "human"]
    for n, i in enumerate(marks):
        end = marks[n + 1] if n + 1 < len(marks) else len(events)
        begin = marks[n - 1] + 1 if n else 0
        before = [e for e in events[begin:i] if e[0] == "agent"]
        after = [e for e in events[i + 1:end] if e[0] == "agent"]
        raw = "\n".join(texts(events[i][2]["message"]))
        own = PASTED.sub("", raw).strip()
        usage = {}
        for _, _, row in after:
            message = row.get("message") or {}
            usage[message.get("id")] = message.get("usage") or {}
        visible = sum(len(t) for _, _, row in after
                      for t in texts(row.get("message") or {}))
        read = sum(len(t) for _, _, row in before
                   for t in texts(row.get("message") or {}))
        output = sum(u.get("output_tokens", 0) for u in usage.values())
        if after:
            out.append({
                "uuid": events[i][2].get("uuid", ""),
                "time": events[i][1].isoformat(),
                "gap": (events[i][1] - before[-1][1]).total_seconds()
                if before else 0.0,
                "read": tokens(read), "write": tokens(len(own)),
                "pasted": tokens(len(raw) - len(own)),
                "work": (after[-1][1] - events[i][1]).total_seconds(),
                "out": output, "visible": tokens(visible),
                "hidden": max(output - tokens(visible), 0),
                "closed": end < len(events)})
    return out


def solve(m, v):
    """x for the 3 by 3 system m x = v, by Cramer's rule. None when m
    is singular."""
    def det(a):
        return (a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1])
                - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
                + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0]))
    d = det(m)
    out = None
    if abs(d) > 1e-9:
        out = [det([[v[r] if c == k else m[r][c] for c in range(3)]
                    for r in range(3)]) / d for k in range(3)]
    return out


def fit(items):
    """(seconds per read token, seconds per written token, fixed
    seconds) over human gaps, or None. Least squares with every term at
    zero or above: each subset of free terms is solved, and the feasible
    solution with the least error wins."""
    use = [e for e in items if 0 < e["gap"] < BREAK]
    out = None
    best = None
    if len(use) >= 5:
        x = [[e["read"], e["write"], 1.0] for e in use]
        y = [e["gap"] for e in use]
        for mask in range(1, 8):
            free = [k for k in range(3) if mask >> k & 1]
            m = [[sum(r[i] * r[j] for r in x) if i in free and j in free
                  else float(i == j) for j in range(3)] for i in range(3)]
            v = [sum(r[i] * g for r, g in zip(x, y)) if i in free else 0.0
                 for i in range(3)]
            got = solve(m, v)
            if got and min(got) >= 0:
                err = sum((sum(a * b for a, b in zip(r, got)) - g) ** 2
                          for r, g in zip(x, y))
                if best is None or err < best:
                    best = err
                    out = got
    return out


def log(project, items):
    path = os.path.join(project, "tmp", "talkstats.tsv")
    seen = set()
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            seen = {line.split("\t", 1)[0] for line in f}
    fresh = [e for e in items
             if e["closed"] and e["uuid"] and e["uuid"] not in seen]
    if fresh or not os.path.exists(path):
        with open(path, "a", encoding="utf-8") as f:
            if not seen:
                f.write(HEAD)
            for e in fresh:
                f.write(f"{e['uuid']}\t{e['time']}\t{e['gap']:.0f}\t"
                        f"{e['read']}\t{e['write']}\t{e['pasted']}\t"
                        f"{e['work']:.0f}\t{e['out']}\t{e['visible']}\t"
                        f"{e['hidden']}\n")


def summary(items):
    """One line: the rates of Human and the agent averages."""
    n = len(items)
    rates = fit(items)
    human = ""
    if rates:
        pp = f"{1 / rates[0]:.1f}" if rates[0] > 0 else "-"
        tg = f"{1 / rates[1]:.2f}" if rates[1] > 0 else "-"
        human = f"you pp {pp} tg {tg} think {rates[2]:.0f}s"
    elif any(0 < e["gap"] < BREAK for e in items):
        use = [e for e in items if 0 < e["gap"] < BREAK]
        written = sum(e["write"] for e in use)
        waited = sum(e["gap"] for e in use)
        human = f"you tg {written / waited:.2f} ({len(use)} of 5 to fit)"
    work = sum(e["work"] for e in items)
    out = sum(e["out"] for e in items)
    hidden = sum(e["hidden"] for e in items)
    agent = (f"me {out / max(work, 1):.0f} t/s hid "
             f"{100 * hidden // max(out, 1)}% {work / max(n, 1):.0f}s")
    return " | ".join(p for p in (human, agent, f"turns {n}") if p) \
        if n else ""


def part(data):
    """The status line segment, or "" when the project did not opt in."""
    out = ""
    project = (data.get("workspace", {}).get("project_dir")
               or data.get("workspace", {}).get("current_dir")
               or data.get("cwd") or "")
    start = os.path.join(project, "tmp", "talkstats.start")
    path = data.get("transcript_path", "")
    if os.path.exists(start) and path and os.path.exists(path):
        try:
            with open(start, encoding="utf-8") as f:
                since = stamp(f.read())
            items = exchanges(rows(path, since))
            log(project, items)
            line = summary(items)
            out = f"{DIM}{line}{RESET}" if line else ""
        except Exception:
            out = ""
    return out


if __name__ == "__main__":
    print(part({"transcript_path": sys.argv[1],
                "workspace": {"project_dir": sys.argv[2]}}))
