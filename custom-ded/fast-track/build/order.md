# Order list: the fast-track powder DED, part by part

For [issue 523](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/523) (ping 11), 2026-12-17. The goal 3
pick of [`../README.md`](../README.md) (`IR800AC/POW2CN/CNCOAX/LINKIT/DIYBOX/RAD/LASER/HEAT400`), with goal 1's arc
lines priced too.

**Status: nothing has been ordered and no vendor has been contacted.** Prices are list prices on public pages, read
on 2026-12-17 (UTC times per part in [`order_list.csv`](order_list.csv)), or estimates where a page shows no price.
Freight, import duty and sales tax are not included unless a row says so.

## The answer

(written at the end of the run)

## Goal 3: the order, line by line

<!-- BEGIN lines-goal3 -->
| Line | Item | Model, expected (low-high) | Parts picked | If needed | Labor | Line total | Model lead, wk | Longest part lead, wk | Prices: rig / runner / study / estimate |
|---|---|---|---|---|---|---|---|---|---|
| H-IR800AC | IR fiber laser 800 W CW, air-cooled, new Chinese (JPT YDFLC-800-L-A cl | $4,000 ($2,500-$5,000) | $1,500 |  |  | $1,500 | 3 | 4.0 | 1 / 0 / 0 / 0 |
| F-POW2CN | 2 Chinese single-hopper disc feeders (0.5-1 L hoppers, Ar carrier, 0-1 | $6,500 ($6,500-$12,000) | $6,500 |  |  | $6,500 | 4 | 6.0 | 1 / 0 / 0 / 0 |
| D-CNCOAX | Chinese coaxial powder cladding head with optics (QBH, collimator, foc | $5,000 ($3,000-$15,000) | $4,500 | $1,000 |  | $5,500 | 5 | 6.0 | 2 / 0 / 0 / 4 |
| M-LINKIT | Ballscrew XYZ linear-module kit (300 mm, closed-loop steppers) + contr | $2,500 ($1,500-$5,000) | $2,500 |  |  | $2,500 | 3 | 4.0 | 3 / 1 / 1 / 2 |
| E-DIYBOX | DIY Class 1 steel box with argon flow purge (beam enclosed, window, HE | $6,500 ($4,000-$11,000) | $4,500 |  |  | $4,500 | 3 | 5.0 | 3 / 9 / 3 / 2 |
| C-RAD | Closed-loop torch cooler with air radiator (no compressor) | $600 ($449-$1,000) | $1,000 |  |  | $1,000 | 1 | 1.0 | 2 / 0 / 0 / 0 |
| S-LASER | Laser Class 1 kit: interlock chain, key, lit sign, OD 7+ eyewear, came | $11,000 ($6,500-$15,000) | $13,000 |  |  | $13,000 | 2 | 4.0 | 25 / 9 / 0 / 0 |
| P-HEAT400 | 400 C heater plate (cartridge heaters, steel plate, PID, insulation) | $1,500 ($400-$2,000) | $651 |  |  | $651 | 2 | 1.0 | 3 / 3 / 1 / 0 |
| X-CONTROLS | PC, I/O and wiring between motion, source, feeder and interlocks | $1,000 ($500-$2,500) | $2,000 |  |  | $2,000 | 1 | 1.0 | 8 / 2 / 0 / 0 |
| X-GAS | Argon regulators, flowmeters, manifold and hoses | $700 ($300-$1,500) | $5,000 | $791 |  | $5,500 | 1 | 8.0 | 11 / 0 / 0 / 0 |
| X-CONS-POWDER | Consumables to the first wall, powder routes (5-10 kg gas-atomized Cu- | $1,500 ($800-$3,000) | $1,000 |  |  | $1,000 | 2 | 6.0 | 1 / 2 / 1 / 2 |
| X-POWDER | Powder handling set (powder-fed only): PAPR, grounding and bonding, se | $6,500 ($3,500-$24,500) | $4,000 | $4,000 |  | $8,500 | 2 | 2.0 | 7 / 1 / 2 / 0 |
| FW-NEW208 | New 208 V 40 A two-pole circuit (32 A continuous, 6.7 kW) with lockabl | $4,000 ($2,000-$8,000) | $517 | $315 | 12 h, $1,000-$2,000 | $2,500 | 8 | 1.0 | 5 / 2 / 0 / 0 |
| FW-EXHAUST | Exhaust connection: chamber vent and fume exhaust ducted to the buildi | $6,000 ($3,000-$12,000) | $870 |  | 12 h, $1,000-$2,000 | $2,500 | 4 | 1.0 | 3 / 2 / 0 / 0 |
| AP-FIELDEVAL | Field evaluation of a lab-built AM machine (IFC 2024 section 319 / UL  | $6,000 ($2,500-$20,000) | $0 |  |  | $6,000 (model) | 3 | 3.0 | 0 / 0 / 0 / 0 |
| **Total** | | **$63,500** | **$47,500** | **$6,000** | | **$62,500** | | | |
<!-- END lines-goal3 -->

## Goal 3: the parts

### H-IR800AC: the laser
<!-- BEGIN parts-H-IR800AC -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| 800 W CW IR fiber laser source, air-cooled, QBH (the pick) | 1  | JPT Opto-electronics YDFLC-800-L-A | $1,536.00 | rig, 12-17 04:38 | 4 wk: 'In stock'; 'Delivery Timeframe: Within 15 days' (dispatch f | [Sky Fire Laser store (alleriastore.com; ](https://alleriastore.com/products/jpt-continuous-wave-fiber-lasers-800w-20000w?variant=49118942232827) |
<!-- END parts-H-IR800AC -->

### F-POW2CN: two powder feeders
<!-- BEGIN parts-F-POW2CN -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| Single-hopper disc powder feeder for laser cladding, Ar carrier | 2  | Shenzhen YC-Mech 'NTO powder feeder (touch screen, PLC)' - exact model code unconfirmed | $3,250.00 | rig, 12-17 04:10 | 6 wk: 'Delivery by Feb 28' (audit read); min. order 1; Alibaba sho | [Alibaba (Shenzhen YC-Mech store)](https://www.alibaba.com/trade/search?SearchText=laser+cladding+powder+feeder) |
<!-- END parts-F-POW2CN -->

### D-CNCOAX: the coaxial head
<!-- BEGIN parts-D-CNCOAX -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| Coaxial powder cladding head with optics (QBH, collimator, focus lens, window dr | 1  | Raytools BC04K (4 kW laser cladding head) | $3,652.00 | rig, 12-17 04:39 | 4 wk: 'In stock'; 'Delivery Timeframe: Within 15 days' (dispatch f | [Sky Fire Laser store (alleriastore.com; ](https://alleriastore.com/products/raytools-bc04k-bc06k-laser-cladding-head?variant=49074810487035) |
| Spare protective windows (cover slides) for the head, pack of 20 | 20  | (head seller) D37 x 5 mm fused-silica protective window for BC04K | $12.00 | estimate | 4 wk: D37 x 5 mm not listed today; the store's 'Laser Protective L | [Sky Fire Laser or Raytools (ask with the](https://alleriastore.com/products/laser-protective-lens) |
| Spare copper nozzle tips / jet inserts | 3  | Greenstone (with GSTN-C46K) GSTN-C46K inserts, 1.2 and 1.5 mm (part numbers not shown) | $150.00 | estimate | 6 wk: not shown | [Greenstone (quote only)](https://www.greenstone-tech.com/machinery-equipment/high-power-1-6kw-coaxial-4-jet-laser-cladding-nozzle-for-large-spot-ded-applications/) |
| Antistatic powder hose, 6 mm OD x 4 mm ID, 20 m | 1 20 m | SMC TAU0604B-20 (antistatic polyurethane, black) | $56.10 | rig, 12-17 04:30 | 1 wk: list price from a search snippet; Motion's page returns 403  | [Motion Industries](https://www.motion.com/products/sku/02004144) |
| Coaxial 4-jet powder nozzle with 1-to-4 splitter, water-cooled copper (if not su (if needed) | 1  | Greenstone (huirui-laser.com r GSTN-C46K coaxial 4-jet cladding nozzle | $800.00 | estimate | 6 wk: not shown (inquiry form only) | [Greenstone (maker; quote only)](https://www.greenstone-tech.com/machinery-equipment/high-power-1-6kw-coaxial-4-jet-laser-cladding-nozzle-for-large-spot-ded-applications/) |
| Powder splitter (1 to 4) and Y mixer before the nozzle (if needed) | 1  | Greenstone / Huirui (with the  1-to-4 powder splitter (part number not confirmed) | $200.00 | estimate | 6 wk: not shown | [Greenstone (quote only)](https://www.huirui-laser.com/?p=1872) |
<!-- END parts-D-CNCOAX -->

### M-LINKIT: motion
<!-- BEGIN parts-M-LINKIT -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| X and Y ball-screw linear module, 300 mm stroke (stacked cross table, bed moves) | 2  | FUYU Technology (Chengdu) FSL120 single-axis module, G1610 screw (10 mm lead), 300 mm effective  | $600.00 | estimate | 4 wk: not shown (FUYU site has no prices); 2-4 weeks from China (e | [FUYU eBay store (cdfuyu) or FUYU's AliEx](https://www.fuyumotion.com/heavy-duty-compact-ball-screw-linear-axis-robot-arm-product/) |
| Z ball-screw linear module, 200 mm stroke, vertical, folded (side-mounted) motor | 1  | FUYU Technology (Chengdu) FSL120 side-mounted-motor version (FUYU 'FSL80/120-X' series), 200 mm  | $600.00 | estimate | 4 wk: not shown; 2-4 weeks from China (estimate) | [FUYU eBay store (cdfuyu) or FUYU's AliEx](https://www.fuyumotion.com/heavy-load-slide-actuator-linear-motion-guide-ball-screw-rail-side-mounted-motor-product/) |
| Closed-loop NEMA 23 stepper kit for X and Y (3.0 N m motor with 1000-line encode | 2 kit | StepperOnline (OMC) 1-CL57T-S30A-V41 (TS series kit: 23HS45-4204D-E1000 motor + CL57T V4.1 | $64.34 | rig, 12-17 04:40 | 2 wk: In Stock (audit read) | [StepperOnline](https://www.omc-stepperonline.com/index.php?route=product/search&search=CL57T) |
| Z motor: closed-loop NEMA 23 with 24 V electromagnetic brake, plus its driver | 1 kit | StepperOnline (OMC) 23HS30-5004D-E1000-B280 (2.0 N m, 1000-line encoder, 2.8 N m brake) +  | $104.49 | study, 12-16 23:12 | 2 wk: In Stock (audit read) | [StepperOnline](https://www.omc-stepperonline.com/index.php?route=product/search&search=closed+loop+brake+nema+23) |
| 48 VDC 350 W supply for the three drives | 1  | Mean Well LRS-350-48 | $36.11 | rig, 12-17 04:41 | 1 wk: 254 in stock, ready to ship (audit read) | [TRC Electronics](https://www.trcelectronics.com/View/Mean-Well/LRS-350-48.shtml) |
| Home and limit switches (inductive, sealed), 2 per axis | 6  | Micro Detectors (AutomationDir AM1-AP-4A (12 mm tubular inductive, 8 mm non-flush, PNP NO, 10-30 VDC, | $29.50 | rig, 12-17 04:41 | 1 wk: 97 available | [AutomationDirect](https://www.automationdirect.com/pn/AM1-AP-4A) |
| Drag chain (cable carrier) for X, Y and Z cables and the cooled-base water lines | 3 m | igus 1500-050-075-0 (series 15 e-chain, sold per 1 m; Digi-Key 4903-1500-05 | $74.61 | runner, 12-17 04:25 | 2 wk: In-Stock: 8; Non-Cancelable/Non-Returnable; maker's standard | [Digi-Key](https://www.digikey.com/en/products/result?keywords=1500-050-075-0) |
<!-- END parts-M-LINKIT -->

### E-DIYBOX: the steel box with argon purge
<!-- BEGIN parts-E-DIYBOX -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| Frame tube, 40 x 40 x 3 mm class (1-1/2 x 1-1/2 x 0.12 in. wall), about 30 m | 9 12 ft | McMaster-Carr (house) 6527K374 (ASTM A513 Type 1, 1-1/2 x 1-1/2 x 0.12 in. wall, 12 ft) | $76.04 | study, 12-17 00:26 | 1 wk: not shown on the table page (audit) | [McMaster-Carr](https://www.mcmaster.com/6527K374/) |
| Wall and skin sheet, 14 ga (0.075 in., 1.9 mm) cold-rolled, about 9 m2 | 7 sheet | McMaster-Carr (house) 6544K315 (multipurpose low-carbon steel sheet, 0.075 in. x 48 x 48 in. | $194.02 | study, 12-17 00:08 | 1 wk: not recorded | [McMaster-Carr](https://www.mcmaster.com/6544K315/) |
| Door and door-frame sheet, 11 ga (0.12 in., 3 mm) | 2 sheet | OnlineMetals (stock sheet) 11 ga (0.1196 in.) carbon steel sheet, A569/ASTM A1011 hot rolled (Onl | $152.41 | runner (search snippet), 12-17 04:18 | 1 wk: not read (OnlineMetals and eBay returned 403) | [OnlineMetals](https://www.onlinemetals.com/en/buy/carbon-steel/11-ga-0-1196-carbon-steel-sheet-a569-astm-a1011-hot-rolled/pid/9882) |
| Chamber floor plate 10 mm (3/8 in.) A36, about 1000 x 850 mm (39 x 33.5 in.; con | 1  | (steel service center) 3/8 in. A36 hot-rolled plate, cut to size (no catalog part at this siz | $330.00 | runner, 12-17 04:17 | 1 wk: not shown | [Speedy Metals (sells 3/8 in. A36 online ](https://speedymetals.com/p-4192-38-a-36-hot-rolled-steel-plate.aspx) |
| Roof plate 6 mm (1/4 in.) A36 with the 300 mm bellows ring hole, about 1000 x 85 | 1  | (steel service center) 1/4 in. A36 hot-rolled plate, cut to size | $225.00 | runner (search snippet), 12-17 04:17 | 1 wk: not read (Zoro returned 403) | [Zoro (Zoro Select hot-rolled A36 sheet, ](https://www.zoro.com/zoro-select-hot-rolled-sheet-mild-steel-36-hp250-24x36/i/G613344628/) |
| Door hinges | 3  | McMaster-Carr (house) 1151A87 (surface-mount lift-off hinge with holes, left-side door mount | $16.83 | runner, 11-17 20:47 | 1 wk: not recorded | [McMaster-Carr](https://www.mcmaster.com/1151A87/) |
| Door compression latches (adjustable-grip draw latches) | 3  | McMaster-Carr (house) 1807A61 (adjustable-grip draw latch, 304 stainless, 5-1/4 x 1-3/4 in., | $51.77 | runner, 11-20 14:07 | 1 wk: not recorded | [McMaster-Carr](https://www.mcmaster.com/1807A61/) |
| Silicone sponge door gasket, about 10 m | 11 strip | Zoro Select ZUSA12CR10480-6 (closed-cell silicone foam strip, 1/2 in. W x 1/2 in.  | $30.99 | runner (search snippet), 12-17 04:25 | 1 wk: not read (Zoro returned 403) | [Zoro](https://www.zoro.com/zoro-select-foam-strip-closed-cell-12-in-w-36-in-l-12-in-thick-brown-zusa12cr10480-6/i/G2445294/) |
| Gas bulkhead union, 6 mm tube (carrier, center gas, sweep, O2 sample) | 4  | NITRA (AutomationDirect) UB6M-SS2 (316 stainless push-to-connect bulkhead union, 6 mm x 6 mm) | $29.50 | rig, 12-17 04:52 | 1 wk: 20 Available | [AutomationDirect](https://www.automationdirect.com/pn/UB6M-SS2) |
| Gas bulkhead union, 3/8 in. tube (purge inlet, spare) | 2  | NITRA (AutomationDirect) UB38-SS2 (316 stainless push-to-connect bulkhead union, 3/8 in. x 3/8  | $46.00 | rig, 12-17 04:52 | 1 wk: 19 Available | [AutomationDirect](https://www.automationdirect.com/pn/UB38-SS2) |
| Cable glands for wiring through the chamber wall (thermocouples, heater, motors, | 8  | LAPP 53111010 (SKINTOP ST-M 16x1.5, polyamide, 4-10 mm clamping) | $2.20 | runner, 12-17 04:22 | 1 wk: stock not shown | [DigiKey](https://www.digikey.com/en/products/result?keywords=53111010) |
| Powder-hose bulkhead (6 mm antistatic hose passes through unbroken) | 4  | LAPP 53111010 (SKINTOP ST-M 16x1.5, 4-10 mm clamping) | $2.20 | runner, 12-17 04:22 | 1 wk: stock not shown | [DigiKey](https://www.digikey.com/en/products/result?keywords=53111010) |
| HEPA exhaust housing and element | 1 set | McMaster-Carr (house) 5169K72 (vacuum-rated air intake filter housing, 1/2 NPSC, 18 scfm) +  | $205.30 | study, 12-16 23:00 | 1 wk: 'Delivers tomorrow' (both, audit) | [McMaster-Carr](https://www.mcmaster.com/5169K72/) |
| Sintered gas-diffuser plate (argon inlet, low on the back wall) | 1  | Mott Corporation 316L porous rolled sheet, media grade 10-20 (no catalog part; quote) | $275.00 | estimate | 4 wk: quote only | [Mott (quote only)](https://mottcorp.com/wp-content/uploads/2020/05/316L-Stainless-Steel-Rolled-Sheet-Material-and-Permeability-Data.pdf) |
| Chamber overpressure relief, 10-20 mbar cracking | 3  | Elesa SFV 1/2 NPT 10 mb breather valve (opens above 0.010 bar; Elesa code 54 | $9.85 | runner (search snippet), 12-17 04:20 | 1 wk: not read (Zoro returned 403) | [Zoro](https://www.zoro.com/elesa-valve-breather-caps-sfv12-npt-10mb-sfv-inch-sizes/i/G2381746/) |
| Exhaust check valve (after the HEPA) | 1  | Control Devices CB50 (check valve, 1/2 x 1/2 in. FNPT, cast brass, PTFE seat) | $41.40 | rig, 12-17 04:52 | 1 wk: stock field blank | [Penn Tool Co.](https://www.penntoolco.com/94950607) |
| Roof bellows for the Z axis: round fabric bellows, ID about 220 mm, OD about 300 | 1  | Ningguo BST Thermal Products ( custom round bellows (heat-resistant coated glass fabric), quote | $350.00 | estimate | 5 wk: quote only | [Ningguo BST (DirectIndustry listing)](https://www.directindustry.com/prod/ningguo-bst-thermal-products-co-ltd/product-113675-2861316.html) |
<!-- END parts-E-DIYBOX -->

### C-RAD: the head's cooler
<!-- BEGIN parts-C-RAD -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| Closed-loop torch cooler with air radiator (no compressor), 120 V, for the coaxi | 1  | Miller Electric Coolmate 1S, 301856 (120/240 V, 1 gal) | $1,130.00 | rig, 12-17 04:46 | 1 wk: no product stock text (category shows '1301 items in stock') | [WelderSupply](https://www.weldersupply.com/P/56952/MillerCoolmate1S120240VWaterCoolantSystem-301856-FortheSyncrowave212ortheMultimatic220) |
| Hose adapters from the cooler's 5/8-18 LH water fittings to 1/4 NPT (then 6 mm p | 2  | Western Enterprises AW-15 (water 'B' hose female 5/8-18 LH x 1/4 NPT male RH, brass, 200 p | $6.45 | rig-new, 12-17 04:46 | 1 wk: not read | [Cyberweld](https://store.cyberweld.com/products/western-water-b-hose-female-lh-to-1-4-npt-male-rh-adapter-aw-15) |
<!-- END parts-C-RAD -->

### S-LASER: Class 1 laser kit, power check and camera
<!-- BEGIN parts-S-LASER -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| Laser safety eyewear, OD 7+ at the laser line (1080 +/- 10 nm), for first light  | 3  | Thorlabs LG11 | $430.05 | rig, 12-17 04:31 | 1 wk: 'Available Today' | [Thorlabs (maker's store)](https://www.thorlabs.com/item/LG11) |
| Laser-safety window for the camera or viewing port, OD 8+ at 1030-2200 nm, 12 x  | 1  | Laser Safety Industries (Laser P5P10 window 12 x 12 x 0.125 in (SKU 000.P5P10.5001) | $229.00 | rig, 12-17 04:39 | 1 wk: in stock (store product data: is_in_stock true) | [Laser Safety Industries (lasersafety.com](https://lasersafety.com/product/p5p10-window/) |
| Back-reflection photodiode: amplified InGaAs detector, 800-1700 nm, switchable g | 1  | Thorlabs PDA20CS2 | $676.21 | rig, 12-17 04:31 | 1 wk: 'Available Today' | [Thorlabs (maker's store)](https://www.thorlabs.com/item/PDA20CS2) |
| Bandpass filter for the back-reflection photodiode: CWL 1070 nm, FWHM 40 nm (pas | 1  | Thorlabs FBH1070-40 | $193.82 | rig, 12-17 04:32 | 4 wk: 'In Stock Overseas' (Thorlabs: transfers take 3-4 weeks) | [Thorlabs (maker's store)](https://www.thorlabs.com/item/FBH1070-40) |
| NIR absorptive ND filter OD 2.0 for the photodiode (only if the return signal sa | 1  | Thorlabs NENIR20A | $76.78 | rig, 12-17 04:32 | 1 wk: 'Available Today' | [Thorlabs (maker's store)](https://www.thorlabs.com/item/NENIR20A) |
| Photodiode filter tube: SM1 lens tube, 1.00 in thread depth (holds FBH1070-40 an | 1  | Thorlabs SM1L10 | $16.49 | rig, 12-17 04:32 | 1 wk: 'Available Today' | [Thorlabs (maker's store)](https://www.thorlabs.com/item/SM1L10) |
| Photodiode post: 1/2 in stainless post, 2 in long, 8-32 setscrew | 1  | Thorlabs TR2 | $6.31 | rig, 12-17 04:32 | 1 wk: 'Available Today' | [Thorlabs (maker's store)](https://www.thorlabs.com/item/TR2) |
| Photodiode post holder: 1/2 in, 2 in long, spring-loaded thumbscrew | 1  | Thorlabs PH2 | $9.58 | rig, 12-17 04:33 | 4 wk: 'In Stock Overseas' (3-4 weeks) | [Thorlabs (maker's store)](https://www.thorlabs.com/item/PH2) |
| Beam dump, fan-cooled, 1500 W, 65 mm aperture, 0.19-20 um | 1  | Ophir (MKS) BDFL1500A-BB-65 (7Z17203) | $1,058.00 | rig, 12-17 04:33 | 1 wk: 'In Stock' | [Ophir (maker's store)](https://www.ophiropt.com/en/p/7Z17203) |
| Power meter head: water-cooled thermopile, 5 W-3 kW, 50 mm aperture, calibrated  | 1  | Coherent PM3K+ (1409627) | $3,655.00 | rig, 12-17 04:33 | 2 wk: 'CONTACT US' (no stock count shown) | [Edmund Optics (stock #12-407)](https://www.edmundoptics.com/p/coherentr-high-power-water-cooled-thermopile-sensor-pm3k-1098462-3kw-max-power/41266/) |
| Power meter display for the thermopile head: Coherent FieldMaxII-TO (power only, | 1  | Coherent FieldMaxII-TO (1098579) | $1,325.00 | rig, 12-17 04:33 | 1 wk: '8 In Stock' | [Edmund Optics (stock #88-411)](https://www.edmundoptics.com/p/coherentreg-fieldmaxii-to-laser-power-meter/30669/) |
| Process camera, side view of the melt pool: USB3 mono, 1920 x 1200, Sony IMX392  | 1  | Basler a2A1920-160umBAS (ace 2 Basic) | $466.00 | rig, 12-17 04:34 | 1 wk: '1 In Stock' | [Edmund Optics (stock #16-617)](https://www.edmundoptics.com/p/basler-ace2-a2a1920-160umbas-monochrome-usb3-basic-camera/44059/) |
| Camera lens: 50 mm EFL, f/2.8, C-mount, 2/3 in format, min working distance 200  | 1  | Thorlabs MVL50M23 | $249.14 | rig, 12-17 04:34 | 1 wk: 'Available Today' | [Thorlabs (maker's store)](https://www.thorlabs.com/item/MVL50M23) |
| Camera filter: 1000 nm shortpass, 25 mm (passes 500-987 nm, OD > 4 at 1013-1500  | 1  | Thorlabs FESH1000 | $169.26 | rig, 12-17 04:34 | 1 wk: 'Available Today' | [Thorlabs (maker's store)](https://www.thorlabs.com/item/FESH1000) |
| Camera ND filter, OD 2.0 absorptive, SM1-threaded mount, for the melt-pool glow | 1  | Thorlabs NE20A | $64.18 | rig, 12-17 04:34 | 1 wk: 'Available Today' | [Thorlabs (maker's store)](https://www.thorlabs.com/item/NE20A) |
| Filter stack adapter, camera side: external C-mount, internal SM1 threads | 1  | Thorlabs SM1A9 | $22.88 | rig, 12-17 04:35 | 1 wk: 'Available Today' | [Thorlabs (maker's store)](https://www.thorlabs.com/item/SM1A9) |
| Filter stack adapter, lens side: external SM1, internal C-mount threads | 1  | Thorlabs SM1A10 | $23.82 | rig, 12-17 04:35 | 1 wk: 'Available Today' | [Thorlabs (maker's store)](https://www.thorlabs.com/item/SM1A10) |
| Camera filter tube: SM1 lens tube, 0.50 in thread depth, one retaining ring incl | 1  | Thorlabs SM1L05 | $14.57 | rig, 12-17 04:35 | 1 wk: 'Available Today' | [Thorlabs (maker's store)](https://www.thorlabs.com/item/SM1L05) |
| Safety relay, dual channel (laser chain; second unit for e-stop and drive power) | 2  | Omron G9SE-201 (24 VDC, 2 safety + 1 aux outputs, DIN rail) | $275.29 | runner, 12-17 04:08 | 1 wk: In-Stock: 215; Factory Stock: 754 | [DigiKey](https://www.digikey.com/en/products/result?keywords=G9SE-201) |
| Door interlock switch, tongue type, direct opening (one per channel) | 2  | Omron D4NS-2CF (2NC/1NO, slow action, non-locking) | $96.91 | runner, 12-17 04:08 | 1 wk: stock not shown on the search page (In-Stock: 353 on 2026-12 | [DigiKey](https://www.digikey.com/en/products/result?keywords=D4NS-2CF) |
| Operation key (actuator) for the D4NS | 2  | Omron D4DS-K1 (horizontal mount) | $13.93 | runner, 12-17 04:25 | 1 wk: In-Stock: 54; Factory Stock: 805 | [DigiKey](https://www.digikey.com/en/products/result?keywords=D4DS-K1) |
| Emergency stop, 40 mm mushroom, twist release, 2 NC (one per channel) | 2  | Schneider Electric XB5AS8444 (Harmony XB5, 40 mm, turn to release, 2NC) | $121.28 | runner, 12-17 04:08 | 1 wk: stock not shown | [DigiKey](https://www.digikey.com/en/products/result?keywords=XB5AS8444) |
| Laser key switch, key removable only in OFF | 1  | Schneider Electric XB5AG21 (2-position stay-put key selector, key withdrawal left, key 45 | $90.41 | runner, 12-17 04:09 | 1 wk: stock not shown | [DigiKey](https://www.digikey.com/en/products/result?keywords=XB5AG21) |
| Add-on NO contact block for the key switch (channel 2) | 1  | Schneider Electric ZBE101 (Harmony XB4/XB5 contact block, 1NO) | $12.05 | runner, 12-17 04:10 | 1 wk: stock not shown | [DigiKey](https://www.digikey.com/en/products/result?keywords=ZBE101) |
| 'Laser on' indicator (emission lamp) | 1  | Schneider Electric XB5AVB4 (22 mm pilot light, red, LED, 24 V AC/DC) | $52.92 | runner, 12-17 04:10 | 1 wk: stock not shown | [DigiKey](https://www.digikey.com/en/products/result?keywords=XB5AVB4) |
| Lit 'laser in use' sign at the door: LED lightbox | 1  | Thorlabs LSS10 (LED lightbox for 10 x 14 in. signs, 100-240 VAC, relay contact  | $436.15 | rig, 12-17 04:53 | 1 wk: 'Available Today' (both, LPBF read) | [Thorlabs](https://www.thorlabs.com/illuminated-laser-safety-signs?pn=LSS10) |
| Lit 'laser in use' sign at the door: Class 4 DANGER sign for the lightbox | 1  | Thorlabs LSS10D4 (ANSI Z535 Class 4 DANGER sign, 10 x 14 in.) | $29.92 | rig, 12-17 04:53 | 1 wk: 'Available Today' (both, LPBF read) | [Thorlabs](https://www.thorlabs.com/illuminated-laser-safety-signs?pn=LSS10) |
| Thermal switches, 75 C NC (beam path: QBH, head, fiber route) | 6  | Sensata-Airpax 67L075 (bimetal thermostat, 75 C, normally closed, TO-220) | $8.11 | runner, 12-17 04:09 | 1 wk: stock not shown (1,361 in stock on 2026-12-11, LPBF) | [DigiKey](https://www.digikey.com/en/products/result?keywords=67L075) |
| Thermal switches, 90 C NC (chamber skin near the 400 C heater) | 4  | Sensata-Airpax 67L090 (bimetal thermostat, 90 C, normally closed, TO-220) | $10.95 | runner, 12-17 04:09 | 1 wk: stock not shown | [DigiKey](https://www.digikey.com/en/products/result?keywords=67L090) |
| Room O2 deficiency monitor with relay (closes the argon supply) | 1  | Macurco OX-6 (0-25 % O2, 4-20 mA, alarm relay 0.5 A NO/NC, fan relay 5 A SPDT, | $553.50 | rig, 12-17 04:54 | 1 wk: 'Limited Stock'; free shipping | [JMAC Supply](https://jmac.com/Macurco_OX_6_p/macurco-ox-6.htm) |
| O2 monitor field test (bump) kit | 1  | Macurco OX-FTK (OX-6/OX-12 oxygen field test) | $670.00 | rig, 12-17 04:54 | 1 wk: InStock (page data); free shipping | [JMAC Supply](https://www.jmac.com/Macurco_OX_FTK_p/macurco-ox-ftk.htm) |
| Cylinder restraint, two-cylinder wall bracket | 2  | Uline H-10677 (gas cylinder wall bracket, 2 cylinders) | $67.00 | rig, 12-17 04:54 | 1 wk: In Stock; Ships Today | [Uline](https://www.uline.com/Product/Detail/H-10677/Gas-Cylinder-Storage/Gas-Cylinder-Wall-Bracket-2-Cylinder-Capacity) |
| P100 half mask | 2  | 3M 6502QL (medium; size at the fit test), Uline H-9542 | $43.00 | rig, 12-17 04:55 | 1 wk: In Stock | [Uline](https://www.uline.com/Product/Detail/H-9542/Reusable-Respirators/3M-6502QL-Half-Face-Respirator-Medium) |
| P100 filters | 3 pair | 3M 2091 P100 particulate filter, pair (Uline S-17120) | $15.00 | rig, 12-17 04:55 | 1 wk: In Stock | [Uline](https://www.uline.com/Product/Detail/S-17120/Reusable-Respirators/3M-2091-Particulate-Filter-P100) |
<!-- END parts-S-LASER -->

### P-HEAT400: the 400 °C plate
<!-- BEGIN parts-P-HEAT400 -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| Cartridge heaters, 1/2 in. dia, 240 V (DIY 400 C plate) | 6  | McMaster-Carr 35025K357 (1/2 in. x 3-1/2 in., 250 W, 240 V, 63 W/in2, Incoloy sheath | $56.60 | study, 12-16 23:02 | 1 wk: not shown on the table (audit) | [McMaster-Carr](https://www.mcmaster.com/35025K357/) |
| PID temperature controller (SSR drive output) | 1  | Auber Instruments SYL-2352 | $45.98 | rig, 12-17 04:44 | 1 wk: no stock count shown (Add to Cart) | [Auber Instruments](https://www.auberins.com/index.php?main_page=product_info&cPath=1&products_id=3) |
| Solid-state relay 40 A + DIN-rail heat sink | 1  | Auber Instruments SRDA40-LD (40 A AC SSR, 3-32 VDC control, UL listed) + HS40 (40 A DIN- | $37.44 | runner, 12-17 04:14 | 1 wk: no stock text shown | [Auber Instruments](https://www.auberins.com/index.php?main_page=product_info&cPath=2_30&products_id=980) |
| Type K thermocouples (one for the PID, one for the independent limit) | 2  | Auber Instruments TC-K6 (type K, 0.5 in. probe, 6 ft fiberglass lead with stainless over | $7.55 | rig, 12-17 04:44 | 1 wk: no stock text shown | [Auber Instruments](https://www.auberins.com/index.php?main_page=product_info&cPath=20_3&products_id=2) |
| Independent over-temperature limit controller (latching, manual reset) with its  | 1  | Auber Instruments SYL-2362 (universal 1/16 DIN PID with a latching limit mode) | $45.25 | rig, 12-17 04:45 | 1 wk: no stock text shown | [Auber Instruments](https://www.auberins.com/index.php?main_page=product_info&cPath=1&products_id=106) |
| Heater plate, steel, about 200 x 200 x 25 mm | 1  | Speedy Metals 1 in. x 8 in. 1018 cold-finished steel flat, custom length 8 in. (203  | $64.00 | runner, 12-17 04:24 | 1 wk: no stock text; 'Item Ships Via Freight, Please Call To Order | [Speedy Metals](https://speedymetals.com/p-636-1-x-8-cold-finished-1018.aspx) |
| Insulation board under the plate, 25 mm, rated 400-600 C | 2  | IIG / Johns Manville (calcium  calcium silicate block 1 in. x 12 in. x 12 in., 40 lb/ft3, rated to 17 | $51.69 | runner (search snippet), 12-17 04:24 | 1 wk: not read | [Zoro](https://www.zoro.com/iig-1-in-x-12-in-x-12-in-calcium-silicate-high-temperature-insulation-40-676057/i/G8641376/) |
<!-- END parts-P-HEAT400 -->

### X-CONTROLS: PC, I/O and the control cabinet
<!-- BEGIN parts-X-CONTROLS -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| LinuxCNC Ethernet step/dir + I/O card: 5 step/dir, isolated 0-10 V output, 32 is | 1  | Mesa Electronics 7I76EU | $219.00 | rig, 12-17 04:41 | 1 wk: 51 in stock | [Mesa Electronics (store.mesanet.com)](http://store.mesanet.com/index.php?route=product/product&product_id=399&search=7I76E) |
| Isolated analog outputs for feeder speeds and MFC set points (in place of PWM-to | 1  | Mesa Electronics 7I83 (remote isolated 6-channel +/-10 V analog output card, 13-bit, sm | $119.00 | rig, 12-17 04:42 | 1 wk: Availability: 60 | [Mesa Electronics store](http://store.mesanet.com/index.php?route=product/product&product_id=122&search=7I83) |
| Mini PC for LinuxCNC (x86, N100 class) | 1  | GMKtec NucBox G3 (Intel N100), 8 GB RAM + 256 GB SSD, US | $299.99 | rig, 12-17 04:42 | 1 wk: available (audit read) | [GMKtec store](https://www.gmktec.com/products/nucbox-g3-most-cost-effective-mini-pc-with-intel-n100-processor) |
| 24 VDC 240 W DIN-rail supply (I/O, solenoids, relays, brake) | 1  | Mean Well NDR-240-24 | $59.66 | rig, 12-17 04:43 | 1 wk: stock quantity not shown on the search page | [TRC Electronics](https://www.trcelectronics.com/View/Mean-Well/NDR-240-24.shtml) |
| Electrical enclosure, wall mount (subpanel on the next row) | 1  | Saginaw Control & Engineering  SCE-24H2408LP (24 x 24 x 8 in., NEMA 12/4, carbon steel) | $472.00 | rig, 12-17 04:43 | 1 wk: enclosure 5 available; subpanel 156 available | [AutomationDirect](https://www.automationdirect.com/pn/SCE-24H2408LP) |
| Subpanel for the 24 x 24 in. enclosure (21 x 21 in.) | 1  | Saginaw Control & Engineering SCE-24P24 | $91.00 | rig, 12-17 04:50 | 1 wk: 156 available | [AutomationDirect](https://www.automationdirect.com/pn/SCE-24P24) |
| DIN terminal blocks, feed-through, 24-12 AWG | 1 box | AutomationDirect (DINnector) DN-T12-A (gray, box of 100) | $75.00 | rig, 12-17 04:43 | 1 wk: 227 available | [AutomationDirect](https://www.automationdirect.com/pn/DN-T12-A) |
| Laser mains contactor, 24 VDC coil (2 of 3 poles used), with a mirror NC auxilia | 1  | Schneider Electric LC1D25BD (TeSys D, 25 A AC-3, 3 NO poles, 24 VDC coil, 1 NO + 1 NC aux | $205.84 | runner, 12-17 04:18 | 1 wk: In-Stock: 169 (4008-LC1D25BD-ND) | [Digi-Key](https://www.digikey.com/en/products/result?keywords=LC1D25BD) |
| Interposing relays, 24 VDC coil, DIN (solenoids, heater enable, extractor, stack | 6  | Phoenix Contact 2966171 (PLC-RSC-24DC/21, SPDT 6 A, with base) | $16.61 | runner, 12-17 04:18 | 1 wk: 'In-Stock: 12,183' (LPBF's Dec 17 read); quantity not shown  | [Digi-Key](https://www.digikey.com/en/products/detail/phoenix-contact/2966171/349700) |
| Ferrule crimping tool set (wire ferrules for all terminal blocks) | 1 set | AutomationDirect DN-CT-SET (24-4 AWG crimping set: handle + 3 dies) | $214.00 | rig, 12-17 04:44 | 1 wk: 8 available | [AutomationDirect](https://www.automationdirect.com/pn/DN-CT-SET) |
<!-- END parts-X-CONTROLS -->

### X-GAS: argon supply, flow control and the trace-O₂ analyzer
<!-- BEGIN parts-X-GAS -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| Two-stage argon cylinder regulator, CGA 580, for purge up to 100-200 L/min | 1  | Victor (ESAB) GT350-60-580, part 0781-4264 (2-60 psig delivery) | $474.10 | rig, 12-17 04:47 | 1 wk: available (store flag, audit) | [Cyberweld](https://store.cyberweld.com/products/victor-gt350-two-stage-inert-gas-regulator-cga-580-0781-4263) |
| Purge rotameter, 40-400 SCFH air scale | 1  | Dwyer RMC-104 (10 in. scale, 40-400 SCFH air, 1/2 in. FNPT, 100 psi) | $180.54 | rig, 12-17 04:47 | 2 wk: 1 to 2 weeks | [Global Test Supply](https://www.globaltestsupply.com/product/dwyer-rmc-104-10-inch-scale-flow-meter-40-400-scfh-air) |
| Carrier-gas mass flow controller, 0-10 L/min, argon | 2  | Alicat Scientific BC-010L (BASIS 2.0 controller, 10 SLPM full scale; store variant 'Cont | $405.00 | rig, 12-17 04:47 | 2 wk: no stock or lead text (Add to Cart) | [Alicat store](https://store.alicat.com/products/basis) |
| Shield/center-gas mass flow controller, 0-50 L/min, argon (30 L/min duty) | 1  | Alicat Scientific BC-050L (BASIS 2.0 controller, 50 SLPM full scale; store variant 'Cont | $461.00 | rig, 12-17 04:47 | 2 wk: no stock or lead text (Add to Cart) | [Alicat store](https://store.alicat.com/products/basis) |
| Solenoid valve, 24 VDC, NC, 1/4 NPT, higher flow (main argon and purge) | 2  | ASCO (Emerson) 8262H013DC24/DCD (brass, 1/4 NPT, 7/32 in. orifice, Cv 0.73, 2-way NC, | $109.00 | rig, 12-17 04:48 | 1 wk: Item status: Active (no stock or lead text) | [Emerson (ASCO) online store](https://discreteautomation.emerson.com/product/asco-sku-8262h013dc24dcd) |
| Solenoid valve, 24 VDC, NC, 1/4 NPT (carrier and shield lines) | 2  | ASCO (Emerson) 8262H022DC24/DCD (brass, 1/4 NPT, 1/8 in. orifice, Cv 0.35, 2-way NC,  | $103.00 | rig, 12-17 04:48 | 1 wk: Item status: Active (no stock or lead text) | [Emerson (ASCO) online store](https://discreteautomation.emerson.com/product/asco-sku-8262h022dc24dcd) |
| Two-cylinder argon header: coupler tee (two CGA 580 inlets to one regulator) | 1  | Western Enterprises 312-T-92 (T-92 manifold coupler tee, brass, Ar/He/N2, CGA 580, no chec | $41.17 | rig, 12-17 04:49 | 1 wk: no stock text (Add button) | [Baker's Gas & Welding](https://bakersgas.com/products/western-312-t-92) |
| Cylinder pigtails, 24 in. stainless braid, CGA 580, with check valve | 2  | Western Enterprises PF-92CV-24 (24 in. stainless flexible pigtail, CGA 580, check valve at | $139.26 | rig-new, 12-17 04:49 | 2 wk: out of stock (search snippet) | [Voomi Supply](https://voomisupply.com/products/western-enterprises-pf-92cv-24-flexible-pigtail) |
| Gas tubing, 6 mm OD (carrier, shield and purge branch lines) | 1 100 m | NITRA (AutomationDirect) N6MBLK100 (nylon 12, 6 mm OD x 4 mm ID, black, 100 ft) | $28.00 | rig, 12-17 04:50 | 1 wk: 9 available | [AutomationDirect](https://www.automationdirect.com/pn/N6MBLK100) |
| Chamber trace O2 analyzer, ppm range in argon, alarm relays and analog output | 1  | Ntron Gas Measurement Microx oxygen analyzer (zirconia or electrochemical sensor; 4-20 mA, 3 | $2,091.00 | rig, 12-17 04:50 | 8 wk: Usually ships in 6-8 weeks | [Instrumart](https://www.instrumart.com/products/47017/ntron-microx-oxygen-analyzer) |
| O2 sample pump (only if the chamber's few-pascal overpressure cannot push the sa (if needed) | 1  | Alpha Omega Instruments PMP-24 sample pump (24 VDC; for the AOI Series 2000/3000) | $791.00 | rig, 12-17 04:50 | 8 wk: Usually ships in 6-8 weeks | [Instrumart](https://www.instrumart.com/products/45835/aoi-pmp-24-sample-pump) |
<!-- END parts-X-GAS -->

### X-CONS-POWDER: powder, argon and plates to the first wall
<!-- BEGIN parts-X-CONS-POWDER -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| Gas-atomized CuNi 70/30 powder, 45-106 um | 1 kg | Continuum Powders (Houston, TX OptiPowder C715 (CuNi 70/30, C71500), 45-106 um cut | $80.00 | estimate | 5 wk: quote only | [Continuum Powders (quote)](https://www.continuumpowders.com/product/optipowder-c715/) |
| Gas-atomized CuNi 90/10 powder (if chosen over 70/30) | 2 kg | (none found) no US-listed gas-atomized CuNi 90/10 (C70600) powder found | $80.00 | estimate | 6 wk: Metal Powder Works lists C70600 'In development' | [](https://www.metalpowderworks.com/powders) |
| 316L powder for first light and shakedown | 5 kg | SaiShu Technology (Guangzhou) spherical 316L powder for 3D printing (size cut to confirm: ask 45-150 | $25.00 | study, 12-17 00:16 | 5 wk: min. order 1 kg; lead time not shown | [Made-in-China](https://www.made-in-china.com/products-search/hot-china-products/316L_Powder.html) |
| Argon, size-300 cylinder fills, welding grade | 10 fill | Airgas Argon Pure, Industrial, 300 cf cylinder (339 cf), item 6 of the Washin | $17.08 | runner, 12-17 04:21 | 1 wk: cylinder rent $2.871375 a month; inside delivery $12.09 per  | [Airgas (Washington State contract price ](https://apps.des.wa.gov/contracting/Airgas_Price.xlsx) |
| Substrate: 316 stainless plate 1/4 x 12 x 12 in. (cut to 6 x 6 in.) | 2  | Speedy Metals 1/4 in. 316 stainless hot rolled annealed and pickled plate, 12 x 12 i | $135.04 | rig, 12-17 04:59 | 1 wk: not shown | [Speedy Metals](https://www.speedymetals.com/pc-2597-8264-14-316-stainless-steel-hot-r.aspx) |
| Substrate: C954 aluminum bronze bar 1/2 x 6 x 12 in. | 1  | Speedy Metals 1/2 x 6 in. CA 954 aluminum bronze flat, 12 in. (product 1962) | $430.01 | runner, 12-17 04:22 | 1 wk: not shown | [Speedy Metals](https://www.speedymetals.com/pc-1962-8381-12-x-6-ca-954-aluminum-bronz.aspx) |
<!-- END parts-X-CONS-POWDER -->

### X-POWDER: powder handling
<!-- BEGIN parts-X-POWDER -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| PAPR with HE (HEPA-class) filter, for chamber cleaning and filter changes | 1  | 3M Versaflo TR-300N+ ECK easy clean kit (Uline H-11268): S-433L hood, blo | $2,315.00 | rig, 12-17 04:55 | 1 wk: In Stock (cannot ship by air) | [Uline](https://www.uline.com/Product/Detail/H-11268) |
| Grounding and bonding: retracting cable with two clamps (container to frame) | 1  | DENIOS M320076W (retracting grounding and bonding cable coil, 10 ft, 2 FM-app | $107.00 | rig, 12-17 04:56 | 2 wk: 'Ships In: On request'; freight charges apply | [DENIOS](https://www.denios-us.com/retracting-grounding-bonding-cable-coil-10-foot-length-includes-2-fm-approved-hand-clamps-M320076/M320076) |
| Grounding wires (frame and chamber to building ground) | 2  | Justrite 08496 (grounding wire, 10 ft, with clamps) | $57.56 | study, 12-12 08:56 | 1 wk: 'Ships in 5 Business Days' (LPBF read) | [Global Industrial](https://www.globalindustrial.com/searchResult?q=justrite%2008496) |
| Non-sparking scoop | 1  | Ampco Safety Tools S-43 (hand scoop 3 x 8 in., nickel aluminum bronze) | $262.22 | rig, 12-17 04:56 | 1 wk: ready-to-ship icon, no date | [PartsSource](https://www.partssource.com/parts/ampco-safety-tools/s43) |
| Non-sparking spatula | 1  | Ampco Safety Tools S-91 (stiff spatula, 1-5/8 in. aluminum bronze blade) | $125.13 | rig, 12-17 04:56 | 1 wk: ready-to-ship icon, no date; not returnable | [PartsSource](https://www.partssource.com/parts/ampco-safety-tools/s91?pspn=ps33atlpwat) |
| Spill kit: Class D agent (plus sign, bronze dustpan, brushes and steel pails per | 1 pail | Ansul Met-L-X Class D powder, 50 lb pail (Ansul 9328; Safety Emporium 09450) | $484.25 | rig, 12-17 04:56 | 1 wk: 'Normal availability: 1-3 business days'; $20 freight per co | [Safety Emporium](https://safetyemporium.com/09450) |
| Sealed steel storage cabinet | 1  | Uline H-2569M (countertop flammable storage cabinet, 4 gal, 17 x 17 x 22 in. | $665.00 | runner, 12-17 04:13 | 1 wk: not shown on the table | [Uline](https://www.uline.com/BL_3911/Flammable-Storage-Cabinets) |
| Sealed steel cans for powder lots | 1 carton | Uline S-7342 (unlined metal paint can with lid, 1 gal) | $156.00 | rig, 12-17 04:57 | 1 wk: In Stock; ships today | [Uline](https://www.uline.com/Product/Detail/S-7342) |
| HEPA vacuum listed for combustible metal dust (Class II Div 1 Group E) (if needed) | 1  | McMaster-Carr (Dynabrade Divis 5572N116 (air-powered, Class II Div 1 and 2, Groups E, F, G; NFPA 484) | $3,189.78 | study, 12-12 08:51 | 2 wk: not shown in the table | [McMaster-Carr](https://www.mcmaster.com/products/hazardous-location-vacuums/) |
| Class D extinguisher, 30 lb sodium chloride (if needed) | 1  | Amerex B570 (MPN 16882), untagged | $849.00 | rig, 12-17 04:58 | 1 wk: 'Usually ships in 1 business day' | [WebstaurantStore](https://www.webstaurantstore.com/amerex-b570-30-lb-class-d-sodium-chloride-fire-extinguisher-16882/62B16882.html) |
<!-- END parts-X-POWDER -->

### FW-NEW208: the new circuit (Facilities' work, priced as parts and labor)
<!-- BEGIN parts-FW-NEW208 -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| 2-pole 40 A branch breaker (panel 1PA make unknown) | 1  | Eaton BR240 (type BR plug-in, 40 A 2-pole 120/240 V, 10 kA) | $30.34 | rig, 12-17 04:51 | 1 wk: 'In-Stock' (20,286 across stores) | [Elliott Electric Supply](https://www.elliottelectric.com/P/Item/ETN/BR240/) |
| Lockable disconnect: 60 A non-fused 2-pole safety switch | 1  | Eaton DG222URB (general duty, 60 A, 240 V, 2-pole, non-fusible, NEMA 3R) | $284.86 | rig, 12-17 04:51 | 1 wk: 'In-Stock' (1,103 across stores) | [Elliott Electric Supply](https://www.elliottelectric.com/P/Item/CHD/DG222URB/) |
| NEMA 6-50R receptacle (or hardwire the welder to the disconnect) | 1  | Hubbell Wiring Device-Kellems HBL9367 (6-50R, 50 A 250 V, 2-pole 3-wire) | $37.59 | runner, 12-17 04:23 | 1 wk: 'Availability: 72 EA' | [Kelly-Hayes Electric](https://www.kellyhayes.com/hbl9367-250-v-50-a-6-50r-2-pole-3-wire-black-reinforced-thermoplastic-polyester-grounding-single-straight-blade-power-receptacle.html) |
| 8 AWG THHN stranded copper, cut by the foot (two hots + ground, about 50 ft run) | 150 ft | Southwire THHN 8 STR, by the foot (Elliott THHN8RDPCS red; same in black and gre | $0.73 | rig, 12-17 04:51 | 1 wk: 'In-Stock' (60,938 ft across stores) | [Elliott Electric Supply](https://www.elliottelectric.com/P/Item/COP/THHN8RDPCS/) |
| 3/4 in. EMT, 10 ft sticks, with set-screw fittings | 5 10 ft | (EMT stock) + Bridgeport EMT34 (3/4 in. EMT); fittings Bridgeport 231DC2 set-screw connectors | $10.90 | rig, 12-17 04:51 | 1 wk: 'In Stock' (4,037,630 ft across stores) | [Elliott Electric Supply](https://www.elliottelectric.com/P/Keyword/List/3%2F4%20EMT) |
| Electrician labor (estimate) with a public wage reference | 12 h | U.S. Bureau of Labor Statistic SOC 47-2111 Electricians, Provo-Orem MSA 39340 (series OEUM00393400000 | $30.35 | runner, 12-17 04:21 |  | [BLS public API](https://api.bls.gov/publicAPI/v1/timeseries/data/OEUM003934000000047211103) |
| Buck-boost transformer, single phase, 120x240 V primary, 12/24 V secondary, 1 kV (if needed) | 1  | Acme Electric (Hubbell) T111683 | $315.45 | rig, 12-17 05:02 | 1 wk: not read | [Steiner Electric](https://www.steinerelectric.com/Catalog/Transformers/DistributionDry-Type-Transformers/Buck-Boost-Transformers/Acme-Electric-T111683-Encapsulated-Buck-Boost-Transformer120-240-VAC-Primary12-24-VAC-Secondary1-kVA60-Hz-4221) |
<!-- END parts-FW-NEW208 -->

### FW-EXHAUST: the exhaust tie-in (Facilities' work)
<!-- BEGIN parts-FW-EXHAUST -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| 6 in. galvanized spiral duct, 5 ft lengths (about 25 ft run) | 5  | Oneida Air Systems DPP240605 (6 in. x 5 ft spiral pipe, 24 ga galvanized) | $59.95 | rig, 12-17 04:52 | 1 wk: 'InStock' (page data) | [Oneida Air Systems](https://www.oneida-air.com/6-inch-5-foot-dust-collection-spiral-pipe) |
| Blast gate, 6 in. | 1  | Oneida Air Systems DGA060000 (6 in. aluminum blast gate) | $39.95 | rig, 12-17 04:52 | 1 wk: 'InStock' (page data) | [Oneida Air Systems](https://www.oneida-air.com/6-inch-aluminum-dust-collection-blast-gate) |
| In-line spark trap, 6 in., galvanized | 1  | Nordfab 3255-0600 (Quick-Fit in-line spark trap, 6 in., galvanized, 22 ga) | $482.50 | runner, 12-17 04:29 | 1 wk: price sheet (undated); the item page returns 410 | [Jamieson Equipment (Nordfab price sheet)](https://catalog.jamiesonequipment.com/Asset/Nordfab_In-line_Spark_Trap%20JEC.pdf) |
| Backdraft damper, 6 in. round, galvanized | 1  | Atmosphere BDD-6 (6 in. round backdraft damper, galvanized steel) | $47.99 | rig, 12-17 04:52 | 1 wk: page returned 403 (blocked); price from a search snippet | [SupplyHouse](https://www.supplyhouse.com/Atmosphere-BDD-6-6-Round-Backdraft-Damper-Galvanized-Steel) |
| Sheet-metal labor (estimate) with a public wage reference | 12 h | U.S. Bureau of Labor Statistic SOC 47-2211 Sheet metal workers, Provo-Orem MSA (series OEUM0039340000 | $32.05 | runner, 12-17 04:33 |  | [BLS public API](https://api.bls.gov/publicAPI/v1/timeseries/data/OEUM003934000000047221103) |
<!-- END parts-FW-EXHAUST -->

## Goal 1: the arc lines

<!-- BEGIN lines-goal1 -->
| Line | Item | Model, expected (low-high) | Parts picked | If needed | Labor | Line total | Model lead, wk | Longest part lead, wk | Prices: rig / runner / study / estimate |
|---|---|---|---|---|---|---|---|---|---|
| M-LINKIT | Ballscrew XYZ linear-module kit (300 mm, closed-loop steppers) + contr | $2,500 ($1,500-$5,000) | $2,500 |  |  | $2,500 | 3 | 4.0 | 3 / 1 / 1 / 2 |
| X-CONTROLS | PC, I/O and wiring between motion, source, feeder and interlocks | $1,000 ($500-$2,500) | $2,000 |  |  | $2,000 | 1 | 1.0 | 8 / 2 / 0 / 0 |
| X-GAS | Argon regulators, flowmeters, manifold and hoses | $700 ($300-$1,500) | $5,000 | $791 |  | $5,500 | 1 | 8.0 | 11 / 0 / 0 / 0 |
| FW-NEW208 | New 208 V 40 A two-pole circuit (32 A continuous, 6.7 kW) with lockabl | $4,000 ($2,000-$8,000) | $517 | $315 | 12 h, $1,000-$2,000 | $2,500 | 8 | 1.0 | 5 / 2 / 0 / 0 |
| FW-EXHAUST | Exhaust connection: chamber vent and fume exhaust ducted to the buildi | $6,000 ($3,000-$12,000) | $870 |  | 12 h, $1,000-$2,000 | $2,500 | 4 | 1.0 | 3 / 2 / 0 / 0 |
| AP-FIELDEVAL | Field evaluation of a lab-built AM machine (IFC 2024 section 319 / UL  | $6,000 ($2,500-$20,000) | $0 |  |  | $6,000 (model) | 3 | 3.0 | 0 / 0 / 0 / 0 |
| H-MIGP | Pulsed MIG, 200-250 A class, single-phase 208/240 V | $4,500 ($1,500-$5,000) | $4,500 |  |  | $4,500 | 1 | 1.0 | 1 / 0 / 0 / 0 |
| D-MIG | Machine MIG torch, straight neck, with its mount (pulsed MIG) | $700 ($300-$1,500) | $1,000 |  |  | $1,000 | 1 | 4.0 | 1 / 0 / 0 / 1 |
| E-BOOTH | Welding-curtain booth + fume arm with HEPA + local shielding (arc only | $5,500 ($3,000-$12,500) | $2,500 |  |  | $2,500 | 2 | 1.0 | 3 / 0 / 0 / 0 |
| S-ARC | Arc basics: helmets, FR gear, arc interlock, O2 monitor with argon cut | $5,000 ($3,000-$7,000) | $1,500 | $134 |  | $1,500 | 2 | 7.0 | 5 / 1 / 2 / 0 |
| X-CONS-WIRE | Consumables to the first wall, wire routes (Cu-alloy wire spools, argo | $800 ($300-$1,500) | $1,500 |  |  | $1,500 | 1 | 2.0 | 2 / 1 / 1 / 0 |
| **Total** | | **$37,000** | **$22,000** | **$1,000** | | **$32,000** | | | |
<!-- END lines-goal1 -->

### H-MIGP: pulsed MIG
<!-- BEGIN parts-H-MIGP -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| Pulsed MIG welder (RECOMMENDED): single-phase Auto-Line 208-575 V | 1  | Miller Electric 907964 (Millermatic 255 Auto-Line) | $4,391.00 | rig, 12-17 04:53 | 1 wk: available (store flag); WelderSupply same $4,391.00, 'Add To | [Cyberweld](https://store.cyberweld.com/products/millermatic-255-auto-line-mig-welder-907964) |
<!-- END parts-H-MIGP -->

### D-MIG: machine torch
<!-- BEGIN parts-D-MIG -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| Machine MIG torch: fixed automatic, air-cooled, straight 180-degree neck, Miller | 1  | Tregaskiss (Bernard/Tregaskiss MA15D01GA0EM (MA1 350 A, medium 180-degree neck, 6 ft cable, .045 in., | $1,110.45 | rig, 12-17 04:54 | 4 wk: 'Quantity Available: 0'; 'call for lead time and price verif | [Autumn Supply](https://www.autumnsupply.com/P/223755/Tregaskiss350AmpMA1045AirCooledAutomaticMIGGun-6CableMillerStyleConnector) |
| Torch mount: insulated clamp to the Z carriage | 1  | shop-made (6061 aluminum split  | $100.00 | estimate | 1 wk: days (shop) |  |
<!-- END parts-D-MIG -->

### E-BOOTH: booth, fume arm and local shield
<!-- BEGIN parts-E-BOOTH -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| Welding screen 6 x 6 ft, frame plus flame-resistant 14 mil vinyl (three sides of | 3  | Black Stallion (Revco) 64-5186 (Saf-Vu orange vinyl screen, QuickFrame 3/4 in. steel tube) | $142.20 | rig, 12-17 04:54 | 1 wk: available (store flag) | [Cyberweld](https://store.cyberweld.com/products/black-stallion-welding-screen-6x6-orange-vinyl-64-5186) |
| HEPA fume extractor with flexible arm (source capture) | 1  | Ace Industries 73-201-HEPA | $1,978.00 | rig, 12-17 04:54 | 1 wk: available (store flag) | [Cyberweld](https://store.cyberweld.com/products/ace-welding-fume-extractor-73-201-hepa) |
| Local argon shielding: clip-on trailing shield | 1  | CK Worldwide TS300 (Clip-On Trailing Shield, medium) | $197.48 | rig, 12-17 04:54 | 1 wk: available (store flag) | [Weld-Ready](https://weld-ready.com/products/ck-worldwide-clip-on-trailing-shield) |
<!-- END parts-E-BOOTH -->

### S-ARC: arc safety
<!-- BEGIN parts-S-ARC -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| Auto-darkening welding helmet, shade 8-13 | 2  | Miller Electric 296765 (Digital Elite ClearLight 4x, black) | $343.15 | rig, 12-17 04:54 | 1 wk: available (store flag) | [Cyberweld](https://store.cyberweld.com/products/miller-black-digital-elite-clearlight-4x-welding-helmet-296765) |
| FR welding jacket, leather sleeves | 2  | Lincoln Electric K3106 (Traditional split leather-sleeved jacket; K3106-M/-L/-XL/-2XL/- | $79.10 | rig, 12-17 04:55 | 1 wk: available, all sizes (store flag) | [Cyberweld](https://store.cyberweld.com/products/lincoln-traditional-split-leather-sleeved-welding-jacket-k3106) |
| MIG welding gloves | 2 pair | Lincoln Electric K3806 (DynaMIG HD; K3806-M/-L/-XL; 2XL $34.99) | $31.85 | rig, 12-17 04:55 | 1 wk: available (store flag) | [Cyberweld](https://store.cyberweld.com/products/lincoln-dynamig-hd-professional-mig-welding-gloves-k3806) |
| Arc interlock: door switch (tongue type, 2 NC + 1 NO) | 2  | Omron D4NS-2CF | $96.91 | study, 12-16 21:33 | 1 wk: in stock (at that read) | [Digi-Key](https://www.digikey.com/en/products/result?keywords=D4NS-2CF) |
| Arc interlock: dual-channel safety relay | 1  | Omron G9SE-201 | $275.29 | study, 12-16 21:29 | 1 wk: 215 in stock (at that read) | [Digi-Key](https://www.digikey.com/en/products/result?keywords=G9SE-201) |
| CNC trigger relay (closes the torch trigger loop) | 1  | Omron G2RV-SR500 DC24 (slim relay with socket, SPDT 6 A, 24 VDC coil) | $29.07 | runner, 12-17 04:21 | 1 wk: stock not shown on the results page | [Digi-Key](https://www.digikey.com/en/products/result?keywords=G2RV-SR500%20DC24) |
| Argon cylinder restraint: two-cylinder wall bracket | 2  | Uline H-10677 | $67.00 | rig, 12-17 04:55 | 1 wk: 'In Stock', 'SHIPS TODAY' ($62 each at 3+) | [Uline](https://www.uline.com/Product/Detail/H-10677) |
| Input contactor for a hard stop (optional: E-stop drops the welder's 208 V input (if needed) | 1  | Fuji Electric SC-E2G-24VDC (IEC contactor 40 A, 3 NO, 24 VDC coil) | $134.00 | rig, 12-17 04:55 | 7 wk: Backordered: '77 more, earliest 1/29/2027' | [AutomationDirect](https://www.automationdirect.com/adc/shopping/catalog/motor_controls/iec_magnetic_contactors/iec_contactors/sc-e2g-24vdc) |
<!-- END parts-S-ARC -->

### X-CONS-WIRE: wire, argon and plates
<!-- BEGIN parts-X-CONS-WIRE -->
| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |
|---|---|---|---|---|---|---|
| ERCuNiAl (nickel-aluminum bronze) MIG wire, .045 in. | 1 30 lb | AMPCO METAL AMPCO-TRODE 46, 71046045 (.045 in. x 30 lb 12 in. spool, AWS A5.7 ERCu | $1,290.93 | rig-new, 12-17 04:56 | 2 wk: 'Ships in 14 days' (search snippet); page showed a Cloudflar | [Linde Direct](https://www.lindedirect.com/store/product-detail/ampco-trode-ercunial-(46)-wire-0.045-amp4604530/unbamp4604530) |
| ERCuNi (70/30 copper-nickel) MIG wire, .035 in. | 1 2 lb | Arcos Industries Arcos 813, S813-X-S2-1B (.035 in. x 2 lb 4 in. spool, ERCuNi); Airgas  | $140.58 | rig-new, 12-17 04:56 | 1 wk: 'Item not available for online purchase'; price and stock ne | [Airgas](https://www.airgas.com/product/Welding-Products/Filler-Metal/MIG-Wire-%28GMAW-%26-SAW%29/MIG-Wire---Nickel-Alloy/p/AH2S813XS2) |
| Argon, size 300 cylinder fill with rent and delivery | 2 fill | Airgas Argon Pure, Industrial, size 300 (339 cf) | $32.04 | study, 12-16 23:59 | 1 wk: state contract list, price column of 2025-02-26 | [Airgas (Washington State contract price ](https://apps.des.wa.gov/contracting/Airgas_Price.xlsx) |
| Substrate plates: 1/2 x 6 x 12 in. A-36 steel | 4  | Speedy Metals 1/2 in. x 6 in. A-36 hot-rolled steel flat, 12 in. length (product p-4 | $30.60 | runner, 12-17 04:19 | 1 wk: stock not shown (10.2 lb each) | [Speedy Metals](https://www.speedymetals.com/p-4093-12-x-6-a-36-1020-hot-rolled-steel.aspx) |
<!-- END parts-X-CONS-WIRE -->

## Used alternatives (eBay, LabX), with the dates read

<!-- BEGIN used -->
| Line | Venue | Listing | Price, USD | Condition | Read (UTC) | Fit for this machine |
|---|---|---|---|---|---|---|
| H-IR800AC | LabX | [Refurbished SDL FL20-4211-002 IR Fiber Laser 800-1200nm $2,850.00 USD](https://www.labx.com/item/sdl-fl20-4211-002-ir-fiber-laser-800-1200nm/DIS-86979-607) | $2,850 | Refurbished | 2026-12-17 04:57 | check |
| H-IR800AC | LabX | [New 2022 New Videojet 7330 Fiber Laser Marking System #41434 $12,000.0](https://www.labx.com/item/2022-new-videojet-7330-fiber-laser-marking-system-41434/scp-59891-5122065) | $12,000 | New | 2026-12-17 04:57 | check |
| H-IR800AC | LabX | [For Parts/Not Working Coherent OBIS FP 637 Fiber Laser 1254250 for Inv](https://www.labx.com/item/coherent-obis-fp-637-fiber-laser-1254250-for-invit/ESS-164809-145348103296) | $499 |  | 2026-12-17 04:57 | check |
| H-IR800AC | LabX | [New 2021 NEW Videojet 7330 Fiber Laser Marking System with Enclosure a](https://www.labx.com/item/2021-new-videojet-7330-fiber-laser-marking-system-with/scp-59891-5113375) | $12,000 | New | 2026-12-17 04:57 | check |
| H-IR800AC | Surplus Record ( | [Gweike LF3015L CNC fiber laser cutter, 5x10 ft table, 2018, IPG 1000 W](https://surplusrecord.com/listing/2018-gweike-lf-3015l-1000w-cnc-fiber-laser-cutter-5-x-10-ipg-laser-source-1116720/) | $20,000 | used; good working condi | 2026-12-16 | check |
| H-IR800AC | Machineseeker (d | [IPG YLR-1000-K fiber laser source, 2020](https://www.machineseeker.nz/ipg-ylr-1000-k/i-16148718) | $9,900 | used | 2026-12-16 | check |
| H-IR800AC | eBay (Germany) | [Raycus RFL-C1000 fiber laser source with QBH connector](https://www.ebay.de/itm/396075374902) | $13,965 | new, sealed (resale list | 2026-12-16 | check |
| H-IR800AC | Revelation Machi | [IPG LightWELD 1500 XC handheld laser welding system with wire feeder, ](https://revelationmachinery.com/?p=550569) | $22,900 | used; listing archived ( | 2026-12-16 | check |
| H-IR800AC | The Equipment Hu | [IPG LightWELD XC 1500 laser weld system with wire feeder, 2024](https://theequipmenthub.com/?p=193452) | $24,500 | new (2024, never used);  | 2026-12-16 | check |
| H-IR800AC | Surplus Record ( | [IPG LightWELD XC handheld laser weld/clean system](https://surplusrecord.com/listing/ipg-lightweld-xc-hand-held-laser-weld-clean-1500-2500-watt-1080700/) | $21,000 | used; listing marked rec | 2026-12-16 | check |
| H-IR800AC | eBay | [1 kW CW fiber laser source Raycus 1000 W](https://www.ebay.com/itm/137390206616) | $950 + $51 | parts only ('Working - a | 2026-12-16 21:24 | risky |
| H-IR800AC | eBay | [1 kW CW fiber laser source (new) MAX MFSC-1000](https://www.ebay.com/itm/365806241736) | $2,900 + $200 | new | 2026-12-16 21:24 | yes |
| H-IR800AC | eBay | [1 kW CW fiber laser source (new) Raycus RFL-C1000](https://www.ebay.com/itm/365783905821) | $4,050 + $400 | new | 2026-12-16 21:24 | yes |
| H-IR800AC | eBay | [1-3 kW CW fiber laser sources (new), 'from' price Raycus CW 1000-3000 ](https://www.ebay.com/itm/198643038238) | $2,599 + $0 | new | 2026-12-16 21:24 | yes |
| H-IR800AC | STYLECNC | [1.5 kW handheld welder/cleaner/cutter, built-in chiller LCW1500](https://www.stylecnc.com/laser-welding-machine/3-in-1-laser-welder-cleaner-cutter.html) | $3,600 | new | 2026-12-16 21:24 | source only |
| H-IR800AC | eBay | [1 kW CW fiber laser source IPG YLR-1000-MM-WC, 200-240 V](https://www.ebay.com/itm/406889611638) | $5,600 + $500 | pre-owned | 2026-12-16 21:25 | yes |
| H-IR800AC | eBay | [1 kW CW fiber laser source IPG YLR-1000-K](https://www.ebay.com/itm/147643983276) | $7,200 + $0 | pre-owned, 90-day warran | 2026-12-16 21:25 | yes |
| H-IR800AC | eBay | [1 kW CW fiber laser source IPG YLR-1000](https://www.ebay.com/itm/297487194312) | $7,425 + $161 | pre-owned | 2026-12-16 21:25 | yes |
| H-IR800AC | eBay | [1 kW CW fiber laser source IPG YLR-1000-MM-WC, 200-240 V](https://www.ebay.com/itm/317605528311) | $9,490 + $0 | pre-owned | 2026-12-16 21:25 | yes |
| H-IR800AC | eBay | [500 W CW fiber laser, water-cooled IPG YLR-500-WC](https://www.ebay.com/itm/397901546949) | $900 + $135 | pre-owned | 2026-12-16 21:25 | reduced |
| H-IR800AC | eBay | [400 W CW fiber laser, water-cooled IPG YLR-400-WC](https://www.ebay.com/itm/366807457643) | $4,500 | pre-owned | 2026-12-16 21:25 | reduced |
| H-IR800AC | eBay | [500 W single-mode fiber laser, air-cooled IPG YLR-500-AC](https://www.ebay.com/itm/226548728754) | $5,000 + $1,953 | pre-owned | 2026-12-16 21:25 | reduced |
| H-IR800AC | eBay | [1.5 kW handheld fiber laser welder, water-cooled, 4-in-1 Raycus 1500 W](https://www.ebay.com/itm/397703565442) | $2,899 + $0 | new | 2026-12-16 21:26 | source only |
| H-IR800AC | eBay | [1.5 kW handheld fiber laser welder, water-cooled, 4-in-1 Raycus 1500 W](https://www.ebay.com/itm/377658485029) | $2,999 + $0 | new | 2026-12-16 21:26 | source only |
| H-IR800AC | eBay | [1.5 kW handheld fiber laser welder, air-cooled](https://www.ebay.com/itm/257775916978) | $3,027 + $129 | new | 2026-12-16 21:26 | source only |
| H-IR800AC | eBay | [1.5 kW single-module CW fiber laser (new) Raycus 1500 W single module](https://www.ebay.com/itm/205870524010) | $3,099 + $0 | new | 2026-12-16 21:30 | power |
| H-IR800AC | Cloudray (US res | [1.5-2 kW single-module CW fiber laser for welding (new) Raycus 1.5 kW ](https://www.cloudraylaser.com/search?q=1000W+CW+fiber+laser+source) | $4,499 | new | 2026-12-16 21:32 | power |
| F-POW2CN | eBay | [Closed-loop powder feeder (thermal spray) Sulzer Metco 9MP](https://www.ebay.com/itm/198728031194) | $8,499 | pre-owned | 2026-12-16 21:26 | maybe |
| D-CNCOAX | eBay | [Laser cladding system, built to the buyer's specification](https://www.ebay.com/itm/137596921110) | $19,995 | new | 2026-12-16 21:25 | reference |
| M-LINKIT | LabX | [Refurbished Suruga Seiki KS103-100 linear stage with 100mm travel $975](https://www.labx.com/item/suruga-seiki-ks103-100-linear-stage-with-100mm-travel/DIS-86979-4105) | $975 | Refurbished | 2026-12-17 04:16 | check |
| M-LINKIT | LabX | [Refurbished Suruga Seiki EK101-20MS-2 single axis motorized linear sta](https://www.labx.com/item/suruga-seiki-ek101-20ms-2-single-axis-motorized-linear/DIS-86979-2465) | $795 | Refurbished | 2026-12-17 04:16 | check |
| M-LINKIT | LabX | [New Aerotech ATS100 Series 1 and 2 Axis Linear Stage Systems - With Mo](https://www.labx.com/item/aerotech-ats100-series-1-and-2-axis-linear-stage-systems/LV41016860) | $1,272 | New | 2026-12-17 04:16 | check |
| M-LINKIT | LabX | [New Aerotech ATS100 Series 1 and 2 Axis Linear Stage Systems - With Mo](https://www.labx.com/item/aerotech-ats100-series-1-and-2-axis-linear-stage-systems/DIS-41276-USTAGEAUTO-0039) | $1,272 | New | 2026-12-17 04:16 | check |
| M-LINKIT | LabX | [Refurbished Newport VP-25XA high precision motorized linear stage with](https://www.labx.com/item/newport-vp-25xa-high-precision-motorized-linear-stage-with/DIS-86979-4967) | $4,450 | Refurbished | 2026-12-17 04:16 | check |
| M-LINKIT | LabX | [Refurbished NB BG2005A-100H/A0CK linear actuator $400.00 USD](https://www.labx.com/item/nb-bg2005a-100h-a0ck-linear-actuator/DIS-86979-6104) | $400 | Refurbished | 2026-12-17 04:58 | check |
| M-LINKIT | LabX | [Used Precise Automation Linear Actuator PF0X-MA-00000 $795.00 USD](https://www.labx.com/item/precise-automation-linear-actuator-pf0x-ma-00000/DIS-50372-A225627) | $795 | Used | 2026-12-17 04:58 | check |
| M-LINKIT | LabX | [Refurbished PI Physik Instruments P239.20 HVPZT High Resolution Piezo ](https://www.labx.com/item/pi-physik-instruments-p239-20-hvpzt-high-resolution-piezo/DIS-86979-921) | inquire | Refurbished | 2026-12-17 04:58 | check |
| M-LINKIT | LabX | [New HAYDON KERK HSI Size 34 Single Stack Stepper Motor Linear Actuator](https://www.labx.com/item/haydon-kerk-hsi-size-34-single-stack-stepper-motor-linear/DIS-72103-200907) | $115 | New | 2026-12-17 04:58 | check |
| M-LINKIT | LabX | [Used LMI Milton Roy Linear Actuator Pump Model E-751, E-731 $2,750.00 ](https://www.labx.com/item/lmi-milton-roy-linear-actuator-pump-model-e-751-e-731/DIS-72103-250529) | $2,750 | Used | 2026-12-17 04:58 | check |
| M-LINKIT | LabX | [Refurbished Vacuum Chamber Bell Jar Lift- Rexroth Bosch CKK 20-145 lin](https://www.labx.com/item/vacuum-chamber-bell-jar-lift-rexroth-bosch-ckk-20-145/DIS-86979-6160) | $4,950 | Refurbished | 2026-12-17 04:58 | check |
| M-LINKIT | LabX | [Refurbished Newport 850F DC Actuator, 436 Linear Stage, TGN80 Tilt Opt](https://www.labx.com/item/newport-850f-dc-actuator-436-linear-stage-tgn80-tilt-option/DIS-86979-903) | $925 | Refurbished | 2026-12-17 04:58 | check |
| M-LINKIT | LabX | [Used SP Industries, Inc. S6BW-1272 Rev. E Linear Stage Actuator Set of](https://www.labx.com/item/sp-industries-inc-s6bw-1272-rev-e-linear-stage-actuator-set/87999-3377604) | $175 | Used | 2026-12-17 04:58 | check |
| E-DIYBOX | LabX | [Dry glove box Coy dry glove box](https://www.labx.com/item/coy-dry-glove-box/DIS-50372-A203029) | $2,000 | used | 2026-12-16 21:25 | maybe |
| E-DIYBOX | LabX | [Inert glove box with purifier Innovative Technology PurgeLab 1250](https://www.labx.com/item/innovative-technology-purgelab-1250-glove-bo) | $40,000 | used | 2026-12-16 21:25 | no |
| E-DIYBOX | LabX | [4-port workstation with purifier, O2 and moisture monitors (2018) Iner](https://www.labx.com/search?sw=glove+box+inert) | $29,500 | refurbished | 2026-12-16 21:27 | fallback |
| E-DIYBOX | LabX | [Compact glove box Yamato SG-828 / SG-860](https://www.labx.com/search?sw=glove+box+inert) | $11,713 | used | 2026-12-16 21:27 | no |
| E-DIYBOX | LabX | [New Glove Box Please Inquire](https://www.labx.com/item/glove-box/DIS-248832-glove-box-tow-int) | inquire | New | 2026-12-17 04:17 | check |
| E-DIYBOX | LabX | [Used Glove Box Labconco Multihazard 000516, Glove Box Labconco Multiha](https://www.labx.com/item/glove-box-labconco-multihazard-000516-glove-box-labconco/DIS-87025-248785) | inquire | Used | 2026-12-17 04:17 | check |
| E-DIYBOX | LabX | [Used Plastic Design Glove Box Module $200.00 USD](https://www.labx.com/item/plastic-design-glove-box-module/DIS-50372-A209489) | $200 | Used | 2026-12-17 04:17 | check |
| E-DIYBOX | LabX | [Used Coy Dry Glove Box $2,000.00 USD](https://www.labx.com/item/coy-dry-glove-box/DIS-50372-A203029) | $2,000 | Used | 2026-12-17 04:17 | check |
| E-DIYBOX | LabX | [Used Precise Controlled Atmosphere Glove Box by Labconco Glove Box use](https://www.labx.com/item/precise-controlled-atmosphere-glove-box-by-labconco-glove/DIS-87025-248800) | inquire | Used | 2026-12-17 04:17 | check |
| E-DIYBOX | LabX | [Used Labconco Protector Glove Box Model 50600 Hood, Labconco Protector](https://www.labx.com/item/labconco-protector-glove-box-model-50600-hood-labconco/DIS-87025-248989) | inquire | Used | 2026-12-17 04:17 | check |
| E-DIYBOX | LabX | [Used BRAUN Glove Box MBRAUN Glove Box MB-Unilab Pro SP (1250/780) used](https://www.labx.com/item/braun-glove-box-mbraun-glove-box-mb-unilab-pro-sp-1250-780/DIS-87025-262102) | inquire | Used | 2026-12-17 04:17 | check |
| E-DIYBOX | LabX | [Used Labconco Nitrogen Purge Type Glove Box Please Inquire](https://www.labx.com/item/labconco-nitrogen-purge-type-glove-box/DIS-87025-248605) | inquire | Used | 2026-12-17 04:17 | check |
| E-DIYBOX | LabX | [Used Vacuum Atmosphere Company Vacuum Glove Box Please Inquire](https://www.labx.com/item/vacuum-atmosphere-company-vacuum-glove-box/DIS-87025-249866) | inquire | Used | 2026-12-17 04:17 | check |
| E-DIYBOX | LabX | [Used Labconco Chemical Carcinogen Glove Box Please Inquire](https://www.labx.com/item/labconco-chemical-carcinogen-glove-box/DIS-87816-49101) | inquire | Used | 2026-12-17 04:17 | check |
| E-DIYBOX | LabX | [New Shel Lab Bactron600 Glove Box Please Inquire](https://www.labx.com/item/shel-lab-bactron600-glove-box/DIS-5087-N1904) | inquire | New | 2026-12-17 04:17 | check |
| E-DIYBOX | LabX | [Used ETS Systems Controlled Environment Chamber Glove Box ETS Model 51](https://www.labx.com/item/ets-systems-controlled-environment-chamber-glove-box-ets/DIS-87025-250360) | inquire | Used | 2026-12-17 04:17 | check |
| E-DIYBOX | LabX | [(2) 2023 VTI Universal 1800/750/900 4-port inert atmosphere gloveboxes](https://www.labx.com/item/2-2023-vti-universal-1800-750-900-4-port-inert-atmosphere/scp-258026-5999069) | $28,000 | used (2023 build) | seen 2026-12-16 | check |
| E-DIYBOX | LabX | [Coy Laboratory Products dry glove box](https://www.labx.com/item/coy-dry-glove-box/DIS-50372-A203029) | $2,000 | used | seen 2026-12-16 | check |
| E-DIYBOX | LabX | [GS Glovebox Systemtechnik Mega 2 glovebox](https://www.labx.com/item/gs-glovebox-systemtechnik-mega-2-glovebox-lab/DIS-225824-ITEM-61748) | $10,160 | used | seen 2026-12-16 | check |
| E-DIYBOX | LabX | [GS Glovebox Systemtechnik MEGA inert gas glovebox with gas purificatio](https://www.labx.com/item/gs-glovebox-systemtechnik-mega-inert-gas-glovebox-with-gas/DIS-50372-A228208) | quote only | used (2018) | seen 2026-12-16 | check |
| E-DIYBOX | LabX | [GS Glovebox Systemtechnik MEGA3 3-port workstation enclosure](https://www.labx.com/item/gs-glovebox-mega3-3-port-workstation-enclosure/DIS-101429-1140747) | $11,880 | used | seen 2026-12-16 | check |
| E-DIYBOX | LabX | [Innovative Technology PurgeLab 1250 glove box](https://www.labx.com/item/innovative-technology-purgelab-1250-glove-box/DIS-101429-1098696) | $40,000 | used | seen 2026-12-16 | check |
| E-DIYBOX | LabX | [MBRAUN UNILAB 1200/760 glove box with chiller](https://www.labx.com/item/mbraun-unilab-1200-760-mbraun-glove-box-with-chiller-m/DIS-87025-251394) | quote only | used | seen 2026-12-16 | check |
| E-DIYBOX | LabX | [Plastic Design glove box module](https://www.labx.com/item/plastic-design-glove-box-module/DIS-50372-A209489) | $200 | used | seen 2026-12-16 | check |
| E-DIYBOX | LabX | [Terra Universal 102551-Carbon-3D glove box isolation chamber](https://www.labx.com/item/terra-universal-102551-carbon-3d-glove-box-isolation/DIS-162454-23-131864) | $1,800 | used | seen 2026-12-16 | check |
| E-DIYBOX | eBay | [4-port inert glovebox system Vacuum Atmospheres Nexus (P/N 100043)](https://www.ebay.com/itm/144658184625) | $12,000 | pre-owned | 2026-12-16 21:26 | fallback |
| E-DIYBOX | eBay | [Inert gas glovebox workstation Innovative Technology System-1](https://www.ebay.com/itm/278160987960) | $4,500 | pre-owned, local pickup | 2026-12-16 21:26 | fallback |
| E-DIYBOX | eBay | [Single inert gas glovebox workstation Innovative Technology S1](https://www.ebay.com/itm/406357764872) | $13,564 | pre-owned | 2026-12-16 21:26 | fallback |
| E-DIYBOX | eBay | [4-port inert glovebox with purifier Vacuum Atmospheres 4-port](https://www.ebay.com/itm/407208076632) | $24,995 | refurbished | 2026-12-16 21:26 | fallback |
| E-DIYBOX | eBay | [Glovebox O2/H2O monitor and purge controller LC Technology](https://www.ebay.com/itm/336532756535) | $3,375 + $35 | pre-owned | 2026-12-16 21:26 | maybe |
| E-DIYBOX | Machineseeker | [Glovebox GB 1500 (maker not stated)](https://www.machineseeker.com/glovebox-gb+1500/i-22882780) | $16,200 | used, excellent | seen 2026-12-16 | check |
| C-RAD | LabX | [Haskris R550X-A3G2T3G-X-KY recirculating chiller](https://www.labx.com/item/haskris-r550x-a3g2t3g-x-ky-recirculating-chiller-1120182068/79143-1120182068) | $5,500 | used | 2026-12-15 | check |
| C-RAD | LabX | [Lauda WKL 1000 chiller](https://www.labx.com/item/lauda-wkl-1000-chiller/DIS-50372-396354) | $1,000 | used | 2026-12-16 | check |
| C-RAD | LabX | [Used LYTRON RC009 Recirculating chiller LYTRON Recirculating Chiller u](https://www.labx.com/item/lytron-rc009-recirculating-chiller-lytron-recirculating/DIS-87025-251311) | inquire | Used | 2026-12-17 04:17 | check |
| C-RAD | LabX | [Refurbished Julabo FL300 Recirculating Chiller $2,625.00 USD](https://www.labx.com/item/julabo-fl300-recirculating-chiller/63231-35022) | $2,625 | Refurbished | 2026-12-17 04:17 | check |
| C-RAD | LabX | [Used Julaba FL601 Recirculating Chiller Please Inquire](https://www.labx.com/item/julaba-fl601-recirculating-chiller/DIS-120607-7667715) | inquire | Used | 2026-12-17 04:17 | check |
| C-RAD | LabX | [Used Acrokool Recirculating Chiller Please Inquire](https://www.labx.com/item/acrokool-recirculating-chiller/DIS-43048-498247) | inquire | Used | 2026-12-17 04:17 | check |
| C-RAD | LabX | [Used Julabo Recirculating Chiller Please Inquire](https://www.labx.com/item/julabo-recirculating-chiller/DIS-43048-497468) | inquire | Used | 2026-12-17 04:17 | check |
| C-RAD | LabX | [Refurbished Lauda RC20 CS Recirculating Chiller $1,676.00 USD](https://www.labx.com/item/lauda-rc20-cs-recirculating-chiller/63231-34728) | $1,676 | Refurbished | 2026-12-17 04:17 | check |
| C-RAD | LabX | [Used Lauda WKL600 Recirculating Chiller Please Inquire](https://www.labx.com/item/lauda-wkl600-recirculating-chiller/DIS-40039-SKU1506LCIRC) | inquire | Used | 2026-12-17 04:17 | check |
| C-RAD | LabX | [Not Specified FTS UC750G Recirculating Chiller Please Inquire](https://www.labx.com/item/fts-uc750g-recirculating-chiller/DIS-52385-6203) | inquire |  | 2026-12-17 04:17 | check |
| C-RAD | LabX | [Used VWR 1171P Recirculating Chiller $1,000.00 USD](https://www.labx.com/item/vwr-1171p-recirculating-chiller/DIS-50372-A204234) | $1,000 | Used | 2026-12-17 04:17 | check |
| C-RAD | LabX | [Used VWR 1171MD Recirculating Chiller Please Inquire](https://www.labx.com/item/vwr-1171md-recirculating-chiller/DIS-40039-SKU1512DDDCIRC) | inquire | Used | 2026-12-17 04:17 | check |
| C-RAD | LabX | [Used PolyScience 1155 Recirculating Chiller $250.00 USD](https://www.labx.com/item/polyscience-1155-recirculating-chiller/DIS-50372-A204167) | $250 | Used | 2026-12-17 04:17 | check |
| C-RAD | LabX | [Used Agilent Technologies Recirculating Chiller $2,000.00 USD](https://www.labx.com/item/agilent-technologies-recirculating-chiller/DIS-50372-A207055) | $2,000 | Used | 2026-12-17 04:17 | check |
| C-RAD | LabX | [New Across C15-3-2L Circulating Chiller / Cooler Please Inquire](https://www.labx.com/item/across-c15-3-2l-circulating-chiller-cooler/DIS-5087-N1746) | inquire | New | 2026-12-17 04:20 | check |
| C-RAD | LabX | [Used BUCHI WATER RECIRCULATOR B-169 Please Inquire](https://www.labx.com/item/buchi-water-recirculator-b-169/DIS-37993-8295546) | inquire | Used | 2026-12-17 04:59 | check |
| C-RAD | LabX | [Used Caron CRS-101 Water Recirculator, 11 Gallon Tank, Programmable, U](https://www.labx.com/item/caron-crs-101-water-recirculator-11-gallon-tank/DIS-87999-3338242) | $129 | Used | 2026-12-17 04:59 | check |
| C-RAD | LabX | [Refurbished Thermo Scientific Haake A 10 Chilling Water Bath W/ SC100 ](https://www.labx.com/item/thermo-scientific-haake-a-10-chilling-water-bath-w-sc100/DIS-225824-ITEM-61153) | inquire | Refurbished | 2026-12-17 04:59 | check |
| C-RAD | LabX | [Not Specified Thermo Scientific Haake A 10 Chilling Water Bath W/ SC10](https://www.labx.com/item/thermo-scientific-haake-a-10-chilling-water-bath-w-sc100/DIS-225824-ITEM-60189) | inquire |  | 2026-12-17 04:59 | check |
| C-RAD | LabX | [Used Polyscience 3370 Recirculator Please Inquire](https://www.labx.com/item/polyscience-3370-recirculator/DIS-33944-89b58afb9466ddd0c77520b4ba4db1ca) | inquire | Used | 2026-12-17 04:59 | check |
| C-RAD | LabX | [Used Caron Condensate Recirculator Model CRSY102-1 Please Inquire](https://www.labx.com/item/caron-condensate-recirculator-model-crsy102-1/DIS-87816-69918) | inquire | Used | 2026-12-17 04:59 | check |
| C-RAD | LabX | [Refurbished Caron 6540-2 Photostability Chamber with Condensate Recirc](https://www.labx.com/item/caron-6540-2-photostability-chamber-with-condensate/DIS-87816-69149) | inquire | Refurbished | 2026-12-17 04:59 | check |
| C-RAD | LabX | [Used Neslab HX-75 Coolflow Refrigerated Recirculator - Semiconductor C](https://www.labx.com/item/neslab-hx-75-coolflow-refrigerated-recirculator/87999-3320585476) | $375 | Used | 2026-12-17 04:59 | check |
| C-RAD | LabX | [Refurbished Cole Parmer Polystat recirculating chiller -10C to 80C $1,](https://www.labx.com/item/cole-parmer-polystat-recirculating-chiller-10c-to-80c/DIS-86979-3404) | $1,950 | Refurbished | 2026-12-17 04:59 | check |
| C-RAD | LabX | [Used Rigaku ZSX Primus WD-XRF System w/ Industrial Chiller, PC & Acces](https://www.labx.com/item/rigaku-zsx-primus-wd-xrf-system-w-industrial-chiller-pc/DIS-225824-ITEM-54342) | inquire | Used | 2026-12-17 04:59 | check |
| C-RAD | GANCXADEBEBI.GE  | [S&A (TEYU) CWFL-1500 water chiller for 1.5 kW fiber laser](https://GANCXADEBEBI.GE/en/classified-ads/Professional-Equipment-15/Industrial-Equipment-121/Laser-water-cooled-system-for-1500W-Fiber-Laser-Machine-GEO1291088) | $1,700 | not stated | 2020-02-03 | check |
| S-LASER | LabX | [Refurbished Ophir VEGA laser power meter with 2 sensors: L30A-SH-V1 an](https://www.labx.com/item/ophir-vega-laser-power-meter-with-2-sensors-l30a-sh-v1-and/DIS-86979-4164) | $3,450 | Refurbished | 2026-12-17 04:17 | check |
| S-LASER | LabX | [New Okolab Laser Interlock Lid. Environmental Control Please Inquire](https://www.labx.com/item/okolab-laser-interlock-lid-environmental-control/DIS-226752-OKO-H203-LASERINTERLOCKLID) | inquire | New | 2026-12-17 04:19 | check |
| S-LASER | LabX | [New Okolab Laser Interlock Lid Incubator Controller Please Inquire](https://www.labx.com/item/okolab-laser-interlock-lid-incubator-controller/DIS-226752-OKO-UNO-LASER%20INTERLOCK%20LID) | inquire | New | 2026-12-17 04:19 | check |
| S-LASER | LabX | [New Okolab UNO-PLUS MINI Laser Interlock Lid Environmental Control Ple](https://www.labx.com/item/okolab-uno-plus-mini-laser-interlock-lid-environmental/DIS-226752-OKO-UNO-MINI-LASERINTERLOCKLID) | inquire | New | 2026-12-17 04:19 | check |
| S-LASER | LabX | [New Okolab Laser Interlock Lid for the H301-PRIOR-SP200/400/600 gas ch](https://www.labx.com/item/okolab-laser-interlock-lid-for-the-h301-prior-sp200-400-600/DIS-226752-OKO-H301-LASERINTERLOCKLID-PRIOR-SP200-400-600) | inquire | New | 2026-12-17 04:19 | check |
| S-LASER | LabX | [New Okolab Laser Interlock Lid compatible with chambers H301-NIKON-TI-](https://www.labx.com/item/okolab-laser-interlock-lid-compatible-with-chambers-h301/DIS-226752-OKO-H301-LASERINTERLOCKLID-2) | inquire | New | 2026-12-17 04:19 | check |
| S-LASER | LabX | [New Okolab Laser Interlock Lid. Temperature controlled conductive glas](https://www.labx.com/item/okolab-laser-interlock-lid-temperature-controlled/DIS-226752-OKO-H303-LASERINTERLOCKLID) | inquire | New | 2026-12-17 04:19 | check |
| S-LASER | LabX | [New Okolab Laser Interlock Lid. Temperature controlled conductive glas](https://www.labx.com/item/okolab-laser-interlock-lid-temperature-controlled/DIS-226752-OKO-H301-LASERINTERLOCKLID) | inquire | New | 2026-12-17 04:19 | check |
| S-LASER | LabX | [For Parts/Not Working Coherent OBIS FP 637 Fiber Laser 1254250 for Inv](https://www.labx.com/item/coherent-obis-fp-637-fiber-laser-1254250-for-invit/ESS-164809-145348103296) | $499 |  | 2026-12-17 04:57 | check |
| S-LASER | LabX | [Used Coherent OBIS LP 505 -30 LS Fiber Pigtailed Laser $1,750.00 USD](https://www.labx.com/item/coherent-obis-lp-505-30-ls-fiber-pigtailed-laser/ESS-164809-145762464897) | $1,750 | Used | 2026-12-17 04:57 | check |
| S-LASER | LabX | [Refurbished Coherent F-System Fiber Coupled Diode Laser System, 630-10](https://www.labx.com/item/coherent-f-system-fiber-coupled-diode-laser-system-630/DIS-86979-3122) | $1,150 | Refurbished | 2026-12-17 04:57 | check |
| S-LASER | LabX | [Refurbished Coherent LM2500 beam position sensing thermopile sensor $9](https://www.labx.com/item/coherent-lm2500-beam-position-sensing-thermopile-sensor/DIS-86979-3168) | $950 | Refurbished | 2026-12-17 04:57 | check |
| S-LASER | LabX | [Refurbished Coherent PM10K thermopile sensor head with EPM1000 power m](https://www.labx.com/item/coherent-pm10k-thermopile-sensor-head-with-epm1000-power/DIS-86979-3167) | $1,500 | Refurbished | 2026-12-17 04:57 | check |
| S-LASER | LabX | [Used Edmund Optics, NRC, Ophir Assorted Optomechanical $49.50 USD](https://www.labx.com/item/edmund-optics-nrc-ophir-assorted-optomechanical/ESS-234889-358166191214) | $50 | Used | 2026-12-17 04:57 | check |
| S-LASER | LabX | [New Newport Ophir 10 pJ to 180 nJ Silicon Photodiode E $679.60 USD](https://www.labx.com/item/newport-ophir-10-pj-to-180-nj-silicon-photodiode-e/ESS-234889-357737683082) | $680 | New | 2026-12-17 04:57 | check |
| S-LASER | LabX | [Used NoIR Laser Company Laser Safety Glasses $41.00 USD](https://www.labx.com/item/noir-laser-company-laser-safety-glasses/ESS-90913-307311102447) | $41 | Used | 2026-12-17 04:58 | check |
| S-LASER | LabX | [Used NoIR LaserShield Laser Safety Glasses Set 180-532n $79.00 USD](https://www.labx.com/item/noir-lasershield-laser-safety-glasses-set-180-532n/ESS-234889-820397953242) | $79 | Used | 2026-12-17 04:58 | check |
| P-HEAT400 | LabX | [Used Torrey Pines Scientific Echoterm (IC35) Hot Plate/Stirring Hot Pl](https://www.labx.com/item/torrey-pines-scientific-echoterm-ic35-hot-plate-stirring/DIS-86647-35670) | inquire | Used | 2026-12-17 04:17 | check |
| P-HEAT400 | LabX | [Used Torrey Pines Scientific Echoterm (SC25XR) Hot Plate/Stirring Hot ](https://www.labx.com/item/torrey-pines-scientific-echoterm-sc25xr-hot-plate-stirring/DIS-86647-35671) | inquire | Used | 2026-12-17 04:17 | check |
| P-HEAT400 | LabX | [Used Barnstead 4 Hot Plate Magnetic Stirrer Model 524C $500.00 USD](https://www.labx.com/item/barnstead-4-hot-plate-magnetic-stirrer-model-524c/DIS-72103-250091) | $500 | Used | 2026-12-17 04:17 | check |
| P-HEAT400 | LabX | [New Velp AREX 5 Advance Hot Plate Stirrer SC20510584 $1,333.69 USD](https://www.labx.com/item/velp-arex-5-advance-hot-plate-stirrer-sc20510584/41276-velp-sc20510584) | $1,334 | New | 2026-12-17 04:17 | check |
| P-HEAT400 | LabX | [New Velp AREX 5 Advance Hot Plate Stirrer SA20510584 $1,274.54 USD](https://www.labx.com/item/velp-arex-5-advance-hot-plate-stirrer-sa20510584/41276-velp-sa20510584) | $1,275 | New | 2026-12-17 04:17 | check |
| P-HEAT400 | LabX | [New Velp AREX 5 Advance Hot Plate Stirrer F20510584 $1,197.27 USD](https://www.labx.com/item/velp-arex-5-advance-hot-plate-stirrer-f20510584/41276-velp-f20510584) | $1,197 | New | 2026-12-17 04:17 | check |
| P-HEAT400 | LabX | [New Velp AREC 10 Advance Ceramic Hot Plate Stirrer SC20510692 $1,894.6](https://www.labx.com/item/velp-arec-10-advance-ceramic-hot-plate-stirrer-sc20510692/41276-velp-sc20510692) | $1,895 | New | 2026-12-17 04:17 | check |
| P-HEAT400 | LabX | [New Velp AREC 10 Advance Ceramic Hot Plate Stirrer SA20510692 $1,806.8](https://www.labx.com/item/velp-arec-10-advance-ceramic-hot-plate-stirrer-sa20510692/41276-velp-sa20510692) | $1,807 | New | 2026-12-17 04:17 | check |
| P-HEAT400 | LabX | [New Velp AREC 10 Advance Ceramic Hot Plate Stirrer F20510692 $1,742.00](https://www.labx.com/item/velp-arec-10-advance-ceramic-hot-plate-stirrer-f20510692/41276-velp-f20510692) | $1,742 | New | 2026-12-17 04:17 | check |
| P-HEAT400 | LabX | [New Velp AREC 7 Advance Ceramic Hot Plate Stirrer SC20510682 $1,333.69](https://www.labx.com/item/velp-arec-7-advance-ceramic-hot-plate-stirrer-sc20510682/41276-velp-sc20510682) | $1,334 | New | 2026-12-17 04:17 | check |
| P-HEAT400 | LabX | [New Velp AREC 7 Advance Ceramic Hot Plate Stirrer SA20510682 $1,274.54](https://www.labx.com/item/velp-arec-7-advance-ceramic-hot-plate-stirrer-sa20510682/41276-velp-sa20510682) | $1,275 | New | 2026-12-17 04:17 | check |
| P-HEAT400 | LabX | [Used Hot Plate Stirrer Please Inquire](https://www.labx.com/item/hot-plate-stirrer/DIS-87025-260320) | inquire | Used | 2026-12-17 04:59 | check |
| P-HEAT400 | LabX | [Used Thermo Scientific Super-Nuova SP88857190 Hot Plate/Stirring Hot P](https://www.labx.com/item/thermo-scientific-super-nuova-sp88857190-hot-plate-stirring/DIS-86647-29716) | inquire | Used | 2026-12-17 04:59 | check |
| P-HEAT400 | LabX | [Used Hotplate Stirrer, 30x30cm, Analogue, SB302, CB302 12"" x 12"" Hot](https://www.labx.com/item/hotplate-stirrer-30x30cm-analogue-sb302-cb302-12-x-12-hot/DIS-87025-251014) | inquire | Used | 2026-12-17 04:59 | check |
| P-HEAT400 | LabX | [Used ECHOTHERM SINGLE STIRRING POSITION ANALOG STIRRERS, HOT PLATES A](https://www.labx.com/item/echotherm-single-stirring-position-analog-stirrers-hot/DIS-87025-258532) | inquire | Used | 2026-12-17 04:59 | check |
| P-HEAT400 | LabX | [Used ECHOTHERM HP40 AND HS40 FULLY PROGRAMMABLE DIGITAL HOT PLATES AN](https://www.labx.com/item/echotherm-hp40-and-hs40-fully-programmable-digital-hot/DIS-87025-260314) | inquire | Used | 2026-12-17 04:59 | check |
| P-HEAT400 | LabX | [Used ECHOTHERM HP60, HS60, HP61 AND HS61 FULLY PROGRAMMABLE DIGITAL H](https://www.labx.com/item/echotherm-hp60-hs60-hp61-and-hs61-fully-programmable/DIS-87025-258457) | inquire | Used | 2026-12-17 04:59 | check |
| P-HEAT400 | LabX | [Used 5 AND 9 STIRRING POSITION ANALOG STIRRERS AND STIRRING HOT PLATES](https://www.labx.com/item/5-and-9-stirring-position-analog-stirrers-and-stirring-hot/DIS-87025-257475) | inquire | Used | 2026-12-17 04:59 | check |
| P-HEAT400 | LabX | [Used ECHOTHERMâ¢ HS70 CORROSION-RESISTANT FULLY PROGRAMMABLE DIGITAL ](https://www.labx.com/item/echotherm-hs70-corrosion-resistant-fully-programmable/DIS-87025-257469) | inquire | Used | 2026-12-17 04:59 | check |
| X-CONTROLS | LabX | [Used VScom TaskRunner NEXCOM NISE 3140 Industrial PC – $499.99 USD](https://www.labx.com/item/vscom-taskrunner-nexcom-nise-3140-industrial-pc/ESS-72774-206753864275) | $500 | Used | 2026-12-17 04:59 | check |
| X-CONTROLS | LabX | [New Thermo Scientific Omni FTIR CEMS Industrial PC Axi $1,999.99 USD](https://www.labx.com/item/thermo-scientific-omni-ftir-cems-industrial-pc-axi/ESS-72774-202855968435) | $2,000 | New | 2026-12-17 04:59 | check |
| X-CONTROLS | LabX | [Used ADVANTECH UNO-248G Industrial PC - New, Unused - 1120258434 $980.](https://www.labx.com/item/advantech-uno-248g-industrial-pc-new-unused-1120258434/87999-1120258434) | $980 | Used | 2026-12-17 04:59 | check |
| X-CONTROLS | LabX | [Used ADVANTECH UNO-248G Industrial PC - New, Unused - 1120258434 $980.](https://www.labx.com/item/advantech-uno-248g-industrial-pc-new-unused-1120258434/79143-1120258434) | $980 | Used | 2026-12-17 04:59 | check |
| X-CONTROLS | LabX | [Used InoNet Concepion-Cx2 M3701CAW Industrial PC 6–32V $499.99 USD](https://www.labx.com/item/inonet-concepion-cx2-m3701caw-industrial-pc-6-32v/ESS-72774-205799215384) | $500 | Used | 2026-12-17 04:59 | check |
| X-CONTROLS | LabX | [Used InoNet Mayflower-ID i3-8100W-02 Industrial PC 10-P $499.99 USD](https://www.labx.com/item/inonet-mayflower-id-i3-8100w-02-industrial-pc-10-p/ESS-72774-206631769921) | $500 | Used | 2026-12-17 04:59 | check |
| X-GAS | LabX | [Refurbished Illinois 830/410 Oxygen Monitor $4,900.00 USD](https://www.labx.com/item/illinois-830-410-oxygen-monitor/DIS-86979-1765) | $4,900 | Refurbished | 2026-12-17 04:17 | check |
| X-GAS | LabX | [Refurbished Mbraun Combi-Analyzer Oxygen monitor $2,450.00 USD](https://www.labx.com/item/mbraun-combi-analyzer-oxygen-monitor/DIS-86979-2502) | $2,450 | Refurbished | 2026-12-17 04:17 | check |
| X-GAS | LabX | [Used RESEARCH INSTRUMENTS OXYGEN MONITOR 648 Please Inquire](https://www.labx.com/item/research-instruments-oxygen-monitor-648/DIS-37993-8286822) | inquire | Used | 2026-12-17 04:17 | check |
| X-GAS | LabX | [New PureAire Explosion Proof Oxygen Monitor 99020 Please Inquire](https://www.labx.com/item/pureaire-explosion-proof-oxygen-monitor-99020/LV42325953) | inquire | New | 2026-12-17 04:17 | check |
| X-GAS | LabX | [New Plas-Labs Oxygen Monitor 800-O2-Monitor Please Inquire](https://www.labx.com/item/plas-labs-oxygen-monitor-800-o2-monitor/41276-plas-labs-800-O2-Monitor) | inquire | New | 2026-12-17 04:17 | check |
| X-GAS | LabX | [New PureAire Oxygen Monitor KF25, 0-25% 99035 $3,063.40 USD](https://www.labx.com/item/pureaire-oxygen-monitor-kf25-0-25-99035/LV42325950) | $3,063 | New | 2026-12-17 04:17 | check |
| X-GAS | LabX | [New PureAire Water-Resistant Oxygen Monitor with 10+ Year Sensor 99118](https://www.labx.com/item/pureaire-water-resistant-oxygen-monitor-with-10-year-sensor/41276-pureaire-99118) | $3,848 | New | 2026-12-17 04:17 | check |
| X-GAS | LabX | [New PureAire Oxygen Monitor KF25, 0-25% Universal Power Supply 99128 $](https://www.labx.com/item/pureaire-oxygen-monitor-kf25-0-25-universal-power-supply/41276-pureaire-99128) | $3,063 | New | 2026-12-17 04:17 | check |
| X-GAS | LabX | [New PureAire Explosion Proof Oxygen Monitor, 0-25%, Incl 10+ Year Sens](https://www.labx.com/item/pureaire-explosion-proof-oxygen-monitor-0-25-incl-10-year/41276-pureaire-99132) | $4,510 | New | 2026-12-17 04:17 | check |
| X-GAS | LabX | [Used Wave Biotech DOOPT20 Fiber Optic Dissolved Oxygen Monitor for Cel](https://www.labx.com/item/wave-biotech-doopt20-fiber-optic-dissolved-oxygen-monitor/DIS-228186-01903-110035118) | inquire | Used | 2026-12-17 04:17 | check |
| X-GAS | LabX | [Refurbished MKS 1259C Mass Flow Controller $450.00 USD](https://www.labx.com/item/mks-1259c-mass-flow-controller/DIS-86979-1004) | $450 | Refurbished | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Refurbished Tylan General FM3911V Mass Flow Controller Please Inquire](https://www.labx.com/item/tylan-general-fm3911v-mass-flow-controller/DIS-86979-1008) | inquire | Refurbished | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Refurbished Tylan FC-260 Mass Flow Controller $200.00 USD](https://www.labx.com/item/tylan-fc-260-mass-flow-controller/DIS-86979-1007) | $200 | Refurbished | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Refurbished STEC SEC-4400SC Mass Flow Controller $300.00 USD](https://www.labx.com/item/stec-sec-4400sc-mass-flow-controller/DIS-86979-1006) | $300 | Refurbished | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Refurbished MKS 2258A-00100RV Mass Flow Controller $350.00 USD](https://www.labx.com/item/mks-2258a-00100rv-mass-flow-controller/DIS-86979-1005) | $350 | Refurbished | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Refurbished MKS 1258B-00100SK Mass Flow Controller $375.00 USD](https://www.labx.com/item/mks-1258b-00100sk-mass-flow-controller/DIS-86979-1003) | $375 | Refurbished | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Refurbished Millipore FC-2900V Mass Flow Controller $650.00 USD](https://www.labx.com/item/millipore-fc-2900v-mass-flow-controller/DIS-86979-1002) | $650 | Refurbished | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Used MKS GE50A004103SBV020 Mass Flow Controller MFC Arg $199.99 USD](https://www.labx.com/item/mks-ge50a004103sbv020-mass-flow-controller-mfc-arg/ESS-72774-206706337703) | $200 | Used | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Used Alicat MCRQ-500SLPM-D Mass Flow Controller $1,200.00 USD](https://www.labx.com/item/alicat-mcrq-500slpm-d-mass-flow-controller/scp-252578-5941018) | $1,200 | Used | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Used Unit Instruments UFC-1100A Mass Flow Controller £400.00 GBP](https://www.labx.com/item/unit-instruments-ufc-1100a-mass-flow-controller/DIS-225824-ITEM-47780) | inquire | Used | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Used Brooks MF Series Mass Flow Controller MF531AAA201E40A $850.00 USD](https://www.labx.com/item/brooks-mf-series-mass-flow-controller-mf531aaa201e40a/DIS-248984-b306929acb1311e9ec16d3c7797bfd8d) | $850 | Used | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Used Brooks MF Series Mass Flow Controller MF531AB42D1E30A $850.00 USD](https://www.labx.com/item/brooks-mf-series-mass-flow-controller-mf531ab42d1e30a/DIS-248984-7e36bf3a4144c41ba0ddaff6f9caff33) | $850 | Used | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Used Neutronics Oxygen Analyzer $1,000.00 USD](https://www.labx.com/item/neutronics-oxygen-analyzer/DIS-50372-165952) | $1,000 | Used | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Used Neutronics Portable Oxygen Analyzer $1,000.00 USD](https://www.labx.com/item/neutronics-portable-oxygen-analyzer/DIS-50372-132717) | $1,000 | Used | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Used Oxygen Meter Beckman 0260 Beckman Oxygen Analyzer Please Inquire](https://www.labx.com/item/oxygen-meter-beckman-0260-beckman-oxygen-analyzer/DIS-87025-248659) | inquire | Used | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Used Panametrics Oxygen Analyzer Sample System $1,000.00 USD](https://www.labx.com/item/panametrics-oxygen-analyzer-sample-system/DIS-50372-162945) | $1,000 | Used | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Used Panametrics Oxygen Analyzer Sample System $1,000.00 USD](https://www.labx.com/item/panametrics-oxygen-analyzer-sample-system/DIS-50372-165206) | $1,000 | Used | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Used Teledyne ISCO AX300 Oxygen Analyzer $101.00 USD](https://www.labx.com/item/teledyne-isco-ax300-oxygen-analyzer/ESS-90913-307306452116) | $101 | Used | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Refurbished Delta Series 100 Oxygen Analyzer $1,650.00 USD](https://www.labx.com/item/delta-series-100-oxygen-analyzer/DIS-86979-1760) | $1,650 | Refurbished | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Used BECKMAN OXYGEN ANALYZER 0M-11 Please Inquire](https://www.labx.com/item/beckman-oxygen-analyzer-0m-11/DIS-37993-8296932) | inquire | Used | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Refurbished Illinois Instruments 810 trace oxygen analyzer $2,600.00 U](https://www.labx.com/item/illinois-instruments-810-trace-oxygen-analyzer/DIS-86979-2735) | $2,600 | Refurbished | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Refurbished Illinois Instruments 910 trace oxygen analyzer $2,950.00 U](https://www.labx.com/item/illinois-instruments-910-trace-oxygen-analyzer/DIS-86979-2734) | $2,950 | Refurbished | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Used Used Panmetric Oxygen Analyzer Sample System For Sale Please Inqu](https://www.labx.com/item/used-panmetric-oxygen-analyzer-sample-system-for-sale/DIS-39092-6765) | inquire | Used | 2026-12-17 04:18 | check |
| X-GAS | LabX | [New BC Biomedical OGX-1800-A Oxygen Analyzer $395.00 USD](https://www.labx.com/item/bc-biomedical-ogx-1800-a-oxygen-analyzer/ESS-90913-286688944073) | $395 | New | 2026-12-17 04:18 | check |
| X-GAS | LabX | [Used Alicat Scientific LCR-10LPM-D Mass Flow Controller $250.00 USD](https://www.labx.com/item/alicat-scientific-lcr-10lpm-d-mass-flow-controller/DIS-50372-A197887) | $250 | Used | 2026-12-17 04:58 | check |
| X-GAS | LabX | [Used Alicat PCRS-500PSIG-D-20X124-SE Rolamite Pressure Controller 0-30](https://www.labx.com/item/alicat-pcrs-500psig-d-20x124-se-rolamite-pressure/scp-252578-5969705) | $950 | Used | 2026-12-17 04:58 | check |
| X-GAS | LabX | [Used Alicat M-3000SLPM-D 3000 SLPM Gas Mass Flow Meter Air – Unused w/](https://www.labx.com/item/alicat-m-3000slpm-d-3000-slpm-gas-mass-flow-meter-air/scp-257018-5951360) | $950 | Used | 2026-12-17 04:58 | check |
| X-GAS | LabX | [New PureAire PureAire Trace Oxygen Analyzer 0-1000ppm 99097 $5,575.60 ](https://www.labx.com/item/pureaire-pureaire-trace-oxygen-analyzer-0-1000ppm-99097/LV42325960) | $5,576 | New | 2026-12-17 04:58 | check |
| X-GAS | LabX | [New Plas-Labs Digital Trace Oxygen Analyzer 800-DOI Please Inquire](https://www.labx.com/item/plas-labs-digital-trace-oxygen-analyzer-800-doi/41276-plas-labs-800-DOI) | inquire | New | 2026-12-17 04:58 | check |
| X-GAS | eBay | Trace O2 analyzer (ppm) Alpha Omega Series 3000 | $650 + $28 | used | 2026-12-11 15:42 | yes |
| X-POWDER | LabX | [Used Bullard 608 150 8260 PAPRFC3 HEPA Filters PAPR $300.00 USD](https://www.labx.com/item/bullard-608-150-8260-paprfc3-hepa-filters-papr/DIS-248984-b1156a83ca579050fc8f3b8a3c961e66) | $300 | Used | 2026-12-17 04:21 | check |
| X-POWDER | LabX | [Used 3M Air-Mate HEPA Respirator (PAPR) Blower-Filter Unit Please Inqu](https://www.labx.com/item/3m-air-mate-hepa-respirator-papr-blower-filter-unit/DIS-33944-5935a007ffb90c5468453d12fa4a6d7e) | inquire | Used | 2026-12-17 04:21 | check |
| X-POWDER | LabX | [Used Bullard EVA PAPR Blower Respirators Case of 36 for Respiratory Pr](https://www.labx.com/item/bullard-eva-papr-blower-respirators-case-of-36-for/87999-3372653) | $500 | Used | 2026-12-17 04:21 | check |
| X-POWDER | LabX | [Used 3M Air-Mate HEPA Respirator (PAPR) Unit with Head Cover (Regular ](https://www.labx.com/item/3m-air-mate-hepa-respirator-papr-unit-with-head-cover/DIS-33944-a73d369b273e0c62fe7882a6501e7cdd) | inquire | Used | 2026-12-17 04:21 | check |
| X-POWDER | LabX | [Used 3M Breathe Easy 022-00-03 PAPR Turbo Units, Lot of 5 $595.00 USD](https://www.labx.com/item/3m-breathe-easy-022-00-03-papr-turbo-units-lot-of-5/DIS-50372-A228005) | $595 | Used | 2026-12-17 04:21 | check |
| X-POWDER | LabX | [Used 3M Air-Mate HEPA Respirator (PAPR) Unit with Head Cover and Back ](https://www.labx.com/item/3m-air-mate-hepa-respirator-papr-unit-with-head-cover-and/DIS-33944-321b8c39239432b2bd1f0fd2636c2992) | inquire | Used | 2026-12-17 04:21 | check |
| X-POWDER | LabX | [Used 3M Versaflo TR-600 PAPR Kit with Battery and M-Series Helmet, No ](https://www.labx.com/item/3m-versaflo-tr-600-papr-kit-with-battery-and-m-series/DIS-50372-A214058) | $500 | Used | 2026-12-17 04:21 | check |
| X-POWDER | LabX | [Used Bullard EVA20TIC PAPRs Complete Respiratory System $1,250.00 USD](https://www.labx.com/item/bullard-eva20tic-paprs-complete-respiratory-system/DIS-248984-3f70b3b83958e80a52cc9a1e1bdf3cce) | $1,250 | Used | 2026-12-17 04:21 | check |
| X-POWDER | LabX | [Used ULINE Flammable Storage Cabinet Please Inquire](https://www.labx.com/item/uline-flammable-storage-cabinet/DIS-84613-38009) | inquire | Used | 2026-12-17 04:58 | check |
| X-POWDER | LabX | [Used Flammable Storage Cabinet Please Inquire](https://www.labx.com/item/flammable-storage-cabinet/DIS-85958-2693) | inquire | Used | 2026-12-17 04:58 | check |
| X-POWDER | LabX | [Used Securall Flammable Storage Cabinet $250.00 USD](https://www.labx.com/item/securall-flammable-storage-cabinet/DIS-50372-A203716) | $250 | Used | 2026-12-17 04:58 | check |
| X-POWDER | LabX | [Used Securall Flammable Storage Cabinet $500.00 USD](https://www.labx.com/item/securall-flammable-storage-cabinet/DIS-101429-1096467) | $500 | Used | 2026-12-17 04:58 | check |
| X-POWDER | LabX | [Used Capsacorp Flammable Storage Cabinet $500.00 USD](https://www.labx.com/item/capsacorp-flammable-storage-cabinet/DIS-50372-417439) | $500 | Used | 2026-12-17 04:58 | check |
| X-POWDER | LabX | [Used Capsacorp Flammable Storage Cabinet $500.00 USD](https://www.labx.com/item/capsacorp-flammable-storage-cabinet/DIS-50372-417438) | $500 | Used | 2026-12-17 04:58 | check |
| X-POWDER | LabX | [Used 4' Flammable Storage Cabinet(104222) $540.00 USD](https://www.labx.com/item/4-flammable-storage-cabinet-104222/DIS-84552-104222) | $540 | Used | 2026-12-17 04:58 | check |
| X-POWDER | LabX | [Used Justrite 25315 Flammable Storage Cabinet $795.00 USD](https://www.labx.com/item/justrite-25315-flammable-storage-cabinet/DIS-88334-BB3374718) | $795 | Used | 2026-12-17 04:58 | check |
| X-POWDER | LabX | [Used ULINE Chemical Waste Flammable Storage Cabinet $500.00 USD](https://www.labx.com/item/uline-chemical-waste-flammable-storage-cabinet/DIS-50372-A221958) | $500 | Used | 2026-12-17 04:58 | check |
| X-POWDER | LabX | [Used Justrite Suregrip EX Flammable Storage Cabinet $400.00 USD](https://www.labx.com/item/justrite-suregrip-ex-flammable-storage-cabinet/DIS-248984-f60f44bb91d666a3370d711de419f58c) | $400 | Used | 2026-12-17 04:58 | check |
| X-POWDER | LabX | [Used Kewaunee Scientific G66C352236 Flammable Storage Cabinet 36in $47](https://www.labx.com/item/kewaunee-scientific-g66c352236-flammable-storage-cabinet/DIS-50372-A223454) | $475 | Used | 2026-12-17 04:58 | check |
| X-POWDER | LabX | [Used SecurAll C360 Flammable Storage Cabinet 60 Gallon $400.00 USD](https://www.labx.com/item/securall-c360-flammable-storage-cabinet-60-gallon/DIS-50372-A208586) | $400 | Used | 2026-12-17 04:58 | check |
| H-MIGP | LabX | [Used LaserStar 1900 iWeld Industrial Manual Laser Welder €23,000.00 EU](https://www.labx.com/item/laserstar-1900-iweld-industrial-manual-laser-welder/DIS-101429-1057002) | inquire | Used | 2026-12-17 04:57 | check |
| H-MIGP | LabX | [Used Miller Electric Mfg. Co. SRH-333 Welder $950.00 USD](https://www.labx.com/item/miller-electric-mfg-co-srh-333-welder/DIS-101429-1096514) | $950 | Used | 2026-12-17 04:58 | check |
| H-MIGP | LabX | [Used Terumo BCT SCDIIB Sterile Tubing Welder $9,750.00 USD](https://www.labx.com/item/terumo-bct-scdiib-sterile-tubing-welder/DIS-49376-e0a7bae6e2c6cf7c8ae22d1a07509417) | $9,750 | Used | 2026-12-17 04:58 | check |
| H-MIGP | LabX | [Used Terumo BCT SCD 11B Sterile Tubing Welder - NEW IN PCKG. $13,750.0](https://www.labx.com/item/terumo-bct-scd-11b-sterile-tubing-welder-new-in-pckg/DIS-49376-d0786288f2180a1d62bee6eed45a2b11) | $13,750 | Used | 2026-12-17 04:58 | check |
| H-MIGP | LabX | [Refurbished Sunstone Engineering CD200DP-A and WH2125A parallel gap we](https://www.labx.com/item/sunstone-engineering-cd200dp-a-and-wh2125a-parallel-gap/DIS-86979-4845) | $8,500 | Refurbished | 2026-12-17 04:59 | check |
| H-MIGP | LabX | [Refurbished Sartorius BioWelder TC Sterile Tubing Welder $6,996.00 USD](https://www.labx.com/item/sartorius-biowelder-tc-sterile-tubing-welder/63231-34549) | $6,996 | Refurbished | 2026-12-17 04:59 | check |
| H-MIGP | LabX | [Refurbished Terumo TSCD-II Sterile Tube Welder $7,475.00 USD](https://www.labx.com/item/terumo-tscd-ii-sterile-tube-welder/DIS-63231-32892) | $7,475 | Refurbished | 2026-12-17 04:59 | check |
| H-MIGP | LabX | [Used Sartorius Biowelder TC Sterile Tube Welder $14,000.00 USD](https://www.labx.com/item/sartorius-biowelder-tc-sterile-tube-welder/DIS-248984-a9c82bccd0a1af4da7d59c577ce9113d) | $14,000 | Used | 2026-12-17 04:59 | check |
| H-MIGP | LabX | [Used Terumo TSCD II Tube Welder Please Inquire](https://www.labx.com/item/terumo-tscd-ii-tube-welder/scp-74380-5808615) | inquire | Used | 2026-12-17 04:59 | check |
| H-MIGP | eBay / Machinio | Used TIG welder Miller Dynasty 200/210 | $2,650 | used |  | other route |
| H-MIGP | eBay / Machinio | Used CMT-capable welding power source Fronius TPS/i with CMT | $13,000 | used |  | other route |
| H-MIGP | CyberWeld | [AC/DC TIG welder package, 120/240 V Miller Syncrowave 212 (907939)](https://store.cyberweld.com/products/miller-syncrowave-212-air-cooled-) | $2,939 | new | 2026-12-16 21:26 | other route |
| H-MIGP | CyberWeld | [MIG welder Lincoln POWER MIG 211i (K6080-1)](https://store.cyberweld.com/products/lincoln-power-mig-211i-mig-welder) | $1,599 | new | 2026-12-16 21:26 | other route |
| H-MIGP | CyberWeld | [MIG welder ESAB Rogue EM 210 PRO](https://store.cyberweld.com/products/esab-rogue-em-210-pro-mig-welder-) | $1,386 | new | 2026-12-16 21:26 | other route |
| H-MIGP | Machineseeker | [Fronius TPS 4000 CMT TransPulsSynergic](https://www.machineseeker.ie/fronius-tps+4000+cmt+transpulssynergic/i-16532901) | $5,100 | used, refurbished | last updated 202 | check |
| H-MIGP | Machineseeker | [Fronius TPS 2700 TransPuls Synergic](https://www.machineseeker.com/fronius+%23+tps+2700+trans+puls+synergic-mig+mag+welding+270a+tps+2700+tpsi/i-18145091) | $3,013 | as good as new (ex-displ | seen 2026-12-16 | check |
| H-MIGP | Machineseeker | [Fronius TPS 270i Puls](https://www.machineseeker.com/fronius+270i+puls+schweissger%C3%A4t-mig+mag+270a+vollaustattung+%23%23%23%23%23%23%23%23%23%23/i-18916621) | $4,309 | used, excellent | seen 2026-12-16 | check |
| H-MIGP | Machineseeker | [Fronius TPS 3200 TransPuls Synergic](https://www.machineseeker.com/fronius+tps+3200+puls+mig+mag+%23%23+top-trans+puls+synergic+320a+%2F+verf%C3%BCgbar/i-18914601) | $4,297 | as good as new (ex-displ | seen 2026-12-16 | check |
| H-MIGP | Machineseeker | [Fronius TPS 4000 CMT robot set](https://www.machineseeker.com/fronius+tps+4000+cmt+%2A+austria+%2A-fronius+welding+machine+400+a/i-6706738) | $5,713 | reconditioned | seen 2026-12-16 | check |
| H-MIGP | Machineseeker | [Fronius TPS CMT 2700/4000/5000 pulse (robot or manual)](https://www.machineseeker.com/%2A+fronius+welding+pulse+robot+or+hand+%2A-tps+cmt+2700+4000+5000+mig+mag/i-6986379) | $6,037 | as good as new (ex-displ | seen 2026-12-16 | check |
| H-MIGP | Machineseeker | [Fronius TransPuls Synergic 5000 (2003)](https://www.machineseeker.com/fronius-transpuls+synergic+5000+schwei%C3%9Fger%C3%A4t/i-14030191) | $3,186 | used, good | seen 2026-12-16 | check |
| H-MIGP | Machineseeker | [Fronius TransPulsSynergic TPS 330 (c. 2000)](https://www.machineseeker.com/fronius-transpulssynergic+-+tps+330/i-21615553) | $2,160 | used | seen 2026-12-16 | check |
| E-BOOTH | LabX | [Used Nederman Fume Extractor $750.00 USD](https://www.labx.com/item/nederman-fume-extractor/DIS-50372-391460) | $750 | Used | 2026-12-17 04:18 | check |
| E-BOOTH | LabX | [New Wall Mounted Fume Extractor $3,771.00 USD](https://www.labx.com/item/wall-mounted-fume-extractor/DIS-239114-SS-300-SKY) | $3,771 | New | 2026-12-17 04:18 | check |
| E-BOOTH | LabX | [Used BAOSHISHAN X1001 Mini Fume Extractor $500.00 USD](https://www.labx.com/item/baoshishan-x1001-mini-fume-extractor/DIS-50372-A209832) | $500 | Used | 2026-12-17 04:18 | check |
| E-BOOTH | LabX | [Used BAOSHISHAN X1001 Mini Fume Extractor $3,000.00 USD](https://www.labx.com/item/baoshishan-x1001-mini-fume-extractor/DIS-50372-A209777) | $3,000 | Used | 2026-12-17 04:18 | check |
| E-BOOTH | LabX | [Used Fumex Fume Extractor, Model FA2 Please Inquire](https://www.labx.com/item/fumex-fume-extractor-model-fa2/DIS-43048-41348) | inquire | Used | 2026-12-17 04:18 | check |
| E-BOOTH | LabX | [Used Markem Fume Extractor, Model ES500 Please Inquire](https://www.labx.com/item/markem-fume-extractor-model-es500/DIS-43048-41346) | inquire | Used | 2026-12-17 04:18 | check |
| E-BOOTH | LabX | [Used Fumex FA2HDSS Fume Extractor - Scrap $800.00 USD](https://www.labx.com/item/fumex-fa2hdss-fume-extractor-scrap/DIS-101429-670294) | $800 | Used | 2026-12-17 04:18 | check |
| E-BOOTH | LabX | [New Winged Sentry Benchtop Fume Extractor $2,365.00 USD](https://www.labx.com/item/winged-sentry-benchtop-fume-extractor/DIS-239114-SS-300-WSL) | $2,365 | New | 2026-12-17 04:18 | check |
| E-BOOTH | LabX | [Used Portable Dust Collector/Fume Extractor Please Inquire](https://www.labx.com/item/portable-dust-collector-fume-extractor/DIS-66078-13142) | inquire | Used | 2026-12-17 04:18 | check |
| E-BOOTH | LabX | [Used Fume Extractor Hood For Industrial Kitchen $150.00 USD](https://www.labx.com/item/fume-extractor-hood-for-industrial-kitchen/DIS-101429-554841) | $150 | Used | 2026-12-17 04:18 | check |
| E-BOOTH | LabX | [Used Domino Fume Extractor, Model FE-60 Please Inquire](https://www.labx.com/item/domino-fume-extractor-model-fe-60/DIS-43048-41345) | inquire | Used | 2026-12-17 04:18 | check |
<!-- END used -->
