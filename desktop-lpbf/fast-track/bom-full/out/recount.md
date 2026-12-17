# Independent recount of FT-1 quantities (sample of 94 rows)

Method: for each sampled row with `qty_FT-1` > 0 and a CAD count, I found the model parts or fab pieces that are that item in `out/model-parts.csv`, `model-solids.csv`, `fab-pieces.csv`, `fab-holes.csv` and `cables.csv`, decided how many units each contributes (solids, solid sizes, summed box lengths, centerlines from volume, pieces x quantity), took each part at its largest count over S1, S2, FT-1/t3, FT-1/d40 and FT-1/d25, and summed. Row-by-row results are in `recount.csv`.

Snapshot: the BOM was regenerated during this check (the working tree changed at 03:26-03:27 UTC, and bom ids after about B0188 shifted). Everything here is checked against the committed `bom-full.csv` and `out/` at commit 136dd2f3, and the line files as of that commit (plus the unchanged ones in the tree).

## Summary

| | rows |
|---|---|
| agree | 87 |
| disagree | 5 |
| unclear | 2 |
| total | 94 |

Strata: 19 screws, 10 nuts and washers, 9 T-nuts and brackets, 11 extrusion, cut-charge and tube rows, 11 wire and cable rows, 15 seal and fitting rows, 16 raw-stock and made-part rows, plus terminals and others. The 10 largest unit=each rows (B0015, B0017, B0379, B0003, B0344, B0008, B0011, B0020, B0373, B0384) all agree.

Whole-table cross-check: I also evaluated every model, fab and cable line's `per` expression with my own aggregation of the raw tables (largest count over FT-1's builds, the `MK-` enclosure exclusion, the all-zero parts.csv exclusion, fab pieces by state and model presence) and compared it with `out/line-values.csv`: 576 model and fab lines and 10 cable lines (fixed lines excluded). All but one are equal; the exception is the raw-table quirk below, which the BOM handles. The quirk is that the two substrate-disc parts (`MK-05`, `MK-29`) have `model-solids.csv` rows only under build `*`, so a per-build size lookup finds none; the BOM handles it (5 screws, B0188).

## Disagreements

| bom_id | BOM | recount | likely cause |
|---|---|---|---|
| B0523 (2 in. round bar, MK-19b) | 5 in. | 3 in. | `fab-pieces.csv` MK-19b has qty 2 (the box door's 33.9 deg block and the cube's 24.8 deg block). FT-1's model has only the box block (the cube block is FT-1V), but the fab rule keeps the piece because its name contains both "box" and "cube". One 48 mm piece plus kerf is 2.0 in., so 3 in. The same piece quantity also sets the made-part job for MK-19b (B0423: quote covers 2 pieces). |
| B0177 (3/8-16 hex nut) | 4 | 2 | The model draws 2 front studs with nuts (the back 2 are cut off flush). The BOM takes the larger of that and MK-01 hole F (4 holes), but hole F is for four #10 studs (4.8 mm, "ft_vendor's older estimate"), not 3/8-16. Neither table supports four 3/8-16 nuts. |
| B0296 (3/8 in. 304 tube, in.) | 76.1 | 70.7 | Bend allowance uses a ratio (1.30) taken over all configurations, including FT-1V's 1076 mm bent feed line. FT-1's own pieces give about 1.19 (centerline from solid volume over wall section, plus 25 mm a piece). The other tube rows are within 1 to 5 percent. |
| B0084 (6 mm PU tubing, m) | 5.826 | 5.775 | The three hoses are 1.937, 1.896 and 1.942 m; the BOM uses 3 x the longest. 0.9 percent, documented as conservative. |
| B0468 (type K extension cable, m) | 2.57 | 2.543 | 2 x the longer of the two runs (1.285 m) instead of 1.285 + 1.258 m. 1 percent, documented. |

Small related finding, not in the sample table: MK-20c (Scheimpflug wedges, qty 3: T3, box, cube) has the same two-variant problem. FT-1's model has two wedges (1.4 deg and 2.9 deg). B0429 (outside, printed job of 3) and B0522's 3 x 10 mm of bar count the cube's 2.5 deg wedge. It does not change B0522's 8 in.

## Unclear

