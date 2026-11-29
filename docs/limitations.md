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
  detached with its node left; measured 2026-11-29 at baac3a4, the first build, and not run again since) is shown with
  every device and no "missing", exit 0, as 0.46 does. One wiped while attached shows "1 missing" and exits 1 (0.46 the
  same: btrfs-progs 6.2 marks it MISSING); one swapped for a blank disk was not run. EL7 shows "1 missing" and exits 1
  for the detached one too, where the kernel's folder can be read (where it can't, exit 0 as 0.46).
- Why: statbtrfs counts a device as missing when the kernel's count of the filesystem's devices is above its list of
  the devices it has open. 6.1 lists the seed devices among the open ones and leaves them out of the count, so the
  list is as long as the count while one of the sprout's own devices is not open.
- Plan: 6.1's per-device folders (`/sys/fs/btrfs/<fsid>/devinfo/<devid>/`) may tell a seed from a device added to it:
  measure them first (a seed's, a detached device's, a wiped one's), then count the sprout's own devices that are not
  open.
- Revisit when: 0.49.

### The last poll of -s and -w is not read again when the devices disagree
- Kind: deferred (0.49)
- What the operator sees: the one-shot table, `-d` and `-w`'s first read read again when `btrfs filesystem show`,
  `btrfs device stats` and the kernel's count disagree on a filesystem's devices (README.txt, upgrading to 0.48). No
  poll of `-s` reads again; `-w`'s polls after its first do not; the last poll of either sets the exit code. If it
  lands in a device change (a `btrfs replace` start, a device added or removed), the run ends with "1 missing" (exit 1)
  or "Could not read the device stats of N of the M devices" (exit 2) on a healthy filesystem, where 0.46 exits 0,
  except beside a replace start on kernel 6.1, where 0.46 itself says "Could not read the device stats of <mount>" with
  exit 2 (12 of 422 and 20 of 455 one-shot runs).
- Exposure: one poll per run, and only while a device change takes effect. That window was a median 1.2 ms and at most
  85 ms under write load (40, 69 and 85 ms in three passes), and a median 82 ms and at most 218 ms with 10 ms of delay
  on every write and three statbtrfs loops beside, on 2 CPUs (EL7, 80 to 100 replace starts per pass). No `-s` or `-w`
  run was measured beside device changes. One-shot runs back to back without the read again said "missing" or "Could
  not read the device stats" in 11 of 572 and 17 of 926 runs beside replace starts and 115 of 1077 beside device adds
  and removes on EL7, and 15 of 517 beside adds and removes on 6.1 (0.46: 0 of 523).
- Why: a read again at every poll of a run that lasts hours would delay each by 1.5 s while a device really is missing
  (the disagreement stays then), and `-s`'s scrub-state logic counts on seeing each poll. For the last poll that does
  not apply, but where the read again belongs is the question 0.49's design check takes, and 0.48 changes no code in
  that part.
- Plan: 0.49's design check decides the route: one read again of the last poll before the exit code (the table shown
  again when it changed), the read again inside the one read every mode makes (so no mode can skip it), or the devices
  counted from one source. Then `-s` and `-w` are measured beside device changes.
- Revisit when: 0.49.

### -d reads each filesystem it skipped again on its own
- Kind: deferred (0.49)
- What the operator sees: `-d` checks the filesystems it skips with one read again each (`check_skipped`), one after
  another. K of them whose devices stay unsettled (a device btrfs does not have open, a device stats query that keeps
  failing) cost 1.5 s each, K x 1.5 s in all, and twice in `-s` and `-w` (at the start and at the end). Each of them
  has a problem or a failure to show anyway, so no result is wrong; the run is slower. One such read again was
  measured, in a one-shot run (1.61 to 1.66 s against 0.06 to 0.12 s on EL7); K of them were not measured.
- Why: the read again was written per filesystem; reading the K together with one wait changes which reads go again,
  which 0.49 looks at anew; 0.48 changes no code there.
- Plan: 0.49's design check decides the route: the read again of all the unsettled filesystems together, one wait.
- Revisit when: 0.49.
