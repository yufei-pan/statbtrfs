# statbtrfs: progress

Open work lives here and nowhere else (RULES, "Long work: the progress file"). Edit rows in place, in the commit that changes the work.

## Goal
- 2026-11-05, for every cas tool: "we improve the cas scripts iteratively. feel free to add scope / tasks if when doing some work, you noticed some other thing that can be improved with cas scripts." (the user; no goal for this repo alone is written in the repo)

## Open work

### Full gate before a cas-toolbox roll-up pins it
- **0.55's full gate.** State: passed 2026-12-25, the day of its release, at first runs, no RERUN or FAILED line: the suites on 3.14, 3.11 and 3.6; CentOS 7 on 3.11 and 3.6.8, the suite and real btrfs as root. Main's CI for its push (run 51874746802) is green in all its jobs at the first attempt. The upgrade from PyPI: the files equal the tag. The week-53 roll-up pins 0.55. From: cas/CLAUDE.md's Monday roll-up rule.

### statbtrfs 0.56 (after 0.55; built 2026-12-27, feat/056 bc00c84: the rows below but the one that waits for a VM, the smaller points that 0.55 left, and multiCMD 1.86 embedded; 790 tests passed on 3.14, 3.11 and 3.6; its review and its runs on real btrfs go on)
- **The two deferred entries of docs/limitations.md** (both as in 0.54): a filesystem that btrfs forced read-only, and somebody then remounted read-only, reads healthy; the advice to resume a scrub can name a mount point that was unmounted meanwhile. State: not started. From: the build and reviews of 0.55, 2026-12-25, not asked.
- **Check before 0.47's release, if a test VM has btrfs with sudo 1.9.14 or later: a scrub started on a terminal through sudo survives the terminal's close** (0.47's build measured it with real btrfs on sudo 1.8.23 only; on 1.9.16 a stand-in survived, and sudo gave the command no pty as its stdio is not a terminal). State: not run: no test VM has sudo 1.9.14 or later with btrfs (the root-test VM has sudo 1.9.13p3, 2026-11-28), so 0.49 was released without it (the main session's call, 2026-11-30); run it when such a VM exists. From: 0.47's second opinions (s05 item 10).

- **Ideas for a later version** (from the 0.52 design, 2026-11-30, not asked): (1) statfs's `f_fsid` for a mount that does not open; (2) keep a reply that was whole in the first read when the read again's is not. State: measured (dc053sb, 2026-12-01), not recommended: (1) holds on both kernels but needs a second route on Python 3.6 and only removes Q2's split, seen only in the loop; (2) would cut about a third of root's exit 2s in the loop, and 0.53 removes all of them where a mount opens. Not planned; kept here until the user says drop.

- **Left for the version after 0.55** (other readers, looked up in its code on 2026-12-25; what is small of theirs goes into 0.55): at a terminal, where `btrfs` needs a password and another rule needs none, sudo is never asked and the run ends with exit code 2, and without a terminal with 1 (a known limitation to propose for the latter); a mount that another one covers, or that is a single file, is still used, and one that a mount over its parent folder hides is never checked, with exit code 0; off a terminal `-s` and `-w` write the whole table at every look, about 1 MB an hour. State: not started. From: the user, 2026-12-25, typed to chief: "for the reviews and unfinished works, I think we should still finish them."

### Standing rows
- **Deferred work** is in `docs/limitations.md` (entries of kind "deferred"); each names when it is revisited.

## Standing decisions
The user's rulings on how the cas repos are worked, one line each; a line changes only on the user's word. The cas monorepo's CLAUDE.md holds the same list, with how to reach the test machines.
- Deferrals (2026-11-05): "please do not ask me about features you think should defer to next version anymore. instead, note them down and after getting the current version done, start the next version right away. only ask me to approve things that are going into limitations that we do not have plans to fix it any time soon."
- The release gate (2026-11-09): "releasing a new version gate is only if it does not make an existing issue worse. even if the fix does not completely resolve the problem, if it makes the result more tolerable, we shall not gate it for release because there are still issues."
- Review before upload (2026-10-18): "commit and push is fine but when packaging, please follow the rule that need a code review before uvpack / upload to pypi".
- A test that passed only on a rerun (2026-11-06, "Green with a warning (Recommended)"): CI stays green with a warning, and "Before any upload, every such test still needs a written cause either way."
- Release pushes (2026-11-10, "Release OK covers it (Recommended)"): an OK for a release covers its push of main, the version tag and the GitHub release.
- Tests (2026-11-12, "Core per release, full at roll-up (Recommended)"): CI's own command on Python 3.14 and 3.11 in Docker before each release; the full gate (every Python in CI, macOS, EL7 on Python 3.11) before a Monday roll-up pin moves.
- CentOS 7 (2026-11-04): "for centos 7, which is already EOL, we only target all the last packages released for it. this also includes EPEL which is also in archive right now."
- EL8 (2026-11-05): "yes rocky 8 it is. let's also only test on them when you think test on real kernel is needed."
- macOS (2026-11-11): tests run on the user's own always-on Mac, as a standard user made for them, never with sudo.

## Questions waiting for the user
- Decided and answered questions, and the Calls to confirm of older releases, are in docs/progress/questions-decided.md (moved there word for word on 2026-12-25).
- **Calls to confirm from 0.55 (released 2026-12-25; no answer needed unless you would reverse one):**
  - (1) A mount point selects its filesystem alone: a cron line `-s /mnt/data/` scrubs /mnt/data and no longer the pools mounted below it, and `-s /` the root alone, both without a word. If you scrub by such a line, look at it once; for every pool give no pattern.
  - (2) A pattern that matches nothing is named and ends with exit code 2, also where a shell turned `/mnt/*` into every folder there.
  - (3) Decided by chief, not by you (C1360; to undo: "a path that is not mounted must never take a neighbour"): while pool1 is not mounted, `/mnt/pool1` still takes /mnt/pool10, as in 0.54; `/mnt/pool1/` does not.
  - (4) `-s` ends with exit code 2 on every run where /var/lib/btrfs cannot be written (nodes with a read-only root), as btrfs keeps no record of the scrub there.
  - (5) A sudo that needs no question for another reason than NOPASSWD (an ssh agent, Kerberos, an askpass program) is no longer asked once the run has outlived its terminal. With the terminal there nothing changes.
  - (6) For programs that use the library: `main()` sets SIGCHLD, so a call from another thread than the main one raises ValueError.
  - (7) Reviews with fewer readers than the rule asks: one outside second opinion was out (its plan's limit).
  - (8) Agents' rule slips, nothing in the repo or on a machine affected: foreground waits, a heredoc, a pointless `cp` that failed and wrote nothing.

## Closed
- Closed rows, one line each, newest first: docs/progress-closed.md.
