usage: statbtrfs [-h] [-s | -w] [-i INTERVAL] [-m MAX_SCRUB_COUNT]
                 [-d EXCLUDE_RECENT_SCRUBBED_DAYS] [--scrub-command-lockout SCRUB_COMMAND_LOCKOUT]
                 [--color {auto,always,never}] [-V]
                 [pattern ...]

Check Btrfs filesystem status.

positional arguments:
  pattern               Mount points, each for its filesystem alone; anything else is a pattern, for every
                        btrfs mount it is found in. Default="*"

options:
  -h, --help            show this help message and exit
  -s, --scrub           Issue scrub to all pools
  -w, --watch           Refresh every -i seconds while any scrub is running, then exit (never
                        starts scrubs)
  -i, --interval INTERVAL
                        Interval for status check in seconds
  -m, --max-scrub-count MAX_SCRUB_COUNT
                        Maximum number of scrubs running at the same time (0: one per CPU)
  -d, --exclude-recent-scrubbed-days EXCLUDE_RECENT_SCRUBBED_DAYS
                        Leave out of the scrub, and of the table when healthy, mounts scrubbed
                        within this many days; they are still checked, and a problem in one is
                        shown and counts in the exit code
  --scrub-command-lockout SCRUB_COMMAND_LOCKOUT
                        Seconds to wait after starting a scrub before starting another
  --color {auto,always,never}
                        Colour output: auto (default) on a terminal unless NO_COLOR is set
  -V, --version         show program's version number and exit

Exit status: 0 healthy; 1 problems found (device errors, scrub errors, missing devices, or a
filesystem forced read-only after an error); 2 the check failed (no btrfs mount, a pattern that matches
none, a btrfs that another mount hides, an unreadable filesystem, a scrub status or device stats that
could not be read, a scrub that did not complete or left no record, an unreadable /proc/self/mountinfo, a
filesystem that could not be asked whether it was forced read-only, output that could not be written, no
root); 130 interrupted; 141 the reader of stdout went away (| head).

