# Limitations

Approved known limitations and deferrals. Reviewers: read this first, and don't raise these again.

### Missing btrfs not named behind the sudo fallback
- Kind: known limitation
- What the operator sees: run as a non-root user who can't re-exec statbtrfs under sudo, so that each btrfs
  command runs through `sudo`, whose rule for btrfs has NOPASSWD, with btrfs-progs missing (or not on sudo's PATH):
  statbtrfs prints "Could not fetch complete info for <mount>: sudo: a password is required. Skipping…" and exits 2,
  instead of "btrfs not found on PATH: …". With a password rule, from 0.47 the note ends with sudo's own "sudo:
  btrfs: command not found" while the password asked at the start is remembered (measured on sudo 1.8.23, 1.9.5,
  1.9.9 and 1.9.16, 2026-11-26), and with "sudo: a password is required" where nothing is remembered (cron, a
  background run, an expired sign-in; measured on sudo 1.9.16).
- Why: sudo exits 1, not 127, for a missing command, and statbtrfs checks its own PATH only. A command that matches
  no rule makes sudo want a password before it says the command was not found, and `sudo -n` (on a terminal, and
  with no terminal where sudo could not run the first `btrfs filesystem show`) says only that. Telling the case apart would take
  another command and code path (asking sudo's PATH) for a rare setup.
- Revisit when: someone hits it.
- Approved: 2026-10-23, the user chose "Known limitation (Recommended)".

### On a terminal, a sudo that signs in with no question is refused when it remembers nothing
- Kind: known limitation
- What the operator sees: statbtrfs run as a user (not root) through the per-command sudo fallback, on a
  terminal, where sudo authenticates with no question and no NOPASSWD rule (an ssh agent through
  pam_ssh_agent_auth, Kerberos) and remembers nothing at that moment: the status and cancel commands run as
  `sudo -n`, which does not try, so they are refused: "Could not fetch complete info for <mount>: sudo: a
  password is required. Skipping...", exit 2, where 0.45 worked. That happens with sudo set to ask every time (`timestamp_timeout=0`); with -s or -w
  and -i longer than sudo's timeout (5 minutes by default), from the first poll after the remembered sign-in ran
  out, and a Ctrl-C cancel then says "Could not cancel the scrub on <mount>: sudo: a password is required."; and
  in a background job whose input is not the terminal (`nohup statbtrfs -s &`, `statbtrfs </dev/null &`), from
  the first command, also for a user whose sudo may run everything. Runs with no terminal (cron, ssh, mssh) are
  not affected. Measured on sudo 1.9.16 and 1.8.23. sudo 1.9.9 (Ubuntu 22.04) runs PAM for `sudo -n`, so such a
  sudo passes there, and each refusal of a password sudo there counts as a failed login where pam_faillock is on.
- Why: telling "would ask" from "would not" takes running sudo without `-n`: on a terminal that is 0.45's hang (a
  stopped sudo, and a password typed into it shown in clear), and with no terminal a failed login that
  pam_faillock counts. The re-review after 0.46's second fix round looked for a design that removes this (a probe
  at the start, asking in the background, a retry in a session of its own) and found none.
- Workarounds: NOPASSWD for btrfs; or `Defaults noninteractive_auth` on sudo 1.9.10 or later (EL7's 1.8.23 and
  EL8's 1.9.5 lack it), which makes `sudo -n` sign in with no question, but then pam_faillock counts each refusal
  of a password sudo as a failed login, so it is no workaround where faillock is set.
- Revisit when: someone hits it.
- Approved: 2026-11-26, the user's pick "Known limitation, release (Recommended)" (relayed by the chief session).

### A forced read-only filesystem behind mounts statbtrfs can't open
- Kind: known limitation
- What the operator sees: statbtrfs runs as a user who can open no mount of a filesystem (for example a non-root user behind the
  per-command `sudo` fallback, with the mount point's directory closed to them), and that filesystem reads read-only in
  /proc/self/mountinfo as a forced one would: its row says statbtrfs could not tell whether the kernel forced it read-only, and
  the exit code is 2.
- Why: the forced state is told apart from an `-o ro` mount only by BTRFS_IOC_START_SYNC on an open mount, which needs a
  descriptor of statbtrfs's own; running that call through sudo would take a second process and code path for a rare setup. Running
  statbtrfs as root avoids it.
- Revisit when: an operator hits it on a setup where statbtrfs can't run as root.
- Approved: 2026-11-08, the user chose "Approve (Recommended)".

### A device btrfs no longer has open can be shown present
- Kind: deferred (0.48)
- What the operator sees: a filesystem mounted `-o degraded` while the kernel still remembers the missing device by its
  old path, with no reboot or btrfs module reload since it was last mounted whole, is shown with every device and no
  "missing", exit 0. Measured 2026-11-29 on EL7 (kernel 3.10.0-1160.119.1, btrfs-progs 4.9.1) with a device wiped
  while still attached, or a loop device detached with its node still there, then a degraded mount; on kernel 6.1
  (btrfs-progs 6.2) only the detached loop device. btrfs runs without that device: a scrub then ends aborted, and
  statbtrfs says to resume it. After a reboot statbtrfs shows "1 missing" and exits 1. 0.46 the same.
- Why: statbtrfs counts missing devices from `btrfs filesystem show`, which in this state lists the device by its
  remembered path; the kernel's own list of the devices it has open for the filesystem (`/sys/fs/btrfs/<uuid>/devices/`)
  leaves it out.
- Plan: count `Total devices` less the devices in that list as missing (no extra command); check seed and sprout
  filesystems, and a device that failed while mounted (on 6.1 and EL7 that list still holds it, where `filesystem show`
  marks it missing, so statbtrfs takes the larger of the two counts). Also run a disk swapped for a blank one at the
  same name (not run yet).
- Revisit when: 0.48.
