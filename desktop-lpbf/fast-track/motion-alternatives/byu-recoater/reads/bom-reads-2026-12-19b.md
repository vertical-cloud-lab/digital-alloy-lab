# BYU-built recoater: live BOM reads, part 2, Dec 19, 2026 (UTC)

Reads ran from 00:46Z to 01:09Z Sat Dec 19. Rows, links and read times are in
[`bom-reads-2026-12-19b.csv`](bom-reads-2026-12-19b.csv). "Rig" means a page read in headed Chrome through the lab's
Pi tunnel (it exits on BYU's network). "WebFetch" means a plain page read. A "snippet" is a search-result price, not
a page read. Prices are before Provo's 7.45 % tax and before shipping unless a row says otherwise. McMaster's
"Delivers Monday" means Mon Dec 21, as shown on Friday evening MT.

## Totals (cheapest in-stock US source per line)

- **Lines priced from a page: $889.03 before tax ($955.26 with tax).** That's the 416 sheet, 303 round, 304 bar,
  6061, shaft, GT2 belt, magnets, dowels, 430 sheet, FKM sheet, PTFE film, argon line, Belleville washers,
  thermocouple and glass beads.
- **Add $82.48 for two lines priced only from snippets:** the FKM lip seals ($18.40) and the stainless braids
  ($64.08). That makes $971.51 ($1,043.89 with tax).
- **Not in the total:** the two 30-tooth GT2 pulleys (no in-stock US source lands in time) and the PTFE cordsets
  (euro price only).
- Shipping is extra on McMaster, Speedy Metals, K&J and DwyerOmega.

## 1. 416 plate stock (`stock-416`)

- **McMaster 1323T202: 416 sheet, 3/8 x 6 x 12 in., hot rolled, $192.06**, Delivers Monday (rig, 00:55Z).
  - McMaster has no 416 rectangular bar this size. Its 416 bar is square only.
  - 3/8 in. is 9.53 mm, under the 10 mm drawing. The 1/2 in. sheet (6 x 12 in.) is 1323T21, $214.53.
- **410, ground: McMaster 9524K959**, 3/8 in. (±0.001 in.) x 2-1/2 in., 1 ft $217.12. It's already ground to
  thickness. Delivery shows only after a length is chosen.
- A search found no 3/8 x 2-1/2 in. 416 flat at Online Metals, Metals Depot or Speedy Metals. Their pages weren't
  opened. A snippet shows a 416 flat of that size from Penn Stainless (via maden.co) at $129 for "12 ft"; the
  length looks wrong, and the page wasn't opened. 430 bar wasn't checked.

## 2. 3 in. round (`stock-304-round`)

- **Speedy Metals, 303, 3 in. round, by the inch: $18.46/in., so $55.38 for 3 in.** (WebFetch, 01:06Z).
  - Cut tolerance +1/8 in., -0. Stock isn't stated.
  - 12 in. is $214.81. 3 in. 416 is $18.77/in.
- Speedy showed no 3 in. 304 (a snippet shows 3-1/4 in. 304, 18 in. for $282.32). McMaster's 3 in. rod wasn't read.

## 3. 304 bar (`stock-304-flat`)

- **McMaster 8992K519: 304, 3/8 x 1/2 in., hot rolled, 1 ft $13.22** (1/2 ft $7.93) (rig, 01:06Z). It covers
  8 x 10 mm.
- McMaster has no 5/16 x 3/8 in. 304. The 3/8 x 3/8 in. cold-worked bar (89415K13) is 1 ft $13.36, but 3/8 in. is
  under 10 mm.
- Delivery shows only after a length is chosen (not read).

## 4. 6061 (`stock-6061`)

- **Speedy Metals 6061-T6511 flat (extruded), three pieces, $172.71** (WebFetch, 01:07Z):
  - 1/4 x 4 x 18 in., $25.71: the base plate and the 1/4 x 2.5 x 4.5 in. piece;
  - 3/8 x 4 x 12 in., $29.34: both end plates and the 5/16 in. 2 x 4 in. plate (faced down from 3/8);
  - 2 x 3 x 12 in., $117.66: the three blocks.
- Speedy also sells by the inch ($1.11, $1.63 and $6.54 per inch). A 9 in. cut of the 2 x 3 in. bar would be
  about $58.86 before any cut charge. Stock isn't stated.
- It's T6511 extrusion, not T651 plate. The earlier read (6061-T651 plate, 1/2 in., 12 x 12 in., Online Metals,
  $146.95) doesn't cover the 2 in. blocks.

