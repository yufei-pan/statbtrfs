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

### Behind the per-command sudo fallback, a device stats or `filesystem show` reply with no line it recognizes as btrfs's is not read again
- Kind: known limitation
- What the operator sees: run as a user (not root) through the per-command sudo fallback, a `btrfs device stats`
  reply with no line it recognizes as btrfs's (no counter, no failed query's own line, no glibc abort line of EL7's
  btrfs-progs 4.9.1) is a failed read at once and is never read again, whatever `filesystem show` or the kernel
  says: "Could not read the device stats of <mount>: <its last line>", exit 2 (0.46 exited 2 too, with no reason in
  the note). On EL7 at a terminal, glibc writes btrfs-progs 4.9.1's abort line to the terminal, not into the reply
  (sudo drops `LIBC_FATAL_STDERR_`, which statbtrfs sets as root), so a device stats abort there with no counter
  before it is this case too (measured on EL7 on a terminal: an empty reply, the dump on the terminal). Run as root,
  every reply that is not counters only is read again. Since 0.51 the same holds for a `btrfs filesystem show` reply
  with no filesystem in it: behind the fallback only one holding glibc's abort line is read again; any other (sudo's
  refusal, an empty one, or btrfs's own "ERROR:" line) is not: "Could not fetch complete info for <mount>", exit 2,
  as in 0.49. Run as root, every such show reply is read again. Two results of this, widened on 2026-11-30:
  1. A `filesystem show` at discovery that is not read whole leaves that mount a filesystem of its own for the run:
     two rows for one filesystem with subvolume mounts, and under `-s` "Scrub already running on <mount>; counting it
     as running" for the second row (`-s -m 1` can start a second scrub of it once the first ends). Since 0.52 the
     mounts are grouped by the kernel's own filesystem id, and only a mount the kernel cannot be asked about (closed to
     the user, as behind the fallback a mount point can be; or one that opens and is not btrfs, such as another
     filesystem mounted over it) is asked through `filesystem show`, read as in 0.51: behind the fallback on an EL7
     terminal its reply is empty and is not read again; as root, or with no terminal, it splits only when the show
     aborts again on the read again. Behind the fallback on EL7 under back-to-back device adds, with one of four mounts
     closed to the user, runs split (0.51 in brackets): with no terminal 10 of 5,242 (2 of 4,560; Fisher p 0.044,
     worse than 0.51 in this one setup), on a terminal 66 of 2,119 (165 of 1,854). With every mount open, as root or
     behind the fallback, none (0 of 45,911 runs; 0.51: 364 of 34,120).
  2. In one shape this is worse than in 0.50, never seen in 0.50's 1,029 runs behind the fallback on an EL7 terminal
     (about 20 of its show replies were empty there, none beside a device stats or kernel reading that asked for
     a second read): a poll whose show aborted to an empty reply while the device stats or the kernel asked for a
     second read. 0.50 read all three commands again and could recover; since 0.51 none is read again: "Could not
     fetch complete info for <mount>", exit 2.
- Why: a reply with no line statbtrfs recognizes as btrfs's can be sudo's refusal, and asking again can count
  another failed login with pam_faillock; statbtrfs gets no exit code from the commands it runs through the
  fallback, and telling sudo's words from a crash's would mean matching text it does not control. That holds for
  btrfs's own "ERROR:" line of `filesystem show` too: it is btrfs's, but the rule recognizes there only the
  filesystem and glibc's abort line, not btrfs's error texts. (2) is that trade: an empty reply can't be told from
  sudo's refusal, and 0.50 asked a refused show once more where another reading asked for a second read, the failed
  login 0.51 no longer counts.
- Revisit when: the command runner carries an exit code, or someone hits it. For (1), also when a mount statbtrfs
  cannot open is grouped without `filesystem show` (statfs's f_fsid needs no open).
- Approved: chief's decision, 2026-11-30 (C323), not the user's words: a known limitation. Widened to `filesystem
  show` replies: chief's decision, 2026-11-30 (C328), not the user's words. Widened on 2026-11-30 to a show at
  discovery that is not read whole and to one poll shape worse than 0.50: chief's decision, 2026-11-30 (C340), not
  the user's words. Case (1) narrowed in 0.52: 2026-12-02, the user chose "Approve narrower entry (Recommended)".

### A sudoers rule that lists mount paths must list each filesystem's first mount by name
- Kind: known limitation
- What the operator sees: run as a user (not root) through the per-command sudo fallback, with a sudoers rule for
  btrfs that lists mount paths, a filesystem with several mounts whose first mount by name (the one statbtrfs reads
  it through, and scrubs it through unless that mount is read-only) is not in the rule is skipped whole. With a rule
  for /mnt/pool only, and the same filesystem also at /mnt/backup (measured with sudo 1.9.16): `statbtrfs pool` says
  "Could not fetch complete info for /mnt/backup, /mnt/pool: sudo: a password is required. Skipping...", no row,
  exit 2; `statbtrfs -s pool` says "Could not start scrub on /mnt/backup", no scrub, exit 2. 0.51 read and scrubbed
  it through the listed mount (a row, exit 0; with no pattern a row and a note for the other mount, exit 2), as it
  asked `filesystem show` for each mount and a refused one stayed a filesystem of its own. Where the listed mount is
  the first by name, 0.52 and later are better: exit 0 where 0.51 exited 2.
- Workaround: list each filesystem's first mount by name (for `-s` also its first mount that is not read-only), or
  all its mounts, in the rule; or let the rule allow `btrfs` with any path; or run statbtrfs as root.
- Why: since 0.52 the mounts are grouped by the kernel's own filesystem id, so a refused mount can no longer be told
  apart from the rest by a refused show; learning which mount sudo allows would take a sudo command for each mount at
  the start (the part 0.52 removes), or another try after a refusal, which can count another failed login with
  pam_faillock.
- Revisit when: someone hits it, or the commands can be run through any mount of the filesystem that sudo allows.
- Approved: 2026-12-02, the user chose "Known limitation + README (Recommended)".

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

### As root, a signal waits while a disk's SCSI host is in error recovery
- Kind: known limitation
- What the operator sees: statbtrfs run as root (also where it re-runs itself under sudo), on a filesystem with a disk
  whose SCSI host is in error recovery (a failing disk, a lost path), waits in its own open of that disk's device
  node, which the kernel holds back until the recovery ends (`sd_open`, an uninterruptible wait). Ctrl-C, SIGTERM and
  SIGKILL (so `timeout -k` too) take effect only when the open returns. Measured on kernel 6.1 with a test disk whose
  every command timed out: one open waited about 61 s; a SIGINT or SIGTERM sent 3 s into a run ended it about 58 s
  later, where 0.52 ended 3 s after a SIGINT and at once after a SIGTERM, because the wait was in `btrfs filesystem
  show`'s own process, which was left behind until the open returned. With no signal, 0.52 and 0.53 end 61 s after
  the start with the same table ("1 missing", exit 1). Behind the per-command sudo fallback it does not happen (that
  read is 0.52's). Not measured on EL7.
- Why: the open is how `btrfs filesystem show` tells a dead disk whose node is left from a present one, and since
  0.53 statbtrfs makes it itself as root, in place of the btrfs process. A thread does not help (a process with a
  thread in that open ends only when the open returns, SIGKILL included); only a separate process for the opens gives
  0.52's behaviour back, which is a new part and a process every read; reading a sysfs state in its place risks a
  wrong "present".
- Revisit when: someone hits it.
- Approved: 2026-12-02, the user chose "Known limitation (Recommended)".
