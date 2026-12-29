# Round 2b: round 2 with the via fixes made

A candidate board, built on 2026-12-25 by [`../make_round2b.sh`](../make_round2b.sh) from
[`round2/round2.kicad_pcb`](../../../../round2/round2.kicad_pcb). It makes the two via fixes that the review
([`../../REPORT.md`](../../REPORT.md), findings 3 and 4) names as worth doing if the layout is opened again. Round 2
can be ordered without them. Nothing here has been ordered or sent to JLCPCB, and JLCDFM has not seen it.

## What differs from round 2

28 of the 351 vias moved, by 0.27 to 1.79 mm. 19 track segments were removed and 50 added (top 37, In2 12, bottom 1),
on 12 nets. The pours were refilled. **Nothing else changed:** parts, pads, hole sizes, board outline, solder mask,
paste and silkscreen are identical to round 2 (compared picture by picture from the two order zips). Rev A's
placement file fits as before. The title text is still "rev A1".

| Step | Vias | Which | Result |
|---|---|---|---|
| 1. The pcb-design skill's mover (PR 650) once more, at 0.20 mm instead of 0.10 mm | 18 of 18 moved, none stuck | U41 to U44 pin 4 (IN1 to IN4), pin 3 (GND) and three of their pin 2 (0V_F); U10.8, U51.2 (+3V3); U51.4, SW2.2 twice (GND); U12.3 (WD_CLR); U1.2 (+24V) | Every via hole is now 0.23 mm or more from any soldered pad. In round 2 these 18 were at 0.10 to 0.16 mm |
| 2. [`../move_between_pad_vias.py`](../move_between_pad_vias.py) | 10 of 10 moved, none stuck | R2, R5 (GND), R11, R52, R63 (+3V3), R13 (ARM), R16 (AUX1_RAW), C10, C18 (GND), C41 (GND_L) | No via is left between the two pads of a fitted two-pad part with its ring nearer than 0.3 mm to the other pad. In round 2 these were at 0.16 to 0.20 mm. R2's ground via is now 1.08 mm from the feedback pad |

Step 2 needs its own tool because the mover keeps a via `--gap` away from pads of its own net, but only the copper
clearance (0.15 mm) from another net's pad; run at 0.32 mm it moved these vias to 0.18 mm from the other pad. That
is worth a line in the skill (PR 650). Before and after at the buck's dividers:
[`../../img/round2b_r2_r5.png`](../../img/round2b_r2_r5.png).

Every moved via, round 2 above and round 2b below, for a check by eye:
[`moved_vias-1.png`](moved_vias-1.png), [`moved_vias-2.png`](moved_vias-2.png)
(drawn by [`../round2b_contact_sheet.py`](../round2b_contact_sheet.py)). I looked at all 28: each sits clear of
the pads beside it and joins its pad by one short track.

One thing a second look found: where an inner-layer track followed a moved via, the new piece meets the old track at
a corner sharper than 90° in five places (R63, R52, R16, R13 and one of step 1's). Round 2 itself has 67 such
corners from the first run of the mover (report, finding 12). They have no electrical effect. `--soft-corners` on
`move_between_pad_vias.py` avoids them for step 2 (tried in a scratch copy: KiCad DRC 0 / 0 / 0, netlist 0 shorts
and 0 opens); this board was built without it and is left as first committed, so anything started from it stays
valid.

Not changed by this: C12's via (the part is not fitted); the vias whose ring is within 0.20 mm of another net's
pad without being between a part's pads (31 here, 47 in round 2, 28 in rev A: the same distance as any track that
passes a pad); and findings 2, 5, 6 and 7 of the report.

## Checks

[`../check_round2b.sh`](../check_round2b.sh) runs them all; its output is [`checks/SUMMARY.txt`](checks/SUMMARY.txt).

