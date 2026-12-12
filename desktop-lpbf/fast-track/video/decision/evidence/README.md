# Evidence images for the decision video (PR 294)

The decision video compares the fast-track configurations, lasers and made-parts routes. Its slides show what the
claims rest on: the listing a price was read from, the quote page, the model, the simulation. This folder holds
those pictures, each cut to at most 1760 x 820 so that it fits under a slide's title band at 1920 x 1080.

- Every picture is a crop of an image already in this repository, or a render of the merged model. Nothing is drawn
  on them. Small crops are enlarged (the factor is in the manifest).
- The repository and the video are public. The crops leave out seller names and usernames, contact details,
  sign-in prompts, order forms, quote numbers and browser warning bars. Each crop was looked at after it was cut.
- [`manifest.csv`](manifest.csv) has one row per picture: the slide topic, a caption saying what it shows, the
  original, the crop box, the scale, when the original was read from its source, whether its text is readable at
  1080p, and caveats. Figures whose text is too small have a row with `needs_redraw` and the data file to redraw
  them from.

![All 36 pictures](contact.jpg)

## Lasers

| File | What it shows | Caveat |
|---|---|---|
| [`laser-L1-ipg-ylr400-oco.png`](laser-L1-ipg-ylr400-oco.png) | The planned laser: a used IPG YLR-400-SM-EOS (400 W, single-mode) on OCO Industrial's own store, $2,099.99, '1 in stock, ready to ship', 30-day guarantee, ships from El Paso TX | The same unit's eBay listing was ended by the seller on Dec 6 as 'no longer available'; the two pages disagree, so availability is unconfirmed until a person phones the seller |
| [`laser-L1c-ipg-ylr500ac-laserresale.png`](laser-L1c-ipg-ylr500ac-laserresale.png) | The used 500 W alternative: IPG YLR-500-AC-Y11 (2018, air-cooled, single-mode, HLC-8 connector) on Laser Resale, asking $14,000 (new: $29,310), 'very good condition', seller can provide a video of it operating | No warranty; needs a collimator for the HLC-8 plug and control rewiring (PR 375's report, rank 2) |
| [`laser-L1d-ipg-ylr400-ebay-houston.png`](laser-L1d-ipg-ylr400-ebay-houston.png) | A second used IPG YLR-400-SM-EOS (2016), eBay, Houston TX: US $3,995 or Best Offer, 'removed working from a large shop', 14-day returns. Water fittings on top | Photo only: the listing's title, seller block and price are cropped out, so the price is in this caption. No delivery fiber shows in any of the listing's photos (PR 375's report, rank 3) |
| [`laser-L1b-ipg-ylr200-cad.png`](laser-L1b-ipg-ylr200-cad.png) | The 200 W backup, IPG YLR-200-SM-EOS (eBay, Houston, $2,450, refurbished, 30-day returns), as drawn in the model from its listing photos: back view with the water fittings and the connector strip | A CAD render, not a photo: no screenshot of L1b's listing was saved by any run |
| [`laser-120v-ipg-ylr-supply-table.png`](laser-120v-ipg-ylr-supply-table.png) | IPG's YLR data sheet: the air-cooled 200 and 300 W lasers take single-phase 100-240 V; 400 W and up need 200-240 V. Lasers up to 400 W carry a fixed 5 mm collimator; 500 W and up end in an HLC-8 connector | The 120 V run's pick is a YLR-300-AC (300 W); no listing image of one was saved |
| [`laser-120v-spi-redpower-qube.png`](laser-120v-spi-redpower-qube.png) | SPI redPOWER QUBE data sheet: 300 W and 500 W, both 100-240 V (5-12 A and 8-20 A); M2 1.1 on the 20 um fiber | Data-sheet figures; no unit with a price was found by the 120 V run |
| [`laser-120v-ipg-ylm-48vdc.png`](laser-120v-ipg-ylm-48vdc.png) | IPG YLM-SM modules (200 / 300 / 400 W, single-mode, BPP 0.37): 48 V DC input, 600 / 900 / 1,200 W, so a 120 V supply can feed them | A 2012 data sheet for OEM modules |
| [`laser-120v-raycus-c330-laserresale.png`](laser-120v-raycus-c330-laserresale.png) | Raycus RFL-C330-LM on Laser Resale (item 7955): 2021, new or like new, asking $3,100, 15 available; lower on the page: 48 V DC, 30 A max, water-cooled (350 W by PR 376's report) | Single-mode or multimode, core and M2 are not stated in the listing (a question for the seller) |
| [`laser-prc-raycus-rfl-c500am.png`](laser-prc-raycus-rfl-c500am.png) | A new PRC-made printing laser: Raycus RFL-C500AM data sheet (from a German distributor's PDF): 500 W, M2 < 1.1, 14 um core, 230 V, water-cooled, Ethernet / RS-232 / analog control | Sold by quote: no price or lead time. A PRC reseller gives the core as 25 um, so get it in writing; rank 2 in PR 374's report |
| [`laser-prc-max-elite-500.png`](laser-prc-max-elite-500.png) | PR 374's top PRC candidate: Maxphotonics Elite MFSC 500 (maker's page): 500 W, M2 <= 1.1 at a 10 um core, 1.5 kW from single-phase 220 V, QBH or QCS connector, 2-year warranty | Sold by quote: no price or lead time; water-cooled; the page states digital I/O (EtherCAT or PROFINET as options), not an analog power input |
| [`laser-prc-bwt-ventus-air-cooled.png`](laser-prc-bwt-ventus-air-cooled.png) | BWT Ventus BFL-ACW500-1 data sheet: 500 W, air-cooled, 14 um core, single-phase 220 V, 1.8 kW, RS232/AD | M2 is not stated ('close to the diffraction limit'), so single-mode is open until BWT states it; sold by quote; rank 4 in PR 374's report |
| [`laser-prc-raycus-c500-used-laserresale.png`](laser-prc-raycus-c500-used-laserresale.png) | The only priced PRC unit in the US: a Raycus RFL-C500 (2018, 'new or like new') on Laser Resale, asking $5,000 (new: $12,000), Pittsburgh PA, QBH connector, water-cooled | Raycus's RFL-C500 has a 25 um core and resellers give M2 below 1.3, so single-mode is in doubt (the listing says TEMoo); no warranty; rank 5 in PR 374's report |

## Quotes

| File | What it shows | Caveat |
|---|---|---|
| [`quote-oshcut-flat-set.png`](quote-oshcut-flat-set.png) | OSH Cut's cart for the flat layers uploaded as DXF (45 files, at the flat request's quantities): Priority Rush $2,062.72 (ships in 2 business days), Expedited $1,920.42, Standard $1,422.58; its design check runs on every file | This browser cart prices cutting only. The same set through OSH Cut's quoting API, with taps, countersinks and bends, was $2,285.82 at Priority Rush (quotes/README.md). The '4 parts aren't ready' are bent layers uploaded flat. Dates are for an order on the evening of Dec 10 |
| [`quote-oshcut-lead-options.png`](quote-oshcut-lead-options.png) | OSH Cut's four lead options on a one-part cart (MK-12, the stage shield): Priority Rush $232.72, Expedited $187.72, Standard $22.72, Standby $8.63 | Priority Rush and Expedited add a fixed fee per cart (about $210 and $165), so one-part carts overstate what a whole order costs at those lead times |
| [`quote-sendcutsend-cnc-MK-03.png`](quote-sendcutsend-cnc-MK-03.png) | SendCutSend's instant CNC price for the Ø40 well block (MK-03), 6061, media blasted: $410.52 for one, arrives as soon as Tue Dec 15 | Priced as a plain shape from the STEP: no tolerances, fits or threads, so a lower bound. JLCCNC quoted the same piece at $52.70. The red line is the site's note about its 3-D preview in that browser |
| [`quote-sendcutsend-sheet-MK-02a.png`](quote-sendcutsend-sheet-MK-02a.png) | SendCutSend's laser-cut price for one flat blank (MK-02a, the window seat's 120 mm ring, in 6061): $33.79 for one, $23.15 each for two, arrives as soon as Tue Dec 15 | One part: SendCutSend's prices for 41 of FT-1's 42 flat layers at their quantities sum to $1,290.31 (quotes/README.md). The red line is the site's note about its 3-D preview in that browser |
| [`quote-jlccnc-batch1.png`](quote-jlccnc-batch1.png) | JLCCNC's quote for 10 machined pieces (batch 1 of 2): Expedited (3-day build) $607.83, Standard (6 days) $398.73, Economic (11 days) $361.91, plus $58.59 UPS, 2-4 business days | Both batches (19 pieces): $1,084.18 / $687.29 / $623.80 plus $94.79 shipping. Made in China; a person reviews each quote in 2-4 h, so prices can change; two pieces were priced in 6061 instead of PEEK and 304 |
| [`quote-craftcloud-printed-MK-20c.png`](quote-craftcloud-printed-MK-20c.png) | A printing service's instant offer for one of the four printed pieces (MK-20c, a camera wedge) in PLA on Craftcloud: $10.31 plus $8.00 shipping, delivery from Dec 14, 356 offers | The printing study prints its four pieces in the lab; this is its cross-check, not an order route it recommends. The photo is the site's stock sample picture |

## Machine renders

| File | What it shows | Caveat |
|---|---|---|
| [`machine-ft1v-cassette-into-cube.png`](machine-ft1v-cassette-into-cube.png) | FT-1 to FT-1V: the deck plate with the bed and recoater on it (the cassette) is carried in through the vacuum cube's door and set in the bottom pocket (green: where it ends up) | Drawn on the Nov 28 model, before the Dec 10-11 reconstruction; FT-1V still carries the Ø40 bed on a 245 mm deck. The cube's face opening was since read from Ideal Vacuum's STEP as 256.54 mm square (cad/README.md), so the deck passes |
| [`machine-pr266-full-machine.png`](machine-pr266-full-machine.png) | The reference: PR 266's full machine, a pump-purged chamber in a guarded frame with its vacuum pump beside it (BOM $70.5k-154.1k; O2 of 1-10 ppm by pump-purge, from the fast-track README) | PR 266's render as committed (light gradient background, not white); not rendered again here |
| [`machine-s1.png`](machine-s1.png) | S1, the optics bench: the used laser (white chassis, left), its fiber over the mast to the scan head on the braced T-slot gantry, the control cabinet (right) and the PC with the scanner card; a guide-laser target on the deck plate | One camera for the six states. Left out: the argon cylinder stand (FT-0 on) and FT-1V's pump, which stand on the floor at the bench's left end; the bench is drawn as its top only |
| [`machine-s2.png`](machine-s2.png) | S2, full power into the dump: the stainless box under the head with its beam tube and cover slide, a water-cooled beam dump inside it, and the interlock station (E-stop, key switch, emission lamp, stack light) | One camera for the six states. Left out: the argon cylinder stand (FT-0 on) and FT-1V's pump, which stand on the floor at the bench's left end; the bench is drawn as its top only |
| [`machine-ft0.png`](machine-ft0.png) | FT-0, the single-track bench: the box gains the argon feed with its gas panel (front left), the exhaust with its HEPA filter and O2 transmitter, a heated plate and a hand spreader; the dump is gone | One camera for the six states. Left out: the argon cylinder stand (FT-0 on) and FT-1V's pump, which stand on the floor at the bench's left end; the bench is drawn as its top only |
| [`machine-ft1-d40.png`](machine-ft1-d40.png) | FT-1 on the Ø40 bed, the recommended machine: FT-0 plus a heated well on a piston stage, a hopper and blade on a recoater stage, a fan on the box and the closed-loop electronics | One camera for the six states. Left out: the argon cylinder stand (FT-0 on) and FT-1V's pump, which stand on the floor at the bench's left end; the bench is drawn as its top only |
| [`machine-ft1t3.png`](machine-ft1t3.png) | FT-1T3: FT-1 with the T3 bed (a 112 x 51 mm plate for three tensile bars) in the same box, frame and bench | One camera for the six states. Left out: the argon cylinder stand (FT-0 on) and FT-1V's pump, which stand on the floor at the bench's left end; the bench is drawn as its top only. At this distance it differs from FT-1 only inside the box: machine-ft1t3-bed.png shows the difference |
| [`machine-ft1v.png`](machine-ft1v.png) | FT-1V: the Ø40 bed in a 12 in. vacuum cube in place of the box; the bellows hose (left) runs down to a rotary-vane pump on the floor | One camera for the six states. Left out: the argon cylinder stand (FT-0 on) and FT-1V's pump, which stand on the floor at the bench's left end; the bench is drawn as its top only |
| [`machine-ft1-d40-bed.png`](machine-ft1-d40-bed.png) | FT-1's bed with the box and frame hidden: the heated well block (orange) holding the Ø40 build plate, the hopper and blade on the recoater stage (black), the argon tubes across the bed and the piston stage under the deck | Same camera as machine-ft1t3-bed.png, so the two can sit side by side. Fittings that sit in the hidden box's walls appear to float |
| [`machine-ft1t3-bed.png`](machine-ft1t3-bed.png) | FT-1T3's bed, same camera: the 136 x 91 mm well block (orange) with the 112 x 51 mm plate for three tensile bars, the larger hopper, and the slot nozzle and exhaust collector that lay a gas sheet across the plate | Same camera as machine-ft1-d40-bed.png. Box, frame, optics and cables hidden |
| [`machine-ft1v-cube.png`](machine-ft1v-cube.png) | FT-1V's chamber: an Ideal Vacuum 12 in. cube with a hinged door on four quick knobs, the laser window on top and KF-25 ports for the pump valve, gauge, argon and exhaust, on the same T-slot base and piston stage | Gantry, cabinet, laser and beam tube hidden. The cube's plates are drawn opaque here (the model draws them 45 % clear to show the bed) |
| [`machine-ft1-d40-section-front.png`](machine-ft1-d40-section-front.png) | Section through FT-1 on the plane through the bed's center along the recoat direction: scan head and f-theta lens on the gantry, beam tube and window into the box, the heated well with the piston rod under it, the recoater beside it and the piston stage under the deck | Cut parts are drawn opaque and capped. Cables, laser, cabinet and PC hidden |
| [`machine-ft1-d40-section-side.png`](machine-ft1-d40-section-side.png) | The same machine cut across the recoat direction and seen from the laser's side: the gas path across the bed lies in this plane | Cut parts are drawn opaque and capped. Cables, laser, cabinet and PC hidden |
| [`machine-ft1t3-section-front.png`](machine-ft1t3-section-front.png) | Section through FT-1T3 along the recoat direction: the long T3 plate and well block under the same head, window and box | Same camera as machine-ft1-d40-section-front.png |
| [`machine-ft1t3-section-side.png`](machine-ft1t3-section-side.png) | Section through FT-1T3 across the recoat direction: slot nozzle, plate and exhaust collector in line | Same camera as machine-ft1-d40-section-side.png |
| [`machine-gantry.png`](machine-gantry.png) | The gantry that carries the scan head: four 80/20 posts on a T-slot base, two cross-beams with the head plate between them, side diagonals and front knee braces | S1's state with the laser, fiber, cabinet, PC and cables hidden. The mode-1 numbers are in struct-joints.json (see the gantry rows below) |

## Analysis pictures

| File | What it shows | Caveat |
|---|---|---|
| [`analysis-t3-gas-sheet-before.png`](analysis-t3-gas-sheet-before.png) | T3 bed, CFD: gas speed 3 mm above the plate with the slot nozzle as first drawn (fine mesh). Only 35 % of the three blanks' area (black outlines) is at 2.5 m/s or more; the orange line is the 2.5 m/s contour, darkest blue is 4 m/s, white 0; the gas flows up the picture, from the nozzle to the collector | Map only: the title, axes and color bar are cropped off, so the slide has to say what the colors and the orange line mean. Enlarged 3 x from 334 x 166, so it is soft |
| [`analysis-t3-gas-sheet-after.png`](analysis-t3-gas-sheet-after.png) | The same map with fix 2 in the nozzle (a strip of three 100-mesh screens and a deflector pin; medium mesh): 91 % of the blanks' area at 2.5 m/s or more | The figure draws fix 2 on the medium mesh (91 %); ft1t3.json gives 82 % on the fine mesh and 89 % on the coarse one, so say 82-91 %. Same crop and scale as the 'before' map |

## Figures that need redrawing

The repository's figures were drawn for a page: 7 to 10 pt text, 12 to 18 px tall in the image, a third of what a slide needs. Each of these has to be drawn again, large, from its data.

| Figure | What it says | Redraw from | Note |
|---|---|---|---|
| `analysis/out/cfd/ft1t3_speed_3mm.png` (1762x539) | T3 gas sheet before and after the nozzle fix: share of the blanks' area at 2.5 m/s or more, 35 % as first drawn, 82-91 % with fix 2 | fast-track/analysis/out/cfd/ft1t3.json: mesh_study.metrics and mesh_study_fix2.metrics ('blanks share >= 2.5 m/s, 3 mm': fine 0.35 -> 0.82, medium 0.46 -> 0.91, coarse 0.47 -> 0.89; 'slot exit CoV (0.25 mm)': fine 0.90 -> 0.08); cases.<name>.speed_along_x_3mm for profiles. Script: analysis/cfd/post_t3.py | Text is 8.5 pt at 150 dpi (18 px). The 2-D maps are not stored (the OpenFOAM cases were under /tmp), so the two map crops above are the only pictures of them |
| `analysis/out/cfd/ft1t3_slot_exit.png` (1001x443) | Speed along the slot's exit: one 14 m/s jet in the middle as first drawn (CoV 90 %), even within 7-13 % with fix 2 | fast-track/analysis/out/cfd/ft1t3.json: cases.<fine \| strip_coarse \| fix2_coarse \| fix2_medium \| fix2_fine>.slot_exit | Legend text 7.5 pt (16 px) |
| `analysis/out/cfd/ft1t3_mesh_study.png` (1124x425) | Mesh study of the as-drawn nozzle (0.21, 0.72 and 1.38 million cells) | fast-track/analysis/out/cfd/ft1t3.json: mesh_study, mesh_study_fix2 | Supporting figure; does not carry a decision by itself |
| `analysis/out/cfd/purge_buoyant.png` (1548x384) | Purge of the box at 20 L/min: with a low diffuser and a high vent the exhaust reads 1000 ppm after 2.8 min and 100 ppm after 4.7 min; the two other layouts do not get there in the run | fast-track/analysis/out/cfd/cfd.json: purge['buoyant-LH' \| 'buoyant-HH' \| 'buoyant-HL'].t_1000ppm_min and .t_100ppm_min. For the box as drawn now, purge['v2-buoyant-LH']: exhaust at 1000 ppm after 3.4 min, 100 ppm after 4.9 min (extrapolated; the run ends at 3.5 min); FT-1V's cube by flow, purge['v2-ft1v-buoyant-LH']: 2.4 and 3.7 min. Script: analysis/cfd/post.py | The file stores the times to each level, not the curves, so a redraw is a bar chart of times |
| `analysis/out/cfd/purge_sections_v2.png` (1824x276) | O2 on a section of FT-1's box 1, 2, 3 and 4 min into the purge: argon fills from the bottom | not stored (fields were under /tmp); use the times in cfd.json's purge['v2-buoyant-LH'] | 1824 wide, so over the 1760 limit, with 9 pt text. Its last panel is labeled 4 min while cfd.json's run for this case ends at 3.5 min: check before quoting it |
| `analysis/out/cfd/pump_purge.png` (1365x520) | FT-1V: the pump takes the 22.2 L cube from 1 atm to 0.1 mbar in 2.6 min; pump-and-backfill cycles reach 100 ppm in a few minutes | fast-track/analysis/out/cfd/o2_budget.json: cube_pump_down_min, cube_pump_purge (21 rows: base_mbar, target_ppm, cycles, pump_min, fill_min), s_eff_L_s, cube_floor. Script: analysis/cfd/o2_budget.py | Text about 10 pt (17 px) |
| `analysis/out/cfd/o2_floor.png` (1365x546) | FT-1's box: what sets the O2 floor against argon flow (argon purity and permeation with a tight seam; a seam gap with the vent open raises it by an order of magnitude) | fast-track/analysis/out/cfd/o2_budget.json: box_floor_table (10 cases), box.gaps, box.permeation_mL_min; the curves are computed in analysis/cfd/o2_budget.py | Log-log axes with small legends (15 px) |
| `analysis/out/fea/thermal-t3-laser.png` (1248x520) | T3: three bars' laser heat sets the layer period. To hold the blanks' mean within +10 K the shortest period is 54 s (absorptivity 0.3), 81 s (0.45) or 107 s (0.6), against 40 s with no dwell | fast-track/analysis/out/fea/thermal_t3.json: derived.by_absorptivity, derived.P_allowed_W, derived.nodwell_build_11mm_h (4.07), laser.t3_pz0. Script: analysis/fea/ft_thermal.py | Text 8-9 pt (15 px); two panels |
| `analysis/out/fea/struct-joints-options.png` (1470x929) | Gantry mode 1 with bolted joints against a 60 Hz minimum: 48.8 Hz with single brackets and fixed feet (the bonded-joint model said 61.9; 34-41 Hz on foot plates). The best braced options reach 69-73 Hz with fixed feet and 55-64 Hz on foot plates | fast-track/analysis/out/fea/struct-joints.json: runs.<variant_...>.freqs_hz[0] and meta. Script: analysis/fea/ft_joints.py | A 12-row dot plot, 929 px tall: pick 4 or 5 rows |
| `analysis/out/fea/struct-joints-mode1.png` (1610x686) | The first three gantry modes against the stiffness of every bolted joint: mode 1 stays under the 60 Hz minimum (43-59 Hz) across the whole range swept | fast-track/analysis/out/fea/struct-joints.json: runs.joints_h12_kr<...>_kt<...>.freqs_hz | Text about 9 pt (17 px) |
| `analysis/out/fea/struct-gantry-mode1.png` (1200x820) | Mode shape of the first two-post gantry (mode 1 = 13 Hz, 2026-11-27) | fast-track/analysis/out/fea/struct.json | Superseded: this is the gantry before the four braced posts. Usable only to say why the frame was braced |
| `process/img/pv-map.png` (1725x1320) | AlSi10Mg process window (power against speed) with the 5 x 5 track matrix and the cube set (255 W, 1.25 m/s, 0.10 mm hatch) | fast-track/process/out/process_window.json (recommended, map_summary, criteria). Script: process/meltpool.py | 1725 x 1320: taller than a slide's picture area, four panels, 15 px text |
| `process/img/window-irradiance.png` (1725x735) | Laser load on the cover slide and its temperature rise with 1 % soot: the focus moves 0.48 mm | fast-track/process/out/optics_v2.json (irradiance, thermal_static, thermal_transient). Script: process/optics.py | Text about 16 px |
| `process/img/ft1t3-field.png` (2003x857) | The T3 plate against the window stack's openings: the worst margin for the three blanks is +2.2 mm a side | fast-track/process/out/ft1t3-optics.json (apertures, field, plate_clear_region). Script: process/optics_t3.py | 2003 x 857: over the limit both ways; 16 px text |
| `process/img/build-time.png` (1725x630) | Build time of the first coupon layout by recoater stage and spreading speed: 0.5 to 1.1 h for a 10 mm build | fast-track/process/out/build_times.csv, build_times_v2.csv, build_time_v2.json. Script: process/scan_program.py | Text about 18 px: the largest of these, still under half the size asked for |
| `flat/img/schedule-3wk.png` (1625x1523) | FT-1 with flat parts from a vendor, two people: first coupons 14 working days after the orders go out (Jan 6 for orders on Dec 14), 33 in the late case (Feb 3); three calendar weeks end on Jan 1 | fast-track/flat/out/schedule_flat.json: tasks (start, finish, finish_late, critical, group), first_coupons_workdays, first_coupons_dates, three_calendar_weeks_end, holidays. Script: flat/schedule_flat.py | 1625 x 1523 with 28 rows: far too tall; pick the critical path's six rows |
| `orders/out/gantt.png` (1485x1584) | Orders and arrivals for an order day of Mon Dec 14: stage finishes S1 Dec 28, S2 Jan 7, FT-0 Jan 12, FT-1 Jan 15, FT-1T3 Jan 20, FT-1V Feb 5 (late cases Jan 14, Jan 28, Feb 15, Mar 2, Mar 15, Apr 5) | fast-track/orders/out/stages.csv (6 stages: start, finish, finish_late, milestone), boxes.csv (44 vendor boxes), orders.csv; gantt.svg is the same chart as vectors. Script: orders/mock_orders.py | 1485 x 1584 with 50 rows of 12 px text |
| `img/gantt.png` (1505x4739) | Every alternative's tasks, low and high | fast-track/out/schedule.csv (96 task rows). Script: fast_track.py | 1505 x 4739 |
| `../analysis/doser-line/out/dem_cv_lambda.png` (1540x560) | DEM of the doser line's pulsing and how the cord levels it | analysis/doser-line/out/budget.json, closed_loop.json, plate_map_*.json | About the doser line, FT-1's planned upgrade (issue 354), not the FT-1 in the comparison: not prepared |

## Dropped, and why

| Image | Why |
|---|---|
| The right column of eBay listing 387576560381 (`sourcing/img/2026-12-11-laser-3-ebay-387576560381.png`) | It has the seller's username and logo, a message button and a title with part of a street address. Only the unit's photo is kept; the price and terms are in the caption. |
| `quotes/screenshots/sendcutsend_cart_FT-1.png` and `sendcutsend_cart_FT-1T3.png` | Guest carts with an address-and-billing form, and subtotals that `quotes/README.md` says are superseded. Two single-part price pages stand in for SendCutSend. |
| `quotes/screenshots/browser/jlccnc_batch2_default.png` | A chat widget in the corner shows a person's photo. Batch 1 is used, and the caption gives both batches' totals. |
| `quotes/screenshots/xometry_email_gate_after_upload.png`, `browser/xometry_email_gate.png`, `xometry_www_vercel_checkpoint.png`, `printed/quotes/screenshots/xometry-gate-1.png`, `protolabs-gate-1.png` | Sign-in and e-mail gates with no price on them. |
| The page header and the browser's warning bar on the OSH Cut and JLCCNC pages, and OSH Cut's sign-in button | Cropped off. |
| `img/cad-*.png` | Drawn before the reconstruction of Dec 10 and 11 merged, with a header band of small text. Replaced by the stills here. |
| `analysis/out/fea/struct-gantry-mode1.png` | The first two-post gantry (13 Hz), since replaced by the braced four-post frame. |
| `analysis/out/cfd/purge_sections_v2.png` | 1824 wide with 9 pt text, and its last panel is labeled 4 min while the stored run ends at 3.5 min. |
| The doser-line DEM figures (`desktop-lpbf/analysis/doser-line/out/`) | They are about the doser line, FT-1's planned upgrade, not the FT-1 being compared. |

## Missing

- **Xometry prices as a screenshot.** PR 371 brought numbers, not pictures: `fab/out/xometry-quotes.csv` (80 lines),
  `fab/out/xometry/totals.json` and `fab/out/xometry/tables.md`. A chart has to be drawn from those. No picture
  taken from Xometry may show a quote number.
- **A listing picture of L1b** (the 200 W backup). No run saved one, so `laser-L1b-ipg-ylr200-cad.png` is the
  model's reconstruction of it from the listing's photos.
- **A listing picture of the 120 V pick** (IPG YLR-300-AC, sold by quote). The data sheet's supply table stands in.
- **OSH Cut's whole-set cart with taps, countersinks and bends** ($2,285.82 at Priority Rush). It was read through
  the quoting API, so there is no page to show. The browser cart here prices cutting only.
- **The cassette going into the cube, from the merged model.** It needs the part's path through the door, which the
  cached meshes do not carry, so the render of Nov 28 is used.
- **PR 266's full machine** was not rendered again: `desktop-lpbf/cad/img/overview.png` is cropped as it is.
- **CB 154.** `day0/cb154-facility.md` has no image, and there is none elsewhere in the repository.

## How these were made

```
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/venv/bin/python render_stills.py   # machine-*.png, about 35 s
/tmp/venv/bin/python prepare.py                                                # crops, manifest.csv, contact.jpg, this file
```

- [`render_stills.py`](render_stills.py) draws the stills from the meshes the progression video caches
  (`/tmp/ft-video3/cache/v2-<state>-f18b24e82131.pkl`, written by `video/v3/story3.py`). Each camera is fitted to
  what the view draws. The six whole-machine pictures share one camera, and so do the two bed pictures and each
  pair of sections.
- [`prepare.py`](prepare.py) holds every crop box, scale, caption and caveat, and writes the manifest from them.
- **Depth peeling drew no translucent parts on this runner** (VTK 9.6 on Mesa under Xvfb): VTK reported it as used
  and left the box and the cube's plates out. The stills use plain alpha blending instead. Other renders made in
  the same environment with `enable_depth_peeling` are worth a look for missing translucent parts.
- **Text sizes.** The video's own text is never under 34 px (`theme.py`). The screenshots here have 20 to 35 px text after
  enlarging, which reads as a picture of a page, not as slide text: put the number that matters in the slide's own
  text. The two T3 maps are enlarged 3 x and are soft.
