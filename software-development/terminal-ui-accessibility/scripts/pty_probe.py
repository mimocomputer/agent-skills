#!/usr/bin/env python3
"""Drive a full-screen (ncurses) program under a pty and report what a braille
user would actually get: the terminal cursor position and the attributes of
each screen row.

Usage:
  pty_probe.py --keys down,down,down -- sudo -n sh -c 'DEBIAN_FRONTEND=dialog dpkg-reconfigure tzdata'
  pty_probe.py --attr-rows 3:22 -- dialog --menu 'Pick one' 20 60 8 a 1 b 2

Requires pyte (never install into the system python):
  python3 -m venv .venv && .venv/bin/pip install pyte

Keys are sent as application-mode cursor sequences (\eOB/\eOA/\eOC/\eOD),
which is what ncurses keypad mode expects; literal text is passed through.
"""
import fcntl
import os
import pty
import select
import signal
import struct
import sys
import termios
import time

import argparse

try:
    import pyte
except ImportError:  # pragma: no cover
    sys.exit("pyte missing: python3 -m venv .venv && .venv/bin/pip install pyte")

KEYS = {
    "down": "\x1bOB",
    "up": "\x1bOA",
    "right": "\x1bOC",
    "left": "\x1bOD",
    "enter": "\r",
    "tab": "\t",
    "esc": "\x1b",
    "space": " ",
}


def drain(fd, stream, seconds):
    """Feed pty output into the emulated screen for `seconds`."""
    end = time.time() + seconds
    while time.time() < end:
        r, _, _ = select.select([fd], [], [], 0.1)
        if not r:
            continue
        try:
            data = os.read(fd, 65536)
        except OSError:
            return
        if not data:
            return
        stream.feed(data.decode("utf-8", "replace"))


def report(screen, lo, hi, cols):
    """Print the cursor, then every row carrying any non-default attribute."""
    print(f"cursor=(col={screen.cursor.x}, row={screen.cursor.y})")
    for y in range(lo, min(hi, screen.lines - 1) + 1):
        marks = [
            (x, screen.buffer[y][x])
            for x in range(1, cols - 1)
            if screen.buffer[y][x].reverse
            or screen.buffer[y][x].bg != "default"
            or screen.buffer[y][x].fg != "default"
            or screen.buffer[y][x].bold
        ]
        if marks:
            text = "".join(c.data for _, c in marks).strip()
            c0 = marks[0][1]
            print(
                f"  row {y:2d} n={len(marks):3d} text={text[:40]!r} "
                f"fg={c0.fg} bg={c0.bg} rev={c0.reverse} bold={c0.bold}"
            )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rows", type=int, default=30)
    ap.add_argument("--cols", type=int, default=100)
    ap.add_argument("--keys", default="down,down,down",
                    help="comma-separated keys sent after the program settles")
    ap.add_argument("--settle", type=float, default=2.5,
                    help="seconds to wait for the first screen")
    ap.add_argument("--gap", type=float, default=0.9,
                    help="seconds to wait after each key")
    ap.add_argument("--attr-rows", default="1:25", help="lo:hi rows to inspect")
    ap.add_argument("--term", default="xterm")

    argv = sys.argv[1:]
    if "--" not in argv:
        sys.exit("usage: pty_probe.py [options] -- <command> [args...]")
    cut = argv.index("--")
    args = ap.parse_args(argv[:cut])
    cmd = argv[cut + 1:]
    if not cmd:
        sys.exit("no command given after --")

    lo, hi = (int(v) for v in args.attr_rows.split(":"))
    screen = pyte.Screen(args.cols, args.rows)
    stream = pyte.Stream(screen)

    pid, fd = pty.fork()
    if pid == 0:  # child
        fcntl.ioctl(0, termios.TIOCSWINSZ,
                    struct.pack("HHHH", args.rows, args.cols, 0, 0))
        env = dict(os.environ, TERM=args.term, LANG="C.UTF-8", LC_ALL="C.UTF-8")
        os.environ.clear()
        os.environ.update(env)
        os.execvp(cmd[0], cmd)
        os._exit(127)

    try:
        drain(fd, stream, args.settle)
        print("[initial]")
        report(screen, lo, hi, args.cols)
        for i, key in enumerate([k for k in args.keys.split(",") if k], 1):
            os.write(fd, KEYS.get(key, key).encode())
            drain(fd, stream, args.gap)
            print(f"[after {key} #{i}]")
            report(screen, lo, hi, args.cols)
        print("\n--- screen ---")
        for i, line in enumerate(screen.display):
            if line.strip():
                print(f"  {i:2d}|{line}")
    finally:
        try:
            os.kill(pid, signal.SIGKILL)
            os.waitpid(pid, 0)
        except OSError:
            pass


if __name__ == "__main__":
    main()
