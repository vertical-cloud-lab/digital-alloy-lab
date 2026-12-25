# Order checks: scan-controller.kicad_pcb

Written by `kicad/export.py` at 2026-12-25T05:24:13Z. Board sha256 `b0b17a3a0655…`. **Passed:** every check passed or has an override with a reason.

| Check | Result | Count | What it found |
|---|---|---|---|
| `kicad_drc` | pass | 0 | 0 DRC errors outside the via rule, 0 unconnected, 0 parity issues; the "no via in SMD pad" rule's 199 hits (KiCad's per-type report cap) are left to via_in_smd_pad. |
| `via_in_smd_pad` | fail, overridden | 291 | 291 of 343 vias have their hole in an SMD pad or within 0.10 mm of one (283 under paste, 270 in pads of fitted parts) on 290 pads of 160 parts; 4 locked U1 thermal vias excepted. DRC's 199 via-rule hits all appear in this list. |
| `bom_lcsc` | pass | 0 | 0 BOM/CPL problems in 190 fitted parts, 84 BOM rows, 190 CPL rows. |
| `cpl_landing` | warn | 0 | 0 of 190 CPL rows would put JLC's part off our pads or turned (none); taken separately, 0 rows have the wrong position and 0 the wrong rotation (pin 1 off pad 1, or pads off pads for symmetric parts); 190 land; 1 need a person's look (C1 pin1_unverifiable). |
| `jlc_body_collision` | warn | 0 | 0 part pairs collide (JLC body on another part's JLC body, courtyard or pads); 190 of 190 placed parts checked with JLC's body; 1 JLC bodies reach past their own courtyard by > 0.10 mm without touching another part (J1 5.8 mm^2, 5.8 of it off the board). |
| `paste` | warn | 0 | 0 fitted SMD pads without paste or paste apertures without a pad; 43 warnings (paste_overprint 43 on A1); smallest stencil area ratio 1.18 at 0.12 mm (589 apertures of placed parts). |
| `solder_mask` | pass | 0 | 0 pad openings expose copper of another net; 0 parts or part pairs have a mask web under 0.10 mm between different-net pads (none; JLC may remove such webs, so solder can bridge). |
| `tht_smd_spacing` | warn | 19 | 19 THT/SMD part pairs (27 pad pairs) closer than 2.5 mm (closest 1.425 mm, J4:1 to R41:1). |
| `board_edge` | warn | 0 | 0 parts have pads off the board; 11 parts have a body or pad closer than 2.5 mm to the edge (closest J1 0.00 mm); bodies past the edge: J1, J2. Board 166.0 x 100.0 mm. |
| `fiducials` | warn | 1 | No fiducial marks on the board: JLC adds them on the 5 mm process rails it adds by default (the rails stay on the delivered boards). |
| `silk_on_pads` | warn | 120 | 120 silkscreen items (on 109 parts or the board) come within 0.15 mm of a pad opening or hole; JLC removes that silkscreen, so check that refdes and pin-1 marks stay readable. |

## Overrides

- **`via_in_smd_pad`** (count 291; by Sterling (issue 551), date 2026-12-24, max_count 291; from order-overrides.json): JLCPCB paused assembly on 2026-12-24 because vias sit open in SMD pads (no epoxy or copper fill, tented on the bottom). Sterling chose to have the five rev A boards assembled as they are. 291 = 290 vias with their hole in an SMD pad plus the GND via whose hole is 0.036 mm from D5's pad 1. The risk is solder wicking into the vias (opens) and spatter or bridges; bring-up/CHECKLIST.md lists the joints to inspect and the bench tests that find a dangerous fault before any laser is connected. Rev A1 moves every via off the pads.

## Files

- `scan-controller-gerbers.zip`: sha256 `5414f0625a6b97cad1885365270a0f6655030ba4e9d1cadb38440b5a1e8f8828`
- `scan-controller-bom.csv`: sha256 `b0d8d3010403ab3492d571f8e1cdf800ab4f5d725e7b4141e161642b0bee548e`
- `scan-controller-cpl.csv`: sha256 `7602cc4bb843dab4c83b0eaed2b45e4daff585925f078c4e1bbb5c288aa10887`
