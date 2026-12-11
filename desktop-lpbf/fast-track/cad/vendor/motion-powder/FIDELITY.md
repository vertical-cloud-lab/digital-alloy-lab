# Motion and powder handling: how faithful each part is (#349)

FT-1 high-fidelity reconstruction 2 of 6: the stages, the build piston and bed, and the recoater. Each part the
fast-track model draws for this subsystem, how it is now built, from what, and how close that is.

**Grades** (issue #349): **A** the vendor's own CAD; **B** a dimensioned drawing or datasheet; **C** scaled photos;
**D** an envelope. Made parts have their own grade, **M**: drawn from `fab/parts.py`, the model the part is made
from (flat patterns, hole tables, CAM), so the model and the part are the same file. **M\*** is a made part the model
draws that `fab/parts.py` does not have yet.

All vendor files were read on **2026-12-10**. None is committed: Zaber publishes its STEP files with no license that
allows redistributing them (no terms of use for its CAD downloads could be found on zaber.com), and the datasheets are
their makers' copyright. `fetch_vendor_cad.py` downloads them to `/tmp/ft-vcad/motion-powder` and checks each sha256;
what is committed is our derived data (`derived/*.json`) and our models (`mp_zaber.py`, `mp_parts.py`, `mp_sheet.py`).

**How the vendor CAD becomes our model.** `mp_derive.py derive` reads each STEP solid by solid and keeps, per solid,
its three axis silhouettes (tessellated at 0.01 mm, simplified to 0.02 mm) and a table of its round holes on
axis-parallel cylinders. A solid whose three-view hull scores below IoU 0.95 also keeps its outline slab by slab
along one axis (cut at the levels of its planar faces, at most 48 slabs, the axis that scores best), so pockets and
steps a hull fills are kept. A solid of 20 to 5,000 mm³ (the M8 receptacles, the knob, the terminal block, the platform's
inserts) is also cut at both ends of each round face along that axis, which keeps the knob's chamfer and a receptacle's
bore. Its slabs are chosen on 10,000 sampled points, because OCC's booleans between such a solid and its rebuild
sometimes come back short. `mp_zaber.py` rebuilds each solid as the intersection of its three extruded silhouettes
(and its slab stack) less its holes, and sorts the solids into the stage's fixed body, its moving part (carriage,
platform) and its hardware (knob, M8 receptacles, terminal block, LED). `mp_derive.py score` compares the rebuild
with the STEP, solid by solid: IoU by volume and the distance from points on the vendor's surface to ours. IoU comes
from the fuzzy boolean, or the exact one where the fuzzy one returns nothing (some of Zaber's solids). It comes from
40,000 sampled points instead where both booleans come back null, as on the layered X-VSR20A body, and on a small solid whose boolean
disagrees with the points by more than 0.02.

| Stage | Solids | IoU by volume | Our volume / vendor's | Worst p95 / max surface deviation (mm) |
|---|---:|---:|---:|---|
| X-LSM150B-E03 (`X-LSM150x-E03.step`) | 36 | 0.9842 | 1.016 | 3.0 / 5.9 |
| X-LSM100B-E03 (`X-LSM100x-E03.step`) | 36 | 0.9835 | 1.016 | 3.0 / 5.9 |
| X-VSR20A-E01 (`X-VSR20A-E01.step`) | 19 | 0.9664 | 1.034 | 2.5 / 2.9 |
| X-DC02 M8 cable's plugs (`X-DC02.step`) | 3 | 0.9929 | 0.995 | 0.02 / 0.25 |

With the three-view hull alone the X-LSM stages scored 0.972 and 0.971 and the X-VSR20A 0.882 (volume 1.133, worst
3.6 / 9.5 mm): the hull filled the X-VSR20A's body's side pockets and squared off its power terminal block. Kept slab
by slab across the stage, the body goes from 0.867 to 0.961 and the terminal block from 0.540 to 0.989. On the X-LSM
stages slabs lift the motor (0.933 to 1.000), the lead screw (0.862 to 0.995) and the same terminal block.

The small parts came last (the stages then scored 0.980, 0.979 and 0.964). A hull filled the male M8 receptacle's 6 mm
bore around its four pins (0.62), the female's slot between its barrel and its socket insert (0.79), and it squared the
knob's Ø12.5 shaft out to its Ø15 collar (0.86). The X-VSR20A platform's ten small inserts and each X-LSM carriage's
four scored 0.80 to 0.86. Cut at the ends of their round faces and chosen on sampled points, every one of them now scores 0.99, and so do
the X-DC02's two plugs (0.94 and 0.92 before). The platform's body scores 0.997, and every hole the checks use is read
from the STEP itself (`mp_checks.py`). Scores: `out/fidelity-scores.json`.

## Stages, connectors and cables

| Part (model name) | States | Grade | Source (read 2026-12-10) | Built as | Notes |
|---|---|---|---|---|---|
| Zaber X-LSM150B-E03 recoater stage, X-LSM carriage, knob / M8 receptacles / terminal block / LED | FT-1 (T3, Ø40, Ø25 beds) | **A** | [X-LSM150x-E03.step](https://www.zaber.com/fs/series/X-LSM-E/7/docs/X-LSM150x-E03.step) (sha256 `f4fa01aa…`); which receptacle is which from [X-LSM-E.pdf](https://www.zaber.com/fs/series/X-LSM-E/7/docs/X-LSM-E.pdf) | derived/x_lsm150.json, three groups | The envelope had no connectors. Carriage top plate 3.7 mm on a solid block: the bracket screws are M3 x 6 |
| Zaber X-LSM100B-E03, carriage, hardware | FT-1V | **A** | [X-LSM100x-E03.step](https://www.zaber.com/fs/series/X-LSM-E/7/docs/X-LSM100x-E03.step) (`9d2d271f…`) | derived/x_lsm100.json | |
| Zaber X-VSR20A-E01 piston stage, platform, hardware | FT-1, FT-1V | **A** | [X-VSR20A-E01.step](https://www.zaber.com/fs/series/X-VSR-E/7/docs/X-VSR20A-E01.step) (`122be5dd…`) | derived/x_vsr20a.json | Base has M6 holes at 3 corners of its 50 mm square only (STEP): the riser's 4th tap gets no screw |
| Recoater M8 cordset plug, right-angle female (Murrelektronik 7000-08101) | FT-1, FT-1V | **B** | [product PDF via Rapid 05-5207](https://static.rapidonline.com/pdf/05-5207o_v1.pdf) (`d4bb759a…`) | `mp_zaber.m8_angled`: nut Ø10 x 7, head to 20 along the axis, strain relief to 25 | A straight plug ends 0.4 mm past the box's back wall; this one turns up. 60 V DC (IEC). P+F right-angle M8s rejected at 30 V ([035491](https://files.pepperl-fuchs.com/webcat/navi/productInfo/pds/035491_eng.pdf), [201892](https://files.pepperl-fuchs.com/webcat/navi/productInfo/pds/201892_eng.pdf)) |
| Recoater M8 data and power cable, Ø4.5 PUR (inside); Recoater M8 cordset outside the box | FT-1, FT-1V (inside); FT-1 (outside) | **B** | same PDF (jacket Ø4.5) | swept along tangent arcs (`mp_zaber.cable`) | Least bend 25.0 (5 x OD = 22.5) inside and outside |
| X-VSR20A chain plug: field-wireable M8 male (Murrelektronik 7000-08611) | FT-1, FT-1V | **B** | [product PDF via Rapid 05-5228](https://static.rapidonline.com/pdf/05-5228o_v1.pdf) (`6b5bae9e…`): 45 long, 13.5 x 13.5, SW12.5, cable Ø2.5-5, 60 V DC | `mp_zaber.m8_field_male` | The datasheet gives the outline only; the nut is Ø10.5 (the X-DC02 male's) x 10 (est.) |
| X-VSR20A M8 cable: X-USBDC to the PC | FT-1, FT-1V | **A** (plug) | [X-DC02.step](https://www.zaber.com/fs/accessories/X-DC02/docs/X-DC02.step) (`c6d50210…`): female plug 36.1 long, Ø10.5, cable Ø4.44; [X-USBDC.step](https://www.zaber.com/fs/accessories/X-USBDC/docs/X-USBDC.step) (`ddadab9d…`) fetched | the X-DC02's female plug (derived/x_dc02.json) | Checked against X-USBDC.step's own solids: its M8 female is the same Ø10.5 x 36.1 (volume 2779 against the X-DC02's 2838 mm³) and its cable the same Ø4.44; its USB interface block, 25 x 16 x 60, sits 1.7 m down the cable at the PC end, outside the box. Cable to the bench, least bend 25 |
| X-VSR20A power plug and 48 V cable (PS14S-48V37) | FT-1, FT-1V | **B** (plug), cable Ø5 estimated | Zaber's [X-LSM-E.pdf](https://www.zaber.com/fs/series/X-LSM-E/7/docs/X-LSM-E.pdf) and [PS14S-48V37 page](https://www.zaber.com/products/accessories/PS14S-48V37): "2-pin terminal block, 5 mm pitch", no maker named. Outline: Phoenix Contact MSTB 2,5/ 2-ST-5,08 ([1757019 product PDF via Rapid 52-3934](https://static.rapidonline.com/pdf/52-3934_v1.pdf), `482f8665…`, Phoenix's catalog data of 2018-11-22): l 18.3, w 10.16, h 15, M3 screws | `mp_zaber.MSTB_PLUG`: 18.3 along the wires x 10.16 x 15 in the terminal block; Ø5 cable to the bench | Was an estimated 15 x 10.2 x 12. The 5.0 mm version (MSTB 2,5/ 2-ST, 1754449) is 18.2 x 10 x 15, so either pitch draws the same. Phoenix's own pages return 403 to the runner and the lab Pi |

## Recoater

| Part (model name) | States | Grade | Source | Built as | Notes |
|---|---|---|---|---|---|
| Hopper, 30 x 57: bent 0.79 mm 304, walls A and B (MK-28a/b) | FT-1 (T3) | **M** | `fab/parts.py` `mk28()` flat patterns, `fab/out/dxf/MK-28a.dxf`, `MK-28b.dxf` | `mp_sheet.fold("t3")`: the flats folded at r = t, K 0.44: A (wall, V lip, both end walls with the V's trapezoids), B (wall, lip, rivet flanges) | **Fixed in fab (#349):** as drawn they folded 58.58 inside (not 57), B's flanges landed on A's end walls, rivet holes 1.58 apart, arm holes 0.79 off |
| Hopper, 20 x 46 (MK-08a/b) | FT-1 Ø40 / Ø25, FT-1V | **M** | `mk08_hopper()`, `MK-08a.dxf`, `MK-08b.dxf` | `mp_sheet.fold("d40")` | As above (47.58 inside, 191 mm³ flange overlap); upper rivets 2 mm lower (their heads stood 0.4 into the arm); clamp M2 at y ±12 (their heads sat under the Ø25 insert) |
| Hopper rivets, 4 x 3/32 in. blind | FT-1, FT-1V | **B** | 18-8 / 304 dome-head 3/32 in. blind rivet tables (IFI-114 class: head Ø0.188 x 0.032 in., hole 0.097-0.100 in.), from [McMaster](https://www.mcmaster.com/products/rivets/18-8-stainless-steel-domed-head-blind-rivets) and [Albany County Fasteners](https://www.albanycountyfasteners.com/item/Pop-Rivets-3-32-Domed-304-Stainless-Steel) listings as found by search | `mp_sheet.RIVET`: head Ø4.8 x 0.8, shank Ø2.4, set tail Ø3.2 x 2.2 (est.) | Fab's Ø2.5 holes are in the rivet's 0.097-0.100 in. range |
| Cord clamp (MK-28c / MK-08c) | all with a recoater | **M** | `mk28()`, `mk08_clamp()` | fab's solid | **Fixed in fab:** MK-08c's M2 were 3 mm under wall A's holes (now z 9, clamp to z 13) |
| Cord-clamp screws, 2 x M2 x 3 button head | FT-1, FT-1V | **B** | ISO 7380 (dk 3.5, k 1.3) | `mp_parts.screw` | Fab had M2 x 5 / x 4: both ran past the 3.0 / 2.5 mm threads |
| Silicone-cord blade, 3 mm | FT-1, FT-1V | **B** | a round cord is a cylinder; Ø3.0 is the design size (`ft_model.P["cord_d"]`), the cord not yet chosen | ft_model's Ø3 cylinder, kept | Sits half in the clamp's 3.2 x 1.6 slot (fab) |
| Hopper arm (MK-28d / MK-08d / MK-08f) | FT-1 / FT-1 Ø40 / FT-1V | **M** | `mk28()`, `mk08_arm()` | fab's solid | **Fixed in fab:** the arms started at the end wall's inside face (0.79 into it) |
| Arm screws: 2 x M3 x 6 button (hopper), M3 x 10 SHCS (bracket) | FT-1, FT-1V | **B** | ISO 7380, ISO 4762 | `mp_parts.screw` | Were x 8 and x 12: both ran past their 6 mm threads (`out/mp_checks.md`) |
| Carriage bracket (MK-28e / MK-08e) | FT-1, FT-1V | **M** | `mk28()`, `mk08_bracket()` | fab's solid | |
| Bracket screws to the carriage, 4 x M3 x 6 | FT-1, FT-1V | **B** | ISO 4762; the carriage's 3.7 mm top plate from the X-LSM-E drawing and STEP | `mp_parts.screw` | x 10 would bottom on the carriage block 3.7 short |
| Stage shield (MK-12 / MK-12b) | FT-1 / FT-1V | **M** | `mk12()`, `MK-12.dxf`, `MK-12b.dxf` | fab's solid | **Fixed in fab:** swept with the real bracket, its R6.5 foot fillet rises through the shield (0.14 clear) and its corners reached the slot's R6 ends (0.6 mm³): slot 14 wide, square ends |
| Vibration motor, QFF-130DHVZ-12290 (12 V, 11000 rpm) | FT-1, FT-1V | **B** | LJ Device spec and outline drawing QX-CM130380, rev A 2018-07-24, [via TI E2E](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/38/QFF_2D00_130DHVZ_2D00_12290.doc.pdf) (`5486d4b9…`) | `mp_parts.qff_motor`: Ø20.4 can with 15.4 flats, 25 long, bosses, Ø2 shaft, R9 x 7.2 half-disc weight, tabs | Was a Ø10 x 22 cylinder. Rated -20 to 60 °C: keep it out of the hot box air or check it |
| Vibration motor weight, swept disc Ø18 x 7.2 | FT-1, FT-1V | **B** | same drawing | the weight's full turn (opacity 0.25) | Clears the arm by 2.7 on the saddle; it would cut 1.3 mm into the arm without it |
| Vibration motor saddle, 4 mm, and 2 x 304 cable ties | FT-1, FT-1V | **M\*** (saddle), **B** (ties) | ties: Panduit MLT2S-CP, 304, 201 x 4.6 mm ([listings](https://uk.rs-online.com/web/p/cable-ties/0301888)); band thickness 0.3 and the lock head estimated | 16 x 25 x 4 block; two 4.6 mm bands round motor, saddle and arm | **Resume:** add the saddle to `fab/parts.py` (MK-28 / MK-08) |
| Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm², rolling loop | FT-1, FT-1V | **B** | Kabeltronik's PURtronic Highflex data sheet ([via Conrad 486521](https://asset.conrad.com/media10/add/160267/c1/-/gl/000486521DS01/adatlap-486521-purtronic-highflex-5x014qmm-unshielded-212051400-kabeltronik.pdf), `4be2c134…`): 212021400, 2 x 0.14 mm², Ø3.0, PUR over TPE-E cores, bend radius 6 x OD fixed and 10 x OD moving, -20 to +80 °C moving, 128 Ω/km | swept Ø3.0; rolling loop R 30 (10 x OD) on the shield, U moving at half the carriage's speed; fixed bends R 18 (6 x OD) | Was a Ø3.0 tube for a cable not chosen, with 5 x OD fixed bends. Alpha Wire 80008 (Ø4.01) was rejected: its R 40 loop doesn't fit under the Ø40 hopper (R 33.9). 0.14 mm² is ample: the motor's 450 mA drops about 0.07 V over the 0.6 m run |
| Hopper outlet insert, 30 mm (MK-29d) | FT-1 Ø25 | **M** | `mk29()` MK-29d: 18.02 x 7.21 x 7 | ft_model's two blocks (the same size as fab's) | |
| FT-0 spreader bar, 48 mm (M4) | FT-0 | **M\*** | parts.csv M4: ground flat stock, not in `fab/parts.py` | ft_model's bar | |

## Piston and bed

| Part (model name) | States | Grade | Source | Notes |
|---|---|---|---|---|
| Well block 136 x 91 x 40 (MK-24); heater plate 112 x 51 x 24 (MK-25); substrate (MK-26); overflow cup, T3 (MK-30) | FT-1 (T3) | **M** | `fab/parts.py` `mk24`, `mk25`, `mk26`, `mk30` | **Fixed in fab (#349):** at the end of a 15 mm build the plate's +x end ran 0.7 mm into MK-30's inner wall (125 mm³; `out/checks.md` before #349 counted it as 1 clash at pz -15). MK-25 has a 1.5 x 5 relief along that end's underside: 0.8 clear over the whole stroke (`out/mp_checks.md`) |
| Well block Ø40 (MK-03); heater plate Ø39.8 (MK-04); substrate disc Ø39.8 (MK-05); overflow cup (MK-16) | FT-0, FT-1 Ø40 / Ø25, FT-1V | **M** | `mk03`, `mk04`, `mk05`, `mk16` | |
| Ø25 sleeve (MK-29a), disc Ø24.8 (MK-29b), heater plate Ø24.8 (MK-29c) | FT-1 Ø25 | **M** | `mk29` | |
| Macor standoffs under the well block (4) | FT-0, FT-1, FT-1V | **M** | `mk24` / `mk03` standoffs: 5/16 in. glass-mica ceramic rod (McMaster 8489K75, parts.csv H4b), 12.7 long | The model drew Ø6.35; the rod is Ø7.94 |
| Well-block and plate heaters: KT-CP0013 cartridges Ø6 x 20, 24 V 50 W | all with a bed | **B** | [LulzBot listing](https://buy.lulzbot.com/products/24v-50w-heater-cartridge-215mm) (parts.csv H1): Ø6 x 20, 215 mm leads, 22-24 AWG pins | |
| KT-CP0013 leads: a Ø3.08 sleeve over the first 41 mm, the Ø1.86 braided lead after it, 215 mm | all with a bed | **B** (length), **C** (diameters, sleeve length) | Length: LulzBot's listing. The rest scaled off the listing's second photo from the body's Ø6 by `fit_leads.py` (photo fetched, not committed): 9.60 ± 0.24 px/mm; sleeve Ø3.08 and Ø3.13 ± 0.17 (the two leads), braid Ø1.86 and Ø1.88 ± 0.10, sleeve 41.1 and 42.1 long | Were Ø1.3 PTFE, estimated. The block heaters' leads now run whole to their splices (`mp_leads.py`, below). The plate heaters' are still drawn as a Ø2.6 pair down the plate's 3.0 x 2.5 lead groove, which the fitted leads don't fit (hand-off). The photo's leads are 158 and 163 mm to the pin: the listing's 215 is used. LulzBot gives no lead size, so the diameters stay C. Measure on arrival: the sleeve's and the braid's diameters and the sleeve's length, with calipers. |
| Well-block heater and TC leads: 8 x M16878/4 type E 18 AWG extensions | FT-1 (all beds), FT-1V | **B** | M16878/4 type E, 18 AWG, PTFE, 200 °C, OD 0.074 in. (Ø1.88) ([IEWC](https://www.iewc.com/product/m16878-slsh-4-bhe-5), [AWC](https://www.awcwire.com/product/e18-19)) | From the splices, laced round the TC, to the back wall's M20 gland (box) or to the cube's 9-pin feedthrough (FT-1V). Least bend R 13.8; rule 6 x OD = 11.3 |
| Well-block heater and TC leads: Panduit BS18-C butt splices under heat-shrink, two stations of four | FT-1 (all beds), FT-1V | **B** (barrel length), barrel Ø and sleeve estimated | BS18-C: non-insulated, 22-18 AWG, 0.62 in. (15.7 mm) long ([Steiner Electric's listing](https://www.steinerelectric.com/Product/Panduit-BS18-C-Pan-Term-BS-Series-Non-Insulated-Loose-Piece-Butt-Splice22-to-18-AWG-Conductor0-62-in-LCopper-71273)) | The leads are 215 mm and the routes 218-535 mm, so every lead is spliced inside the box. Barrel Ø3.6, heat-shrink Ø4.4 x 25 estimated |
| Well-block heater and TC leads: block TC, Omega KMTXL-062U-6 (1/16 in. sheath, 152 mm), its molded transition, spring and TT-K-24 lead | all with a bed | **B**, spring Ø estimated | [Omega KMTXL-062U-6](https://www.dwyeromega.com/en-us/high-temp-low-drift-thermocouple-probes-with-lead-wire/KMTXL-NMTXL/p/KMTXL-062U-6); transition Ø9.7 x 28.7 and the 25.4 mm spring from Omega's [JMTSS drawing](https://assets.dwyeromega.com/pdf/test-and-measurement-equipment/temperature/sensors/thermocouple-probes/JMTSS.pdf); TT-K-24 duplex 1.42 x 2.36 | The sheath runs on out of its hole along the bundle's axis, bent no tighter than R 15.8 (rule 5 x D = 7.9); the rigid transition sits on a straight run (0.01 mm off it) |
| Well-block heater and TC leads: AS21919WCH05 cushioned loop clamp (5/16 in.) on an M4 x 35 hex standoff from the deck | all with a bed | **B**, cushion and tab estimated | AS21919 (MS21919) clamp table: band 3/8 x 0.032 in., hole 0.204 in. ([AS21919WCH10 sheet](https://military-fasteners.com/catalog/pdf/AS21919WCH10) for the series' band) | Where the bundle turns for the back wall (box) or climbs to the feedthrough (FT-1V); the gland holds it at the wall |
| Piston rod (MK-06a/b/c/d) | FT-0, FT-1, FT-1V | **M** | `mk06` | Fab's rod length equals the model's (84.6 mm, T3) |
| Rod gland plate (MK-07) | FT-0, FT-1, FT-1V | **M** | `mk07`: Parker ORD 5700 rod grooves, face groove, c'bores | |
| Gland O-rings: 2 x AS568-112 rod seals, AS568-031 face seal (squeezed) | FT-0, FT-1, FT-1V | **B** | AS568 sizes and Parker ORD 5700 gland data (`fab/parts.py` `AS568`, `GLANDS`) | Rod seals as tori in their grooves; the face seal as the squeezed ring |
| Rod-end block (MK-15c); bracket plate (MK-15a) and riser (MK-15b) | FT-1, FT-1V | **M** | `mk15_clamp`, `mk15_plate`, `mk15_riser` | Their screws meet the X-VSR20A's platform taps and base holes (STEP) |
| Potted lead plug (MK-06) | FT-0, FT-1, FT-1V | **M** | ft_model: epoxy filling the rod's bore | |
| FT-0 rod collar (MK-17) | FT-0 | **B** | Ruland CL-8-A catalog data from a distributor listing ([Zoro G2321821](https://zoro.com/ruland-shaft-collar-clamp-1pc-12-in-alum-cl-8-a/i/G2321821), read through a web search 2026-12-10; Zoro and Ruland return 403 to the runner): bore 1/2 in., OD 1-1/8 in., width 13/32 in., #8-32 screw, clearance Ø1.281 in., 2024 aluminum | `mp_parts.clamp_collar`: ring, 1 mm slit, the #8-32 SHCS across it with its head on the clearance circle (slit and screw place estimated) | **Fixed in fab (#349):** fab bought "Ruland MCL-8-A", which is Ruland's 8 mm metric collar (8 mm bore, Ø18 x 9, M3 x 8: [Zoro G1183761](https://zoro.com/ruland-shaft-collar-clamp-1pc-8mm-2024-aluminum-mcl-8-a/i/G1183761)) and won't go on the 1/2 in. rod. The sizes fab gave were CL-8-A's; the part number is now CL-8-A |

## What is still D, and why

None. The well block's lead bundle was the last D: ft_model's Ø6 tube is now the wires themselves (below). One C is
left in its place: the cartridge leads' diameters, which LulzBot does not give, scaled off its photo. The 48 V plug,
FT-0's rod collar and the vibration motor's cable went from D to B in #349: a distributor's copy of Phoenix's PDF, a
distributor's listing of Ruland's collar, and Kabeltronik's data sheet for a Ø3.0 cable that fits the Ø40 hopper's
loop.

## The well block's leads as wires (`mp_leads.py`, #363 child 8)

Each block cartridge's two leads leave its open end one above the other, run whole to a splice (their crimped pins
cut off), and an M16878/4 18 AWG extension runs on from the splice. The eight wires lie in a ring of radius 2.75 round
the block's thermocouple, which runs on out of its hole along the bundle's axis. Each lead takes the free place in
the ring on its own side, so it joins without crossing the bundle; its lead-in is checked against the TC, the clamp,
the lead-ins before it and the wires already in the ring (a lead whose Ø3.08 sleeve reaches the ring rides out at
3.64 until the sleeve ends). The splices sit in two stations of four, 90 degrees apart round the ring and 27 mm apart
along it, off the bends, the clamp and the TC's rigid transition; where the run is too short for that (FT-1V) the
stations sit side by side and the ring opens to 5.8; on T3 it opens to 7.2 for the station beside the TC's
transition. Where the ring opens, its ramp is as long as the leads' bend rule needs (17.7 mm at 7.2, against 15
before: T3's least extension bend went from 13.6 to 16.3). Every wire is a sweep along its own path, 2 mm points, and its
least bend radius is reported against its rule (`mp_leads.LAST[state/bed]`). `mp_leads_check.py` intersects the
bundle's own solids: no overlap that isn't designed on the Ø40 and Ø25 beds or in FT-1V, and one on T3, 0.8 mm³, where one
cartridge's two sleeves leave it together (they touch in LulzBot's photo too). Re-checked on 2026-12-11 for the
integration's routes, with the same result.

| Bed / state | Route | Trunk (mm) | Splice stations, along the trunk (ring r) | Least bend: leads / extensions / TC sheath (rules 11.2 / 11.3 / 7.9) | Least spare lead |
|---|---|---:|---|---|---:|
| T3 (FT-1) | forward round the block, under the nozzle, back along x -101, to the back wall's M20 gland | 535 | 197.6 (4.3), 488.1 (7.2, beside the TC's transition) | 11.8 / 16.3 / 15.8 | 3.2 |
| Ø40, Ø25 (FT-1) | out along -x, back along x -101, to the gland | 230 | 106.8 (4.3), 175.8 (4.3) | 11.8 / 15.8 / 25.0 | 2.6 |
| FT-1V (cube) | out along -x, along x -84, up 37 mm at y 54-74 so it passes 9.0 mm over the vibration motor's cable, then +x at y 169.5 and into feedthrough 2's plug (x +32); the TC's lead straight on into feedthrough 1's plug (x -88) | 354 | 163.9, side by side (5.8) | 12.6 / 19.6 / 17.5 | 11.2 |
| FT-0 | the TC alone to the gland (no block heaters) | 230 | none | - / - / 25.0 | - |

The vibration motor's cable moves with the hopper. `ft_checks.py`'s recoater sweep sweeps FT-1V's hopper over its
whole 101.6 mm travel (13 positions, exact booleans) against the leads drawn as wires. On child 8's route (everything
to feedthrough 1) it found no clash; the integration run re-sweeps the two-feedthrough route. The closest
the moving cable comes is 2.52 mm to the extensions and 5.39 mm to the block TC, both at the end of travel
(hx -45.8). The old Ø6 tube came within 1.5 mm. In FT-1 the same sweep finds no clash on T3 or Ø40 either. At the
end of travel (hx -70) the carriage bracket comes within 7.57 mm of the extensions on T3, and within 3.45 mm of them
on Ø40. The tube came within 2.05 mm on both.

**What the model shows about the design.** (1) The leads are 215 mm and every route is longer, so the leads are
spliced inside the box; the tightest has 2.6 to 3.2 mm to spare, so the stations can't move further along. (2) Child
8 found FT-1V's eight leads, the TC, the M8 cordset (4 cores) and the vibration motor's cable all on one Accu-Glass
9C-K25: 16 conductors on 9 pins. Fixed in the integration: the heater wires go to the cube's second 9C-K25 (below).
(3) Child 8 found all three cables ending at the feedthrough's face (y 185.8), 40 mm short of its vacuum-side plug in
the KF-25 port's bore (y 225.9). Fixed: every cable runs on into its plug. (4) A plate heater's leads didn't fit the
plate's 3.0 x 2.5 lead groove; the groove is now 7.0 x 3.5 (MK-04, MK-25) and the leads are drawn (below). That shows
the next problem: the cartridges' open ends are 0.5 above the plate's underside, so their leads can't lie in the
groove's depth, and they pass through the rod's wall below its notches.

### FT-1V's two feedthroughs (#363 integration, child 8's hand-offs 1 and 2)

The cube's back plate has two KF-25 ports, at x -88 and +32, z cube_c - 60 (`ft_model`; `gv_model` draws an
Accu-Glass 9C-K25 on each). Each 9C-K25 has 9 pins and a vacuum-side plug (Ø15.2 x 18) in its port's bore, its face at
y 225.9 (`mp_leads.cube_plugs`). The conductors now split:

| Feedthrough | What ends on its vacuum-side plug | Conductors of 9 |
|---|---|---:|
| 1 (x -88) | the block TC's TT-K-24 lead (2), the M8 cordset (4), the vibration motor's cable (2) | 8 |
| 2 (x +32) | the well block's 8 heater extensions (M16878/4) | 8 |

The bundle runs as before to the level run at x -84, now 3.0 above the feedthroughs' center, which takes it 9.0 mm
over the vibration motor's cable where that crosses under it (y 162). 3 mm past the TC's spring it turns +x (R 25),
runs along y 169.5, 20 mm in front of the back plate, and turns +y into feedthrough 2. The TC's lead goes straight on
from the first turn, out between two wires of the ring (the ring is opened to 5.8 through the turn: a 2.56 gap for the
lead's 1.42 side), into feedthrough 1. The M8 cordset and the motor cable keep their routes to the plate's bore and
run on, square to the plug for the last 10 mm. At feedthrough 1's plug face the cordset is at (-3.0, +1.5), the motor
cable at (+0.5, -4.0) and the TC's lead at (+4.0, +3.0) from its center; on feedthrough 2 the ring is at (0, +3.0),
its outer edge at r 6.7 of the plug's 7.6.

Checked with exact booleans (2026-12-11): in FT-1V the bundle, the cordset and the motor cable overlap no other part
but the designed ones (leads in their splices, 158 mm³; leads leaving the cartridges, 0.6 mm³), and they end on the
plugs' faces. `mp_leads_check.py`'s own-solids check finds nothing. Least bends: leads 12.6, extensions 19.6, TC sheath
17.5 (rules 11.2 / 11.3 / 7.9), the cordset 24.9 (22.5), the motor cable 18.0 (18). The heater wires are spliced side
by side at s 163.9. The least spare lead is 11.2 mm.

### The plate cartridges' and plate TC's leads (#363 integration, child 8's hand-off 3; `mp_model._plate_leads`)

Each plate cartridge's two leads (a Ø3.08 sleeve over the first 41 mm, Ø1.86 braid beyond: child 8's photo fit) leave
its open end side by side, 1.75 either side of the groove's center line, 0.21 from the walls of the 7.0 groove. They
turn toward the rod, run along the groove, go in through the rod's notch and down its bore to the potted plug's top.
In the bore the leads lie round a ring in the order they arrive, 0.1 apart. The plate TC's lead is drawn the same way
from its probe's end as a TT-K-24 duplex (2.36 x 1.42). The plate probe is not chosen (H3), and its transition is not
drawn.

| Bed | Leads in the bore | Lead used / spare (mm) | Overlaps with other parts (mm³; all are designed contacts in `JOINTS`) |
|---|---|---|---|
| Ø40 (MK-04; FT-0, FT-1, FT-1V) | 4 sleeves and the TC's lead at r 3.8 | 68.1 / 140.7 (FT-0, FT-1); 81.5 / 127.3 (FT-1V's long rod) | rod 20.4 (heater leads), 2.1 (TC lead); cartridges 4.7; plate 0.2 |
| T3 (MK-25; FT-1) | 8 braids (the sleeves cut back at the rod) and the TC's lead at r 4.2 | 92 to 98 / 111 to 117 | rod 10.1 and 2.5; cartridges 9.4; potted plug 5.1; plate 0.4 |
| Ø25 (MK-29c; FT-1) | straight down, 1.75 either side of the axis; the TC's lead at r 4.2 | 63.6 / 145.2 | none |

What this shows:

- **MK-29c has no groove and needs none.** Its cartridge and TC sit over the socket, on and beside the axis (fab's
  MK-06d has no notches), so both leads go straight down the rod's bore.
- **On MK-04 and MK-25 the leads can't lie in the groove.** The cartridge's open end is 0.5 above the plate's
  underside, and its leads leave it downward. Drawn with the tightest bend the sleeve takes (R 1.6 at its center line,
  a crease; 6 x D is 18.5), they run 1.1 below the underside, their tops 0.44 into the groove.
- **They pass through the rod's wall.** The rod's notches are cut from 1 mm below the plate's underside, and the
  leads' lower 1.6 mm is below that (2 mm where they start to turn down the bore). The rules for "heaters: leads" and
  "Plate thermocouple's lead" with "Piston rod" hide this from `ft_checks.py`. The fix is fab's (MK-06): the notches
  cut 3 mm lower, to 4 mm below the plate's underside.
- **T3's eight sleeves don't go round the Ø10.9 bore.** Even touching, they would need 382 deg of it at r 3.8, so they
  are drawn cut back 0.5 mm outside the rod, and the braids go on in. The sleeves of neighboring cartridges touch
  near the rod (2 x 0.13 mm³).

The box-air TC is not drawn with a lead: its probe passes the back wall in its own bulkhead union (Swagelok
SS-100-61BT, `mon_parts.box_air_parts`), so its lead starts outside the box and never reaches the back wall's gland.
Its run to the TC reader belongs with ft_electrical's harness.
