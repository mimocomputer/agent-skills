---
name: host-resource-triage
description: "Use when a Linux host is short on RAM, swap or disk."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [linux, memory, swap, zram, systemd, tuning, embedded]
---

# Host resource triage

## When to Use

- "Why is this box slow / swapping / getting OOM-killed?"
- Deciding what an always-on daemon, mount or service actually costs before adding another one.
- Shrinking a service diet on a small board (≤1 GB RAM), where one mount can be a quarter of the budget.

## Procedure

### 1. Baseline in one pass

```bash
free -m; cat /proc/swaps; df -h /
ps -eo rss,comm --sort=-rss | head -20
```

Report `used`, `available` and `buff/cache` separately — cache is reclaimable, `used` is not. Repeat the
same measurement after every change so the delta has a before and an after.

### 2. Per-unit numbers only if the kernel provides them

```bash
cat /sys/fs/cgroup/cgroup.controllers     # "memory" must be in the list
systemctl show <unit> -p MemoryCurrent --value
```

If `memory` is absent (common on 32-bit Raspberry Pi kernels), `MemoryCurrent` returns `[not set]` and
`systemd-cgtop -m` prints empty columns. That is missing accounting, **not** an idle daemon — fall back
to RSS and say which method produced the numbers.

### 3. Separate load-bearing from idle before proposing removals

Check what depends on a unit before suggesting `mask`/`disable`: a sound-card keep-alive (`aplay` reading
`/dev/zero`), the Bluetooth file receiver, the pairing agent, a console getty, and above all the daemon
that gives *you* access to a remote box. Anything whose removal silently breaks a feature belongs in
"not worth it", with the reason.

Name the subsystem a unit actually serves before recommending it, because the names mislead:
`ModemManager` manages **WWAN only** (AT/QMI/MBIM over `ttyUSB`/`cdc-wdm`, i.e. LTE sticks); WiFi is
`NetworkManager` + `wpa_supplicant`, Bluetooth is `bluetoothd` + the pairing agent. Masking it cannot
touch either radio — check `mmcli -L` to show there is no modem at all on the box, and offer an unmask
rollback with a WiFi/Bluetooth check rather than arguing the point.

### 4. One change, then re-measure

Restart the affected unit and repeat step 1. A restart is not a fix until the number moved. Quote the
delta in MB, not "saved some".

### 5. Disk is usually not the problem

```bash
du -shx --exclude=<mountpoint> <dir>
journalctl --disk-usage; du -sh /var/cache/apt/archives /var/log
```

With tens of GB free, clearing caches buys nothing. Say that instead of deleting things to look busy.

## Heavy always-on things → on demand

- A FUSE/network mount of a large remote can cost ~100 MB RSS by itself. Mount those only when needed,
  behind a tiny `cloud-x on|off|status` wrapper that checks `mountpoint -q` first.
- Persistence without root: `loginctl show-user <user> -p Linger`. With `Linger=no`, user units start
  only at login — use cron instead: `@reboot` plus a short-interval entry that repairs a missing mount.
- Leave a hint file inside the mount point and pass `--allow-non-empty`, otherwise rclone refuses to
  mount over a non-empty directory. The file stays invisible while the mount is active.
- Go daemons (rclone, tailscaled, …) grow their heap and rarely return it: `GOGC=50` took an rclone
  mount from 85 to 58 MB RSS in a measured case; the trade-off is CPU.

## Pitfalls

- **Summed RSS is not memory usage.** Shared libraries count once per process, so an RSS total
  overstates real consumption. Quote `/proc/meminfo`/`free` and explain the gap rather than presenting
  the RSS sum as "used".
- **`find`, `du`, `grep -r`, rsync/backup walks over a FUSE or network mount traverse the remote** and
  can hang for minutes. Inside Hermes, `search_files` and `read_file` are the safe primitives for local
  paths; the hazard is shell recursion and backup walks, which follow mounts. Exclude those paths
  (`-xdev`, `-maxdepth`, explicit `-path`) or the command dies on a timeout that looks like a device fault.
- **Swap on SD/eMMC wears the card.** Prefer zram (compressed, RAM-backed) with a small disk swapfile as
  backstop; verify with `free` and `/proc/swaps` before and after.
- **`swapoff -a && swapon -a` is not a portable swap reload.** `swapon -a` only activates what
  `/etc/fstab` declares. On Raspberry Pi OS the swapfile is owned by `dphys-swapfile` and deliberately
  absent from fstab (the file even says so in a comment), so the pair leaves the host with **no swap at
  all** — a functional regression if RAM then spikes. Reactivate with `dphys-swapfile swapon`
  (or `swapon /var/swap`) and confirm `/proc/swaps` is non-empty afterwards, not just `free`.
- **Long-running daemons keep the old limits** after a config change; restarting them (or the cron
  wrapper) is part of the fix, not an optional extra.
- **Do not disable what you cannot test on the spot.** Remotely, that includes the console login and
  your own access path.

## Reporting

Give the breakdown with units, name the top consumers, mark what is measured versus estimated, and split
the outcome into "already done", "needs root", and "not worth it". Honest gaps beat a tidy list.
