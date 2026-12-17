# CuDED-1 controls and interlocks: subsystem Pareto study (issue 522)

Plan (written 04:15 UTC, 2026-12-17; replaced by the study when done):

- 04:22-04:40 context (done: fast track X-CONTROLS and S-LASER, BOM C01-C09, S01-S11, G04, W06, safety README,
  PR 294's LPBF controls study and its two Edison answers); read the laser interfaces (Raycus RFL-C, MAX MFSC, JPT).
- 04:40-05:15 live reads: controllers (Mesa 7I96S/7I84U, Duet 3, a Klipper board, grblHAL, CLICK, Productivity,
  S7-1200, Beckhoff), safety logic (G9SE-201, SC10-2, G9SP, 440C-CR30, PNOZmulti 2, LG5925, a safety PLC),
  door switches (D4NS, coded non-contact, guard locking), photodiode parts.
- 05:15-05:30 options.csv, README verdict, pick.json, reads.csv; lint; checkpoint 1.
- 05:30-07:00 front.py (cost, lead, PL, trip time, hours/risk), more reads, BOM proposals, open questions; checkpoint 2.
- 07:00-08:15 interlock matrix, back-reflection trip-time budget, the LSO review list; commit after each.
- 08:20 final lint and commit.
