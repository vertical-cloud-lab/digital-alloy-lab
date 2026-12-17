# Group A: laser, cladding head, powder feeders, laser-safety optics (goal 3, powder-fed pick)

Read 2026-12-17, 04:06-04:30 UTC, from the runner (plain pages, store JSON, and a headless browser for Thorlabs,
Ophir and Edmund). No sign-ins, carts, quote requests or messages. 28 rows in `A_laser_head_powder.csv`; prices are
shown list prices before freight, duty and tax. Sums of the picked rows: H-IR800AC $1,536 (the JPT source alone);
D-CNCOAX $5,398 (head $3,652 + estimated nozzle, windows, tips, splitter + hose); F-POW2CN $6,500 (2 x $3,250,
audit price); S-LASER optics $9,546, of which the power meter (PM3K+ and FieldMaxII-TO) is $4,980, a cost the
order list's S-LASER line (LZ-09: dump only, $1,058-2,744) doesn't carry.

## What could not be pinned down, and why

- **eBay: blocked** (HTTP 403 on every item and search page). The Raycus RFL-C1000 ($4,050 + $400) and MAX
  MFSC-1000 ($2,900 + $200) rows reuse the study's 2026-12-16 reads (`custom-ded/design/used-market.csv`). Re-read
  through a Pi: https://www.ebay.com/itm/365783905821, https://www.ebay.com/itm/365806241736, and the air-cooled
  DMK listing https://www.ebay.com/itm/197973853215 ("from about $3,968.50" in a search snippet only).
- **Alibaba: blocked** (slider captcha page). The feeder pick (Shenzhen YC-Mech "NTO powder feeder", $3,250), the
  audit's head (YC-Mech "NTO 3000W", $3,250) and the Bluetimes W2000-CB-40 power sensor ($2,929) stand on the
  audit's Pi reads (`bom_audited.csv` H01, H03, L03). Re-read:
  https://www.alibaba.com/trade/search?SearchText=laser+cladding+powder+feeder and
  https://www.alibaba.com/trade/search?SearchText=coaxial+laser+cladding+head.
- **No exact model code for the feeder.** No Chinese cladding feeder showed a price and specs together. Greenstone
  GST-SF1 (single) / GST-SF2 (dual) have specs but are quote only; Suzhou Nistar PEM01 ($7,800), PEM02 ($8,200) and
  Nanjing Aurora ($9,302-15,503) on Made-in-China have prices but no specs. Ask the NTO seller for model code,
  hopper volume, heel, feed range, a 0-10 V or RS485 speed input and an alarm output.
- **Basler's store: blocked** ("Sorry, you have been blocked"); the camera is priced at Edmund ($466, 1 in stock).
- **Motion: blocked** (403). The SMC TAU0604B-20 hose price ($56.10) is from a search snippet.
- **Quote only, so the price in the row is an estimate (marked):** Greenstone GSTN-C46K 4-jet nozzle, its inserts and
  1-to-4 splitter; Huirui CF-1317-01 nozzle; Greenstone GST-SF1/SF2 feeders; Ophir FL1100A-BB-65 and L1500W-BB-50
  heads; RPMC RPBFL-ACW1500 (BWT 1.2 kW air-cooled, US distributor); Han's HFC1200 (air-cooled, QBH, 50 um).
- **JPT YDFLC-800-L-A interfaces** (0-10 V, gate/TTL, external interlock, back-reflection alarm) are not on JPT's
  pages (Chinese or English) or the store's; no manual found. Ask for it before ordering.
- **The BC04K's window (D37 x 5 mm per the store) is not sold by Cloudray or Sky Fire today**; both list D37 x 7.
  Check the size in the head's manual and order a pack with the head.
- **Thorlabs sells no 1080 nm bandpass filter** (FL1080-10, FBH1080-10, FB1080-10 return "Page Not Found"), hence
  FBH1070-40; Andover's 1080/20 nm ($375, 32 in stock) is the second source.
