# Re-atomizing the off-size: routes, oxygen per pass, and the recycle loop

For [PR 481](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/481) and
[issue 480](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/480). This is research, modeling and
writing only. No hardware was run and nobody was contacted. Every number is labeled **measured**, **calculation**
(worked out from measurements), **simulated**, **literature** or **estimate**. The outside group is not named, and
nothing here holds prices, agreements or correspondence.

The one-pass yields in the [README](README.md) treat everything outside 15–63 µm as lost. It isn't lost. The
63–250 µm oversize, the shot above 250 µm, the metal left in the crucible or poured unatomized (the skull), and the
chips from boring a cup can all be charged again. This page asks how much of that metal can go back, by which route,
and what each pass does to the oxygen in the powder.

*Draft in progress (Dec 17, 09:15 UTC): sections 2–4 and 7 are being written; the numbers in the README's
loop tables are current.*

## 1. What the lab has already tried or decided

- **No re-melt of the lab's own metal has had its oxygen measured.** No lab powder has had its oxygen measured either.
  All the lab's O₂ numbers are chamber readings.
- **Sep 30, training (lot `nzyjn0`).** Commercial AlSi10Mg powder was packed in a 6063 cup. An Edison reading in
  [PR 179](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/179#issuecomment-6590015569) is that the
  powder core did not melt into the charge.
- **Oct 2 (lot `u23y78`): the one re-melt of the lab's own powder.**
  - The charge was the lab's freshly made 4047 powder in a 6063 cup with a 6063 plug
    ([issue 157](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/157#issuecomment-6353391236)).
  - Settings: 830 °C, 0.17 bar, Mo plate, 1.5:1 booster, 90 % amplitude, O₂ in the low 20s ppm.
  - Most of the charge didn't atomize. The pour pressure was too high and the plate too far away.
  - The charge mass and the powder were not weighed, so how much of the powder melted in is unknown.
- **Oct 21–22, 4047.** After two 169 g runs, the operator wrote: "We've got so much Al 4047 waste I wonder if we
  could reuse the material for another run." Sterling replied: "Definitely an option, just introduces a new variable"
  ([issue 159](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/159#issuecomment-6353394637)). It
  wasn't done, because the next runs were bronze.
- **Oct 27–28, NAB.** 732 g was left in the crucible or ran out unatomized, most of it from the failed Oct 28 run, and
  182 g of shot was above 250 µm
  ([sieve record](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6509252104)). None
  of it has been re-charged.
- **Planned but not run: E6, re-atomizing the lab's own 6063 powder**
  ([issue 152](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/152#issuecomment-6353386494), Sterling's
  request). The plan was 8.2 g of powder in a cup per 87 g charge, measuring "O pickup per pass". The Edison review
  attached to it in `atomizer-charge/` (branch `claude/issue-222-20260925-0343`) advised against fixing a pass count
  in advance, and called for oxygen by inert gas fusion after every pass.
- **The SOP** ([PR 325](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/325), `SOP/atomizer-sop.md`)
  says: "Weigh the powder, splashes, catch-bowl metal and crucible leftovers separately. Unatomized metal is
  feedstock, not waste." It has no re-charge procedure. It does set charge preparation: wipe with IPA, at most 20 mm
  across, 250–300 g for Al, dry powders at 80 °C for at least 10 h, and machine cups dry with no coolant.
- **The plan for the powder cut** ([issue 337](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/337#issuecomment-7539368555))
  reads: "The oversize goes back into the charge." That was a plan from Claude, not a practice anyone settled on.
- **Advice against re-melting a skull** ([byu-vcl PR 232](https://github.com/vertical-cloud-lab/byu-vcl/pull/232#issuecomment-5826749986)).
  An earlier Edison-based note warned that a re-melted button "grows a fresh oxide skin… remelting folds it in →
  bifilms." Section 3 deals with this: cut the skull below its dross cap.
- **Pressed compacts** ([PR 179](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/179#issuecomment-6647463028)).
  They were ranked third as a charge form, "only after a bench melt test". The literature quoted there:
  - Cold-pressed chip briquettes at 88 % density recovered 94 % of their metal in an induction re-melt.
  - Puga 2009 recovered 81–91 %, and less at higher pressing pressure (§2 gives the paper's own numbers).
  - No melt test was run.
- **byu-vcl [issue 542](https://github.com/vertical-cloud-lab/byu-vcl/issues/542) (Dec)** studied recycling across
  the alloy workflow ([note](https://github.com/vertical-cloud-lab/byu-vcl/blob/3a0b37a/vertical-lab/notes/recycling.md)).
  - In a composition search, revert replaces only 8–10 % of an Al composition's metal (simulated, the lab twin).
  - It recommends no chip briquetter. The chips go back to the supplier.
  - Its acceptance rule for revert is at most the virgin lot's oxygen plus 300 ppm. That rule is the note's own
    assumption, not a literature value.
  - Sterling's response
    ([byu-vcl 545](https://github.com/vertical-cloud-lab/byu-vcl/issues/545)): "I'm not feeling very compelled by what
    you just showed with the reuse of material." He redirected that work to recyclability by alloy.
  - For a single-alloy campaign like this one the case is different. All the revert is the same alloy.
- **AMAZEMET's trainer** (byu-vcl PR 255 training notes):
  - A gold-melting bowl in the chamber "catches un-atomized melt for reuse".
  - When switching alloys, "peel the slag off the crucible bottom".
  - Chamber O₂: don't work above 100 ppm, and 40–50 ppm is best.

**In short:** the lab has decided that unatomized metal is feedstock. It has tried powder-in-a-cup once, without
weighing anything. It has never measured what a re-melt does to oxygen.

## 2. Routes for charging the off-size again

The furnace is batch-loaded: the crucible (graphite, BN-coated, about 57 mm bore around a 12.6 mm sealing rod, with a
conical floor down to the pour hole; `atomizer-charge/repowder-reference/` on branch `claude/issue-222-20260925-0343`)
is filled before pump-down, and the chamber has no feed port. Whatever goes back has to be in the crucible from the
start, in pieces under 20 mm across, and should sit on top of at least half a charge of solid slugs so that it falls
into liquid metal.

**How induction couples to loose and pressed powder (calculation).** The skin depth is δ = √(ρ / (π f μ₀)). At the
furnace's 7 kHz it is 0.98 mm for pure Al and 1.52 mm for a 319-type alloy at room temperature (about 27 % IACS),
2.2 mm near 500 °C, 3.2 mm in the liquid, and 21 mm in the graphite crucible. A load couples well when its diameter
is several skin depths (D/δ above about 3–4; textbook rule, estimate). A 19 mm slug has D/δ of 6–12 and heats
directly. A particle of 15–250 µm has d/δ of 0.007–0.14 and absorbs almost nothing, because the oxide skin on every
particle also breaks the electrical path between them. Loose powder therefore heats only by contact with the
graphite crucible, which is itself a susceptor at 7 kHz, and with the slugs. A cold-pressed pellet is different:
pressing cracks the skins and makes metal-to-metal contacts. At 5 times the bulk resistivity, δ is 3.4 mm and a 16 mm
pellet still couples (D/δ about 5); at 20 times it is 6.8 mm (D/δ about 2.4) and couples weakly. Either way the
pellet sinks into, or floats in, a pool that is already liquid, and the induction stirring breaks it up. Loose powder
in a pool tends to stay as a skinned sponge on the surface instead, and powder that reaches the conical floor could
plug the 0.5–0.7 mm nozzle.

**The routes** (fraction back = share of the revert's metal that ends up in a later pour; the model's values are
estimates, bracketed by the literature where there is any):

| Route | How it's done | Equipment and time | Fraction back | O risk | H risk | Lab can do it now? |
|---|---|---|---|---|---|---|
| **Skull and shot above 250 µm** (also a failed run's metal) | Saw the skull below its dross cap into pieces under 20 mm, wipe with IPA, dry; sieve out the >250 µm shot and charge it on the slugs | Band saw, 250 µm sieve, IPA, oven; about 10 min a run | Skull 0.92, shot 0.85 (estimates: solid metal with little surface) | Low. Shot carries about 40 ppm of film O (calculation, d₃₂ 300 µm, 3 nm film); the skull's sawn faces add about 30 ppm (estimate). The dross cap holds most of the melt's oxide and never goes back | Low once dry | **Yes** |
| **Oversize in cups bored from bar, chips charged again** | As on Oct 2: thin cup (0.060 in wall) with a press-fit plug and a #60 vent, oversize tapped in, cups plug-up on the slugs. The bored-out chips, machined dry, go in loose or pressed | Lathe; about 15 min a cup. A cup uses 65 g of bar and carries 15.9 g of powder (calculation) | Oversize 0.70, chips 0.75 (estimates) | Oversize film about 110 ppm, chips about 45 ppm (calculations below). The air inside the cup leaves through the vent during pump-down | Low if machined dry and the powder is dried (80 °C, at least 10 h, SOP) | **Yes** (done Oct 2). But the cups run out when the bar does, so they carry little of the oversize |
| **Powder pressed into pellets** (uniaxial; CIP) | Oversize pressed dry, with no die lubricant, into 16 mm pellets of about 12 g; dried before charging. CIP would press bigger slugs in a rubber bag | Hydraulic press (about 10–20 t) and a hardened 16 mm die; about 1.5 min a pellet. CIP needs a CIP unit | Oversize 0.80 (estimate; chip briquettes without flux recovered 83–94 % in induction, below; no data for spherical powder) | The particles keep their own film (about 110 ppm), but a pellet has far less open surface while it heats than loose powder | A lubricant (stearates, waxes) would add H and C, so press dry | **No**: no press or die was found in the lab's records (not checked at BYU) |
| **Powder sealed in thin Al foil or a thin can** | 40–50 g of oversize in degreased 1xxx foil, folded and pricked to vent, or in a crimped thin-wall tube of the same alloy's offcut; on top of the slugs | Foil, IPA, oven; about 3 min a packet | 0.60 (estimate; the packet's powder melts in only where the pool wets it) | Film about 110 ppm, plus the foil's own oxide (small: foil is about 1–2 % of a packet's mass) | Low if dried; a crimped can traps air and any moisture | **Yes** |
| **Loose powder into a melt that's already liquid** | Not possible here: no feed port, and the bell stays shut under argon from pump-down to pour | – | – | Loose powder floats as dross on Al (below) | – | **No** |
| **Chips pressed into pucks** | Dry chips from cups or bar ends pressed into 16 mm pucks | Same press; about 1.5 min a puck | 0.85 (estimate; briquettes without flux: 83–94 %, below) | About 45 ppm of film O (calculation, chip 150 µm thick, 5 nm film) | Cutting fluid would add H and C: machine dry | Needs the press; loose dry chips (0.75) can go in now |
| **Sintered or hot-pressed preforms** | Powder or chips hot-pressed or sintered into slugs before charging | Hot press or vacuum furnace; hours a batch | About 0.9 (estimate) | Heating powder before the melt adds oxide unless it is done under vacuum or argon, and Al skins don't sinter away | Low | **No**, and it would give little more than cold pellets |
| **Oversize blended with fresh bar** | Any route above at up to half a charge | – | – | Dilution holds the powder's O near the one-pass level (§3) | – | **Yes**: the model blends this way by default |
| **Consolidation melt** | Melt pellets or packets in the atomizer with the plate off, pour into the catch bowl, then saw the button into slugs | One run per 250–300 g of revert | About 0.9 of what melts (estimate) | One more melt's oxide, but the button couples and charges like bar | Low | **Yes**, but it spends a run |

**What the literature and the rePOWDER community do** (literature unless marked; full list in §7):
- **AMAZEMET says the induction rePOWDER takes any form,** "chips, failed AM prints, damaged samples, rods, wire,
  powder", placed in the crucible and mixed by the magnetic stirring
  ([rePOWDER page](https://www.amazemet.com/repowder/), vendor). Its own case studies, though, first arc-melt chips and
  irregular powder into ingots, and its [Powder2Powder page](https://www.amazemet.com/powder2powder/) says "the
  unusable powder needs excessive reprocessing to convert it into suitable feedstock form before it can be atomized
  again". Powder2Powder feeds powder into a plasma-melted pool on the sonotrode; the lab has the induction module, not
  the plasma one. Neither page gives numbers.
- **Chips into an ultrasonic atomizer.**
  - Müller 2023 re-atomized CuAl9.5Fe (bronze) chips on a rePOWDER: 77 % of the charge became powder, and the chips'
    727 ppm O fell to 125 ppm in the powder because the oxide rose into the slag
    ([doi:10.1088/1757-899X/1296/1/012036](https://doi.org/10.1088/1757-899X/1296/1/012036), measured).
  - Medapati 2026 atomized AlSi10Mg milling chips, machined without coolant and charged without cleaning, on two
    vendors' induction ultrasonic atomizers (graphite crucibles; settings not given). One made 84.4 % of its powder
    below 100 µm, the other 51.2 %, put down to "oxidation or slag formation from contaminated feedstock". No O was
    measured. LPBF parts from the powder reached over 99.3 % density
    ([doi:10.2351/7.0001913](https://doi.org/10.2351/7.0001913), measured).
  - Gas atomization of scrap, for scale: the 20–63 µm cut of an EN AC-46000 (AlSi9Cu3, a 319-type alloy) powder held
    0.036 wt % O when made from scrap and 0.049 wt % from ingot, with about 5 ppm H in both (Gobber 2025,
    [doi:10.2497/jjspm.15c-t1-17](https://doi.org/10.2497/jjspm.15c-t1-17), measured).
- **Chip and briquette recovery without flux** (the numbers behind the chip and pellet rows above):
  - Puga 2009: AlSi12Cu1 swarf briquettes in a 1.5 kHz induction furnace recovered about 85 % (under 60 % in a
    resistance furnace, with about 30 % dross). Argon raised it from 60.8 % to 83.3 %, 850 °C was best, the most
    porous briquettes did best (the melt gets into them), and a molten heel above a third of the charge gave about
    90 %. Up to 80 % swarf in the charge did not lower recovery
    ([doi:10.1016/j.jmatprotec.2009.03.007](https://doi.org/10.1016/j.jmatprotec.2009.03.007), measured).
  - Mikita 2026: an industrial briquette of AlSi and AlMgSi chips (2.29 g/cm³) melted in air in a lab induction
    furnace at about 850 °C with no flux kept 94.2 % of its mass (one melt;
    [doi:10.3390/app16126219](https://doi.org/10.3390/app16126219), measured).
  - Vallejo-Olivares 2023: bare sheet chips charged loose into a 1 kg heel under argon made 9 % dross; uniaxial
    briquettes reached 2.04 g/cm³ ([doi:10.1007/s40831-023-00773-3](https://doi.org/10.1007/s40831-023-00773-3),
    measured).
  - EN 13920, as summarized by Capuzzi 2018: single-alloy turnings yield at least 90 % metal, 95.3 % on average, and
    electric furnaces lose 0.5–3 % of the metal ([doi:10.3390/met8040249](https://doi.org/10.3390/met8040249),
    literature review).
- **Fine particles need flux to join the melt.** Sawing chips under 1 mm, pressed at 170–720 MPa (at most about
  1.63 g/cm³), recovered 57–94 % only in a NaCl–KCl–cryolite salt (Palimąka 2020,
  [doi:10.24425/afe.2020.133353](https://doi.org/10.24425/afe.2020.133353), measured). No study was found that
  re-melts spherical Al powder, pressed or loose, without flux. That is why the oversize's fraction back (0.6 in foil,
  0.8 in pellets) is the model's least certain input, and why the test plan (§6) measures it first.
- **Pressing.** Irregular Al premix powder reaches about 92 % of full density at 200 MPa (Meluch 2010 thesis,
  [etheses.bham.ac.uk/709](https://etheses.bham.ac.uk/709/), measured); no green-density curve was found for
  spherical atomized Al-Si powder, which interlocks less. A 16 mm die at 400 MPa needs about 8 t (calculation). To
  sink in liquid Al (about 2.3 g/cm³) a compact must be above about 85 % of full density (estimate); Puga held his
  briquettes under the melt with a tube. Here the pellets sit on the slugs and are swallowed as the pool forms.

**Ranking for this campaign.** The skull and shot go back on every run (no equipment, low O). For the oversize, foil
packets are what the lab can do now. Pressed pellets give more (0.80 against 0.60 in the model) if a press and die are
found. Cups add almost nothing for this bar (README §3). The fines below 15 µm never go back (§3).

## 3. Oxygen (and hydrogen) per pass

No lab powder or re-melt has had its oxygen measured (§1), so everything here is a model built from the lab's
chamber O₂ readings, particle sizes from SEM, and the literature. The test plan (§6) measures it.

### 3.1 Where the oxygen in the 15–63 µm powder comes from

| Source | How it scales | Value used (central; range) | Label |
|---|---|---|---|
| **Native oxide film on what is charged.** O = 6·t·ρ_ox·w_O / (d·ρ_metal) for a sphere of Sauter diameter d with an Al₂O₃ film t thick (3.95 g/cm³, 47 % O) | 1/d | At t = 3 nm (2–4): fines <15 µm (d₃₂ 12 µm) **1,010 ppm**; 15–63 µm (50 µm) 243; oversize 63–250 µm (110 µm) 110; shot >250 µm (300 µm) 40; dry chips (150 µm thick, 5 nm film) 45; fresh bar 20 | Calculation; d₃₂ by class from the lab's SEM counts; film 2–4 nm from virgin gas-atomized AlSi10Mg at about 4 nm (XPS) and about 500 ppm (inert gas fusion), Raza 2021 ([doi:10.1016/j.matdes.2020.109358](https://doi.org/10.1016/j.matdes.2020.109358)) |
| **Share of the charged oxide that reaches the powder (φ).** The rest stays in the dross and skull | – | 0.5 (0.25–1.0) | Estimate. Bronze lost most of its chips' oxide to slag (727 → 125 ppm, φ below 0.17; Müller 2023), but Al₂O₃ films don't float out of liquid Al the same way (3.2) |
| **Pickup in flight**, until the droplet is solid | Flat in d; ∝ chamber O₂ | At the pour, limited by the O₂ in the chamber (57 L plus about 30 L of argon fed during the pour, over about 270 g atomized): 9 / 21 / 43 / 103 / 151 ppm at 20 / 50 / 100 / 240 / 352 ppm O₂. If a leak keeps refilling the O₂, gas-phase mass transfer bounds it at 1.8 ppm per ppm O₂ (36–634 ppm) | Simulation (`feedstock-mechanisms/` C) on the lab's chamber readings (measured) |
| **Moisture** on the revert | ∝ surface | Each ppm of adsorbed water adds 16/18 ppm O: about 9 ppm if dried (80 °C, at least 10 h, SOP), about 89 ppm as stored | Estimate |
| **Hydrogen** | – | Liquid Al holds only about 1 ppm H by mass at these temperatures; the rest of the water's H leaves as gas. H that stays ends up as gas porosity in the LPBF part | Literature (3.3) |

The lab's chamber log shows why the pour matters most: of four runs read during the pour, two rose 7–10 times from
the pre-pour reading (6063: 19 → 140 ppm; NAB: 24 → 240 ppm), and Nov 13 read 1,000 ppm 15 min before the pour and
352 ppm during it (measured; `feedstock-mechanisms/` C). At 240 ppm the in-flight term alone is 103–432 ppm, more
than the 15–63 µm powder's own film.

### 3.2 Does the oxide survive the re-melt? (bifilms)

<!-- B1_BIFILMS -->

### 3.3 Published oxygen limits for LPBF aluminum powder, and what more oxygen does

<!-- B1_LIMITS -->

### 3.4 Oxygen after N passes, and the pass limit for each stream

The model (`o_after_passes()` in `scripts/recycle.py`) charges one stream again and again, either as the whole charge
or as half of it with fresh bar, and reports the O of the 15–63 µm powder each melt makes. Melt 1 is fresh bar.
Three cases bracket the unknowns: **central** (3 nm film, φ 0.5, 50 ppm O₂ at the pour, revert dried), **all oxide
carried** (φ 1.0), and **pessimistic** (4 nm film, φ 1.0, 240 ppm O₂ with a leak feeding it, revert as stored).
Re-melts counted are those after the first melt while the in-range powder stays under the limit (simulated):

<!-- BEGIN o_passes -->
| Stream re-charged | Share of each charge | Central: melts 1 / 2 / 3 / 6 (ppm) | Re-melts under 500 / 1,000 | All oxide carried: melts 1 / 2 / 3 / 6 | Re-melts under 500 / 1,000 | O₂ 240 ppm leak: melts 1 / 2 | Re-melts under 1,000 |
|---|---|---|---|---|---|---|---|
| 63–250 µm oversize | 100 % | 274 / 339 / 372 / 400 | >5 / >5 | 284 / 424 / 565 / 987 | 1 / >5 | 775 / 1443 | 0 |
| 63–250 µm oversize | 50 % | 274 / 307 / 315 / 317 | >5 / >5 | 284 / 354 / 389 / 420 | >5 / >5 | 775 / 1109 | 0 |
| >250 µm shot | 100 % | 274 / 304 / 319 / 333 | >5 / >5 | 284 / 355 / 425 / 638 | 3 / >5 | 775 / 1350 | 0 |
| >250 µm shot | 50 % | 274 / 289 / 293 / 294 | >5 / >5 | 284 / 319 / 337 / 352 | >5 / >5 | 775 / 1063 | 0 |
| Skull, dross cap cut off | 100 % | 274 / 284 / 289 / 293 | >5 / >5 | 284 / 314 / 344 / 434 | >5 / >5 | 775 / 805 | >5 |
| Skull, dross cap cut off | 50 % | 274 / 279 / 280 / 281 | >5 / >5 | 284 / 299 / 306 / 313 | >5 / >5 | 775 / 790 | >5 |
| Dry chips | 100 % | 274 / 301 / 301 / 301 | >5 / >5 | 284 / 338 / 338 / 338 | >5 / >5 | 775 / 909 | >5 |
| Dry chips | 50 % | 274 / 287 / 287 / 287 | >5 / >5 | 284 / 311 / 311 / 311 | >5 / >5 | 775 / 842 | >5 |
| <15 µm fines | 100 % | 274 / 789 / 1047 / 1273 | 0 / 1 | 284 / 1325 / 2366 / 5488 | 0 / 0 | 775 / 2644 | 0 |
| <15 µm fines | 50 % | 274 / 532 / 596 / 617 | 0 / >5 | 284 / 804 / 1065 / 1292 | 0 / 1 | 775 / 1709 | 0 |
<!-- END o_passes -->

![Figure 8](figures/fig8_oxygen_per_pass.png)

**Pass limits** (simulated; 500 ppm is the virgin AlSi10Mg level, 1,000 ppm the model's cap, §3.3):
- **Skull (dross cap cut off) and dry chips:** no limit within six melts in any case below the pessimistic one. They
  carry little surface.
- **Shot above 250 µm:** no limit within six melts in the central case; three re-melts under 500 ppm if all its oxide
  is carried.
- **Oversize 63–250 µm:** no limit within six melts in the central case (it levels off near 400 ppm as the whole
  charge, near 317 ppm at half). If all its oxide is carried, one re-melt as the whole charge stays under 500 ppm, and
  more than five at half. With 240 ppm O₂ at the pour, even the first melt makes 775 ppm, and no re-melt stays under
  1,000 ppm as the whole charge.
- **Fines below 15 µm: never.** One re-melt as the whole charge puts the in-range powder at 789 ppm, and two at
  1,047 ppm, in the central case.

**What never goes back:** the fines below 15 µm, the skull's dross cap, anything wetted by coolant or stored undried
for weeks, and revert from a run whose chamber read above 100 ppm O₂ during the pour, unless inert gas fusion clears
it.

### 3.5 Countermeasures

<!-- B1_COUNTER -->

## 4. The recycle loop: 15–63 µm from 5 kg of bar, one pass against the loop

**How the model works** (`scripts/recycle.py`; every input is an estimate unless marked):
1. **Each run splits its charge** into 15–63 µm powder (y), 63–250 µm oversize (o), shot above 250 µm (s), fines
   below 15 µm (f), skull (k: metal left in the crucible or poured unatomized) and loss (L: spatter, crucible residue,
   powder that can't be swept up). The splits per estimate:

<!-- BEGIN splits -->
| Estimate | y: 15–63 µm | o: 63–250 µm | s: >250 µm shot | f: <15 µm | k: skull | L: lost | Basis |
|---|---|---|---|---|---|---|---|
| Low | 5.0 % | 52.0 % | 3.0 % | 0.0 % | 35.0 % | 5.0 % | Al runs as run so far, with the restart fixes: about 60 % of the charge atomized (estimate), 8 % of that powder in range (SEM of the 4047 and 6063 lots, measurement), 5 % of it above 250 µm (4047 SEM, measurement); the rest stays in the crucible or pours unatomized |
| Mid | 10.1 % | 76.1 % | 7.7 % | 0.3 % | 2.8 % | 3.0 % | NAB Oct 27 by sieve (91.2 % of the charge below 250 µm, measurement), sizes scaled by Lang's ratio to Al (calculation); shot, skull and loss split of the other 8.8 % estimated |
| Tuned setup | 20.0 % | 67.5 % | 2.0 % | 0.5 % | 5.0 % | 5.0 % | Recommended fine-Al setup (1.5:1 reducing booster, Mo plate, slow pour): 90 % atomized (estimate from the trainer's best run and NAB Oct 27); the Oct 22 4047 lot's size spread with its count median at Lang's 59 µm puts 24 % of the powder in range (calculation); 0.90 x 0.24 = 22 %, rounded to 20 % |
| High | 30.0 % | 42.0 % | 3.0 % | 2.0 % | 18.0 % | 5.0 % | Published rePOWDER results: 77 % of the charge to powder (Müller 2023), 40 % of it below 63 µm (Ukabhai 2025) (literature); the 23 % not atomized split into skull and loss (estimate) |
<!-- END splits -->

2. **Revert goes in first.** Each 300 g charge takes the skull (up to half the charge) and, by the route, oversize
   and chips up to half the charge (cups: 37 %, the powder share of a cup) while there is still bar; the rest is
   fresh bar. Once the bar is used up, revert may fill the whole charge (cups can't: they are made from bar). A last
   short charge runs if at least 90 g is left.
3. **Recovery.** Only the route's fraction back (§2) of each revert stream reaches the pour. The rest joins the loss.
4. **Oxygen cap.** The model computes each run's 15–63 µm oxygen (§3, central case). If a charge would put it over
   1,000 ppm, the revert share is halved, and halved again, until it fits. Revert that can't fit is left over.
5. **Outputs.** Cumulative 15–63 µm from 5 kg of bar (2 % lost to saw cuts), runs, the mass-weighted O of the
   in-range powder and of its worst run, the mean number of melts per gram, and, by bisection, the bar needed for
   3 kg. Hands-on time is 1.75 h a run (about 1 h for the run, README §2, and 0.75 h to sieve and weigh every
   stream), plus 10 min a run to cut the skull and the route's preparation time (§2).

**From 5 kg of bar** (estimates):

<!-- BEGIN loop_5kg -->
| Estimate | 15–63 µm per pass | One pass | Skull and shot re-charged | + oversize in cups | + oversize in foil packets | + oversize pressed into pellets |
|---|---|---|---|---|---|---|
| Low | 5 % | 0.24 kg, 17 runs | 0.37 kg, 26 runs | 0.38 kg, 29 runs | 0.71 kg, 60 runs | **1.02 kg**, 79 runs |
| Mid | 10 % | 0.49 kg, 17 runs | 0.54 kg, 18 runs | 0.55 kg, 21 runs | 1.08 kg, 48 runs | **1.63 kg**, 64 runs |
| Tuned setup | 20 % | 0.98 kg, 17 runs | 1.04 kg, 18 runs | 1.06 kg, 20 runs | 1.83 kg, 40 runs | **2.45 kg**, 48 runs |
| High | 30 % | 1.47 kg, 17 runs | 1.81 kg, 21 runs | 1.83 kg, 23 runs | 2.62 kg, 35 runs | **3.06 kg**, 38 runs |
<!-- END loop_5kg -->

**Bar, runs and hands-on hours for 3 kg in range** (estimates):

<!-- BEGIN loop_3kg -->
| Estimate | One pass | Skull and shot re-charged | + oversize in foil packets | + oversize pressed into pellets |
|---|---|---|---|---|
| Low | 61 kg, 200 runs, 350 h | 40.0 kg, 207 runs, 397 h | 20.9 kg, 249 runs, 508 h | **14.6 kg, 229 runs, 504 h** |
| Mid | 30 kg, 100 runs, 175 h | 27.5 kg, 101 runs, 193 h | 13.8 kg, 132 runs, 275 h | **9.2 kg, 117 runs, 271 h** |
| Tuned setup | 15 kg, 50 runs, 88 h | 14.3 kg, 51 runs, 98 h | 8.2 kg, 65 runs, 135 h | **6.1 kg, 58 runs, 132 h** |
| High | 10 kg, 34 runs, 60 h | 8.3 kg, 34 runs, 65 h | 5.7 kg, 40 runs, 81 h | **4.9 kg, 38 runs, 81 h** |
<!-- END loop_3kg -->

**Oxygen in the 15–63 µm powder, ppm** (simulated, central case):

<!-- BEGIN loop_oxygen -->
| Estimate | One pass | Loop with pellets: average | Loop with pellets: worst run | Mean melts per gram |
|---|---|---|---|---|
| Low | 286 | 345 | 446 | 4.1 |
| Mid | 274 | 342 | 441 | 3.2 |
| Tuned setup | 275 | 330 | 468 | 2.5 |
| High | 279 | 314 | 375 | 2.1 |
<!-- END loop_oxygen -->

![Figure 7](figures/fig7_recycle_loop.png)

**What it shows.**
- **The loop roughly triples the output per kg of bar at the mid estimate** (0.49 → 1.63 kg from 5 kg with pellets)
  and gives 2.5 times at the tuned setup (0.98 → 2.45 kg). It gets close to the closed-form limit with no oxygen cap
  and unlimited runs, y / (1 − Σ recycled share × fraction back), which is 33 % of the bar at mid and 49 % at the
  tuned setup.
- **The cost is runs and hours.** At mid, 5 kg of bar takes 64 runs instead of 17. For 3 kg in range at mid, the loop
  needs 9.2 kg of bar instead of 30 kg, but 117 runs and about 270 hands-on hours instead of 100 runs and 175 hours.
  At the tuned setup it is 6.1 kg of bar, 58 runs and about 130 hours.
- **Re-charging only the skull and shot adds little** (0.49 → 0.54 kg at mid), because most of the off-size is
  powder. Getting the oversize back is what matters, and its fraction back is the most uncertain input: 0.6 or 0.9
  instead of 0.8 moves the mid result from 1.63 kg to 1.08 or 2.18 kg (below).
- **Oxygen doesn't limit the loop in the central case.** The worst run's in-range powder is 441 ppm at mid, under the
  500 ppm typical of virgin gas-atomized AlSi10Mg (§3). It does limit it if all the charged oxide is carried
  (φ = 1: worst run 951 ppm, and the cap starts to bind) or if the chamber O₂ during the pour stays near the 240 ppm
  read on Oct 27 with a leak feeding it (837 ppm on average; 0.92 kg instead of 1.63 kg).

**Sensitivity** (pellet route; `data/recycle_sensitivity.csv`):

<!-- BEGIN sensitivity -->
| Estimate | Change from the central case | 15–63 µm from 5 kg | Runs | O, average / worst run (ppm) | Bar for 3 kg | Runs for 3 kg |
|---|---|---|---|---|---|---|
| Mid | central | 1.63 kg | 64 | 342 / 441 | 9.2 kg | 117 |
| Mid | eta_oversize=0.6 | 1.08 kg | 48 | 325 / 421 | 13.8 kg | 132 |
| Mid | eta_oversize=0.9 | 2.18 kg | 81 | 352 / 472 | 6.9 kg | 110 |
| Mid | phi=0.25 | 1.63 kg | 64 | 297 / 352 | 9.2 kg | 117 |
| Mid | phi=1.0 | 1.28 kg | 49 | 485 / 951 | 11.7 kg | 115 |
| Mid | O2=20 ppm | 1.63 kg | 64 | 320 / 385 | 9.2 kg | 117 |
| Mid | O2=240 ppm, leak-fed (bound) | 0.92 kg | 34 | 837 / 936 | 16.2 kg | 111 |
| Mid | O cap 500 ppm | 1.63 kg | 64 | 342 / 441 | 9.2 kg | 117 |
| Mid | pessimistic O, cap 1000 | 0.63 kg | 22 | 925 / 937 | 23.2 kg | 105 |
| Tuned setup | central | 2.45 kg | 48 | 330 / 468 | 6.1 kg | 58 |
| Tuned setup | eta_oversize=0.6 | 1.83 kg | 40 | 318 / 447 | 8.2 kg | 65 |
| Tuned setup | eta_oversize=0.9 | 2.94 kg | 54 | 337 / 453 | 5.1 kg | 55 |
| Tuned setup | phi=0.25 | 2.45 kg | 48 | 294 / 379 | 6.1 kg | 58 |
| Tuned setup | phi=1.0 | 2.43 kg | 47 | 477 / 988 | 6.2 kg | 58 |
| Tuned setup | O2=20 ppm | 2.45 kg | 48 | 309 / 395 | 6.1 kg | 58 |
| Tuned setup | O2=240 ppm, leak-fed (bound) | 1.88 kg | 35 | 839 / 874 | 7.9 kg | 56 |
| Tuned setup | O cap 500 ppm | 2.45 kg | 48 | 330 / 468 | 6.1 kg | 58 |
| Tuned setup | pessimistic O, cap 1000 | 1.30 kg | 23 | 931 / 968 | 11.4 kg | 53 |
<!-- END sensitivity -->


## 5. Setup audit: which runs show what the machine can do

Sterling expects better yields once the booster setup and plate are right. This is what each run used, from the run log
([PR 286](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/286)'s `atomizer-runs/runs.csv`), issues
[159](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/159) and
[219](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219), and the training notes. The booster ratio is
the stack's gain: 1:1.5 amplifies the amplitude at the plate, and 1.5:1 (the same booster turned round) reduces it.

| Run | Alloy, charge | Plate | Booster | Amplitude | Outcome | Limited by |
|---|---|---|---|---|---|---|
| Sep 29–30 (training) | 4047 bar; AlSi10Mg in a cup | CF, then Mo | 1:1.5, 1:1, then 1.5:1 | 80–90 % | Reduced-booster run "not complete": the stream was too fast and dripped off the plate | Training |
| Oct 2 (`u23y78`) | 4047 powder in a 6063 cup, not weighed | Mo | 1.5:1 | 90 % | Most not atomized | **Setup**: 0.17 bar "definitely too high", plate too far |
| Oct 6 (`4yghtr`) | 6063, 180 g | small CF | 1:1 | 50 % (not set on purpose) | Little powder | **Setup**: upper sonotrode in the stream's way, ultrasonics started after the sealing rod opened |
| Oct 8 (`kj0461`) | Al, three rods | CF | 1.5:1 | 92–100 % | Melt froze on the plate tip | **Setup**: the trainer says CF plates don't work on the 1.5:1 booster |
| Oct 21 | 4047, 169 g | small Mo | 1.5:1 | 100 % | Very little powder | **Setup**: plate placed by eye, slow corrections |
| Oct 22 (`c3k0n5`) | 4047, 169 g | small Mo | 1.5:1 | 90→100 % | "A lot better", still below target | **Partly**: plate "still a little low", charge below the SOP's 250–300 g. The closest Al run to the recommended setup |
| Oct 27 (`k7m2q9`) | NAB, 1,080 g | W-coated CF, new | 1:1.5 | 90 % | 91 % of the charge below 250 µm (measured) | **Representative** (for bronze) |
| Oct 28 | NAB, 858 g | W-coated CF, reused | 1:1.5 | 90→100 % | About 3 % usable | **Setup**: coat worn through on reuse |
| Nov 5 (`n05oun`) | NAB, 952 g | W-coated CF, new | 1:1.5 | 90 % | Good at first, then the generator tripped and the nozzle froze | **Equipment** |
| Nov 10 (`834try`) | NAB, 816 g | W-coated CF, new | 1:1.5 | 90 % | About 75 % (operator's estimate), unstable | Mostly representative |
| Nov 13 | NAB, 816 g | W-coated CF, reused and flipped | 1:1.5 | 90 % | Shot, not powder; the collection cup was damaged | **Setup**: reused plate, no cone shields, O₂ read 1,000 then 352 ppm |

- **No aluminum run is representative.** All five Al runs were limited by setup. None was weighed, and all were
  169–180 g, below the SOP's 250–300 g. The Al lots' 2–12 % in range by SEM (README §3) measures these setups, not the
  machine.
- **The one representative run is bronze, and it used the coarsest setup.** Oct 27 used the amplifying 1:1.5 booster,
  which the trainer says gives the coarsest powder, on a W-coated carbon-fiber plate. The README's mid estimate
  scales that run's size distribution to Al. It therefore carries the coarse booster with it.
- **Booster material.** No source records what the boosters are made of. The Dec 4 inventory
  ([PR 327](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/327)) lists one 1:1 and one 1:1.5 booster,
  while the training notes say the 1.5:1 setup is the 1:1.5 booster turned round. If "material" meant the plate,
  the Al runs used carbon fiber on Oct 6 and 8 and small Mo plates on Oct 2, 21 and 22. Record the booster's
  material and its gain marking at the restart.

**What AMAZEMET's trainer recommended for aluminum** (training SOP and notes, as transcribed):
- **Booster.** 1.5:1 (reducing) gives the finest powder and makes plates last longest. It "needs a good slow pour".
  1:1.5 (amplifying) gives the coarsest powder, works only with CF plates and "immediately destroys" metal plates.
  1:1 is in between.
- **Plate.** Mo is the "gold standard" for Al. Wider or longer Mo plates suit Al at low amplitude.
- **Amplitude.** Start near 90 %, keep it at 80–100 %, and lower it once the stream atomizes steadily. Lower gives
  finer powder. Every lab run was at 90–100 %, and none went lower.
- **Nozzle.** 0.5 mm is standard. Al-Si-Mg "works at 0.5 but is more reliable at 0.7".
- **Temperature.** Drop to 780–800 °C at the first slump, with a metal plate, and hold 2 min. The lab ran at
  810–840 °C.
- **Where the stream lands.** As high on the plate as it can without passing over the top, in the middle. A thin
  stream or single droplets atomize most steadily.
- **Charge.** 250–300 g.
- **Conversion.** The trainer called the best reduced-booster run about 90 % conversion to powder: "still not very
  fine, but pretty good".

**The setup to try first in the restart** (estimate, from the above). If the Mo plate on the reducing booster does
not atomize steadily, the published alternative is a carbon-fiber plate, as in AMAZEMET's own Al papers, but on the
1:1 booster, since CF froze on the reducing booster on Oct 8:

| Setting | First try | Why |
|---|---|---|
| Booster | 1.5:1 (reducing) | Finest powder, longest plate life (trainer) |
| Plate | New large solid Mo (14 in stock) | "Gold standard" for Al; wider suits low amplitude |
| Amplitude | 90 % to start, then down in 5 % steps to 80 % while it still atomizes | Lower is finer (trainer; SAC305 literature in the README) |
| Nozzle | 0.5 mm graphite, 0.7 mm if it clogs | Trainer |
| Pour pressure | 0.15 bar, up in 0.02 bar steps only if the stream stops | Oct 2's 0.17 bar was too fast; a slow pour |
| Plate height | Set with the gauge ([issue 164](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/164)) so the stream lands high and centered | Oct 21–22 |
| Setpoint | 780–800 °C after the first slump, 2 min hold | Trainer |
| Order | Ultrasonics on and the upper sonotrode clear before the sealing rod opens | Oct 6 |
| Chamber | O₂ under 50 ppm before the pour, cone shields fitted, O₂ logged at 1 Hz | Trainer; Nov 13 |
| Charge | 300 g | SOP |

### The tuned-setup row

No run has measured the 15–63 µm share of the recommended setup, so the row is built from two pieces, and both are
labeled.

1. **Size spread (calculation from measurement).** The Oct 22 4047 lot (`c3k0n5`, 725 particles counted by SEM) is the
   closest Al run to the recommended setup: the 1.5:1 booster under a Mo plate. Its count median was 77.7 µm, against
   59 µm from Lang's relation for this alloy at 40 kHz (README §3). The plate sat "a little low" and the charge was
   small, so the lot is taken to have the right *shape* of distribution but to be too coarse. Scaling every size by
   59 / 77.7 = 0.765 puts the count median at Lang's value, and then **23.5 %** of the powder's mass falls in
   15–63 µm, 0.004 % below 15 µm and none above 250 µm (`lot_scaled_to_lang()` in `scripts/analysis.py`). The same
   scaling gives 12.9 % for the Oct 6 6063 lot (`4yghtr`, scale 0.984) and 29.3 % for `abc57t` (scale 0.861).
2. **Share of the charge atomized (estimate).** The trainer called the best reduced-booster run about 90 %
   conversion to powder, and Oct 27 put 91 % of a bronze charge below 250 µm (measured). 90 % is used.

0.90 × 23.5 % = 21.2 % of the charge, rounded to **20 %** (estimate). That is twice the mid estimate and two-thirds of
the high one. The scaled 6063 and `abc57t` shapes give 12 % and 26 % on the same basis.

**Against AMAZEMET's published Al runs** (calculation on literature values; `published_al_at_40khz()` in
`scripts/analysis.py` fits a log-normal through each published volume Dv10/50/90 and scales it by Lang's relation to a
319-type melt at 40 kHz):

| Published run (60 kHz, induction, graphite crucible) | Published Dv10 / 50 / 90 (µm) | 15–63 µm share of the powder at 40 kHz | Share of the charge to powder (published) | 15–63 µm, % of charge |
|---|---|---|---|---|
| Priyadarshi 2024, pure Al, CF plate, 60 % power, slow pour ([doi:10.1016/j.addma.2024.104033](https://doi.org/10.1016/j.addma.2024.104033)) | 18.2 / 31.8 / 59.1 | 82 % | over 80 % | 65 % |
| Same, 100 % power | 21.3 / 41.7 / 82.8 | 62 % | over 80 % | 49 % |
| Singh 2026, Al-13Si, CFC plate, pressure ramp ([doi:10.1007/978-3-032-13832-3_51](https://doi.org/10.1007/978-3-032-13832-3_51)) | 44 / 80 / 162 | 16 % | 80–90 % below 300 µm | 14 % |
| Singh 2026, pure Al, CFC plate | 42 / 70 / 159 | 25 % | 80–90 % | 21 % |

AMAZEMET's web page gives d50 45–60 µm at 40 kHz and says up to 80 % of the powder can be used
([rePOWDER page](https://www.amazemet.com/repowder/), vendor). The tuned row's 20 % sits with Singh's runs, at the
cautious end; Priyadarshi's slow pour at low amplitude shows what the machine can reach. Both published groups used
carbon-fiber plates at 60 kHz, and no published Mo-plate Al data was found.

**Caveats.**
- On the bronze, SEM put 1.8 times more of the sub-250 µm powder below 63 µm than the sieve did (README §3). If the
  Al lots share that bias, the tuned share could be nearer 12 %, close to the mid estimate.
- Scaling to Lang's median assumes the recommended setup removes the coarsening (plate too low, stream too fast)
  without changing the spread. The 1.5:1 booster lowers the amplitude at the plate, which the SAC305 results in the
  README suggest also narrows the spread; that would raise the share. Neither direction is measured.
- Run R1 of the test plan (§6) measures this row directly, by sieve and by weighing every stream.

For the loop (§4), the tuned split is 20 % in range, 67.5 % at 63–250 µm, 2 % shot above 250 µm, 0.5 % fines,
5 % skull and 5 % lost (estimates, with 90 % atomized).

## 6. Test plan: the lab's own 4047, before the bar arrives

The point is to measure, on an alloy the lab already has, the three numbers the loop model has to guess:
- the one-pass split with the tuned setup (y, o, s, k, L in §4);
- the share of re-charged oxide that reaches the powder (φ);
- the recovery of the chosen route (η).

Each answer then changes the order quantity for the outside group's bar. This plan needs no new equipment unless
the pellet route is chosen. All times and counts are estimates.

**Material.** The inventory lists four 8-inch 4047 rods. The diameter isn't recorded: as 3/4-inch rod that is
about 0.6 kg. The plan below uses about 1.2 kg of fresh 4047 (four 300 g charges), so order about 1.5 kg of 3/4-inch
4047 rod with the January restart.

**Runs** (setup as in §5; weigh every input and output to 0.1 g; sieve every run at 45, 63, 106, 150 and 250 µm):

| Run | Charge | What it measures |
|---|---|---|
| R1 | 300 g fresh 4047 | Pass 1 with the tuned setup: the split and the PSD, O and H by sieve cut |
| R2 | 300 g fresh 4047, amplitude 80 % if R1 was stable at 90 % | Repeatability, the effect of amplitude, and more oversize for R3 |
| R3 | 300 g of revert only: the 63–250 µm cut of R1 and R2 by the chosen route, plus their shot and trimmed skull | Pass 2 at 100 % revert: φ (the strongest signal) and the route's η |
| R4 | 150 g revert + 150 g fresh | Pass 2 at the 50 % blend the campaign would use |
| R5 | 300 g of the R3 and R4 revert | Pass 3: does oxygen keep climbing or level off? |

R1 and R2 take one lab day. Preparing the revert takes a day: dry it overnight at 80 °C, then press pellets, bore
cups or make packets. R3 and R4 take one day and R5 half a day. **About 4 lab days in all**, plus about 4 h of
sieving.

**Oxygen and hydrogen** by inert gas fusion (IGF: O and N on a LECO ONH836-class instrument; H in aluminum by
ASTM E2792 hot extraction), about 1 g per analysis:

| Sample | Analyses |
|---|---|
| Fresh 4047 bar, in duplicate | 2 |
| R1: <45, 45–63, 63–106, 106–150 and 150–250 µm, with 45–63 in duplicate | 6 |
| Revert as charged (a pellet, or a cup with its powder), chips, trimmed skull | 3 |
| R3: the same five cuts, with 45–63 in duplicate | 6 |
| R4: 45–63 and 63–106, in duplicate | 4 |
| R5: <45, 45–63 and 63–106, with 45–63 in duplicate | 4 |
| Stepped-temperature (fractional) IGF on R1 and R3 45–63 µm, to split surface from bulk oxygen | 2 |
| **Total** | **27** |

- **φ comes straight from these.** φ ≈ [O(R3, 45–63) − O(R1, 45–63)] / [O(revert) − O(bar)]. The fractional runs
  check it, since carried oxide should show up as bulk oxygen, not surface oxygen.
- **Where.** No public listing shows an ONH analyzer at BYU or the University of Utah (checked online, not by asking).
  Ask BYU Chemistry and Mechanical Engineering first. Commercial labs that list this work:
  - [EAG Laboratories](https://www.eag.com/app-note/iga-fractional-o-n-h-analyses-of-powder-feedstocks-for-additive-manufacturing/)
    does fractional O/N/H on additive-manufacturing powder, under ISO 17025.
  - [Laboratory Testing Inc.](https://labtesting.com/services/metal-and-materials-testing/chemical-analysis/leco-gas-analysis/)
    lists LECO ONH836 analyzers and a RHEN602 for hydrogen in aluminum.
  - [Element](https://www.element.com/materials-testing-services/chemical-analysis-labs/leco-analysis) does LECO analysis.
- **Cost and turnaround.** None of these labs publishes a price or turnaround. Both come by quote, and no quote was
  requested. Allow 2–3 weeks from shipping (estimate).

**Chamber O₂ at 1 Hz.** The run log holds one reading per run, mostly before the pour, and the pour can be 7–10×
higher (`feedstock-mechanisms/` §C). Log from pump-down to the end of the pour on every run. The HMI camera Pi
already watches the HMI, so reading the O₂ value off its frames at 1 Hz needs no change to the machine. A direct tap
on the sensor's output would be better, if AMAZEMET confirms one exists.

**Timing.** If the restart happens in late January, the runs end in the first week of February. IGF results would then
arrive in mid-to-late February, about when the bar does. **Decision rules** (estimates):
- If R1's 45–63 µm oxygen is already over 500 ppm, fix the chamber O₂ before re-charging anything. In the model, the
  chamber O₂ during the pour matters more than any re-charge route.
- If φ ≤ 0.5 and R3 stays under the O cap, run the campaign as a loop with up to 50 % revert per charge.
- If φ is near 1, allow one or two re-melts per gram, and always blend with fresh bar.
- If the route's η is under 0.6, fall back to re-charging only the skull and shot.

<!-- LIT -->

