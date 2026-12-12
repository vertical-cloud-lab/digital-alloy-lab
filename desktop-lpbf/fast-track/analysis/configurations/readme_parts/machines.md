## 7. Cost, schedule and shop hours

Script: `machines_ref.py`. Data and the full write-up: [`machines/README.md`](machines/README.md). Status:
`from repo` and `hand calculation`. Nothing here is a simulation: these columns are in the table so that the video
can show cost and time next to the physics.

**What it shows.** The fast-track machines cost $29,000 to $71,500 with the planned laser and reach their first
tracks in 2.6 to 12.2 weeks. PR 266's machine costs $123,500 to $196,000 and reaches its first prints 8 to 14 weeks
after its design freeze. The flat redesign cuts FT-1's shop hours from 165 to 76 and its made-parts cost from
$11,000 to $7,500.

**Files that disagree.** The machines area found 13 places where two files in the repo give different numbers for the
same thing. They are listed, with the one used here, in [`machines/disagreements.csv`](machines/disagreements.csv).
The largest is PR 266's cost:

| Where | PR 266's cost |
|---|---|
| `desktop-lpbf/bom.csv` on this branch (64 lines, last changed 2026-11-25), quantity × unit price summed | $76,500 to $161,000 |
| The fast track's `README.md`, Short answer | $70,500 to $154,000 |
| `bom.csv` on PR 266's own branch (71 lines, 2026-12-09), and its README | $123,500 to $196,000 all new; $90,000 to $152,000 with used parts |

The fast-track branch carries an older copy of PR 266's `bom.csv`, seven lines shorter than the one on PR 266's
branch. **The table uses PR 266's branch,** because it is the newer file and it is the one its own README quotes. A comparison made from
the fast-track branch's copy would make PR 266's machine look $35,000 to $47,000 cheaper than its own documents
say. Merging PR 266's branch into the fast track's, or deleting the stale copy, would remove the mismatch.