## 5. 10 mm shaft (`shaft-10h6`)

- **McMaster 6459K119: 420 stainless, 10 mm h6 (0/-0.009 mm), 100 mm, Rockwell C52, $11.37**, Delivers Monday
  (rig, 00:55Z).
  - 200 mm is 6459K12, $19.58.
- Cheaper but plain carbon steel, which rusts: 6112K101 (1055, 200 mm, h6, C59), $8.52, Delivers Monday.
  5033N141 is 100 mm g6, $14.66.
- None of McMaster's metric shafts is listed as chrome plated. Misumi, VXB, ZYLtech and StepperOnline weren't read.

## 6. FKM lip seal (`seal-10x22x7`)

- **Metric Seals Inc. 020262 (S 10 X 22 X 7 V): FKM, single lip, $9.20 each, "Quantity Available: 99"**
  (snippet). The page wasn't read: WebFetch got 404 and the rig got "Access Denied".
- Motion lists SKF's 10X22X7 HMSA10 V (double lip) at "Your Price $28.07" (snippet, stock not shown).
- McMaster sells no 10 mm lip seal. Its nearest is 12 x 22 x 7 mm Buna-N (1199N11, $3.94).

## 7. GT2 drive (`gt2`)

- **Belt: McMaster 7947K725, Gates GT 172-2P-06, 172 mm (86 teeth), 6 mm wide, $7.00**, Delivers Monday (rig,
  01:09Z).
  - No 176 mm. The 180 mm belt (90 teeth) is 7947K726, $7.20.
  - goBILDA's 184 mm is out of stock. Motion lists a 176-2P-06 as quote only (snippet).
- **Pulleys: no in-stock US source lands in time.**
  - 30T, 10 mm bore: VXB $19.99 (also shown as $31.00), with "5-10 business days to process" (WebFetch).
    York Industries' 30T (6 mm bore) is $20.69, 0 in stock, 7 weeks. An eBay listing at $5.95 (snippet) couldn't
    be read: eBay returned an error page.
  - 30T, 5 mm bore: DigiKey (Olimex GT2-5T30-6MM) $2.52, 0 in stock, due Jan 22.
  - McMaster's 6 mm GT2 pulleys skip 30T (28T and 32T, 1/4 in. bore). StepperOnline's search shows no GT2
    pulleys. OpenBuilds Part Store now redirects to openbuilds.com.

## 8. Pot magnets (`pot-magnet`)

- **K&J MM-C-16: 16 x 5 mm, N38, M4 male stud, $2.99 each**, In Stock, ships Mon Dec 21 (rig, 00:59Z).
  - Pull force 12.1 lb (5.49 kg). Max operating temperature 176 °F (80 °C). Ni-Cu-Ni.
- McMaster has no 16 mm. Its 1079N511 is 10 mm (5 lbf, 175 °F), $8.35, Delivers Tuesday.

## 9. Dowel pins (`dowel-4x10`)

- **McMaster 98380A134: 416 stainless, 4 x 10 mm, Rockwell C36, pack of 5, $11.34.** Two packs for 6 pins,
  $22.68. Delivers Monday.
- Hardened alloy steel (52100, DIN 6325 m6): 91595A152, 50 for $13.23. No 440C at 4 x 10 mm.

## 10. 430 sheet (`sheet-430`)

- **McMaster 1294T24: 0.035 in. (0.89 mm), 6 x 12 in., $25.76**, Delivers Monday.
- **McMaster 11409N16: 0.075 in. (1.9 mm), 12 x 12 in., $81.86**, Delivers Monday. It's the smallest 0.075 in.
  piece.
  - Thinner and cheaper: 0.06 in. (1.5 mm), 6 x 12 in., 1294T26, $38.67.
- McMaster has no 0.030-0.032 in. 430 sheet. Online Metals wasn't read.

## 11. FKM sheet (`sheet-fkm`)

- **McMaster 86075K22: Viton, 1/16 x 6 x 6 in., 75A, -20 to 400 °F, $23.41**, Delivers Monday.

## 12. PTFE film (`film-ptfe`)

- **McMaster 8569K18: 0.010 in. (±0.0005 in.), 6 in. wide, $7.08 per ft**, so a 6 x 12 in. piece is $7.08.
  Delivery wasn't read.

