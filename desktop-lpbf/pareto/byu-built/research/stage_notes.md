# BYU-built subassemblies: live prices (read 2026-12-14, 17:52-18:08 UTC)

Rows are in `stage_parts.csv` (97 rows: 44 page, 42 snippet, 11 estimate). For A1, A2, A_LX and B, each row's notes start with [both], [low], [high] or [option]; the totals add [both] plus [low], or [both] plus [high], and leave out [option]. Snippet times are the time of the search (within about 2 min).

## Totals (purchases only; BYU-made parts at the material allowance)

| Group | Replaces (bill price) | Low | High | Low and high routes |
|---|---|---|---|---|
| A1 belt recoater | Zaber X-LSM150B-E03 ($3,004) | $209 | $235 | SKR Mini E3 V3 (TMC2209) + 17HS19 / Teensy 4.1 + closed-loop CL42T kit |
| A2 screw recoater | same | $218 | $282 | T8 x 4 anti-backlash + coupler / SFU1204 C7 kit (ships Jan 8) |
| A_LX Misumi LX | same | $579 floor | not read | $447.60 is the series' starting price; the configured LX26 price could not be read |
| B build piston | Thorlabs KMTS50E/M bundle, TH1 ($1,986; TH2 adds up to $75 of cable) | $290 | $298 | 5.18:1 geared NEMA 17 + SKR / closed-loop kit + Teensy |
| B extras | | | | C5 ground screw +$151 (plus end machining and BK/BF10, not priced); check indicator +$100-322 |
| A1 + B, one controller | | $455 | $501 | the board or Teensy counted once |
| C frame extrusion | the extrusion in E4, cut to length by 80/20 (the bill's route): $263, $278 with 4 end taps | $206 | $486 | uncut bars before freight / plus $75-140 oversize freight a bar |
| D heater, each | LulzBot $20.00 (in stock; bill $20-30 holds) | $4-5 | $25 | generic 24 V 50 W (Amazon) / Slice Industrial 50 W; for FT-1's 15 heaters, $60-75 against $300 |
| D thermocouple, each | LulzBot sells none (thermistors $20-25) | $7.59 | $29.99 | generic Ø6 probe / Slice; E3D Ø3 x 15 cartridge $8.99 |
| E stock | | see below | | Speedy Metals pages; Midwest is an estimate (price tiers), Online Metals a snippet |
| F chiller | bill $450-600 (holds) | $256 used (sold out today) | $699 new | new CW-5200DH $478, CW-5000DG $485 (Amazon); Sign-In CW-5000DI $625 with shipping |

E allowances (Speedy, 6061-T6511): 1/2 x 6 in. flat $58.84 a 12 in. piece ($0.82/sq in., $0.49 by the 48 in. bar); 5/8 x 6 $73.50; 1 x 6 $117.66; round bar 1-3/4 in. $42.44/ft, 2 in. $55.35/ft; 316 round bar 1-3/4 in. $117.25/ft (sold as 316, so ask for a dual-certified 316/316L mill report). A 4 x 6 in. piece costs about $12-20 at 1/2 in., $15-25 at 5/8 in. and $24-39 at 1 in.; a Ø40 x 10 mm 316 disc about $4.60-5.90.

C: 80/20's metric bars are 3, 4 and 6.05 m long (145 in. and 6.1 m are inch-series lengths). 8020.net sells only cut-to-length, to account holders, and takes a tax-exemption certificate. Uncut bars come from distributors: 30-3030-6M $86.40 (Steiner, nonstock) and 45-4545-3M $119.95 (Global Industrial, ships in 5 business days). All 16 pieces of 30-3030 nest in one 6.05 m bar, and the 4 posts fit one 3 m bar. Freight on long bars cancels the roughly $56 saving unless BYU picks them up. No Utah distributor was found. Brackets and pivots are as in the bill.

## Lead time to Provo, UT

- Amazon, shipped by Amazon: delivery Dec 17-19 (3-5 days), as shown to an anonymous session, not a Provo address. The third-party ball screw kits, the C5 screw and the shaft kit show Jan 7-11, which fails the under-a-week rule. The 300 mm MGN12 rail shows Dec 21-28.
- StepperOnline (US warehouse): ships within 24 h; USPS Ground 4-6 working days, UPS/FedEx Ground 5-7 (shipping policy, snippet).
- AutomationDirect: free 2-day small-package delivery (page). Misumi: "6 day shipping" (LX page), C5 BSS1204 "about 6 days" (snippet).
- 80/20: 2-5 processing days, then ground from Indiana. Speedy Metals: 1-3 days, then FedEx from Wisconsin. Midwest: 1-4 business days.
- Chillers: Amazon about Dec 21; Sign-In US warehouse 2-3 business days; Sign-In CW-5000DI 1-2 weeks.

## Spec caveats

- MGN12 rails: the Amazon listings state no accuracy class, so treat them as HIWIN's normal class C or worse and check the run with an indicator. HIWIN MG catalog 2025 (Table 2-4-5): running parallelism C/H/P is 17/11/5 um for a 250-315 mm rail and 15/9/4 um for 125-200 mm. Height tolerance is ±40/±20/±10 um (Table 2-4-3). MGN12H static moments: MR 38.22, MP 36.26, MY 36.26 N·m (C 3.72 kN, C0 5.88 kN), so Zaber's 4 N·m pitch moment is 11 % of MP.
- Lead accuracy (THK's selection page): C7 to C10 are rolled grades specified per 300 mm (C7 ±50 um, C8 ±100, C10 ±210). C5 is a precision grade: ±20 um representative travel error over a 100-200 mm thread, ±23 um over 200-315 mm, 18 um fluctuation, 18 um per 300 mm and 8 um per turn. For B's 50 mm stroke and 30 um layers, the screw grade matters less than nut play, coupler wind-up and microstep error.
- Moving down only, the load keeps B's nut on one flank, so the single nut's play shows only on reversal (homing).
- Back-driving: 33 N on a 4 mm-lead ball screw gives about 0.017 N·m at the motor (efficiency about 0.8), about a NEMA 17's detent torque. Keep B energized, or use the 5.18:1 gearbox (3.86 um a full step) or the brake motor ($47.44).
- Speed: 104 mm/s is 156 rpm on a GT2 20T pulley, but 1560 rpm on a 4 mm lead (SFU1204, T8 x 4), near a 24 V NEMA 17's limit. Use an SFU1210 (624 rpm) or accept about 50 mm/s on A2.
- Resolution: the belt moves 200 um a full step (12.5 um a 1/16 microstep), against 20 um on the screw, so A1 will not match Zaber's 6 um repeatability. That should be acceptable on the recoater, because the piston sets the layer thickness.
- Homing: the 2 mm flush inductive switch has a 0.10 mm repeat accuracy (AutomationDirect DW-series spec sheet). For a few um, home on the switch, then on the motor phase or the encoder index (the encoder gives 1 um a count on the 4 mm lead).
- Stall detection: TMC2209 StallGuard4 works only in StealthChop above a minimum speed, so it is blind during B's slow moves. TMC5160 StallGuard2 works in SpreadCycle, and the closed-loop kit alarms on a lost step at any speed (recommended for B).
- Inside the argon box: the PVC M8 cordsets and the stepper grease outgas, so keep the motors and cables outside where possible (E5 feedthroughs).
- Misumi LX26 (2019 US catalog): 167 mm of effective stroke needs base length 250. High grade: positioning 0.06 mm, repeatability ±0.005 mm, backlash 0.01 mm, running parallelism 0.025 mm. Precision grade: 0.02 mm, ±0.003 mm, 0.003 mm and 0.01 mm.

## Pages that blocked automated reads (snippets used, and marked as snippets)

Amazon: 503 to WebFetch; curl gets a robot check on most product pages (10 loaded for A and B, and the D and F heater and chiller pages, when curl kept cookies; no check was solved). StepperOnline: a JavaScript cookie challenge. Misumi's configurator: a bot page or 403. Digi-Key and ZYLtech: Cloudflare. eBay, Zoro, Global Industrial and Online Metals: 403. McMaster: no prices in snippets. LulzBot and Slice: 429 (their product JSON was read). OpenBuilds Part Store product URLs redirect to openbuilds.com, so nothing was priced there.
