# The gate against a baseline: planted faults on round 2

Written by `scripts/test_ratchet.py`. Each fault is planted in a copy of round 2 by `oss/plant_fault.py` (moved parts keep no copper on a routed board, so each is also judged `--unrouted`). "Without": the gate as it stands. "With": `--baseline` round 2's own report (`out/round2.json`, or `out/round2_unrouted.json` for `--unrouted`), `--ratchet 2`. Round 2 itself fails on the 7 checks of finding No. 1 either way; the columns give what fails beyond them.

| Case | Judged | Without the baseline: gate, beyond No. 1 | With the baseline: gate, beyond No. 1 |
|---|---|---|---|
| round 2 | routed | failed: nothing | failed: nothing |
| round 2 | unrouted | failed: nothing | failed: nothing |
| round 2b | routed | failed: nothing | failed: nothing |
| round 2 with the corrected placement for No. 1 | unrouted | passed: nothing | passed: nothing |
| C3 moved 35 mm: the buck's input capacitor, rule U1-CIN, rated later today | routed | failed: nothing | failed: `U1-CIN` |
| C3 moved 35 mm: the buck's input capacitor, rule U1-CIN, rated later today | unrouted | failed: nothing | failed: `U1-CIN` |
| C22 moved 35 mm: U31's logic-side bypass capacitor, a later rule | routed | failed: nothing | failed: `C22-serves-U31.1`, `U31.1-bypass` |
| C22 moved 35 mm: U31's logic-side bypass capacitor, a later rule | unrouted | failed: nothing | failed: `C22-serves-U31.1`, `U31.1-bypass` |
| D20 moved 35 mm: the TVS on CLK at the DB-25, later rules | routed | failed: nothing | failed: `D20@CLK_N-inline`, `D20@CLK_P-inline` |
| D20 moved 35 mm: the TVS on CLK at the DB-25, later rules | unrouted | failed: `auto:protection:D20:CLK_N`, `auto:protection:D20:CLK_P` | failed: `D20@CLK_N-inline`, `D20@CLK_P-inline`, `auto:protection:D20:CLK_N`, `auto:protection:D20:CLK_P` |
| C49 moved 35 mm: U27's bypass capacitor (the gate driver) | routed | failed: `auto:serves:C49` | failed: `C49-serves-U27.1`, `auto:serves:C49` |
| C49 moved 35 mm: U27's bypass capacitor (the gate driver) | unrouted | failed: `auto:serves:C49` | failed: `C49-serves-U27.1`, `auto:serves:C49` |
| C18 moved 35 mm: PS1's input capacitor | routed | failed: `auto:serves:C18` | failed: `C18-serves-PS1.2`, `PS1.2-bypass`, `auto:serves:C18` |
| C18 moved 35 mm: PS1's input capacitor | unrouted | failed: `auto:serves:C18` | failed: `C18-serves-PS1.2`, `PS1.2-bypass`, `auto:serves:C18` |
| U30 not fitted: the head side's 3.3 V regulator dropped from the BOM | routed | failed: nothing | failed: `C20-serves-U30.2`, `U30-CIN`, `U30-COUT` |
| U30 not fitted: the head side's 3.3 V regulator dropped from the BOM | unrouted | failed: nothing | failed: `C20-serves-U30.2`, `U30-CIN`, `U30-COUT` |