- B0271 (3/8 in. bulkhead union, 3): 1 drawn plus 2 from a fixed estimate line (parts.csv G9, "2 bulkheads", not drawn). If G9's feed bulkhead is the one the model draws, one or both are double counted. Cannot tell from the tables.
- B0355 (M16 locknut, 6; and likewise B0356, 7, and B0357, 1): the count follows the model (one nut among each gland's 5 bodies), but the BOM's own note says to skip the nut if the HSK-K gland ships with one. If it does, all 14 locknuts duplicate the glands (B0349 to B0351). B0091's M25 glands say "with locknut".

## Rows that agree but depend on estimates

B0015 (127) and B0017 (125): the drawn part (96 and 89) reproduces exactly; the rest (31 and 28, fixed lines "not drawn") cannot be checked against CAD. B0003 (58, of which 12 are estimates), B0021 (16, of which 4), B0344 and B0343 (the L12 mast, boom, drop and tie are one fused solid; I recovered 2444 mm from the solid's volume over 314.5 mm2, matching the BOM's hand figure). B0505 (3 sheets of 1/2 in. plate): the three nests I checked fit (309 x 110 + 309 x 130; 367 x 103 + 307 x 190 against a 304.8 mm side), but I did not test that fewer would do.

## Possible double counts (same item on two rows)

No true duplicate row found. Near-duplicates that are separate physical items, listed in case consolidating orders is wanted:
- M3 x 6 mm: B0081 button head 18-8 (12), B0231 button head 316 (4), B0183 socket head 316 (9). M3 x 8: B0082 button head 18-8 (4), B0456 socket head 316 (14). M4 x 35: B0097 18-8 (10), B0185 316 (1). Same size, different head, material or vendor.
- M6 drop-in T-nut for a 30 mm slot: 80/20 13117 (B0017, 125) and McMaster 5278N47 (B0204, 4) are the same function from two vendors.
- B0383 (M4 washers, 18) merges the 16 duct-screw washers with the lid switch's 2 washers (same Bolt Depot 4514); that is one row, not a duplicate, and consistent with enclosure-optics line 99.
- B0034 (80/20 75-3595 bolt assembly, 2) includes its T-nut and screw, and B0017 correctly leaves out the back-beam T-nuts (the 2 solids 16 x 8 x 6 in "Brace pivot T-nuts"), so there is no double count there.
- B0402/B0398: 2 operation keys but 1 key bracket; the beam-tube switch's key is not drawn, so it has no bracket row either.

## Companion parts implied but not ordered, or inconsistent with the hole tables

- The beam-tube interlock switch: MK-10c/d hole A is tapped M3 (2) in `fab-holes.csv`, the BOM orders M4 x 35 SHCS (B0097) for the D4NS, and no nut row covers it. Either the taps should be M4 or the screws M3.
- Fastener sizes that differ from the hole table callouts (counts agree): B0036 M5 x 16 (MK-09d holes B and C call M5 x 25 and M5 x 20); B0097 M4 x 35 for MK-02e hole A (callout M4 x 25; the BOM adds 26.6 mm of cover); B0098 M3 x 20 (the model part is named "M3 x 12 flat head").
- B0353 (terminal marking tags) counts 76 blocks (48 + 12 + 16) but B0379 orders 72 (48 + 8 + 16): the mains strip is 12 in one and 8 in the other.
- The mains strip is drawn as Phoenix UT 4 blocks, and B0379 buys the DN-T12-A (24-12 AWG) for it; fine for 14 AWG, but it is not the drawn part.
- B0002's 80/20 30-2565 kits include 2 x 13025 T-nuts each. The 2 front knee braces end on 45 series posts, which take the 13049 (B0040), so 2 of the kits' 13025 are spare. Trivial cost.
- Screws into T-slots all have T-nuts (B0017, B0041, B0083, B0204, B0034). Screws into tapped holes or end taps have taps or end-tap charges (B0025: 13 = 8 + 4 + 1; B0024: 2). Washers named in descriptions are ordered (B0021, B0382, B0383, B0384, B0020, B0019, B0042).

## What the BOM did with this (2026-12-17, 03:45 UTC)

| finding | change |
|---|---|
| 2 in. round bar for MK-19b, 5 in. | Now one block per machine, 3 in. (`lines/stock-services.csv`, Speedy Metals p-2464): FT-0 and FT-1 take the box door's 33.9 deg block, FT-1V the cube's 24.8 deg one. The MK-19b Xometry line keeps its quote for both blocks, with a note that each machine needs one. |
| 3/8-16 hex nut, 4 | Now the model's 2 (`lines/bed-recoater.csv`, Bolt Depot 2565). MK-01 hole F stays flagged: its table was drawn for #10 studs. |
| 3/8 in. 304 tube, 76.1 in. | Kept, with a note: about 5 in. more than FT-1's own centerlines need, and 2 lengths of 60 in. either way. |
| 6 mm PU tubing, type K cable | Kept; both are already documented as rounded up by about 1 percent. |
| MK-20c wedges | Note only: FT-1 uses 2 of the 3 (T3 and box); printing all 3 costs about 7 g of PC. |
| 3/8 in. bulkhead unions, 3 | No double count: parts.csv G9's 2 are the purge diffuser's wall fitting and the door vent ("2 bulkheads"); the model's one is G3b's argon feed on the left wall. |
| M16, M20, M25 locknuts with the HSK-K glands | Still open: the vendor pages for the glands say whether a locknut ships with each. |
| Terminal marking tags 76 against 72 blocks | Consistent: the 76 tags also mark the mains strip's 4 PE blocks (DN-G10-10), 72 feed-through + 4 PE. |
| MK-10c/d M3 taps against the D4NS's M4 screws | Already flagged in `holes.md`; a design call, not a count. |
| 80/20 30-2565 kits' spare 13025 T-nuts | Kept: the kit is sold whole. |
