# What a 200 W fiber laser and the induction furnace can do for new aluminum alloys

> **Being redone (2026-12-15, second request in issue 450).** By "induction furnace" Sterling meant the induction
> module of the lab's AMAZEMET rePOWDER ultrasonic atomizer in CB 154, not the custom induction furnace this page
> answers for. The rework is in progress on `claude/200w-atomizer-20261215`; until it lands, sections 1, 4, 5 and 6
> below still describe the custom furnace, and the University of Utah's Aconity MIDI and BYU's Concept Laser M2 are
> no longer routes (one is down, the other broken and set up for industrial work).

For [issue 450](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/450). Sterling expected that a 200 W
laser alone leaves too little margin for laser powder bed fusion (LPBF) of the lab's aluminum alloys, especially new
compositions. This folder checks that with small models, reviews the literature (Edison runs plus manual checks), and
ranks what the laser and the lab's induction furnace can do together before or without a full LPBF machine. It ends
with a plan for the best option and lists of what was done and what wasn't.

Every number has a source link, a model in [`models/`](models/), or the label "estimate". Prices over $1,000 are
rounded to the nearest $500 in the text. [`out/costs.json`](out/costs.json) has the line items. Each is a row of
[`../fast-track/parts.csv`](../fast-track/parts.csv), a search-result price with its link, or a labeled estimate.

## 1. The short answer

