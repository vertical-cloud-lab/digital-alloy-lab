# FT-1 audit, Dec 26 round, 4 of 8: powder, gas and heat

Independent audit for [issue 663](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/663), planned from
issue 658. Report only: no design file, order or other PR is changed. This folder holds the findings and the checks
written for them.

**Status: in progress (started 2026-12-28 22:18 UTC).** The findings are added as each piece is finished.

## Scope

The hopper (PR 511), recoater, dose, spreading, bed heating, time per build, argon use against the cylinders EHS
allows, purge time to the oxygen target, cross-flow velocity against powder pick-up, oxygen sensing, filters, soot and
depowdering.

## What was read, and at which commit

Every branch head matched the commit named in the hand-off when this run fetched it (2026-12-28 22:19 UTC):

| PR | Topic | Head |
|---|---|---|
| 294 | the design (`claude/desktop-lpbf-fast-track`) | 499a3a4 |
| 498 | fasteners | fe653cc |
| 500 | power and safety | 7fdcf98 |
| 504 | shop programs | cf54bf0 |
| 505 | procedures | 59cf1d8 |
| 506 | wiring and gas | 2837a3a |
| 508 | commissioning marks | c7437d4 |
| 510 | firmware and supervisor | bda5bdc |
| 511 | hopper | cc3a034 |
| 517 | gas monitoring and powder | 4395741 |
| 556 | firmware and supervisor | 6b4855a |
| 562 | build modules | 85ab455 |
| 649 | bring-up | 24ce205 |
| 653 | scan controller (`study/scan-controller-rev-a1`) | 43c39a4 |

## Method

1. Cold first: the findings in this folder were written before the earlier reviews were opened
   (`shop/rubber-duck-dec18.md`, `assumptions-audit/` on PR 561, `ablation/` on PR 564, `study-rev-a1/review/system/`
   on PR 653). The comparison with them is a separate section, added afterwards.
2. Own checks: the scripts in [`checks/`](checks/) are written for this audit and do not import the repo's scripts.
3. Each must-fix and should-fix is confirmed a second, independent way, and the report says how.
