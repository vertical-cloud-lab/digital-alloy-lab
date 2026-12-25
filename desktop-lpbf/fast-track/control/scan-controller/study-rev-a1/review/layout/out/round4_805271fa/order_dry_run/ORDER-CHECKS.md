# Order checks: scan-controller.kicad_pcb

Written by `kicad/export.py` at 2026-12-25T11:59:34Z. Board sha256 `f20d16d084f1…`. **Passed:** every check passed or has an override with a reason.

| Check | Result | Count | What it found |
|---|---|---|---|
| `kicad_drc` | pass | 0 | 0 DRC errors outside the via rule, 0 unconnected, 0 parity issues; the "no via in SMD pad" rule's 0 hits are left to via_in_smd_pad. |
| `via_in_smd_pad` | pass (override not needed) | 0 | 0 of 354 vias have their hole in an SMD pad or within 0.20 mm of one (0 under paste, 0 in pads of fitted parts) on 0 pads of 0 parts; 4 locked U1 thermal vias excepted. DRC's 0 via-rule hits all appear in this list. |
| `bom_lcsc` | pass | 0 | 0 BOM/CPL problems in 190 fitted parts, 85 BOM rows, 190 CPL rows. |
| `cpl_landing` | warn | 0 | 0 of 190 CPL rows would put JLC's part off our pads or turned (none); taken separately, 0 rows have the wrong position and 0 the wrong rotation (pin 1 off pad 1, or pads off pads for symmetric parts); 186 land; 5 need a person's look (C1 pin1_unverifiable, Q2 unverified, U20 unverified, U21 unverified, U50 unverified). |
| `jlc_body_collision` | warn | 0 | 0 part pairs collide (JLC body on another part's JLC body, courtyard or pads); 186 of 190 placed parts checked with JLC's body; 4 without JLC data (courtyard only); 1 JLC bodies reach past their own courtyard by > 0.10 mm without touching another part (J1 5.8 mm^2, 5.8 of it off the board). |
| `paste` | fail, overridden | 2 | 2 fitted SMD pads without paste or paste apertures without a pad; 43 warnings (paste_overprint 43 on A1); smallest stencil area ratio 1.18 at 0.12 mm (587 apertures of placed parts). |
| `solder_mask` | pass | 0 | 0 pad openings expose copper of another net; 0 parts or part pairs have a mask web under 0.10 mm between different-net pads (none; JLC may remove such webs, so solder can bridge). |
| `tht_smd_spacing` | warn | 19 | 19 THT/SMD part pairs (27 pad pairs) closer than 2.5 mm (closest 1.425 mm, J4:1 to R41:1). |
| `board_edge` | warn | 0 | 0 parts have pads off the board; 11 parts have a body or pad closer than 2.5 mm to the edge (closest J1 0.00 mm); bodies past the edge: J1, J2. Board 166.0 x 100.0 mm. |
| `fiducials` | warn | 1 | No fiducial marks on the board: JLC adds them on the 5 mm process rails it adds by default (the rails stay on the delivered boards). |
| `silk_on_pads` | warn | 129 | 129 silkscreen items (on 110 parts or the board) come within 0.15 mm of a pad opening or hole; JLC removes that silkscreen, so check that refdes and pin-1 marks stay readable. |

## Overrides

- **`paste`** (count 2; by layout review, PR 653 (to be confirmed by Sterling), date 2026-12-25, max_count 2; from order-overrides.json): Rev A1 round 2 leaves the Pico's TP2 and TP3 pads (USB DM and DP, 0.5 mm apart, no net) without solder paste on purpose, so they cannot bridge. The Pico 2 data sheet (section 3.2) lets unused test points stay unconnected. Any other pad without paste still stops the export.

## Files

- `scan-controller-gerbers.zip`: sha256 `fc6e758fcdeefb1b318f9764875f6b2ddeb26c563cd7ab9922064b453219296d`
- `scan-controller-bom.csv`: sha256 `39312a769712d4c731f12fdcb6be3c035f3b285ff1f59702f87722da85a73254`
- `scan-controller-cpl.csv`: sha256 `bd2d94d8c24133cb5249a9cd236cf91fe86bbd90556a073c6b43a600550d3989`