- **Not checked:** freight and import duty on PRC-made lasers and heads (the study's 25 % allowance stands); whether
  JPT, BWT or MAX appear on a US restricted list (only Raycus was checked); Gentec heads; the Ophir fan supply
  (7E05029, $52) need for the BDFL1500A.

## Spec concerns

1. **Raycus is on the BIS Entity List (since July 2021, press reports)**, and the Sky Fire store says its Raycus
   sources are "currently unavailable to customers in the United States". The study's expected 1 kW laser (Raycus
   RFL-C1000) and Cloudray's Raycus 1.5 kW are affected: ask BYU export control, and prefer JPT, BWT or MAX.
2. **No source claims back-reflection protection, and the air-cooled ones have small cores** (JPT 14 um, BWT 20 um,
   Raycus 25 um), which take return light from copper back into the core more readily near focus. A 1-2 mm spot from
   a 14 um core through f100/f250 needs roughly 20-30 mm of defocus (estimate). Keep the photodiode trip
   (PDA20CS2 + FBH1070-40) and a defocused spot.
3. **208 V:** JPT (200-240 VAC) and BWT (220 +/- 20 V, single phase) are inside their ranges at 208 V nominal but not
   at 208 V -5 %, so keep the 208->230 V buck-boost. MAX's water-cooled MFSC-1000/1500 take 187-242 V and need none.
   Input: JPT 800 W 2.7 kW rated (2.8 kW max on JPT's English page), BWT 800 W 3.0 kW; 1 kW water-cooled about
   3.0-3.5 kW plus a chiller; 1.5 kW about 4.5-5.4 kW plus a chiller (estimate). BWT's gas-cooled QBH also wants N2 or
   Ar at >= 5 L/min.
4. **Eyewear and window at 1080 nm:** LG1 is OD 7+ only to 1080 nm (OD 5+ at 1080-1090 nm) and P5P21 drops to OD 6+
   past 1081 nm, while these sources are specified 1080 +/- 10 nm. The rows pick LG11 ($430.05, OD 7+ at 1010-1500 nm;
   its glass frame may not fit over prescription glasses) and P5P10 ($229, OD 8+ at 1030-2200 nm); the LSO decides.
5. **Head and feeders:** the BC04K listing tells buyers to confirm the powder nozzle and splitter, so they may not be
   in its price (nozzle row is an estimate); the one nozzle found (GSTN-C46K) focuses powder 16-18 mm below the tip,
   above the 10-15 mm target. Feeder hoppers found are 1.5-3 L and none states a heel, so 0.5 kg lots may not feed
   well; the study's lab-built small-lot feeder (H05) stays useful. The fan-cooled dump needs the beam >= about 9 mm
   across at 1 kW and puts that heat into the enclosure air.

## Air-cooled 800-1,200 W CW sources found (all QBH; Sky Fire Laser store, read 2026-12-17 04:10-04:19 UTC)

| Maker, model | Power | Core, cable | Input (as stated) | Price |
|---|---|---|---|---|
| JPT YDFLC-800-L-A | 800 W | 14 um, 5 m | 200-240 VAC, external switching supply; 2.7 kW | $1,536 |
| JPT YDFLC-1200-L-A | 1,200 W | 20 um, 5 m | 200-240 VAC; 4.1 kW | $2,068 |
| BWT BFL-ACW10 | 800 W | 20 um, 12 m | single phase 220 +/- 20 V; 3.0 kW; RS232/AD | $1,674 |
| BWT BFL-ACW15 | 1,200 W | 20 um, 12 m | single phase 220 +/- 20 V; 5.0 kW (RPMC sheet) | $2,068 |
| Raycus RFL-C800A1 | 800 W | 25 um, 10 m | not shown; "unavailable to US customers" | $1,773 |
| Raycus RFL-C1200A1 | 1,200 W | 25 um, 10 m | not shown | $2,167 |
| "MAX" JFSC-800M (listing names Shenzhen Baochenxin; manual titled MFSC 800-1500M) | 800 W | 20 um | 48 VDC + 24 VDC; DB25 with 0-10 V, modulation, interlock, alarm | $2,273 |
| Han's HFC1200 (hanslaser.net) | 1,200 W | 50 um | 220 V +/- 10 %; < 3.0 kW | no price |
