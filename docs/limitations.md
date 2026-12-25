# Limitations

Approved known limitations and deferrals. Reviewers: read this first, and don't raise these again.

### A btrfs that sudo's PATH lacks is not named behind the sudo fallback
- Kind: known limitation
- What the operator sees: run as a non-root user who can't re-exec statbtrfs under sudo, so that each btrfs command runs
  through `sudo`, with a btrfs that is on the user's PATH or in an sbin folder but not on sudo's PATH (its `secure_path`;
  /usr/local/sbin on EL7): "Could not fetch complete info for <mount>: sudo: a password is required. Skipping...", exit 2,
  with no word of the missing btrfs; where sudo remembers a password, "sudo: btrfs: command not found".
- Why: sudo exits 1, not 127, for a missing command, and wants a password before it says so of one that no rule names.
  Telling the case apart would take another command and code path (asking sudo's PATH) for a rare setup.
- Revisit when: someone hits it.
- Approved: 2026-10-23, the user chose "Known limitation (Recommended)". Narrowed in 0.55: a btrfs that is nowhere on PATH
  or in the sbin folders is named.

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
  NOPASSWD rule (beside a password rule for everything: one for all of btrfs, or for statbtrfs.py as it is run), a
  no-question sign-in and an askpass helper leave none.
- Workaround: NOPASSWD for btrfs, or run statbtrfs as root.
- Why: telling "would ask" from "would not" with no terminal takes one sudo that may ask (and fails, counted);
  asking `sudo -l` first and then always running `sudo -n` measured worse.
- Revisit when: someone hits it.
- Approved: chief's decision, 2026-11-30 (C322), not the user's words: a known limitation.

### Behind the per-command sudo fallback, a reply that can be sudo's refusal is not read again, and a closed mount can split off
- Kind: known limitation
- What the operator sees, run as a user (not root) through the per-command sudo fallback:
  1. A `btrfs device stats` or `btrfs filesystem show` that fails with nothing statbtrfs knows as btrfs's (sudo's
     refusal, an empty reply, or show's own "ERROR:" line) is a failed read at once, whatever the other readings say:
     "Could not read the device stats of <mount>: <its last line>" or "Could not fetch complete info for <mount>",
     exit 2. Run as root, such a reply is read again once. A btrfs that a signal killed (EL7's btrfs-progs 4.9.1
     aborts while devices are added back to back) is told by its exit status since 0.55, and read again in both.
  2. A mount the kernel cannot be asked about (closed to the user, or with another filesystem mounted over it), whose
     `filesystem show` at the start is refused, or aborts and aborts again, stays a filesystem of its own for the run
     (as root too, for the aborts): two rows for one filesystem with subvolume mounts, and under `-s` "Scrub already
     running on <mount>; counting it as running" for the second row (`-s -m 1` can start a second scrub of it once the
     first ends). Measured on EL7 under back-to-back device adds with one of four mounts closed to the user and no
     terminal: 10 of 5,242 runs (0.51: 2 of 4,560; Fisher p 0.044, worse than 0.51 in this one setup); with every mount
     open none of 45,911. At a terminal none of 1,702 (0.54, which did not read an abort again there, beside it: 68 of
     1,722, and 52 runs with exit 2).
- Why: sudo's refusal and btrfs's own failure both exit 1, and asking again can count another failed login with
  pam_faillock; telling them apart would mean matching texts that statbtrfs does not control.
- Revisit when: someone hits it. For (2), also when a mount statbtrfs cannot open is grouped without `filesystem show`
  (the filesystem's device number in /proc/self/mountinfo, or statfs's f_fsid, needs no open).
- Approved: chief's decisions, 2026-11-30, not the user's words: C323 (device stats), C328 (`filesystem show`), C340
  (the start). (2) as narrowed in 0.52: 2026-12-02, the user chose "Approve narrower entry (Recommended)". 0.55 took the
  aborts at a terminal out, and with them C340's poll shape that was worse than 0.50.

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

### A full path that is not mounted is a pattern, and can take a neighbour
- Kind: known limitation
- What the operator sees: `statbtrfs /mnt/pool1` while pool1 is not mounted checks /mnt/pool10 in its place, exit 0, and -s
  scrubs that one. As in 0.54.
- Workaround: write the slash at its end, as completion does: `/mnt/pool1/` is then "Not checked", exit 2.
- Why: a path that is no mount point can't be told from the beginning of several (`/mnt/pool` for pool1 to pool9) without a
  second source; asking the disk turned forms that 0.54 took red.
- Revisit when: someone hits it. The btrfs lines of /etc/fstab would name the mounts that should be there, without asking
  the disk about the path.
- Approved: chief's decision C1360, 2026-12-25, not the user's words. To undo, the user says: "a path that is not mounted
  must never take a neighbour".

### A filesystem that btrfs forced read-only and somebody then remounted read-only reads healthy
- Kind: deferred
- What the operator sees: btrfs forced a filesystem read-only after an error, and somebody then ran `mount -o remount,ro`
  on every mount of it: no "forced read-only", and exit 0 where no error counter went up; -s scrubs it. As in 0.54.
- Why: /proc/self/mountinfo then reads as for one mounted `-o ro`. BTRFS_IOC_START_SYNC tells the two apart (measured on EL7
  and 6.1), but from kernel 6.5 on it first deletes the inodes a crash left orphaned, also on a filesystem mounted `-o ro`
  (from the source): a check must not write to a filesystem mounted read-only.
- Revisit when: the next version. BTRFS_IOC_SYNC answers a forced filesystem with EROFS too and deletes nothing (from the
  source of 6.12); measure it first on EL7, whose kernel may not pass the answer on, and on a current kernel.

### The advice to resume a scrub can name a mount point that is gone
- Kind: deferred
- What the operator sees: with -s or -w, a filesystem mounted in several places is unmounted at one of them meanwhile, and
  its last scrub did not complete: "continue it with `btrfs scrub resume <path>`" can name the unmounted one. The command
  then fails, or, where that path lies on another btrfs (a btrfs root), is about that one's scrub. As in 0.54.
- Why: the advice is made from the mounts found at the start, not from those still there.
- Revisit when: the next version.

### -s can take an older record for its own scrub's where its first look at the record failed
- Kind: deferred
- What the operator sees: three things at once: /var/lib/btrfs is full or read-only, it holds an older record, and another
  `btrfs scrub status` holds that record's lock at the moment -s first looks. The older record is then shown as this scrub's
  result, "All scrubs finished.", exit 0. As in 0.54, which did so without the lock too.
- Why: that first look is made once, where the reads of the table are made again.
- Revisit when: the next version.
