# Group C: enclosure, laser-safety hardware, powder handling and consumables (ping 11, issue 523)

Rows are in `C_enclosure_safety_powder.csv` (51 rows: E-DIYBOX 17, S-LASER 17, X-POWDER 10, X-CONS-POWDER 7).
Live reads ran 2026-12-17 04:07-04:29 UTC. Where a page was blocked, the row reuses an earlier read from the study
audit (`custom-ded/design/audit/`) or the desktop LPBF files, and the row says which. Nothing was bought, carted,
quoted or asked.

## Not pinned down, and why

| Row | What is missing | Why |
|---|---|---|
| E-DIYBOX 11 ga sheet | live price | onlinemetals.com, ebay.com, metalsdepot.com and zoro.com returned 403. The $152.41 (36 x 36 in.) is a search snippet of eBay item 334860130009 |
| E-DIYBOX floor and roof plates | exact part and price | no seller lists 3/8 in. or 1/4 in. A36 at about 1000 x 850 mm online. Speedy Metals sells only up to 12 x 24 in. and cuts larger plates on request by phone or e-mail (not asked). The prices are estimates |
| E-DIYBOX hinges, latches, frame tube, 14 ga sheet, HEPA | today's price | mcmaster.com returned HTTP 410 to this run. Prices come from the audit (2026-12-16/17) and the LPBF's reads (2026-11-17/20) |
| E-DIYBOX gasket | exact McMaster part | McMaster blocked. The Zoro strip price ($30.99 per 36 in.) is a search snippet (Zoro 403) |
| E-DIYBOX diffuser plate | part and price | quote only (Mott, Pall, HENGKO). McMaster's sintered mesh (5260N12/13) is unconfirmed |
| E-DIYBOX relief valve | flow data, live price | Elesa publishes no flow for the SFV breather. The price is from Zoro and Octopart search snippets. The Labconco 5230600 valve (+/-6 in. WC) has no published price on its own |
| E-DIYBOX check valve | cracking pressure | Zoro and Grainger (CA) list 0.1 psi; Penn Tool lists 3.00 psi. Control Devices' site timed out |
| E-DIYBOX bellows | price | made-to-order quote (Ningguo BST, LIONSHELL, Gortite class); no catalog part at 220 mm ID |
| E-DIYBOX Swagelok alternatives | price | Swagelok shows prices only after login. Ideal Vacuum returned 403 |
| S-LASER Kele OX-6 | today's read | kele.com returned 403. JMAC's $553.50 is live; Kele's $747.45 is the LPBF read through the Pi (2026-12-16) |
| S-LASER Thorlabs LSS10 / LSS10D4 | today's read | Thorlabs' pages render by script for this run; the LPBF's 2026-12-12 read is reused |
| S-LASER D4SL-N contact code | contact form | Omron's family page loaded empty; DigiKey gives only "INTERLOCK SOLENOID RELEASE 3PST" |
| S-LASER IDEC alternatives | live price | idec.com redirected; IDEC list prices come from the LPBF (2026-12-10) |
| X-POWDER Justrite 08496 and a Justrite cabinet | today's read, Justrite cabinet part | globalindustrial.com and justrite.com returned 403 |
| X-POWDER Amerex B570 | WebstaurantStore's own price | shown only in the cart (not opened); the page shows a $849.00 retail price |
| X-POWDER HEPA vacuum alternatives | price | Karcher IVM 42/13-1 HEPA EXP Div 1, Nilfisk and Tiger-Vac are quote-only or showed no price |
| X-CONS-POWDER CuNi 90/10, CuNi 70/30, NAB | price | every source found is quote only: Continuum Powders (OptiPowder C715 and C964, CuNi 70/30), Metal Powder Works (C63000 NAB, C71500, C96400; C70600 in development), Sandvik Osprey (Cu30Ni), Kymera, Carpenter, Hoganas, AMC Powders. heegermaterials.com and micronmetals.com (Atlantic Equipment Engineers) returned 403. The per-kg numbers in the CSV are estimates: $80 (BOM) for CuNi and $150 for NAB, from the only published figure found (Met3DP's guide, $120-180/kg, unverified) |
| X-CONS-POWDER 316L | live read, US source | Made-in-China returned 403 today (the audit's $20-25/kg is reused). MSE Supplies' 316L page now redirects to its collection; its 304L, 45-105 um, is $149.95 per kg |

## Spec concerns

1. **E-stop and key switch contacts.** The BOM's XB5AS8442 is 1NC (Schneider's page), and the XB5AG21 key switch is 1NO.
   The two-channel G9SE-201 chain needs one contact for each channel: use the XB5AS8444 (2NC, $121.28) and add a ZBE101
   (1NO, $12.05) to the key switch.
2. **The chamber's pressure stack-up.** At 120-200 L/min the HEPA housing's 1/2 NPSC ports may drop 4-11 mbar
   (scaled from the LPBF's 2 mbar at 86 L/min, estimate). Add a check valve that cracks at 0.1 psi (7 mbar), and the
   chamber can reach the 10-20 mbar relief during a purge. Nobody publishes the cheap breather's flow. Measure the
   stack-up, purge at 100 L/min or less (or use two HEPA housings), and pipe the relief into the exhaust duct, not the room.
3. **The bellows and the gasket are part of the argon boundary.** A sewn or "breathable" fabric bellows (McMaster's
   high-temperature type) leaks at its seams. Specify coated fabric with sealed or welded seams. The 36 in. silicone
   strips leave about 11 joints in the door seal; a continuous extruded silicone sponge seal on a roll is better.
4. **The Cu-alloy powders.** Metal Powder Works' NAB and CuNi are made by a mechanical, no-melt route, not gas
   atomizing. Their nominal size is 20-63 um, finer than the 45-150 um DED cut, so flow in the disc feeder is untested.
   Continuum's C715 (45-106 um) is the closest US match for CuNi 70/30. No CuNi 90/10 powder was found.
5. **Guard locking.** It isn't needed for the laser, since emission stops in milliseconds. A power-to-unlock switch (Omron
   D4SL-N2NFA-D4, $448.81) only pays if the LSO or EHS wants the door held shut while the chamber holds argon, is hot,
   or has powder in suspension. The AZM201's OSSD outputs are not documented with the G9SE-201. Also: a 75 C NC switch
   on the skin near the 400 C heater may trip without a fault; measure the wall temperature and use the 67L090 there if needed.
