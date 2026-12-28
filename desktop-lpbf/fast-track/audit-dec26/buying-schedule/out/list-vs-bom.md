## The Jan 4 list against the BOM, the ledger and itself

384 lines to buy; 341 name a BOM line (B-number); 341 of those are in bom-full.csv.

### 1. Prices labeled "vendor" on the list that the BOM calls an estimate or not read

| line | vendor | part | list price | the BOM's price source |
|---|---|---|---|---|
| 28 | (vendor to choose) |  | $60.00 x 1 | estimate: 12 in. Sch 40 PVC about $30-40 a ft |
| 45 | Speedy Metals |  | $75.00 x 1 | estimate: not read (Speedy Metals cut sizes) |
| 104 | SendCutSend |  | $60.00 x 1 | estimate: a Ø380 x 1/4 in. 5052 disc, laser cut, about $40-80 |
| 105 | (vendor to choose) |  | $8.00 x 2 | estimate: fab/out/bought.csv ('catalogue part, PN not read') |
| 106 | (vendor to choose) |  | $1.00 x 4 | estimate: not read |
| 149 | Simpson Strong-Tie (distribu | THD37300H | $65.00 x 1 | estimate: the THD37400H's box of 50 read $68.92 (parts.csv B6, 2026-12-12); the 3 in. a little less |
| 178 | Phoenix Contact |  | $20.00 x 1 | estimate |
| 206 | (vendor to choose) |  | $2.00 x 3 | estimate |
| 207 | (vendor to choose) | 09670090344 | $10.00 x 3 | estimate: not read (Digi-Key and Mouser showed bot checks on 2026-12-16) |
| 208 | (vendor to choose) | 09670250344 | $12.00 x 3 | estimate: not read (Digi-Key and Mouser showed bot checks on 2026-12-16) |
| 209 | (vendor to choose) |  | $25.00 x 1 | estimate |
| 213 | SendCutSend |  | $15.00 x 1 | estimate: not quoted |
| 214 | SendCutSend |  | $15.00 x 1 | estimate: a small bent 3 mm part |
| 222 | (vendor to choose) |  | $40.00 x 1 | estimate: parts.csv S25 $20-60 |
| 223 | Gems Sensors | 173931 | $120.00 x 1 | estimate: inside parts.csv L9's $150-300 for the flowmeter and thermocouples; not read |
| 224 | Omega Engineering (DwyerOmeg | TC-T-NPT-U-72 | $50.00 x 2 | estimate: not read (omega.com answered Akamai 403 to the rig, live-reads-2026-12-09.csv) |
| 225 | Parker Hannifin | 2203P-4 | $9.00 x 2 | estimate: not read (Parker catalog 3501E, p. J7) |
| 226 | Parker Hannifin | 801-6 | $4.00 x 19 | estimate: not read |
| 229 | (vendor to choose) |  | $0.30000 x 6 | estimate |
| 234 | Pexco | 100-0250-047 | $40.00 x 1 | estimate: not read (Pexco's catalog gives the size, not a price) |
| 235 | Swagelok | SS-600-3 | $75.00 x 3 | estimate: Swagelok's page shows no price (reads.csv swagelok.com 2026-12-16) |
| 236 | Swagelok | SS-600-1-8 | $30.00 x 1 | estimate: Swagelok shows no price on its pages |
| 237 | Swagelok | SS-400-R-6 | $30.00 x 1 | estimate: Swagelok shows no price on its pages |
| 238 | Swagelok | SS-810-C | $25.00 x 1 | estimate: Swagelok shows no price on its pages |
| 239 | Swagelok | SS-400-1-2 | $18.00 x 1 | estimate: Swagelok shows no price on its pages |
| 243 | local gas supplier |  | $200.00 x 2 | estimate: parts.csv G2 $100-300 a cylinder (route-catalogue-chambers.csv), midpoint |
| 275 | (vendor to choose) |  | $2.00 x 4 | estimate: parts.csv E8 ($15-40) |
| 288 | (vendor to choose) |  | $100.00 x 1 | estimate: parts.csv E6 ($60-200) |
| 289 | (vendor to choose) |  | $15.00 x 1 | estimate |
| 290 | (vendor to choose) |  | $45.00 x 1 | estimate |
| 291 | (vendor to choose) |  | $2.00 x 3 | estimate |
| 292 | (vendor to choose) |  | $0.80000 x 7 | estimate |
| 296 | McMaster-Carr | 50785K66 | $2.97 x 1 | estimate: parts.csv G10c's McMaster read ('the bushing and the adapter $7-11 each'), midpoint |
| 297 | McMaster-Carr | 79215A713 | $7.94 x 1 | estimate: parts.csv G10c's McMaster read ('the bushing and the adapter $7-11 each'), midpoint |
| 303 | Omega Engineering (DwyerOmeg | KMTXL-062U-6 | $45.00 x 1 | estimate: dwyeromega.com is not on the rig's allow list |
| 309 | (vendor to choose) |  | $12.00 x 1 | estimate |
| 310 | (vendor to choose) |  | $6.00 x 1 | estimate |
| 311 | (vendor to choose) |  | $8.00 x 1 | estimate |
| 312 | (vendor to choose) |  | $12.00 x 1 | estimate (25 ft) |
| 313 | (vendor to choose) | HS201DR | $30.00 x 2 | estimate: parts.csv H5 (the heat sink estimated at $20-40); not read (digikey.com showed a bot check on 2026-12-16) |
| 321 | (vendor to choose) |  | $35.00 x 1 | estimate: inside parts.csv G9's $80-190 (McMaster needs a login) |
| 322 | (vendor to choose) |  | $15.00 x 1 | estimate: a forged brass 1/2 NPT coupling |
| 329 | Harris Products (Lincoln Ele | 9103308 | $40.00 x 1 | estimate: not read (as the header) |
| 330 | Harris Products (Lincoln Ele | 9005708 | $25.00 x 1 | estimate: not read (parts.csv G2b: 'prices not read') |
| 331 | Harris Products (Lincoln Ele | 9103361 | $70.00 x 2 | estimate: not read (as the header) |
| 332 | Harris Products (Lincoln Ele | 9103310 | $200.00 x 1 | estimate: inside parts.csv G2b's manifold-and-pigtails estimate ($150-400); not read |
| 333 | Harris Products (Lincoln Ele | 9005700 | $60.00 x 1 | estimate: not read (parts.csv G2b: 'prices not read') |
| 335 | Swagelok | MS-PTS-6 | $25.00 x 3 | estimate: Swagelok shows no price on its pages (reads.csv swagelok.com 2026-12-16 confirms the part) |
| 336 | Swagelok | SS-810-6-6 | $55.00 x 3 | estimate: Swagelok shows no price on its pages |
| 343 | SendCutSend |  | $25.00 x 1 | estimate: parts.csv E7's bracket allowance ($53.70-75 less the fan and guard) |
| 401 | Conrad | 212021400 | $0.45000 x 1 | estimate: parts.csv M3 notes, list EUR 43.10 per 100 m (Kabeltronik data sheet via Conrad 486521, read 2026-12-10) at about 1.05 USD/EUR; Conrad's min |
| 402 | LJ Device | QFF-130DHVZ-12290 | $6.00 x 1 | estimate: a 130-size DC vibration motor, no seller read |

52 lines, $2,670.76. The list's builder (shop/jan4_list.py) calls a price an estimate only when the plan row's `price_status` or an add's `price_basis` says so; the BOM keeps 'estimate: not read' in `price_source`, which the builder does not read. The list itself labels 24 lines as estimates ($1,124.87).

### 2. Quantity or unit price differs from the BOM line (catalog parts; the cut pieces bought outside are priced from their own quotes and are left out)

| line | part | list qty | BOM packs (FT-1) | list price | BOM pack price | the list's or the order rows' reason |
|---|---|---|---|---|---|---|
| 25 | A3092012-1 | 20 | 1 | $3.84 | $46.0 | a reviewer's change file |
| 26 | Belden 8105 class | 10 | 9 | $3.00 | $2.5 | a reviewer's change file |
| 27 | DB-25 male solder cup | 2 | 3 | $4.00 | $3.0 | a reviewer's change file |
| 36 | p-2366 | 10 | 10 | $3.48 | $8.71 | - |
| 49 | PC filament (color variant | 1 | 0 | $23.99 | $23.99 | - |
| 112 | 89155K135 | 1 | 3 | $148.74 | $148.74 | 1 sheet, not the BOM's 3: of the pieces nested on these sheets only MK-27a, the T3 nozzle body (141 x 38), is  |
| 162 | 8937920000 | 8 | 8 | $35.79 | $15.84 | - |
| 177 | 709-SDR240-24 | 1 | 1 | $94.20 | $104.38 | a reviewer's change file |
| 246 | FB3W-413Z | 1 | 1 | $54.61 | $49.1 | - |
| 296 | 50785K66 | 1 | 1 | $2.97 | $9.0 | - |
| 297 | 79215A713 | 1 | 1 | $7.94 | $9.0 | - |
| 400 | 7000-08101-0310500 | 1 | 1 | $15.00 | $19.82 | a reviewer's change file |

12 lines.

### 3. Lines to buy that the ledger has as bought

| line | list row | part | amount | the ledger's row | the ledger's item |
|---|---|---|---|---|---|

0 lines.

### 4. The same vendor and part number on more than one line to buy

| vendor | part | lines | quantities |
|---|---|---|---|

0 parts.

### 5. Vendors by the size of their whole order

| a vendor's whole order | vendors | lines | amount |
|---|---|---|---|
| $0 to $25 | 11 | 11 | $129.64 |
| $25 to $50 | 4 | 4 | $162.66 |
| $50 to $100 | 13 | 22 | $996.91 |
| $100 to $500 | 21 | 99 | $5,050.17 |
| $500 to up | 17 | 209 | $18,123.63 |

Vendors whose whole order is under $50 (15): 117 EB (make) or Xometry (fallback) $0.00 (1 line); Conrad $0.45 (1 line); Fresh Water Systems $2.05 (1 line); LJ Device $6.00 (1 line); Zoro $8.99 (1 line); Winford Engineering $13.88 (1 line); Motion $15.40 (1 line); DirectMaterial $18.85 (1 line); Phoenix Contact $20.00 (1 line); SafetySign.com $20.03 (1 line); Bambu Lab $23.99 (1 line); L-com $31.79 (1 line); Pexco $40.00 (1 line); Alcobra Metals $41.90 (1 line); Jahnda $48.97 (1 line).

66 named vendors; 35 of them have a single line.
