# Three requests for the open items that would delay FT-1's first print (Dec 30, 2026)

These are the three largest open items in [`../fixes.md`](../fixes.md) section 4, each written as a comment a person
can paste. Each file starts with the plain `@claude` handle. None of them has been posted. Each was checked against
the audit branches and the PR heads on Dec 30.

1. [`1-real-machine.md`](1-real-machine.md) asks for one control program that runs the real machine (audit 7 C-04,
   audit 4 O-1).
   - **Post on PR 556.** Its branch has the scan driver and the PR 510 join test, and the two patches here are made
     against it.
   - **Branch:** a new PR stacked on PR 556's branch. It merges PR 510 and PR 562 and this PR's `control/` fixes, then
     adds the missing commands.
2. [`2-scan-programs.md`](2-scan-programs.md) asks for scan programs that the scan controller accepts (audit 7 C-03,
   audit 1 C-21 and C-22).
   - **Post on PR 556.** The Python and C checks the programs must pass, and patch 0001's keep-out, exist only there.
   - **Branch:** a second new PR stacked on PR 556's branch. It is independent of the first, and the two can run at
     the same time.
3. [`3-pr506-wire-list.md`](3-pr506-wire-list.md) asks for PR 506's wire list to be regenerated for audit 6's items,
   including the two Pi inputs moved to GPIO 5 and 6.
   - **Post on PR 506.** The wire list's generator and its outputs live on PR 506's branch, and the run works there.
   - **Timing:** post it first, because the cabinet is wired Jan 5 to 7.
