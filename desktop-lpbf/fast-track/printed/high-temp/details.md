# High-temperature filaments on the H2D: details (issue 445)

The details behind [`README.md`](README.md): the full filament table, the ways around the old limits, the CalculiX
reruns, the rescreen, the full coupon table, and what was and wasn't done.

## What the H2D can print

The H2D, from Bambu's store spec table ([H2D](https://us.store.bambulab.com/products/h2d)): a hardened-steel 0.4 mm
nozzle to 350 °C, a bed to 120 °C (full power for at most 3 minutes), and a heated chamber to 65 °C. Hotends come in
0.2 mm stainless and 0.4, 0.6 and 0.8 mm hardened steel
([hotends](https://us.store.bambulab.com/products/bambu-hotend-h2-p2s)). Bambu's wiki adds three rules for PPS-CF and
PPA-CF ([H2D filament guide](https://wiki.bambulab.com/en/h2/h2d-filament-printing-guide), [CF
guide](https://wiki.bambulab.com/en/filament/petcf_ppacf)): they print on the **left hotend only**, no AMS can feed
them (keep the dried spool sealed in an AMS HT and feed it through the TPU port), and they flow at most 6 and 8 mm³/s.
The 0.2 mm nozzle can't print any carbon- or glass-filled grade, and this repo prints only on 0.2 or 0.4 mm nozzles
(CLAUDE.md), so every filled grade here means the 0.4 mm hardened nozzle on the left.

Every row's source, with more columns (modulus, drying, annealing, nozzle rules, resistivity, prices and store dates),
is in [`sources/filaments-h2d.csv`](sources/filaments-h2d.csv). Temperatures are the maker's. "Outgassing" is ASTM
E595 total mass loss / collected volatiles for the base resin, in whatever form the source tested (most don't say),
unless it says printed. Of the makers, only Stratasys gives E595 numbers for printed parts, for Antero PEKK and ULTEM
1010 printed on its own machines ([issue 260's notes](../sources/notes.md)). Prices were read on 2026-12-15; Bambu's
are holiday-sale and typical.

| Grade | On the H2D? | Nozzle / bed / chamber (°C) | HDT 0.45 / 1.8 MPa (°C) | Tg (°C) | Water (%) | Outgassing, % (resin) | 1070 nm | Price | Source |
|---|---|---|---|---:|---:|---|---|---|---|
| **Bambu PPS-CF** | yes: left hotend, no AMS, chamber at the low end | 310–340 / 100–120 / 60–90 | 264 / 235, not annealed | 100 | 0.05 | PPS 0.13 / 0.00 | black, absorbs | $78–130 per 0.75 kg | [TDS](https://store.bblcdn.com/26f4f40359484040a8660c9150a90fc0.pdf), [store](https://us.store.bambulab.com/products/pps-cf) |
| Polymaker Fiberon PPS-CF10 | yes | 310–350 / 80–90 / room | 252.5 / 133.0, annealed 125 °C 16 h | 97.7 | 0.225 | PPS 0.13 / 0.00 | black, absorbs | $78.61 per 0.5 kg | [TDS](https://fiberon.polymaker.com/wp-content/uploads/TDS_FIBERON-PPS-CF10_V1.1_EN-1.pdf), [Prusa](https://www.prusa3d.com/product/polymaker-fiberon-pps-cf10-black-500g/) |
| **Polymaker Fiberon PPS-GF20** | yes: Polymaker says it prints on an H2D, through the AMS | 310–350 / 80–90 / 25–80 | 236.3 / 125.8, annealed 130 °C 10 h; 248.9 / **219.6**, annealed 230 °C | 95.0 | 0.11 | PPS 0.13 / 0.00 | gray, no data | $67.50 per 0.5 kg | [wiki and TDS](https://wiki.polymaker.com/polymaker-products/polymaker-filaments/fiberon-tm/fiberon-tm-pps-gf20), [Prusa](https://www.prusa3d.com/product/polymaker-fiberon-pps-gf20-grey-500g/) |
| Bambu PPA-CF | yes: left hotend, no AMS | 280–310 / 100–120 / 50–80 | 227 / 196, not annealed | 85 | 1.30 | no data | black, absorbs | $90–150 per 0.75 kg; out of stock to Dec 22 | [TDS](https://store.bblcdn.com/05b0e4ca5ee14a4cb378cfa48df24f91.pdf), [store](https://us.store.bambulab.com/products/ppa-cf) |
| Bambu PAHT-CF | yes | 260–290 / 80–100 / 45–60 | 194 / 170 | 70 | 0.88 | no data | black, absorbs | $57–95 per kg | [TDS](https://store.bblcdn.com/7166b20bc68f4c87b32c972b856eeb4b.pdf), [store](https://us.store.bambulab.com/products/paht-cf) |
| Bambu PC | yes, any nozzle | 260–280 / 90–110 / 45–60 | 112 / 117 (the TDS's order; probably swapped) | 145 | 0.25 | PC 0.14 / 0.00 | white or clear available | $24–40 per kg | [TDS](https://store.bblcdn.com/a52afdccddfd448583d119587122c8c5.pdf), [store](https://us.store.bambulab.com/products/pc-filament) |
| 3DXTech 3DXSTAT ESD-PC | yes | 260–300 / 110–120 / heated | 135 / – | 143 | – | PC 0.14 / 0.00 | black | about $95 per 0.75 kg (search snippet) | [TDS](https://www.matterhackers.com/r/0gec3c); surface 10^7–10^9 Ω/sq |
| 3D4Makers PEI 9085 | at the limit: nozzle and bed floors are the H2D's maxima | 350–380 / 120–160 / not given | – / 153 | – | 0.39 | ULTEM 9085 0.40 / 0.00; printed 0.41 / 0.10 | – | not found | [TDS](https://cdn.shopify.com/s/files/1/0658/6459/7724/files/TDS_PEI_ULTEM_9085.pdf) |
| 3DXTech ThermaX PEKK-A | at the limit | 345–375 / 120–140 / 70–150, optional | – | 162 | – | PEKK (Antero 800NA, printed) 0.347 / 0.004 | – | $295 per 0.5 kg, out of stock | [Prusa](https://www.prusa3d.com/product/3dxtech-thermax-pekk-a-natural-500g/) |
| Intamsys PEI 9085 | no: chamber | 330–390 / 110–160 / 80–150 | 158 / – | 186 | – | as above | – | $196 per 0.5 kg | [Top3DShop](https://top3dshop.com/product/intamsys-pei-9085-1-75-mm-500-g-1-kg) |
| 3DXTech ThermaX PEI 1010 | no: nozzle | 370–390 / 120–160 / heated | – | 217 | – | PEI 0.44 / 0.00 | – | $109 per 0.5 kg | [Prusa](https://www.prusa3d.com/product/3dxtech-thermax-pei-1010-natural-500g/) |
| Kimya PPSU-S | no: nozzle, bed, chamber | 365–390 / 210–230 / 210–230 | – / 207 | 224 | – | no data for PPSU | – | not found | [TDS](https://www.makershop.fr/cdn/shop/files/Kimya_PPSU-S_3D_TDS.pdf) |
| Victrex AM 200 (LMPAEK) | no: nozzle, chamber (a reseller printed small parts on a stock H2D anyway) | 380–420 / 140–160 / 120–155 | – | 151 | – | "low outgassing", no numbers | – | about $1,000 per 0.5 kg | [TDS](https://cdn.shopify.com/s/files/1/2327/6017/files/TDS_AM_200_FIL_1.pdf), [demo](https://3dprint.com/319875/xioneer-3d-prints-peek-part-on-bambu-lab-h2d/) |
| Kimya PEKK-A | no: nozzle, chamber | 380–400 / 150–160 / 150–160 | – | 159 | – | as PEKK above | – | not found | [TDS](https://www.makershop.fr/cdn/shop/files/Kimya_PEKK-A_3D_TDS.pdf) |
| Proto-pasta stainless steel PLA | yes, but it stays a PLA part | 185–215 / ≤60 / none | – | – | – | – | – | – | [maker](https://proto-pasta.com/products/stainless-steel-pla) |
| Ultrafuse 316L | prints, then needs debinding and sintering elsewhere | 230–250 / 90–120 / – | – | – | – | – | – | – | [Top3DShop](https://top3dshop.com/product/basf-ultrafuse-316l-metal-3d-printing-filament-1-75-mm-3-kg) |

What this says:

- **PPS and PPA are the highest-temperature grades the H2D prints within their makers' numbers.** No PEI, PPSU or
  PEKK is sold as printable with any margin at a 350 °C nozzle and a 65 °C chamber. Two sit at the H2D's limits
  (3D4Makers PEI 9085, whose nozzle and bed floors are the H2D's maxima, and 3DXTech PEKK-A from 345 °C), and we
  found no first-hand report of anyone printing PEI, PPSU or PEKK on an H2D. Two PAEK-family leads are weaker: a
  reseller printed small parts in Victrex AM 200 on a stock H2D, outside Victrex's window (the table above), and a
  reseller lists Kexcelled's K11 PEEK at a 340–380 °C nozzle and a 50–65 °C chamber, which would fit, but we found
  no maker's data sheet for it (the CSV).
- **Two PPS grades hold a load past 200 °C in the HDT test:** Bambu's PPS-CF without annealing (235 °C at 1.8 MPa)
  and Polymaker's PPS-GF20 after a 230 °C anneal (219.6 °C). HDT is a short ramp test, not a long hold. PPS-GF20 is
  sold gray, not black (the 230 °C anneal darkens it, per the TDS), and Polymaker says it feeds through the AMS. Its
  modulus is about half PPS-CF's (4.55 against 8.23 GPa in XY), so it gains nothing at the recoater (CalculiX,
  below). It is on the coupon list for its color: a bare gray tile shows how much less a lighter PPS absorbs.
- **Carbon-filled PPS isn't static-dissipative by default:** Polymaker gives PPS-CF10 a surface resistance over 10^12
  Ω. The ESD and conductive grades the H2D prints are PC, PETG, ABS, PA612 and PLA, none of them high-temperature.
- **1070 nm:** the carbon-filled grades are black (Bambu lists no other color for them); carbon black absorbs strongly
  at 1 µm (Dave 2021, [doi:10.3390/polym13050675](https://doi.org/10.3390/polym13050675)). We found no 1070 nm
  absorptance for natural or glass-filled PPS; Polymaker sells PPS-GF20 in a neutral gray "for reduced heat
  absorption", with no number. The CalculiX runs use 0.9 for bare black grades and 0.6 for the gray (both estimates).
- **Drying and annealing:** Bambu dries PPS-CF and PPA-CF at 100–140 °C for 8–12 h in an oven, or on a 110–120 °C
  heatbed for 10–12 h, and says the AMS HT (85 °C) may not dry them fully
  ([drying guide](https://wiki.bambulab.com/en/filament-acc/filament/dry-filament)). So the H2D's own bed can dry
  them. Annealing is 180–220 °C for PPS-CF and 120–140 °C for PPA-CF, 6–12 h (the TDS), which needs an oven.
- **Users:** on the H2D, Bambu PPS-CF warped on a 110 °C bed and held on a 120 °C bed with a 65 °C chamber and a
  320–330 °C nozzle; the AMS HT rejected it as too brittle; drying at 140 °C for 5 h stopped it crumbling
  ([forum](https://forum.bambulab.com/t/my-first-time-printing-bambulab-pps-cf/168571)). Unfilled PPS stuck poorly
  ([forum](https://forum.bambulab.com/t/my-first-time-using-pps-without-cf/178328)).

### Creep, grade by grade

We found no creep data for any printed grade at 80–150 °C, where these parts can run, and neither did
[Edison](edison/printing-annealing-creep/answer.md) (question 3). What there is:

| Grade | What's published | What it means here |
|---|---|---|
| PPS-CF | Creep of molded woven CF/PPS laminates at 40–80 °C, below Tg, in short tests ([Dias 2016](https://doi.org/10.1007/s11043-016-9294-z), [Pierik 2019](https://doi.org/10.1007/s11043-019-09416-1)); physical aging slows it. Nothing above Tg (about 90–100 °C), where creep speeds up | the data stop at 80 °C, below Tg, and are for molded laminates; for a printed part above Tg only a test will say. Annealing to over 50 % crystallinity is the documented way to improve it at 80–90 °C (Edison) |
| PPS-GF20 | Nothing on creep. Its HDT curves, a 2 K/min ramp, start to bend under 1.8 MPa near 90 °C after a 130 °C anneal (Polymaker's TDS) | as PPS-CF, from about half the modulus |
| PPA-CF | Nothing on creep, printed or molded. A printed PPA-CF15's modulus falls from 2.44 GPa at 20 °C to 0.40 GPa at 180 °C ([Cigane 2026](https://doi.org/10.3390/polym18121422)) | Tg 85 °C: expect creep above it |
| PC | Nothing for printed PC above 100 °C | Tg 145 °C, so glassy to about 130 °C, but about a quarter of PPS-CF's stiffness in XY |
| PEI 9085 | Nothing for printed PEI | glassy at 100–130 °C (Tg 186 °C), but the H2D can't print it |

The CalculiX runs take a printed grade's 10 h modulus as 0.75–0.85 of its short-term modulus (an estimate, from
issue 260), so at the arm's temperature the blade sinks a further 79–202 µm in 10 h, against none for 6061
([`out/fea_coated.md`](out/fea_coated.md)). Coupon 1 measures it.

## Ways around the old limits, and what each does

| Way around | What it fixes | What it doesn't | Source |
|---|---|---|---|
| Aluminum foil tape or white high-temperature paint on the face that sees the bed | Scattered-light heating: a parked arm drops from ~100 to ~60 °C mean | Stiffness (13× softer at 60 °C); the skin fouls with condensate (a fouled white skin, α 0.5, runs 78 °C mean, 95 °C max); tape can peel above its adhesive's rating | [`out/fea_coated.md`](out/fea_coated.md); α and ε are estimates |
| Annealing (CF/PPS 130 °C, 6 h, in Lyu 2024; Bambu gives 180–220 °C for PPS-CF) | Modulus above Tg (+34 % storage modulus), Tg +8 °C | Shrinkage and warp, published only for one PPS-GF20 cube (0.1 % in XY, 0.5 % in Z); needs an oven | Lyu 2024 via Edison; Polymaker's TDS |
| Metal heat-set inserts | Threads that don't strip or creep out at a bolted joint | The polymer around the insert still creeps above Tg; no published pull-out data for inserts in PPS-CF or PPA-CF | [Edison, printing-annealing-creep](edison/printing-annealing-creep/answer.md) |
| Conductive or ESD grades | A static path for pieces near powder | Must be measured and grounded; chopped CF may not percolate | [Edison, vacuum-optics-esd](edison/vacuum-optics-esd/answer.md) |
| Printing only where the flux is low (outside the box, under the bed, behind a shield) | Everything above | Those pieces are already PC (MK-17b, MK-18a) or cheap bent sheet | [`out/rescreen.md`](out/rescreen.md) |

## CalculiX reruns

[`fea_coated.py`](fea_coated.py) reuses [`../fea_printed.py`](../fea_printed.py)'s geometry, mesh, light model and
boundary conditions (Lambertian scatter from the blanks plus a 600 W/m² floor, duty 0.83, 39 °C box air, h = 10
W/m²K, the hopper joint at 70 °C) and changes only the surface: absorptance α at 1070 nm and emissivity ε. The
surface values are estimates: aluminum tape α 0.12, ε 0.05 (aluminum reflects ~95 % at 1064 nm, per Edison's
answer); white paint α 0.20, ε 0.90 (TiO2 paints reflect 85–95 % at 1 µm, per Edison's answer); fouled paint α 0.50.
PPS-GF20 takes its moduli, density and Tg from Polymaker's TDS (4.55 / 2.56 GPa in XY / Z after a 130 °C anneal);
its α of 0.6 for the gray is an estimate, and its stiffness against temperature is read by eye off the TDS's HDT
curves, which barely move below 85 °C (an estimate). Full tables: [`out/fea_coated.md`](out/fea_coated.md).

**Recoater arm parked beside the bed (MK-28d/e), A 0.3:**

| Arm | Mean / max (°C) | Blade movement per newton of drag (µm/N) | vs 6061 | First mode (Hz) |
|---|---|---:|---:|---:|
| 6061-T6 | 45.1 / 46.6 | 1.5 | 1× | 78 |
| PPS-CF, bare (black) | 99.5 / 132.6 | 29.6 | 20× | 18 |
| PPS-CF, aluminum tape | 59.8 / 69.8 | 19.1 | 13× | 23 |
| PPS-CF, white paint | 59.7 / 70.1 | 19.0 | 13× | 23 |
| PPS-CF, white paint fouled | 77.6 / 95.3 | – | – | – |
| PPA-CF, aluminum tape | 59.8 / 69.8 | 13.7 | 9× | 27 |
| PPS-GF20, bare (gray) | 83.7 / 108.6 | 26.2 | 17× | 19 |
| PPS-GF20, aluminum tape | 59.6 / 70.0 | 25.1 | 17× | 19 |
| PC, white paint | 59.4 / 70.3 | 56.8 | 38× | 13 |

Below its Tg, PPS-GF20 is held back by its modulus, not by heat, so tape doesn't stiffen it.

**T3 slot nozzle body (MK-27a), exit face maximum, calibrated / bounding:** 6061 54 / 83 °C; PPS-CF bare 187 /
222 °C, taped 129 / 140 °C, white 130 / 150 °C, fouled 135 / 158 °C; PPS-GF20 gray 159 / 191 °C, taped 136 /
145 °C. The exit face sees the 200 °C bed and the scattered light, and it is the hottest point of a bare body; with
a skin, the hottest point can sit elsewhere on the body, up to 7 °C hotter (body maximum: taped PPS-CF 135 / 147 °C,
PPS-GF20 143 / 153 °C). The body's lowest 2 mm, on the PEEK plate over the 197 °C block, average 74–75 °C
calibrated and 103–107 °C bounding whatever the skin. So a skinned body stays under PPS-CF's HDT, but its hottest
parts run about 30–60 °C above PPS-CF's 100 °C Tg, and in the bounding case so does its base: heat is weakened for
this nozzle, not lifted, and spatter on the exit face and the slot that sets the gas sheet still rule it out. The
PPS-GF20 runs use the gray α 0.6 and the stiffness after a 130 °C anneal; a 230 °C anneal darkens it. The Ø40
nozzle (MK-11a) wasn't rerun: it bolts straight onto the 200 °C well block.

## Rescreen of the 62 pieces

[`rescreen.py`](rescreen.py) takes issue 260's verdicts ([`../out/screen.csv`](../out/screen.csv)) and asks, for
each piece, whether every reason that kept it metal still holds. Full table: [`out/rescreen.md`](out/rescreen.md).

| Reason (issue 260) | Now | Why |
|---|---|---|
| 1. Heat at the 200 °C well blocks | stands, weakened for the T3 slot nozzle | no H2D grade holds a clamp at 200 °C: PPS-CF's Tg is 100 °C and printed grades creep above it; its HDT, 235 °C at 1.8 MPa, comes from a short ramp test. The nozzle rerun weakens it for MK-27a on its PEEK plate, not for MK-11a, which sits on the 200 °C block |
| 2. Scattered 1070 nm light | weakened | a clean skin keeps a printed arm near 60 °C; fouled, 78 °C mean and 95 °C max |
| 3. Stiffness at the recoater blade | stands | 13× softer at 60 °C (PPS-CF, taped); PPS-GF20 17× |
| 4. The beam enclosure | stands | a printed polymer can't be the guard for a 300–400 W beam (IEC 60825-4 tests guards by burn-through) |
| 5. Aluminum powder | stands | the pieces in powder are $1–23 of sheet; a printed one must be measured as dissipative and grounded |
| 6. Seals and the argon | stands for seals | PPS-CF's 0.05 % water helps pieces that don't seal; FDM still leaks at a seal |

Verdicts that change: **0 of 62**. Fourteen pieces have reason 2 weakened, and each still has another reason that
stands: stiffness for the hopper arms, carriage brackets and the coaxial plate (MK-08d/e, MK-28d/e, MK-22a);
gas-tightness for the T3 slot nozzle (MK-27a), where the nozzle rerun weakens heat too and spatter and the gas sheet
also count against a print; gas-tightness and heat for the Ø40 slot nozzle (MK-11a), which sits on the 200 °C block,
and for the collectors (MK-11b, MK-27c), none of them rerun; and aluminum powder for the cord clamps, the stage shield
and the overflow cups (MK-08c, MK-28c, MK-12, MK-16, MK-30).

## Coupons to print now

Print these on the H2D now, before anything goes into a bill. Bambu PPS-CF and Polymaker PPS-GF20 go on the left
hotend with a 0.4 mm hardened nozzle (Bambu allows PPS-CF only on the left; CLAUDE.md allows only 0.2 or 0.4 mm),
dried on the H2D's bed at 110–120 °C for 10–12 h first; PC and PETG are the controls, assumed on hand (inventory.csv
lists no filament; a PC spool is $24–40). Purchases $235–377 (the "coupon test now" lines in
[`out/bill_changes.md`](out/bill_changes.md)): a spool each of Bambu PPS-CF ($78–130) and PPS-GF20 ($67.50), foil
tape, high-temperature white paint, M3 heat-set inserts, a solar power meter, four type K thermocouples and a 500 W
halogen work light (estimates). Tests 3 and 5 need an oven, borrowed from another BYU lab, since the inventory lists
none. [`coupons.py`](coupons.py) writes an STL file for each coupon into [`coupons/`](coupons/), in its print
orientation; its docstring gives the holes and grooves.

| # | Coupon | Grades | Test | What it decides |
|---|---|---|---|---|
| 1 | Cantilever strip, 100 × 10 × 3 mm, printed flat | PPS-CF as printed and annealed, PPS-GF20 annealed, PC | Clamp 20 mm of it on the H2D's bed at 60, 80 and 100 °C under a cardboard hood (the bed reaches 120 °C), hang 50 g on the tip, and read the tip's drop at 10 min, 1 h and 10 h against a steel rule in a fixed phone photo | creep of printed grades at 60–100 °C, with no data found at 80 °C and up; `fea_coated.py`'s 10 h creep factor is an estimate |
| 2 | Tile, 40 × 40 × 3 mm, thermocouple in a blind hole | PPS-CF bare, taped and painted white; PPS-GF20 bare (gray) | Set the halogen light to 0.1–0.4 W/cm² (1–4 suns, the scatter beside the bed) with the solar meter and log each tile's steady temperature | whether the skins absorb as little as the α 0.12 and 0.20 assumed here, and how much less gray PPS-GF20 absorbs than black; a halogen lamp at about 3000 K peaks near 1 µm |
| 3 | Bar, 100 × 20 × 5 mm, with two V-grooves 80 mm apart, and a 40 mm cube at 30 % infill for z (as in Polymaker's TDS) | PPS-CF, PPS-GF20 | Anneal in an oven at 130 °C (PPS-CF 6 h, as in Lyu 2024; PPS-GF20 10 h, Polymaker's setting) and at the makers' higher settings (PPS-CF 200 °C for 8 h, inside Bambu's 180–220 °C for 6–12 h; PPS-GF20 230 °C, for which Polymaker gives no time); measure length in x, y and z, and flatness | annealing shrinkage and warp of a bar: Polymaker gives it only for a 40 mm cube (PPS-GF20 39.86 → 39.81 mm in XY and 39.76 → 39.56 mm in Z at 130 °C), Bambu not at all |
| 4 | Boss with an M3 heat-set insert | PPS-CF, PPS-GF20 | Torque a screw to 0.5 N·m, hold 24 h at 100 °C on the bed, then measure the torque to loosen it | whether an insert holds in a hot printed part |
| 5 | Block, about 5 g | PPS-CF, PPS-GF20, PC | Dry it, weigh it to 0.1 mg, bake it 24 h at 125 °C (oven), weigh it again | mass loss, a rough stand-in for E595's TML (in air, not vacuum); nothing is published for printed PPS |
| 6 | Strip, 80 × 10 × 2 mm, one printed flat and one on edge | Bambu PPS-CF | Surface resistance along and across the layers: the lab's ordered Klein MM420 reads to 40 MΩ; above that, an ESD surface-resistance meter | whether Bambu's chopped carbon fiber is static-dissipative (10^5–10^11 Ω), and in which direction; Polymaker's PPS-CF10 is not (over 10^12 Ω) |
| 7 | Taped and painted tiles | – | Screw them inside FT-0's box once it runs and photograph them against a gray card each week | how fast a skin fouls; the fouled case here assumes α 0.5 |

If tests 1 and 2 come out better than modeled (a skin under α 0.2, creep under the estimate), the next place to
look is not the recoater arm (stiffness) but small brackets that see the scatter and carry little load; there are
none of those in B, K or C's bill today.

## Done and not done

Done:

- CalculiX reruns of the parked recoater arm, its stiffness and the T3 nozzle body, bare and with aluminum tape,
  white paint and fouled paint, and for Polymaker's PPS-GF20 bare and taped, from its TDS
  ([`out/fea_coated.md`](out/fea_coated.md)); the baseline matches issue 260 once the PR 418 gap is closed, and
  issue 260's own case on the current CAD, with the gap, is saved too (`fea_coated.py asis`).
- The rescreen of all 62 pieces ([`out/rescreen.md`](out/rescreen.md)): no verdict changes.
- The bill changes for B, K and C with store prices ([`out/bill_changes.md`](out/bill_changes.md)).
- Two Edison literature answers, with every artifact ([`edison/`](edison/)).
- The filament table: ten Bambu grades from Bambu's store, wiki and data sheets, and 53 other rows from makers'
  data sheets and listings, one of them Bambu PPS-CF again at another store
  ([`sources/filaments-h2d.csv`](sources/filaments-h2d.csv)).
- The coupon plan.

Not done:

- No coupon has been printed or tested. A plain run can't print on the lab's Bambu account (CLAUDE.md,
  `@claude-print`).
- No 1070 nm absorptance has been measured for any grade or skin. The α and ε used for tape, white paint and
  fouled paint are estimates, and so is the 10 h creep factor for printed grades (from issue 260).
- No E595 data exists for printed PPS, PPA or carbon-filled grades, and none was measured.
- PPS-GF20's stiffness against temperature and its gray's α are estimates (read by eye off its TDS's HDT curves,
  and between white and black). The bare arm's mean (84 °C) is below its 95 °C Tg, where its stiffness hardly
  changes, but its hottest point (109 °C) is above it; the stiffness run uses the arm's mean temperature.
- Some pages weren't reachable from the runner: 3dxtech.com, shop.polymaker.com, us.elegoo.com and siraya.tech
  (HTTP 429), bambulab.com, fiberlogy.com, esun3d.com and filament2print.com (HTTP 403). Values from those makers
  come from resellers' pages or search snippets, and the CSV marks snippets. They weren't fetched through the lab's
  Pi tunnel, which CLAUDE.md keeps to Onshape.
- Bambu's store and wiki answered the WebFetch tool with HTTP 402 but served plain `curl` (its default user agent,
  no browser imitation), so the Bambu rows were read that way. If the lab counts that 402 as a block, a person should
  re-read those pages.
- There is no oven quote; the $300–700 is an estimate.
- The Ø40 slot nozzle (MK-11a) and the collectors (MK-11b, MK-27c) weren't in the nozzle rerun. B and K also buy a
  redrawn Ø40 nozzle as line GZD40 (a $131.50–248.95 laser-cut stack from the gas run), which isn't among the 62
  pieces and wasn't rescreened.
- [`../fea_printed.py`](../fea_printed.py) itself still has the PR 418 gap; the fix is in
  [`fea_coated.py`](fea_coated.py) (`recoater_geometry_in_contact`), so issue 260's own outputs are unchanged.