## 13. Argon sweep line (`purge-branch`): $204.36

- (a) Bulkhead union: **McMaster 5182K723**, 316, 1/8 in. tube, 3/8 in. hole, $60.52, Delivers Monday.
- (b) Tube: **McMaster 89785K813**, 316 seamless, 1/8 x 0.035 in., 3 ft $29.28. There's no 2 ft length; 1 ft is
  $12.00.
- (c) Tee: **McMaster 5182K736**, 316, $48.93, Delivers Monday.
- (d) Valve: **McMaster 4995K11**, brass needle valve, 1/8 NPTF female, Cv 0.2, argon listed, $33.51. It needs two
  5182K804 adapters (1/8 in. tube x 1/8 NPT male, 316) at $16.06. All Deliver Monday.
  - The only valve with 1/8 in. tube ends is 45585K85 (316, Cv 0.09, $102.24), and it's "Delivers in 8 weeks".
  - Cv 0.2 is coarse for 1-2 L/min.
- These are Yor-Lok two-ferrule fittings. McMaster lists them as compatible with Swagelok, Parker A-Lok and Let-Lok.
  Ham-Let, SSP and Parker distributors weren't read.

## 14. Belleville washers (`belleville-m4`)

- **McMaster 91477A141: DIN 6796 conical spring washer, 18-8, M4, 25 for $2.12**, Delivers Monday.
  - Springier 17-7 PH: 91235A315, 10 for $11.49. 316 DIN 6796: 93237A103, 10 for $8.64.

## 15. Stainless braid (`braid-ss`)

- **nVent ERIFLEX 316L flat braid, 16 mm², 250 mm: $32.04 at Platt** (snippet). Platt and Rexel showed a
  "Maintenance" page through the rig, so neither was read.
  - Snippets say the ends are pressed with holes and need no lugs. The hole size isn't confirmed.
- Glenair's M24749 Type IV (316L with lugs) is quote only. McMaster lists only tin-plated copper.

## 16. Thermocouple (`tc-k-ptfe`)

- **DwyerOmega WTK-8-72-TT: type K washer thermocouple, PFA leads, $37.37** (rig, 01:08Z). Stock isn't shown.
  - The page shows only "WASHER T/C WITH PFA WIRE" and the price. The 72 in. (1.83 m) length and #8 washer (fits
    M4) come from the part number.
  - The 36 in. WTK-8-36-TT is $46.34: PFA, #8 screw, stripped leads, 0-260 °C. RSP Supply (Utah) lists it at
    $47.25 with "MANUFACTURER DELAY CALL FOR LEAD TIME".

## 17. Surrogate powder (`surrogate-beads`)

- **McMaster 3398K15: glass bead, 170-325 mesh, 10 lb, $26.67**, Delivers Monday. 10 lb is the smallest.
  - 170-325 mesh is about 45-90 µm, coarser than 20-63 µm. The page doesn't say soda-lime.
- No blasting-media seller was read.

## 18. PTFE M8 cordset (`cordset-ptfe`)

- **No USD price.** Turck's German shop lists HT-SKP3-2/S2430 (8036605) at €36.10, "In Stock 26" (rig, 01:07Z).
  - 8039972 is the 2 m extension (M8 to M8), €53.30 (snippet). 8043355 is the 1 m extension.
- Galco, Automation24 US, Newark, Allied and RS Americas weren't reached in time. A US order needs a quote from
  Turck USA or a distributor.

## Blocked or not read

- **Blocked:**
  - Metric Seals: "Access Denied" through the rig; stopped.
  - eBay: an error page (403) through the rig; not retried.
- **Down:** Platt and Rexel showed "Maintenance".
- **WebFetch 403 or 404, read through the rig instead:** StepperOnline, York Industries. homediyer.com returned 429
  and wasn't read.
- **Not read:** Amazon (by rule); Online Metals and Metals Depot; Misumi (its GT2 page wasn't found); VXB's and
  ZYLtech's shafts; Printed Solid; CMS Magnetics and Applied Magnets; Ham-Let, SSP and Parker distributors; Galco,
  Automation24, Newark, Allied and RS Americas; McMaster's 3 in. rod.
- **McMaster delivery not read** for 8569K18, 89785K813, 9524K959 and 8992K519. These pages show delivery only after
  a length is chosen.