Known limitations (see docs/limitations.md):
  - When each btrfs command has to run through sudo with a NOPASSWD rule, a btrfs that your PATH or an sbin folder has and
    sudo's PATH lacks shows as "Could not fetch complete info for <mount>: sudo: a password is required", with no word of
    btrfs.
  - On a terminal, the status and cancel commands and the scrub start run through `sudo -n`, so a sudo that signs
    in with no question (an ssh agent, Kerberos) and remembers nothing at that moment refuses them: "Could not fetch
    complete info", "Could not start scrub".
    Give btrfs NOPASSWD, or set `Defaults noninteractive_auth` (sudo 1.9.10 or later; not where pam_faillock is
    set, as it then counts each refused password sudo as a failed login).
  - With no terminal and a sudo that wants a password for btrfs, each run counts one failed login with pam_faillock
    (on sudo 1.9.9 one a command); its defaults lock an account at three within 15 minutes. NOPASSWD for all of btrfs
    (the path that `command -v btrfs` gives as root, no arguments), or running statbtrfs as root, avoids it.
  - Behind the per-command sudo fallback, a sudoers rule for btrfs that lists mount paths must list each filesystem's
    first mount by name that is a folder with nothing mounted over it (the one statbtrfs reads it through; for -s also its
    first mount that is not read-only, the one it scrubs through), or all its mounts: otherwise that filesystem is skipped
    ("Could not fetch complete info", with sudo's refusal) and exit 2. A rule for `btrfs` with any path, or running
    statbtrfs as root, avoids it.
  - Run as root, while a disk's SCSI host is in error recovery (a failing disk, a lost path), a read waits in
    statbtrfs's own open of that disk's node, and Ctrl-C, SIGTERM or `timeout -k` take effect only when the open
    returns (0.52 took as long to print its table, but a signal ended it within seconds).
  - A full path that is not mounted is a pattern: `/mnt/pool1` then takes /mnt/pool10 in its place, exit 0, also with -s.
    `/mnt/pool1/`, with the slash at its end, does not.

Upgrading to 0.56 from 0.55:
  Look at your cron jobs and scripts first: these change what a log holds, or an exit code.
  - -s and -w write a table to a pipe or a file (a log, `| tee`, cron's mail) where something changed since the last one (a scrub
    starts or ends, an error count goes up, a note comes or goes), else every 20 seconds: `mssh -T` stops a command that prints
    nothing for 50. 0.55 wrote one at every look, about 1 MB an hour. On a terminal nothing changes.
  - A btrfs that no path leads to, because another mount lies over it or over a folder above it, is named, "Not checked: another
    mount hides /mnt/pool (the btrfs on /dev/sdb1).", and the exit code is 2 (1 beside a problem) until the mount over it is
    gone. Where a btrfs lay over it, 0.55 showed that one in its place, exit 0; under anything else it said "Could not fetch
    complete info", exit 2.
  - A filesystem that btrfs forced read-only after an error, and somebody then remounted read-only, is a problem, exit 1, where
    statbtrfs can open one of its mounts, and -s does not scrub it. 0.55 did not say so (exit 0, or 1 where an error count was
    up). The note's words are new: "read-only, and takes no writes".
  - Output that can't be written (a full disk under the log) is said on stderr, exit 2 (1 beside a problem), and -s starts all
    its scrubs. 0.55 ended in a traceback, exit 1 or 120, after the first.
  - -d no longer skips a filesystem whose last scrub is dated more than a day in the future (the clock was wrong when it ran).
  - Mounts of one filesystem that do not open for the user are one filesystem, as open ones are: no second row or scrub. Behind
    a sudoers rule that lists mount paths, the first by name must then be listed, or the filesystem is skipped whole, with no
    scrub (0.55 read and scrubbed it through a listed one).
  - The note "no longer mounted", for a filesystem that goes while -s or -w runs, now reads "no longer mounted, or hidden by
    another mount".
  Healthy now, and not in 0.55:
  - A filesystem with a mount that another one covers: it is read and scrubbed through a mount that leads to it. A pattern that
    names the covered path takes it too, unless another btrfs lies there: the path means that one.
  - A filesystem of which a single file is mounted (/etc/machine-id), where that name comes before those of its folders.
  - One with a name that stdout has no code for (/mnt/données under cron on Python 3.6: a traceback, exit 1): it shows
    escaped, /mnt/donn\udcc3\udca9es.
  Also:
  - "continue it with `btrfs scrub resume <mount>`" names a mount that is still there.
  - The embedded multiCMD is now 1.86. It runs whenever the installed multiCMD is older than 1.86, missing, or fails to
    import. Reports and exit codes do not change.

Upgrading to 0.55 from 0.54:
  Look at your cron jobs and scripts first: these change what a run selects, or its exit code.
  - A btrfs mount point selects its filesystem alone (`/mnt/pool1`, `/mnt/pool1/`, or `/` where the root is btrfs), without
    those mounted below it. 0.54 took /mnt/pool10 for `/mnt/pool1` too, /mnt/data2 and /mnt/data/backup for `/mnt/data`, and
    every pool for `/`, also with -s; for `/mnt/data/` it took only those below. For those below write '/mnt/data/*',
    for all of them '/mnt/data*', and for every pool give no pattern.
  - Anything else is found anywhere in a mount point, as before: `/mnt/pool` in pool1 to pool9, and `/mnt/pool1` in
    /mnt/pool10 while pool1 is not mounted. Write `/mnt/pool1/` in a cron job, as completion does: it takes no such neighbour,
    and is "Not checked", exit 2, while pool1 is not mounted.
  - A pattern that matches no btrfs mount is named, "Not checked: no btrfs mount matches backup.", and the exit code is 2
    (1 beside a problem): 0.54 exited 0 where another pattern matched. A shell's /mnt/* names every folder there: quote it.
  - -s exits 2 where btrfs can't record the scrub (/var/lib/btrfs full or read-only: free the space, or mount a tmpfs there):
    "btrfs kept no record of this scrub". 0.54 showed an older record, or none, as this scrub's result, exit 0.
  Reported now, healthy in 0.54:
  - A filesystem unmounted while -w or -s runs is "no longer mounted", exit 2, and its queued scrub is not started: where
    its mount point lay on another btrfs (a btrfs root), 0.54 showed and scrubbed that one in its place.
  - A `btrfs device stats` that a signal killed part way is read again, and is a failed read, exit 2, where that one is
    killed too.
  - A filesystem with a no-break or a wide space in its mount point (from a label): 0.54 left it out.
  - A scrub that btrfs refuses to start, where the program that started statbtrfs ignores SIGCHLD: 0.54 said "Started scrub" and
    showed the last record as its result.
  Works now:
  - btrfs is found in /usr/sbin, /sbin and /usr/local/sbin too, after PATH. Under cron's PATH 0.54 said "btrfs not found on
    PATH", exit 2 (EL7, SUSE, Fedora).
  - With no terminal, a user with a password rule for everything beside NOPASSWD for all of btrfs (the path that
    `command -v btrfs` gives as root, no arguments) gets the report. 0.54 exited 1, with one failed login a run.
  - A run that began at a terminal and outlives it (`nohup`, a logout), behind the per-command sudo, tries one plain `sudo`
    then, as a run that begins with none does, and goes on with `sudo -n` where that is refused. With a password sudo 0.54
    left one failed login a command, which locks the account; now it is one.
  - Behind the per-command sudo fallback on an EL7 terminal, a btrfs that aborted is read again (0.54: exit 2, or one
    filesystem on two rows).
  - Behind that fallback on any host, a failed read says "no btrfs on PATH or in /usr/sbin" where that is so.
  - -s starts its scrubs where no temporary file can be made (0.54: a traceback). What btrfs says is lost there: a failed
    start says "exit code 1", also where a scrub is running already.
  - A Ctrl-C while -s is starting a scrub lists it among those started by this run and offers to cancel it (where the
    Ctrl-C came before btrfs started it, the cancel says so). 0.54 listed it nowhere and left it running. A scrub that was
    running before is listed as started elsewhere, and not cancelled.
  - -d, and -s's first look at each record, read a scrub record again where another reader held it or the scrub was just
    ending: 0.54 read once, so -d scrubbed a filesystem again that was scrubbed within the days given.
  - The embedded multiCMD is now 1.85. It runs whenever the installed multiCMD is older than 1.85, missing, or fails to
    import. Reports and exit codes do not change. A Ctrl-C while -s cancels its scrubs now ends the run within about 6 s also
    where the start of `btrfs` hangs (a dead mount): 0.54 could wait there until the mount answered.
  Output:
  - A filesystem with a missing device has a note under the table, "/mnt/pool: 1 of its devices missing.": the cell's
    "1 missing" stands after the device paths, which an ordinary terminal cuts, and in 0.54 only the exit code told.
  - With current btrfs-progs, a filesystem never scrubbed reads N/A under scrub_rate, scrubbed_data and error_summary, and an
    aborted or interrupted scrub N/A under scrubbed_data: 0.54 showed 0.00B/s, a green OK and the filesystem's used bytes.
    EL7's btrfs-progs 4.9.1 read as before.
  - A table in a pipe or a file is whole, not cut to the width of the terminal the command was typed in, unless `COLUMNS` is
    in the environment, as under `watch`. sudo drops it: without root, run `watch` itself through sudo (`sudo watch statbtrfs`).
  - Characters of a mount point that can't be printed show as \n, \x1b or \udcff: in 0.54 a line break split the table,
    and a name that is not UTF-8 ended the run in a traceback.

Upgrading to 0.54 from 0.53:
  - The embedded multiCMD is now 1.83. It runs whenever the installed multiCMD is older than 1.83, missing, or
    fails to import. At ordinary open-file limits, reports and exit codes do not change.

Upgrading to 0.53 from 0.52:
  - 0.52 was not released on its own: 0.53 also brings its changes (the next section).
  - Run as root (or by statbtrfs itself under sudo), a read takes a filesystem's devices, missing devices, error
    counters and bytes used from the kernel, with calls that `btrfs filesystem show` and `btrfs device stats` make
    themselves too (BTRFS_IOC_FS_INFO, DEV_INFO, GET_DEV_STATS, SPACE_INFO). A read's only btrfs command is `btrfs
    scrub status` (0.52: three), so btrfs-progs 4.9.1's aborts (EL7, devices added back to back) no longer reach
    the devices and counters. The table is the same. A filesystem is read through show and device stats, as
    before, when none of its mounts can be asked: every mount of it has another filesystem mounted over it, a
    kernel call fails (not ENODEV from the device and counter calls: "no such device", "no counters kept"), or the
    ioctl numbers differ on this architecture.
  - As root, where no device of a filesystem kept counters, "Could not read the device stats of <mount>" ends with
    the kernel's "No such device", where 0.52 quoted btrfs's line, which names the device (the "error counters N/A
    for <device>" note beside it does too).
  - Behind the per-command sudo fallback nothing changes: a read runs the same three commands as in 0.52, and the
    one plain sudo that decides, with no terminal, is still `btrfs filesystem show <first btrfs mount>`.

Upgrading to 0.52 from 0.51:
  - The mounts are grouped by filesystem at the start by the kernel's own filesystem id (BTRFS_IOC_FS_INFO, which
    answers a user who is not root), not by `btrfs filesystem show`: a run makes one btrfs command fewer for each
    btrfs mount the kernel answers for (behind the per-command sudo fallback, one sudo fewer). Only a mount the
    kernel cannot be asked about (closed to the user, or one that opens and is not btrfs, such as another filesystem
    mounted over it) is still asked through show, read as in 0.51, so a show that aborts at the start (EL7, devices
    added back to back) can split off only that mount as a filesystem of its own for the run.
  - As root, with btrfs missing from PATH, "btrfs not found on PATH" is said before any command runs (behind the
    per-command sudo fallback, sudo's PATH decides, as before).
  - Where sudo refuses every btrfs command, "Could not fetch complete info" comes once for each filesystem, naming all
    its mounts, where 0.51 gave one note (and with -s one scrub start) for each mount.
  - Behind the per-command sudo fallback, where a sudoers rule lists mount paths, a filesystem whose first mount by
    name the rule leaves out is skipped whole (exit 2), even where it lists another of its mounts, through which 0.51
    read it: list the first mount too (Known limitations, above).

Upgrading to 0.51 from 0.50:
  - A mounted filesystem whose `btrfs filesystem show` lists every device as missing (each row MISSING; btrfs-progs
    4.9.1: no row and "*** Some devices missing") has its row, "N missing", and exit 1, where 0.50 said "Could not
    fetch complete info for <mount>: <the reply's last line>. Skipping..." ("*** Some devices missing" on 4.9.1, the
    last MISSING row on 6.x) and exited 2.
  - The `btrfs filesystem show` that groups the mounts by filesystem at the start is read once more where a reply has
    no filesystem in it, by the rule each read follows since 0.50 (as root any such reply; behind the per-command sudo
    fallback one that holds glibc's abort line). On EL7, btrfs-progs 4.9.1 can abort there while devices are added
    back to back: 0.50 then showed a filesystem with subvolume mounts on two rows, and -s -m 1 could start a second
    scrub of it. A show that is not read whole even then (it aborts again; behind the fallback on an EL7 terminal its
    reply is empty and is not read again) still leaves that mount a filesystem of its own for the run: much less
    often than in 0.50 as root or with no terminal, about as often behind the fallback on an EL7 terminal.
  - Behind the per-command sudo fallback, a `filesystem show` reply with neither the filesystem nor glibc's abort line
    (sudo's refusal) starts no second read, whatever the device stats or the kernel say: 0.50 then asked sudo for it
    once more, one more refused sudo that pam_faillock can count. For sudo's refusal the note and the exit code do
    not change. An empty reply, which is what an abort leaves on an EL7 terminal (glibc writes its dump to the
    terminal), starts none either, and where the device stats or the kernel asked for a second read, 0.50 read all
    three again and could recover: 0.51 says "Could not fetch complete info for <mount>" and exits 2.
  - Run as root, the btrfs commands get LIBC_FATAL_STDERR_=1: on EL7, when btrfs-progs 4.9.1 aborts, glibc's
    backtrace and memory map go into the reply statbtrfs reads, not onto the terminal, and the reply is read again as
    it is with no terminal.

Upgrading to 0.50 from 0.49:
  - A `btrfs filesystem show` reply with no filesystem in it is read once more too, in the same second read (the
    table, -d, each poll of -s and -w). On EL7, btrfs-progs 4.9.1 can abort in `filesystem show` while devices are
    added back to back: 0.49 then said "Could not fetch complete info for <mount>: *** Error in `btrfs': …" and
    exited 2 on a healthy filesystem. Behind the per-command sudo fallback, only a reply that holds that glibc line
    (a line btrfs wrote) is read again, beside a device stats reply btrfs wrote; one with no line of btrfs's (sudo's
    refusal) does not start a read again. A reply that stays costs each read one more round of commands.
  - The embedded multiCMD is now 1.75. It runs whenever the installed multiCMD is older than 1.75, missing, or
    fails to import. Reports and exit codes do not change.

