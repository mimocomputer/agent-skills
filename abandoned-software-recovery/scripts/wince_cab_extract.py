#!/usr/bin/env python3
"""Reconstruct a Windows CE / Windows Mobile .cab into a folder with real filenames.

cabextract names WinCE CAB members numerically (foo.002). The real names are
listed in the CAB's install header (the ".000" member, magic "MSCE") in CAB
order, immediately after the last ".lnk" shortcut entry. They pair 1:1 with
members .001..NNN.

Usage:  wince_cab_extract.py <file.cab> <out_dir>
Requires: cabextract  (sudo apt-get install -y cabextract)
"""
import os
import re
import sys
import shutil
import tempfile
import subprocess


def strings(b, minlen=2):
    return [s.decode('latin1') for s in re.findall(rb'[\x20-\x7e]{%d,}' % minlen, b)]


def main(cab, out):
    tmp = tempfile.mkdtemp()
    subprocess.run(["cabextract", "-q", "-d", tmp, cab], check=True)
    hdr = [f for f in os.listdir(tmp) if f.endswith(".000")]
    if not hdr:
        print("no .000 install header - not a WinCE CAB?", file=sys.stderr)
        return 1
    ss = strings(open(os.path.join(tmp, hdr[0]), 'rb').read())
    lnk = max([i for i, s in enumerate(ss) if s.lower().endswith(".lnk")], default=None)
    names = ss[lnk + 1:] if lnk is not None else None
    members = sorted(
        [f for f in os.listdir(tmp)
         if re.search(r'\.\d{3}$', f) and not f.endswith('.000')],
        key=lambda f: int(f.split('.')[-1]))
    if names is None or len(names) != len(members):
        # Header sometimes has entries with unusual extensions; do not guess.
        print(f"count mismatch: {len(members)} members vs "
              f"{len(names) if names is not None else -1} names - copying with numeric names",
              file=sys.stderr)
        os.makedirs(out, exist_ok=True)
        for m in members:
            shutil.copy(os.path.join(tmp, m), os.path.join(out, m))
        return 2
    os.makedirs(out, exist_ok=True)
    for m, nm in zip(members, names):
        shutil.copy(os.path.join(tmp, m), os.path.join(out, nm))
    print(f"{os.path.basename(cab)} -> {out}: {len(members)} files")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2]))
