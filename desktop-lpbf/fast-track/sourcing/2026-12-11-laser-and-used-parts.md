# FT-1's laser: a replacement for L1, and a re-check of every listed part (2026-12-11)

Asked for in [PR 294, comment 7625374645](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7625374645).
All reads are from 2026-12-11, 15:31–16:59 UTC. They went through the lab Pi rig from
`CLAUDE.md`: headed Chrome on the runner, its traffic tunnelled through a lab Pi, and `rig.sh check` showed the exit
network as **AS6510, Brigham Young University**. Pages were opened, read and scrolled with ordinary navigation, clicks and
typing. Nothing was signed in to, bid on, offered on, messaged, added to a cart or bought. When a site showed a bot check,
I took one screenshot and left the site (§8).

**PRC-made parts.** This search left out PRC-made lasers, as the request asked. At 15:48 UTC Sterling allowed PRC-made
parts ([comment 7626071357](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7626071357)).
A separate run records that decision and adds the PRC candidates in `2026-12-11-prc-candidates.md`
([PR #374](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/374), rows `L1p1`–`L1p8` and a few others). This file stays
non-PRC. The PRC file uses this file's ranking scheme (§2). A third run
([comment 7627057235](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7627057235)) looks
for lasers that run on 120 V, in `2026-12-11-120v-lasers.md`. Of the units here, the YLR-AC models already take
100–240 V (§6).

## 1. Short answer

1. **L1's own unit may still be for sale.** On eBay, L1 ended on Dec 6 because "the item is no longer available". At
   15:37 UTC OCO Industrial's own store still showed the same unit (SKU M6860) as **"1 in stock · ready to ship" at
   $2,099.99**, with a 30-day guarantee from delivery (unchanged when I read it again at 16:24 and 16:58). Aucto, which carries
   OCO's stock, showed the same.
   **Phone OCO first.** `process/` and `control/` were worked out for this unit, and it costs a sixth of the next good
   option.
2. **If it's gone, the best fit is Laser Resale's IPG YLR-500-AC-Y11** (item 7622; made 2018; $14,000; San Francisco
   area).
   - It is single-mode and **air-cooled**, so it needs no chiller, and it takes 100–240 V.
   - The broker offers a video of it running, but no warranty.
   - It needs a collimator that takes its HLC-8 fiber plug.
   - Its control wiring moves to the YLR-AC's interface connector.
3. **Third is a second YLR-400-SM-EOS** (the same model as L1). It is in Houston at $3,995 or Best Offer, from a seller
   with 26,196 ratings since 1999, with 14-day returns.
   - Its label reads Made in Germany, Apr 2016, 1/N/PE 200–240 VAC 10 A.
   - **No delivery fiber shows in its photos.** If the fiber has been cut, only IPG can fit a new one, so ask before
     buying.
4. **The cheapest unit with its fiber attached is a YLR-400-WC.** A Tennessee surplus dealer on eBay has three (2017,
   2019, 2020) at $4,500 or Best Offer each. The 2020 unit's label reads Made in Germany, 200–240 V 1-phase,
   1,600 VA. It ranks last of the eight (§3):
   - no returns;
   - a dealer on eBay since August 2025, with 78 ratings;
   - nothing yet shows that it lases.

   A power-on video and the fiber end's part number would move it up.
5. **The YLR-400-SM-EOS is probably water-cooled.** The Houston unit's label panel has water in and out at 3.5 bar.
   Surplus Record's text for OCO's other YLR-400-SM-EOS (M6861) says "designed for water-cooled operation". So plan the
   chiller (L10) and its 120 V circuit C for L1 too. `control/README.md` §3 lists circuit C as "only if water-cooled".
   Of the units ranked here, only the two YLR-500-ACs (ranks 2 and 5) are air-cooled, and rank 5 is sold as is, with
   no returns.
6. **Every other eBay part in `parts.csv` is still listed, at the same price** (MON5 is $2.56 lower). L4 was revised
   today at the same price.
   - **L5b's seller is weak:** 97.9 % positive, and on eBay since 2022. The two best alternatives are in §5.2.
   - **G5's backup is now better backed:** the Teledyne 3190 already in G5's notes is $779 or Best Offer, and now lists
     a 2-year warranty and 60-day returns.

   Of the new-part rows:
   - **MON1's HQ camera (C/CS mount) is out of stock everywhere I read.** DigiKey gives a 26-week factory lead time.
     The M12 version is in stock at about $50 (§5.2).
   - **S5's key (D4DS-K1) is now in stock**, so its 15-week lead time no longer matters.
   - **C5 can cost less than half as much:** Mean Well's own SDR-240-24 is $94.20 at Mouser, against $209 for the
     Antaira unit on the row.
   - The PicoScope 4824A is unchanged at US$2,999 and in stock.
7. **Power:** nobody has posted floor-plan photos in the thread, so I haven't placed the machine. §6 gives the outlet
   each candidate needs, and `day0/README.md` §3 has a note that points here.

## 2. What the laser has to do, and the ranking scheme

| Need | Value | Where it comes from |
|---|---|---|
| Wavelength, mode | 1070 ± 10 nm, CW, modulated to ≥ 5 kHz (the gate takes ≤ 50 kHz) | the LINOS lens and the hurrySCAN 25 are coated for 1064 nm (`process/README.md` §1.1); `control/README.md` §5 |
| Power | 400–500 W (the process window is computed at ≤ 400 W) | `process/README.md` round 2 |
| Beam quality | single mode, M² ≤ 1.1 | the 76 µm spot (below) |
| Collimated beam | 5 mm. 7.5 mm works but narrows the AlSi10Mg window to a thin band | `process/README.md` §1.2 |
| Control | RS-232 (EMON, EMOFF, STA) or analog 1–10 V; gate 5–24 V; two potential-free interlock loops; back-reflection status (STA bit 3) | `control/README.md` §5 |
| Mains | 200–240 V 1-phase ≤ 10 A (circuit A) or 120 V | `control/README.md` §3, `day0/README.md` §3 |
| Cooling | air preferred; water needs a chiller and circuit C | `control/README.md` §3 |
| Maker | IPG, SPI/TRUMPF, nLIGHT or Coherent; not PRC-made | the request |

**How the beam path constrains it.** The 5 mm beam through the LINOS f = 254.4 mm lens gives a 76 µm spot (1/e², M² 1.1)
with a 3.9 mm Rayleigh range. A 7.5 mm beam gives 51 µm and 1.7 mm, and a 10 mm beam about 38 µm and 1.0 mm, both outside
the window round 2 chose. The hurrySCAN 25 has 25 mm mirrors (the 10 mm head is the hurrySCAN 10). Its entrance aperture
(Ø18) and input turret (Ø16) are CAD estimates. Any collimated beam up to about 10 mm clears them, so the process window
sets the beam diameter, not the head. The head is rated to 1500 W at 1064 nm, so 500 W is within its rating. Run a
500 W laser at ≤ 400 W (80 %) so that the window and cover-slide irradiance in `process/README.md` R3.1 still hold.

**Ranking scheme.** Every unit must first pass all of these gates:
- a 1070 nm CW fiber laser from an established maker;
- 400–500 W;
- single-mode by the maker's specification for that model;
- not PRC-made by its label or listing;
- listed today with a readable price, by a seller who ships to the US.

Each unit that passes then scores 0–2 on each of seven criteria, 14 at most. Ties go to the lower total cost.

| Criterion | 2 | 1 | 0 |
|---|---|---|---|
| Delivery end | fiber and IPG/SPI collimator shown, intact | fiber shown but its end unknown, or a connector (HLC-8, QBH) that needs a collimator | no fiber shown, fiber cut, or not stated |
| Evidence that it lases | hours, a test record, or a video offered | "removed working", "tested" | nothing, "power-on tested" only, or "as is" |
| Recourse | ≥ 30-day returns or a warranty | 14-day returns, or warranty terms unclear | no returns |
| Seller | a broker with a track record, or ≥ 5,000 ratings over ≥ 10 years at ≥ 99 % | ≥ 1,000 ratings or ≥ 5 years | less |
| Cooling | air | water | - |
| Mains (label or maker's spec) | 100–240 V, or 200–240 V 1-phase ≤ 10 A | unknown, or > 10 A | 3-phase |
| Cost with known extras | ≤ $6,000 | ≤ $18,000 | more |

"Known extras" are $500 for LTL freight to Provo, $1,500 for a chiller if the laser is water-cooled (L10's high end), and
any shipping or import charge the listing shows. Neither the freight nor the chiller figure was quoted; both are allowances.
For scale, a used, tested Thermo NESLAB ThermoFlex 1400 (US-made, 115 V, 1.4 kW of cooling) is $1,596 OBO plus $495
freight, with 30-day returns ([eBay 198793275355](https://www.ebay.com/itm/198793275355), 16:29 UTC). That is about $600
over the chiller allowance. It would move only rank 3 across a cost band, to 8, and rank 3 would still stay third (§3). Nobody on eBay listed an HLC-8 collimator (the
receiver that rank 2 needs); the HLC-8 hits were feeding fibers and protective caps.

## 3. Laser candidates, ranked

Prices are the asking prices as read. "OBO" means "or Best Offer".

| Rank | Unit | Asking price | Where; seller | Delivery end | Cooling; mains | Recourse | Score | What FT-1 would change | Read (UTC) |
|---:|---|---|---|---|---|---|---:|---|---|
| 1 | **IPG YLR-400-SM-EOS (L1 itself, OCO SKU M6860)**, made Feb 2015, 19 in. rack chassis, IPG warranty seals in place | **$2,099.99**; OBO via "Request a Quote / Make an Offer" | El Paso TX, LTL freight. OCO Industrial, "industrial surplus since 1986", whose warehouse is open to visitors. eBay listing ended Dec 6; [OCO store](https://ocoindustrial.com/ipg-laser-ylr-400-sm-eos-single-mode-fiber-laser-400w-m6860) and [Aucto](https://www.aucto.com/marketplace/bid/ipg-laser-ylr-400-sm-eos-lab-lasers-photonics-400w-power-1070nm-wavelength/177b1c38-7609-442d-9755-f49a27a305f7) list it | fiber and collimator in the eBay photos (2026-11-27) | probably water (ask); 220 V 1-phase (store), 200–240 V 10 A (label) | 30-day guarantee from delivery, with an RMA | **11** | none: the beam path and `ftctl` were worked out for it. Add the chiller (L10) and circuit C if it is water-cooled | 15:37, 16:58 |
| 2 | **IPG YLR-500-AC-Y11**, made 2018, "very good condition"; 6U rack, internal pulse generator (1 Hz–5 kHz) | **$14,000** (new price given as $29,310) | San Francisco area. [Laser Resale item 7622](https://www.laserresale.com/?fa=app.view&it=7622), a broker listing since at least 2009 | "Output beam fiber optic cable with beam delivery", **HLC-8 connector** | **air**; 100–240 V, 1.6 kW (maker's spec, via GoPhotonics) | of the page's "included extras", only "Demonstratable" is ticked: no warranty, and returns aren't stated | **10** | **a collimator that takes the HLC-8 plug**, with a 5 mm beam (IPG makes them; no price read). **Control wiring**: the YLR-AC's interface connector replaces the EOS unit's separate INTERLOCK, MODULATION and ANALOG connectors; `hw/ipg.py`'s RS-232 commands are common to the YLR family, but check them on arrival (`control/README.md` §5). Cap the power at 400 W in `ftctl`. 50 kg, 6U: bench space. No chiller, no circuit C | 15:39, 16:58 |
| 3 | **IPG YLR-400-SM-EOS**, label: Made in Germany, Apr 2016, 1/N/PE 200–240 VAC 10 A; connectors INTERLOCK, MODULATION, RS-232, ANALOG CONTROL; water in/out, 3.5 bar | **$3,995 OBO** | Houston TX, freight. [eBay 387576560381](https://www.ebay.com/itm/387576560381); seller texasmetalworking, 26,196 ratings, 100 %, on eBay since 1999; "removed working from a large shop" | **no fiber in the photos** | water; 200–240 V 10 A (label) | 14-day returns, buyer pays return shipping | **9** | if its fiber is intact: none beyond L1's, since it is the same model with the same connectors. If the fiber is cut: IPG has to fit a new fiber and collimator (price and lead time unknown) | 15:54, 16:58 |
| 4 | **SPI redPOWER R4 (SP-400C-0005)**, made 2009, "New or Like New"; single mode (M² < 1.1, TEM00), 400 W CW or modulated to 100 kHz; **220 h system, 34 h emission**; comes with a Dell netbook running SPI's control GUI | **$32,725** (new price given as $62,390) | Germany. [Laser Resale item 6252](https://www.laserresale.com/?fa=app.view&it=6252) | **10 m fiber with a 5 mm collimator** | water; 240 VAC (phase and current not stated) | no warranty ticked (only "Demonstratable") | **8** | the 5 mm collimator matches the beam path. **An SPI backend for `ftctl`** and wiring to SPI's interface connector, as rank 7. Chiller. Shipping from Germany and import duty on top | 15:38 |
| 5 | **IPG YLR-500-AC**, "power on tested, not functional tested. selling as it is"; origin given as United States | **$4,999.90** + about $1,950 shipping (C$2,812) + import duties | Seoul, South Korea. [eBay 226548728754](https://www.ebay.com/itm/226548728754); IndustrialPartsShop, 10,790 ratings, 100 %, since 2012 | not checked | air; 100–240 V, 1.6 kW (maker's spec) | no returns | **7** | as rank 2: HLC-8 or other collimator (ask), control wiring | 15:43 |
| 6 | **IPG YLR-500-WC**, "Industrial Optical Ethernet Interface"; no label in the photos | **$1,300 OBO** | Vallejo CA. [eBay 397901546949](https://www.ebay.com/itm/397901546949); a seller with 86 ratings, 100 %, on eBay since 2016 | fiber leaves the back panel; end not shown | water; not read | no returns | **6** | collimator unknown; control wiring to the YLR's interface connector; chiller | 15:54 |
| 7 | **SPI SP-400C-W-S6-A-A** ("400 W redPOWER HS"), made Oct 2010, refurbished by SPI in 2012, **< 10 h**, unused since | **$19,950** (new price given as $37,000) | Minneapolis. [Laser Resale item 5974](https://www.laserresale.com/?fa=app.view&it=5974) | not stated ("key and original box") | water; not read | no warranty ticked under the page's included extras (only "Demonstratable"); the text's "about 6 months of warranty left" dates from 2012 | **6** | **an SPI backend for `ftctl`**: SPI's interface and serial commands are not IPG's. Control wiring to SPI's interface connector. Chiller | 15:38 |
| 8 | **IPG YLR-400-WC**, three units: 2020 ([eBay 366807456317](https://www.ebay.com/itm/366807456317): label Made in Germany, Mar 2020, 200–240 VAC 1-phase, 1,600 VA; laser label "max average output power 500 W CW"), [366807457643](https://www.ebay.com/itm/366807457643) and [366807460019](https://www.ebay.com/itm/366807460019) (2017 and 2019 in earlier titles). The 2020 listing's item specifics say "Country of Origin: China", but its label reads Made in Germany | **$4,500 OBO each** | Springfield TN, freight or local pickup. LamonSurplusEquipment, 78 ratings, 100 %, on eBay since Aug 2025 | yellow armored fiber attached, ending in a capped cylindrical head (ask for its part number) | water; 200–240 V 1-phase, 1,600 VA (label; about 7.7 A at 208 V) | no returns | **5** | collimator unknown; control wiring to the YLR's interface connector; chiller. With a power-on video it would score 7 | 15:49 |

**Scores by criterion** (§2's scale, 0–2 each). Cost is the asking price plus the known extras.

| Rank | Delivery end | Evidence that it lases | Recourse | Seller | Cooling | Mains | Cost with extras | Total |
|---:|---|---|---|---|---|---|---|---:|
| 1 | 2: fiber and collimator shown | 0: nothing stated | 2: 30-day guarantee | 2: surplus dealer since 1986 | 1: probably water (2 if air) | 2: 200–240 V 10 A | 2: about $4,100 | **11** |
| 2 | 1: HLC-8 plug | 2: video offered | 0: none stated | 2: broker | 2: air | 2: 100–240 V | 1: about $14,500 | **10** |
| 3 | 0: no fiber shown | 1: "removed working" | 1: 14-day returns | 2: 26,196 ratings since 1999 | 1: water | 2: 200–240 V 10 A | 2: about $6,000 | **9** |
| 4 | 2: fiber and 5 mm collimator | 2: 34 h emission | 0: none stated | 2: broker | 1: water | 1: current not stated | 0: about $34,500 + import | **8** |
| 5 | 0: not checked | 0: "power on tested" only | 0: no returns | 2: 10,790 ratings since 2012 | 2: air | 2: 100–240 V | 1: about $7,000 + duties | **7** |
| 6 | 1: fiber, end not shown | 0: nothing stated | 0: no returns | 1: since 2016 | 1: water | 1: not read | 2: about $3,500 | **6** |
| 7 | 0: not stated | 2: < 10 h | 0: none stated | 2: broker | 1: water | 1: not read | 0: about $22,000 | **6** |
| 8 | 1: fiber, end capped | 0: nothing stated | 0: no returns | 0: 78 ratings, since 2025 | 1: water | 2: 1,600 VA at 200–240 V | 1: about $6,500 | **5** |

Ranks 6 and 7 tie on 6 and go in cost order. Rank 3 is $5,995 with the allowances, $5 inside the ≤ $6,000 band;
any real freight quote above $500 drops it to 8, level with rank 4, and it would still rank above rank 4 on cost.

**Listing details** (the fields the request asked for that the table above doesn't show). Back-reflection protection
isn't stated for any unit. Ask the maker with each serial number (§7).

| Rank | Listed or revised | Photos of this unit | Country of manufacture | Hours, test record |
|---:|---|---|---|---|
| 1 | eBay listing ended Dec 6; OCO's store shows no date | yes: the unit, its coiled fiber and collimator, a patent label | not recorded (the label read on 2026-11-27 gave the date and supply only) | not stated; "Unit in mint condition", IPG warranty seals in place |
| 2 | not shown | yes: the unit with its fiber | not stated | not stated (the hours field reads "San Francisco area"); a video offered |
| 3 | not shown | yes: the unit, its label and its connector panel | Germany (label) | not stated; "removed working from a large shop" |
| 4 | not shown | yes: the unit, the collimator, the model label | not stated; the unit is in Germany now | 220 h system, 34 h emission |
| 5 | revised May 3, 2026 | 17 photos, not checked | "United States" (item specifics) | not stated; "power on tested, not functional tested" |
| 6 | revised Dec 6, 2026 | yes: the unit; no label | not shown | not stated |
| 7 | not shown | the crate and the unit | not stated | < 10 h |
| 8 | revised Dec 1, 2026 (relisted after the Nov 19 auctions ended unsold) | yes: the 2020 unit, its label and its fiber | Germany (the 2020 unit's label) | not stated |

Screenshots of the top three listings, cropped to the listing:
[1, OCO M6860](img/2026-12-11-laser-1-oco-m6860.png) ·
[2, Laser Resale 7622](img/2026-12-11-laser-2-laserresale-7622.png) ·
[3, eBay 387576560381](img/2026-12-11-laser-3-ebay-387576560381.png).

**Why the top pick fits.**
- **Beam path:** `process/README.md` was computed for exactly this laser: a 5 mm collimated beam, M² < 1.1, 1070 nm.
  That gives the 76 µm spot and 3.9 mm Rayleigh range through the LINOS lens, the clearances of the head's Ø18 entrance
  and Ø16 turret (R3.1), and the window and slide irradiance at 400 W.
- **Control:** `control/README.md` §5 lists its INTERLOCK, MODULATION INPUT and RESET connectors, and `ftctl`'s
  `hw/ipg.py` speaks its RS-232 commands.
- **Mains:** its label (200–240 V, 10 A) is what circuit A was sized for.

Nothing in the CAD, the process numbers or the control code changes. The open questions are the same as on 2026-11-27,
plus cooling: the fiber end, hours, which connectors carry analog power, and back-reflection protection (ask IPG, with
the serial number).

**Not ranked, with the reason:**

| Unit | Price as read | Why not ranked | Read (UTC) |
|---|---|---|---|
| OCO's other YLR-400-SM-EOS, SKU [M6861](https://ocoindustrial.com/ipg-laser-ylr-400-sm-eos-single-mode-fiber-laser-400w-m6861) (also on Surplus Record via Aucto, "M2 under 1.05", "2 available") | $1,299.99, "2 in stock" | Equipt's copy of the listing says "**Laser cable was cut**". It would need IPG to fit a new fiber | 15:37–15:39 |
| New IPG YLR-400-WC-Y14 with a P30-001214 collimator, "built in December of 2021", Maverick Industrial Sales, Baroda MI ([Machinio](https://www.machinio.com/listings/118872871-ipg-ylr-400-wc-y14-400w-1070nm-cw-fiber-laser-p30-001214-collimator-in-baroda-mi)) | $20,900 | Machinio still lists it, but Maverick's own page returns 404, "This product sold or moved to another page". If Maverick confirms it's available, it scores 7 on what Machinio shows (fiber and IPG collimator 2, nothing on testing 0, no returns or warranty stated 0, an established dealer 2, water 1, 200–240 V 2, $22,900 with a chiller and freight 0) and ranks sixth. With 30-day returns or a warranty it scores 9 and ranks fourth, behind rank 3 on cost | 15:38, 15:42 |
| SPI SP-400C, "new – open box", 55 kg, Industrietec-Automation, Siek, Germany ([eBay 133838245614](https://www.ebay.com/itm/133838245614); 10,839 ratings, 99.9 %, since 2011; 14-day returns) | €12,500 OBO + €800 shipping | the listing's item specifics give the country of origin as China. Moved to the PRC file's scope; ask for the label | 15:49 |
| SPI redPOWER PRISM SP-0500-M-W-020-05-PIQ-010-001-000, "new, no original box", Luban, Poland ([eBay 276466602214](https://www.ebay.com/itm/276466602214); 1,571 ratings, 100 %, since 2016; 30-day returns) | €5,999 OBO, free delivery | not confirmed single-mode: the "020" in the part number looks like a 20 µm fiber. Ask SPI/TRUMPF what the code means | 15:44 |
| IPG YLR-500-SM "module", 360ODER (Shopify store; location not given) | $5,445 | "Price and availability subject to confirmation"; no photos of a unit; seller unknown | 15:48 |
| Five YLR-500-WC listed from Shenzhen, Guangdong and Hong Kong (eBay 147623540855, 358609950640, 366688661245, 396107965411, 405373075471) | $5,999–7,370 | sellers in the PRC: the PRC file's scope | 15:43–15:45 |
| IPG YLR-300-AC (Seoul, IndustrialPartsShop) | $2,999.90 | 300 W | 15:43 |
| IPG YLR-200-SM-EOS (Sharjah, UAE) | $9,500 OBO | 200 W | 15:45 |
| nLIGHT 500 W CW fiber laser, new (Laser Lab Source) | not listed | 1080 nm, and there is no price to rank | 15:39 |
| SPI SP-500C-0002-001, 2013, "New or Like New", **< 2 h** ("startup and verification only"), 10 m cable with an SPI QBH connector, water-cooled, 220 VAC 1-phase, Texas ([Laser Resale 7064](https://www.laserresale.com/?fa=app.view&it=7064)) | $17,500 (new price given as $46,600) | beam quality not stated, and a QBH connector usually means a multimode fiber; ask. If it is single-mode it scores 7: no warranty is ticked, and it needs a collimator | 16:23 |
| SPI SP-500C-W-RS-K-06-LKQ, July 2016, 45 h, water-cooled, 220 VAC 1-phase, Czech Republic ([Laser Resale 7027](https://www.laserresale.com/?fa=app.view&it=7027)) | $19,900 | beam quality not stated; in the EU; over the cost bands | 16:23 |
| TRUMPF TruFiber 500, 2016, 330 kg, Zielona Góra, Poland ([used-machines.com A234-12365](https://www.used-machines.com/trumpf-trufiber+500/gm-234-12365)) | €11,500 ONO plus VAT | beam quality not stated; TRUMPF's single-mode 500 W model is the TruFiber 500 P, and this listing doesn't say P | 16:23 |
| JK Lasers JK400FL (400 W, GSI/JK, later SPI/TRUMPF): SemiStar's page; a Troostwijk auction lot | no price ("contact us"); the auction lot returns 404 | nothing to rank | 16:24 |
| IPG YLR-500-WC, "Fiber laser, 500W", with a D25-F50 WC collimator, on CAE's marketplace ([#293747895](https://caeonline.com/buy/lasers/ipg-photonics-ylr-500-wc/293747895)) | "Request price" | no price, no location, beam quality not stated. Its collimator is a part number to ask IPG about | 16:35 |

**Fallbacks.** L1b, the YLR-200-SM-EOS backup (200 W), is still listed at $2,450 (§5). A new IPG unit is the slowest
route; I read no quote today.

## 4. Sold and ended prices (for an offer)

| What | Price | When | Source |
|---|---|---|---|
| New IPG YLR-400-AC "with fiber, manual and crate" | **sold at $4,950** | Fri Oct 30 | eBay (sold page, reached from Bing) |
| IPG YLR-400-AC module "with 6 months warranty" | ended at C$4,396 | Mon Nov 18 (year not shown) | eBay |
| YLR-400-WC, 2017 and 2019, auction | ended unsold, relisted | Nov 19 | eBay 800908040171, 800908040174 (the Tennessee dealer's units) |
| YLR-400-WC 2017 / 2018 on Equipt, MMC Contracting, Tennessee | $8,995 / $9,495 | listed | Equipt (likely the same stock as rank 8, at twice the eBay price) |
| L1 itself (OCO M6860) | ended "no longer available" at $2,099.99 OBO | Dec 6 | eBay 287712672728 |
| IPG YLR-400-SM-EOS, "400W Single Mode Ytterbium Fiber Laser Module" | ended at $2,750 (the page doesn't say whether it sold) | Wed Aug 26 | [eBay 406909144366](https://www.ebay.com/itm/406909144366), read at 16:35 |

eBay's sold-listings search asks for a sign-in, so these are the sold and ended pages that search engines surfaced, not
a full sold history.

## 5. Every listed part, re-checked

The rows below are from `parts.csv` on `claude/desktop-lpbf-fast-track`. The eBay rows were read on ebay.ca by item
number, because ebay.com item pages returned "Something went wrong on our end". The prices are in US dollars, as the
pages showed them. "Same" means the same as the row's previous read.

### 5.1 Status

| ID | Part | Listing as read | Change | Read (UTC) |
|---|---|---|---|---|
| L1 | IPG YLR-400-SM-EOS, OCO M6860 | eBay: ended Dec 6. OCO store and Aucto: $2,099.99, "1 in stock · ready to ship" | ended on eBay | 15:37, 15:40, 16:24, 16:58 |
| L1b | IPG YLR-200-SM-EOS, Procom11, Houston | $2,450.00, "Refurbished by the original Manufacturer"; 30-day returns; 202 ratings, 100 %, since 2011 | same | 15:41 |
| L2 | IPG P30-001277 collimator, TEMPEST SUPPLY, Minneapolis | $495.00 OBO, free delivery, 30-day returns; 8,165 ratings, 100 %, since 2003 | same | 15:41 |
| L3 | SCANLAB hurrySCAN 25, CDN Systems, Leander TX | $1,286.29 OBO + $53.73 UPS Ground; 30-day returns; 93,180 ratings, 99.9 %, since 1999 | same | 15:36 |
| L4 | LINOS F-Theta-Ronar 4401-288-000-20, Maverick Industrial Sales | $539.99 OBO, free delivery, 30-day returns (seller pays), "30-day warranty"; revised Dec 11 | same | 15:41 |
| L5 | SCANLAB RTC5 PCIe, CDN Systems | $1,499.99 OBO + $20.56; last item | same | 15:41 |
| L5b | SCANLAB RTC4 PCIe, theGrandHub, Sacramento | $400.00 + $8.80; 30-day returns; 5,386 ratings, **97.9 %**, since Jun 2022 | same; weak seller | 15:41 |
| L8 | Edmund 38-990 window (FT-1V only) | $295.00 each (1–5); stock shows "CONTACT US" on the US and UK sites. The row's URL was Edmund's home page; it now points to the product | in stock on 11-25; now "CONTACT US" | 16:54 |
| L8b | Edmund Ø100 × 5 mm window (UK site) | £724.00 each (1–5) | same | 15:33 |
| L9 | EKSMA 990-0820 beam dump | $376, "Out of stock" | same | 15:33 |
| C1 | Dell Pro Tower QCT1250 (the "Dell tower"; named on PR 364's branch) | [dell.com](https://www.dell.com/en-us/shop/desktop-computers/spd/dellprotowerqct1250): "Dell Price $1,010.00" (Core i5-14500, Windows 11 Pro, 8 GB, 256 GB SSD), "Get it free by Wednesday, Jan 6" to 84601; Core i7-14700, 32 GB, 1 TB at $2,482.00 by Dec 16. The Pro Tower has "three PCIe slots" | first read; $10 over the row's $1,000 high | 16:23 |
| C3 | MCC 134 and MCC 118/128 HATs, Digilent | MCC 134 $153.00; MCC 118/128 $102.00–199.00; stock not shown | same | 15:33 |
| C4 | Phoenix Contact 2966171 relay, DigiKey | $16.61, 12,508 in stock (DigiKey's listing as TrustedParts.com relays it; digikey.com showed a bot check, §8) | same | 16:46 |
| C5 | Antaira SDR-240-24, DigiKey marketplace | not re-read (bot check). Mean Well's own SDR-240-24 is $94.20 at Mouser, 2,744 in stock (TrustedParts.com) | cheaper part found (§5.2) | 16:47 |
| S5 | Omron D4NS-2CF and D4DS-K1 key, DigiKey | $96.91, 354 in stock; key $13.93, **68 in stock** (TrustedParts.com) | the key is now in stock | 16:46 |
| S6 | Sensata Airpax 67L075, DigiKey | $8.11, 1,361 in stock (TrustedParts.com) | same | 16:47 |
| MON1 | Raspberry Pi HQ Camera SC1220 (C/CS mount), DigiKey | $50.00, **out of stock, factory lead time 26 weeks** (TrustedParts.com). Also out at PiShop.us ($55.00) and Adafruit; SparkFun $63.75 on backorder; Micro Center $55.99 in-store only, none in Utah | out of stock (§5.2) | 16:46–16:50 |
| M1, M1b, M1c, M1d, M2 | Zaber stages | $3,213 / $2,923 / $2,871 / $3,004 / $3,025, "Lead Time: 1-5 Days". Banner: "Due to holidays, Zaber's lead times may be longer than advertised until Jan 4, 2027" | same | 15:34–15:35 |
| M2b | Thorlabs MTS50/M-Z8 | $1,352.43, "Available Today" | same | 15:35 |
| E1 | Saginaw SCE-16EL1208SSLP, Solutions Direct | $694.24 (list $830.73); stock not stated | same | 15:35 |
| E2 | Ideal Vacuum cube frame P107540 | "Available Now", 19; $6,701.10, on sale at $6,030.99 | read | 15:36 |
| H1 | LulzBot 24 V 50 W heater | $20.00 | same | 15:36 |
| H2b | MEAN WELL HRP-600-24, TRC | $153.19, "143 in stock, ready to ship" | same | 15:36 |
| H4b | McMaster 8489K75 | $68.59, "Delivers Monday" | same | 15:36 |
| G1 | McMaster 78595A5 | $334.10, "Delivers Monday" | same | 15:36 |
| G1b | Dwyer RMC-104, Global Test Supply | $180.54 sale (regular $200.60), "1 to 2 Weeks" | same | 15:37 |
| G1c | Alicat MCR-100SLPM-D | $2,425.00 | same | 15:37 |
| G2b | Stoody cylinder catalog (PDF) | the PDF opened, but there was no text to read | - | 15:37 |
| G3b | Brennan fittings, Raptor Supplies | Raptor not read: Cloudflare check (§8). Motion lists the 3/4 in. tee N2603-12-12-12-SS at $251.27 (Raptor's was $293.78 on 2026-12-09) and the one-piece reducing tee N2603-12-08-08-SS, which Raptor only quoted on request, at $314.82; stock not clear | not re-read; Motion prices in the notes | 15:37, 16:53 |
| G5 | Alpha Omega Series 3000, SURPLUSASSETHOLDINGSINC, Galion OH | $650.00 OBO + $27.65; last item; 30-day returns; 14,399 ratings, 99.9 %, since 2000 | same | 15:42 |
| S2 | Thorlabs LG1 glasses | $217.47, "Available Today" | same | 15:38 |
| S3 | McMaster 6435T23 Class D extinguisher | $920.22, "Delivers Tuesday" | same | 15:38 |
| F1t | Speedy Metals | the site's banner: "our current estimated lead time is 2-3 business days" (burn plate 10–15) | the row had 1–2 business days, from the FAQ | 15:38 |
| F1e | wire EDM estimate (a blog page, not a listing) | - | - | 15:39 |
| P1 | Cleatech glovebox | $2,730.00 | same | 15:39 |
| MON1b | Computar M0814-MP2 | $164.00 sale (regular $250.00) | same | 15:39 |
| MON5 | PXR15 sensor, 125Spark, Guangzhou | $268.26 OBO, 10 available; free SpeedPAK; 14-day returns; 418 ratings, 99.8 %, since Dec 2025 | $2.56 lower | 15:42 |
| MON8 | PicoScope 4824A, Pico Technology | US$2,999, or US$3,135 with four probes; "In stock. Available for despatch", "Shipped from Texas". The price shows only after the page's currency is set to US Dollar and 8 channels are picked | same | 15:39, 16:44 |

### 5.2 Alternatives for the weak or changed rows

**L5b, the RTC4 PCIe card.** Its seller has 97.9 % positive ratings and has been on eBay since 2022. Two Shenzhen
listings use the same title word for word, so the card may come from the same source. `control/README.md` §6 rules out
L5 as a drop-in: the RTC5 needs SCANLAB's XY2-100 converter, which nobody lists. The two best alternatives are:

| | Listing | Price | Terms | Note |
|---|---|---|---|---|
| 1 | "One used SCANLAB AG 2014 RTC4", [eBay 262895422259](https://www.ebay.com/itm/262895422259), a Shenzhen seller with 10,219 ratings, 100 %, since 2011 | $709.97 OBO + $30 | 30-day returns, buyer pays | the title doesn't say PCIe: ask, with a photo of the board's label. Ships from China; Dec 21–29 to 84602 |
| 2 | "Telesis / SCANlab RTC4 PCI-Express Control Board Type 804503 PN 129199", [eBay 297668755236](https://www.ebay.com/itm/297668755236), Advance Industrial Store Canada, 3,411 ratings, 100 %, since 2009 | C$1,623 (about $1,150), "New" | no returns; **does not ship to the US** | ask whether they will ship to the US |

Not an alternative: DailyMart_Store's "Used & Tested SCANLAB RTC4 V1.1" ($605.50 OBO, 60-day returns) is a **PCI** card.
The Dell Pro Tower's slots are PCIe ("three PCIe slots" on Dell's page), so it can't take a PCI card. The fallback stays the Teensy XY2-100 controller (`control/README.md` §6).

**G5, the trace O₂ analyzer.** The listing is unchanged. The backup already named in G5's notes,
[eBay 267812014705](https://www.ebay.com/itm/267812014705), is still listed. It is a Teledyne 3190 (100–240 VAC,
4–20 mA, used) from 4D Controls in Denver, at $779.00 OBO with free delivery. It now lists a **2-year warranty** and
60-day returns, seller pays, and the seller has 1,241 ratings, 99.8 %, since 2011. Check its range against
`control/README.md` finding 2 before switching.

**MON5, acoustic emission.** The PXR15 is PRC-made, so the PRC file covers it. The non-PRC route is a used MISTRAS/PAC
R15α with a PAC 1220A preamp:
- R15α: [eBay 406195794085](https://www.ebay.com/itm/406195794085), $899 OBO, 60-day returns;
  [eBay 366851334608](https://www.ebay.com/itm/366851334608), $800, 14-day returns. Both ship from Shenzhen, from sellers
  on eBay since 2025–2026.
- 1220A preamp: [eBay 265784120409](https://www.ebay.com/itm/265784120409), $169, no returns, from SILOSURPLUS in Simi
  Valley CA (9,960 ratings, 99.9 %).

A new R15α from MISTRAS would need a quote; no price is published.

**MON1, the layer camera.** The C/CS-mount HQ Camera (SC1220) is out of stock at every store read, as on 2026-11-28.
The two best alternatives:
1. **The same sensor in the M12 version, in stock:** Raspberry Pi HQ Camera M12 (SC0870), $50.00 at
   [PiShop.us](https://www.pishop.us/product/raspberry-pi-hq-camera-m12/) and $53.95 at
   [CanaKit](https://www.canakit.com/raspberry-pi-hq-camera-m12.html), both "In Stock". It takes an M12 lens in place
   of the 16 mm C-mount lens, so check the FESH1000 filter's mount in the CAD's MON1 before ordering (I didn't change
   the CAD).
2. **The same part on backorder:** SparkFun SEN-16760, $63.75, "Backorder"
   ([SparkFun](https://www.sparkfun.com/raspberry-pi-hq-camera-module.html)), or DigiKey at $50.00 with its 26-week
   factory lead time. Neither page gives a restock date.

Arducam's IMX477 C-mount board (B0242) would be a third option, but arducam.com showed a Cloudflare check (§8).

**C5, the 24 V DIN-rail supply.** The row's Antaira SDR-240-24 ($209.00, DigiKey marketplace) was chosen because
DigiKey had no Mean Well SDR-240-24. TrustedParts.com shows Mean Well's own SDR-240-24 at **Mouser for $94.20,
2,744 in stock** (709-SDR240-24), and at Newark for $109.85, 89 in stock. Both are authorized distributors, but I
read them only through TrustedParts, because mouser.com and newark.com showed bot checks.

**L3 and L4 alternatives** (the sellers are strong, so for comparison only):
- L3, the hurrySCAN 25:
  - Next Day Automation, $1,200 OBO, 30-day returns, 50,893 ratings ([eBay 403846449609](https://www.ebay.com/itm/403846449609));
  - Motion Constrained, $1,571.87 OBO, 4 available ([eBay 178238338055](https://www.ebay.com/itm/178238338055)).
- L4, the LINOS f = 254 mm lens:
  - sturner2000, $299.99 OBO, 30-day returns, 5,145 ratings ([eBay 267580930595](https://www.ebay.com/itm/267580930595));
  - new, the Edmund #15-182 254 mm 1064 nm f-theta, $856.95, clearance, "2 In Stock".

## 6. Power: which outlet each candidate needs

No floor-plan photos have been posted in PR 294 (checked at 16:28 and 16:59 UTC), so the machine isn't placed. The room's circuits
are in [`../day0/cb154-facility.md`](../day0/cb154-facility.md) (from R4939's electrical sheet). In short, no
208/240 V circuit was planned for a laser, but the atomizer's heat-exchanger circuit (two-pole, **1PA-3,5**, with a
Type F receptacle) may be unused, because the heat exchanger plugs into the atomizer.

| Candidate | Supply (label or maker) | Laser outlet | Other circuits |
|---|---|---|---|
| YLR-400-SM-EOS (ranks 1 and 3) | 1/N/PE 200–240 V, 10 A; IEC inlet | **circuit A**: 208/240 V two-pole, 15 A, breaker ≤ 20 A. If 1PA-3,5 is free, it could serve once Facilities confirms its breaker and fits a receptacle that matches the laser's cord (`cb154-facility.md` option 1) | B (120 V 20 A, the rest of the machine). C (120 V 15–20 A) for the chiller, since this model looks water-cooled |
| YLR-500-AC (ranks 2 and 5) | 100–240 V, 1.6 kW | circuit A at 208/240 V (about 8 A), **or** a dedicated 120 V 20 A circuit (about 13–14 A; within the 16 A continuous limit) like the NEMA 5-20 circuits R4939 planned, if one is free | B only. Air-cooled: no chiller, no C |
| SPI redPOWER R4 and SP-400C (ranks 4 and 7) | R4: 240 VAC, phase and current not stated; SP-400C: not read | circuit A if the label confirms 1-phase ≤ 10 A; ask | B and C (water-cooled) |
| YLR-500-WC, YLR-400-WC (ranks 6 and 8) | 200–240 V 1-phase, 1,600 VA (YLR-400-WC label) | circuit A (about 7.7 A at 208 V) | B and C (water-cooled) |
| YLR-400-AC (the sold reference in §4) | 100–240 V, 1.3 kW | circuit A, or a 120 V 15–20 A circuit | B only |

`day0/README.md` §3 now has a short note pointing here. Measure the 1PA-3,5 receptacle and the wall space next to it
before ordering either the laser or the circuit.

## 7. Questions for sellers (for Sterling; none were sent)

**OCO Industrial, SKU M6860 (rank 1):**
1. Is M6860 still available? eBay ended its listing on Dec 6 as "no longer available", but your store and Aucto showed
   "1 in stock" on Dec 11.
2. Is the delivery fiber intact, how long is it, and which IPG collimator ends it (part number, beam diameter)?
3. Is it water-cooled? If so, what flow, temperature and pressure does it need?
4. Hours (RS-232 `RET`) and any test record. Could you power it up and show emission into a dump or power meter, on
   video? The store says "we can walk out and take a look".
5. Which connectors does it have (INTERLOCK, MODULATION INPUT, RESET, RS-232, analog), and what is the serial number?
   IPG can then answer about back-reflection protection.
6. A crated LTL freight quote to Provo, UT 84602, with a liftgate. Does the 30-day guarantee cover a unit that won't
   lase?

**Laser Resale, item 7622 (rank 2):**
1. What ends the fiber: an HLC-8 plug only, or a collimator too (part number, beam diameter)? How long is the fiber?
2. The page ticks only "Demonstratable" under included extras. Is any warranty or return possible, and is the manual
   available?
3. Hours, a video at full power into a power meter, and photos of the label and the rear interface.
4. Country of manufacture (label), and the interface (analog, modulation, interlock, RS-232 or Ethernet).
5. Crated freight to 84602, and the best price for a quick sale.

**Laser Resale, item 7064 (SPI SP-500C-0002-001, not ranked):** is it the single-mode version (M², fiber core)? What
does its QBH connector need on the head side, and is any warranty possible?

**Laser Resale, item 6252 (SPI redPOWER R4, rank 4, in Germany):**
1. Crated shipping to 84602 and the import duty.
2. The supply: is 240 VAC single-phase, and at what current?
3. Is any warranty possible? Only "Demonstratable" is ticked.

**texasmetalworking, eBay 387576560381 (rank 3):**
1. Is the delivery fiber still attached? None shows in the photos. If it was cut, where?
2. Hours, and how it was tested when it was removed.
3. A freight quote to 84602.

**LamonSurplusEquipment, the YLR-400-WC units (rank 8):**
1. For each unit: hours, the fiber's length, and the part number of its end.
2. A power-on video showing emission.
3. Would you accept a return if it doesn't lase? The listing says no returns.
4. Label photos for the 2017 and 2019 units.

**IndustrialPartsShop, eBay 226548728754 (YLR-500-AC, rank 5, Seoul):**
1. What ends the fiber (HLC-8 or a collimator), and how long is it?
2. "Power on tested": did it emit? A video into a power meter would settle it.
3. The total to 84602 with duties, and the label photo (date, supply, country).

**Seller of eBay 397901546949 (YLR-500-WC, rank 6, Vallejo):**
1. A photo of the label (model, date, supply, country), and the serial number.
2. What ends the fiber, how long is it, and is it intact?
3. Hours, and has it been run since it was removed? Would you take a return if it doesn't lase?
4. A freight quote to 84602.

**Laser Resale, item 5974 (SPI SP-400C-W, rank 7):**
1. Is the fiber attached, and what ends it (collimator part number, beam diameter)?
2. The supply (voltage, phase, current) and the chiller it needs.
3. Is any warranty possible? Only "Demonstratable" is ticked.

**Maverick Industrial Sales (YLR-400-WC-Y14 with a P30-001214 collimator, not ranked):** Machinio still lists it,
but your product page returns 404. Is it still available? If so, what returns or warranty come with it, and what is
the freight to 84602?

**CAE, marketplace item #293747895 (YLR-500-WC, not ranked):** the price and location, the label (date, supply,
country), and the beam quality or the fiber core of its D25-F50 WC collimator's fiber.

**theGrandHub, eBay 366737163447 (L5b):**
1. A photo of the board's SCANLAB label and serial. Is it the PCIe version?
2. Does the RTC4 software and driver package come with it?
3. How was it tested?

**Seller of eBay 262895422259 (L5b alternative 1):** is it the PCIe version? Please send a photo of the label.

**Advance Industrial Store Canada, eBay 297668755236 (L5b alternative 2):** will you ship to the US?

**IPG (not a seller), with each candidate's serial number:**
1. Back-reflection protection.
2. Service history.
3. The cost and lead time to fit a new fiber and collimator to a YLR-400-SM-EOS.
4. Whether its RS-232 command set matches the YLR-AC/WC's.
5. Whether the P30-001277 collimator already in the BOM (L2, $495 OBO on eBay; its listing gives no connector or beam
   size) takes rank 2's HLC-8 plug, and what beam diameter it gives. If it does, rank 2 needs no new collimator.

## 8. Sites that stopped me, and what wasn't read

| Site | What it showed | What I did |
|---|---|---|
| DigiKey | Cloudflare "Just a moment..." | one screenshot. At 16:46 I read C4, S5, S6 and MON1 through TrustedParts.com (ECIA's stock search), which shows DigiKey's part numbers, prices and stock without opening digikey.com. C5's Antaira listing is DigiKey-only, so it wasn't re-read |
| Mouser | "Access Denied" | one screenshot (16:45); left |
| Newark | "Access Denied (Error 403)": "our security software has identified something in this session" | one screenshot (16:45); left |
| arducam.com | Cloudflare "Just a moment..." | one screenshot (16:50); left |
| Raptor Supplies | Cloudflare "Just a moment..." | one screenshot; G3b's listing not re-read. Two of its Brennan tees read on motion.com instead (§5.1) |
| EquipNet | Cloudflare "Just a moment..." | one screenshot; left |
| ebay.com | "Something went wrong on our end" on every item page (an error, not a challenge) | read the same item numbers on ebay.ca. Its search hides US sellers who don't ship to Canada, so I found those through Google `site:ebay.com` searches |
| eBay sold listings | a sign-in page | didn't sign in; used the sold pages that search engines surfaced (§4) |
| DuckDuckGo | the search box didn't respond to clicks (no challenge) | used Bing instead |

No check was clicked or solved, and nothing was retried in a loop. The Pi only relayed traffic: nothing was installed or
written on it. `rig.sh stop` ran at 16:59.

**Searches run:**
- 21 on Google and Bing:
  - `"YLR-500-SM" used`;
  - `IPG 400W single mode fiber laser for sale`;
  - `"YLR-400" laser LabX`;
  - `SPI redPOWER 400W used`;
  - `"YLR-400-AC"`, `"YLR-400-WC"`, `"YLR-500-AC"` and `"YLR-500-WC"`, each for sale;
  - nLIGHT 500 W;
  - `site:ebay.com` for YLR-400, YLR-500 and redPOWER.
- 24 eBay searches, about 40 eBay item pages.
- Second pass (16:20–16:30): 14 more Google and Bing searches (TRUMPF TruFiber, Coherent, nLIGHT, JK400FL, SPI
  SP-500C, Exapro, `site:laserresale.com`, `site:ebay.com`), 5 eBay searches (JK400FL, TruFiber, SP-500C, single-mode
  400 W and 500 W), and Laser Resale's fiber-laser index. No new 400–500 W single-mode unit was listed with a price.
- Third pass (16:33–16:40):
  - 3 Bing searches for auction lots and surplus (BidSpotter, Proxibid, HiBid, `"YLR-400-SM" OR "YLR-500-SM"
    surplus`). They returned the auction sites' home pages and no lot for a 400–500 W fiber laser. Two leads came out:
    CAE's YLR-500-WC (no price; not ranked, §3) and an ended YLR-400-SM-EOS (§4).
  - Laser Resale's "Fiber Lasers" category, all 26 listings ("Show All"): none is a 400–500 W single-mode laser.
    The ranked Laser Resale units are filed under other categories and came from `site:laserresale.com` searches.
- Fourth pass, parts (16:44–16:55): the PicoScope page with its currency set to US Dollar; TrustedParts.com for C4,
  C5, S5, S6 and MON1; the HQ camera at Micro Center, Adafruit, PiShop.us, SparkFun and CanaKit; two Brennan tees on
  motion.com (G3b); Edmund's search for 38-990, US and UK (L8); 8 Bing searches.
- Fifth pass (16:57–16:59): five ebay.ca searches (IPG YLR-400, IPG YLR-500, IPG 400 W single-mode, SPI redPOWER,
  500 W single-mode 1070). No new 400–500 W CW single-mode listing; the new "500 W single-mode" items are pulsed
  laser cleaners. Then the top three listings once more: all unchanged.
- 4 LabX searches. Page 1 of each had no 400–500 W single-mode fiber laser. Of the 174 results for "fiber laser", I
  read the 22 in its "Lasers / Laser Systems" category on the third pass: none above 200 W.
- OCO Industrial, Aucto, Equipt, Surplus Record, Machinio, Artisan, Bid on Equipment, GovDeals, AllSurplus, Laser
  Resale, Laser Lab Source and Resell CNC.

## 9. Sources

- Listing pages as linked above, read 2026-12-11.
- Laser specifications:
  - IPG YLR-400-AC, YLR-400-WC and YLR-500-AC on GoPhotonics (supply, power draw, cooling, BPP 0.37 mm·mrad, i.e.
    M² ≈ 1.1);
  - the [IPG YLR datasheet](https://cdn.ipgphotonics.com/6f98cba1-ae50-4feb-8635-b10901309bcd/IPG_YLR-Series_DS_EN_LTR.pdf)
    cited in `process/README.md` §1.1.
- In this repo:
  - `process/README.md` (round 2 §1.2 and round 3 R3.1);
  - `control/README.md` §3, §5 and §6;
  - `day0/README.md` §3 and `day0/cb154-facility.md`.
