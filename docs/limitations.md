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
- Approved: 2026-11-26, the user's pick "Known limitation, release (Recommended)".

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

### A sprout's own device btrfs does not have open can be shown present on kernel 6.1
- Kind: deferred (0.49)
- What the operator sees: on kernel 6.1 (btrfs-progs 6.2), a sprout (a filesystem grown from a seed with `btrfs device
  add`) mounted `-o degraded` while one of its own devices is gone from btrfs but still at its path (a loop device
  detached with its node left; measured 2026-11-29) is shown with every device and no "missing", exit 0. A device of the
  sprout wiped or swapped for a blank one has the same counts on 6.1 and was not run there. 0.46 the same. EL7 shows
  "1 missing" and exits 1 for the same state.
- Why: statbtrfs counts a device as missing when the kernel's count of the filesystem's devices is above its list of
  the devices it has open. 6.1 lists the seed devices among the open ones and leaves them out of the count, so the
  list is as long as the count while one of the sprout's own devices is not open.
- Plan: 6.1's per-device folders (`/sys/fs/btrfs/<fsid>/devinfo/<devid>/`) may tell a seed from a device added to it:
  measure them first (a seed's, a detached device's, a wiped one's), then count the sprout's own devices that are not
  open.
- Revisit when: 0.49.

### A replace's start can show its target as a missing device
- Kind: deferred (0.49)
- What the operator sees: a statbtrfs run that reads the kernel while a `btrfs replace start` sets up its target shows
  "<paths>, 1 missing", the red note "btrfs has N of its N+1 devices open: …" and exit 1 on a healthy filesystem; the
  next run does not (0.46: exit 0). It happens once per replace start. Measured 2026-11-29 by reading the kernel as
  statbtrfs does, over and over, through 100 replace starts per setup: the kernel's count was above its list for a median
  of 1.2 ms on EL7 (kernel 3.10.0-1160.119.1) and 0.9 ms on kernel 6.1, and at most 7.3 and 1.5 ms on an idle
  filesystem. Under write load the longest on EL7 was 85 ms, and 150 ms with 10 ms of delay on every write of the disks;
  6.1 stayed at 2.6 ms. With statbtrfs itself run 1825 times beside 80 replace starts under that load on EL7, 8 runs
  said "1 missing" and exited 1; one of them also said "Could not read the device stats of 1 of the 3 devices" (device
  stats ran before the target existed, `filesystem show` after: the commands run side by side, a few milliseconds
  apart). A device added or removed as the commands run can give that note alone (not measured).
- Why: the kernel adds the target to its device count first and links it into its list of open devices later (on EL7
  after a transaction commit, which write load stretches). statbtrfs's read again comes microseconds later, so it covers
  neither. No tell in what statbtrfs reads is exact: `btrfs filesystem show` is read before the kernel's count and can
  predate the target, and on EL7 the replace's state turns to started only after the commit. A wait or a retry would
  delay every run for an event that happens once per replace.
- Plan: for 0.49, read the kernel's count before `btrfs filesystem show`, and when show lists a device with devid 0 (the
  replace target) that the kernel's list does not hold, take it off the count; measure it through replace starts, a
  cancelled replace and a finished one first. For the device stats note, read the three commands again once when show
  and device stats disagree on the number of devices, as a scrub status that could not be read is (lesson 0.41).
- Revisit when: 0.49.
