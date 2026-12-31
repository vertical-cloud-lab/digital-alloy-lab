# The Jan 4 ME Orders list: summary by vendor (Dec 19 review)

`out/jan4.csv` has **414 lines**: every `now` line of the $35k cap plan (`budget-35k/out/plan-rows.csv` on this branch) not bought on Dec 18, plus port plate S, with the optics, power and cooling reviewers' change files merged (`shop/jan4-changes/`, 55 change lines). Prices are list prices before tax and shipping: vendor reads Dec 12-19, repo reads (Digi-Key and Mouser refused the rig Dec 19) and estimates, labeled on each line.

- **Unconditional lines: $25,571.46** (about $25,500); before the merge, $24,315.29.
- **Conditional lines: $1,277.17**: the pending four $848.43 (only if the Dec 18 order did not go through) and $428.74 of extras (tools only if none can be borrowed, the PTB2 plugs, the DB-25 bench cable, the inhibitor only if the manual asks). **Alternatives: $3,097.00**, not added anywhere: each replaces a listed line only if its condition holds.
- **Against the cap** (`budget-35k/out/summary.json`): the plan's left-to-buy hardware is $25,231.30 and its headroom $786.68. Unconditional lines plus the pending four come to $26,419.89: $1,188.59 more than the plan, so the plan goes $401.91 over the cap (estimate, before shipping and duties). The chiller change (CW-6000 at $1,395 and $250 freight against $747 and $100) is $798.00 of it.
- **No vendor's order passes $3,500**: the largest is AutomationDirect at $2,919.60. An order over $3,500 becomes a purchase order (5-15 office days, `byu_orders.py`); don't split one vendor's order to stay under it.
- **40 lines have no vendor yet** ((vendor to choose), $1,108.40): name one before approving.
- **Priority:** D = drop; C<n> = conditional or an alternative (the reviewers' '0'), n its slack class; 1 = one working day of slack or less in the middle or high case; 2 = 2-3 days; 3 = 4-8; 4 = more (the note gives the latest approval date still in time); S = PSC stock, not a purchase.
- **Need-by** is the late date of the step a line feeds in `jan4_v2.py`'s middle case: S1's frame and the cabinet wiring 2027-01-19, S1's optics 2027-01-20, S2's box 2027-01-22, full power 2027-01-25, FT-0 in the box 2027-01-26, purge 2027-01-27, first tracks 2027-01-28; 117 EB's stock 2027-01-13, the flat pieces 2027-01-14; the cooling loop 3 working days before S2's box (commissioning); the used stage's acceptance test Jan 13; FT-1's parts by first tracks. A reviewer's earlier date is kept where it comes from a return window, a bench gate or the stage's keep/return test.

## By vendor (in the order to place them)

| # | vendor | lines | Jan 4 total | conditional | alternatives | first need-by | highest priority | prices | rows |
|---:|---|---:|---:|---:|---:|---|---|---|---|
| 1 | L-com | 2 | $31.79 | $30.79 |  | 2026-12-31 | 1 | vendor | L7 (new), L1 (new) |
| 2 | AutomationDirect | 46 | $2,919.60 |  |  | 2027-01-08 | 1 | vendor, estimate | L6, C6, C2, new (cooling), E1, S1, A33, E8, G7, H3, H2b, A12, A13, M1e |
| 3 | Speedy Metals | 26 | $705.35 |  |  | 2027-01-13 | 1 | vendor, estimate | B4, B5, B7, F1, G10, F1t, G3b, A15 |
| 4 | Bolt Depot | 55 | $143.20 |  |  | 2027-01-13 | 1 | vendor | F1, C6, B2, B3, B5, B7, C6b, L12, B4, S1, S5, S6, G10, H4, H2b, F1t... |
| 5 | Bambu Lab | 1 | $23.99 |  |  | 2027-01-13 | 1 | vendor |  |
| 6 | SendCutSend | 23 | $970.68 |  |  | 2027-01-14 | 1 | vendor | cnc-compare, outside pieces, L12, S1, S5, E7 |
| 7 | 80/20 Inc. | 15 | $1,549.80 |  |  | 2027-01-19 | 1 | vendor | B10, B2, B9, C6, E4, L12 |
| 8 | Unistrut (Unistrut Ohio) | 2 | $94.00 |  |  | 2027-01-19 | 1 | vendor | B5 |
| 9 | MSC Industrial Supply | 19 | $1,007.49 |  |  | 2027-01-13 | 2 | vendor, estimate | F1, B5, C6, A34, L9, G4, H4, M3 |
| 10 | Thorlabs | 4 | $785.39 |  |  | 2027-01-13 | 2 | vendor | F1, S2, S10 |
| 11 | Fastenal | 14 | $352.56 |  |  | 2027-01-13 | 2 | vendor | F1, C6, E4, L12, G7, H3, B6, G9, F1t, M3 |
| 12 | Global Industrial | 3 | $1,144.02 |  |  | 2027-01-19 | 2 | vendor | B1, S15, S17 |
| 13 | TRC Electronics | 2 | $62.14 |  |  | 2027-01-19 | 2 | vendor | C5, C2 |
| 14 | McMaster-Carr | 19 | $847.32 |  |  | 2027-01-13 | 3 | vendor, estimate | F1, H4, new (cooling), G10c, G3, G4, G7, G3b, F1t, M1d, M3 |
| 15 | OSH Cut | 11 | $673.79 |  |  | 2027-01-14 | 3 | vendor | outside pieces |
| 16 | Boss Laser (S&A / TEYU dealer) | 3 | $1,645.00 |  | $747.00 | 2027-01-19 | 3 | vendor, estimate | A06 alt, A06, A21 |
| 17 | Digi-Key | 13 | $1,388.80 |  |  | 2027-01-19 | 3 | repo read, estimate | C3, C4, S1, S5, S6, H2b, A11, A16, E7 |
| 18 | Digilent | 2 | $352.00 |  |  | 2027-01-19 | 3 | vendor | C3 |
| 19 | GovETS | 2 | $264.60 |  |  | 2027-01-19 | 3 | vendor | A36, G3b |
| 20 | Electric Motor Warehouse | 1 | $214.95 |  |  | 2027-01-19 | 3 | vendor | A37 |
| 21 | SIM Supply | 1 | $201.78 |  |  | 2027-01-19 | 3 | vendor | A40 |
| 22 | CanaKit | 1 | $110.00 |  |  | 2027-01-19 | 3 | vendor | C2 |
| 23 | Mouser | 1 | $94.20 |  |  | 2027-01-19 | 3 | repo read | C5 |
| 24 | Woodcraft | 3 | $69.96 |  |  | 2027-01-19 | 3 | vendor | B8, E6 |
| 25 | PiShop.us | 2 | $68.70 |  |  | 2027-01-19 | 3 | vendor | C2, new (cooling) |
| 26 | Simpson Strong-Tie (distributor) | 1 | $65.00 |  |  | 2027-01-19 | 3 | vendor | B5 |
| 27 | Jahnda | 1 | $48.97 |  |  | 2027-01-19 | 3 | vendor | A39 |
| 28 | Phoenix Contact | 1 | $20.00 |  |  | 2027-01-19 | 3 | vendor | C3 |
| 29 | DirectMaterial | 1 | $18.85 |  |  | 2027-01-19 | 3 | vendor | new (cooling) |
| 30 | Winford Engineering | 1 | $13.88 |  |  | 2027-01-19 | 3 | vendor | C2 |
| 31 | Fresh Water Systems | 1 | $2.05 |  |  | 2027-01-19 | 3 | vendor | A38 |
| 32 | Newark (Hammond, LAPP, Harwin, TE), McMaster-Carr, Adafruit | 1 | $97.93 |  |  | 2027-01-21 | 3 | estimate | A31 |
| 33 | Edmund Optics | 5 | $1,050.00 |  | $1,650.00 | 2027-01-25 | 3 | vendor, estimate | A35 alt, L8b alt 1, L8b alt 2, L8b, A35 |
| 34 | Esco Optics | 1 | $244.98 |  |  | 2027-01-25 | 3 | vendor | L8b |
| 35 | Omega Engineering (DwyerOmega) | 2 | $145.00 |  |  | 2027-01-25 | 3 | vendor | L9, H3 |
| 36 | Gems Sensors | 1 | $120.00 |  |  | 2027-01-25 | 3 | vendor | L9 |
| 37 | Parker Hannifin | 2 | $94.00 |  |  | 2027-01-25 | 3 | vendor | L9 |
| 38 | Brennan Industries | 7 | $1,072.64 |  |  | 2027-01-26 | 3 | vendor | G7, G9, G3b |
| 39 | Swagelok | 7 | $568.00 |  |  | 2027-01-26 | 3 | vendor | G10, G1b, G3, G7, G3b |
| 40 | Xometry | 1 | $203.46 |  |  | 2027-01-26 | 3 | vendor | cnc-compare |
| 41 | Global Test Supply (Dwyer) | 1 | $180.54 |  |  | 2027-01-26 | 3 | vendor | G1b |
| 42 | Baker's Gas & Welding (Harris) | 1 | $149.31 |  |  | 2027-01-26 | 3 | vendor | G1b |
| 43 | Pexco | 1 | $40.00 |  |  | 2027-01-26 | 3 | vendor | G7 |
| 44 | local gas supplier | 1 | $400.00 |  |  | 2027-01-27 | 3 | vendor | G2 |
| 45 | Unistrut (distributor) | 1 | $82.00 |  |  | 2027-01-27 | 3 | vendor | A05 |
| 46 | StepperOnline (OMC) | 2 | $51.96 |  |  | 2027-01-28 | 3 | vendor | A09, A14 |
| 47 | IDEC | 4 | $366.78 |  |  | 2027-01-22 | 4 | vendor | S1 |
| 48 | Uline | 9 | $737.00 |  |  | 2027-01-25 | 4 | vendor | S11, S26, S22, S16, S19, S21, S24 |
| 49 | LulzBot | 1 | $300.00 |  |  | 2027-01-26 | 4 | vendor | H1 |
| 50 | JMAC Supply | 1 | $553.50 |  |  | 2027-01-27 | 4 | vendor | S4 |
| 51 | Simpson Strong-Tie (Nail Gun Depot) | 1 | $68.92 |  |  | 2027-01-27 | 4 | vendor | B6 |
| 52 | Safety Emporium | 2 | $505.25 |  |  | 2027-01-28 | 4 | vendor | S19 |
| 53 | Harris Products (Lincoln Electric) | 5 | $465.00 |  |  | 2027-01-28 | 4 | vendor | G2b |
| 54 | PartsSource | 2 | $387.35 |  |  | 2027-01-28 | 4 | vendor | S18 |
| 55 | SustainableSupply | 1 | $211.66 |  |  | 2027-01-28 | 4 | vendor | S19 |
| 56 | Sigma-Aldrich | 1 | $130.00 |  |  | 2027-01-28 | 4 | vendor | A01 |
| 57 | DENIOS | 1 | $107.00 |  |  | 2027-01-28 | 4 | vendor | S17 |
| 58 | Amazon | 3 | $97.23 |  |  | 2027-01-28 | 4 | vendor | A07, A08, A10 |
| 59 | BeePlastic | 1 | $50.87 |  |  | 2027-01-28 | 4 | vendor | F1t |
| 60 | Alcobra Metals | 1 | $41.90 |  |  | 2027-01-28 | 4 | vendor | F1t |
| 61 | SafetySign.com | 1 | $20.03 |  |  | 2027-01-28 | 4 | vendor | S24 |
| 62 | Motion | 1 | $15.40 |  |  | 2027-01-28 | 4 | vendor | F1t |
| 63 | Zoro | 1 | $8.99 |  |  | 2027-01-28 | 4 | vendor | F1t |
| 64 | LJ Device | 1 | $6.00 |  |  | 2027-01-28 | 4 | vendor | M3 |
| 65 | Conrad | 1 | $0.45 |  |  | 2027-01-28 | 4 | vendor | M3 |
| 66 | Zaber | 2 | $0.00 | $56.00 |  | 2026-12-30 | C1 | vendor | M1e, A70 |
| 67 | Penn Tool | 1 | $0.00 | $249.95 |  | 2027-01-08 | C1 | repo read | M1d (tool) |
| 68 | Master Electronics | 1 | $0.00 | $75.20 |  | 2027-01-08 | C1 | vendor | L6 |
| 69 | eletechsup | 1 | $0.00 | $20.00 |  | 2027-01-19 | C1 | vendor | C3 |
| 70 | Fisher Scientific | 1 | $0.00 | $120.00 |  | 2027-01-19 | C3 | estimate | B0302 (L10w) |
| 71 | Waveshare | 1 | $0.00 | $12.99 |  | 2027-01-19 | C3 | vendor | C3 |
| 72 | Solutions Direct (Saginaw) | 1 | $0.00 | $694.24 |  | 2027-01-22 | C3 | vendor | E1 |
|  | (vendor to choose) | 41 | $1,108.40 | $18.00 | $700.00 | 2027-01-08 | 1 | vendor, estimate | M1d (tool), E1 alt, A30 (new), L6 (new), L7, L12, F1, A41, A41b... |
|  | 117 EB (make) or Xometry (fallback) | 1 | $0.00 |  |  | 2027-01-26 | 1 | no quote | F0a |

**Rows two reviewers change** (each line keeps every note and starts with FLAG): C5 (decision-1 and power); S1 (decision-1 and optics).

## The reviewers' change lines, merged

| reviewer | line | action | row | part number | applied to |
|---|---:|---|---|---|---|
| optics | 2 | KEEP | A35 | 21-027 | A35 |
| optics | 3 | ALT | A35 alt | 21-029 | a new line |
| optics | 4 | KEEP | L8b | 29-606 | L8b (B0095) |
| optics | 5 | ALT | L8b alt 1 | 29-605 | a new line |
| optics | 6 | ALT | L8b alt 2 | 17-561 | a new line |
| optics | 7 | DROP | (none) |  | a new line |
| optics | 8 | ADD | (new) |  | a new line |
| optics | 9 | ADD | (new) |  | a new line |
| optics | 10 | KEEP | S2 | LG1 | S2 (B0511) |
| optics | 11 | KEEP | S10 | LSS10N | S10 (B0507) |
| optics | 12 | KEEP | S1 | G9SE-201 | S1 (B0430) |
| optics | 13 | KEEP | S5 | D4NS-2CF + D4DS-K1 | S5 (B0432), S5 (B0433) |
| power | 2 | ONLY IF | L6 (B0075) | HDR-150-15 | L6 (B0075) |
| power | 3 | ONLY IF | M1e (A70) | X-USBDC | A70 |
| power | 4 | ONLY IF | M1e | PTB2 | a new line |
| power | 5 | CHANGE | M1e (B0211) | 7000-08101-0310500 | M1e (B0211) |
| power | 6 | ADD | M1e (new: JB1) | JB1 | a new line |
| power | 7 | CHANGE | M2 (A12) | DW-AS-624-M8-001 | a new line |
| power | 8 | ONLY IF | M1d (tool) | Mitutoyo 2109S-10 | a new line |
| power | 9 | ONLY IF | M1d (tool) | luggage scale or push-pull gauge, 0.1... | a new line |
| power | 10 | ADD | L1 (new) | PPA00017-6FT | a new line |
| power | 11 | DROP | L1 (PR 500 A494-7) | 0701327 | a new line |
| power | 12 | ADD | L1/C2 (new) | USB to RS-232 DE-9 male adapter + DE-9... | a new line |
| power | 13 | CHANGE | L7 (B0043) | Belden 8105 class | L7 (B0043) |
| power | 14 | CHANGE | L7 (B0048) | DB-25 male solder cup | L7 (B0048) |
| power | 15 | ONLY IF | L7 (new) | CSMN25MM-10 | a new line |
| power | 16 | DROP | L7 (B0045) | Q8508-1 | L7 (B0045) |
| power | 17 | ADD | L7 (new) | DA-15 male + hood, BNC cable | a new line |
| power | 18 | CHANGE | L6 (B0044) | A3092012-1 | L6 (B0044) |
| power | 19 | ADD | L6 (new) | 15SQ045 | a new line |
| power | 20 | ADD | A30 (new) | Phoenix MSTB 2,5/2-ST-5,08 (1757019... | a new line |
| power | 21 | ADD | A30 (new) | Phoenix 1803594 (MC 1,5/4-ST-3,81) | a new line |
| power | 22 | ADD | A30 (new) | Phoenix 1803604 (MC 1,5/5-ST-3,81) | a new line |
| power | 23 | ADD | L1 (new) | M12 field-wireable plug (coding and... | a new line |
| power | 24 | CHANGE | C5 (B0395) | 709-SDR240-24 | C5 (B0395) |
| power | 25 | KEEP | C5 (B0391) | DDR-30G-12 | C5 (B0391) |
| power | 26 | ALT | E1 alt |  | a new line |
| cooling | 2 | CHANGE | A06 | CW-6000 (SKU 400019) | A06 |
| cooling | 3 | ALT | A06 alt | CW-5200 110V (SKU 400018) | a new line |
| cooling | 4 | CHANGE | A21 |  | A21 |
| cooling | 5 | KEEP | A36 | 113A140F31BA 250 | A36 |
| cooling | 6 | KEEP | A37 | Marathon 4725 | A37 |
| cooling | 7 | KEEP | A38 | Procon 1113 | A38 |
| cooling | 8 | CHANGE | A39 | Aquatrol 55B-50 | A39 |
| cooling | 9 | CHANGE | A40 | Gems FS-380 168433 | A40 |
| cooling | 10 | CHANGE | A41 |  | A41 |
| cooling | 11 | ADD | A41b (new) |  | a new line |
| cooling | 12 | ADD | new | G25-SL60-4CB | a new line |
| cooling | 13 | ADD | new | VYSS1-038-100mc | a new line |
| cooling | 14 | ADD | new | Digital Loggers IoT Power Relay v2 | a new line |
| cooling | 15 | ADD | new | 4350K47 (or equal) | a new line |
| cooling | 16 | ADD | new |  | a new line |
| cooling | 17 | ADD | B0301 (L10w) |  | a new line |
| cooling | 18 | ONLY IF | B0302 (L10w) | Opti Temp OptiShield II | a new line |
| cooling | 19 | CHANGE | L11 (B0332) |  | L11 (B0332) |

An ONLY IF line with a target turns it conditional; CHANGE replaces the target's vendor, part, quantity and price; an ALT line is a new alternative; a DROP with no target is kept as a D line so the office doesn't add it. Lines two reviewers change carry a FLAG and both notes.
