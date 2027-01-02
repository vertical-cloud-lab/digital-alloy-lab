# Anchors for the next wave: six parts from seven fields

Issue 569 asked each of seven field threads (maritime, defense and land, nuclear fission, fusion, energy, medical
implants, medical instruments) for three candidate anchor parts. This page scores all 21 with one rule and
recommends six for the next wave of market, assembly, qualification, letter-of-intent and twin threads, as #568 did
for aerospace (P1 to P6). None of the six is an aerospace part. The hand-off plan at the end is ready to post. It
has not been posted, because Sterling reviews it first.

Inputs and sources are in [`anchor_inputs.py`](anchor_inputs.py), flattened to
[`anchors/anchor_inputs.csv`](anchors/anchor_inputs.csv) with a link for each number. The scoring is
[`score_anchors.py`](score_anchors.py), and the renders are in the [gallery](gallery/anchors_gallery.png).

## The six picks

| ID | Representative part | Why |
|---|---|---|
| [`E1-h2-burner`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/74b8cb1f3d0e4de1631658f0802a3a323307c8c7/reference-parts/energy/ANCHORS.md#1-hydrogen-ready-premix-burner-tips-and-premixers) | Stuttgart micro-injector pilot burner, IN718 ([ENE-P045](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/74b8cb1f3d0e4de1631658f0802a3a323307c8c7/reference-parts/energy/stuttgart-am-micro-injector-porous-pilot/), grade B, prints whole at full size on FT-1) | Every step up in hydrogen blend needs new burner geometry and an alloy with more oxidation and creep margin than Hastelloy X, IN625 or IN718. The field sizes 5,000 to 7,000 burners a year for one turbine model at $10,000 to $40,000 each (estimates).<br>The region has a named end user: Utah's IPP Renewed starts its Mitsubishi M501JAC units on 30 % hydrogen, aiming for 100 % by 2045. |
| [`I1-interbody-cage`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9554d51e434476717db1ccb7ba882fe309c0552/reference-parts/medical-implants/ANCHORS.md#1-porous-titanium-interbody-fusion-cage-lumbar-and-cervical) | Stryker Tritanium PL cage, Ti-6Al-4V ([IMP-P145](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/d9554d51e434476717db1ccb7ba882fe309c0552/reference-parts/medical-implants/stryker-tritanium-pl-cage/), grade B, whole at full size) | The largest market of the 21: roughly 250,000 to 450,000 metal cages a year in the US at $2,000 to $5,000 (field estimates). Each new size or lattice has to be argued against a worst-case device under FDA's additive-manufacturing guidance, and a twin over the design envelope shortens that.<br>Xtant Medical, based in Belgrade, Montana, sells a laser-melted Ti-6Al-4V cage (Fortilink-TC). |
| [`E2-cooled-vane`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/74b8cb1f3d0e4de1631658f0802a3a323307c8c7/reference-parts/energy/ANCHORS.md#2-cooled-first-stage-vanes-nozzle-sectors-and-heat-shields) | Siemens SGT-800 vane 1 ([ENE-P016](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/74b8cb1f3d0e4de1631658f0802a3a323307c8c7/reference-parts/energy/siemens-sgt-800-am-vane-1/), grade D, full-size slice on FT-1) | The nickel-alloy program's natural target. The cast row-1 superalloys crack in laser powder bed fusion, and a crack-free alloy near 50 % gamma prime would let printed vanes move to hotter rows. Qualification is years of creep-rupture testing, so the lab's part is alloys and coupons, with an OEM or upgrader taking parts to an engine.<br>Its value ($100 million to $5.25 billion a year) is our estimate, and its geometry is grade D. |
| [`N2-irradiation-capsule`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9014e48389786574d156a84aec4c579cd5c0dcd/reference-parts/nuclear-fission/ANCHORS.md#b-irradiation-test-capsules-and-small-in-core-hardware) | ORNL LPBF 316H HFIR rabbit capsule ([NUC-P058](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/d9014e48389786574d156a84aec4c579cd5c0dcd/reference-parts/nuclear-fission/ornl-lpbf-316h-hfir-rabbit-irradiation-capsule/), grade B, whole at full size) | Capsules are how new alloys get irradiation data, and a capsule printed from a candidate alloy is both hardware and specimen. ORNL qualified printed capsules through HFIR's experiment safety basis, without an ASME code case.<br>The market is small ($0.1 to 1.8 million a year), but the buyers are few and known, Idaho National Laboratory (ATR and the Nuclear Science User Facilities) is in the region, and the capsule prints whole on FT-1. |
| [`I3-patient-specific`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9554d51e434476717db1ccb7ba882fe309c0552/reference-parts/medical-implants/ANCHORS.md#3-patient-specific-implant-talus-replacement-cmf-plates-and-meshes) | KLS Martin IPS mandible reconstruction plate, Ti ([IMP-P259](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/d9554d51e434476717db1ccb7ba882fe309c0552/reference-parts/medical-implants/kls-martin-ips-implants-mandibular-reconstruction/), grade B, whole at full size) | Every part is a new geometry, so qualification is the product. Makers clear a design envelope and then show that each part falls inside it, which is a per-part check a twin can make from in-process data.<br>Paragon 28 (Englewood, Colorado; now part of Zimmer Biomet) holds the HDE for the printed Patient Specific Talus Spacer (H200001, 2021). |
| [`N1-debris-filter`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9014e48389786574d156a84aec4c579cd5c0dcd/reference-parts/nuclear-fission/ANCHORS.md#a-debris-filtering-bottom-nozzles-and-bwr-lower-tie-plate-filters) | Westinghouse additively manufactured bottom nozzle (AMBN), IN718 ([NUC-P001](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/d9014e48389786574d156a84aec4c579cd5c0dcd/reference-parts/nuclear-fission/westinghouse-am-bottom-nozzle-ambn-farley/), grade C, full-size filter strip on FT-1) | One part on every fuel assembly, about 19,000 a year worldwide ($63 to 210 million a year if all were printed, a field estimate). Debris fretting caused a third of identified PWR fuel failures and two thirds of BWR failures in 2011 to 2015 (IAEA). The in-reactor steps stay long, but a strut-scale data set could bring a new filter into lead use assemblies a year or more sooner (field estimate).<br>Arizona Public Service's Palo Verde is the region's plant. This is the close call: it holds in 7 of the 10 weight changes, and `T3-vet-tta-cage` is the alternate. |

The six cover three fields with two picks each: energy, medical implants and nuclear fission. Maritime, defense and
land, fusion and medical instruments have none; see [What the rule doesn't see](#what-the-rule-doesnt-see).

How the six differ from #568's aerospace anchors:

| Pick | Closest aerospace anchor | Difference |
|---|---|---|
| `E1-h2-burner` | P1 injector (IN625) and P3 fuel-nozzle tip (CoCr) | Same job (fuel injection) in a ground turbine burning hydrogen, with OEM rig tests instead of FAA or NASA rules, and other buyers. The twin can share P1's powder and print nodes. |
| `E2-cooled-vane` | none (no turbine hot-section part among P1 to P6) | A crack-prone gamma-prime superalloy, which none of P1 to P6 uses. |
| `I1-interbody-cage`, `I3-patient-specific` | P2 tank and P4 bracket (both Ti-6Al-4V) | Same alloy, but lattices and patient-specific geometry, under FDA rather than aerospace qualification. |
| `N1-debris-filter`, `N2-irradiation-capsule` | none | Reactor parts, with NRC fuel licensing (N1) and a test reactor's experiment safety basis (N2). |

## How the 21 were scored

**The rule.** Each criterion becomes a sub-score from 0 to 1, and the score is the weighted sum:

| Criterion | Weight | Sub-score |
|---|---:|---|
| Annual value | 0.25 | log10 of the middle of the value range (the geometric mean of low and high), scaled from the smallest of the 21 (0) to the largest (1). Value is volume times price as the field thread sized it. Flags: E = the field's own estimate, X = an estimate added here, with the arithmetic in `value_basis` |
| Leverage | 0.20 | how much a new alloy or faster qualification would change the market, judged 1 to 5 from each field's "what a new alloy or faster qualification would change" section, then (score - 1) / 4 |
| Lab fit | 0.25 | the mean of three parts, each 0 to 1: the alloy is in the lab's aluminum, steel, nickel or titanium work (1 or 0); FT-1 prints the representative part whole at full size (1), a full-size piece of it (0.5) or only a scaled copy (0), from the catalog's `ft1_class`; the field file says the atomizer can make the powder (1), hedges (0.5) or calls it the hard case (0), with the line linked |
| Qualification ease | 0.15 | (5 - difficulty) / 4, where difficulty is judged 1 (no premarket review) to 5 (in-core, in-vessel or hot-section life evidence that takes years) |
| Intermountain West buyers | 0.15 | min(n, 3) / 3, where n counts organizations in UT, ID, CO, NV, AZ, NM, WY or MT that a public source ties to the part family as a maker of the part, the plant, reactor or lab that installs it, or a research partner the field file names. Hospitals and clinics that only use a finished device are not counted, since every region has them. Plausible buyers without such a tie are listed as `imw_watch` and not counted |

**The picks.** Walk down the ranking and take each anchor unless its field already has two picks, until six are
chosen. `E3-sour-valve-trim` ranks sixth but is energy's third, so `N1-debris-filter` (seventh) takes the slot.

| Rank | Anchor | Representative part | Grade | Annual value (mid) | Leverage | Lab fit | Qual. difficulty | IMW buyers | Score | In picks |
|---:|---|---|:-:|---|:-:|:-:|:-:|:-:|---:|:-:|
| 1 | [E1-h2-burner](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/74b8cb1f3d0e4de1631658f0802a3a323307c8c7/reference-parts/energy/ANCHORS.md#1-hydrogen-ready-premix-burner-tips-and-premixers) **pick** | [ENE-P045](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/74b8cb1f3d0e4de1631658f0802a3a323307c8c7/reference-parts/energy/stuttgart-am-micro-injector-porous-pilot/) | B | $50M to $280M ($118.3M, E) | 5 | 1.00 | 3 | 1 | 0.770 | 10/10 |
| 2 | [I1-interbody-cage](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9554d51e434476717db1ccb7ba882fe309c0552/reference-parts/medical-implants/ANCHORS.md#1-porous-titanium-interbody-fusion-cage-lumbar-and-cervical) **pick** | [IMP-P145](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/d9554d51e434476717db1ccb7ba882fe309c0552/reference-parts/medical-implants/stryker-tritanium-pl-cage/) | B | $500M to $2.25B ($1.06B, E) | 4 | 0.83 | 3 | 1 | 0.733 | 10/10 |
| 3 | [E2-cooled-vane](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/74b8cb1f3d0e4de1631658f0802a3a323307c8c7/reference-parts/energy/ANCHORS.md#2-cooled-first-stage-vanes-nozzle-sectors-and-heat-shields) **pick** | [ENE-P016](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/74b8cb1f3d0e4de1631658f0802a3a323307c8c7/reference-parts/energy/siemens-sgt-800-am-vane-1/) | D | $100M to $5.25B ($724.6M, X) | 5 | 0.83 | 5 | 1 | 0.699 | 10/10 |
| 4 | [N2-irradiation-capsule](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9014e48389786574d156a84aec4c579cd5c0dcd/reference-parts/nuclear-fission/ANCHORS.md#b-irradiation-test-capsules-and-small-in-core-hardware) **pick** | [NUC-P058](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/d9014e48389786574d156a84aec4c579cd5c0dcd/reference-parts/nuclear-fission/ornl-lpbf-316h-hfir-rabbit-irradiation-capsule/) | B | $100k to $1.8M ($424k, E) | 5 | 1.00 | 2 | 1 | 0.667 | 10/10 |
| 5 | [I3-patient-specific](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9554d51e434476717db1ccb7ba882fe309c0552/reference-parts/medical-implants/ANCHORS.md#3-patient-specific-implant-talus-replacement-cmf-plates-and-meshes) **pick** | [IMP-P259](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/d9554d51e434476717db1ccb7ba882fe309c0552/reference-parts/medical-implants/kls-martin-ips-implants-mandibular-reconstruction/) | B | $5M to $200M ($31.6M, X) | 5 | 0.83 | 4 | 1 | 0.658 | 10/10 |
| 6 | [E3-sour-valve-trim](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/74b8cb1f3d0e4de1631658f0802a3a323307c8c7/reference-parts/energy/ANCHORS.md#3-sour-service-valve-trim-and-pressure-parts-for-oil-and-gas) | [ENE-P033](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/74b8cb1f3d0e4de1631658f0802a3a323307c8c7/reference-parts/energy/imi-critical-in718-choke-valve-cage/) | C | $2M to $150M ($17.3M, E) | 4 | 0.83 | 3 | 1 | 0.631 | 0/10 |
| 7 | [N1-debris-filter](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9014e48389786574d156a84aec4c579cd5c0dcd/reference-parts/nuclear-fission/ANCHORS.md#a-debris-filtering-bottom-nozzles-and-bwr-lower-tie-plate-filters) **pick** | [NUC-P001](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/d9014e48389786574d156a84aec4c579cd5c0dcd/reference-parts/nuclear-fission/westinghouse-am-bottom-nozzle-ambn-farley/) | C | $63M to $210M ($115M, E) | 4 | 0.83 | 5 | 1 | 0.603 | 7/10 |
| 8 | [T3-vet-tta-cage](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/801048395539d02e10562ad190c16172283da169/reference-parts/medical-instruments/ANCHORS.md#anchor-3-porous-titanium-veterinary-tta-cages) | [INS-P092](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/801048395539d02e10562ad190c16172283da169/reference-parts/medical-instruments/rita-leibinger-tta-rapid-cpti-porous-cage/) | C | $5.8M to $52.5M ($17.5M, E) | 3 | 0.50 | 1 | 1 | 0.573 | 2/10 |
| 9 | [T2-steel-instrument](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/801048395539d02e10562ad190c16172283da169/reference-parts/medical-instruments/ANCHORS.md#anchor-2-steel-surgical-instrument-parts-17-4ph-316l-martensitic-grades) | [INS-P043](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/801048395539d02e10562ad190c16172283da169/reference-parts/medical-instruments/tudelft-bite-printed-2dof-laparoscopic-gripper/) | B | $50k to $15M ($866k, X) | 3 | 1.00 | 1 | 0 | 0.573 | 1/10 |
| 10 | [D1-steel-tools](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/17d62d0ef0a04a166783d4a4455d7fc6c7d3e251/reference-parts/defense-land/ANCHORS.md#1-small-steel-tools-and-vehicle-spares-through-the-armys-am-routes-the-m249-sight-adjustment-tool) | [DEF-P063](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/17d62d0ef0a04a166783d4a4455d7fc6c7d3e251/reference-parts/defense-land/ria-jmtc-m249-sight-adjustment-tool/) | C | $50k to $90M ($2.1M, X) | 3 | 1.00 | 2 | 0 | 0.557 | 0/10 |
| 11 | [I2-acetabular-shell](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9554d51e434476717db1ccb7ba882fe309c0552/reference-parts/medical-implants/ANCHORS.md#2-porous-acetabular-shell-cementless-hip-cup) | [IMP-P017](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/d9554d51e434476717db1ccb7ba882fe309c0552/reference-parts/medical-implants/stryker-trident-ii-tritanium-acetabular-shell/) | B | $100M to $500M ($223.6M, E) | 3 | 0.67 | 3 | 0 | 0.553 | 0/10 |
| 12 | [T1-dental-framework](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/801048395539d02e10562ad190c16172283da169/reference-parts/medical-instruments/ANCHORS.md#anchor-1-laser-melted-cocr-and-ti-dental-frameworks) | [INS-P004](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/801048395539d02e10562ad190c16172283da169/reference-parts/medical-instruments/eos-cocr-sp2-dmls-molar-coping/) | B | $20M to $300M ($77.5M, X) | 3 | 0.50 | 2 | 0 | 0.522 | 0/10 |
| 13 | [N3-obsolete-spares](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9014e48389786574d156a84aec4c579cd5c0dcd/reference-parts/nuclear-fission/ANCHORS.md#c-obsolete-spares-for-operating-plants) | [NUC-P032](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/d9014e48389786574d156a84aec4c579cd5c0dcd/reference-parts/nuclear-fission/siemens-am-fire-pump-impeller-krsko/) | C | $270k to $13.5M ($1.9M, X) | 4 | 0.67 | 4 | 1 | 0.496 | 0/10 |
| 14 | [M3-aluminum-spares](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/217e25ebf93475f4a38fb80c8b7bca7c68f18660/reference-parts/maritime/ANCHORS.md#3-aluminum-shipboard-sustainment-parts-ventilation-diffusers-brackets-caps-and-handwheels) | [MAR-P007](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/217e25ebf93475f4a38fb80c8b7bca7c68f18660/reference-parts/maritime/french-navy-frigate-shaft-bearing-oil-scraper/) | C | $90k to $9M ($900k, E) | 3 | 0.83 | 2 | 0 | 0.494 | 0/10 |
| 15 | [M1-cuni-fittings](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/217e25ebf93475f4a38fb80c8b7bca7c68f18660/reference-parts/maritime/ANCHORS.md#1-copper-nickel-seawater-fittings-for-submarines-deck-drains-flanges-tailpieces-valve-bodies) | [MAR-P043](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/217e25ebf93475f4a38fb80c8b7bca7c68f18660/reference-parts/maritime/fmd-hunt-valve-subsafe-level-i-cuni-tailpiece/) | C | $400k to $12M ($2.2M, E) | 5 | 0.50 | 4 | 0 | 0.458 | 0/10 |
| 16 | [M2-valve-bodies](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/217e25ebf93475f4a38fb80c8b7bca7c68f18660/reference-parts/maritime/ANCHORS.md#2-shipboard-valve-bodies-that-replace-sand-castings-nickel-alloy-and-stainless-steel) | [MAR-P041](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/217e25ebf93475f4a38fb80c8b7bca7c68f18660/reference-parts/maritime/marotta-ddg102-mv286a-chilled-water-valve/) | C | $150k to $6M ($949k, E) | 3 | 0.83 | 3 | 0 | 0.458 | 0/10 |
| 17 | [D2-powertrain-impeller](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/17d62d0ef0a04a166783d4a4455d7fc6c7d3e251/reference-parts/defense-land/ANCHORS.md#2-high-strength-steel-rotating-parts-in-the-abrams-powertrain-the-m1a1-air-cleaner-impeller) | [DEF-P004](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/17d62d0ef0a04a166783d4a4455d7fc6c7d3e251/reference-parts/defense-land/usmc-m1a1-abv-air-cleaner-impeller/) | C | $150k to $750k ($335k, E) | 4 | 0.83 | 4 | 0 | 0.445 | 0/10 |
| 18 | [F3-hts-coil-frame](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/37e449047ebd40d21524ffb236b3745c2776a6fc/reference-parts/fusion/ANCHORS.md#c-structures-for-hts-magnet-coils) | [FUS-P029](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/37e449047ebd40d21524ffb236b3745c2776a6fc/reference-parts/fusion/epos-alsi10mg-nonplanar-coil-winding-frame/) | C | $50k to $2M ($316k, X) | 3 | 0.67 | 2 | 0 | 0.427 | 0/10 |
| 19 | [F1-divertor-target](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/37e449047ebd40d21524ffb236b3745c2776a6fc/reference-parts/fusion/ANCHORS.md#a-divertor-and-limiter-targets-tungsten-armor-on-copper-alloy-heat-sinks) | [FUS-P002](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/37e449047ebd40d21524ffb236b3745c2776a6fc/reference-parts/fusion/jt60sa-lpbf-cucrzr-flat-tile-heat-sink/) | B | $1.6M to $30.9M ($7M, E) | 4 | 0.33 | 4 | 0 | 0.396 | 0/10 |
| 20 | [D3-repair-powders](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/17d62d0ef0a04a166783d4a4455d7fc6c7d3e251/reference-parts/defense-land/ANCHORS.md#3-depot-repair-powders-for-housings-actuators-and-armor-the-anniston-m1-final-drive-saddle) | [DEF-P033](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/17d62d0ef0a04a166783d4a4455d7fc6c7d3e251/reference-parts/defense-land/anad-m1-final-drive-saddle-laser-repair/) | D | $5k to $450k ($47k, X) | 4 | 0.67 | 3 | 0 | 0.392 | 0/10 |
| 21 | [F2-blanket-steel](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/37e449047ebd40d21524ffb236b3745c2776a6fc/reference-parts/fusion/ANCHORS.md#b-blanket-and-in-vessel-steel-structures) | [FUS-P025](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/37e449047ebd40d21524ffb236b3745c2776a6fc/reference-parts/fusion/kit-slm-dcll-flow-channel-insert/) | C | $125k to $3M ($612k, X) | 4 | 0.67 | 5 | 0 | 0.381 | 0/10 |

Value flags: E is the field thread's estimate and X is an estimate added here (the arithmetic is in
[`anchors/anchor_inputs.csv`](anchors/anchor_inputs.csv)). "In picks" counts the weight changes below that keep the
anchor among the six.

![Weighted scores of the 21 anchors](anchors/anchor_scores.png)

### Do the picks hold when a weight moves by half?

Each weight in turn was halved and raised by half, and the five weights were renormalized to sum to 1. That gives
10 cases ([`anchors/sensitivity.csv`](anchors/sensitivity.csv)):

| Weight change | Value | Leverage | Lab fit | Ease | Buyers | Picks kept | Out | In |
|---|---:|---:|---:|---:|---:|:-:|---|---|
| base | 0.25 | 0.20 | 0.25 | 0.15 | 0.15 | 6/6 | - | - |
| value half | 0.14 | 0.23 | 0.29 | 0.17 | 0.17 | 5/6 | N1-debris-filter | T2-steel-instrument |
| value x1.5 | 0.33 | 0.18 | 0.22 | 0.13 | 0.13 | 6/6 | - | - |
| leverage half | 0.28 | 0.11 | 0.28 | 0.17 | 0.17 | 6/6 | - | - |
| leverage x1.5 | 0.23 | 0.27 | 0.23 | 0.14 | 0.14 | 6/6 | - | - |
| lab_fit half | 0.29 | 0.23 | 0.14 | 0.17 | 0.17 | 5/6 | N1-debris-filter | T3-vet-tta-cage |
| lab_fit x1.5 | 0.22 | 0.18 | 0.33 | 0.13 | 0.13 | 6/6 | - | - |
| ease half | 0.27 | 0.22 | 0.27 | 0.08 | 0.16 | 6/6 | - | - |
| ease x1.5 | 0.23 | 0.19 | 0.23 | 0.21 | 0.14 | 5/6 | N1-debris-filter | T3-vet-tta-cage |
| buyers half | 0.27 | 0.22 | 0.27 | 0.16 | 0.08 | 6/6 | - | - |
| buyers x1.5 | 0.23 | 0.19 | 0.23 | 0.14 | 0.21 | 6/6 | - | - |

Five picks hold in all 10 cases: `E1-h2-burner`, `I1-interbody-cage`, `E2-cooled-vane`, `N2-irradiation-capsule`
and `I3-patient-specific`. The sixth, `N1-debris-filter`, holds in 7. It drops out when value counts less (`T2`
comes in), when lab fit counts less, or when qualification ease counts more (`T3` comes in both times).

### Do they hold when a judged input moves one step?

Leverage and qualification difficulty are judgments, so each anchor's leverage and difficulty were moved one step
up and down at the base weights: 74 cases ([`anchors/judgment_check.csv`](anchors/judgment_check.csv)). Four change
the picks, and all four only swap the sixth slot. `N1` drops when its own leverage falls from 4 to 3, or when the
leverage of `D1`, `T2` or `T3` rises from 3 to 4. The top five never move.

### Do they hold when a value moves to the end of its range?

Most values are estimates with wide ranges, so each anchor's annual value was moved to the low end of its range and
then to the high end, one anchor at a time, at the base weights: 42 cases
([`anchors/value_check.csv`](anchors/value_check.csv)). Two change the picks, and both only swap the sixth slot:
`D1-steel-tools` or `T2-steel-instrument` at the high end of its range replaces `N1`. `E2-cooled-vane` stays in even
at the low end of its range ($100 million a year).

### Do they hold when an anchor gains a buyer?

The buyer counts are the least complete input, so each anchor in turn was given one more Intermountain West buyer
([`anchors/buyer_check.csv`](anchors/buyer_check.csv)). Three of the 21 cases change the picks, again only the sixth
slot: one more documented regional buyer for `D1-steel-tools` or `T2-steel-instrument` (both have none now), or a
second one for `T3-vet-tta-cage`, would move it past `N1`. The letter-of-intent thread is the place to settle this.

An earlier version of this rule judged lab fit on a 1 to 5 scale instead of computing it from the catalog and the
field files. It gave the same top five, with `T3-vet-tta-cage` sixth instead of `N1`.

### What the rule doesn't see

- **Two picks lean on one industry.** `E1` and `E2` sell to the same gas-turbine OEMs (Siemens Energy, GE Vernova,
  Mitsubishi Power, Baker Hughes) and aftermarket shops. One market thread can cover both, but two of the six would
  depend on one set of buyers. `E3-sour-valve-trim` (oil and gas, IN718) ranks just above `N1` and could replace
  `E2` if that matters more than the score. It is the named alternate for `E2` below.
- **`E2` rests on weak inputs.** Every gas-turbine vane in the energy catalog is reconstructed to grade D, and its
  value range, our own estimate, spans a factor of 50. The checks above keep it in anyway: with the value weight
  halved, and with its value at the low end of the range.
- **Four fields have no pick.** Their best anchors are `D1-steel-tools` (10th), `T3-vet-tta-cage` (8th),
  `M3-aluminum-spares` (14th) and `F3-hts-coil-frame` (18th). No Intermountain West buyer was found for any of the
  nine maritime, defense or fusion anchors, and their values are small (all nine under $10 million a year at the
  middle of the range). If the next wave should span more fields, take the best of each in place of the lowest
  pick.
- **No aluminum part.** FT-1's first powder is AlSi10Mg. #568 covers it with `P6-horn`, and `M3` and `F3` are the
  best aluminum anchors here.
- **Titanium powder.** The implants file says the atomizer making titanium is "to be confirmed", so `I1` and `I3`
  start on commercial Ti-6Al-4V ELI powder.
- **The buyer counts are thin.** No anchor has more than one organization in the region with a public tie to its part
  family. The criterion separates 0 from 1, not 1 from 5, and it decides the sixth slot (see the buyer check above).

## What the next wave needs that the field threads didn't record

The field threads already list customers, rough volumes and prices, the qualification route and a first twin
campaign for each anchor. The nuclear thread also has a full next-wave table
([Starting points for the next wave](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9014e48389786574d156a84aec4c579cd5c0dcd/reference-parts/nuclear-fission/ANCHORS.md#starting-points-for-the-next-wave)), and the energy thread has a "Next wave" paragraph per anchor.
These are the gaps.

### `E1-h2-burner`

- **Market.** The field sized one turbine model, the SGT-800, from three sourced numbers. It needs the US fleet with
  announced hydrogen blending, by model and burner count (starting with IPP Renewed's M501JAC units), the split
  between new-unit and retrofit burners, and one public price point. Every burner price in the field file is an
  estimate.
- **Letters of intent.** The field's ask goes to OEM combustion groups and repair shops. It has no regional end user.
  The Intermountain Power Agency could state a need for hydrogen-capable burner hardware and share its blend
  schedule; Mitsubishi Power supplied those units.
- **Twin.** The field's campaign covers porosity, oxidation at 900 to 1,000 C and LCF on coupons. It also needs a
  geometry node: the share of the 250 um holes and 0.4 mm bores that print open and to size on FT-1 (the micro-injector
  has 342 holes). That node and the powder nodes can be shared with #568's `P1-injector` network.

### `I1-interbody-cage`

- **Market.** The printed share of the 250,000 to 450,000 metal cages is not published, and the price per cage is an
  estimate with allograft's $2,004 as the floor. The catalog's 122 cleared cage products from about 90 makers can be
  counted by maker and state, which also finds the region's makers.
- **Letters of intent.** The field names only national spine makers. Regional first: Xtant Medical (Belgrade,
  Montana), which sells the laser-melted Fortilink-TC. The ask is one lattice design and its worst-case build data, or
  help with ASTM F2077 tests.
- **Twin.** The cage lattices have 0.16 to 0.37 mm struts, below FT-1's estimated 0.4 mm limit. The twin needs
  either a cage with coarser struts or a finer-spot partner machine, plus access to ASTM F2077 static and fatigue
  testing. It should track oxygen pickup with powder reuse, against ASTM F3001's 0.13 wt % maximum.

### `E2-cooled-vane`

- **Market.** The 100 to 1,750 engine sets a year used here is our estimate from the field's sourced fleet (about
  7,000 GE Vernova turbines entering life-extension windows) and inspection interval (24,000 to 32,000 h). It needs a
  sourced count of hot-gas-path inspections a year and the printed share of replacement vanes.
- **Geometry.** All of the energy catalog's vanes are grade D. Rebuild one row-1 vane, the SGT-800 vane 1 or the
  PSM ABD-900AM vane, to grade C or better from public papers and patents before slicing it for FT-1 or animating it.
- **Letters of intent.** The field's ask is an alloy-screening partnership. The missing name is a creep-testing
  partner for the multi-year rupture tests, which the lab can't run. The regional tie is weak: the Intermountain
  Power Agency owns M501JAC turbines, but no source shows it buying vanes directly.
- **Twin.** Creep-rupture tests run for years, so the twin needs a rupture-life node that handles tests still running
  (censored data), with lot-to-lot noise across heat treatments.

### `N2-irradiation-capsule`

- **Market.** The field counts HFIR's rabbits (up to about 600 a year) but not ATR's or MITR's capsules. It also
  lacks who makes capsules today and at what price; every capsule price in the field file is an estimate.
- **Letters of intent.** Idaho National Laboratory is the region's buyer. HFIR has accepted printed capsules as
  pressure boundaries. For ATR the field file records printed 316H liners for molten-salt tests (FY2026), not a
  printed capsule. The ask to INL is what ATR's experiment safety basis would need for one, tied to an NSUF
  rapid-turnaround proposal as the funding route.
- **Twin.** The 0.16 mm rupture wall of the 316L capsule and the 0.254 mm walls of the burst tubes are at or below
  FT-1's resolution, so the twin needs a wall-thickness node with that limit built in. It also needs an out-of-pile
  burst test, and thread 3 should say who runs it.

### `I3-patient-specific`

- **Market.** The field has no annual US count of patient-specific CMF plates and meshes, and no device price: its
  $10,000 to $25,000 is an estimate from a Canadian cranioplasty cost study. It also lacks the talus devices' annual
  distribution numbers under their HDEs.
- **Letters of intent.** Paragon 28, in Englewood, Colorado and now part of Zimmer Biomet, holds the talus spacer's
  HDE. The US Army's 3D Medical Applications Center holds a 510(k) for printed cranial plates (K253116) and is a
  public maker. The ask: one cleared device's design envelope (wall, lattice, mass limits) and the per-part
  inspection data they would accept.
- **Twin.** Each patient is a lot of one, so the noise model treats every part as its own lot, and the envelope check
  is a pass-or-fail gate. The talus devices are cobalt-chromium (one has a titanium version), outside FT-1's two
  powders, so start with titanium CMF plates.

### `N1-debris-filter`

- **Market.** The field counts US assemblies (7,561 a year) and the three US vendors but doesn't say which plants buy
  from which vendor. It needs a buyer table by unit, starting with Palo Verde: three Combustion Engineering units
  whose fuel Westinghouse makes
  ([World Nuclear News, 2015](https://world-nuclear-news.org/articles/next-generation-fuel-for-palo-verde)), where
  APS asked the NRC in 2018 to license Framatome fuel as well
  ([APS letter to the NRC, 2019](https://www.nrc.gov/docs/ML1933/ML19331A361.pdf)). It also needs the printed share
  Westinghouse expects once it reaches region-reload readiness, which it targets for 2028.
- **Letters of intent.** The field's ask goes to fuel vendors only. A utility letter from Arizona Public Service on
  its debris-failure history and its interest in a finer filter at reload would add the buyer's side.
- **Twin.** The field's go criterion is strut diameter within about 10 %. Debris capture and pressure drop need a
  flow loop, and the field doesn't name one. The twin needs a hydraulic node (pressure-drop coefficient against
  strut size) and the cobalt limit vendors would accept for a low-cobalt 718, which the field file doesn't give.

## Hand-off plan for the next wave (ready to post, not posted)

This follows #568's plan: five threads, four in this repo and one in byu-vcl. To use it, post the block as a new
comment on this issue. Start the comment with the super-Claude workflow's handle, which is left out here because
writing it starts that workflow. Sterling reviews it before it goes out.

````markdown
**Plan five hand-offs for the next wave of anchor parts, then end.** Don't do the research yourself, beyond what you need to write good pings.

**The six anchor parts** come from this issue's cross-field synthesis (PR 630, `reference-parts/cross-field/ANCHORS_NEXT.md`, which also lists what each part's market, letter-of-intent and twin threads need beyond the field threads' files). All five threads use the same six; naming them in every ping keeps the parallel threads in step.

| ID | Part | Field |
|---|---|---|
| `E1-h2-burner` | Hydrogen-ready premix burner tips; stand-in: Stuttgart micro-injector pilot (IN718, grade B, whole on FT-1) | energy |
| `I1-interbody-cage` | Porous titanium interbody fusion cage; stand-in: Stryker Tritanium PL (Ti-6Al-4V, grade B, whole on FT-1) | medical implants |
| `E2-cooled-vane` | Cooled first-stage vanes and nozzle sectors; stand-in: Siemens SGT-800 vane 1 (nickel superalloy, grade D) | energy |
| `N2-irradiation-capsule` | Irradiation-test capsules; stand-in: ORNL LPBF 316H HFIR rabbit (grade B, whole on FT-1) | nuclear fission |
| `I3-patient-specific` | Patient-specific implants; stand-in: KLS Martin IPS mandible plate (Ti, grade B, whole on FT-1) | medical implants |
| `N1-debris-filter` | Debris-filtering bottom nozzles; stand-in: Westinghouse AMBN (IN718, grade C, full-size filter strip on FT-1) | nuclear fission |

Each field's files are on its final PR branch: energy #618, medical implants #600, nuclear fission #589 (`reference-parts/<field>/`, with `ANCHORS.md`, `catalog.csv` and `PRINT_FIRST.md`). Meshes are on each field's draft release. Alternates, if the data argue for a swap: `T3-vet-tta-cage` (medical instruments #619) for `N1-debris-filter`, and `E3-sour-valve-trim` (energy) for `E2-cooled-vane`.

**The five pings.** Each opens a new issue (`--new-issue`), and the child opens a PR from it. Threads 1-4 go in this repo; thread 5 goes in `vertical-cloud-lab/byu-vcl`, where the twin lives.

1. **"Who buys these parts, how many, and at what price: customers and market volumes for six parts outside aerospace".**
   - **Customer types:** gas-turbine OEMs, aftermarket upgraders and plant owners (E1, E2); spine and CMF device makers, their contract manufacturers and hospitals (I1, I3); fuel vendors and utilities (N1); test-reactor operators and the DOE programs that fund irradiations (N2).
   - **For each anchor part:**
     - units per year (low, mid and high), the price today and the conventional route's price and lead time;
     - the material, the incumbent supplier and process, and how hard qualification is;
     - what a new alloy or a faster qualification would be worth.
   - **Start from** each field's `ANCHORS.md` and `reference-parts/cross-field/anchors/anchor_inputs.csv`, and close the market gaps `ANCHORS_NEXT.md` lists per part. Most prices there are estimates.
   - **Rules:** every number carries a source and a method. Estimates are labeled as estimates. Use Edison (literature, and analysis for any spreadsheets) as well as manual search.
   - **Outputs:** `market/cross-field/part_volumes.csv` (one row per part and customer type) and `market/cross-field/README.md`. Swapping an anchor part is fine if the data argue for it; say why.

2. **"Where the parts sit and how they're tested: rendered assemblies of turbines, spines, jaws and reactor cores".**
   - **The assemblies:** a gas-turbine combustor and first turbine stage (E1, E2), a lumbar spine segment (I1), a mandible (I3), the lower end of a PWR fuel assembly (N1) and a test-reactor capsule in its holder (N2). Each gets:
     - an exploded view;
     - an assembly animation that ends on the anchor part, highlighted.
   - **One test-sequence animation per part,** in the order the part sees its tests, as thread 3 lists them (for example rig and engine tests for E1 and E2, ASTM F2077 static and fatigue for I1, out-of-pile burst then insertion for N2).
   - **Geometry first:** E2's vane is grade D. Rebuild one row-1 vane to grade C or better from public papers and patents before animating it.
   - **Anatomy:** openly licensed anatomical meshes only, credited. No patient images.
   - **Visibility:** occluders transparent or ghosted, section cuts where needed, and the camera planned so the part stays in view; measure its visible fraction.
   - **Evidence:** show real photos, drawings and test footage beside the renders, with sources (public images only, credited).
   - **Narration:** narrate the cut.
   - **Big files:** keep meshes and frame sequences out of git. Attach videos and the mesh bundle to a draft release. The field meshes come from each field's draft release (read only).
   - **Tools:** render with Blender (Cycles) or PyVista on the runner. Note in the final comment which shots would gain most from an Unreal pass on BYU's supercomputer later.

3. **"How each part gets qualified outside aerospace: tests, specimen counts, standards, cost and time".**
   - **For each anchor part, list:**
     - the governing rules and standards, as they apply: FDA's guidance on additively manufactured devices, the 510(k) and HDE routes, ASTM F2077, ASTM F3001 and ISO 10993 (I1, I3); 10 CFR 50 Appendix B, lead use assemblies and the fuel vendor's specifications (N1); the test reactor's experiment safety basis, NQA-1 and the draft ASME Section III Division 5 code case for LPBF 316H (N2); the OEM's material and rig-test specifications, with ASTM F3055 for printed IN718 (E1, E2);
     - the material, process and part-level tests, with specimen counts;
     - the cost and calendar time of each test, and which ones BYU can run (DAL's characterization equipment) and which need outside labs (creep rupture for E2, a flow loop for N1, burst tests for N2).
   - **Outputs:** `qualification/cross-field/test_matrix.csv` and a README. Thread 5 reads this file from your branch.
   - **Push early:** push a first full draft within 90 minutes, then refine.

4. **"Letters of intent, part by part, outside aerospace: who to ask and what to ask for".**
   - **Who:** for each anchor part, the companies, labs and programs that buy or make it, regional ones first (Utah and the Intermountain West), then national. Regional starting points from the field threads and the synthesis: the Intermountain Power Agency, IPP Renewed in Delta, Utah (E1, E2); Xtant Medical, Belgrade, Montana (I1); Paragon 28 in Englewood, Colorado, now part of Zimmer Biomet (I3); Idaho National Laboratory (N2); Arizona Public Service, Palo Verde (N1).
   - **For each, record:**
     - the role to approach (for example combustion engineering lead, head of AM, fuel reliability engineering or experiment design);
     - what they'd gain;
     - what the letter would state (the part, the volume, the qualification route, and what they'd provide: drawings, requirements, test support or matching funds);
     - a likelihood and value score.
   - **Individual names:** only from public sources where the person speaks on that part (talks, papers or company pages), with the link. None for national-lab staff.
   - **Contact details:** no e-mail addresses or phone numbers in any commit (this repo is public), and no company or investor plans.
   - **Also write:**
     - a one-page letter-of-intent template for each sector (energy, medical, nuclear);
     - a short outreach e-mail per target type, under 170 words, in plain phrasing.
   - **Output:** `market/cross-field/loi_targets.csv`, ranked.

5. **"Discovery to qualification outside aerospace: a function network per anchor part, run on the twin".**
   - **The network:** build a part-specific network like FLAIME's, with the same chain as #568's thread 5:
     - composition, then powder (dose, press, atomize, sieve: yield, size distribution and oxygen);
     - then print (the FT-1 process window: density and defects), then heat treatment and HIP;
     - then properties (tensile, fatigue, creep and oxidation as each part needs);
     - then the part-level tests and qualification gates from thread 3.
   - **Part-specific nodes** the field threads point to: holes and bores printed open and to size (E1); crack susceptibility and rupture life with tests still running (E2); strut size against fatigue (I1) and against pressure drop (N1); the design-envelope check per part (I3); wall thickness against burst pressure (N2).
   - **Value:** set by thread 1's volumes and prices.
   - **Waiting on other threads:** poll threads 1 and 3 every 20 minutes and use labeled placeholders until their files land.
   - **Arms:** run simulated campaigns on the twin's round 6 engine: pKGFN, BOFN, a standard GP and the conventional lab.
     - Use at least 12 seeds per arm, the full horizon with no stopping rule, and heteroscedastic noise.
     - Never wait for metal. The facility is ready between day 60 and day 100.
   - **Reporting:**
     - calendar time to each qualification gate, with the median seed and the band across seeds;
     - a benchmark table across the arms, set beside #568's six aerospace parts.
   - **The physical lab:** map every network node to its station in the vertical lab model (byu-vcl PR 318) and to the DAL equipment that runs it today (doser, atomizer, FT-1 and characterization).
   - **Branch:** work on your own branch from the head of byu-vcl PR 580 (#568's twin thread), so the twelve networks share one engine, with a PR based on it. Push nothing to PR 580's, PR 427's or PR 318's branches.

**Every ping includes:**
- the six anchor parts with IDs;
- links to this issue, to PR 630 and to the other four threads once they exist;
- a 6-hour timed plan with checkpoints;
- push at least every 30 minutes;
- re-mint the token before minute 55 of every hour;
- at most 3 heavy workers at once (CAD and renders);
- public sources only: nothing CUI, ITAR or export-controlled, and nothing on naval nuclear propulsion;
- US spelling, no tokens printed, no Halite or investor specifics;
- end with two lists, done and not done.

When all five are posted, list them here. The local session waits on them and posts the synthesis ping on this issue.
````
