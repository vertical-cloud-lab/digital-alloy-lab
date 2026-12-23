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

**Contents:** [1 What the lab tried](#1-what-the-lab-has-already-tried-or-decided) · [2 Routes](#2-routes-for-charging-the-off-size-again) · [3 Oxygen and hydrogen](#3-oxygen-and-hydrogen-per-pass) · [4 The loop](#4-the-recycle-loop-1563-µm-from-5-kg-of-bar-one-pass-against-the-loop) · [5 Setup audit](#5-setup-audit-which-runs-show-what-the-machine-can-do) · [6 Test plan](#6-test-plan-the-labs-own-4047-before-the-bar-arrives) · [7 Literature and Edison](#7-literature-and-edison)

## 1. What the lab has already tried or decided

- **No re-melt of the lab's own metal has had its oxygen measured.** No lab powder has had its oxygen measured either.
  All the lab's O₂ numbers are chamber readings.
- **May 11, a warning about pressed powder** ([issue 140](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/140), moved from byu-vcl issue 104, still open): "if we tried to
  compress powder inside a aluminum crucible, and then melt it in the atomizer, it could eject molten metal." The
  issue proposes a vacuum hydraulic press. The hazard is gas or water sealed inside a compact (our reading), so every
  packed route below is vented or kept porous.
- **Sep 17, the install call with AMAZEMET** ([byu-vcl meeting notes](https://github.com/vertical-cloud-lab/byu-vcl/blob/9ac13e445b7df3362d846a32f825ee86f3ff0be9/docs/meetings/2026-09-17-repowder-install/transcript.md)). The plan was a bored Al rod packed with
  powder under a press-fit plug. The meeting summary records AMAZEMET's engineer as saying it was "fine as long as it
  isn't pure loose powder in the crucible". If the powder didn't fully melt, the fallbacks were to compact it harder
  (a hydraulic or vacuum press, possibly heated) or to arc-melt a master alloy first at the University of Utah.
- **Sep 30, training (charge `nzyjn0`).** Commercial AlSi10Mg powder was packed in a 6063 cup. The lab recorded that
  the cup melted but the powder did not consolidate (its query to Edison in
  [PR 179](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/179#issuecomment-6590015569); one run).
- **Oct 2 (lot `u23y78`): the one re-melt of the lab's own powder.**
  - The charge was the lab's freshly made 4047 powder in a 6063 cup with a 6063 plug
    ([issue 157](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/157#issuecomment-6353391236)).
  - Settings: 830 °C, 0.17 bar, Mo plate, 1.5:1 booster, 90 % amplitude, O₂ in the low 20s ppm.
  - Most of the charge didn't atomize. The pour pressure was too high and the plate too far away.
  - PR 179 records the 4047 core as melted, but the charge and the powder were not weighed, so how much of the
    powder joined the melt is unknown.
- **Oct 21–22, 4047.** After the Oct 21 run (169 g), the operator wrote: "We've got so much Al 4047 waste I wonder if
  we could reuse the material for another run"
  ([issue 159](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/159#issuecomment-6353394270)). Sterling
  replied: "Definitely an option, just introduces a new variable"
  ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/159#issuecomment-6353394637)). It wasn't
  done: Oct 22 was another 169 g run of 4047, and the runs after it were bronze.
- **Oct 27–28, NAB.** 732 g was left in the crucible or ran out unatomized, most of it from the failed Oct 28 run, and
  182 g of shot was above 250 µm
  ([sieve record](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6509252104)). None
  of it has been re-charged.
- **Planned but not run: E6, re-atomizing the lab's own 6063 powder**
  ([issue 152](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/152#issuecomment-6353386494), Sterling's
  request). The plan was 8.2 g of powder in a cup per 87 g charge, measuring "O pickup per pass". The Edison review
  attached to it in `atomizer-charge/` (branch `claude/issue-222-20260925-0343`) advised against fixing a pass count
  in advance, and called for oxygen by inert gas fusion after every pass.
- **Alternatives to machined cups** ([issue 250](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/250#issuecomment-6778615370),
  Nov 10; Claude's answer, not a decision). Machining is the real cost of a cup: about 40 min per cup-and-plug set
  (an estimate, never timed), with about 35 % of each blank lost to chips (this folder's `cup_route()`, counting kerf
  and facing, gives 44 % for the cup as made and 58 % for the thin cup). It listed foil packets, 6063 tube and
  thin-wall cups as easier containers, and noted that the lab "can remelt off-size fractions and leftovers,
  re-atomize our own powder".
- **The first NAB size distribution** ([issue 225](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/225))
  measured the Oct 27 lot by SEM. It is the basis of the README's mid estimate and says nothing about re-charging.
- **The SOP** ([PR 325](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/325), `SOP/atomizer-sop.md`)
  says: "Weigh the powder, splashes, catch-bowl metal and crucible leftovers separately. Unatomized metal is
  feedstock, not waste." The inventory's run log has a line for leftovers going back to the feedstock jar
  ([PR 327](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/327); its example, not a logged run). The SOP
  has no re-charge procedure. Its charge step says only "clean it with IPA and weigh it. At most 20 mm across;
  250–300 g for Al." The drying and machining rules used below come from the charge plan in `atomizer-charge/`
  (branch `claude/issue-222-20260925-0343`): dry powders at 80 °C for at least 10 h, and cut cups dry or with light
  oil, with no water-soluble coolant.
- **The plan for the powder cut** ([issue 337](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/337#issuecomment-7539368555))
  reads: "The oversize goes back into the charge." That was a plan from Claude, not a practice anyone settled on.
- **Advice against re-melting a skull** ([byu-vcl PR 232](https://github.com/vertical-cloud-lab/byu-vcl/pull/232#issuecomment-5826749986)).
  An earlier Edison-based note warned that a re-melted button "grows a fresh oxide skin… remelting folds it in →
  bifilms." Section 3 deals with this: cut the skull below its dross cap.
- **Pressed compacts** ([PR 179](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/179#issuecomment-6590015569),
  with the Puga figures in a [later comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/179#issuecomment-6647463028)).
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

**In short:** the lab has decided that unatomized metal is feedstock. It has packed powder in a cup twice (commercial
AlSi10Mg in training, and its own 4047 on Oct 2), without weighing anything. It has never measured what a re-melt does to oxygen.

## 2. Routes for charging the off-size again

The furnace is batch-loaded: the crucible (graphite, BN-coated, about 57 mm bore around a 12.6 mm sealing rod, both scaled from a drawing, not measured, with a
conical floor down to the pour hole; `atomizer-charge/repowder-reference/` on branch `claude/issue-222-20260925-0343`)
is filled before pump-down, and the chamber has no feed port. Whatever goes back has to be in the crucible from the
start, in pieces under 20 mm across, and should sit on top of at least half a charge of solid slugs so that it falls
into liquid metal.

**How induction couples to loose and pressed powder (calculation).** The skin depth is δ = √(ρ / (π f μ₀)). At the
furnace's 7 kHz (10 kW; AMAZEMET's furnace manual, as summarized in `atomizer-charge/repowder-reference/`) it is 0.98 mm for pure Al and 1.52 mm for a 319-type alloy at room temperature (about 27 % IACS),
2.2 mm near 500 °C, 3.2 mm in the liquid, and 21 mm in the graphite crucible (taking about 13 µΩ·cm near 500 °C,
28 µΩ·cm for the liquid and 12 µΩ·m for graphite; estimates). A load couples well when its diameter
is several skin depths (D/δ above about 3–4; textbook rule, estimate). A 19 mm slug has D/δ of 6–12 and heats
directly. A particle of 15–250 µm has d/δ of 0.01–0.16 (at room temperature) and absorbs almost nothing, because the oxide skin on every
particle also breaks the electrical path between them. Loose powder therefore heats only by contact with the
graphite crucible, which is itself a susceptor at 7 kHz, and with the slugs. A cold-pressed pellet is different:
pressing cracks the skins and makes metal-to-metal contacts. At 5 times the bulk resistivity (estimate), δ is 3.4 mm and a 16 mm
pellet still couples (D/δ about 5); at 20 times it is 6.8 mm (D/δ about 2.4) and couples weakly. Either way the
pellet sinks into, or floats in, a pool that is already liquid, and the induction stirring breaks it up. Loose powder
in a pool tends to stay as a skinned sponge on the surface instead, and powder that reaches the conical floor could
plug the 0.5–0.7 mm nozzle.

**The routes** (fraction back = share of the revert's metal that ends up in a later pour; the model's values are
estimates, bracketed by the literature where there is any):

| Route | How it's done | Equipment and time (times are estimates) | Fraction back | O risk | H risk | Lab can do it now? |
|---|---|---|---|---|---|---|
| **Skull and shot above 250 µm** (also a failed run's metal) | Saw the skull below its dross cap into pieces under 20 mm, wipe with IPA, dry; sieve out the >250 µm shot and charge it on the slugs | Band saw, 250 µm sieve, IPA, oven; about 10 min a run | Skull 0.92, shot 0.85 (estimates: solid metal with little surface) | Low. Shot carries about 54 ppm of film O (calculation, d₃₂ 300 µm, 4 nm film); the skull's sawn faces add about 30 ppm (estimate). The dross cap holds most of the melt's oxide and never goes back | Low once dry | **Yes** |
| **Oversize in cups bored from bar, chips charged again** | As on Oct 2: thin cup (0.060 in wall) with a press-fit plug and a #60 vent, oversize tapped in, cups plug-up on the slugs. The bored-out chips, machined dry, go in loose or pressed | Lathe; about 40 min per cup and plug (issue 250's estimate, never timed). A cup uses 65 g of bar and carries 15.9 g of powder (calculation) | Oversize 0.70, chips 0.75 (estimates) | Oversize film about 147 ppm, chips about 45 ppm (calculations, §3). The air inside the cup leaves through the vent during pump-down | Low if machined dry and the powder is dried (80 °C, at least 10 h, as in `atomizer-charge/`) | **Yes** (done Oct 2). But the cups run out when the bar does, so they carry little of the oversize |
| **Powder pressed into pellets** (uniaxial; CIP) | Oversize pressed dry, with no die lubricant, into 16 mm pellets of about 12 g, kept at about 85–90 % of full density: dense enough to sink into the pool, porous enough that the pores stay open and vent (estimates; a narrow window that needs far less than the 8 t sized below); dried before charging. Unlubricated Al powder tends to stick in a die, so a foil liner may be needed (estimate). CIP would press bigger slugs in a rubber bag | Hydraulic press (about 10–20 t) and a hardened 16 mm die; about 1.5 min a pellet. CIP needs a CIP unit | Oversize 0.80 (estimate; chip briquettes without flux recovered 83–94 % in induction, below; no data for spherical powder) | The particles keep their own film (about 147 ppm), but a pellet has far less open surface while it heats than loose powder | A lubricant (stearates, waxes) would add H and C, so press dry. Water or gas sealed in a dense compact can throw melt (issue 140) | **Not yet**: the lab's records show no press or die, and issue 140's vacuum press is still a proposal. BYU Geology's XRF lab presses powder into pucks ([byu-vcl issue 130](https://github.com/vertical-cloud-lab/byu-vcl/issues/130#issuecomment-4985679614)), so a press may be borrowable; the die must be under 20 mm across |
| **Powder sealed in thin Al foil or a thin can** | 40–50 g of oversize in degreased 1xxx foil, folded and pricked to vent, or in a crimped thin-wall tube of the same alloy's offcut; on top of the slugs | Foil, IPA, oven; about 3 min a packet | 0.60 (estimate; the packet's powder melts in only where the pool wets it) | Film about 147 ppm, plus the foil's own oxide (small: foil is about 1–2 % of a packet's mass, estimate) | Low if dried; a crimped can traps air and any moisture | **Yes** |
| **Loose powder into a melt that's already liquid** | Not possible here: no feed port, and the bell stays shut under argon from pump-down to pour | – | – | Loose powder floats as dross on Al (below) | – | **No** |
| **Chips pressed into pucks** | Dry chips from cups or bar ends pressed into 16 mm pucks | Same press; about 1.5 min a puck | 0.85 (estimate; briquettes without flux: 83–94 %, below) | About 45 ppm of film O (calculation, chip 150 µm thick, 5 nm film) | Cutting fluid would add H and C: machine dry | Needs the press; loose dry chips (0.75) can go in now |
| **Sintered or hot-pressed preforms** | Powder or chips hot-pressed or sintered into slugs before charging | Hot press or vacuum furnace; hours a batch | About 0.9 (estimate) | Heating powder before the melt adds oxide unless it is done under vacuum or argon, and Al skins don't sinter away | Low | **No**, and it would give little more than cold pellets |
| **Oversize blended with fresh bar** | Any route above at up to half a charge | – | – | Dilution holds the powder's O near the one-pass level (§3) | – | **Yes**: the model keeps loose revert to at most half of each charge, on bar or skull pieces |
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
  - Müller 2023 re-atomized CuAl9.5Fe (bronze) chips on a rePOWDER: 77 % of the charge became powder, and O fell from
    727 ppm in the chips (sieved below 125 µm) to 125 ppm in the powder
    ([doi:10.1088/1757-899X/1296/1/012036](https://doi.org/10.1088/1757-899X/1296/1/012036), measured). The rest
    was "mainly slag consisting of organic and ceramic contaminations"; that the chips' oxide left with it is our
    reading.
  - Medapati 2026 atomized AlSi10Mg milling chips, machined without coolant and charged without cleaning, on two
    vendors' induction ultrasonic atomizers (graphite crucibles; settings not given). One made 84.4 % of its powder
    below 100 µm, the other 51.2 %, put down to "oxidation or slag formation from contaminated feedstock". No O was
    measured. LPBF parts from the powder reached over 99.3 % density
    ([doi:10.2351/7.0001913](https://doi.org/10.2351/7.0001913), measured).
  - Gas atomization of scrap, for scale: the 20–63 µm cut of an EN AC-46000 (AlSi9Cu3, an Al-Si-Cu casting alloy with more Si than 319) powder held
    0.036 wt % O when made from scrap and 0.049 wt % from ingot, with about 5 ppm H in both (Gobber 2025,
    [doi:10.2497/jjspm.15c-t1-17](https://doi.org/10.2497/jjspm.15c-t1-17), measured).
- **Chip and briquette recovery without flux** (the numbers behind the chip and pellet rows above):
  - Puga 2009: AlSi12Cu1 swarf briquettes in a 1.5 kHz induction furnace recovered about 85 % (under 60 % in a
    resistance furnace, with about 30 % dross). Argon raised it from 60.8 % to 83.3 %, 850 °C was best, the most
    porous briquettes did best (the melt gets into them), and a molten heel above a third of the charge gave about
    90 %; with a heel of only 20 % (80 % swarf) the results show recovery falling to about 85 % and below, though the
    paper's conclusions say up to 80 % swarf did not lower it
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
- **Pressing.** Al premix powder reached about 92 % of full density at 200 MPa, pressed warm (110 °C) with 1.5 wt %
  wax lubricant (Meluch 2010 thesis, [etheses.bham.ac.uk/709](https://etheses.bham.ac.uk/709/), measured); cold, dry
  pressing as planned here would give less; no green-density curve was found for
  spherical atomized Al-Si powder, which interlocks less. A 16 mm die at 400 MPa needs about 8 t (calculation). To
  sink in liquid Al (about 2.3 g/cm³) a compact must be above about 85 % of full density (estimate); Puga held his
  briquettes under the melt with a tube. Here the pellets sit on the slugs and are swallowed as the pool forms.

**Ranking for this campaign.** The skull and shot go back on every run (no equipment, low O). For the oversize, foil
packets are what the lab can do now. Pressed pellets give more (0.80 against 0.60 in the model) if a press and a die
under 20 mm are found, on campus or bought. Cups add almost nothing for this bar (README §3). The fines below 15 µm never go back (§3).

## 3. Oxygen (and hydrogen) per pass

No lab powder or re-melt has had its oxygen measured (§1), so everything here is a model built from the lab's
chamber O₂ readings, particle sizes from SEM, and the literature. The test plan (§6) measures it.

### 3.1 Where the oxygen in the 15–63 µm powder comes from

| Source | How it scales | Value used (central; range) | Label |
|---|---|---|---|
| **Native oxide film on what is charged.** O = 6·t·ρ_ox·w_O / (d·ρ_metal) ≈ 4,040·t/d ppm (t in nm, d in µm) for a sphere of Sauter diameter d with an Al₂O₃ film t thick (3.95 g/cm³, 47 % O) | 1/d | At t = 4 nm (3–5): fines <15 µm (d₃₂ 12 µm) **1,347 ppm**; 15–63 µm (50 µm) 323; oversize 63–250 µm (110 µm) 147; shot >250 µm (300 µm) 54; dry chips 45 (a flat chip 150 µm thick with a 5 nm film on both faces, which counts like a 450 µm sphere); fresh bar 20 (estimate) | Calculation; d₃₂ by class from the lab's SEM counts. Film: 4 nm on virgin gas-atomized AlSi10Mg, which carried about 500 ppm O (Raza 2021, [doi:10.1016/j.matdes.2020.109358](https://doi.org/10.1016/j.matdes.2020.109358)); 5 nm on atomized Al5Mn2.5Cr (Olefjord 1988, [doi:10.1002/sia.740120707](https://doi.org/10.1002/sia.740120707)), and independent of size from 5 to 50 µm (Nylund 1993, Chalmers thesis) (measured) |
| **Share of the charged oxide that reaches the powder (φ).** The rest stays in the dross and skull | – | 0.5 (0.25–1.0) | Estimate. Bronze chips went from 727 to 125 ppm O, which reads as φ of at most about 0.17 if the oxide left with the slag (Müller 2023), but Al₂O₃ films don't float out of liquid Al the same way (3.2) |
| **Pickup in flight**, until the droplet is solid | Flat in d; ∝ chamber O₂ | At the pour, limited by the O₂ in the chamber (57 L plus about 30 L of argon fed during the pour, over about 270 g atomized): 9 / 21 / 43 / 103 / 151 ppm at 20 / 50 / 100 / 240 / 352 ppm O₂. If a leak keeps refilling the O₂, gas-phase mass transfer bounds it at 1.8 ppm per ppm O₂ (36–634 ppm) | Calculation: the O₂ inventory of the chamber at the lab's readings (measured), as in `recycle.py`'s `inflight_ppm()`. The 1.8 ppm-per-ppm bound is from the `feedstock-mechanisms/` C simulation (1.7–1.9 for the Al lots) |
| **The melt's own surface** in the crucible | – | At most 0.6–4 ppm per 30 min at 18 ppm O₂, 12–78 ppm at 350 ppm, if gas transport limits it; most stays in the surface skin, which the bottom pour leaves in the skull. Not in the model | Estimate (gas-phase mass transfer, 0.5 kg melt) |
| **Moisture** on the revert | ∝ surface | Each ppm of water that reacts adds 0.89 ppm O and 0.11 ppm H (2Al + 3H₂O → Al₂O₃ + 3H₂): about 9 ppm O if dried (80 °C, at least 10 h, as in `atomizer-charge/`), about 89 ppm as stored, taking 10 and 100 ppm of water that reacts | Estimate |
| **Hydrogen** | – | Liquid Al dissolves only 0.8 ppm H at 700 °C, 1.1 at 750 °C and 1.4 at 800 °C (Talbot 1988, [doi:10.1179/mst.1988.4.1.1](https://doi.org/10.1179/mst.1988.4.1.1)), so the H from water mostly leaves as gas. Powder still carries H on its surface: about 5 ppm in fresh AlSi9Cu3, 80 ppm in virgin AlSi10Mg and 130 ppm after reuse (below) | Literature |

The lab's chamber log shows why the pour matters most: of four runs read during the pour, two rose 7–10 times from
the pre-pour reading (6063: 19 → 140 ppm; NAB: 24 → 240 ppm), and Nov 13 read 1,000 ppm 15 min before the pour and
352 ppm during it (measured; `feedstock-mechanisms/` C). At 240 ppm the in-flight term alone is 103–432 ppm, and
its upper bound is more than the 15–63 µm powder's own film (323 ppm).

### 3.2 Does the oxide survive the re-melt? (bifilms)

**Mostly yes, as suspended films** (literature, then estimates for this crucible).
- Pouring and stirring fold the surface oxide into bifilms that can be "only nanometres thick" (Campbell 2006,
  [doi:10.1179/174328406x74248](https://doi.org/10.1179/174328406x74248)). With gas trapped between the two halves
  they are close to neutral buoyancy and "remain in suspension for hours or days" (Campbell 2021,
  [doi:10.3390/ma14051297](https://doi.org/10.3390/ma14051297)).
- They don't heal within a melt cycle: in commercial-purity Al at 750 °C the two halves start to bond after about 5 h
  (Najafzadeh Bakhtiarani 2011, [doi:10.1007/s11663-011-9480-y](https://doi.org/10.1007/s11663-011-9480-y), measured).
- Ti-aided sedimentation (Ti dissolved at 800 °C, re-precipitated at 690 °C) sank bifilms in a 3 kg
  Al-7Si-0.5Cu-0.4Mg melt (Gyarmati 2022, [doi:10.3390/ma15217679](https://doi.org/10.3390/ma15217679), measured).
  A 10 min hold made the casting scatter
  worse and only a 20 min hold made it better (Raiszadeh 2011,
  [doi:10.1007/s11663-010-9439-4](https://doi.org/10.1007/s11663-010-9439-4), measured).
- **Chips carry bifilms in, and dilution helps.** In a 4 kg induction melt the bifilm index was 5.8 mm with all
  ingot, 95 mm with half chips and 221.5 mm with all chips (Yuksel 2016,
  [doi:10.1515/afe-2016-0069](https://doi.org/10.1515/afe-2016-0069), measured).
- **In this crucible (estimate).** The 5 nm shell of a 45 µm particle holds as much oxide as a solid sphere of about
  4 µm. By Stokes' law a 10 µm sphere of Al₂O₃ takes about 14 min to fall 60 mm through liquid Al, and a 3 µm one
  about 2.6 h. So in a 10–30 min melt the shells don't settle out: they stay suspended, join the surface skin, or stick
  to the crucible wall. The bottom pour leaves the surface skin in the crucible (it ends up in the skull) but carries
  the suspended films into the stream.
- **How much reaches the powder (φ) has not been measured anywhere.** Two LPBF proxies put the share of the feed's
  oxide that ends up in the product at about 0.14 (Fiegl 2021,
  [doi:10.1016/j.matdes.2021.110176](https://doi.org/10.1016/j.matdes.2021.110176): powder O 0.05 → 0.12 wt %, part O
  only 0.060 → 0.070 wt %) and about 0.5 (Tang 2017 thesis, [doi:10.1184/R1/6720185](https://doi.org/10.1184/R1/6720185))
  (estimates from measurements). One vacuum re-melt of AlSi9Cu3 scrap into gas-atomized 20–63 µm powder gave
  360 ppm O, against 490 ppm from ingot (Gobber 2025, measured). In bronze, Müller 2023's chips at 727 ppm O became
  ultrasonic powder at 125 ppm, the rest of the charge being "mainly slag" (their Table 2 as extracted in the lab's Edison
  trajectory `feedstock-mechanisms/edison/precedent_size_resolved_phase_selection_trajectory.json`; not checked
  against the PDF). Al₂O₃ films in liquid Al don't float off like that. The model therefore takes φ = 0.5 as central
  and runs 0.25 and 1.0 as the bounds.

### 3.3 Published oxygen limits for LPBF aluminum powder, and what more oxygen does

- **The specification: SAE AMS7018** (AlSi10Mg powder for additive manufacturing,
  [doi:10.4271/AMS7018](https://doi.org/10.4271/AMS7018)) allows at most **0.10 wt % O (1,000 ppm) for class A,
  20–63 µm**, and 0.15 % (1,500 ppm) for class B, 15–53 µm (specification, from its [published scope](https://online.standard.no/nb/sae-ams7018-2)). AMS7020 (F357,
  [doi:10.4271/AMS7020](https://doi.org/10.4271/AMS7020)), AMS7033 (A20X,
  [doi:10.4271/AMS7033](https://doi.org/10.4271/AMS7033)) and AMS7074
  ([doi:10.4271/AMS7074](https://doi.org/10.4271/AMS7074)) follow the same pattern. The closest spec to 319, AMS7063
  (HPA1, Al-12Si-4Cu-0.4Mg), is listed as work in progress with no public O value
  ([America Makes / NIAR report AFRL-2025-1254](https://www.wichita.edu/industry_and_defense/NIAR/Documents/Operational_Qualification_Guidance_Document_AFRL-2025-1254.pdf)).
  ASTM F3318's public abstract lists no O limit ([doi:10.1520/F3318-18](https://doi.org/10.1520/F3318-18)), and
  ISO/ASTM 52907 lists test methods rather than limits. NASA's
  [MSFC-SPEC-3717](https://www.nasa.gov/wp-content/uploads/2015/04/msfcspec3717baseline.pdf) recommends, as a starting
  point, reuse limits of 500 machine hours, 30 days or 10 builds for readily oxidizing powders such as aluminum. No
  standard sets a moisture or H limit.
- **Re-atomized powder is held to the virgin limit.** SAE AMS7031 (reuse of used powder) says reprocessed powder "is
  intended to be conforming in physical and chemical attributes as defined by the originating virgin powder
  specification" (specification, from its published scope,
  [online.standard.no](https://online.standard.no/nb/sae-ams7031-2)). Its scope covers solid-state processing only, so
  re-melted and re-atomized powder probably counts as new powder (our reading; the full text was not checked). Either
  way it has to meet the same 1,000 ppm, so the cap applies to every pass.
- **Supplier datasheets** (specification): Carpenter AlSi10Mg 0.10 % O nominal
  ([archived datasheet](http://web.archive.org/web/20240710203422/http://www.carpenteradditive.com/hubfs/Resources/Data%20Sheets/PowderRange_AlSi10Mg_DataSheet.pdf));
  Höganäs AlSi10Mg 0.02 % typical ([datasheet](https://www.hoganas.com/globalassets/downloads/libary/additive-manufacturing_foram-alsi10mg-20-63-ga_3313hog.pdf));
  Nikon SLM Scalmalloy 0.05 % maximum ([datasheet](https://nikon-slm-solutions.com/wp-content/uploads/2024/07/mds5143.pdf));
  Valimet Scalmalloy under 0.10 % O and under 0.05 % H
  ([valimet.com](https://valimet.com/am-series-data/)). The one moisture number found is Equispheres' Scalmalloy, under
  60 ppm ([datasheet](https://equispheres.com/wp-content/uploads/equispheres-material-data-sheet-almgsczr-scalmalloy.pdf)).
- **Measured fresh powder.** Virgin gas-atomized AlSi10Mg: about 500 ppm (Raza 2021). Two commercial AlSi10Mg lots:
  270 and 950 ppm ([Bauer 2016](https://utw10945.utweb.utexas.edu/sites/default/files/2016/029-Bauer.pdf)). Gas-atomized
  EN AC-46000 (AlSi9Cu3, an Al-Si-Cu casting alloy near 319), 20–63 µm: 360 ppm O from scrap and 490 ppm from ingot, with about 5 ppm H
  (Gobber 2025). Al alloy gas-atomized at Ames Laboratory with Alcoa: 800 ppm in the powder under 45 µm (measured,
  [doi:10.2172/1415042](https://doi.org/10.2172/1415042)), but that run added Ar+O₂ to the chamber on purpose to
  passivate the powder, so it isn't a clean-argon case. The model's one-pass 355 ppm sits in the range of the others.
- **What more O does in LPBF parts** (measured):
  - Reused AlSi10Mg going from 0.05 to 0.12 wt % O (and H from 80 to 130 ppm) came with porosity rising from under 1 %
    to about 3 %, UTS from 335 to 285 MPa and yield strength from 222 to 191 MPa (Fiegl 2021). H and satellites changed
    too, so this isn't oxygen alone.
  - After 30 months of reuse, AlSi10Mg went from 500 to 1,250 ppm O and its oxide from 4 to 38 nm, which the authors
    flag as a risk of oxide build-up and defects in the melt; they built no parts (Raza 2021).
  - Oxide-driven pores controlled fatigue life (Tang 2017).
  - The LPBF chamber's own O₂ matters less: 100 against 1,000 ppm O₂ changed AlSi10Mg's UTS by 1 % (Baroutaji 2023,
    [doi:10.3390/ma16010430](https://doi.org/10.3390/ma16010430)).
- **The model's cap** is therefore 1,000 ppm on the 15–63 µm powder of any run (AMS7018 class A). The sensitivity
  table also runs a 500 ppm cap, the level of virgin powder, which is what a user would compare against.

### 3.4 Oxygen after N passes, and the pass limit for each stream

The model (`o_after_passes()` in `scripts/recycle.py`) charges one stream again and again, either as the whole charge
or as half of it with fresh bar, and reports the O of the 15–63 µm powder each melt makes. Melt 1 is fresh bar.
Three cases bracket the unknowns in the table: **central** (4 nm film, φ 0.5, 50 ppm O₂ at the pour, revert dried),
**all oxide carried** (φ 1.0), and **pessimistic** (5 nm film, φ 1.0, 240 ppm O₂ with a leak feeding it, revert as
stored). Figure 8 adds an **optimistic** case (3 nm film, φ 0.25, 20 ppm O₂).
Re-melts counted are those after the first melt while the in-range powder stays under the limit (simulated):

<!-- BEGIN o_passes -->
| Stream re-charged | Share of each charge | Central: melts 1 / 2 / 3 / 6 (ppm) | Re-melts under 500 / 1,000 | All oxide carried: melts 1 / 2 / 3 / 6 | Re-melts under 500 / 1,000 | Pessimistic: melts 1 / 2 | Re-melts under 1,000 |
|---|---|---|---|---|---|---|---|
| 63–250 µm oversize | 100 % | 355 / 438 / 480 / 517 | 2 / >5 | 365 / 542 / 719 / 1251 | 0 / 3 | 856 / 1561 | 0 |
| 63–250 µm oversize | 50 % | 355 / 397 / 407 / 410 | >5 / >5 | 365 / 453 / 498 / 537 | 2 / >5 | 856 / 1208 | 0 |
| >250 µm shot | 100 % | 355 / 392 / 410 / 427 | >5 / >5 | 365 / 449 / 533 / 786 | 1 / >5 | 856 / 1444 | 0 |
| >250 µm shot | 50 % | 355 / 373 / 378 / 379 | >5 / >5 | 365 / 407 / 428 / 446 | >5 / >5 | 856 / 1150 | 0 |
| Skull, dross cap cut off | 100 % | 355 / 365 / 370 / 374 | >5 / >5 | 365 / 395 / 425 / 515 | 4 / >5 | 856 / 886 | 4 |
| Skull, dross cap cut off | 50 % | 355 / 360 / 361 / 361 | >5 / >5 | 365 / 380 / 387 / 394 | >5 / >5 | 856 / 871 | >5 |
| Dry chips | 100 % | 355 / 382 / 382 / 382 | >5 / >5 | 365 / 419 / 419 / 419 | >5 / >5 | 856 / 990 | >5 |
| Dry chips | 50 % | 355 / 368 / 368 / 368 | >5 / >5 | 365 / 392 / 392 / 392 | >5 / >5 | 856 / 923 | >5 |
| <15 µm fines | 100 % | 355 / 1039 / 1380 / 1680 | 0 / 0 | 365 / 1742 / 3120 / 7253 | 0 / 0 | 856 / 3061 | 0 |
| <15 µm fines | 50 % | 355 / 697 / 782 / 810 | 0 / >5 | 365 / 1054 / 1398 / 1699 | 0 / 0 | 856 / 1959 | 0 |
<!-- END o_passes -->

![Figure 8](figures/fig8_oxygen_per_pass.png)

**Pass limits** (simulated; 500 ppm is virgin AlSi10Mg, 1,000 ppm the AMS7018 class A limit, §3.3):
- **Skull (dross cap cut off) and dry chips:** no limit within six melts in the central case. If all their oxide is
  carried, the skull still allows four re-melts under 500 ppm as the whole charge, and chips more than five. They carry
  little surface.
- **Shot above 250 µm:** more than five re-melts under 500 ppm in the central case; one as the whole charge if all its
  oxide is carried, more than five at half a charge.
- **Oversize 63–250 µm: keep it to half a charge.** In the central case it allows two re-melts under 500 ppm as the
  whole charge (it levels off near 520 ppm) and more than five at half a charge (near 410 ppm). If all its oxide is
  carried, the first re-melt as the whole charge is already 542 ppm, with three under 1,000 ppm; at half a charge,
  two stay under 500. With 240 ppm O₂ at the pour and a leak holding it there, the first melt makes about 765 ppm
  from that alone; the oversize as the whole charge then passes 1,000 ppm on its first re-melt (1,054 ppm), and at
  half a charge it levels off near 960 ppm (`o2_240_leak_only_oversize` in `data/recycle_summary.json`). In the
  pessimistic case (5 nm film, all oxide carried, undried revert as well) the first melt, fresh bar alone, makes 856 ppm and no re-melt
  of the oversize stays under 1,000 ppm.
- **Fines below 15 µm: never.** One re-melt as the whole charge puts the in-range powder at 1,039 ppm in the central
  case, and even at half a charge it is 697 ppm.

**Per route, over a whole campaign** (central case; 15–63 µm powder O, average / worst full charge of 250–300 g, ppm, and the mean
number of melts each gram has been through; simulated):

<!-- BEGIN loop_o_routes -->
| Estimate | One pass | Skull and shot re-charged | + oversize in cups | + oversize in foil packets | + oversize pressed into pellets | Pellets, plus all-revert charges (untested) |
|---|---|---|---|---|---|---|
| Low | 367, 1 melt | 372 / 372, 1.5 melts | 398 / 404, 1.8 melts | 422 / 423, 2.9 melts | 437 / 439, 4.1 melts | 439 / 439, 4.1 melts |
| Mid | 355, 1 melt | 357 / 357, 1.1 melts | 377 / 378, 1.2 melts | 395 / 397, 1.6 melts | 400 / 402, 1.8 melts | 441 / 515, 3.2 melts |
| Tuned setup | 356, 1 melt | 357 / 356, 1.1 melts | 376 / 377, 1.2 melts | 400 / 401, 1.7 melts | 405 / 407, 1.9 melts | 424 / 506, 2.4 melts |
| High | 359, 1 melt | 362 / 362, 1.2 melts | 384 / 385, 1.4 melts | 394 / 400, 1.8 melts | 403 / 408, 2.1 melts | 404 / 408, 2.1 melts |
<!-- END loop_o_routes -->

**What never goes back:** the fines below 15 µm, the skull's dross cap, anything wetted by coolant or stored undried
for weeks, and revert from a run whose chamber read above 100 ppm O₂ during the pour, unless inert gas fusion clears
it.

### 3.5 Countermeasures

| Countermeasure | What it does | Here |
|---|---|---|
| **Chamber O₂ under 50 ppm during the pour**, pump-and-backfill purges, O₂ logged at 1 Hz | In-flight pickup goes with O₂: about 21 ppm at 50 ppm, 103–432 ppm at 240 ppm (simulation). The trainer's limit is 100 ppm, with 40–50 best | **Yes, and it matters most**: it separates the central case from the pessimistic one |
| **Argon over the melt** | Raised chip recovery from 60.8 % to 83.3 % (Puga 2009, measured) | Built in: the furnace melts under argon |
| **Dry the revert**, under vacuum if possible | An argon oven at 80–200 °C for 1 h barely lowered the powder's moisture and vacuum drying lowered it more, but LPBF parts from vacuum-dried powder came out less dense than from undried powder, which the authors put down to oxide growth in both (Lubkowitz 2024, [doi:10.1016/j.procir.2024.08.086](https://doi.org/10.1016/j.procir.2024.08.086), measured). Humid storage adds water that vacuum drying takes back off (Riener 2021, [doi:10.1016/j.addma.2021.101896](https://doi.org/10.1016/j.addma.2021.101896)). Too hot, and the water turns to oxide first: in vacuum degassing, fresh Al₂O₃ formed from 117 °C (390 K) on a well-hydrated Al alloy powder and above 177 °C (450 K) on a drier one (Yamasaki 2004, [doi:10.2320/matertrans.45.1335](https://doi.org/10.2320/matertrans.45.1335), measured) | The `atomizer-charge/` plan dries at 80 °C for at least 10 h. The lab's storage note ([issue 155](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/155#issuecomment-6353388944)) gives 80–120 °C for 2–8 h under dynamic vacuum; keep it under about 110 °C (estimate, from Yamasaki). Store revert in single-run portions, sealed under argon in foil bags with desiccant outside the bag (same note) |
| **Dilute with fresh bar** | Half chips gave a bifilm index of 95 mm against 221.5 mm for all chips (Yuksel 2016); halves the carried oxide in the model | **Yes**: loose revert at most half of each charge, on bar or skull pieces |
| **Cut the skull below its dross cap**; never charge dross | The cap holds the melt's surface oxide (estimate) | **Yes** |
| **Bottom pour** (in place of a skim) | Leaves the floating skin in the crucible, which is what skimming would do; the melt can't be skimmed under the sealed bell | Built in |
| **Short hold** | A 10 min hold made the casting scatter worse and a 20 min hold better (Raiszadeh 2011); thin films need hours to settle (§3.2) | Keep the trainer's 2 min hold; a hold long enough to help doesn't fit a run |
| **Ultrasonic degassing in the crucible** | Degassed 0.2 kg in about 1 min in a graphite crucible at 700 °C (Meek 2006, [doi:10.2172/886703](https://doi.org/10.2172/886703), measured) | **No**: the sonotrode sits under the stream, not in the melt |
| **Argon lance or rotary degasser** | Kilogram-scale tools; a lance made dross of 0.46 % of a 5 kg melt in 10 min (Meek 2006) | No: the 225 cm³ crucible is sealed under the bell |
| **Ti-aided sedimentation** | Dissolving Ti at 800 °C and re-precipitating it at 690 °C sank bifilms (Gyarmati 2022) | Only if the group accepts added Ti |
| **Ceramic foam filter** | Up to 85 % of inclusions removed at 30 ppi (Damoah 2010, [doi:10.1007/s11663-010-9367-3](https://doi.org/10.1007/s11663-010-9367-3)), but it needs a priming head of 20–80 cm | No: a 0.5–0.7 mm nozzle and 300 g of melt |
| **Salt flux** (NaCl–KCl with fluoride) | Lets fine chips join the melt (Palimąka 2020) | **Not acceptable here.** It adds Na (1.4 → 31 ppm in pure Al as flux went from 0.3 to 10 %; Huang 2021, [doi:10.3390/met11101591](https://doi.org/10.3390/met11101591), measured), and 30 ppm Na is already a modifier level: the Aluminum Association's modifier range for Na starts at 0.003 % ([Pink Sheets 2025](https://www.aluminum.org/sites/default/files/2025-10/Pink%20Sheets%202025.pdf), specification). Fluorides attack the crucible (Milani 2023, [doi:10.3390/met13050832](https://doi.org/10.3390/met13050832)), and residues would end up in LPBF powder |
| **Vacuum over the melt** | Removes Zn: 1.64 → 0.80 wt % in 60 min at 10 mbar (Bao 2026, [doi:10.1007/s11837-026-08782-9](https://doi.org/10.1007/s11837-026-08782-9), measured) | Avoid: 319 can carry up to 1 % Zn. Pump down cold, then melt under argon |

**Hydrogen** follows the same handling. Liquid Al at 700–800 °C dissolves only 0.8–1.4 ppm H (Talbot 1988), so H
from wet revert mostly bubbles out of the melt, at some cost in oxide. The H that powder carries (about 5 ppm in
Gobber's fresh AlSi9Cu3; 80 ppm in Fiegl's virgin AlSi10Mg and 130 ppm after reuse, Fiegl 2021) sits in its surface hydroxide and adsorbed water, so
for the powder it is a drying and storage question more than a pass-count one. Measure it by inert gas fusion (ASTM
E2792) with the O (§6).

## 4. The recycle loop: 15–63 µm from 5 kg of bar, one pass against the loop

**How the model works** (`scripts/recycle.py`; every input is an estimate unless marked):
1. **Each run splits its charge** into 15–63 µm powder (y), 63–250 µm oversize (o), shot above 250 µm (s), fines
   below 15 µm (f), skull (k: metal left in the crucible or poured unatomized) and loss (L: spatter, crucible residue,
   powder that can't be swept up). The splits per estimate:

<!-- BEGIN splits -->
| Estimate | y: 15–63 µm | o: 63–250 µm | s: >250 µm shot | f: <15 µm | k: skull | L: lost | Basis |
|---|---|---|---|---|---|---|---|
| Low | 5.0 % | 52.0 % | 3.0 % | 0.0 % | 35.0 % | 5.0 % | Al runs as run so far, with the restart fixes: about 60 % of the charge atomized (estimate), 8 % of that powder in range (SEM of the 4047 and 6063 lots, measurement), 5 % of it above 250 µm (4047 SEM, measurement); the rest stays in the crucible or pours unatomized |
| Mid | 10.1 % | 76.1 % | 7.7 % | 0.3 % | 2.8 % | 3.0 % | NAB Oct 27 by sieve (91.2 % of the charge below 250 µm: sieve weights of Oct 27 and 28, split between the runs by the lab's estimate), sizes scaled by Lang's ratio to Al (calculation); shot, skull and loss split of the other 8.8 % estimated |
| Tuned setup | 20.0 % | 67.5 % | 2.0 % | 0.5 % | 5.0 % | 5.0 % | Recommended fine-Al setup (1.5:1 reducing booster, Mo plate, slow pour): 90 % atomized (estimate from the trainer's best run and NAB Oct 27); the Oct 22 4047 lot's size spread with its count median at Lang's 59 µm puts 23.5 % of the powder in range (calculation); 0.90 x 23.5 % = 21.2 %, rounded to 20 % |
| High | 30.0 % | 42.0 % | 3.0 % | 2.0 % | 18.0 % | 5.0 % | Published rePOWDER results: 77 % of the charge to powder (Müller 2023), 40 % of it below 63 µm (Dyal Ukabhai 2025) (literature); the 23 % not atomized split into skull and loss (estimate) |
<!-- END splits -->

2. **Revert goes in first, on solid metal.** Each 300 g charge takes the skull pieces (up to half the charge), then
   the loose revert by the route: shot first, then chips, then oversize, since shot and chips carry less oxide and
   recover better. Loose revert is at most half the charge and never more than the solid metal under it (bar slugs,
   skull pieces, cup walls), so it drops into a pool (§2). The rest is fresh bar. Cups have their own room: cup walls
   plus powder up to 37 % of the charge (about 2.5 cups and 40 g of oversize), with shot and chips loose beside them.
   The campaign ends when the bar is used up and the skull left can't carry another charge. A last short charge runs
   if at least 90 g is left. **The untested variant** also lets revert fill a charge on its own once the bar left
   can't make the solid half; the test plan's R3 is such a charge (§6).
3. **Recovery.** Only the route's fraction back (§2) of each revert stream reaches the pour. The rest joins the loss.
4. **Oxygen cap.** The model computes each run's 15–63 µm oxygen (§3, central case). If a charge would put it over
   1,000 ppm, the revert share is halved, and halved again, until it fits. Revert that can't fit is left over.
5. **Outputs.** Cumulative 15–63 µm from 5 kg of bar (2 % lost to saw cuts), runs, the mass-weighted O of the
   in-range powder and of its worst full charge (250–300 g, the SOP's range; a short last charge picks up more O per
   gram from the same chamber), the mean number of melts per gram, and, by bisection, the bar needed for 3 kg. Hands-on time is 1.75 h a run (about 1 h for the run, README §2, and 0.75 h to sieve and weigh every
   stream), plus 10 min a run to cut the skull and the route's preparation time (§2).

**From 5 kg of bar** (estimates):

<!-- BEGIN loop_5kg -->
| Estimate | 15–63 µm per pass | One pass | Skull and shot re-charged | + oversize in cups | + oversize in foil packets | + oversize pressed into pellets | Pellets, plus all-revert charges (untested) |
|---|---|---|---|---|---|---|---|
| Low | 5 % | 0.24 kg, 17 runs | 0.37 kg, 26 runs | 0.38 kg, 30 runs | 0.71 kg, 59 runs | **1.01 kg**, 77 runs | 1.02 kg, 79 runs |
| Mid | 10 % | 0.49 kg, 17 runs | 0.54 kg, 18 runs | 0.54 kg, 21 runs | 0.82 kg, 33 runs | **0.91 kg**, 34 runs | 1.63 kg, 64 runs |
| Tuned setup | 20 % | 0.98 kg, 17 runs | 1.04 kg, 18 runs | 1.04 kg, 20 runs | 1.67 kg, 35 runs | **1.88 kg**, 35 runs | 2.43 kg, 47 runs |
| High | 30 % | 1.47 kg, 17 runs | 1.81 kg, 21 runs | 1.83 kg, 24 runs | 2.58 kg, 34 runs | **3.05 kg**, 38 runs | 3.06 kg, 38 runs |
<!-- END loop_5kg -->

**Bar, runs and hands-on hours for 3 kg in range** (estimates):

<!-- BEGIN loop_3kg -->
| Estimate | One pass | Skull and shot re-charged | + oversize in foil packets | + oversize pressed into pellets | Pellets, plus all-revert charges (untested) | O in the 3 kg: one pass / foil / pellets / all-revert (ppm) |
|---|---|---|---|---|---|---|
| Low | 61 kg, 200 runs, 350 h | 40.0 kg, 207 runs, 397 h | 20.9 kg, 249 runs, 508 h | **14.6 kg, 228 runs, 502 h** | 14.6 kg, 229 runs, 504 h | 367 / 423 / 438 / 438 |
| Mid | 30 kg, 100 runs, 175 h | 27.5 kg, 101 runs, 193 h | 17.9 kg, 122 runs, 249 h | **16.1 kg, 110 runs, 240 h** | 9.1 kg, 117 runs, 271 h | 355 / 396 / 401 / 441 |
| Tuned setup | 15 kg, 50 runs, 88 h | 14.3 kg, 51 runs, 98 h | 8.9 kg, 63 runs, 129 h | **7.9 kg, 56 runs, 124 h** | 6.1 kg, 58 runs, 132 h | 356 / 400 / 406 / 425 |
| High | 10 kg, 34 runs, 60 h | 8.3 kg, 34 runs, 65 h | 5.8 kg, 40 runs, 81 h | **4.9 kg, 37 runs, 79 h** | 4.9 kg, 38 runs, 81 h | 359 / 394 / 403 / 404 |
<!-- END loop_3kg -->

**Oxygen in the 15–63 µm powder, ppm** (simulated, central case):

<!-- BEGIN loop_oxygen -->
| Estimate | One pass | Pellet loop: average / worst full charge | Mean melts per gram | With all-revert charges: average / worst full charge | Mean melts per gram |
|---|---|---|---|---|---|
| Low | 367 | 437 / 439 | 4.1 | 439 / 439 | 4.1 |
| Mid | 355 | 400 / 402 | 1.8 | 441 / 515 | 3.2 |
| Tuned setup | 356 | 405 / 407 | 1.9 | 424 / 506 | 2.4 |
| High | 359 | 403 / 408 | 2.1 | 404 / 408 | 2.1 |
<!-- END loop_oxygen -->

![Figure 7](figures/fig7_recycle_loop.png)

**What it shows.**
- **With half of every charge solid, the loop gives about 1.9 times the output per kg of bar at mid and tuned**
  (0.49 → 0.91 kg and 0.98 → 1.88 kg from 5 kg with pellets). Each gram of bar can carry about a gram of loose
  revert, so the bar sets the limit: at mid the campaign ends after 34 runs with about 2.7 kg of oversize unused
  (1.5 kg at tuned). That oversize could go into a later campaign of the same alloy.
- **If charges of revert alone work, the loop gives about 3 times at mid and 2.5 times at tuned** (1.63 and 2.43 kg),
  close to the closed-form limit with no oxygen cap and unlimited runs, y / (1 − Σ recycled share × fraction back):
  33 % of the bar at mid and 49 % at tuned. At mid, 29 of those 64 runs have no bar in them and make 0.68 kg. None
  has been tried, so R3 in the test plan (§6) is one.
- **Low and high barely depend on that.** At low, the skull is 35 % of each run and counts as solid metal; at high,
  the off-size is small enough that the bar can carry all of it.
- **The cost is runs and hours.** For 3 kg in range at mid, the pellet loop needs 16.1 kg of bar instead of 30 kg, in
  110 runs and about 240 hands-on hours instead of 100 runs and 175 hours. At the tuned setup it is 7.9 kg of bar,
  56 runs and about 125 hours.
- **Re-charging only the skull and shot adds little** (0.49 → 0.54 kg at mid), because most of the off-size is
  powder. With the bar as the limit, the oversize's fraction back matters less than it did: 0.6 or 0.9 instead of 0.8
  moves the mid result from 0.91 kg to 0.82 or 0.96 kg (below).
- **In the central case, oxygen doesn't limit the loop.** The pellet loop's 15–63 µm powder averages 400 ppm at mid
  (355 ppm in one pass), and its worst full charge 402 ppm: under the 500 ppm of virgin powder and well under the
  1,000 ppm of AMS7018 class A. A short last charge reaches about 440 ppm. With revert-only charges it is 441 ppm on
  average and 515 ppm in the worst full charge. If all the charged oxide is carried (φ = 1), the average is 495 ppm and
  the worst full charge 506 ppm. If the chamber O₂ during the pour stays near the 240 ppm read in the NAB pour with a
  leak feeding it, the powder averages about 920 ppm, and with a 5 nm film and undried revert as well it reaches the
  1,000 ppm cap and the mid result falls to 0.56 kg.

**Sensitivity** (pellet route; `data/recycle_sensitivity.csv`):

<!-- BEGIN sensitivity -->
| Estimate | Change from the central case | 15–63 µm from 5 kg | Runs | O, average / worst full charge (ppm) | Bar for 3 kg | Runs for 3 kg |
|---|---|---|---|---|---|---|
| Mid | central | 0.91 kg | 34 | 400 / 402 | 16.1 kg | 110 |
| Mid | eta_oversize=0.6 | 0.82 kg | 33 | 395 / 397 | 17.9 kg | 122 |
| Mid | eta_oversize=0.9 | 0.96 kg | 34 | 402 / 404 | 15.4 kg | 105 |
| Mid | phi=0.25 | 0.91 kg | 34 | 370 / 370 | 16.1 kg | 110 |
| Mid | phi=1.0 | 0.91 kg | 34 | 495 / 506 | 16.1 kg | 110 |
| Mid | O2=20 ppm | 0.91 kg | 34 | 382 / 384 | 16.1 kg | 110 |
| Mid | O2=240 ppm, leak-fed (bound) | 0.91 kg | 34 | 923 / 931 | 16.1 kg | 110 |
| Mid | O cap 500 ppm | 0.91 kg | 34 | 400 / 402 | 16.1 kg | 110 |
| Mid | pessimistic O (revert as stored), cap 1000 | 0.56 kg | 19 | 934 / 1000 | 26.3 kg | 102 |
| Mid | all-revert charges once the bar is gone (untested) | 1.63 kg | 64 | 441 / 515 | 9.1 kg | 117 |
| Tuned setup | central | 1.88 kg | 35 | 405 / 407 | 7.9 kg | 56 |
| Tuned setup | eta_oversize=0.6 | 1.67 kg | 35 | 400 / 401 | 8.9 kg | 63 |
| Tuned setup | eta_oversize=0.9 | 1.98 kg | 35 | 407 / 413 | 7.5 kg | 53 |
| Tuned setup | phi=0.25 | 1.88 kg | 35 | 372 / 373 | 7.9 kg | 56 |
| Tuned setup | phi=1.0 | 1.88 kg | 35 | 513 / 525 | 7.9 kg | 56 |
| Tuned setup | O2=20 ppm | 1.88 kg | 35 | 386 / 388 | 7.9 kg | 56 |
| Tuned setup | O2=240 ppm, leak-fed (bound) | 1.88 kg | 35 | 928 / 936 | 7.9 kg | 56 |
| Tuned setup | O cap 500 ppm | 1.88 kg | 35 | 405 / 407 | 7.9 kg | 56 |
| Tuned setup | pessimistic O (revert as stored), cap 1000 | 1.15 kg | 20 | 937 / 941 | 13.0 kg | 52 |
| Tuned setup | all-revert charges once the bar is gone (untested) | 2.43 kg | 47 | 424 / 506 | 6.1 kg | 58 |
<!-- END sensitivity -->


## 5. Setup audit: which runs show what the machine can do

Sterling expects better yields once the booster setup and material are right. The stack is the same on every run: from
the top, an air-cooled piezo transducer, the booster, a titanium connector rod (M10/M8), a tungsten-alloy sonotrode
and the plate ([training notes, group B](https://github.com/vertical-cloud-lab/byu-vcl/blob/5212d8eab629a5325d17eaf17d370c70270bd2ce/atomizer-training/notes/groupB.md), video 5 at 10:28). The generator is fixed at 40 kHz.
So the booster, the plate and the amplitude are what changed. This is what each run used, from the run log
([PR 286](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/286)'s `atomizer-runs/runs.csv`), issues
[159](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/159) and
[219](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219), and the training notes. The booster ratio is
the stack's gain: 1:1.5 amplifies the amplitude at the plate, and 1.5:1 (the same booster turned round) reduces it.
The on-screen amplitude is the share of the generator's current sent to the transducer, "not a physical value"
([group C](https://github.com/vertical-cloud-lab/byu-vcl/blob/5212d8eab629a5325d17eaf17d370c70270bd2ce/atomizer-training/notes/groupC.md), video at 23:36). The column "At the plate" multiplies it by the booster's gain, relative
to 1:1 at 100 % (calculation; it takes the transducer's motion as proportional to its current, an estimate).

| Run | Alloy, charge | Plate | Booster | Amplitude (on screen) | At the plate | Outcome | Limited by |
|---|---|---|---|---|---|---|---|
| Sep 29–30 (training) | 4047 bar; AlSi10Mg in a cup | CF, then Mo | 1:1.5, 1:1, then 1.5:1 | About 90 % on the 1:1 run; not recorded otherwise | About 90 % on the 1:1 run | Reduced-booster run "not complete": the stream was too fast and dripped off the plate | Training |
| Oct 2 (`u23y78`) | 4047 powder in a 6063 cup, not weighed | Mo | 1.5:1 | 90 % | 60 % | Most not atomized | **Setup**: 0.17 bar "definitely too high", plate too far |
| Oct 6 (`4yghtr`) | 6063, 180 g | small CF | 1:1 | 50 % (not set on purpose) | 50 % | Little powder | **Setup**: upper sonotrode in the stream's way, ultrasonics started after the sealing rod opened |
| Oct 8 (`kj0461`) | Al, three rods | CF | 1.5:1 | 92–100 % | 61–67 % | Melt froze on the plate tip | **Setup**: the trainer says CF plates don't work on the 1.5:1 booster |
| Oct 21 | 4047, 169 g | small Mo | 1.5:1 | 100 % | 67 % | Very little powder | **Setup**: plate placed by eye, slow corrections |
| Oct 22 (`c3k0n5`) | 4047, 169 g | small Mo | 1.5:1 | 90→100 % | 60–67 % | "A lot better", still below target | **Partly**: plate "still a little low", charge below the SOP's 250–300 g. The closest Al run to the recommended setup |
| Oct 27 (`k7m2q9`) | NAB, 1,080 g | W-coated CF, new | 1:1.5 | 90 % | 135 % | 91 % of the charge below 250 µm (sieve weights, split between Oct 27 and 28 by estimate) | **Representative** (for bronze) |
| Oct 28 | NAB, 858 g | W-coated CF, reused | 1:1.5 | 90→100 % | 135–150 % | About 3 % usable | **Setup**: coat worn through on reuse |
| Nov 5 (`n05oun`) | NAB, 952 g | W-coated CF, new | 1:1.5 | 90 % | 135 % | Good at first, then the generator tripped and the nozzle froze | **Equipment** |
| Nov 10 (`834try`) | NAB, 816 g | W-coated CF, new | 1:1.5 | 90 % | 135 % | About 75 % (operator's estimate), unstable | Mostly representative |
| Nov 13 | NAB, 816 g | W-coated CF, reused and flipped | 1:1.5 | 90 % | 135 % | Shot, not powder; the collection cup was damaged | **Setup**: reused plate, no cone shields, O₂ read 1,000 then 352 ppm |

- **No aluminum run is representative.** All five Al runs were limited by setup. None of their powder was weighed,
  and the three logged charges were 169–180 g, below the SOP's 250–300 g. The Al lots' 2–12 % in range by SEM (README §3) measures these setups, not the
  machine.
- **The one representative run is bronze, and it used the coarsest setup.** Oct 27 used the amplifying 1:1.5 booster,
  which the trainer says gives the coarsest powder, on a W-coated carbon-fiber plate. The README's mid estimate
  scales that run's size distribution to Al. It therefore carries the coarse booster with it.
- **The Al runs were already at low amplitude; the bronze runs were not.** On the reducing booster the Al runs had
  60–67 % of the 1:1 amplitude at the plate. The five bronze runs on the amplifying booster had 135–150 %, more than
  twice as much. The trainer's rule is "the lower the amplitude we can achieve, the finer the powder"
  ([group C](https://github.com/vertical-cloud-lab/byu-vcl/blob/5212d8eab629a5325d17eaf17d370c70270bd2ce/atomizer-training/notes/groupC.md), video at 31:16). So the mid estimate, scaled from a 135 % bronze run, carries the
  coarse end of the amplitude range with it. The first try below starts at 60 % and steps down to 53 %.
- **Booster material.** No note records what the boosters themselves are made of; the training notes name only the
  titanium connector rod and the tungsten-alloy sonotrode, which never changed. The Dec 4 inventory
  ([PR 327](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/327)) lists one 1:1 and one 1:1.5 booster,
  while the training notes say the 1.5:1 setup is the 1:1.5 booster turned round. If "material" meant the plate,
  the Al runs used carbon fiber on Oct 6 and 8 and a Mo plate on Oct 2 and small Mo plates on Oct 21 and 22, and the trainer named Ti-6Al-4V
  plates (they break above about 800 °C) and niobium plates (for melts that attack Mo, but they crack more at high
  amplitude) as the other choices ([group C](https://github.com/vertical-cloud-lab/byu-vcl/blob/5212d8eab629a5325d17eaf17d370c70270bd2ce/atomizer-training/notes/groupC.md), video at 39:48). Record the booster's material and
  its gain marking at the restart.

**What AMAZEMET's trainer recommended for aluminum** (training SOP and notes, as transcribed):
- **Booster.** 1.5:1 (reducing) gives the finest powder and makes plates last longest. It "needs good, slow pouring".
  1:1.5 (amplifying) gives the coarsest powder, works only with CF plates and "immediately destroys" metal plates.
  1:1 is in between.
- **Plate.** Mo is the "gold standard" for Al. Wider or longer Mo plates suit Al at low amplitude.
- **Amplitude.** Start near 90 %, keep it at 80–100 %, and lower it once the stream atomizes steadily. Lower gives
  finer powder. Every Al run since training was set to 90–100 % (Oct 6's 50 % was not set on purpose), and no
  recorded run went down to 80 %.
- **Nozzle.** 0.5 mm is standard. Al-Si-Mg "works at 0.5 but is more reliable at 0.7".
- **Temperature.** Drop to 780–800 °C at the first slump, with a metal plate, and hold 2 min. The lab ran at
  810–840 °C.
- **Where the stream lands.** As high on the plate as it can without passing over the top, in the middle. A thin
  stream or single droplets atomize most steadily.
- **Charge.** 250–300 g.
- **Conversion.** The trainer put the best reduced-booster run at about 90 % conversion to powder (Sep 30). The Sep 29
  notes describe that booster's powder over several runs as still not very fine, but pretty good (the note-taker's
  paraphrase).

**The setup to try first in the restart** (estimate, from the above). If the Mo plate on the reducing booster does
not atomize steadily, the fallback is a carbon-fiber plate, as in the published Al runs on AMAZEMET machines
(Priyadarshi 2024, Singh 2026). The trainer's rule pairs CF
plates with the amplifying 1:1.5 booster and a strong first pour (CF froze on the reducing booster on Oct 8), which
the trainer says gives the coarsest powder, so on that setup plan on the mid estimate rather than the tuned row:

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
   59.4 / 77.7 = 0.765 puts the count median at Lang's value, and then **23.5 %** of the powder's mass falls in
   15–63 µm, 0.004 % below 15 µm and none above 250 µm (`lot_scaled_to_lang()` in `scripts/analysis.py`). The same
   scaling gives 12.9 % for the Oct 6 6063 lot (`4yghtr`, scale 0.984) and 29.3 % for `abc57t` (scale 0.861).
2. **Share of the charge atomized (estimate).** The trainer called the best reduced-booster run about 90 %
   conversion to powder, and Oct 27 put 91 % of a bronze charge below 250 µm (calculation from the pooled Oct 27
   and 28 sieve weights, split between the runs by the lab's estimate). 90 % is used.

0.90 × 23.5 % = 21.2 % of the charge, rounded to **20 %** (estimate). That is twice the mid estimate and two-thirds of
the high one. The scaled 6063 and `abc57t` shapes give 12 % and 26 % on the same basis.

**Against published Al runs on AMAZEMET machines** (Priyadarshi 2024, with AMAZEMET co-authors, and Singh 2026, a
Johns Hopkins group; calculation on literature values; `published_al_at_40khz()` in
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
about 0.6 kg. The plan below charges 750 g of fresh 4047 (R1, R2 and half of R4); with two spare 300 g charges for a
failed run, order about 1.5 kg of 3/4-inch 4047 rod with the January restart.

**Runs** (setup as in §5; weigh every input and output to 0.1 g; sieve every run at 45, 63, 106, 150 and 250 µm):

| Run | Charge | What it measures |
|---|---|---|
| R1 | 300 g fresh 4047 | Pass 1 with the tuned setup: the split and the PSD, O and H by sieve cut |
| R2 | 300 g fresh 4047, amplitude 80 % if R1 was stable at 90 % | Repeatability, the effect of amplitude, and more oversize for R3 |
| R3 | 300 g of revert only: the 63–250 µm cut of R1 and R2 pressed into pellets (in foil packets if no press is found), their shot and trimmed skull, and the dry chips from cutting the R1–R2 slugs | Pass 2 at 100 % revert: φ (the strongest signal) and the route's η |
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
- If φ ≤ 0.5 and R3 stays under the O cap, run the campaign as a loop with loose revert up to half of each charge.
- R3 is also the first charge of revert alone. If it melts down, pours and atomizes like a normal charge, with the
  route's recovery, the untested column of §4 applies (mid 1.63 kg from 5 kg instead of 0.91). If it doesn't, keep
  half of every charge solid and carry the leftover oversize into a later campaign.
- If φ is near 1, allow one or two re-melts per gram, and always blend with fresh bar.
- If the route's η is under 0.6, fall back to re-charging only the skull and shot.

## 7. Literature, and Edison

**Edison.** All seven queries in [`edison/run_edison.py`](edison/run_edison.py) were refused with **HTTP 402 Payment
Required**, five times on Dec 17: at 08:37, 09:23, 09:35, 10:05 and 13:28 UTC (`edison/_refused_2026-12-17_0837.json`,
`_0923.json`, `_0935.json`, `_1005.json` and `_1328.json`). No task was created, so there is nothing to fetch. When the account has credit,
`python edison/run_edison.py submit`, then `wait` (in the foreground) and `fetch`, will run the same queries:
recycling in atomization, oxygen per re-melt, chip recycling, induction melting of powder, LPBF Al oxygen limits,
precedents for re-atomizing off-size powder, and ultrasonic Al setups.

**Manual search instead.** Four searches, run as sub-agents: OpenAlex and Crossref, publishers' open pages, theses,
standards' published scopes, and AMAZEMET's web pages. Every DOI below resolves and matches its title, first author
and year in Crossref (in DataCite for Tang's thesis). ScienceDirect and Wiley showed bot checks; those papers were read from their abstracts or open
copies, and the checks were not clicked. Sources marked "abstract" were not read in full.

| Topic | Source | What it gives | Label |
|---|---|---|---|
| Re-atomizing chips, ultrasonic | Müller 2023, [doi:10.1088/1757-899X/1296/1/012036](https://doi.org/10.1088/1757-899X/1296/1/012036) | CuAl9.5Fe chips on a rePOWDER: 77 % of the charge to powder; chips 0.0727 % O, powder 0.0125 % (Table 2, via the lab's Edison extraction) | Measured |
| | Medapati 2026, [doi:10.2351/7.0001913](https://doi.org/10.2351/7.0001913) | AlSi10Mg milling chips, two induction ultrasonic atomizers: 84.4 % and 51.2 % of the powder below 100 µm; LPBF density over 99.3 %; no O | Measured |
| | AMAZEMET authors 2025, [doi:10.2497/jjspm.15e-sis13-03](https://doi.org/10.2497/jjspm.15e-sis13-03) | Ti chips, arc-melted then atomized at 40 kHz: about 220 ppm O picked up, under 600 ppm overall | Measured |
| | Bashmakova 2026, [doi:10.3390/jmmp10030093](https://doi.org/10.3390/jmmp10030093) | 316L parts re-atomized ultrasonically (35 kHz): O above the gas-atomized feed; 47–63 % usable | Measured |
| | Bajaj 2026, [doi:10.3390/su18041843](https://doi.org/10.3390/su18041843) | NiTi: 0.045 % O virgin, 0.070 % reused, 0.118–0.155 % after ultrasonic-plasma recycling | Measured |
| | AMAZEMET [rePOWDER](https://www.amazemet.com/repowder/) and [Powder2Powder](https://www.amazemet.com/powder2powder/) pages | Any feed form in the induction crucible; d50 45–60 µm at 40 kHz; powder "needs excessive reprocessing" before re-atomizing | Vendor |
| Re-melting scrap into powder, gas atomization | Gobber 2025, [doi:10.2497/jjspm.15c-t1-17](https://doi.org/10.2497/jjspm.15c-t1-17) | EN AC-46000 (AlSi9Cu3), 20–63 µm: 0.036 % O from scrap, 0.049 % from ingot; about 5 ppm H | Measured |
| | Monti 2025, [doi:10.1016/j.susmat.2025.e01606](https://doi.org/10.1016/j.susmat.2025.e01606) | Scrap-made Al alloy: 96.5–97.9 % of the charge to powder, 42–52 % in 20–63 µm | Measured |
| Chips and compacts | Puga 2009, [doi:10.1016/j.jmatprotec.2009.03.007](https://doi.org/10.1016/j.jmatprotec.2009.03.007) | Briquettes in induction without flux: about 85 %; argon 60.8 → 83.3 %; about 90 % with a heel over a third of the charge | Measured |
| | Mikita 2026, [doi:10.3390/app16126219](https://doi.org/10.3390/app16126219) | Industrial chip briquette, induction in air, no flux: 94.2 % | Measured |
| | Vallejo-Olivares 2023, [doi:10.1007/s40831-023-00773-3](https://doi.org/10.1007/s40831-023-00773-3) | Bare chips into a heel under argon: 9 % dross; uniaxial briquettes 2.04 g/cm³, denser ones by torsion | Measured |
| | Capuzzi 2018, [doi:10.3390/met8040249](https://doi.org/10.3390/met8040249) | EN 13920: single-alloy turnings at least 90 % metal, 95.3 % average; electric furnaces lose 0.5–3 % | Review |
| | Palimąka 2020, [doi:10.24425/afe.2020.133353](https://doi.org/10.24425/afe.2020.133353) | Fine chips need salt to coalesce: 57–94 % | Measured |
| | Meluch 2010 thesis, [etheses.bham.ac.uk/709](https://etheses.bham.ac.uk/709/) | Al premix powder about 92 % dense at 200 MPa, pressed warm with wax lubricant | Measured |
| | Montes 2019, [doi:10.5772/intechopen.76159](https://doi.org/10.5772/intechopen.76159) | Powder compacts conduct only above tap density; oxide films add resistivity until pressing shears them | Review |
| Oxide films and bifilms | Campbell 2006, [doi:10.1179/174328406x74248](https://doi.org/10.1179/174328406x74248); Campbell 2021, [doi:10.3390/ma14051297](https://doi.org/10.3390/ma14051297) | Bifilms nanometers thick, near neutral buoyancy, suspended for hours or days | Review |
| | Raiszadeh 2011, [doi:10.1007/s11663-010-9439-4](https://doi.org/10.1007/s11663-010-9439-4); Najafzadeh Bakhtiarani 2011, [doi:10.1007/s11663-011-9480-y](https://doi.org/10.1007/s11663-011-9480-y) | Holding 10 min worse, 20 min better; bifilm halves bond only after about 5 h at 750 °C | Measured |
| | Gyarmati 2022, [doi:10.3390/ma15217679](https://doi.org/10.3390/ma15217679) | Ti-aided sedimentation sank bifilms in a 3 kg Al-7Si-Cu-Mg melt | Measured |
| | Yuksel 2016, [doi:10.1515/afe-2016-0069](https://doi.org/10.1515/afe-2016-0069) | Bifilm index 5.8 / 95 / 221.5 mm at 0 / 50 / 100 % chips | Measured |
| | Raza 2021, [doi:10.1016/j.matdes.2020.109358](https://doi.org/10.1016/j.matdes.2020.109358); Olefjord 1988, [doi:10.1002/sia.740120707](https://doi.org/10.1002/sia.740120707); Nylund 1993 thesis | Native film 4–5 nm, independent of size from 5 to 50 µm; virgin AlSi10Mg about 500 ppm O | Measured |
| | Fiegl 2021, [doi:10.1016/j.matdes.2021.110176](https://doi.org/10.1016/j.matdes.2021.110176); Tang 2017 thesis, [doi:10.1184/R1/6720185](https://doi.org/10.1184/R1/6720185) | Reused AlSi10Mg 0.05 → 0.12 % O with porosity under 1 → about 3 %; part O vs powder O | Measured |
| Limits | SAE AMS7018, [doi:10.4271/AMS7018](https://doi.org/10.4271/AMS7018) | 0.10 % O for 20–63 µm AlSi10Mg (class A), 0.15 % for 15–53 µm (class B) | Specification |
| | Baroutaji 2023, [doi:10.3390/ma16010430](https://doi.org/10.3390/ma16010430) | LPBF chamber O₂ 100 vs 1,000 ppm: little effect on AlSi10Mg | Measured |
| | [Bauer 2016](https://utw10945.utweb.utexas.edu/sites/default/files/2016/029-Bauer.pdf) | Two commercial AlSi10Mg powders at 270 and 950 ppm O | Measured |
| | Ames Laboratory and Alcoa 2017, [doi:10.2172/1415042](https://doi.org/10.2172/1415042) | Gas-atomized Al alloy with Ar+O₂ added to passivate the powder: 800 ppm O under 45 µm | Measured |
| | SAE AMS7031 ([published scope](https://online.standard.no/nb/sae-ams7031-2)) | Reprocessed powder is to conform to the virgin powder's spec; scope is solid-state processing | Specification |
| | Aluminum Association, [Pink Sheets 2025](https://www.aluminum.org/sites/default/files/2025-10/Pink%20Sheets%202025.pdf) | Na modifier range from 0.003 %, the level a salt flux reaches | Specification |
| Hydrogen and drying | Talbot 1988, [doi:10.1179/mst.1988.4.1.1](https://doi.org/10.1179/mst.1988.4.1.1) | H solubility in liquid Al: 0.8–1.4 ppm at 700–800 °C | Assessed data |
| | Lubkowitz 2024, [doi:10.1016/j.procir.2024.08.086](https://doi.org/10.1016/j.procir.2024.08.086); Riener 2021, [doi:10.1016/j.addma.2021.101896](https://doi.org/10.1016/j.addma.2021.101896) | Vacuum drying removes more water than an argon oven, but parts from dried powder weren't denser (oxide growth suspected); humid storage adds water | Measured |
| | Yamasaki 2004, [doi:10.2320/matertrans.45.1335](https://doi.org/10.2320/matertrans.45.1335) | Vacuum degassing of gas-atomized Al alloy powders: adsorbed water turns to fresh Al₂O₃ from 390 K on a hydrated powder, above 450 K on a drier one; adsorbed O₂ doesn't | Measured |
| Countermeasures | Meek 2006, [doi:10.2172/886703](https://doi.org/10.2172/886703); Damoah 2010, [doi:10.1007/s11663-010-9367-3](https://doi.org/10.1007/s11663-010-9367-3); Huang 2021, [doi:10.3390/met11101591](https://doi.org/10.3390/met11101591); Milani 2023, [doi:10.3390/met13050832](https://doi.org/10.3390/met13050832); Bao 2026, [doi:10.1007/s11837-026-08782-9](https://doi.org/10.1007/s11837-026-08782-9) | Ultrasonic and lance degassing; foam filters; Na from flux; fluoride attack; Zn loss under vacuum | Measured, review |
| Ultrasonic Al powder | Priyadarshi 2024, [doi:10.1016/j.addma.2024.104033](https://doi.org/10.1016/j.addma.2024.104033); Singh 2026, [doi:10.1007/978-3-032-13832-3_51](https://doi.org/10.1007/978-3-032-13832-3_51) | AMAZEMET induction atomizers, 60 kHz, CF/CFC plates (Priyadarshi with AMAZEMET co-authors; Singh at Johns Hopkins): Dv and yields used in §5 | Measured |
| | Jedynak 2024, [doi:10.21741/9781644903131-17](https://doi.org/10.21741/9781644903131-17); Dyal Ukabhai 2025, [doi:10.1051/matecconf/202541703001](https://doi.org/10.1051/matecconf/202541703001) | 40 kHz rePOWDER results; Ukabhai's sizes are from polished cross-sections | Measured |

**Gaps.** Nobody has published oxygen or hydrogen per re-melt pass for Al powder, shot or chips in any atomizer or
small furnace, or oxygen by sieve class for ultrasonic Al powder, or how a bottom-pour crucible splits oxide between
dross, suspended films and the wall. No Mo-plate Al results and no green-density curve for spherical Al-Si powder were
found. No standard sets an H or moisture limit, and AMS7063 (the closest spec to 319) has no public O value. The test
plan (§6) measures the first two on the lab's own 4047.

**A correction for another branch (not changed here):** `atomizer-charge/README.md` on branch
`claude/issue-222-20260925-0343` cites Ferreira 2025 ([doi:10.1007/s00170-025-16619-z](https://doi.org/10.1007/s00170-025-16619-z))
for AlSi10Mg oxygen; that study is on Ti-6Al-4V ELI.

