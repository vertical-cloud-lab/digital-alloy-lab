# Vendor search for the clamp concepts (#646)

These are the catalog parts behind the concept table in [`README.md`](README.md) §3, searched on 2026-12-23. Each price
is one of three kinds:
- **read:** seen on the vendor's or a distributor's page;
- **listing:** seen only in a search result, because the page blocked automated reads (Zoro, McMaster, Ideal Vacuum,
  Festo, Dixon, RS, Motion, Tameson and Turck did);
- **not read:** no price found.

Nothing was quoted or ordered. Prices are list prices for one unit, before shipping and tax. The parts the
twist-collar cup actually uses, with their links, are in [`BOM.md`](BOM.md).

## Clamps for B′'s 3 in tri-clamp (concept 1)

| Part | Price | How it closes, and on loss of air | Rating at 3 in | Notes |
|---|---|---|---|---|
| Steel & O'Brien 13MHHM-3 single-pin | not read | wing nut, 25 in·lb | 350 psi at 70 °F, 195 psi at 250 °F ([ratings](https://www.steelobrien.com/wp-content/uploads/2020/06/SOB-Clamp-Ratings.pdf)) | the rating assumes an elastomer gasket |
| Dixon 13MHP300 high-pressure, bolted | $47.32, read ([MRO Supply](https://www.mrosupply.com/safety/102684_13mhp300_dixon-sanitary-fittings/)) | two hex nuts, 20 ft·lb | 1000 / 800 psi | PTFE gaskets not recommended |
| Dixon Clever Clamp 13SCC-300 and -300L, self-locking lever | $80.88 (sold in 20s) and $74.98, listing ([KSC](https://kscdirect.com/itemDetail/9206397/3-clever-clamp-304ss-individually-boxed-20pcs-carton), [National Petroleum](https://nationalpetroleum.net/store/manufacturers/dixon-valve/dixon-valve-13scc-300l-13scc-series-clever-clamp-with-self-locking-lever)) | a lever with preset compression, no tools; settings for rubber or PTFE gaskets | 350 / 175 psi | about 1 lb ([flyer](https://media.dixonvalve.com/sites/default/files/documents/13scc-series_clever_clamp_flyer.pdf)) |
| GEA BUCK MC pneumatic docking ring | not read | pneumatic | — | DN100 and DN150 only ([GEA](https://www.gea.com/en/products/powder-handling/containment-valves/buck-containment-valve)) |

Every "pneumatic tri-clamp" result was a valve with clamp ends, not a clamp actuator. The Clever Clamp's lever is
the only 3 in clamp found that a robot could close, and the robot would still have to wrap its hinged band round a
hanging joint.

## KF clamps and doors (dropped)

| Part | Price | How it closes | Notes |
|---|---|---|---|
| MKS 100318806 toggle clamp, NW50, aluminum | $33, read ([MKS](https://www.mks.com/p/100318806)) | manual toggle, spring take-up, safety pin | for vacuum; metal-to-metal flanges |
| Agilent KQ50AR ratchet clamp, NW50 | $65.08 list, listing ([Agilent](https://www.agilent.com/store/ko_KR/Prod-KQ50AR/KQ50AR)) | manual ratchet | — |
| Ideal Vacuum fast-access door, ISO-K 100 | $1,350, listing ([Ideal Vacuum](https://www.idealvac.com/en-us/Blind-Doors/pl/2-92-2105-2108)) | manual knob, FKM O-ring | positive pressure not stated |
| WEH TW01 test connector | not read ([GlobalSpec](https://datasheets.globalspec.com/ds/WEH/type-tw01/9526fa7e-cafe-4657-b184-a7d2ae30bb17)) | pneumatic, for test fixtures | grips tube ends, not flanges |

MKS, Lesker, Ideal Vacuum, MDC and Edwards/Agilent sell only manual KF and ISO-K clamps. Vacuum doors rely on the
pressure difference to stay shut, so at +0.8 bar they would need a positive latch.

## Bayonet and quarter-turn couplings (concept 2)

| Part | Price | How it closes | Rating | Notes |
|---|---|---|---|---|
| Guillemin DN80, stainless, NBR seal (Tameson F24PU) | $155.70, listing ([Tameson](https://tameson.com/products/f24pu-guillemin-dn-80-stainless-steel-coupling-76-mm-hose-pillar-without-lock)) | symmetric quarter-turn | 16 bar | no vacuum rating; NBR is marginal at 130 °C |
| Walther-Präzision CN bayonet | not read ([DirectIndustry](https://www.directindustry.com/prod/walther-prazision/product-13755-375224.html)) | bayonet, clean break | 25 bar listed, not confirmed for CN | 25–100 mm, 1.4404 stainless |
| Dixon 300-D-SS 3 in cam-and-groove, 316 | $169–441 across sellers, listing ([Penn Tool](https://www.penntoolco.com/35164920/)) | two cam arms | 125 psi | vacuum not stated |
| BFM snap-in connector | not read | snap-in cuff | 0.1–1.66 bar ([limits](https://www.bfmfitting.com/hubfs/Documents%20-%20Guidelines/Quick-Reference-Limitations-Summary.pdf)) | 100 mm minimum: ruled out |

No catalog coupling combines 3 in, vacuum and 130 °C, and no bayonet KF fitting turned up. The twist collar is
therefore custom, built from catalog stock: an AS568 FKM O-ring, Ø6 dowels and C954 bar (`BOM.md`). The gland
follows Parker's O-Ring Handbook, ORD 5700, Design Table 4-2 (static radial), with a 20° lead-in that runs past the
O-ring ([handbook](https://www.marcorubber.com/downloads/Parker_O-Ring_Handbook_ORD_5700.pdf)).

## Lift actuators under 30 mm tall (concept 3)

| Part | Price | Action | Force | Height |
|---|---|---|---|---|
| Festo ADN-S-32-5-I-P (8076364) | €44.99, listing ([RS](https://ie.rs-online.com/web/p/pneumatic-piston-rod-cylinders/2595686)) | double-acting, 0.4–10 bar | 483 N at 6 bar, calculated from the bore | body 26.5 mm, 30.5 mm with the rod end ([catalog](https://docs.rs-online.com/14f3/A700000014064853.pdf)) |
| SMC CQ2B32-5DZ | $37.60 list, listing ([Motion](https://www.motion.com/products/sku/04804156)) | double-acting; spring-return versions exist for Ø12–40 at 5 or 10 mm stroke | 402 N at 0.5 MPa, 563 N at 0.7 MPa | body 28 mm, 35 mm with the rod end ([catalog](https://static.smc.eu/pdf/CQ2-D_EU.pdf)) |
| Festo ADN-S-63-5-I-P (5132653) | not read | double-acting | 1870 N | body 40 mm: too tall |
| Schunk VERO-S NSE mikro 49-13 zero-point module | not read | spring-locked; 6 bar of air opens it | 1.5 kN pull-down, 3–5 kN holding | Ø49 mm |

No bore of 50 mm or more fits in 30 mm. SMC's CQ2 at Ø50 and Ø63 starts at a 10 mm stroke, a 40.5 and 46 mm body,
and AirTAC's SDA 63 × 5 is 41 mm tall. Two ADN-S-32s give about 1 kN at 6 bar, short of the 1.19 kN a face seal
needs. The cell has no compressed air in any case (byu-vcl PR 353, `notes/atomizer_automation.md`).

## Latch and toggle clamps near 1 kN (concept 4)

| Part | Price | Action, and on loss of air | Force | Mass |
|---|---|---|---|---|
| DE-STA-CO 8051 pneumatic latch | $429.99, listing ([Zoro](https://www.zoro.com/de-sta-co-pneumatic-toggle-clamp-steel-8051/i/G523387333/); [specs](https://destaco.com/pneumatic-toggle-clamp-8051-8331/product/8051)) | 1.26 in bore. DE-STA-CO says its pneumatic toggle clamps stay locked on air loss ([807 series](https://www.destaco.com/clamping/pneumatic-clamping/pneumatic-toggle-clamp/standard-pneumatic-clamps-807)); the 8051's page doesn't say | 600 lbf (2.7 kN) holding, 409 lbf at 80 psi | 2.56 lb |
| Kipp K1548.01000 horizontal pneumatic clamp | $347.69, read ([MRO Supply](https://mrosupply.com/hydraulics-and-pneumatics/6224812_k154801000_kipp)) | double-acting, 2–6 bar; air-off behavior not stated | 1000–1500 N holding ([datasheet](https://www.marek.eu/data/katalogove-listy/kipp/K1548.pdf)) | 1.32 lb |
| McMaster 2489N3 air-powered hold-down | not read ([McMaster](https://www.mcmaster.com/product/2489N3/)) | the listing says it keeps its holding capacity if the air drops | 885 lb | — |
| DE-STA-CO 371 and 371-R manual latch | $40.85 and $81.01, listing ([Zoro](https://zoro.com/de-sta-co-latch-clamp-j-hook-750-lbs-258-in-371/i/G1184267)) | over-center; the -R adds a release lever | 3340 N | 0.69 / 0.85 kg ([datasheet](https://cdn.shopify.com/s/files/1/0164/8138/6596/files/Destaco_330_351_371_381_Series_data_sheet_1.pdf)) |

No temperature rating is stated for the pneumatic latches' seals, and they would sit near a 130 °C flange.

## Grippers and tool changers for the UR10e

| Part | Price | Grip force, payload | Mass | Notes |
|---|---|---|---|---|
| Robotiq 2F-85 / 2F-140 | from $5,240 MSRP, read on a promotion page ([Robotiq](https://palletizing.robotiq.com/buy-robotiq-grippers-direct-adaptive-plug-and-play-cobot-grippers)) | 2F-85: 20–235 N, 5 kg form-fit | about 0.9–1 kg | byu-vcl's cell has a 2F-85; the design uses it |
| OnRobot 3FG15 | $6,091, read ([Vention](https://vention.com/parts/onrobot-3fg15-3-finger-gripper-1241)) | 10–240 N; 10 kg friction, 15 kg form-fit | 1.15 kg | three fingers, self-centering |
| OnRobot RG6 | $6,920, read ([Vention](https://vention.com/parts/onrobot-rg6-2-finger-underactuated-gripper-1238)) | 25–120 N; 6 / 10 kg | 1.25 kg | 160 mm stroke |
| Schunk EGK 50 | €2,700–3,100 before VAT, read ([Unchained Robotics](https://unchainedrobotics.de/en/products/end-of-arm-effectors/grippers/finger-grippers/schunk-egk-50)) | 150–300 N | 1.59 kg | a brake keeps the grip on power loss |
| OnRobot Quick Changer, robot side and tool side | $622 each, read (Vention: [robot side](https://vention.com/parts/onrobot-tool-changer-robot-side-1242), [tool side](https://vention.com/parts/onrobot-tool-changer-tool-side-2741)) | 20 kg | 0.13 / 0.14 kg | manual push-button release |
| ATI QC-11 | not read ([ATI](https://www.ati-ia.com/Products/toolchanger/QC.aspx?ID=QC-11)) | 35 lb suggested | 0.54 lb, both plates | pneumatic, fail-safe lock |

## Sensors

| Part | Price | Output | Range |
|---|---|---|---|
| Contrinex DW-HD-603-M12-200, inductive, M12 | $226, read ([AutomationDirect](https://www.automationdirect.com/pn/DW-HD-603-M12-200)) | PNP N.O., 3 mm flush | 0–150 °C, from its NPN sibling's [cutsheet](https://cdn.automationdirect.com/static/specs/cutsheet/DW-HD-601-M12-200_cutsheet.pdf) |
| Turck BI2-EM12D-AP6/S120, inductive, M12 | €169.60 list, listing ([Turck](https://shop.turck.de/en/sensors/inductive-sensors/4614512)) | PNP, 2 mm flush | −25 to +120 °C |
| ProSense EPS25-V14-1001 pressure/vacuum switch | $360, read ([AutomationDirect](https://www.automationdirect.com/adc/shopping/catalog/process_control_-a-_measurement/pressure_sensors/pressure_switches/eps25-v14-1001)) | two switch outputs, one can be 4–20 mA | −1 to +1 bar g |
| ProSense XTH2-01000F-K, type K transmitter | $102, read ([AutomationDirect](https://www.automationdirect.com/pn/XTH2-01000F-K)) | 4–20 mA, 10–36 V | 0–1000 °F |

The UR control box has analog inputs that switch in software between 0–10 V and 4–20 mA
([UR](https://www.universal-robots.com/articles/ur/interface-communication/connecting-internal-inputs-and-outputs-io-on-the-robots-controller/)).
A ±1 bar switch tells pumped-down from vented, but can't resolve 10 mbar absolute.

## What is still open

- Every listing price, and every McMaster price not in `BOM.md`, still needs reading on its own page. The lab's Pi
  browser rig reached McMaster, but Zoro blocked it.
- Air-off behavior isn't confirmed for the DE-STA-CO 8051 or the Kipp K1548.