Upgrading to 0.49 from 0.46:
  - A device btrfs does not have open counts as missing also where `btrfs filesystem show` lists it as present (on
    EL7: a device wiped, or swapped for a blank one at the same name, or a loop device detached, then a degraded
    mount with no reboot since the filesystem was last mounted whole; on 6.1: a loop device detached, a sprout's own
    device, or a disk that came back and was scanned without being opened): "<paths>, 1 missing", a
    note "btrfs does not have 1 of its devices open (open: …)", and exit 1, where 0.46 showed every device present,
    with exit 0 (2 after a scrub that did not complete). statbtrfs asks the kernel: from kernel 5.6 the devices in
    /sys/fs/btrfs/<fsid>/devinfo/ less those in devices/ (a disk that came back and was scanned, but not opened
    again, is still counted), on older kernels (EL7) its count of devices less the list of those open; where it
    can't ask, it counts from `btrfs filesystem show` alone, as before.
  - While a device is added, removed or replaced, btrfs's commands can answer for a moment as if one were gone. So a
    filesystem whose reading says a device is missing, or whose device stats came back with anything but counters, is
    read once more, at once, and the second reading counts: in every read (the table, -d, each poll of -s and -w),
    all such filesystems together. On EL7, where the kernel's count says more is missing than show does, it waits
    0.5 s first. A device that really is missing, or a lasting "No such device" reply (an EL7 sprout's seed), makes
    each read one round of commands longer (on EL7, 0.5 s longer where only the kernel sees a missing device).
    Behind the per-command sudo fallback, a device stats reply with no line btrfs wrote (sudo's refusal) is never
    asked again, whatever show or the kernel says.
  - When each btrfs command has to run through sudo (sudo allows btrfs but not statbtrfs), -s now starts scrubs
    with a password sudo too, on the password asked at the start: the start runs as `sudo -n` in the terminal's
    session, in a process group of its own, so the terminal's Ctrl-C and hangup still don't reach the scrub. 0.46
    said "Could not start scrub on <mount>: sudo: a terminal is required to read the password …" (sudo 1.9.5,
    1.9.9 and 1.9.16; EL7's sudo 1.8.23: "no tty present and no askpass program specified"). With nothing
    remembered (sudo set to ask every time, a background run that could not ask) it says "… a password is required",
    also for a sudo that signs in with no question, which 0.46 started there (and then could not read: exit 2).
  - With no terminal (cron, ssh, mssh) through that sudo, statbtrfs first runs `btrfs filesystem show` on the first
    btrfs mount through plain sudo, to decide. Where it fails (one failed login a run with pam_faillock, where 0.46
    counted one a command), every command runs as `sudo -n` (sudo 1.9.9 still counts each). Where it works, the
    commands run as before, and a command sudo refuses (a password for `btrfs scrub start` only) is counted as in 0.46.
  - The notes about what could not be read name what sudo or btrfs said: "Could not fetch complete info for
    <mount>: sudo: a password is required. Skipping...", "Could not read the device stats of <mount>: Sorry, user …
    is not allowed to execute …", "Could not read the scrub status of <mount>: WARNING: failed to open status file …".
  - Device stats are read for a device path that holds a space (0.46 skipped them: 0 errors, or N/A). A device whose
    query btrfs says failed now adds "Could not read the device stats of <mount>: <btrfs's line>" and
    exit 2 (1 when a problem is found), where 0.46 showed the other devices' sum as the whole. A device whose query
    btrfs answered with "No such device" (EL7 does so for a sprout's seed device) gets a note instead, "error counters
    N/A for <device>", and no exit 2; when every query is answered so, no counters were read at all: "Could not read
    the device stats of <mount>: <the reply's last line>" (the "No such device" line itself), exit 2, as in 0.46,
    which printed no reason.
  - -s -d: a skipped filesystem that could not be checked ends "skipped by -d, but it could not be checked: see the
    notes above", where 0.46 said "it has a problem"; one whose `btrfs filesystem show` failed now counts in "N
    skipped by -d need attention".

Upgrading to 0.46 from 0.45:
  - When each btrfs command has to run through sudo (sudo allows btrfs but not statbtrfs), a command that sudo
    wants a password for now fails at once instead of hanging: on a terminal the status and cancel commands run
    through `sudo -n`. statbtrfs then says "Could not fetch complete info for <mount>" or "Could not cancel the
    scrub on <mount>: sudo: a password is required.". 0.45 waited there until a Ctrl-C, newer sudo under a
    prompt that took no answer and showed a password typed into it.
  - sudo is now asked at the start when statbtrfs runs in the foreground of a terminal, also when its input is
    not the terminal (`statbtrfs </dev/null`, a pipe). 0.45 asked nothing there: a sudo that wanted a password
    hung at the first command.
  - A `btrfs device stats` that printed no counter (sudo refused that one command, or btrfs failed) no longer
    reads as 0 errors in every column with exit 0: its row says N/A, a note says "Could not read the device
    stats of <mount>.", and the exit code is 2 (1 when a problem is found elsewhere).
  - A run with its input closed (`statbtrfs 0<&-`) no longer ends in an AttributeError traceback: closed input is
    not a terminal. A Ctrl-C during -s there hit the same error.
  - The embedded multiCMD is now 1.70. It runs whenever the installed multiCMD is older than 1.70, missing, or
    fails to import. Reports and exit codes do not change.

Upgrading to 0.45 from 0.44:
  - A Ctrl-C during -s, answered y, now says when a cancel failed: "Could not cancel the scrub on <mount>: <what
    btrfs said>", and to see where it stands with `btrfs scrub status <mount>`. 0.44 said "Cancelled scrub"
    whatever btrfs answered, also for a scrub that had finished while the prompt waited (btrfs: "not running") or
    a cancel that sudo refused, which left the scrub running.
  - The embedded multiCMD is now 1.67. It runs whenever the installed multiCMD is older than 1.67, missing, or
    fails to import. Reports and exit codes do not change.
  - pip no longer installs multiCMD for statbtrfs. The requirement guaranteed nothing, since statbtrfs runs its
    own copy in place of an older one, and with stock pip 9 (EL7, EL8) and multiCMD 1.57 or older installed it
    stopped `pip3 install -U statbtrfs` with `configparser.DuplicateOptionError`. A multiCMD installed only for
    statbtrfs can stay or go.
  - The package names its license as an SPDX expression, `GPL-3.0-or-later` (built with setuptools 77 or
    later). pip 9 does not read that field: `pip3 show statbtrfs` there says `License: None`.

Upgrading to 0.44 from 0.43:
  - The embedded multiCMD is now 1.61. It runs whenever the installed multiCMD is older than 1.61, missing, or
    fails to import, so multiCMD itself need not be upgraded. Reports and exit codes do not change.
  - The embedded copy now unpacks with zlib, not lzma. statbtrfs no longer fails to start on a Python built
    without lzma (a self-compiled Python without xz-devel) when it uses the embedded copy.
  - A Ctrl-C can no longer leave Python's thread-start lock held. In 0.43, one that landed just as a check
    started its threads could: statbtrfs then hung at its next command (the scrub cancel after -s) until a
    second Ctrl-C, which left the scrub running; on Python 3.6 only Ctrl-\ ended it. This was rare.
  - Python 3.6 to 3.10: a Ctrl-C just as a btrfs command starts no longer crashes the Python that starts it. In
    0.43 that left a core dump on 3.6 and 3.7, and on hosts with abrt or systemd-coredump a crash report.
  - Python 3.6 to 3.10: a second Ctrl-C while -s cancels its scrubs (after you answered y) can no
    longer leave a `btrfs scrub cancel` running unseen after statbtrfs exits. One that landed as it started
    could in 0.43; now that cancel does not run.
  - Known, Python 3.6 to 3.10: a second Ctrl-C just as -s starts a `btrfs scrub cancel` waits for that start,
    normally about 1 ms. If the Python that statbtrfs runs on sits on an NFS mount that stopped answering, it
    does nothing until the mount answers (multiCMD's docs/limitations.md).

Upgrading to 0.43 from 0.42:
  - A btrfs that the kernel forced read-only after an error (it then takes no writes) is now reported, in
    every mode: its Mount cell adds "forced read-only", a note says to find the cause in `dmesg` and then
    unmount and mount it again or reboot (btrfs refuses a remount read-write after an error), and the exit
    code is 1, problems found. 0.42 showed it as healthy, exit 0. It is read from /proc/self/mountinfo: a
    mount that is read-write on a filesystem that is read-only. Such a mount is then asked with
    BTRFS_IOC_START_SYNC, which fails with EROFS only on a forced filesystem: one mounted -o ro, or remounted
    read-only (`mount -o remount,ro`) on purpose, is not reported. If that check fails with any other error,
    a note says it could not tell, and the exit code is 2. The marker comes first in the Mount cell, which the
    table cuts at the end.
  - -d (skip filesystems scrubbed within N days) skips the scrub, no longer the check: a skipped filesystem
    with device errors, scrub errors, a forced read-only state or an unreadable status is shown (row and note)
    and counts in the exit code, so `statbtrfs -s -d 7` exits 1 where 0.42 said "nothing to do" and exited 0.
    A healthy skipped filesystem stays out of the table, as before.
  - -s no longer scrubs such a filesystem (0.42 scrubbed it read-only and could end "finished, OK"): it is
    listed as "failed to start: forced read-only after an error; not started by this run", and the others are scrubbed.
  - If /proc/self/mountinfo can't be read, a note says the state was not checked, and the exit code is 2.

Upgrading to 0.42 from 0.41:
  - -s on a read-only mount now starts a read-only scrub (`btrfs scrub start -r`), which checks it and repairs
    nothing, so the run completes and exits 0 (1 if it finds errors). 0.41 started a read-write scrub, which btrfs
    aborts at once there, so it ended "did not complete" with exit 2. A read-write mount still scrubs read-write.
    The mount is asked with statvfs(); when it can't be asked, the scrub starts as before. On a filesystem
    with several mounts, -s scrubs through the first one in sort order that is not read-only (it repairs), and
    read-only only when every mount of the filesystem is; the run says "read-only scrub (repairs nothing)".
  - Advice to resume a scrub that did not complete says `btrfs scrub resume -r <mount>` on a read-only mount:
    a plain resume is aborted there too, as btrfs does not keep -r for a resume.

Upgrading to 0.41 from 0.40:
  - A scrub that did not complete (`aborted`: cancelled, or a read-only mount; `interrupted`: its process was
    killed) no longer reads OK: its error_summary shows `incomplete` (errors it found still show, and exit 1),
    a note under the table says to continue it with `btrfs scrub resume <mount>`, `-s` ends with "Scrubs ended;
    N did not complete or could not be read." instead of "All scrubs finished.", and the exit code is 2, the
    check failed: it found nothing wrong, but it did not check everything. This holds without -s too, for as
    long as the last scrub is the incomplete one, so a monitor running plain `statbtrfs` exits 2 until a scrub
    completes.
  - A scrub status that could not be read (`unknown`: another reader held the status file's lock, or the read
    failed) now exits 2 with the note "Could not read the scrub status of <mount>." In -s and -w that is only
    when it is still unreadable once the run ends (a reading like this holds a run for 10 s, as in 0.40).
    Without -s, a status that could not be read, or that reads `interrupted` (as one does for a millisecond as a
    scrub ends), is read again, up to 3 times 0.5 s apart, so a collision with another reader does not exit 2;
    -w's first poll does the same for `interrupted`.
  - btrfs's stderr now reaches the parsers, after its stdout. A status read that failed part way, which
    btrfs-progs report only there and with exit 0 (seen at the very end of a `btrfs scrub start -B` started
    elsewhere), reads as unknown instead of Never, so -s and -w read on to the finished record and its errors.
  - EL7 (btrfs-progs 4.9.1): scrub_rate is now filled in, computed as the bytes scrubbed over the duration, as
    current btrfs-progs compute it. A scrub that took under a second still shows N/A.

Upgrading to 0.40 from 0.39:
  - EL7's btrfs-progs 4.9.1 scrub status is now read: -s and -w follow a running scrub, -m holds the next
    scrub back, -d skips recent ones, and the status columns fill in. It prints no rate, so scrub_rate stays
    N/A there. For about the first 5 s of a scrub it prints only "no stats available", so the columns show
    Never.
  - -s and -w no longer take a failed status read for "no scrub running". `btrfs scrub status` fails when
    another reader has its file locked, so two watchers could end each other's runs. A failed read (shown as
    unknown), `interrupted`, or on EL7 Never, now ends a run or frees a -m slot only once it has held for 10 s,
    so -w on an idle, never-scrubbed EL7 filesystem takes 10 s to exit, and a really interrupted scrub is
    reported 10 s later. Other hosts exit at once.
  - A resumed scrub's time is now read on current btrfs-progs, so -d skips it.
  - The embedded multiCMD is now 1.58: no change to how commands run. The embedded copy also runs when the
    installed multiCMD fails to import in any way, not only when it is older or missing. multiCMD itself need
    not be upgraded.

Upgrading to 0.39 from 0.38:
  - The embedded multiCMD is now 1.57. It runs whenever the installed multiCMD is older, so multiCMD itself need not be upgraded.
  - Known: on EL7, btrfs-progs 4.9.1's scrub status is not read, so `-s` can say a scrub finished while it runs and the status columns stay `Never`. A checksum error still shows. Planned for 0.40.
  - Faster command starts on Python 3.6 - 3.10, where the embedded multiCMD 1.57 imports only built-in
    modules in the wrapper that puts each command in its own process group (about 7 ms to 3.5 ms of CPU
    per command on Python 3.6.8). Nothing else about starting a command changes.

Upgrading to 0.38 from 0.37:
  - multiCMD 1.56 or newer is required (the embedded copy is 1.56).
  - An unreadable filesystem now prints only the note under the table, "Could not fetch complete info for
    <mounts>. Skipping...". The three lines before it ("Could not parse btrfs show info.", "Output from btrfs
    filesystem show was:" and the raw output) are gone.
  - statbtrfs | head, or any reader that exits early, now ends quietly with exit 141 (128 + SIGPIPE)
    instead of a BrokenPipeError traceback and exit 1.
  - Ctrl-C outside -s and -w (say while btrfs hangs on a dying device) exits 130 quietly instead of a
    traceback.
  - -s and -w clear the screen with ESC[H ESC[J, so a long run no longer pushes tables into the scrollback of
    terminals that treat ESC[2J that way.
  - Library callers: find_btrfs_mounts() takes no argument and execute_command(s) lose wait=.

Install:
sudo pip install statbtrfs

Development:
  pip install -r requirements-dev.txt
  pytest                                 # unit tests (offline)
  pytest --cov=statbtrfs --cov-fail-under=85
  pytest -m live                         # optional status-only smoke on a btrfs host (as root)