| Check | Result |
|---|---|
| KiCad DRC with schematic parity, the via rule at 0.20 mm (`round2b.kicad_dru`) | 0 errors, 0 unconnected, 0 parity. Warnings as round 2: 85 + 12 silkscreen, 2 slivers, 1 loose track end |
| Netlist rebuilt from the order zip, two ways (vector; gerbv bitmaps at 20 µm per pixel) | 164 nets, 683 pins, 0 shorts, 0 opens, both ways |
| Order zip against round 2's order zip, picture by picture | Mask, paste, silkscreen and outline identical on both sides. Copper differs in 12.6 mm² (top), 17.4 (In1), 39.4 (In2), 16.6 (bottom), every spot at a moved via or its tracks. No pour strip was cut off; two In2 strips that round 2 had dropped, near (93, 14) and (142, 32), 31 mm² together, are filled again |
| Isolation, spacing, rings, holes, edge, from the zip's Gerbers | The same numbers as round 2: 3.5 mm barriers (0.94 mm at PS1 and PS2), different-net copper 0.15 mm, ring 0.15 mm, hole to other-net copper 0.30 mm, edge 0.65 mm |
| The repo's order gate (`kicad/export.py check`) on a scratch copy with patches 01 and 02 | Passed ([`checks/ORDER-CHECKS.md`](checks/ORDER-CHECKS.md)): 0 of 351 vias within 0.20 mm of a pad |
| The best-practices review's Pico test-point check | The same result as round 2: nothing under the seventh test point |
| JLCPCB's published limits, each row measured from the board, and again by KiCad's rule engine with the limits as its rule file (`checks/jlc_table.json`, `checks/jlc_drc.json`) | No row under a limit; the same numbers as round 2. Only the silkscreen rules fire, as on round 2 |
| The pours are current (`checks/refill_check.json`) | A refill changes none of the 16 |
| Crosstalk, with the repo's own model (`sim/si/`) in a scratch copy ([`../../out/crosstalk_rerun.json`](../../out/crosstalk_rerun.json)) | The same 148 net pairs as round 2, each within 0.05 % of its limit of round 2's value. Worst pair 46.7 % of its limit, as in round 2 and rev A |
| Temperatures, with the repo's own model (`sim/thermal/`) in a scratch copy ([`../../out/thermal_rerun.json`](../../out/thermal_rerun.json)) | Within 0.06 °C of rev A, and equal to round 2 to 0.1 °C, in all 30 cases |
| Mounting holes and sharp corners (`checks/mounting_holes.json`, `checks/sharp_corners.json`) | As round 2 at the mounting holes (report, finding 11). 72 sharp corners against round 2's 67 (finding 12) |
| The scan head's RS-422 pairs, ringing and the barrier's capacitance, with the repo's own models ([`../../out/crosstalk_rerun.si.json`](../../out/crosstalk_rerun.si.json)) | Equal to round 2 in every figure |
| Via holes against the paste apertures; courtyards; the buck converter's nets ([`../../out/via_under_paste.json`](../../out/via_under_paste.json), [`../../out/buck_nodes.json`](../../out/buck_nodes.json)) | Only U1's four thermal vias are under paste, as in round 2. No two courtyards overlap. The buck's switch, feedback and bootstrap nets are round 2's |
| The order zip against a fresh plot of `round2b.kicad_pcb`, line by line ([`../../out/zip_vs_fresh_plot_round2b.json`](../../out/zip_vs_fresh_plot_round2b.json)) | 0 differing lines in its 14 files |

Not done: JLCDFM (a vendor tool; the study ran it for round 2).

## Files

- `round2b.kicad_pcb`, `round2b.kicad_pro` (round 2's, unchanged), `round2b.kicad_dru` (round 2's rule at 0.20 mm).
- `rev-a1-round2b-gerbers.zip`: 11 Gerbers, 2 drill files and the job file, plotted with `export.py`'s options.
- `moves-1-mover-at-0.20.json`, `moves-2-between-pads.json`: every via moved, from where to where.
- `checks/`: the results above as JSON.
- `moved_vias-1.png`, `moved_vias-2.png`: the contact sheets.

To order this instead of round 2: this zip, rev A's placement file, and the BOM with patch 01. Run it through JLCDFM
first, as was done for round 2.
