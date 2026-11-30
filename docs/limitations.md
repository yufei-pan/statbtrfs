# Limitations

Approved known limitations and deferrals. Reviewers: read this first, and don't raise these again.

### Missing btrfs not named behind the sudo fallback
- Kind: known limitation
- What the operator sees: run as a non-root user who can't re-exec statbtrfs under sudo, so that each btrfs
  command runs through `sudo`, whose rule for btrfs has NOPASSWD, with btrfs-progs missing (or not on sudo's PATH):
  statbtrfs prints "Could not fetch complete info for <mount>: sudo: a password is required. Skipping…" and exits 2,
  instead of "btrfs not found on PATH: …". With a password rule, from 0.49 the note ends with sudo's own "sudo:
  btrfs: command not found" while the password asked at the start is remembered (measured on sudo 1.8.23, 1.9.5,
  1.9.9 and 1.9.16, 2026-11-26), and with "sudo: a password is required" where nothing is remembered (cron, a
  background run, an expired sign-in; measured on sudo 1.9.16).
- Why: sudo exits 1, not 127, for a missing command, and statbtrfs checks its own PATH only. A command that matches
  no rule makes sudo want a password before it says the command was not found, and `sudo -n` then says only "a
  password is required" (on a terminal, and with no terminal where the first `btrfs filesystem show` could not run
  through plain sudo). Telling the case apart would take
  another command and code path (asking sudo's PATH) for a rare setup.
- Revisit when: someone hits it.
- Approved: 2026-10-23, the user chose "Known limitation (Recommended)".

### On a terminal, a sudo that signs in with no question is refused when it remembers nothing
- Kind: known limitation
- What the operator sees: statbtrfs run as a user (not root) through the per-command sudo fallback, on a terminal,
  where sudo authenticates with no question and no NOPASSWD rule (an ssh agent through pam_ssh_agent_auth,
  Kerberos) and remembers nothing at that moment: the status and cancel commands run as `sudo -n`, which does not
  try, so they are refused: "Could not fetch complete info for <mount>: sudo: a password is required.
  Skipping...", exit 2, where 0.45 worked. That happens with sudo set to ask every time (`timestamp_timeout=0`);
  with -s or -w and -i longer than sudo's timeout (5 minutes by default), from the first poll after the remembered
  sign-in ran out, and a Ctrl-C cancel then says "Could not cancel the scrub on <mount>: sudo: a password is
  required."; and in a background job whose input is not the terminal (`nohup statbtrfs -s &`, `statbtrfs
  </dev/null &`), from the first command, also for a user whose sudo may run everything. Runs with no terminal
  (cron, ssh, mssh) are not affected. Measured on sudo 1.9.16 and 1.8.23. sudo 1.9.9 (Ubuntu 22.04) runs PAM for
  `sudo -n`, so such a sudo passes there, and each refusal of a password sudo there counts as a failed login where
  pam_faillock is on. Since 0.47 the scrub start on a terminal runs as `sudo -n` too (in the terminal's session,
  so that a password sudo can start it), so such a sudo refuses it as well: "Could not start scrub on <mount>:
  sudo: a password is required", exit 2 (0.46 started that scrub and then could not read its status, exit 2 too).
  Also, from reading, not measured, one case with no terminal after all: with such a sudo (or an askpass helper),
  where the first btrfs mount by name cannot be shown (another filesystem mounted over it, or a sudo rule that
  lists mount paths and leaves that one out), the deciding plain sudo fails and every command runs as `sudo -n`
  and is refused, exit 2, where 0.46 failed only that mount.
- Why: telling "would ask" from "would not" takes running sudo without `-n`: on a terminal that is 0.45's hang (a
  stopped sudo, and a password typed into it shown in clear), and with no terminal a failed login that
  pam_faillock counts. The re-review after 0.46's second fix round looked for a design that removes this (a probe
  at the start, asking in the background, a retry in a session of its own) and found none.
- Workarounds: NOPASSWD for btrfs; or `Defaults noninteractive_auth` on sudo 1.9.10 or later (EL7's 1.8.23 and
  EL8's 1.9.5 lack it), which makes `sudo -n` sign in with no question, but then pam_faillock counts each refusal
  of a password sudo as a failed login, so it is no workaround where faillock is set.
- Revisit when: someone hits it.
- Approved: 2026-11-26, the user's pick "Known limitation, release (Recommended)". Widened to the scrub start and
  the no-terminal probe on 2026-11-30, chief's decision (C321), not the user's words: "widen the approved entry to
  the scrub start".

### With no terminal, a password sudo counts one failed login a run
- Kind: known limitation
- What the operator sees: run with no terminal (cron, ssh without -t, mssh) as a user whose sudo wants a password
  for btrfs, each run leaves one pam_faillock record: the one plain `sudo btrfs filesystem show <first btrfs
  mount>` that decides whether the run's commands get `-n` (0.46 left one a command: 4, 3, 3 and 3 a run on sudo
  1.8.23, 1.9.5, 1.9.9 and 1.9.16; since 0.47 1, 1, 3 and 1). On sudo 1.9.9, which runs PAM for `sudo -n`, each
  command is still counted. Where the status commands need no password and only `btrfs scrub start` and `scrub
  cancel` ask one, each scrub start with no terminal counts one on sudo 1.9.9 and 1.9.16 (none on 1.8.23 and
  1.9.5), as in 0.46. pam_faillock's defaults lock an account after three counted failures within 15 minutes: a
  cron run every 5 minutes can lock it, and on sudo 1.9.9, or with `-s` on three filesystems, a single run can. A
  NOPASSWD rule, a no-question sign-in and an askpass helper leave none.
- Workaround: NOPASSWD for btrfs, or run statbtrfs as root.
- Why: telling "would ask" from "would not" with no terminal takes one sudo that may ask (and fails, counted);
  asking `sudo -l` first and then always running `sudo -n` measured worse.
- Revisit when: someone hits it.
- Approved: chief's decision, 2026-11-30 (C322), not the user's words: a known limitation.

### Behind the per-command sudo fallback, a device stats or `filesystem show` reply with no line btrfs wrote is not read again
- Kind: known limitation
- What the operator sees: run as a user (not root) through the per-command sudo fallback, a `btrfs device stats`
  reply with no line btrfs wrote (no counter, no failed query's own line, no glibc abort line of EL7's btrfs-progs
  4.9.1) is a failed read at once and is never read again, whatever `filesystem show` or the kernel says: "Could
  not read the device stats of <mount>: <its last line>", exit 2 (0.46 exited 2 too, with no reason in the note).
  On EL7 at a terminal, glibc writes btrfs-progs 4.9.1's abort line to the terminal, not into the reply, so a
  device stats abort there with no counter before it is this case too (from glibc 2.17's source, not run). Run as
  root, every reply that is not counters only is read again. Since 0.50 the same holds for a `btrfs filesystem show`
  reply with no filesystem in it: behind the fallback only one holding glibc's abort line is read again; one with
  sudo's refusal, btrfs's own "ERROR:" line, or on EL7 at a terminal an abort whose glibc lines went to the
  terminal, is not: "Could not fetch complete info for <mount>", exit 2, as in 0.49. Run as root, every such show
  reply is read again.
- Why: such a reply can be sudo's refusal, and asking again can count another failed login with pam_faillock;
  statbtrfs gets no exit code from the commands it runs through the fallback, and telling sudo's words from a
  crash's would mean matching text it does not control.
- Revisit when: the command runner carries an exit code, or someone hits it.
- Approved: chief's decision, 2026-11-30 (C323), not the user's words: a known limitation. Widened to `filesystem
  show` replies: chief's decision, 2026-11-30 (C328), not the user's words.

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

### A `btrfs filesystem show` that aborts at discovery makes its mount a filesystem of its own (EL7)
- Kind: deferred (0.51)
- What the operator sees: on EL7 (btrfs-progs 4.9.1), while devices are added and removed with no pause between, the
  `btrfs filesystem show` that groups the mounts by filesystem can abort for one mount (as root, at least 67 of 7,077
  runs of a loop of nothing but adds and removes in 0.50, at least 75 of 6,965 in 0.49; behind the per-command sudo
  fallback, at least 1 of 3,482 in 0.50: counted only in the runs the loop logged for another reason). With several
  mounts of one filesystem (subvolume mounts), that mount is not grouped with the others: the table shows the
  filesystem on two rows, `-s` says "Scrub already running on <mount>; counting it as running" for the second row (the
  scrub it started for the first), and `-s -m 1` starts a second scrub of the same filesystem once the first has ended.
  The poll reads that mount whole, so the readings and the exit code do not change. With one mount nothing shows. 0.49
  and 0.50 alike; the two rows and the second scrub were run with a stand-in btrfs, not on EL7.
- Why: discovery reads each mount's `filesystem show` once and never again; the second read (0.49 for a device that
  is missing, 0.50 for a show reply with no filesystem) is in poll_filesystems only.
- Plan: read a show reply with no uuid again once, in one batch, by the poll's rule for a show reply: as root any
  such reply; behind the per-command sudo fallback only one that holds glibc's abort line (sudo already let that
  command run, so asking again can't be refused, and discovery has no device stats reply to look at).
- Revisit when: 0.51 is built.

### Behind the per-command sudo fallback, a refused `filesystem show` is asked again when the device stats or the kernel ask for a second read
- Kind: deferred (0.51)
- What the operator sees: run as a user (not root) through the per-command sudo fallback, with a sudo that refuses
  `btrfs filesystem show` and lets `btrfs device stats` run (a sudoers rule that lists the subcommands), a filesystem
  whose second read the device stats or the kernel ask for (a failed query's own line or glibc's abort line in the
  device stats reply, or the kernel's count above its list: on a degraded mount at every read) is read again with all
  three commands, so sudo refuses the show once more: one more refused sudo, which with pam_faillock can count as
  another failed login. The note and the exit code are those of one read: "Could not fetch complete info for <mount>:
  sudo: a password is required. Skipping...", exit 2. 0.49 asked again the same way. Found by reading;
  run on 0.49's and 0.50's code with the replies of a refusing sudo, not with a real sudo.
- Why: whether a filesystem is read again is decided by its device stats reply and the kernel's count, and a second
  read runs all three commands; the show reply is looked at only for a missing device (0.49) and for a reply with no
  filesystem (0.50).
- Plan: behind the fallback, count the show reply as answered only when it holds a filesystem or glibc's abort line,
  and read a filesystem again only then: a show reply that is neither is never asked again, whatever the device stats
  or the kernel say, as the known limitation on a device stats reply with no line btrfs wrote says of that reply.
- Revisit when: 0.51 is built.

### A filesystem with every device missing reads as "Could not fetch complete info"
- Kind: deferred (0.51)
- What the operator sees: a mounted filesystem whose `btrfs filesystem show` lists every device as missing (btrfs-progs
  6.x: each row marked MISSING; 4.9.1 leaves a missing device out and says "*** Some devices missing") has no device
  path to show, so it reads as a reply with no filesystem: no row, the note "Could not fetch complete info for <mount>:
  <the show's last line>. Skipping..." and exit 2, where a row saying "N missing" and exit 1 would say what is wrong. It
  is read once more first (behind the per-command sudo fallback, only when the device stats reply is btrfs's). 0.49 and 0.50
  alike. Run on the parser and the table with the fixtures of both formats, not on a real filesystem whose devices are
  all gone.
- Why: a reply has the filesystem in it only with its uuid, its bytes used and a device path (`_has_filesystem`, the
  test 0.49's table used), and a MISSING row is not a path.
- Plan: count a device the show marks MISSING (a MISSING row, or the "Some devices missing" line) as a device there, so
  the row shows with its missing count and exit 1. Not the difference of "Total devices" and the rows, which a show cut
  short has too (it stays "Could not fetch complete info").
- Revisit when: 0.51 is built.
