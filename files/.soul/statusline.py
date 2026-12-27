#!/usr/bin/env python3
# Claude Code status line: model | dir | git branch+dirty+ahead |
# context used | session cost | lines changed. Reads the status JSON
# on stdin; context comes from the last usage record in the transcript.

import json
import os
import subprocess
import sys

DIM    = "\033[2m"
CYAN   = "\033[36m"
GREEN  = "\033[32m"
YELLOW = "\033[33m"
RED    = "\033[31m"
RESET  = "\033[0m"

# The transcript carries no window size, so the fallback needs a default.
DEFAULT_WINDOW = 1_000_000
SHOW_COST = False



def git(cwd, *args):
    out = ""
    try:
        r = subprocess.run(["git", "-C", cwd, *args],
                           capture_output=True, encoding="utf-8", timeout=2)
        if r.returncode == 0:
            out = r.stdout.strip()
    except Exception:
        pass
    return out


def git_part(cwd):
    part = ""
    branch = git(cwd, "rev-parse", "--abbrev-ref", "HEAD")
    if branch:
        dirty = [l for l in git(cwd, "status", "--porcelain").splitlines()
                 if l.strip()]
        ahead = git(cwd, "rev-list", "--count", "@{u}..HEAD")
        color = YELLOW if dirty else GREEN
        part = color + branch
        if dirty:
            part += "*" + str(len(dirty))
        if ahead not in ("", "0"):
            part += " ^" + ahead
        part += RESET
    return part


def context_part(data):
    part = ""
    cw = data.get("context_window") or {}
    size = cw.get("context_window_size")
    if size:
        used = cw.get("total_input_tokens", 0)
        pct = cw.get("used_percentage", 0)
        color = RED if pct >= 85 else YELLOW if pct >= 65 else DIM
        part = f"{color}ctx {used // 1000}k {pct}%{RESET}"
    else:
        part = context_from_transcript(data.get("transcript_path", ""),
                                       size or DEFAULT_WINDOW)
    return part


# Pre-2.1.x fallback: no context_window in the payload, so read the last
# usage record out of the transcript and divide by the window the caller
# knows about (DEFAULT_WINDOW when the payload carried none).

def context_from_transcript(transcript_path, window=DEFAULT_WINDOW):
    part = ""
    usage = None
    if transcript_path and os.path.exists(transcript_path):
        try:
            with open(transcript_path, encoding="utf-8") as f:
                for line in f:
                    if '"usage"' not in line:
                        continue
                    try:
                        j = json.loads(line)
                    except Exception:
                        continue
                    u = j.get("message", {}).get("usage")
                    if u and "input_tokens" in u:
                        usage = u
        except Exception:
            pass
    if usage:
        used = (usage.get("input_tokens", 0)
                + usage.get("cache_read_input_tokens", 0)
                + usage.get("cache_creation_input_tokens", 0))
        pct = used * 100 // max(window, 1)
        color = RED if pct >= 85 else YELLOW if pct >= 65 else DIM
        part = f"{color}ctx {used // 1000}k {pct}%{RESET}"
    return part


def main():
    data = json.load(sys.stdin)
    model = data.get("model", {}).get("display_name", "?")
    cwd = (data.get("workspace", {}).get("current_dir")
           or data.get("cwd") or "")
    home = os.path.expanduser("~")
    where = cwd.replace(home, "~", 1) if cwd.startswith(home) else cwd
    parts = [CYAN + model + RESET, where]
    g = git_part(cwd)
    if g:
        parts.append(g)
    c = context_part(data)
    if c:
        parts.append(c)
    cost = data.get("cost", {})
    usd = cost.get("total_cost_usd")
    if SHOW_COST and isinstance(usd, (int, float)) and usd > 0:
        parts.append(f"{DIM}${usd:.2f}{RESET}")
    added = cost.get("total_lines_added") or 0
    removed = cost.get("total_lines_removed") or 0
    if added or removed:
        parts.append(f"{GREEN}+{added}{RESET}{DIM}/{RESET}{RED}-{removed}{RESET}")
    rl = data.get("rate_limits", {})
    five = rl.get("five_hour", {}).get("used_percentage")
    week = rl.get("seven_day", {}).get("used_percentage")
    if isinstance(five, int) and isinstance(week, int):
        color = (RED if max(five, week) >= 80
                 else YELLOW if max(five, week) >= 50 else DIM)
        parts.append(f"{color}5h {five}% wk {week}%{RESET}")
    style = data.get("output_style", {}).get("name", "")
    if style and style != "default":
        parts.append(DIM + style + RESET)
    line = (DIM + " | " + RESET).join(parts)
    talk = talk_part(data)
    print(line + ("\n" + talk if talk else ""))


def talk_part(data):
    out = ""
    try:
        sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
        import talkstats
        out = talkstats.part(data)
    except Exception:
        out = ""
    return out


main()