- **Sterling is right that 200 W leaves too little margin for LPBF.** The model keeps a margin against lack of fusion
  that covers an absorptivity as low as 0.12–0.13 where 0.20 is assumed. With it, 200 W with the 76 µm spot and 30 µm
  layers on a 25 °C plate opens a process window for only four of the eight alloys it covers (AlSi10Mg, 7075, 2024 and
  Al-Mg), and only AlSi10Mg's reaches 50 mm²/s. A 200 °C plate opens all eight, but pure Al, Al-Fe and Al-Ce stay thin
  (18–46 mm²/s) and close if the powder absorbs 15 % instead of 20 %, and 6061's 50 mm²/s falls to 15. Through the
  fast-track optics as drawn only about 174 W arrives, and then a 25 °C plate opens only AlSi10Mg and Al-Mg. Without
  the margin, 200 W opens all eight on a 25 °C plate (174 W opens seven), and that edge is where a 200 W Concept Laser
  M1 made 99 % dense AlSi10Mg (Kempen 2011). So 200 W fuses these alloys' layers only by spending the margin that a
  new composition's unknown absorptivity needs. Thinner layers win much of it back (at 174 W, 20 µm layers open six
  alloys on a 25 °C plate and 15 µm ones seven, and both open all eight on a 200 °C plate), but a hand-spread layer
  can vary by ±10–20 µm or more (an uncited estimate in Edison's
  [thin-layer review](edison/preplaced-thin-layers/answer.md)), as much as the layer itself, so they need the recoater
  of FT-1, the fast-track plan's small LPBF machine, rather than the hand spreader bar of FT-0, its first half
  (estimate; [§3.2](#32-lpbf-windows-at-200-w)). A 100 W lab machine run at 95 W made Scalmalloy over 99 % dense with
  15 µm layers and slow scans, at 1.1–2.0 cm³/h, in sets this model calls lack of fusion, so for slow scans the model
  may be pessimistic, at least for this Al-Mg alloy (Martucci 2022, §3.2).
- **But the 400 W laser the fast-track plan was drawn around is still for sale, at the 200 W unit's price.** L1 (IPG
  YLR-400-SM-EOS) ended on eBay on 2026-12-06, and the plan moved to the 200 W L1b (#348). OCO Industrial's own store
  still listed the same unit at about $2,000, "1 in stock · ready to ship", on 2026-12-11
  ([sourcing note](../fast-track/sourcing/2026-12-11-laser-and-used-parts.md)) and at 06:11 UTC on 2026-12-15
  ([read through a lab Pi](sourcing/2026-12-15-oco-l1-store.md)). OCO had also relisted it on eBay with 30-day
  returns, which the [used-laser search](../pareto/process/used-lasers/README.md) (#449) read at 04:12 UTC the same
  day. With freight it comes to about $2,500, the same as L1b ([`parts.csv`](../fast-track/parts.csv)). In the same
  window model (30 µm layers, with its margin), 400 W opens all eight alloys on a 25 °C plate at powder absorptivity
  0.20, at 73–85 mm²/s, and seven at 0.15; 200 W opens four and one. After the optics' losses, 400 W still opens all
  eight at 0.20 (52–85 mm²/s) and six at 0.15, and 200 W opens two and none
  ([§5.5](#55-the-procurement-path-200-w-now-400500-w-later)). **Phone OCO before buying L1b.** Everything below also
  runs on L1 turned down, and the 200 W plan is the fallback if L1 is gone.
- **Absorptivity decides it, and nobody has measured it on the lab's alloys.** Measured values for Al surfaces near 1
  µm run from 0.08 to about 0.20 ([§3.2a](#32a-what-absorptivity-has-been-measured-near-the-lasers-wavelength)). That
  spread alone opens or closes the thin windows, so any 200 W plan starts by measuring it.
- **Remelting a cast surface doesn't need that margin.** On a bead-blasted surface at 0.5 m/s, 200 W makes pools 20–60
  µm deep in 6061 that cool at 1.5–9 × 10⁶ K/s from plate temperatures of 25–400 °C (model; 15–49 µm and 1.4–15 × 10⁶
  K/s with temperature-dependent properties, §3.4a). That is the LPBF cooling range, and it is all a crack and
  microstructure screen needs.
- **The furnace can melt and cast small charges of new compositions, but it can't pour.** It makes 10–20 g buttons
  about 20 mm across, frozen in the crucible under argon. It can't make plates. It needs a new graphite cup with a
  boron nitride (BN) wash (its own holds about 2 g), a thermocouple, a copper chill, and a rule to melt under argon
  only. MTI rates its alumina crucibles for heating and cooling at only 5 °C/min, too slow for a fast cast
  ([§4](#4-can-the-furnace-cast-the-labs-aluminum-alloys)).
- **First choice: a cast-and-lase screen.** Cast buttons of each composition in the furnace, then grind and bead-blast
  them. Lase 200 W single tracks (pool size, absorptivity) and small pads (cracking) on them at 25 °C, 200 °C and
  about 400 °C. Measure absorptivity on the same buttons, and age them in the furnace. It uses no powder. The closest
  published check found that laser-scanned, induction-melted Al matches LPBF's microstructure, though its hardness
  reads about 20 % low. A 2025 US patent claims a coupon screen like this one as a step in making AM powder, so ask
  BYU's technology transfer office about it before the screen feeds the atomizer
  ([§5.1](#51-rank-1-cast-and-lase-screen-issue-options-1-4-and-5)). A first round could run before the station exists
  on the University of Utah's 400 W Aconity MIDI, where the lab already plans LPBF work with Utah collaborators.
  Buttons skip its 1 kg powder fill, if the group will lase them. BYU's own Concept Laser M2, which runs aluminum, is
  nearer still, if its lab agrees ([§5.6](#56-options-set-aside-and-an-outside-machine)).
- **Induction preheat under the laser would work, but a resistive hot block is simpler.** The generator could put
  1.9–2.5 kW into a 50 mm plate, and holding 400 °C takes 33–35 W, or 23–25 W on average under the laser plan
  (models). A $740–1,500 resistive hot block does the same job below 500 °C, with no coil to design (a simple 4-turn
  coil would resonate above the generator's band), no EMI, and no extra laser-safety work.
- **If L1 is gone, buy the 200 W laser chain now as the screening station, and add 400–500 W for LPBF later.**
  Everything except the laser carries over into FT-0 and FT-1, and the 200 W laser stays useful as the screening
  station ([§5.5](#55-the-procurement-path-200-w-now-400500-w-later)).

### Ranked options

| Rank | Option | What it tells you | How well it predicts LPBF | Hardware beyond what the lab owns | First result |
|---:|---|---|---|---|---|
| **1** | **Cast-and-lase screen.** Furnace-cast buttons; 200 W single tracks and pads; absorptivity on the same buttons; aging in the furnace. Combines the issue's options 1, 4 and 5 | Crack susceptibility, pool shape, porosity, cell size and hardness at LPBF cooling rates; the aging response; the absorptivity behind every later LPBF window | Good for ranking solidification cracking and grain refinement within an alloy family, on pads: single tracks under-call cracking. Misses multilayer effects, powder oxide, and liquation in reheated layers. Hardness reads about 20 % below LPBF's (Ge 2026) | Laser station **$10,500–15,500** (parts.csv rows; the laser is about $2,500 of it). Furnace casting kit **$2,000–4,000** (search-result prices and estimates, with its safety items). The 200 °C and T0* runs also need the hot block (rank 2, $740–1,500), as §6's budget adds | Buttons in 1–2 weeks (estimate). First tracks in about 2.4–6.9 weeks (estimate), on the same laser, approval and setup path as FT-0 |
| **2** | **Hot-block preheat to 300–450 °C** under the laser (issue option 2, resistive) | Matches a bare-surface 200 W pool to a powder-layer LPBF pool; tests preheat as a remedy for cracking and stress | Good for pool size (within 5 % in the check, §3.4a), and for how cracking changes with preheat. At the matching preheat it cools 3–3.4× slower than LPBF, so cells are 43–49 % coarser | **$740–1,500** (parts.csv H2, H3, H4b, plus estimates) | 1–2 weeks after the station (estimate) |
| **3** | **Thin powder layers** on hot buttons of the same composition (issue option 3) | Powder absorptivity, single-layer consolidation, balling, spatter, and cracking in a layer made from powder | One layer only. On a substrate of another composition, the substrate dilutes the layer | **$2,500–6,000** powder kit (parts.csv S13–S21; the top end is S20, a vacuum listed for metal dust, if the room's doesn't qualify), plus a powder source | 2–4 weeks after the station (estimate); powder sets the date |
| **4** | **Induction preheat under the laser** (issue option 2, induction): a pancake coil under a plate, or the laser down the furnace's tube | As rank 2, plus fast heating above 500 °C | As rank 2 | **$1,500–4,000** (a pyrometer from about $1,000, plus estimates) | 4–8 weeks after the station (estimate) |
| — | **Procurement path** (issue option 5): 400 W now if OCO still has L1; else 200 W now, 400–500 W later | With L1, one station screens at 200 W and runs LPBF at 400 W. With L1b, screening starts months before LPBF does | 400 W opens all eight alloys on a 25 °C plate in the window model at 30 µm layers, even after the optics' losses; 200 W opens four, or two after the losses (six at 20 µm layers, with a recoater) (§3.2, §5.5) | L1 at 400 W: about $2,500, in stock at OCO on 2026-12-15, the price of L1b. Else 400 W: $4,000–4,500 (L1d); 500 W: $1,500–7,500 (L1g, L1e) | As rank 1: only the laser changes |

## 2. What the lab has, and what it doesn't

### 2.1 The induction furnace

The retrofitted RF induction system in
[vertical-cloud-lab/custom-induction-furnace](https://github.com/vertical-cloud-lab/custom-induction-furnace)
(preprint [arXiv 2609.22118](https://arxiv.org/abs/2609.22118)). The line links are to the repo at commit `7b43a1c`.

| Item | Value | Source |
|---|---|---|
| Generator | CEIA Power Cube 90/50 (PW3-90/50), solid state, with its power controller and an HH13 heating head that drives the work coil. The head's order code, PWH-13-12-30/50, reads as head HH13, option 12, a 3.0 m cable, series 50; CEIA's [Power Cube System brochure](https://res.cloudinary.com/expometals/raw/upload/v1670643599/companies/ceia-spa/docs/ceia_powercubesystemeng.pdf) gives the code format but not what the option field sets | [BOM GEN-1, GEN-2, GEN-4](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/supplementary/bill-of-materials.md); [CEIA series 50](https://induction.ceia.net/en/product/power-cube-series-50-generators) lists the HH13 head |
| Power and frequency | 6.0 kW maximum absorbed power, 90 kvar at the inductor, 30–60 kHz. The 200–450 kHz in the furnace repo's older notes belongs to the first prototype's LEPEL tube generator | [CEIA Power Cube 50 series](https://induction.ceia.net/en/product/power-cube-series-50-generators); [PLAN.md L123](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/PLAN.md?plain=1#L123) |
| Coil | about 6.5 turns, 2.5 in ID, about 3 in tall | [paper.tex L191](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/paper.tex#L191) |
| Chamber | fused quartz tube, 35 mm ID, KF40 flanges, pyrometer housing above | [BOM CONS-1](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/supplementary/bill-of-materials.md); [paper.tex L172](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/paper.tex#L172) |
| Top window | quartz disk, 55 mm × 1.5 mm | [BOM RETRO-10](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/supplementary/bill-of-materials.md) |
| Vacuum and gas | turbo pump to about 10⁻⁶–10⁻⁸ Torr; argon vent and flow at about 20 sccm; 0.5 psi relief valve | [paper.tex L199–L204](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/paper.tex#L199), [L287](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/paper.tex#L287) |
| Crucible | two-piece graphite cup and lid machined from 3000 °C stock, which acts as the susceptor; its cavity is 14.55 mm across and 4.5 mm deep, about 2 g of Al ([SI](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/SI.tex#L84-L89)); alumina disks; sapphire window; alumina support rod. Alumina and zirconia castables are also in the BOM | [paper.tex L245–L258](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/paper.tex#L245); [BOM CONS-2, -4, -5](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/supplementary/bill-of-materials.md) |
| Temperature control | ratio pyrometer, 800–2500 °C range with a floor near 700 °C, in a PID loop on the generator's power set point; open-loop ramps below the floor | [paper.tex L213–L223](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/paper.tex#L213) |
| Shown | anneals at about 900–1400 °C with soaks up to about 40 h; Ni and Fe charges at 1400–1500 °C; 2500 °C with a tantalum susceptor | [paper.tex L99–L103](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/paper.tex#L99), [L232–L235](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/paper.tex#L232), [L312](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/paper.tex#L312) |

It was built to anneal metals and ceramics in a closed, sapphire-windowed graphite crucible. Aluminum adds three
needs: a lower temperature range, a crucible that molten Al doesn't attack, and an atmosphere rule (section 4).

### 2.2 The laser options

From [`lasers.py`](../fast-track/analysis/configurations/lasers.py) and
[`parts.csv`](../fast-track/parts.csv):

| Unit | Price | Notes |
|---|---|---|
| IPG YLR-400-SM-EOS (L1), used, OCO Industrial | about $2,500 | the laser FT-0 and FT-1 were drawn around; its first eBay listing ended on 2026-12-06, but OCO relisted it with 30-day returns and its own store listed it at about $2,000, "1 in stock", on 2026-12-11 and 2026-12-15 (§5.5); water-cooled and 200–240 V by its label (#449), 5 mm beam, so the same 76 µm spot |
| IPG YLR-200-SM-EOS (L1b), seller-refurbished | about $2,500 | water-cooled, so it needs a chiller (L10, $1,000–2,500, estimate); 76.2 µm spot at f = 254.4 mm; the plan's laser since L1's eBay listing ended (2026-12-06, #348); the same 6U water-cooled chassis as L1 |
| IPG YLR-200-AC (L1v3), used | $2,500–6,000 | air-cooled; search-result prices, listing not opened |

### 2.3 The atomizer

The AMAZEMET rePOWDER ultrasonic atomizer in CB 154 makes powder from the lab's 15-element palette
([TMS 2027 abstract](../../tms-2027-ultrasonic-atomization-abstract.md)). Here it is a later powder source for
rank 3 (thin layers) and for LPBF once a composition passes the screen.

### 2.4 What the lab doesn't own yet

- **No laser chain.** The fast-track plan prices one but hasn't bought it ([`parts.csv`](../fast-track/parts.csv)).
  The laser enclosure, the interlocks, the eyewear and the LSO's approval are all still to come
  ([`../fast-track/day0/`](../fast-track/day0/README.md)).
- **No microscope and no machine tools.** Powder imaging already goes to BYU's electron microscopy facility (SEM/EDS),
  and made parts to BYU's shops (EB 117 and the CTB shop) ([`inventory.csv`](../pareto/byu-built/inventory.csv)).
  Sectioned tracks would go the same way. For composition, BYU's Spectroscopic Facility runs an Agilent 8900
  triple-quadrupole ICP-MS at $35/h for BYU users
  ([atomic analysis](https://labs.chem.byu.edu/byu-spectroscopic-facility/atomic-analysis)). At the wt% levels of Mg,
  Si, Cu and Zn it needs large dilutions, so ICP-OES may suit the major elements better (estimate). The lab's Genesis
  proposal lists a BYU metallographic polishing lab (an automatic and two manual polishers, vibratory polishers, an
  etching hood and an electropolisher) and a BYU micro-hardness indenter
  ([Appendix 2](../../genesis-mission-proposal/flaime-genesis-proposal.tex)), which covers sectioning, etching and
  HV0.05.
- **Powder safety and powder:** CB 154 has a Class D extinguisher and an explosion-proof vacuum (its nameplate still
  needs checking for Class II, Division 1, Group E). The 2026-12-04 count found about 250 g of AlSi10Mg powder
  ([`inventory.csv`](../pareto/byu-built/inventory.csv), [`details.md`](../pareto/byu-built/details.md)). That is
  enough for rank 3's reference runs, not for new compositions.

## 3. How far 200 W reaches (models)

[`models/meltpool_200w.py`](models/meltpool_200w.py) reuses the fast-track Eagar–Tsai model
([`process_model.py`](../fast-track/analysis/configurations/process_model.py),
[`meltpool.py`](../fast-track/process/meltpool.py)): a Gaussian beam on a half-space with constant properties, the
AlSi10Mg absorptivity fit (A = 0.20 for a powder layer) and the repo's keyhole and lack-of-fusion rules (King's
normalized enthalpy below 22.5, Gan's keyhole number Ke below 12 as in Patel 2022, Tang's overlap rule with a 0.45
margin, hatch ≥ 50 µm, speed 0.3–1.25 m/s: the top is the hurrySCAN 25's marking speed with this lens, the bottom a
model rule, so tracks can go slower). Alloy inputs are in [`models/alloys.py`](models/alloys.py). AlSi10Mg, 6061 and
7075 use the repo's values; 2024, the Al-Mg proxy and 1100 use handbook values; Al-Ce and Al-Fe are estimates.
Surfaces are a powder layer (A = 0.20), a bead-blasted plate (0.10, the repo's bare-plate value) and a ground plate
(0.05, near the 0.047 that Boley et al. 2016 calculate for ideal flat Al). §3.2a lists what has been measured.

### 3.1 Melt pools at 200 W

Depth / width in µm at 200 W, the 76.2 µm spot and 0.5 m/s
([`out/tracks_200w.csv`](out/tracks_200w.csv); a dash means the pool didn't reach the liquidus):

| Alloy | Surface (A) | 25 °C | 200 °C | 300 °C | 400 °C |
|---|---|---:|---:|---:|---:|
| AlSi10Mg | powder layer (0.20) | 70 / 154 | 95 / 201 | 121 / 249 | 165 / 336 |
| AlSi10Mg | bead-blasted (0.10) | 35 / 95 | 53 / 124 | 70 / 153 | 100 / 211 |
| 6061 | powder layer (0.20) | 48 / 117 | 66 / 148 | 83 / 177 | 109 / 226 |
| 6061 | bead-blasted (0.10) | 20 / 70 | 32 / 90 | 43 / 108 | 60 / 137 |
| 6061 | ground (0.05) | 1 / 15 | 9 / 47 | 16 / 63 | 28 / 83 |
| 7075 | bead-blasted (0.10) | 28 / 83 | 41 / 105 | 53 / 125 | 73 / 160 |
| Al-Mg (5083 proxy) | bead-blasted (0.10) | 30 / 88 | 44 / 110 | 57 / 131 | 77 / 167 |
| 1100 (pure Al) | bead-blasted (0.10) | 12 / 53 | 22 / 73 | 31 / 89 | 46 / 113 |
| 1100 (pure Al) | ground (0.05) | — | 2 / 22 | 8 / 44 | 18 / 66 |
| Al-Ce (estimate) | bead-blasted (0.10) | 19 / 67 | 30 / 88 | 41 / 105 | 58 / 134 |
| Al-Fe (estimate) | bead-blasted (0.10) | 14 / 58 | 25 / 78 | 34 / 94 | 50 / 119 |

![Melt-pool depth versus plate temperature at 200 W](img/pool-depth-vs-preheat.png)

- **Surface finish matters more than speed.** At A = 0.05, close to an ideal flat surface, 200 W doesn't melt pure Al
  at 25 °C at all. Trapp's ground 1100 absorbed 0.08 and melted from about 100 W (below). So every button gets the
  same blasted finish, and its absorptivity is measured. Going 10× slower on bead-blasted 6061 at 25 °C (0.1 instead
  of 1.0 m/s) adds only 7 µm of depth, from 17 to 24 µm, though at 0.1 m/s 6061 is past King's keyhole margin (23.1),
  where this conduction model underestimates depth. Al conducts heat away faster than a slower beam can add it, so the
  levers are A·P/(T_liq − T0), the spot, and the layer.
- **Cooling rates are in LPBF's range** (10⁵–10⁷ K/s for Al-Si, §4 and Edison's
  [absorptivity review](edison/absorptivity-calorimetry/answer.md)). At 0.5 m/s, cooling is 5.9–9.1 × 10⁶ K/s on
  bead-blasted surfaces at 25 °C, 1.2–3.6 × 10⁶ K/s for powder layers on a 200 °C plate, and 0.5–2.2 × 10⁶ K/s on
  bead-blasted surfaces at 400 °C (trailing-edge G·v); at 1 m/s it doubles. Rosenthal's formula agrees within about 10
  % where the pool is at least three spot radii long (226 of the 304 bead-blasted and powder cases); in the short
  pools of 1100 and Al-Fe on bead-blasted surfaces it gives up to 1.45× the cooling rate
  ([`out/tracks_200w.csv`](out/tracks_200w.csv)).
- **Checks against measurements.** The fast-track process README predicts 20–48 µm deep and 70–117 µm wide for bare
  6061 at 200 W and 0.5 m/s (A = 0.10–0.20), for rung 1 of its commissioning ladder
  ([`process/README.md`](../fast-track/process/README.md) §2.2). That is the same Eagar–Tsai code, so it agrees by
  construction; rung 1 will be the first measurement. Sonawane (2021, PhD thesis,
  [theses.fr/2021GRALI062](https://theses.fr/2021GRALI062)) measured conduction-mode tracks 13–24 µm deep on bulk 6061
  with a 70 µm spot over 300–1400 J/m (from Edison's [thin-layer review](edison/preplaced-thin-layers/answer.md),
  which describes them as tracks of pre-alloyed powder on the plate; the thesis wasn't checked, §9). The model gives
  17–24 µm for bead-blasted 6061 over 200–2000 J/m and 41–59 µm for a powder surface (A = 0.20). If the measured
  depths leave out the powder layer, as single-track studies often do, the check is loose. Trapp et al. (2017,
  [doi:10.1016/j.apmt.2017.08.006](https://doi.org/10.1016/j.apmt.2017.08.006)) measured A ≈ 0.08 on ground 1100 at
  1.5 m/s with a 60 ± 5 µm spot, and saw melting begin at 100 ± 15 W. With that absorptivity and spot, the model puts
  the onset at 121–145 W ([`out/trapp_onset.json`](out/trapp_onset.json)). So near the melting onset the model is
  conservative: it needs 20–45 % more power than the experiment did.

### 3.2 LPBF windows at 200 W

The best area rate (speed × hatch, mm²/s) inside the window, with 30 µm layers, the 76.2 µm spot and A = 0.20,
capped at Ke ≤ 12. "closed" means no speed and hatch pass every rule
([`out/windows_200w.csv`](out/windows_200w.csv)):

| Alloy | 25 °C plate | 200 °C | 300 °C | 400 °C | 200 °C, A = 0.15 |
|---|---:|---:|---:|---:|---:|
| AlSi10Mg | 54 | 99 | 132 | 145 | 66 |
| 6061 | closed | 50 | 83 | 121 | 15 |
| 7075 | 31 | 70 | 99 | 137 | 36 |
| 2024 | 33 | 72 | 101 | 138 | 38 |
| Al-Mg (5083 proxy) | 38 | 77 | 105 | 143 | 43 |
| 1100 (pure Al) | closed | 18 | 54 | 99 | closed |
| Al-Ce (estimate) | closed | 46 | 81 | 120 | closed |
| Al-Fe (estimate) | closed | 26 | 65 | 106 | closed |

- AlSi10Mg on a 200 °C plate comes to 10.7 cm³/h, the fast-track figure
  ([`process.md`](../fast-track/analysis/configurations/readme_parts/process.md)). Most windows narrower than about 30
  mm²/s sit on the 50 µm hatch floor at speeds near the bottom of the range, which leaves no room for the ±10–20 µm or
  more by which a hand-spread layer can vary (an uncited estimate in Edison's
  [thin-layer review](edison/preplaced-thin-layers/answer.md)).
- **Layers and spot size.** 20 µm layers help: at 25 °C they open 6061 (45 mm²/s) and Al-Ce (38). A smaller spot
  doesn't. At 51 µm, King's keyhole margin caps the power at 69–225 W over 0.3–1.25 m/s (93–189 W for 6061); only 1100
  and Al-Fe can take the full 200 W, and only near the fastest speed. On a 25 °C or 200 °C plate, that capped power
  leaves pools too shallow for a 50 µm hatch at 30 µm layers, so every window closes. On a 300–400 °C plate they
  reopen, at up to about 80 mm²/s. A 110 µm spot does about as well as the 76 µm one. It is a little worse on cooler
  plates (6061 at 200 °C: 44 instead of 50 mm²/s) and better only at 400 °C, for AlSi10Mg (187 against 145 mm²/s). All
  from the model, [`out/windows_200w.csv`](out/windows_200w.csv).
- **So at 30 µm layers, 200 W fuses layers of AlSi10Mg with some room, and of the other alloys only thinly.** AlSi10Mg
  stays open at A = 0.15 on a 25 °C plate; 7075, 2024 and Al-Mg get thin 25 °C windows (31–38 mm²/s) that close at
  0.15; the rest need a hot plate and a well-known absorptivity. For new compositions, absorptivity is the unknown,
  and at 30 µm 200 W leaves too little margin for it. Layers of 20 and 15 µm leave some, if a recoater lays them
  evenly (the optics-losses bullet below).
- **The margin is what 200 W lacks.** The windows keep Tang's lack-of-fusion sum at 0.45 rather than 1, so a set
  chosen at A = 0.20 still fuses if the powder absorbs as little as 0.12–0.13 (the four alloys open at 200 W on a 25
  °C plate). Spend that margin and 200 W at 30 µm opens all eight alloys on a 25 °C plate at A = 0.20 (30–126 mm²/s;
  six at 0.15), and the 174 W the optics deliver opens seven ([`out/windows_margins.csv`](out/windows_margins.csv);
  `python models/meltpool_200w.py margins`). Published practice sits at that edge. Kempen et al. made 99 % dense
  AlSi10Mg on a 200 W Concept Laser M1 with 30 µm layers (from its 4.4 mm³/s at 1.4 m/s) and a beam about 99 µm across
  at 1/e² (150 µm at 99 % of the power, taken as Gaussian), at 1.2–1.4 m/s and a 105 µm hatch, 126–147 mm²/s
  ([SFF 2011](https://utw10945.utweb.utexas.edu/Manuscripts/2011/2011-37-Kempen.pdf)). This model puts those sets at
  Tang sums of 1.01 and 1.11, and its own best AlSi10Mg set with no margin comes to 126 mm²/s
  ([`out/kempen_check.json`](out/kempen_check.json)). Kempen's track width is one of the 15 the model's absorptivity
  was fitted to, so this is a consistency check, not an independent test. So 200 W can fuse layers of all eight
  (whether they crack is a separate question, §5.1), but only by spending the margin that a new composition's unknown
  absorptivity needs. Edison's [preheat review](edison/preheat-induction/answer.md) lists more low-power builds:
  AlSi10Mg also on a Renishaw AM250 (Edison's [low-power review](edison/low-power-thin-layers/answer.md) says
  Renishaw's lasers expose point by point rather than scanning continuously, from an AM400 study); early SLM work in
  which AlMg3, AlMgSi0.5, AlSi12 and AlSi10Mg reached about 100 % density, and which needed at least 150 W at a slow
  50 mm/s for 50 µm layers (as Buchbinder et al. 2011 summarize it, in the text Edison extracted); and a 6061 refined
  with Ti and B₄C, crack-free at 80–95 W with 15 µm layers. In the builds these sources describe, unmodified 6061 and
  7075 cracked (Rosito 2023 in the preheat review; Velikajne 2026 for 7075 on plates up to 400 °C, §5.2), and 2024
  cracked at all but the closest point spacing (Del Guercio 2024, §5.1). Changing the parameters reduced 6061's cracks
  without removing them (as Rosito 2023 summarizes earlier work), and a 500 °C plate stopped them (Uddin 2018, §5.2).
- **A 95 W Scalmalloy build suggests the model's pools are too narrow at slow scans.** Edison's
  [low-power review](edison/low-power-thin-layers/answer.md) found one complete dense recipe well below 200 W.
  Martucci et al. built Scalmalloy (Al-Mg-Sc-Zr) over 99 % dense, by polished sections, at 95 W on a Concept Laser
  Mlab cusing R (a 100 W lab machine) with a 50 µm spot, 15 µm layers, a 105 µm hatch and 0.2–0.345 m/s, on an Al
  substrate with no preheat stated (2022, [doi:10.3390/ma15093123](https://doi.org/10.3390/ma15093123); checked
  against the paper). That is 21–36 mm²/s, or 1.1–2.0 cm³/h. This model, with its Al-Mg proxy and A = 0.20, calls
  those sets lack of fusion, at Tang sums of 1.6–1.8 (1.5–1.6 if the 50 µm is a full width at half maximum, 85 µm at
  1/e²). It fuses them only if the powder absorbs 0.27–0.29 (0.25–0.27 at the FWHM reading), though it ranks them the
  right way: its sum rises to 2.1–2.3 at 0.8 m/s, where the parts were 95.6 % dense
  ([`out/martucci_check.json`](out/martucci_check.json); `python models/meltpool_200w.py margins`). Its pools come out
  82–94 µm wide, narrower than the 105 µm hatch, so the sets fail on width whatever the layer. Kempen's sets sat at
  the model's edge; these sit well past it. At the 1/e² reading they run at King's numbers of 26–35, past the windows'
  22.5 and around King's keyhole threshold of 30 (Gan's number stays under 12), and absorptivity rises sharply once a
  keyhole forms (§3.2a), which this conduction model leaves out (§3.5). At the FWHM reading (King's numbers of 12–16)
  that doesn't explain the gap. It also runs against §3.4a, where temperature-dependent properties shrink the pools by
  5–25 %, so the gap more likely lies in absorptivity than in conduction (estimate). So at slow scans the model may
  undercount how wide pools get, at least for this Al-Mg alloy, and 200 W may fuse more there than the windows show.
  That regime builds slowly, and how much a new composition absorbs in it is no better known (estimate).
- **Optics losses make it thinner still, and thinner layers win much of it back.** The windows above take all 200 W to
  the surface, as the fast-track configuration runs do. Through the fast-track optics as drawn, 0.870 of the laser's
  power reaches the powder (mirrors, f-theta lens, window and an uncoated cover slide;
  [`process_pareto.py`](../pareto/process/process_pareto.py), which the used-laser search's margin table uses), or
  0.927 with a V-coated slide. At the 174 W that leaves, a 25 °C plate opens only AlSi10Mg and Al-Mg at A = 0.20
  (23–38 mm²/s) and nothing at 0.15, and a 200 °C plate opens six of eight at 0.20, all but 1100 and Al-Fe. With 20 µm
  layers, the same 174 W opens six on a 25 °C plate at A = 0.20 (18–73 mm²/s; three at 0.15) and all eight on a 200 °C
  plate (35–104 mm²/s; six at 0.15, all but 1100 and Al-Fe) ([`out/windows_delivered.csv`](out/windows_delivered.csv);
  `python models/meltpool_200w.py delivered`). A 20 µm pass builds two-thirds the height of a 30 µm one, so the volume
  rate gains less, and for alloys already open at 30 µm it can fall: AlSi10Mg on a 200 °C plate builds 7.5 cm³/h at 20
  µm against 9.1 at 30 µm (model). Layers of 15 µm, as in Martucci's 95 W build (above), go one step further: seven
  alloys on a 25 °C plate (15–83 mm²/s, all but 1100; four at 0.15) and all eight on a 200 °C plate (65–111 mm²/s;
  seven at 0.15), with AlSi10Mg down to 6.0 cm³/h (same file). A hand-spread layer can vary by ±10–20 µm or more (an
  uncited estimate in Edison's [thin-layer review](edison/preplaced-thin-layers/answer.md)), as much as a 20 µm layer
  itself, so those need FT-1's recoater rather than FT-0's 48 mm spreader bar
  ([`fast-track/README.md`](../fast-track/README.md); estimate). Martucci's 15 µm layers (above) were spread from
  powder sieved to 20–50 µm and dried at 90 °C for 2 h, and Edison's
  [low-power review](edison/low-power-thin-layers/answer.md) found almost no measurements of how evenly a recoater
  lays 15–25 µm Al layers (its one thin-layer packing study is on 316L). The remelting screen cares less: its
  calorimetry measures absorbed energy against the power taken as incident, so the loss folds into the measured
  absorptivity (estimate).

**Alloys with a window, of eight**, at powder absorptivity 0.20 (and 0.15), with the 76 µm spot
([`windows_200w.csv`](out/windows_200w.csv), [`windows_200_vs_400.csv`](out/windows_200_vs_400.csv),
[`windows_delivered.csv`](out/windows_delivered.csv), [`windows_margins.csv`](out/windows_margins.csv)):

| Power at the powder | Layer | Margin | 25 °C plate | 200 °C plate |
|---|---:|---|---:|---:|
| 200 W (all of it at the surface) | 30 µm | Tang ≤ 0.45 | 4 (1) | 8 (5) |
| 174 W (200 W through the optics as drawn) | 30 µm | Tang ≤ 0.45 | 2 (0) | 6 (4) |
| 174 W | 20 µm | Tang ≤ 0.45 | 6 (3) | 8 (6) |
| 174 W | 15 µm | Tang ≤ 0.45 | 7 (4) | 8 (7) |
| 200 W | 30 µm | none (Tang ≤ 1) | 8 (6) | 8 (8) |
| 174 W | 30 µm | none (Tang ≤ 1) | 7 (4) | 8 (7) |
| 400 W (all of it at the surface) | 30 µm | Tang ≤ 0.45 | 8 (7) | 8 (8) |
| 348 W (400 W through the optics as drawn) | 30 µm | Tang ≤ 0.45 | 8 (6) | 8 (8) |

### 3.2a What absorptivity has been measured near the laser's wavelength

| Surface | A | Source |
|---|---:|---|
| Ideal flat Al, calculated for 1 µm | 0.047 | Boley et al. 2016, [doi:10.1364/AO.55.006496](https://doi.org/10.1364/AO.55.006496) |
| Ground 1100 disk, below melting, 1.5 m/s | ≈ 0.08 | Trapp et al. 2017 |
| About 100 µm of Al powder on a disk, before it consolidates | ≈ 0.16 (twice bare) | Trapp et al. 2017 |
| Real bulk Al with its oxide and roughness | ≈ 0.20 | Boley et al. 2016, from their earlier measurement |
| Loose Al and 6061 powder in a 1 cm cup, slowly heated by 970 nm diode lasers | 0.53 and 0.58, ± 0.03 | Boley et al. 2016 |
| AlSi10Mg powder layer, effective value fitted to 15 tracks | 0.20 | [`process/README.md`](../fast-track/process/README.md) §2 |

Values are from Edison's [absorptivity review](edison/absorptivity-calorimetry/answer.md); the Boley rows were checked
against the paper's accepted manuscript ([OSTI 1342030](https://www.osti.gov/biblio/1342030)). Edison put Boley's
powder values at 1070 nm and called them reflectometry, but they were calorimetry at 970 nm, close to 1070 nm but not
the same. Absorptivity falls when a powder layer melts into a mirror-like pool and rises sharply once a keyhole forms,
so it should always be reported with its melting regime. The repo's bare value of 0.10 sits inside a measured spread
of 0.08–0.20 that depends on the surface. That spread alone moves the windows in §3.2 between open and closed, which
is why the first step of the cast-and-lase screen is calorimetry on the lab's own surfaces.

### 3.3 Reach map: absorptivity and conductivity

The smallest absorptivity that still opens a window at 200 W with the 76 µm spot
([`out/reach_map_200w.json`](out/reach_map_200w.json); 0.08 is the bottom of the grid). AlSi10Mg and the Al-Mg proxy
sit at k ≈ 110 W/m·K, 6061 at 150, Al-Fe at 185 and pure Al at 200 (effective values,
[`alloys.py`](models/alloys.py)). The map changes only k, keeping a 640 °C liquidus, 2700 kg/m³ and 1000 J/(kg·K)
(`generic` in `alloys.py`), which fits Al-Mg, 2024 and 7075 (liquidus 635–638 °C). AlSi10Mg melts lower (576 °C) and
holds less heat, so it opens at A = 0.15 on a 25 °C plate (§3.2) although the 110 W/m·K row reads 0.18:

| k (W/m·K) | 25 °C, 30 µm | 25 °C, 20 µm | 200 °C, 30 µm | 200 °C, 20 µm | 400 °C, 30 µm | 400 °C, 20 µm |
|---:|---:|---:|---:|---:|---:|---:|
| 110 | 0.18 | 0.14 | 0.12 | 0.10 | ≤ 0.08 | ≤ 0.08 |
| 150 | 0.24 | 0.16 | 0.16 | 0.12 | ≤ 0.08 | ≤ 0.08 |
| 200 | 0.32 | 0.22 | 0.20 | 0.16 | 0.12 | 0.10 |
| 240 | > 0.36 | 0.26 | 0.24 | 0.18 | 0.14 | 0.10 |

![LPBF area rate at 200 W over conductivity and absorptivity](img/reach-map-200w.png)

### 3.4 Preheat counts as power, and the pool-matching preheat

In this model the pool depends only on (T_liq − T0)/(A·P). So a plate at T0 is worth
P·(T_liq − 200 °C)/(T_liq − T0) of laser power on a 200 °C plate ([`meltpool_200w.json`](out/meltpool_200w.json)):

| Plate | Equivalent power on a 200 °C plate |
|---|---|
| 300 °C | 256–272 W |
| 400 °C | 356–427 W |
| 500 °C | 580–990 W (alloys whose solidus allows it) |

The same rule gives the **pool-matching preheat**. A bead-blasted surface (A = 0.10) makes the same pool as a powder
layer (A = 0.20) on a 200 °C plate when T0* = (T_liq + 200 °C)/2. With A = 0.15 surfaces, T0* is lower:

| Alloy | T0* at A = 0.10 | T0* at A = 0.15 | Solidus | Margin at A = 0.10 |
|---|---:|---:|---:|---:|
| AlSi10Mg | 388 °C | 294 °C | 563 °C | 175 K |
| 6061 | 426 °C | 313 °C | 582 °C | 156 K |
| 7075 | 418 °C | 309 °C | 477 °C | **60 K** |
| 2024 | 419 °C | 310 °C | 502 °C | **83 K** |
| Al-Mg (5083 proxy) | 419 °C | 310 °C | 574 °C | 155 K |
| 1100 (pure Al) | 428 °C | 314 °C | 643 °C | 214 K |
| Al-Ce (estimate) | 422 °C | 311 °C | 640 °C | 218 K |
| Al-Fe (estimate) | 428 °C | 314 °C | 652 °C | 224 K |

At T0* the pool matches but cools more slowly. In Rosenthal's point-source solution Ṫ ∝ (T_liq − T0)²/(A·P), so
halving both T_liq − T0 and A·P, as T0* does, halves the cooling rate. With the 76 µm spot and constant properties the
models give 1.8× slower, and the check in §3.4a, with temperature-dependent properties, finds 3.0–3.4×. Cells then
come out 43–49 % coarser (21 % at 1.8×), from λ = 43.2·Ṫ^(−0.324) µm for LPBF Al-Si (Matyja's relation as used by Hyer
et al. 2021, from Edison's [absorptivity review](edison/absorptivity-calorimetry/answer.md)). 7075 and 2024 come
within 60–83 K of their solidus at A = 0.10, so screen them on A ≈ 0.15 surfaces near 310 °C.

### 3.4a A check with temperature-dependent properties and latent heat

[`models/fd_check.py`](models/fd_check.py) solves steady 3D conduction in the beam's frame on a graded finite-volume
grid. Conductivity and heat capacity depend on temperature, the latent heat is released over the freezing range, and
the property curves are estimates ([`out/fd_check.json`](out/fd_check.json)). Run with constant properties, it
reproduces the Eagar–Tsai pools' depth and width within 0.5 % and their length within 1.2 % (bare 6061 at 25 °C: 20.1
µm deep and 70.2 µm wide in both). Refining the grid 1.5× moves the reference pool's depth and width by under 1 % and
its length by 1.1 %. Results at 0.5 m/s with the 76 µm spot (depth / width in µm, cooling rate at the trailing
liquidus):

| Case | 6061 | 6061 Ṫ (K/s) | 1100 | 1100 Ṫ (K/s) |
|---|---:|---:|---:|---:|
| LPBF reference: powder layer (A 0.20) on a 200 °C plate, 200 W | 55.9 / 129.8 | 3.1 × 10⁶ | 48.9 / 118.5 | 4.1 × 10⁶ |
| Bead-blasted (A 0.10) at 25 °C, 200 W | 15.4 / 61.2 | 1.5 × 10⁷ | 10.1 / 49.9 | 1.4 × 10⁷ |
| Bead-blasted (A 0.10) at 200 °C, 200 W | 25.8 / 80.2 | 6.4 × 10⁶ | 20.3 / 70.3 | 9.1 × 10⁶ |
| Bead-blasted (A 0.10) at 400 °C, 200 W | 48.6 / 117.0 | 1.4 × 10⁶ | 42.6 / 107.4 | 1.9 × 10⁶ |
| Bead-blasted at 200 °C with the equivalent power (359 W for 6061, 356 W for 1100) | 50.5 / 120.7 | 3.8 × 10⁶ | 43.2 / 109.3 | 4.9 × 10⁶ |
| Pool match: bead-blasted at T0* (426 °C for 6061, 428 °C for 1100), 200 W | 53.2 / 124.7 | 0.9 × 10⁶ | 47.8 / 115.2 | 1.4 × 10⁶ |

![6061 pool cross-sections and centerline surface temperatures from the finite-volume check](img/fd-pool-sections.png)

- **Preheat still counts as power for pool size.** The pools agree within 4 % in depth for 6061 and within 1.5 % for
  1100.
- **The pool-matching preheat still matches the pool,** within 5 % (6061) and 3 % (1100).
- **It doesn't match the cooling rate.** At T0* the pool cools 3.0–3.4× slower than the LPBF reference, against 1.8×
  slower with constant properties. By λ ∝ Ṫ^(−0.324), cells come out 43–49 % coarser (21 % at 1.8×). A preheated
  remelt screens pool size and cracking trends at LPBF scale, but its cells are coarser than LPBF's.
- **Absolute pools are 5–25 % smaller** than the constant-property model's, because solid 6061 conducts better than
  the model's effective 150 W/m·K and melting absorbs latent heat. So on conduction alone the windows in §3.2 lean
  optimistic, though a 95 W build suggests the opposite at slow scans (§3.2); both are reasons to calibrate
  absorptivity on the lab's own tracks.

### 3.5 What the models leave out

The window and reach-map model uses constant properties and no latent heat (the repo's convention); §3.4a bounds what
that costs. Both models leave out Marangoni flow, evaporation and keyhole dynamics, and both treat a powder layer as a
solid surface with A = 0.20. Absorptivity is the largest unknown, and the cast-and-lase screen measures it.

## 4. Can the furnace cast the lab's aluminum alloys?

**Yes, as small charges frozen in place:** 10–20 g buttons about 20 mm across, melted under argon in a new graphite
cup that acts as the susceptor. The furnace's own cup has a cavity 14.55 mm across and 4.5 mm deep
([its SI](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/SI.tex#L84-L89)), which
holds about 2 g of Al. **No pouring and no plates:** the 35 mm tube has no room for a mold. As it stands it can only
heat and anneal aluminum. These additions let it cast:

| Need | Why | Fix | Cost |
|---|---|---|---|
| A bigger cup | The furnace's cup holds about 2 g | machine a new graphite cup from 1.25–1.5 in. rod: OD 30, ID 22 and 32 mm tall for up to 20 g of melt with a BN wash, or OD 31, ID 26 around a 25 mm alumina crucible, which holds up to 15 g with 3 mm to spare (models) | $19–30 of rod; shop time not priced |
| A crucible that molten Al doesn't attack | Al forms Al₄C₃ where it touches bare graphite (Hoseinpur et al. 2020 studied it in Si-Al melts, [doi:10.1016/j.vacuum.2019.108993](https://doi.org/10.1016/j.vacuum.2019.108993)). Molten Al reduces fused silica as soon as it melts (Marumo et al. 1977, [doi:10.1007/BF00566262](https://doi.org/10.1007/BF00566262)), so a failed crucible could crack the quartz tube | the bare cup with a dried BN wash that is recoated between melts. MTI's 25 mm, 8 ml alumina crucible inside the new cup suits slow melts only, since MTI rates it for 5 °C/min (below); a liner cast from the RTC-60 castable the furnace project already has (BOM CONS-4) wasn't checked: a web search found no datasheet for it. An alumina catch dish under the cup; a polycarbonate blast shield outside the tube | in the kit ($10.95 crucible, $182–549 shield; the dish is an estimate) |
| A thermocouple | The pyrometer starts reading near 700 °C, so it can't see Al's 477–657 °C freezing range or aging at 150–400 °C. A thermocouple's cooling curve also gives each new composition's liquidus and solidus for free. Aim the pyrometer at graphite (ε ≈ 0.8–0.9), not at the Al meniscus (ε ≈ 0.05–0.15; typical values from Edison's [casting review](edison/small-melt-casting/answer.md)) | mineral-insulated, sheathed type K or N against the crucible wall below the coil, through a KF40 feedthrough; shielded twisted-pair lead; a low-pass filter against 30–60 kHz | in the kit ($79–99 probe, $377–426 feedthrough; the filter is an estimate) |
| Melt under argon only | Model at 750 °C: in vacuum, 10 % of the Zn leaves in under 1 s and 10 % of the Mg in about 10 s (Hertz–Knudsen upper bounds). Measured: a vacuum induction furnace removed 6 % of the Zn from Al-6.3Zn at 1000 Pa and 50 % at 10 Pa at 953 K (Smalcerz et al. 2021, [doi:10.3390/ma14216641](https://doi.org/10.3390/ma14216641)). Under 1 atm argon the model's evaporation is small (about 1.3 % of the Zn and 0.05 % of the Mg per 10 min). Edison's [Mg and Zn review](edison/mg-zn-recovery/answer.md) found no measured losses for small melts under argon. It extrapolates under 1 % for Zn and 1–5 % for Mg, mostly as oxide dross, so the first casting review's 5–20 % Mg and 10–50 % Zn (unsourced) looks too high. Li does lose 15–18 % under argon at kilogram scale (Gupta et al. 2006, [doi:10.1016/j.msea.2006.01.045](https://doi.org/10.1016/j.msea.2006.01.045); Hu et al. 2022, [doi:10.3390/ma15031081](https://doi.org/10.3390/ma15031081)). Hu's 7 kg melts lost 18 % of their Li under 1 atm of argon and 56 % at 10 Pa, which is why the melt stays at 1 atm (checked against the paper) | pump and backfill while the charge is solid, then melt under gently flowing argon; never pump on a melt; add Mg and Zn last, as master alloys or wrapped in Al foil; start by overcharging Mg 3–5 %, Zn 1–2 % and Li 15–20 % of the target (that review's starting values); section buttons vertically and run ICP on the top and bottom halves, then adjust the next charge | none |
| A chill | The model's freeze in the crucible takes 53 s, a secondary dendrite arm spacing (SDAS) of about 38 µm (estimate). A copper block under the BN-washed cup freezes it in 9 s (about 21 µm), which shrinks pores, segregation and primary intermetallics. An alumina crucible insulates the charge from the block: 27 s (about 30 µm), far faster than its rated cooling | lower the BN-washed cup onto a copper block | in the kit |
| Superheat and time for master alloys | Al-Cu, Al-Si and Al-Mg dissolve at 700–750 °C; Al-10Zr, Al-Cr and Al-Fe need about 800–850 °C for 3–5 min (starting windows from Edison's casting review). Keep the liquid hold to 3–5 min and stay under about 800 °C otherwise, to limit carbide on graphite | add slow-dissolving master alloys first and Mg and Zn last; check for undissolved residue in the sections | none |

The kit comes to **$2,000–4,000**, with its safety items. From search results on 2026-12-15: fine-grain graphite rod
for the cups at $19–30, alumina crucibles for slow melts at $10.95 each (MTI), BN aerosol at $49–77 a can, an Omega
KMQXL-062U-12 thermocouple at $79–99, a KF40 thermocouple feedthrough at $377–426 (AccuGlass), a polycarbonate bench
shield at $182–549 (Ward's, Flinn) and a face shield with headgear at $64 (Uline). The FR coat (S15) and heat gloves
(S24) are parts.csv rows. The thermocouple filter, catch dish, copper chill, master alloys (quoted on request only)
and metallography consumables are estimates ([`out/costs.json`](out/costs.json)).

Commission the alloys easiest first (Edison's [casting review](edison/small-melt-casting/answer.md)): Al-Si and
hypoeutectic Al-Ce, which have no added Mg or Zn, then Al-Cu and Al-Mn-Cr-Zr, then Al-Mg-Sc-Zr, with Al-Zn-Mg-Cu
last.

**Safety.** Molten Al and water can explode as steam, even with a trace of moisture, so dry every charge, master
alloy, coating, tool and crucible in an oven first. Keep the coil's cooling-water fittings out of any spill path,
with RF power interlocked to water flow, and never use water on molten Al. Exhaust the Mg and Zn oxide fume, and
expect metal condensate in the vacuum foreline, where it can be pyrophoric. (All from the casting review.)

What the models say ([`models/furnace_casting.py`](models/furnace_casting.py),
[`models/induction_em.py`](models/induction_em.py)):

- **Coupling.** At 30–60 kHz the BN-washed cup with a 20 × 20 mm (17 g) charge couples at 31–52 % efficiency in the
  furnace's coil, and the alumina-crucible cup with 15 g at 34–56 % (42–49 % at 45 kHz for both). The graphite takes
  75–95 % of the load's power, and the generator could put 1.2–2.4 kW into the load before its 90 kvar limit. A bare
  25 mm Al disk in the same coil couples at only 10 % (200–290 W at most), so the susceptor does the heating. That is
  how the furnace already works.
- **Heat.** The BN-washed cup loses 63 W at 400 °C and 273 W at 750 °C. With 600 W absorbed, a 17 g charge starts to
  melt at 51 s, is fully molten at 68 s and reaches 750 °C at 81 s. At 300 W it reaches 750 °C at 276 s. The alumina
  crucible adds 20 g to heat: 15 g in it reaches 750 °C at 98 s on 600 W and at 363 s on 300 W.
- **The alumina crucible's rate limit.** MTI rates its crucibles (Al₂O₃ over 99.5 %) for heating and cooling at no
  more than 5 °C/min
  ([listing](https://mtixtl.com/products/cylindrical-high-purity-alumina-crucible-for-thermal-analysis), 2026-12-15).
  The model heats the crucible at 120–440 °C/min, and freezing with the power off cools it at about 60 °C/min. The
  cool-down after that runs at 70 °C/min at 400 °C and is still 9 °C/min at 100 °C, nearly twice the rating (model,
  `cool_down` in [`out/furnace_casting.json`](out/furnace_casting.json)). Held to 5 °C/min, a cast would take about 5
  h, 2.4 h each way, and would freeze through a 50 °C range in 10 min (calculation), for an SDAS near 85 µm (estimate,
  from the model's SDAS rule), at the coarse end of the casting review's range for freezing in a crucible (table
  below). So the BN-washed cup is the casting route, and the alumina crucible is for slow melts. Whether a crucible
  this thin survives faster rates is untested.
- **Skin depth** at 45 kHz is 0.47 mm in 6061 at 25 °C, 0.70 mm at 400 °C, 1.2 mm in liquid Al and 7.5 mm in graphite.

**How the routes compare** (cooling rate and SDAS ranges from Edison's casting review; they depend on geometry):

| Route | Cooling rate | SDAS | Notes |
|---|---:|---:|---|
| Freezing in the crucible, as this furnace would | 1–10 K/s | 30–100 µm | the model gives 0.9 K/s in the crucible and 5.5 K/s on the copper chill |
| Pouring into a copper chill or wedge mold | 100–500 K/s | 5–15 µm | needs a pour, which the tube can't take; a wedge gives a range of cooling rates in one casting |
| Arc melting on a water-cooled copper hearth | 10–100 K/s | 10–50 µm | no crucible, but heavy Mg and Zn loss; flip and remelt 3–5 times; the lab has no arc melter |
| Suction casting after arc melting | 60–250 K/s | 1–5 µm | 2–4 mm rods. The 1–5 µm is the arm spacing of Al₆Mn crystals in Al-Mn castings, and the cooling rates were measured on metallic glasses, so this row doesn't compare directly with the α-Al SDAS in the others |
| Melt spinning | 10⁵–10⁷ K/s | submicron | ribbons; brackets LPBF solute trapping, but they are too thin to lase |
| LPBF, for comparison | 10⁵–10⁷ K/s | 0.5–2 µm cells | Edison's casting review gives 10⁴–10⁷; its absorptivity and crack-index reviews give 10⁵–10⁷ for Al |

Short of melt spinning, no casting route reaches LPBF's cooling rate, and none needs to: the laser remelts the
surface. The casting has to be sound, homogeneous, of the right composition and fine enough that its primary
intermetallics dissolve in the laser pool. A chill helps with all four.

**What it would need to do more.**
- **Rods:** a bottom-pour crucible pushed by argon overpressure into a copper rod mold below the coil, as melt
  spinners eject their melt, would fit in the tube and give 100–500 K/s (estimate, untested).
- **Bigger charges:** a quartz tube and coil about 50–60 mm across would melt 50–100 g, still frozen in place, using
  the power the generator has to spare (estimate).
- **Plates:** a bigger chamber with a tilt-pour crucible and a mold.

## 5. The options in detail

### 5.1 Rank 1: cast-and-lase screen (issue options 1, 4 and 5)

Cast 10–20 g buttons of each composition in the furnace. Section, grind and bead-blast them to one finish. Then lase
on each button:

- single tracks at 200 W and 0.1–1.0 m/s. In the model at 200 W the 0.1 m/s tracks pass King's keyhole margin in five
  of the eight alloys (King's number 23–31 against the 22.5 margin; the threshold is about 30), and in three at the
  174 W the optics deliver (§3.2). On the hot block at T0* all eight also pass Gan's keyhole number (Ke 16–28 against
  the conduction limit of 12), and so does AlSi10Mg at 0.5 m/s (Ke 12.4). So the slow tracks show which alloys keyhole
  at 0.1 m/s;
- 5 × 5 mm pads at 50–80 µm hatch, which add the overlap and restraint a single track lacks (the crack ranking
  comes from these);
- the same at 25 °C and 200 °C, then at the pool-matching preheat on the hot block (rank 2).

Calibrate absorptivity by calorimetry on the same buttons. Then age the tracks in the furnace under argon, with the
thermocouple.

**What it tells you**
- **Solidification-crack susceptibility at LPBF cooling rates:** cracks per mm² of pad and per mm of track, ranked
  against Kou's index |dT/d(f_S^½)| from a Scheil calculation. The index can't see grain refiners (Zr, Sc, Ti, TiB₂),
  which stop cracking by making the grains equiaxed rather than by changing the freezing path (Edison's [crack-index
  review](edison/crack-indices/answer.md)). Compositions that rely on a refiner are where an experimental screen adds
  the most.
- **Melt-pool width, depth and shape** against power, speed and preheat. These calibrate absorptivity and the model
  for each alloy, so later LPBF parameters start from data.
- **Porosity type:** keyhole pores in the slow tracks, pores where a keyhole meets coarse intermetallics (below), and
  gas pores carried over from the casting.
- **Microstructure:** cell size, columnar or equiaxed grains (Zr, Sc or Ti-B refiners), and primary intermetallics,
  by SEM and EBSD.
- **Hardness:** as lased, and after direct aging in the furnace. Direct aging is how Al-Zr, Al-Sc and Al-Ce LPBF
  alloys get their strength.

**How well it predicts LPBF**
- **Crack ranking: good for solidification cracking within an alloy family.** Hyer et al. (2021,
  [doi:10.1016/j.actamat.2021.116698](https://doi.org/10.1016/j.actamat.2021.116698)) printed six Al–Si binaries (0.5,
  1, 2, 4, 12.6 and 16 % Si). Al-1Si and Al-2Si cracked, Al-0.5Si showed hairline cracks, and 4 % Si and up didn't.
  The computed Kou index was large for the first three and small for the rest, though it peaked at 0.5 % rather than
  at 1–2 %. Wimmer et al. (2023, [doi:10.1007/s40964-023-00523-7](https://doi.org/10.1007/s40964-023-00523-7)) mixed
  2, 4 and 6 wt% of fine Si powder into 7075 powder and built 5 × 5 × 0.5 mm³ cuboids on a test bench. Cracks fell as
  Si rose, and 4 wt% Si and up was crack-free. Their Kou index, taken to f_S^½ = 0.97, fell about 65 % at 2 wt% Si and
  barely moved after that, so it caught the trend but not the line between 2 and 4 % (checked against the paper). Both
  were LPBF builds, Wimmer's only 0.5 mm tall and from blended powder; neither was a remelting screen. Laser remelting
  itself has been used to screen Al-Cu 224 with TiB (Pourkhorshid et al. 2025, next bullet), Al-Ce (Roseiro et al.
  2026, [doi:10.1007/s13632-026-01350-2](https://doi.org/10.1007/s13632-026-01350-2)), Al-1.5Fe (Bertelli et al. 2011,
  [doi:10.1016/j.optlaseng.2011.01.007](https://doi.org/10.1016/j.optlaseng.2011.01.007)) and AlSi10Mg with and
  without Ni (de Moura et al. 2022, [doi:10.1007/s00170-022-09263-4](https://doi.org/10.1007/s00170-022-09263-4)).
- **This screen has a close published precedent.** Pourkhorshid et al. (2025,
  [doi:10.3390/ma18030516](https://doi.org/10.3390/ma18030516)) cast five Al-4.5Cu (224) alloys, with and without TiB
  added as Al-5Ti-1B, into 4 mm copper-mold plates. They sand-blasted and ground coupons, set them on the build plate
  of an SLM 125, and lased single tracks (370 W, 100 µm spot, 0.3–0.7 m/s) and 20-track pads (130 µm hatch). The two
  alloys without TiB cracked in every pool. In the base alloy, 0.34 % Ti stopped it. The other variant needed 0.65 %
  Ti: at about 0.3 % its single tracks showed light cracks while its pad cracked badly. Grains fell from 13–15 µm to
  5.5 and 3.2 µm (checked against the paper). They didn't print the alloys, and they name the missing powder, thermal
  cycling and layer overlap as the study's limits. It also shows that an LPBF machine will lase cast coupons set on
  its build plate.
- **Microstructure and hardness carry over, but hardness reads about 20 % low.** Ge, Calderon and Taheri-Mousavi
  (2026, [doi:10.1016/j.matdes.2026.116142](https://doi.org/10.1016/j.matdes.2026.116142); open version
  [arXiv 2407.06138](https://arxiv.org/abs/2407.06138)) induction-melted an Al-2.73Ni-3.19Zr-2.34Er alloy, rolled it
  to 2 mm sheet and laser-scanned multi-track areas on room-temperature sheet: 400 W at 0.3 m/s with a 70 µm beam, and
  350 W at 1.1 m/s with a 100 µm beam on an EOS M290. They compared these with LPBF cubes of the same alloy (350 W,
  1.1 m/s, 70 µm beam, 200 °C plate), printed from ultrasonically atomized powder, the lab's own powder route. Grain
  and phase sizes matched within 20 % at SEM and TEM scale, though the pools differed in shape. Both scanned areas
  measured about 113 HV against 142 HV for the cubes, 20 % softer, which the authors put down to thermal history and
  phase fractions. A second alloy dropped the same way. So read button hardness as a ranking, tested on two alloys so
  far, not as an LPBF value (checked against the arXiv text). Carnegie Mellon had described the button format in 2017:
  arc-melted buttons, up to 16 at a time in a printer, lased with tracks and pads
  ([CMU news](https://engineering.cmu.edu/news-events/news/2017/08/10-webler-industrial-heating.html)), with no
  comparison against printed parts reported.
- **A patent claims a similar coupon screen as a step in making powder.** US 12,422,424 B1 (Tailored Alloys LLC,
  granted 2025-09-23, [USPTO copy](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12422424)) claims
  methods of producing feedstock powder for melt-based AM. A region of a coupon of the alloy is laser-melted at one
  energy and remelted at another (claim 1), or melted over several cycles (claim 5); the melted volumes are checked
  for defects such as cracks, for changes in grains, precipitates and texture, and for hardness; and the alloy is then
  rendered into a fine-grained, homogeneous form (claim 1) or into powder (claim 5). Its dependent claims add coupons
  made by induction or arc melting (claim 7) and a second heat source to preheat the region (claim 2). Its examples
  lase arc-melted Cu-Nb-Ti and another Cu alloy on an AconityONE, and S7 tool steel, and compare the remelted
  structure with what LPBF typically gives, not with builds of the same alloys. The S7 example agrees with Del
  Guercio's lesson: hatched and remelted S7 cracked, while single lines without overlap at the lowest energy didn't.
  The claims are written as ways of making powder. Whether the lab's work falls within them is a question for BYU's
  technology transfer office, which wasn't asked (read from the patent's claims and examples).
- **Published index values for the reference alloys.** Kou (2021,
  [doi:10.3390/met11091442](https://doi.org/10.3390/met11091442)) computed his index with Pandat's PanAl database and
  Scheil, up to f_S^½ = 0.99: 6061 4,848 °C, 7075 4,152 °C, 2024 3,309 °C, 2014 2,564 °C, 2219 1,649 °C (his Figure 7,
  checked against the paper). That matches the order in which they crack in welds, and the first three all crack in
  LPBF. Thermo-Calc's TCAL6 gives 6,504 °C for 7075 (Li et al. 2020,
  [doi:10.1007/s11661-020-06073-9](https://doi.org/10.1007/s11661-020-06073-9)), so values from different databases
  can't be mixed. Hyer's index for binary Al–Si falls from 5,875 °C at 0.5 % Si through 2,292 at 1 %, 945 at 2 % and
  449 at 4 % to 95 at 10 % and 0 at the eutectic. No published values were found for AlSi10Mg, Al-Mg-Sc-Zr, Al-Ce,
  Al-Fe or Al-Mn-Cr-Zr. Across 101 published Al alloys, an unpublished 2026 validation that Edison read (no public
  copy found) scored crack or no crack at 70 % balanced accuracy with classic Scheil (thresholds 1,468–1,664 °C,
  TCAL9) and 80 % with a solute-trapping Scheil (threshold 2,212 °C). `models/kou_index.py` uses classic Scheil, so
  expect the lower figure. From Edison's [crack-index review](edison/crack-indices/answer.md).
- **A free check on the index, and why Hyer's peaked at 0.5 % Si.** [`models/kou_index.py`](models/kou_index.py)
  computes Kou's index from any tabulated Scheil curve, such as a Thermo-Calc export (the lab already runs Thermo-Calc
  on BYU's HPC, [`alloy-databases.md`](../../alloy-databases.md)). For binary Al–Si, a closed-form Scheil with a
  straight liquidus, sampled at 1 K, comes within −4 % to +20 % of Hyer's Pandat values: 5,860 against 5,875 at 0.5 %
  Si, 2,576 against 2,292 at 1 %, 1,128 against 945 at 2 %, 459 against 449 at 4 % and 91 against 95 at 10 % (model;
  `out/kou_index.json`). It also shows why Hyer's index peaked at 0.5 % while 1 % and 2 % cracked: the index is
  largest for the composition whose eutectic starts right at the cutoff. At Kou's cutoff, f_S^½ = 0.99, that is 0.42 %
  Si. At 0.97 it moves to 1.1 % and at 0.95 to 1.7 %, between the two alloys that cracked. Rapid solidification also
  traps solute, which this Scheil model leaves out. So compute the index at more than one cutoff, and let the Al–Si
  calibration buttons pick the one that fits pads made at these cooling rates.

![Kou's index for binary Al–Si against composition at three cutoffs, with Hyer's values and LPBF results](img/kou-index-cutoff.png)

- **Single tracks under-call cracking, so rank on pads.** Del Guercio et al. (2024,
  [doi:10.1007/s43939-024-00154-x](https://doi.org/10.1007/s43939-024-00154-x)) lased single tracks on 10 mm × 0.5 mm
  AA2024 disks with a 200 W laser and an 80 µm spot, close to this station's setup, though their beam was pulsed point
  by point (120 µs per point, 0.1–0.4 m/s equivalent) rather than continuous. Tracks at the two closest point spacings
  (15 and 30 µm) didn't crack, yet LPBF cubes built at 30 µm did. The trend carried over (15 µm was crack-free in
  both), but builds cracked more easily. They put it down to the far larger number of last-to-freeze regions in a
  build, any of which can crack where it meets a high-angle grain boundary. Multi-track pads on bulk 6061 did crack,
  at 15–37 cracks/mm² (Sonawane 2021, PhD thesis, [theses.fr/2021GRALI062](https://theses.fr/2021GRALI062)). So rank
  alloys on pads, read a crack-free single track as weak evidence, and expect builds to crack more than pads.
- **Melt-pool size: within about 10 %.** Bogdanova et al. (2024,
  [doi:10.3390/jmmp8010007](https://doi.org/10.3390/jmmp8010007)) lased bare, ground AlSi10Mg plates at 325–375 W and
  0.3–1.2 m/s with an 80 µm spot. Pools on an LPBF-built plate came out wider and deeper than on a gravity-cast one
  every time, by 10 % on average, and the authors concluded that cast plates will do for pool size and model checks
  (checked against the paper). NIST's AM Bench used bare plates (IN625, not Al) because their tracks match
  single-powder-layer tracks in length and cooling rate without the powder variables (Lane et al. 2020,
  [doi:10.1007/s40192-020-00169-1](https://doi.org/10.1007/s40192-020-00169-1)).
- **The lab's version would sit closer to LPBF than most published remelting.** Published laser remelting of Al cools
  at 10⁴–10⁵ K/s (de Moura 2022: 1.3–5.0 × 10⁴ K/s; Edison's [remelting review](edison/lsr-surrogate/answer.md)),
  mostly with larger spots and slower scans. The single-mode 76 µm spot at 0.5–1.0 m/s gives 0.5–18 × 10⁶ K/s, the low
  end on a 400 °C plate (model).
- **What it misses:** lack of fusion between layers, heat build-up and in-situ aging, oxide and moisture from powder,
  and liquation cracking in reheated layers. Wimmer 2023 saw signs of liquation cracking in LPBF 7075: curved crack
  flanks, with Cu, Mg, Zn and Si segregated next to them. Liquation needs a layer that the next one partly remelts,
  which a single track on a casting only roughly imitates, though Wimmer's single 7075 tracks did crack at their
  centers (checked against the paper). Pads catch some of it; rank 3 and real LPBF catch the rest.
- **The casting's own intermetallics.** An LPBF pool is liquid for about 1 ms, so coarse primary Al₃Zr, Al₃Ti, Al₆Mn
  or Al₁₃Fe₄ from a slow casting may not dissolve. Al₃Zr can dissolve at a pool's center and survive or re-form at its
  edges (Michi et al., [doi:10.1080/09506608.2021.1951580](https://doi.org/10.1080/09506608.2021.1951580)). Laser
  tracks refined Al₁₁Ce₃ in cast Al-Ce about tenfold. Atomized powder keeps Zr and Sc in solution instead. So a
  refiner that works in powder may look weaker on a button (from Edison's
  [casting review](edison/small-melt-casting/answer.md)). Coarse intermetallics also make pores: Guo et al. (2026,
  [doi:10.1016/j.addma.2026.105229](https://doi.org/10.1016/j.addma.2026.105229)) watched single tracks on an as-cast
  Al-Ni-Ce-Mn-Fe alloy and on rolled 6061 with synchrotron X-rays. Where the keyhole met the casting's large columnar
  intermetallics it made a new kind of pore, and the effect faded over the first layers as the structure homogenized
  (from the abstract). Chill the castings, read cracks and microstructure only from tracks and pads in conduction
  mode, count pores at intermetallics apart from the rest, and check at least one composition against powder LPBF.

**Hardware beyond what the lab owns**

| Item | Cost | Basis |
|---|---|---|
| 200 W laser station: L1b laser, L3 scan head, L4 lens, L5b RTC4 card, supplies and cables, L8 window, L9 power check, L10 chiller, PC and Pi I/O, E1 box, S1/S5/S6 interlocks, 3 pairs of S2 eyewear, labels, G1–G4 argon and HEPA, a button fixture | **$10,500–15,500** | parts.csv rows; $2,500–5,500 of it is the rows' own estimates (chiller, PC, safety relay, argon, cables) |
| Furnace casting kit: graphite for new cups, crucibles, BN, thermocouple, feedthrough and filter, Cu chill, catch dish, blast shield, face shield, FR coat (S15), heat gloves (S24), master alloys, metallography consumables | **$2,000–4,000** | search-result prices for the graphite, crucibles, BN, thermocouple, feedthrough, shields; parts.csv for S15 and S24; estimates for the rest (§4) |
| Characterization: SEM/EBSD, microhardness, ICP-MS | facility fees | BYU shared facilities; ICP-MS $35/h for BYU users; a polishing lab and a micro-hardness indenter listed in the lab's proposal (§2.4); the rest not priced |

**Safety**
- **Laser:** the Class 4 beam stays inside a Class 1 box with an interlocked lid (E1, S1, S5), as in the fast-track
  [safety kit](../fast-track/day0/safety-equipment.md), with LG1 eyewear for alignment and the LSO's approval first.
  Aluminum absorbs only 5–20 % of the beam (§3) and reflects the rest, and light that comes back up the beam path can
  damage the fiber laser itself. The lab's [back-reflection study](../analysis/optics/back-reflection/README.md)
  (#454) found that at 400 W a polished plate square to the beam sends 309–357 W back into the lens. At the nearest
  scanned point, a ground or as-machined face puts about 0.2–2 W into the fiber's core and a bead-blasted one about
  0.04 W, and even a smooth conduction-mode pool may return up to 0.2–2 W (its upper-bound estimate). So bead-blast
  every button face and calorimetry disk, never lase a ground or polished face, tilt only in the directions that study
  gives, check the laser's back-reflection status bit before arming, and start each test with 50 W lines, never
  parking the beam.
- **Fume:** remelting Al, Mg and Zn makes a fine condensate. Run argon cover (G1–G3) and exhaust through the HEPA
  (G4).
- **Molten aluminum (furnace):** molten Al that meets water can explode as steam. Dry and preheat charges, tools and
  crucibles. Never quench an open melt in water. Melt under argon only. Wear a face shield, the FR coat (S15) and
  heat gloves (S24). The furnace's 0.5 psi relief valve stays in line.
- **Powder: none.** Not handling powder is this option's biggest safety advantage.

**Time to a first result**
- Furnace buttons: 1–2 weeks after the kit arrives (estimate).
- First tracks: when the laser chain is installed and approved. FT-0, which has the same chain plus a heated plate
  and spreader, lays first tracks at 2.4–6.9 weeks ([`fast-track/README.md`](../fast-track/README.md)). The station
  should take about as long (estimate).
- First ranked compositions: 2–4 weeks after first light (estimate).

**Repo results it reuses:** [`process_model.py`](../fast-track/analysis/configurations/process_model.py) and
[`meltpool.py`](../fast-track/process/meltpool.py) with the AlSi10Mg absorptivity fit; the commissioning ladder in
[`process/README.md`](../fast-track/process/README.md) §2 (rung 1 is bare 6061); the spot from
[`lasers.py`](../fast-track/analysis/configurations/lasers.py) and [`analysis/optics/`](../analysis/optics/);
[`parts.csv`](../fast-track/parts.csv); the [day-0 safety kit](../fast-track/day0/README.md); the
[execution plan](../fast-track/execution-plan.md).

### 5.2 Rank 2: hot-block preheat to 300–450 °C (issue option 2, resistive)

**What it tells you.** At the pool-matching preheat (§3.4), a 200 W bead-blasted pool is the size of an LPBF pool in
a powder layer on a 200 °C plate. Preheat itself is also a crack remedy worth screening:
- Uddin et al. (2018, [doi:10.1016/j.addma.2018.05.047](https://doi.org/10.1016/j.addma.2018.05.047)) printed 6061
  crack-free at 500 °C, with an induction-heated platform.
- Riener et al. (2022, [doi:10.1007/s00170-022-08673-8](https://doi.org/10.1007/s00170-022-08673-8)) saw 6182's
  cracks fall at 400 °C, and the parts were crack-free at 500 °C.
- Velikajne et al. (2026, [doi:10.3390/ma19050970](https://doi.org/10.3390/ma19050970)) still saw 7075 crack at
  100–400 °C. 100 and 200 °C didn't lower the crack density, and at 400 °C the cracks turned into columnar networks.
  It lost about 1 wt% Zn and 0.3 wt% Mg at every preheat (checked against the paper).

**How well it predicts LPBF.** Good for pool size (within 5 % in §3.4a), and for how cracking changes with
preheat. At the matching preheat it cools 3–3.4× slower than LPBF, so cells come out 43–49 % coarser (§3.4a).
Preheat also overages the material: AlSi10Mg is already overaged as built on a 160 °C platform (Casati et al. 2018,
[doi:10.3390/met8110954](https://doi.org/10.3390/met8110954)). Preheating to 250 °C removed distortion in AlSi10Mg
(Buchbinder et al., J. Laser Appl. 2014, [doi:10.2351/1.4828755](https://doi.org/10.2351/1.4828755)).

**Hardware.** **$740–1,500**: the H2 controller (PID, SSR and an independent limit, $420–650), H3 thermocouples, H4b
ceramic standoffs, four 3/8 in. cartridge heaters ($28–101 each in search results: Tempco at Zoro, Omega's CIR line;
check the sheath rating for 450–500 °C) and a drilled block (estimate). FT-0's own heated plate is built for 200 °C
and its block cuts out at 240 °C ([`heat.md`](../heat.md)), so 300–450 °C needs this separate block. At 450 °C a 60 ×
60 × 20 mm block loses about 60 W with a bright surface and about 190 W oxidized, by radiation and natural convection,
which brackets the priced stainless or copper block. Four standoffs add about 60 W if they are alumina and about 10 W
if steatite; the glass-mica rod priced for them (H4b) should conduct less than either (estimate). Even the worst case
is well within four cartridges (estimates: ε 0.1 or 0.8, h ≈ 8 W/m²·K).

**Safety.** Hot surfaces (S24 gloves, hot-surface labels), the independent limit controller, argon cover against
oxidation, and ceramic standoffs to keep heat off the box's seals.

**Time.** 1–2 weeks after the station (estimate).

**Reuses:** [`heat.md`](../heat.md), parts.csv rows H1–H5, [`preheat_500.py`](../preheat_500.py)'s vapor pressures
and solidus checks, and this folder's [`plate_thermal.py`](models/plate_thermal.py) for sizing.

### 5.3 Rank 3: thin powder layers on hot buttons of the same composition (issue option 3)

**What it tells you.** Powder absorptivity (about twice a bare surface's, Trapp 2017), single-layer consolidation,
balling, denudation and spatter, and cracking in a layer made from powder. Spread a 30–60 µm layer (estimate: one to
two LPBF layers) of prealloyed atomizer powder on a cast button of the same composition, so the remelted layer keeps
the intended composition.

**What it can't tell you.** Anything about layer stacking: interlayer lack of fusion, accumulated keyhole porosity,
residual stress, heat build-up, density of a real part. Hand-spread layers can vary by ±10–20 µm or more (an uncited
estimate in Edison's [thin-layer review](edison/preplaced-thin-layers/answer.md)). On a substrate of another
composition, the first layer is 67–86 % substrate, and it takes 10–30 layers to reach 98 % of the powder's composition
(Böhm et al. 2020, [doi:10.3390/met10091222](https://doi.org/10.3390/met10091222)). Blends have worked in multilayer
builds, where each layer is remelted several times: fine Si mixed into 7075 gave crack-free cuboids at 4 wt% Si and up
(Wimmer 2023), and blended Al and Si came within 0.4 percentage points of prealloyed AlSi40's density. Ni, though,
formed Al₃Ni lumps, and Zr and Ti particles up to 80 µm stayed unmelted (Edison's
[thin-layer review](edison/preplaced-thin-layers/answer.md)). A single layer gets one melt pass, so a blended pad
mixes less than a build would (estimate). Use prealloyed atomizer powder for new compositions, and try a blend only
for Si or Cu, which worked in builds.

**Hardware.** **$2,500–6,000**: the powder items in parts.csv (S13–S21: respirator, FR coat, grounding, non-sparking
tools, spill kit, a vacuum listed for combustible metal dust, sealed storage) and a doctor blade with shims ($50–150,
estimate). The vacuum (S20) is $0 if the room's air-powered vacuum is listed for metal dust and about $3,000 if not.
The lab's 250 g of AlSi10Mg covers the reference runs. New compositions wait on the atomizer making usable Al powder,
for which no date was found: the lab's TMS 2027 abstract plans dozens of runs across its 15-element palette
([abstract](../../tms-2027-ultrasonic-atomization-abstract.md)). A layer on a 20 mm button takes well under 1 g
(estimate), so quantity isn't the limit; powder quality is.

**Safety.** Combustible metal powder under NFPA 660 and 484: grounding and bonding, non-sparking tools, a Class D
agent, sealed storage, no dry sweeping. A laser on powder also throws spatter and condensate.

**Time.** 2–4 weeks after the station (estimate); powder supply sets the date.

**Reuses:** FT-0's hand-spread layer and 48 mm spreader bar ([`fast-track/README.md`](../fast-track/README.md)), the
safety kit's powder items, and the A = 0.20 powder fit.

### 5.4 Rank 4: induction preheat under the laser (issue option 2, induction)

**The physics works.** The models ([`induction_em.py`](models/induction_em.py),
[`plate_thermal.py`](models/plate_thermal.py)):
- A 4-turn pancake coil 3 mm under a 50 × 6 mm 6061 plate couples at 32 % (25 °C) to 41–42 % (400–500 °C) at
  45 kHz, with L ≈ 0.30 µH. It could put 1.9–2.5 kW into the plate before the generator hits its 6 kW limit, if it
  could be tuned (problem 2 below).
- Holding 400 °C takes 33–35 W into the plate. Under a laser plan of 80 W absorbed (25 tracks, 9 pads, then 10 passes
  over one pad; 80 W is 0.4 of 200 W, an upper bound, since bare Al absorbs about 0.05–0.20, §3.2a), the thermocouple
  stays within 398.8–405.8 °C and the generator averages 23–25 W into the plate. The center of the top surface peaks
  at 447 °C during the repeated passes.
- Heat concentrates at the plate's rim (the edge effect), as the profile shows.

![Induction-held plate temperature and power under the laser plan](img/induction-plate-hold.png)

![Radial induction power profile in the plate](img/induction-radial-profile.png)

**The practical problems:**
1. **Too little power.** 23–35 W is 1–2 % of what the generator can put into the plate (model). Whether the Power Cube
   regulates that low is unknown. Model case B, with a 123 W floor cycled on and off over 1 s, held the plate just as
   well, so slow on-off cycling is a fallback.
2. **Tuning.** The head's capacitors set the resonant frequency, f = 1/(2π√(LC)), and the generator follows it within
   30–60 kHz. The furnace coil models at 2.0 µH and the 4-turn pancake at 0.30 µH, so on the same capacitors the
   pancake would run 2.6× higher, at 78–156 kHz. That is out of band wherever the furnace coil sits in it. To stay at
   or under 60 kHz a coil needs 0.5–2.0 µH, depending on where the furnace coil runs. A second layer of 4 turns under
   the first (8 turns, 1.13 µH) would run at 40 kHz if the furnace coil runs at 30 kHz, and at 60.2 kHz, just past the
   band's top, if it runs at 45 kHz (staying in band would take 1.14 µH). It couples better too, 46 % at 400 °C, and
   the 90 kvar limit still allows 2.1 kW into the plate (model, [`out/induction_em.json`](out/induction_em.json)
   `tuning`). The furnace coil's frequency isn't recorded (the furnace paper's
   [plan](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/PLAN.md?plain=1#L274)
   still lists measuring it as a to-do), so read it off the generator with the crucible in before winding a coil.
3. **EMI** at 30–60 kHz on the galvo drive, the thermocouples and the Pi I/O.
4. **Laser safety.** The coil and its leads have to sit inside the Class 1 box.

**The variant: lase inside the furnace.** Put the sample on the graphite susceptor in the furnace's own coil and
scan through the top window. The geometry fits: a ±12.5 mm field clears the 35 mm tube by 5 mm, and the beam is
4.2 mm in radius at the window ([`furnace_casting.py`](models/furnace_casting.py)). But quartz passes 1070 nm, so
scattered light leaves the tube sideways. The tube needs a laser-opaque sleeve that doesn't conduct (a metal one
would heat in the coil), and the furnace needs a scan-head mount and an interlock. A bare Al sample couples poorly in
the solenoid (10 %), so it would sit on the susceptor.

**How well it predicts LPBF:** as rank 2. A plate at a given temperature gives the same pool, cooling rate and
overaging whatever heats it, so induction adds only speed, and reach above 500 °C. Utah's Aconity MIDI heats its
platform by induction (§5.6), so the lab's later builds there would use the same kind of heating.

**Published systems.** Uddin 2018 preheated 6061 to 500 °C with an induction heater (per Edison's
[preheat review](edison/preheat-induction/answer.md)). Politecnico di Milano's induction-heated LPBF (Caprio et al.
2020, [doi:10.1088/2515-7647/ab7080](https://doi.org/10.1088/2515-7647/ab7080)) was built for TiAl, not Al: a
carbon-steel susceptor heated to 800 °C with a 960 W, roughly 100 kHz driver.

**Hardware:** **$1,500–4,000**: a 2.3 µm pyrometer from about $1,000 (Optris CTlaser 3M at Instrumart), plus
estimates for the coil, EMI parts, a sleeve and a mount. **Safety:** everything in rank 1, plus RF exposure near the
coil, stray metal heating near it, and laser light through quartz. **Time:** 4–8 weeks after the station (estimate).
**Reuses:** the furnace's generator, heating head and chiller; this folder's
[`induction_em.py`](models/induction_em.py) and [`plate_thermal.py`](models/plate_thermal.py) for the coil and the
control loop; FT-0's box, interlocks and eyewear.

**Verdict.** Worth it only above 500 °C, which Al doesn't need, or for very fast heating. Otherwise the hot block
wins.

### 5.5 The procurement path: 200 W now, 400–500 W later

- **First, phone OCO.** The 400 W L1 that FT-0 and FT-1 were drawn around was still listed on OCO Industrial's store
  at about $2,000, "1 in stock · ready to ship", with a 30-day guarantee, at 06:11 UTC on 2026-12-15
  ([read through a lab Pi](sourcing/2026-12-15-oco-l1-store.md), as the 2026-12-11
  [sourcing note](../fast-track/sourcing/2026-12-11-laser-and-used-parts.md) was). With freight that's about $2,500
  (parts.csv L1), the price of L1b. Its first eBay listing ended on 2026-12-06, but OCO relisted the same unit (serial
  15012220) with "30-Day Returns", as the [used-laser search](../pareto/process/used-lasers/README.md) (#449) read at
  04:12 UTC on 2026-12-15. Its label reads 200–240 V, so it needs a two-pole 208/240 V circuit (circuit A in
  [`control/README.md`](../fast-track/control/README.md)). The used-laser search found that the two-pole breaker it
  planned on is also planned for the atomizer's heat exchanger, and Facilities is being asked whether CB 154 has a
  free one. Confirm by phone, and buy L1b only if L1 is gone.
- **What 400 W opens.** The same window search (76 µm spot, 30 µm layers) opens all eight alloys on a 25 °C plate at
  powder absorptivity 0.20, at 73–85 mm²/s, where 200 W opens four (AlSi10Mg, 7075, 2024 and Al-Mg) at 31–54 mm²/s. At
  0.15 it opens seven of eight, all but pure Al, where 200 W opens only AlSi10Mg. On a 200 °C plate it opens all eight
  either way, at 78–126 mm²/s. At 0.20, seven of its eight best points stop at the keyhole margin and the scan head's
  1.25 m/s, at 260–390 W, so the head, not the laser, sets the rate
  ([`out/windows_200_vs_400.csv`](out/windows_200_vs_400.csv); `python models/meltpool_200w.py compare400`). After the
  optics' losses (0.870 as drawn, §3.2), 400 W still opens all eight on a 25 °C plate at 0.20, at 52–85 mm²/s, and six
  at 0.15, where 200 W opens two (AlSi10Mg and Al-Mg) and none. With 20 µm layers 400 W opens all eight in every case
  (51–140 mm²/s), and 200 W six and three ([`out/windows_delivered.csv`](out/windows_delivered.csv)). Turned down, it
  runs every test in this README.
- **Safety and time.** The same Class 4 controls as at 200 W: the enclosure, window and interlocks in
  [`day0/`](../fast-track/day0/README.md) were specified for L1's 400 W. A polished plate square to the beam at 400 W
  sends 309–357 W back into the lens, and the fiber laser is what's at risk, so bead-blast every target and follow the
  back-reflection study's tilt rules (§5.1). First results come as fast as rank 1's, since only the laser changes.
- In the model, a 400 W laser on a 200 °C plate makes the same pool as 200 W on a plate at (T_liq + 200 °C)/2, about
  390–430 °C, and §3.4a confirms it within 5 % with temperature-dependent properties. So what the screen learns
  about pool size on the hot block carries over to a 400 W machine. Cooling rates don't carry over: the 400 W pool
  on a 200 °C plate cools about 3× faster.
- If L1 is gone, the next 400 W unit costs $4,000–4,500 (L1d, the same model). 500 W costs $1,500–2,000 for a
  water-cooled unit with no returns (L1g), or $7,000–7,500 air-cooled (L1e) ([`parts.csv`](../fast-track/parts.csv)).
- Everything in the station except the laser (head, lens, card, box, interlocks, eyewear, chiller) is FT-0's, and
  the 200 W laser can stay on as the screening station.

### 5.6 Options set aside, and an outside machine

- **LPBF of new compositions at 200 W on a 25 °C plate:** with FT-0's hand-spread 30 µm layers the windows are closed
  or thin with the model's margin, and without it there is no room for a new composition's unknown absorptivity.
  Layers of 20 and 15 µm reopen six or seven of the eight at the 174 W the optics deliver, but need FT-1's recoater
  (§3.2).
- **Blends of elemental powders meant to alloy in a single layer:** one pass mixes them less than a build would, and
  Ni, Zr and Ti stayed in lumps even in builds. Si and Cu blends are worth a try (§5.3).
- **Lasing buttons on someone else's LPBF machine.** The nearest open-architecture machine found is the University of
  Utah's Aconity MIDI in the Merrill Engineering Building: 400 W, a Ø170 × 200 mm build space, 10 µm minimum layers,
  an induction heater that preheats the platform to 1200 °C, and aluminum allowed
  ([Utah Aerospace Hub](https://aerospace.research.utah.edu/?p=67)). Its service page posts $120/h depending on
  material, and puts university students, staff and faculty first ([mep.utah.edu](https://mep.utah.edu/?p=4443)). The
  lab already has a way in: its TMS 2027 abstract plans a single-track-to-tensile-bar campaign on this machine with
  University of Utah Mechanical Engineering collaborators
  ([abstract](../../tms-2027-lpbf-process-parameter-optimization-abstract.md)). A powder build there needs about a 1
  kg hopper fill ([desktop-lpbf §2.2](../README.md#22-commercial-desktop-and-research-grade-machines), from byu-vcl
  issue 77), so each new composition would need a kilogram of atomized powder, while a cast button needs 10–20 g. A
  day of lasing would be about $1,000 at the posted rate (estimate), against $10,500–15,500 for the station. It would
  give 400 W tracks on preheated buttons, which is what the screen tries to imitate at 200 W, and it could print the
  passing compositions once there is a kilogram of powder. Whether the collaborators would lase loose cast buttons,
  and at what rate, wasn't asked. So it is a first round or a check on the 200 W results, not a replacement for a
  station the lab controls. **Time:** a first day as soon as the collaborators agree and buttons are cast, since
  nothing has to be built (estimate). **Safety:** Utah's machine, enclosure and rules; the lab sends only solid
  buttons. **Reuses:** the cast buttons, the Kou index and calibration series (§6), and the 400 W window model
  (`python models/meltpool_200w.py compare400`) for picking its parameters.
- **BYU's own Concept Laser M2.** BYU's metal-AM lab runs aluminum on a Concept Laser M2
  ([`safety.md`](../safety.md)), and the fast-track plan already means to ask it about a reduced-build-volume insert
  ([`fast-track/README.md`](../fast-track/README.md), route G). The same conversation could ask whether it would lase
  cast buttons set on its build plate, as Pourkhorshid et al. did on an SLM 125 (§5.1). It is a closed commercial
  machine, so it would give its own parameters on the lab's buttons, without the station's control or in-situ data.
  Its laser power and the lab's rules weren't checked.

## 6. One-page plan for the best option: the cast-and-lase screen

**Goal.** Rank new Al compositions for LPBF by cracking, pool shape, porosity, microstructure and hardness at 0.5–18 ×
10⁶ K/s (models, tracks at 0.5–1.0 m/s). Use 10–20 g furnace-cast buttons and a 200 W laser, before a full LPBF
machine exists.

**Prove it first.** Before ranking new alloys, the screen has to reproduce what LPBF is known to do: AlSi10Mg
crack-free, and 6061 and 7075 cracking on a cold plate (Uddin 2018; Velikajne 2026). Hyer's Al–Si binaries make a
ready calibration series: in LPBF, Al-1Si and Al-2Si cracked, Al-0.5Si showed hairline cracks, and Al-4Si and
Al-12.6Si didn't (Hyer 2021). They are the easiest alloys to cast (no Mg or Zn), from an Al-20Si master alloy
diluted with 1100, as Hyer made their powders. If the pads can't reproduce these, add thin layers (rank 3) before
trusting the screen.

| Weeks (estimate) | Furnace | Laser station | Decision |
|---|---|---|---|
| 0–2 | Buy the casting kit and machine the new graphite cups, as the furnace's own cup was machined in-house. Write the melting procedure (argon only, dry tools, chill). Cast references from bar or ingot, easiest first as §4 orders them: 1100 and Hyer's Al-0.5Si, Al-1Si, Al-2Si, Al-4Si and Al-12.6Si (from an Al-20Si master alloy and 1100), then AlSi10Mg and 6061, with 7075 last. Section them; ICP-MS and porosity | Phone OCO; order L1 (400 W, on a two-pole 208/240 V circuit) or, if it's gone, L1b, and the rest of the station; ask IPG to confirm the laser's back-reflection protection by serial number (#454); start the LSO steps in [`day0/`](../fast-track/day0/README.md) | Compositions within tolerance? Pores under 1 % (target)? |
| 2–6 | Cast the first new compositions (Al-Zr, Al-Mn-Cr-Zr, Al-Ce, lean Al-Mg-Si), two buttons each. Record a thermocouple cooling curve for each | Laser checks (power with L9, focus ladder on bead-blasted 6061 tilted as the back-reflection study says, rung 1); build the hot block | Laser passes its checks inside the return window? |
| 4–8 | Age the reference tracks in the furnace: 150–400 °C, thermocouple control | Reference matrix: tracks at 0.1–1.0 m/s and 5 × 5 mm pads at 25 °C, 200 °C and T0*. Calorimetric absorptivity on each button | Does the screen reproduce the known LPBF ranking? Measured A against the model? |
| 8–12 | Cast the next round from what the first one ranks | Matrix on 6–10 new compositions; SEM/EBSD and microhardness at BYU | Pick 2–3 compositions for atomizing and LPBF at 400–500 W |

**Per button:**
- ICP samples from the top and bottom halves of a vertical section, 0.1–1 g each (Edison's
  [Mg and Zn review](edison/mg-zn-recovery/answer.md));
- a ground and bead-blasted face with 9 single tracks (0.1, 0.5 and 1.0 m/s at each of 3 plate temperatures; the 0.1
  m/s ones at T0* (and at 25 and 200 °C in the alloys past King's margin, §5.1), and AlSi10Mg's 0.5 m/s ones at T0*,
  are past the model's keyhole limits and are read for keyhole pores, not cracks) and 3 pads. Give each plate
  temperature its own slice of the button, or its own button: heating a face to 200 °C or T0* would age the tracks
  already made on it at 25 °C;
- a 10 mm disk 0.5–0.6 mm thick for calorimetry, sliced from the button and bead-blasted like its face. Use Trapp's
  method as Edison's [absorptivity review](edison/absorptivity-calorimetry/answer.md) lays it out: a porous alumina
  holder, two 76 µm type K thermocouples on the back, a 5–6 mm track, and A = m∫c_p dT/(P·L/v) with a
  back-extrapolated temperature. It had about 8 % uncertainty, measured on pure copper rather than aluminum (Gargalis
  et al. 2021, [doi:10.1016/j.jmatprotec.2021.117130](https://doi.org/10.1016/j.jmatprotec.2021.117130)). At 200 W,
  0.5 m/s and A = 0.10, one track puts in A·P·L/v ≈ 0.22 J and warms a 0.12 g disk by about 2 K (calculation);
- then section across the tracks and pads: width, depth, cracks per mm of track and per mm² of pad (five sections with
  five 1 mm lines each, as Hyer et al. 2021 counted), pores (keyhole, at intermetallics, and gas, counted apart), cell
  size, and HV0.05 as lased and aged;
- its Kou index, from a Thermo-Calc Scheil curve run through [`models/kou_index.py`](models/kou_index.py) at cutoffs
  of 0.95, 0.97 and 0.99. The Al–Si calibration buttons decide which cutoff to rank by.

**Budget.** About $12,500–19,500 (station plus casting kit; parts.csv rows, search-result prices and estimates).
Add the hot block, $740–1,500, from week 2.

**Throughput (estimate).** About two compositions a week for one half-time student once the steps are routine, at
20–40 g of metal each (two buttons). A cast takes about 45 min to 3.5 h, mostly pumping, which can run while the
student polishes: the furnace's anneal logs record pump-downs of 20 min or less before an argon backfill in three runs
and 55 min to 2.7 h in three others (IFrun055–IFrun060;
[IFrun060](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/docs/data_log/IFrun041-060/IFrun060_Ni4N5_056,057_1200C_12h.txt),
[IFrun059](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/docs/data_log/IFrun041-060/IFrun059_Ni4N5_053,054_1200C_12h.txt)).
The rest is short in the model: 1.4–4.6 min to reach 750 °C at 600–300 W absorbed, the 3–5 min hold, 9 s to freeze on
the chill, and about 11 min for the model's 17 g charge to cool to 100 °C without the chill
([`out/furnace_casting.json`](out/furnace_casting.json)). Sectioning, blasting, lasing at three plate temperatures,
calorimetry and metallography add about a day per composition when samples are batched. A build on Utah's machine
would need about 1 kg of powder per composition instead (§5.6).

**Who.** One student half time, plus BYU shop time (EB 117) for the fixture and the hot block, and time to machine the
graphite cups (estimate).

**What could go wrong.**
- The used laser fails its checks: L1 comes with OCO's 30-day guarantee and L1b with 30-day returns.
- Absorptivity varies from button to button: fix the blasting recipe and measure A on every button.
- Grain refiners don't dissolve in the casting, or their coarse primaries survive the laser: raise the superheat
  within the casting review's windows, chill, and compare one composition with powder LPBF.
- Liquation cracking is invisible to first-pass tracks: use pads and, later, rank 3.
- Mg or Zn comes out off target: overcharge as in §4, and correct each charge from the last button's ICP.
- A patent claims a route from a coupon screen to powder (US 12,422,424 B1, §5.1): ask BYU's technology transfer
  office before atomizing a composition the screen picked.

## 7. Models

| File | What it settles | Outputs | Checks |
|---|---|---|---|
| [`models/meltpool_200w.py`](models/meltpool_200w.py) | Pools, cooling rates, LPBF windows and the reach map at 200 W | `out/tracks_200w.csv`, `windows_200w.csv`, `reach_map_200w.json`, `meltpool_200w.json`; `windows_200_vs_400.csv` (`compare400` mode, the same search at 400 W); `trapp_onset.json` (`trapp` mode); `windows_delivered.csv` (`delivered` mode, the compare400 search at the power the optics deliver, with 30, 20 and 15 µm layers); `windows_margins.csv`, `kempen_check.json` and `martucci_check.json` (`margins` mode: the windows with and without the margin, Kempen 2011's 200 W sets and Martucci 2022's 95 W ones) | Rosenthal within about 10 % of the Eagar–Tsai cooling rate where pools are at least three spot radii long; bare 6061 against the commissioning ladder and Sonawane 2021; the melting onset against Trapp 2017 (§3.1); Kempen 2011's 99 % dense 200 W sets at Tang's limit, and Martucci 2022's dense 95 W sets past it (§3.2) |
| [`models/induction_em.py`](models/induction_em.py) | Axisymmetric eddy-current model: coupling, coil inductance and generator limits for a pancake coil under a plate and for the furnace coil with a BN-washed graphite cup or an alumina crucible in a graphite cup, at 30, 45 and 60 kHz; whether a pancake coil tunes on the same head | `out/induction_em.json`, `induction_em_profiles.npz` | Fitted decay 0.4717 mm against the skin-depth formula's 0.4745 mm; halving the mesh changes plate power by 0.9 %; reflected and volume resistance agree (0.0030045 against 0.0030041 Ω) |
| [`models/plate_thermal.py`](models/plate_thermal.py) | 3D implicit plate model with PI control: does induction hold 400 °C under the laser? | `out/plate_thermal.json`, `plate_thermal_traces.npz` | Hold power against radiation and convection losses by hand; time-step and floor cases |
| [`models/furnace_casting.py`](models/furnace_casting.py) | Lumped melt, freeze, cool-down and evaporation for the two new cups (the furnace's own holds about 2 g); whether a laser fits down the tube | `out/furnace_casting.json` | Losses against heat-up power; vapor pressures from [`preheat_500.py`](../preheat_500.py) |
| [`models/fd_check.py`](models/fd_check.py) | Steady 3D finite-volume conduction with temperature-dependent properties and latent heat: do the preheat and pool-matching rules hold? | `out/fd_check.json`; `out/fd_sections.npz` (`sections` mode) | Constant-property runs match Eagar–Tsai's depth and width within 0.5 % (length 1.2 %); 1.5× grid moves depth and width by under 1 % (length 1.1 %); every case converged to 0.05 K |
| [`models/kou_index.py`](models/kou_index.py) | Kou's crack index from any Scheil curve (a Thermo-Calc or Pandat export); a closed-form check on binary Al–Si, and where the index peaks for each cutoff | `out/kou_index.json` | Within −4 % to +20 % of Hyer's Pandat values at seven Al–Si compositions; 1 K sampling within 1.4 % of the closed form; a 1.56 wt% instead of 1.65 wt% solubility moves the index by up to 2 % |
| [`models/costs.py`](models/costs.py) | Option costs from parts.csv rows, search-result prices and labeled estimates | `out/costs.json` | Every line keeps its basis and URL |
| [`models/plots.py`](models/plots.py) | The six figures | `img/*.png` | Viewed; palette from the dataviz rules (three-slot set validated, with direct labels for the contrast warning) |

Run from this folder with Python 3 and numpy, scipy, pandas and matplotlib: `python models/meltpool_200w.py` (about 90
s cold), and its `compare400` (about 15 s), `delivered` (about 15 s), `margins` (about 17 s) and `trapp` (1 s) modes,
`python models/induction_em.py` (about 30 s), `python models/plate_thermal.py` (about 4 min), `python
models/fd_check.py` (about 7 min) and `python models/fd_check.py sections` (40 s), `python models/furnace_casting.py`,
`python models/costs.py`, `python models/kou_index.py`, then `python models/plots.py`. Every model was rerun at the
end of the session, the melt-pool model from an empty cache. The melt-pool, casting, cost and Kou-index outputs came
back byte-identical. The induction, plate and finite-volume outputs differ only in their recorded run times and by at
most 2 parts in 10⁷ (solver rounding), so no number here changes.

## 8. Literature

Edison runs (LITERATURE_HIGH) are in [`edison/`](edison/), each with its query, answer, artifacts and references.
[`edison/README.md`](edison/README.md) indexes them and lists the corrections:

| Run | Topic |
|---|---|
| [`lsr-surrogate`](edison/lsr-surrogate/answer.md) | Laser surface remelting of cast Al as an LPBF screen, and how well it predicted LPBF |
| [`preheat-induction`](edison/preheat-induction/answer.md) | What preheat does for Al LPBF, induction-heated systems, LPBF of Al at 200 W or less |
| [`preplaced-thin-layers`](edison/preplaced-thin-layers/answer.md) | Pre-placed powder layers and single- and few-layer pads |
| [`small-melt-casting`](edison/small-melt-casting/answer.md) | Melting and casting 10–30 g Al buttons in this furnace: crucibles, losses, casting routes, intermetallics, temperature measurement, safety |
| [`absorptivity-calorimetry`](edison/absorptivity-calorimetry/answer.md) | Al absorptivity at 1070 nm by calorimetry, melt-pool scaling, keyhole thresholds, cell spacing, a calorimetry protocol |
| [`crack-indices`](edison/crack-indices/answer.md) | Published Kou-index, CSC and freezing-range values for reference Al alloys; how well they ranked LPBF cracking; crack metrics from single tracks and pads; additions that stop cracking |
| [`mg-zn-recovery`](edison/mg-zn-recovery/answer.md) | Measured Mg, Zn and Li losses in small melts under argon and vacuum, starting overcharges, and composition checks for 10–30 g buttons |
| [`low-power-thin-layers`](edison/low-power-thin-layers/answer.md) | Al LPBF at 200 W or less with 15–25 µm layers, the minimum power against layer thickness, how evenly recoaters lay thin Al layers, and the same alloy at 200 W and 400 W |

**Corrections to the round-1 queries:** they said the lab "has" a 200 W laser and a gas atomizer that makes 0.5–2 kg
batches. It owns no laser yet, and its atomizer is the AMAZEMET rePOWDER ultrasonic unit. Neither error changes what
the answers found in the literature.

**Checks:** all 30 DOIs cited here resolve at doi.org, and their Crossref titles match what they are cited for. That
check found that Caprio 2020 is about TiAl, Lane 2020 about IN625, and Hoseinpur 2020 about Si-Al melts at 1500 °C,
and this README says so. Most of the papers' own numbers are as Edison extracted them. Ten were checked against the
open-access papers: Kou 2021's index values (his Figure 7), Del Guercio 2024's setup and crack results (its text and
Table 1), Bogdanova 2024's comparison of cast and LPBF-built plates, Pourkhorshid 2025's remelting screen, Hu 2022's
Li losses, Velikajne 2026's 7075 preheat results, Casati 2018's overaging on a hot platform, Wimmer 2023's 7075+Si
builds, Boley 2016's powder absorptivity (its accepted manuscript) and Martucci 2022's 95 W Scalmalloy builds (its PMC
copy). They held, with four corrections. Two were slips in this README: Del Guercio's beam was pulsed, which Edison
had right, and Wimmer's builds were 0.5 mm cuboids from blended powder, not full parts. Two were Edison's: Bogdanova's
tracks were on bare plates, not under powder, and Boley's powder values came from calorimetry at 970 nm, not
reflectometry at 1070 nm. A manual search added Ge 2026, read in its arXiv version, and Guo 2026, read in its abstract
(the open copy's server refused connections), and found US patent 12,422,424 B1, read in the USPTO's copy. Kempen
2011, the 200 W AlSi10Mg result the repo already cited, was read in its SFF proceedings copy for §3.2's margin check.
Hyer 2021 was checked against its abstract. The first casting review's range for Mg and Zn losses under argon had no
source. The third round looked for measurements at this scale, found none, and extrapolated much smaller losses, which
§4 now uses. Where two runs disagreed (which Al–Si binaries Hyer printed and cracked), the paper's abstract and
Edison's extracted text decided it.

## 9. Done and not done

**Done**
- Re-read OCO's store through a lab Pi: the 400 W L1 the fast-track plan was drawn around is still listed in stock at
  about $2,000 (2026-12-15, [record](sourcing/2026-12-15-oco-l1-store.md)), close to the 200 W L1b's price. The window
  model at 400 W opens all eight alloys on a 25 °C plate (§1, §5.5).
- Read the furnace repo and preprint, and the laser, optics, process and parts files in this repo (§2).
- Melt-pool, window and reach-map model at 200 W for eight alloys, three surfaces, three spots and up to five plate
  temperatures (§3), and the window search repeated at the power the fast-track optics deliver, 0.87–0.93 of the
  laser's, with 30, 20 and 15 µm layers (§3.2).
- Finite-volume check with temperature-dependent properties and latent heat: the preheat and pool-matching
  rules hold for pool size within 5 %, but the preheated pool cools 3–3.4× slower (§3.4a, with a figure).
- Eddy-current model of the furnace coil and a pancake coil; 3D plate thermal model under the laser plan; lumped
  furnace melting, freezing, cool-down and evaporation model; geometry check for a laser down the tube (§4, §5.4).
- Found from the furnace's SI that its graphite cup holds about 2 g of Al, so casting needs a new cup. Both models
  cover two: a BN-washed cup for up to 20 g, and a cup around a 25 mm alumina crucible for up to 15 g. MTI rates that
  crucible for heating and cooling at 5 °C/min; the modeled casts heat it 24–90 times faster and freeze it at least 12
  times faster, so the BN-washed cup is the route (§4).
- Coil-tuning check: a simple 4-turn pancake would resonate above the generator's band on the furnace's head, and a
  two-layer 8-turn one would tune if the furnace coil runs at 30 kHz to just under 45 kHz (§5.4).
- Cost roll-up from parts.csv rows, search-result prices and labeled estimates (§5).
- Eight Edison literature runs fetched and committed, with an index and corrections in
  [`edison/README.md`](edison/README.md); e-mail addresses quoted from papers removed from the trajectories. Every
  cited DOI resolved and its title checked (§8).
- Ten of the papers behind key numbers checked against their open-access text. One of them, Pourkhorshid 2025, is a
  close published precedent for the screen; four descriptions were corrected (§3.2a, §5.1, §8).
- A manual search found the closest validation of the screen: laser-scanned, induction-melted Al-Ni-Zr-Er matched
  LPBF's microstructure but read about 20 % softer (Ge 2026). It also found that a casting's coarse intermetallics
  make their own pores where a keyhole meets them (Guo 2026), which the plan now counts separately (§5.1).
- Found a 2025 US patent (US 12,422,424 B1) that claims a coupon screen like this one as a step in making AM powder,
  and read its claims and examples (§5.1).
- Published crack-index values for the reference alloys, and a calibration series (Hyer's Al–Si binaries) for the
  screen (§5.1, §6).
- A Kou-index tool for Scheil curves, within −4 % to +20 % of Hyer's Pandat values for Al–Si. It shows that the
  composition with the largest index is set by the cutoff, which explains why Hyer's index peaked at 0.5 % Si (§5.1,
  with a figure).
- A 400 W open-architecture LPBF machine with induction preheat that the lab already plans to use, at the University
  of Utah, as a way to lase buttons before the station exists (§5.6).
- A margin check: the 200 W windows are thin because the model keeps a margin against lack of fusion. Without it, 200
  W opens all eight alloys on a 25 °C plate, at the edge where Kempen 2011 made 99 % dense AlSi10Mg on a 200 W
  machine. Martucci 2022's dense 95 W Scalmalloy, with 15 µm layers and slow scans, sits well past that edge: the
  model's pools come out narrower than its hatch, so at slow scans the model may be pessimistic (§3.2).
- A throughput estimate for the screen, about two compositions a week for a half-time student, from the furnace's own
  anneal logs (pump-downs of 20 min or less, or 55 min to 2.7 h, before a backfill) and the casting model (§6).
- Ranked options, the furnace casting answer, and a plan for the best option (§1, §4, §6).

**Not done**
- Almost no measurements were found of how evenly a recoater lays 15–25 µm Al layers (Edison's
  [low-power review](edison/low-power-thin-layers/answer.md)), and the window search wasn't extended to scans slower
  than 0.30 m/s, as in Martucci 2022 (§3.2).
- OCO wasn't phoned, so L1's availability rests on its eBay relisting (04:12 UTC, #449) and its store page (06:11
  UTC), both on 2026-12-15. The store page now shows the runner a bot check, so it wasn't read again (§5.5).
- No experiment: nothing was cast or lased. Every pool size here is a model calibrated on AlSi10Mg. Nor was it tested
  whether a thin alumina crucible survives heating and cooling far faster than its rated 5 °C/min.
- No vendor quotes. Casting-kit, heater and pyrometer prices are list prices from search results or estimates, and
  master alloys are sold by quote only.
- Not checked with CEIA or its US distributor: the Power Cube's lowest stable output, and what the HH13 head's option
  12 sets. The model says a 1.1 µH two-layer pancake tunes in band if the furnace coil runs at 30 kHz to just under 45
  kHz, and nobody has read that frequency off the generator yet.
- No Scheil calculation for the lab's candidate compositions, which are multicomponent and need Thermo-Calc (TCAL) or
  Pandat. [`models/kou_index.py`](models/kou_index.py) turns such a curve into the index; it was checked only on
  binary Al–Si.
- Not asked: whether the lab's Utah collaborators would lase cast buttons (not powder) on the Aconity MIDI, and at
  what rate, or whether BYU's metal-AM lab would on its Concept Laser M2 (§5.6). Nor was BYU's technology transfer
  office asked whether US 12,422,424 B1's claims cover the screen, or the screen followed by atomizing (§5.1).
- BYU's ICP-MS wasn't asked about digesting Al buttons, and the lab's access to the polishing lab and micro-hardness
  indenter listed in its proposal wasn't checked (§2.4).
- Most papers behind the Edison numbers weren't re-read. Ten were checked against the papers (Kou 2021, Del Guercio
  2024, Bogdanova 2024, Pourkhorshid 2025, Hu 2022, Velikajne 2026, Casati 2018, Wimmer 2023, Boley 2016 and Martucci
  2022), and Hyer 2021 against its abstract (§8). The Sonawane thesis's crack counts weren't checked: its open copy on
  HAL sits behind a bot wall that HAL put up against AI crawlers, so it wasn't opened. Liu and Kou's 2016 paper on
  binary alloys wasn't checked either: ScienceDirect showed a captcha, both from the runner and from a lab Pi.
