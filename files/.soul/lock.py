#!/usr/bin/env python3
"""Run a command under a lock of the machine, in the order of a queue.

    lock.py <lock file> [--first] -- <command>...

Each waiter puts a ticket in `<lock file>.queue/`: its class, its time
and its pid. A ticket of `--first` sorts before every other ticket.
Only the waiter with the first ticket of the queue takes the lock. A
gate with `--first` then runs after the job that holds the lock now.

A waiter holds a lock on its own ticket. The next waiter that finds a
ticket with no holder removes it, because its waiter died. The lock is
the lock of `flock`, so a job under `lockf` or `flock` of the same file
waits for this one.
A job under plain `lockf` has no ticket, so it can take the lock before
a waiter with `--first`. The exit status is the status of the command,
and 2 for a usage fault.

The lock is resolved through every symlink first. Each path to one lock
file, from any worktree, then shares one queue.
"""

from __future__ import annotations

import os
import subprocess
import sys
import time

try:
    import fcntl
except ImportError:
    fcntl = None
    import msvcrt

POLL = 0.5
USAGE = ("usage: lock.py <lock file> [--first] -- <command>...\n"
         "  a queue beside the real path of the lock orders the waiters, and\n"
         "  --first goes before every other ticket. The ticket of a dead\n"
         "  waiter is removed. A job under plain lockf does not queue.")


def grab(handle):
    """True when this process took the lock of an open file at once."""
    out = True
    try:
        if fcntl:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        else:
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        out = False
    return out


def held(path):
    """True when a live waiter holds the ticket. A ticket with no holder
    is removed."""
    out = False
    try:
        with open(path, "r+") as handle:
            out = not grab(handle)
            if not out:
                os.remove(path)
    except OSError:
        pass
    return out


def head(queue, mine):
    """The first live ticket of the queue."""
    names = sorted(one for one in os.listdir(queue) if not one.startswith("."))
    live = (one for one in names if one == mine
            or held(os.path.join(queue, one)))
    return next(live, None)


def enter(queue, name):
    """The open ticket of this waiter, locked."""
    handle = open(os.path.join(queue, name), "a+")
    grab(handle)
    return handle


def turn(lock, first):
    """Wait for the turn of this waiter, and return the lock file held."""
    lock = os.path.realpath(lock)
    queue = lock + ".queue"
    os.makedirs(queue, exist_ok=True)
    name = f"{0 if first else 1}-{time.time_ns():020d}-{os.getpid()}"
    ticket = enter(queue, name)
    handle = open(lock, "a+")
    while not (head(queue, name) == name and grab(handle)):
        ticket = ticket if os.path.exists(os.path.join(queue, name)) \
            else enter(queue, name)
        time.sleep(POLL)
    os.remove(os.path.join(queue, name))
    ticket.close()
    return handle


def main(argv):
    out = 2
    cut = argv.index("--") if "--" in argv else len(argv)
    if cut >= 2 and cut + 1 < len(argv):
        handle = turn(argv[1], "--first" in argv[2:cut])
        out = subprocess.run(argv[cut + 1:]).returncode
        handle.close()
    else:
        print(USAGE, file=sys.stderr)
    return out


if __name__ == "__main__":
    sys.exit(main(sys.argv))
