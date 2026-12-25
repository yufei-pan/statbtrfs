# statbtrfs: progress

Open work lives here and nowhere else (RULES, "Long work: the progress file"). Edit rows in place, in the commit that changes the work.

## Goal
- 2026-11-05, for every cas tool: "we improve the cas scripts iteratively. feel free to add scope / tasks if when doing some work, you noticed some other thing that can be improved with cas scripts." (the user; no goal for this repo alone is written in the repo)

## Open work

### statbtrfs 0.55 and later
- **Two known limitations that end with a small change:** a `btrfs` that is not installed is named in the note; a reply cut by an abort is told by the command's exit code and no longer by the C library's text. State: built and reviewed twice (2026-12-25), each mend in; which filesystems a pattern selects was looked at from the top, as three rounds of findings landed there: a mount point selects its filesystem alone, anything else is the pattern it was in 0.54 (feat/055, 340e3c2); with no terminal it asks sudo nothing that sudo can refuse; both reviewed, their mend in (1cc4e0f, 2026-12-25); left: the embedded multiCMD 1.85, the version, CentOS 7 and the Mac. From: chief's order of 2026-12-24 to read the limitations anew.
- **Under cron's PATH a healthy host exits 2:** root's crontab on CentOS 7 (and SUSE, Fedora) looks in `/usr/bin:/bin`, `btrfs` is in `/usr/sbin`, so a nightly `statbtrfs` says "btrfs not found on PATH" each time; statblk looks in the system's `sbin` folders since 1.64. From the second reader: a rule that lets `btrfs` run without a password beside one that asks makes a run from cron exit 1; a table in a pipe is cut to the terminal's width; a clock that is set back holds up `-s`. State: built for 0.55 (2026-12-25), reviewed with it. From: a fresh reader of the whole code (2026-12-25; it found nothing else here; a limit cut it short, another reads what was left), on the user's words to chief of 2026-12-25, "for the reviews and unfinished works, I think we should still finish them."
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

## Closed
- Closed rows, one line each, newest first: docs/progress-closed.md.
