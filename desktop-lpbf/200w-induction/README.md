# What a 200 W fiber laser and the rePOWDER's induction module can do for new aluminum alloys

For [issue 450](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/450). Sterling expected that a 200 W
laser alone leaves too little margin for laser powder bed fusion (LPBF) of the lab's aluminum alloys, especially new
compositions. This folder checks that with small models, reviews the literature (Edison runs plus manual checks), and
ranks what the laser and the lab's AMAZEMET rePOWDER ultrasonic atomizer, with its induction module, can do together
before or without a full LPBF machine. It ends with a plan for the best option and lists of what was done and what
wasn't.

**This is the second answer.** The first one ([PR 452](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/452),
[as merged](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/84b4ef03de1db47f0812ca1bd5999f7486218d72/desktop-lpbf/200w-induction/README.md))
answered for the lab's custom induction furnace. By "induction furnace" Sterling meant the rePOWDER's induction module
in CB 154. The parts that don't depend on the furnace are kept: the 200 W melt-pool and window models (§3), the
absorptivity review (§3.2a), the hot block (§6.4) and the back-reflection rules (§6.1). The rest is redone around the
atomizer. The custom furnace is now a backup (§7). The University of Utah's Aconity MIDI is down, and BYU's Concept
Laser M2 is broken and set up for industrial work, so neither is a route any more: the lab's own laser is the only one.

Every number has a source link, a model in [`models/`](models/), or the label "estimate". Prices over $1,000 are
rounded to the nearest $500 in the text. [`out/costs.json`](out/costs.json) has the line items. Each is a row of
[`../fast-track/parts.csv`](../fast-track/parts.csv), a search-result price with its link, or a labeled estimate.
AMAZEMET's own prices and quotes are left out.

The lab's atomizer records are spread over several analysis branches of this repo. Links to them are pinned to a
commit and a line. In the text they are called the lab's records, with the file named where it matters.

## 1. The short answer

- **The atomizer changes the ranking: powder, not castings, comes first.** One aluminum run takes 250–300 g in the
  rePOWDER's 225 cm³ graphite crucible (AMAZEMET's trainer, in the lab's
  [SOP](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L173)).
  Published ultrasonic runs on aluminum, moved to the lab's 40 kHz, put about 4–47 g of a 300 g charge in the LPBF
  cut of 15–63 µm if the lab's runs behave like the JHU alloys (Singh 2025), and 90–210 g if they behave like
  Priyadarshi 2024's slow pour of pure Al (model, at 50–90 % of the charge made into powder; §5). The one size
  distribution measured on the lab's machine, of bronze, points to the first case. One 60 µm spread layer on a
  20 × 20 mm face takes about 0.03 g, and a 10-layer pad about 5 g with what the spreader pushes off (estimate). So
  quantity isn't the limit. **The lab's own yield is.** None of the lab's five aluminum runs after training made a
  weighed amount of powder ("little" to "more powder than Oct 21, still below target"), and no run is recorded since
  Nov 13, when the collection cup was damaged (§2.2).
- **200 W fuses single layers of that powder if the block is hot.** Through the fast-track optics as drawn, 174 W
  reaches the powder. In the window model, with 30 µm consolidated layers (about 60 µm as spread), that opens 2 of
  the 8 alloys on a 25 °C plate, 6 at 200 °C and all 8 at 300 °C (6 if the powder absorbs 0.15 instead of 0.20) and
  400 °C (8 either way) (§3.6). So a single-layer screen on a 300–400 °C hot block reaches every alloy the model
  covers. Coarse powder absorbs less, though: a 15–63 µm cut of a coarse run may absorb only about 0.11–0.23
  (estimate, from Solyaev 2025). A 400 °C block keeps all eight open down to 0.13, so plan on 400 °C, with a finer cut
  for pure Al and Al-Fe if theirs absorbs less (§3.6). At 400 W (348 W through the optics) a 25 °C plate already
  opens all eight at A = 0.20, and six at 0.15.
- **Can the induction module cast without atomizing? Yes, in two ways, but only with AMAZEMET's agreement.** AMAZEMET
  has offered "granulating or ingot casting as an option" for this furnace (its 2023 rePOWDER page, §4), but the
  lab's notes suggest that its unit has no casting option fitted, without saying whether that covers this one, and no
  record shows AMAZEMET allowing or forbidding a casting run on it.
  Ask AMAZEMET about that option first.
  - **Freeze the charge in the crucible** (power off, rod down), the state a generator trip before the pour would
    leave. It gives a 100–500 g ring 57 mm across around the sealing rod, but a slow one: 3–24 min to freeze and a
    secondary dendrite arm spacing (SDAS) of 43–95 µm (model).
    - AMAZEMET's trainer warned that "unpoured silicon cracks the crucible on cooling", so this route is not for Al-Si
      alloys
      ([SOP](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L295)).
    - The rod freezes into the casting.
    - It needs no collection cup: a KF-50 blank can close the cone (estimate).
  - **Pour into a copper chill mold in the catch bowl's place, with the ultrasound off and the stack out.** AMAZEMET
    has a door cap for running without the ultrasonic system. A 100–150 g ingot would freeze in 5–61 s, with an SDAS
    of 17–39 µm or coarser (model, a lower bound), if the pour is fast. That means a 1–2 mm bore with the turbo, not
    the 0.5–0.7 mm atomizing nozzle, which takes 1–2 min to pass 150 g at the 0.19 bar graining pressure (model).
  - **Don't pour onto a stopped plate.** In the Oct 6 aluminum run the vibration wasn't on when the pour began, and
    most of the charge ended up as unatomized metal or frozen on the sonotrode, the plate and the bowl (the lab's
    estimate from a photo). In the Nov 13 bronze run, a plate that vibrated without atomizing threw liquid shot into
    the collection cup and wrecked it (§4).
- **Ranked options** (table below):
  1. lase atomizer powder on the hot block, first single layers, then few-layer pads in shim frames, on a substrate
     cast from the same melt;
  2. cast-and-lase on castings from the same melt;
  3. absorptivity and window mapping, which runs first and feeds both.

  Single layers on a cold plate or a foreign substrate, induction preheat, and LPBF of new compositions at 200 W on a
  25 °C plate are set aside (§6.5).
- **200 W against 400 W.** The 400 W IPG laser the fast-track plan was drawn around (`parts.csv` L1, OCO Industrial)
  was still listed at about the 200 W unit's price on 2026-12-15, about $2,500 with freight (§6.6). Its label reads
  200–240 V, so it needs a two-pole 208/240 V circuit. CB 154's one two-pole receptacle is planned for the atomizer's
  heat exchanger, though the heat exchanger may plug into the induction module instead, and Facilities is being asked
  whether the room has a free one ([`cb154-facility.md`](../fast-track/day0/cb154-facility.md), [used-laser
  search](../pareto/process/used-lasers/README.md)). In the window model, 400 W opens all eight alloys on a 25 °C
  plate at A = 0.20 even through the optics, and 200 W needs a hotter block or thinner layers for the same reach
  (§3.2, §3.6). For this screen 200 W is enough with a 400 °C block (300 °C if the powder absorbs about 0.20). For
  LPBF builds 400 W has the margin.
- **What has to happen first:** a working collection cup (the stock cup repaired, a stopgap, or the lab's B′ steel
  cup, which is designed but not ordered; §2.2), an O₂ leak-or-sensor check, and an aluminum recipe whose powder is
  weighed (§2.2, §8). Absorptivity mapping and the method itself can start on the lab's 250 g of commercial AlSi10Mg
  powder as soon as the laser station is up.

### Ranked options

| Rank | Option | What it tells you | How well it predicts LPBF | Hardware beyond what the lab owns | First result |
|---:|---|---|---|---|---|
| **1** | **Atomizer powder on the hot block.** Sieve under 63 µm (45 µm for thinner layers); single layers in a 50–63 µm shim frame on a 400 °C block (and a slice at 300 °C once calorimetry shows the cut absorbs about 0.20), then 3–10-layer pads, on a slice cast from the same melt (issue options 2, 3 and the heated cup) | Whether the real feedstock consolidates at 200 W: powder absorptivity, balling, lack of fusion, spatter, and cracking in layers made from powder; the powder's size, shape and oxide | The closest of the options: it uses the powder LPBF will use, at LPBF's layer thickness and scan speeds. One layer misses interlayer lack of fusion, heat build-up and residual stress, and pads catch only part of them. On a foreign substrate the first layer is 67–86 % substrate (Böhm 2020), hence the same-melt slice. A 400 °C block cools pools about 3.4× slower than a 200 °C LPBF plate, so cells come out about 50 % coarser (1.7× and 20 % at 300 °C; estimate, §6.1) | Laser station **$10,500–15,500** and hot block **$740–1,500** (parts.csv rows, search results, estimates). Powder-layer kit **$2,500–6,000**, most of it the powder-safety rows S13–S21; the top end is the S20 vacuum if the room's isn't listed for metal dust. About **$14,000–23,000** in all. A working collection cup, about $200–1,000 depending on whether the stock cup is repaired or replaced, comes first for any powder run and is outside the total (§2.2, §6.1) | On AlSi10Mg from the shelf: at first light, 2.4–6.9 weeks for the station (estimate, as FT-0). On new compositions: once the atomizer makes weighed Al powder; no firm date, but weeks 8–12 of §8's plan if the cup and O₂ check clear by week 3 (estimate) |
| **2** | **Cast-and-lase from the same melt.** A slice of the charge frozen in the crucible (no Si), a chill ingot poured with the ultrasound off and the stack out, or the catch bowl's puck from a powder run; tracks and pads at 25 °C, 200 °C and T0* (issue options 1 and 4) | Crack ranking on pads at LPBF cooling rates, pool shape, keyhole onset, cast-surface absorptivity, aging response; works for a composition that won't atomize | Good for ranking solidification cracking within an alloy family, on pads; single tracks under-call it. Hardness reads about 20 % below LPBF's (Ge 2026). A slow rePOWDER casting (SDAS 43–95 µm in the crucible) leaves coarse Al₃Zr-type primaries that a laser pool may not dissolve, so Zr, Sc and Ti refiners look weaker than in powder (§6.2) | Station and hot block as above. rePOWDER casting kit **$640–1,500** (a KF-50 blank, a copper chill mold and metallography consumables, all estimates; BN and S24 gloves at listed prices). About **$12,000–18,500** in all; AMAZEMET consumables (crucible, rod, nozzles) aren't priced here | Castings once AMAZEMET agrees and the O₂ check passes (route A doesn't need the cup); tracks as rank 1 |
| **3** | **Absorptivity and window mapping.** Calorimetry on a 10 mm cup of each powder and on bead-blasted cast disks; track widths and depths over 0.1–1.0 m/s and 25–400 °C (issue option 4) | The absorptivity every window in §3 depends on, measured on the lab's own powders and surfaces; a fitted pool model per alloy | Predicts the process window, not cracking or density. The model's bare-surface value of 0.10 sits in a measured spread of 0.08–0.20, and its powder value of 0.20 is a fit to 15 AlSi10Mg tracks (§3.2a). Shifts that size open or close the thin windows, and a coarse sieve cut of atomizer powder may absorb anywhere in about 0.11–0.23 (§3.6) | A calorimetry cup and thermocouples ($50–150, estimate) on the station; the hot block (§6.4) for the 300–400 °C tracks | Calorimetry and 25 °C tracks in the first week after first light, on AlSi10Mg powder and 6061 plate; hot tracks once the block is in, 1–2 weeks later |
| — | **200 W now, 400 W later** (issue option 5) | With L1 one laser screens at 200 W and runs LPBF at 400 W | 400 W opens all eight alloys on a 25 °C plate at A = 0.20 (six or seven at 0.15) in the window model, with 30 µm layers, in single layers or builds (§3.2, §3.6) | L1 at about $2,500, if OCO still has it, plus a two-pole 208/240 V circuit (Facilities); else $4,000–4,500 (L1d) | As rank 1: only the laser changes |

## 2. What the lab has, and what it doesn't

### 2.1 The rePOWDER and its induction module

The lab's unit is induction-only. Its equipment list marks the plasma module's tools "not needed"
([equipment.md](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/93fdb547ce49e31f58368f2d65255cf56393af78/atomizer-training/equipment.md#L64-L65)),
so AMAZEMET's arc melting, plasma melting and suction casting are not available to it. In the table, "charge notes"
and "reference" are the lab's [`atomizer-charge/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/README.md)
and [`repowder-reference/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/repowder-reference/README.md).
They restate AMAZEMET's and Indutherm's documents, which aren't in this public repo. "SOP" is the training
[`sop.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md),
written from AMAZEMET's training videos.

| Item | Value | Source |
|---|---|---|
| Furnace | A Blue Power/Indutherm furnace head, "aus500 powered by AMAZEMET". Its crucible chamber matches Indutherm's GU500 granulator, whose manual gives the intended use as "melting, pouring and vacuum casting of commercially available precious metals and of copper- or aluminium-alloys". The furnace head isn't identical to the GU500, so not every GU500 figure applies | reference [L25](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/repowder-reference/README.md#L25), [L205](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/repowder-reference/README.md#L205) |
| Power and frequency | 10 kW at 7 kHz, F-type generator. The coil heats the graphite, which heats the charge. Logged on Oct 28: 10 kW melting 858 g of bronze, 3.9 kW holding at 1300 °C, 3.2 kW while pouring. The whole module runs on a 32 A supply, 13.9 kW at most | reference [L62](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/repowder-reference/README.md#L62), [L68](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/repowder-reference/README.md#L68); [Oct 28 log](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/README.md#L124-L129) |
| Crucible | Graphite with a sealing rod, 225 cm³ by AMAZEMET's figure; Indutherm rates the same furnace's standard crucible at 245 cm³. Never measured; scaled from Indutherm's drawing, it has a 57 mm bore, a 12.6 mm rod, 22 mm from rod to wall, 81 mm of straight bore and 102 mm from the rim to the floor's apex. It holds about 0.5 kg of Al to the rim. The lab sprays it with boron nitride (BN), which published rePOWDER work does and the vendor documents don't mention. A 400 cm³ crucible is an upgrade the lab doesn't have. The reference notes list 386 and 700 cm³ crucibles as options in AMAZEMET's manual; the 386 cm³ one is probably that upgrade, as 245 cm³ is Indutherm's figure for the standard one | charge notes [L39–L52](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/README.md#L39-L52); reference [L37](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/repowder-reference/README.md#L37); reference [L209](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/repowder-reference/README.md#L209) |
| Charge for Al | 250–300 g a round: "a small sample is gone before you can tune, a full crucible can kill the plate". Each alloy family keeps its own crucible, rod, nozzle and plates | SOP [L173](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L173), [L177](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L177) |
| Maximum melt temperature | 1300 °C, the Type N thermocouple's limit; higher only in a special configuration that AMAZEMET enables; the reference notes list 1600 and 1850 °C versions as options in AMAZEMET's manual. AMAZEMET's page: induction "is usually used to process alloys with melting points up to 1300 °C", with magnetic stirring. An earlier Edison run in this repo also put the module at about 1300 °C, citing Ukabhai 2025, which made Al-10Cu powder on a rePOWDER ([temperature assessment](../../edison-trajectories/ultrasonic-atomization-temperature-assessment.md)); another gives that melt as 1100 °C ([materials analysis](../../edison-trajectories/edison-induction-materials-analysis.md)) | reference [L61](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/repowder-reference/README.md#L61); [requirements L24](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ceec512b3139e108b8e3ed058ee78813060e570f/docs/requirements/atomizer.md#L24); [amazemet.com/repowder](https://www.amazemet.com/repowder/); reference [L209](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/repowder-reference/README.md#L209) |
| Temperature and program | Type N thermocouple in a hole in the crucible wall; the melt lags it by about 2 min ("Two minutes is how much it takes..."). A thermocouple in the rod's center is an option. The furnace's program sets 10–1300 °C, a ramp of 1–200 °C/min, 0–5 gas washes and the melting, graining and turbo pressures | reference [L63–L64](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/repowder-reference/README.md#L63-L64); [Oct 28 log L199](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/README.md#L199-L200) |
| Atmosphere | Pumped to about −850 mbar on the gauge, its floor at BYU's altitude, where the standard atmosphere is about 856 mbar (so a few to a few tens of mbar absolute, estimate), then 5N argon at 8 bar; the chamber is held at 150 mbar over atmospheric, with a safety valve at 0.8 bar. O₂ sensor 0–1000 ppm on the induction chamber; the lab's SOP purges again above 29 ppm, and the machine doesn't stop a run on high O₂ | [lab SOP L123](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/863a73d37526aa1a715fd4ff433a49df103b0782/SOP/atomizer-sop.md#L123), [L146–L147](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/863a73d37526aa1a715fd4ff433a49df103b0782/SOP/atomizer-sop.md#L146-L147), [L257](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/863a73d37526aa1a715fd4ff433a49df103b0782/SOP/atomizer-sop.md#L257); SOP [L19](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L19), [L71](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L71), [L215](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L215), [L220](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L220); reference [L72](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/repowder-reference/README.md#L72) |
| How the melt reaches the sonotrode | The rod is lifted, and an argon pressure difference pushes the melt through a graphite nozzle in the floor: 0.5 mm standard, 0.7 mm for Al-Si-Mg, 1 mm the largest. Graining (pour) pressure 0.19 bar, turbo 1.5 bar. On Oct 21, 169 g of aluminum poured in at most 3.5 min, so at 0.8 g/s or more. The stream falls onto a plate held at 45° on a Ti sonotrode with a W-Ni-Fe upper sonotrode. The fall is "the biggest unknown" | charge notes [L40](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/README.md#L40); SOP [L164](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L164); [lab SOP L111–L112](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/863a73d37526aa1a715fd4ff433a49df103b0782/SOP/atomizer-sop.md#L111-L112); [Oct 21 log L43–L44](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5d1cf0c7fec34babb471c8691f7f4694b4132c10/atomizer-runs/2026-10-21/README.md#L43-L44); [stack model](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/stack-model/README.md) |
| Ultrasonics | One 40 kHz generator (0.5 kW) and a 1 kW 40 kHz transducer, so 40 kHz only. Boosters 1:1.5 (carbon-fiber plates only), 1:1 and 1.5:1 (finest powder). Molybdenum is AMAZEMET's "gold standard" for Al but "reacts with Al in long runs (~0.5 kg)"; on bare carbon fiber "Al wets and penetrates it; coarse powder" | reference [L65–L66](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/repowder-reference/README.md#L65-L66); SOP [L130–L132](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L130-L132), [L150](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L150), [L156](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L156) |
| Controls | A Weintek cMT2166X HMI and a PLC for the chamber and ultrasonics. The furnace's own controller is a separate, locked unit, so its washes can't be automated from the HMI. The machine keeps no parameter log, so everything is written down by hand. The data ports aren't open to the lab's own software yet | [HMI notes](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6126fb950c2b4ce33452105d55a9b62d0ebe94aa/docs/repowder-hmi-and-generator.md); SOP [L211](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L211), [L279](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L279); [requirements L17](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ceec512b3139e108b8e3ed058ee78813060e570f/docs/requirements/atomizer.md#L17) |
| Chamber and collection | A water-cooled 57 L chamber under the furnace, with the ultrasonic unit in its door and a cone down to the collection cup. The cup has a glass cylinder, EPDM seals and a bottom valve, on a KF-50 flange 240 mm above the floor. A catch bowl "catches un-atomized melt for reuse and protects the chamber if a plate breaks". Open the chamber "at or below 400 °C" | reference [L306](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/repowder-reference/README.md#L306); SOP [L185](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L185), [L264](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L264); [cup README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/eb6ebcaca82ba92e0f82489074e45fd3322b2da8/atomizer-collection-cup/README.md#L10-L11) |
| Utilities in CB 154 | 400 V three-phase, 32 A, through a 30 kVA transformer; cooling water at 4–5 bar and about 15 L/min, 10 kW for the induction module; argon at 8 bar, about 15 L/min on average | [`cb154-facility.md`](../fast-track/day0/cb154-facility.md) |
| Throughput (AMAZEMET) | "from a few grams ... up to several kg per day (when processing wire material or using induction module)"; about 10 L/min of gas; d50 of 80–100 µm at 20 kHz, 45–60 µm at 40 kHz and 35–45 µm at 60 kHz; "up to 80%" usable; sonotrode change 20–30 min; "2–4 hours for full material change, including purging and cleaning" | [amazemet.com/repowder](https://www.amazemet.com/repowder/), [FAQ](https://www.amazemet.com/faq/) (read 2026-12-15) |

AMAZEMET's FAQ adds that its crucibles "often need to be changed depending on the alloy ... and can introduce
inclusions". For aluminum with Zr, Ti or Hf it suggests "a two step approach": a master alloy arc-melted in a
water-cooled copper crucible, then charged with the base metal into the induction crucible. The lab can't do the
first step without an arc melter, but foundry master alloys such as Al-5Ti-1B (which Pourkhorshid used, §6.2) and
Al-Zr or Al-Sc are sold to be charged this way (estimate; not priced here).

### 2.2 Where it stands now

- **Installed, powered and commissioned.** The crate arrived on 2026-06-15. AMAZEMET installed and commissioned the
  machine on 2026-09-28 and trained the team on Sep 29–30
  ([manual notes](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/93fdb547ce49e31f58368f2d65255cf56393af78/atomizer-training/manual.md#L165-L167)).
- **Not making powder now.** No run is recorded after Nov 13 ([runs table](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13623c7961fcce12ee4d5d2033f4d8c9936/atomizer-runs/runs.csv)).
  That day a C63000 bronze run on a reused plate made 1–3 mm shot instead of powder. The shot landed in the cone
  still liquid, slid into the collection cup, burned its EPDM valve seat and cracked its borosilicate tube
  ([cup README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/eb6ebcaca82ba92e0f82489074e45fd3322b2da8/atomizer-collection-cup/README.md#L3-L5),
  [Nov 13 analysis](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d2d0d04daf289ed3f77ca9c634dfeeaf5e15c900/atomizer-runs/2026-11-13/README.md#L14-L23)).
  A replacement has no date yet. The lab's own 316L cup, B′, is designed and on `main`. The requirements ask for a cup
  of the lab's own and for the stock cup's damaged parts to be replaced, and whether to build B′ or buy one was still
  undecided on 2026-12-12 ([requirements L72, L168](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ceec512b3139e108b8e3ed058ee78813060e570f/docs/requirements/atomizer.md#L168)). The cup README also prices a catalogue
  KF-nipple cup as a stopgap ([L43](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/eb6ebcaca82ba92e0f82489074e45fd3322b2da8/atomizer-collection-cup/README.md#L43)).
- **O₂ before the next run.** The O₂ read about 500–1000 ppm before and 352 ppm during the Nov 13 pour. The gas wash
  reaches about 20 ppm
  ([manual notes L244](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/93fdb547ce49e31f58368f2d65255cf56393af78/atomizer-training/manual.md#L244)),
  and AMAZEMET's 2023 page claimed "below 0.5 ppm" for its AU-series machines
  ([archived copy](https://web.archive.org/web/20230402090716/https://www.amazemet.com/repowder/)).
  Whether Nov 13 was a leak or the sensor is unsettled, and the lab's analysis asks for a rate-of-rise test and a
  sensor check against cylinder argon first
  ([Nov 13 analysis](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d2d0d04daf289ed3f77ca9c634dfeeaf5e15c900/atomizer-runs/2026-11-13/README.md#L24-L31)).

### 2.3 What it has made

The lab's records hold four training runs (Sep 29–30) and ten logged runs
([runs table](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13623c7961fcce12ee4d5d2033f4d8c9936/atomizer-runs/runs.csv)):

| Runs | Alloy and charge | Outcome |
|---|---|---|
| Oct 2, 6, 8, 21, 22 | Al 4047 and 6063, 169–180 g where recorded; carbon-fiber or Mo plates; 810–840 °C | "most of the charge not atomized", "little powder", "a little fine powder", "very little powder", "more powder than Oct 21, still below target". None weighed |
| Oct 27 | C63000 bronze, 1,080 g, new W-dipped carbon-fiber plate, 1300 °C | about 91 % of the charge as sieved powder under 250 µm (pooled with Oct 28's and split by estimate) |
| Oct 28, Nov 5, 10, 13 | C63000, 816–952 g | about 3 % (most ran into the catch bowl as one puck); good until the generator tripped and the nozzle froze; about 75 %; "barely any powder; mostly pellets" |

The only size distribution measured is of the Oct 27 bronze. By SEM image analysis it was D10/D50/D90 = 45.8 / 103.7
/ 208.5 µm by volume ([PSD summary](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/80f3fa5da412337820a02751113275d5b68aa1d7/atomizer-runs/2026-10-27-nab-k7m2q9/psd/results/summary.md#L10-L12)). Sieved together with Oct 28's powder, 188 g of the pooled 1,938 g charge passed 63 µm
([provenance](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13623c7961fcce12ee4d5d2033f4d8c9936/atomizer-runs/2026-10-27-nab-k7m2q9/provenance.md#L27)).
The aluminum lots were only imaged: "groups at about 40-60 µm and 90-110 µm, a few above 150 µm, and few below 30 µm"
([SEM notes](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/9ae2c3486b67460fde43d0ec637b87d66ae1f26e/preliminary-data/sem-eds-atomized-powders/README.md#L29-L31)).
No powder has had its oxygen measured. The lab's one-line lesson from the aluminum runs is that "no 1.5:1 run has
atomized most of its melt yet"
([Oct 8 notes](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/308f3c2df548478ce6547c166cbc486820f6fba6/atomizer-runs/2026-10-08/README.md#L259)),
and the open questions in its notes are the plate's position, the pour rate and the plate material, not the
furnace ([requirements L76, L168](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ceec512b3139e108b8e3ed058ee78813060e570f/docs/requirements/atomizer.md#L76);
SOP [L164](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L164)).

### 2.4 The laser options

From [`lasers.py`](../fast-track/analysis/configurations/lasers.py) and
[`parts.csv`](../fast-track/parts.csv):

| Unit | Price | Notes |
|---|---|---|
| IPG YLR-400-SM-EOS (L1), used, OCO Industrial | about $2,500 | the laser FT-0 and FT-1 were drawn around. Its first eBay listing ended on 2026-12-06, but OCO relisted it with 30-day returns, and its own store listed it at about $2,000, "1 in stock", on 2026-12-11 and 2026-12-15 (§6.6). Water-cooled and 200–240 V by its label (#449), so it needs a two-pole 208/240 V circuit. 5 mm beam, so the same 76 µm spot |
| IPG YLR-200-SM-EOS (L1b), seller-refurbished | about $2,500 | water-cooled, so it needs a chiller (L10, $1,000–2,500, estimate); 76.2 µm spot at f = 254.4 mm; the plan's laser since L1's eBay listing ended (2026-12-06, #348); the same 6U water-cooled chassis as L1 |
| IPG YLR-200-AC (L1v3), used | $2,500–6,000 | air-cooled; search-result prices, listing not opened |

### 2.5 What the lab doesn't own yet

- **No laser chain.** The fast-track plan prices one but hasn't bought it ([`parts.csv`](../fast-track/parts.csv)).
  The laser enclosure, the interlocks, the eyewear and the LSO's approval are all still to come
  ([`../fast-track/day0/`](../fast-track/day0/README.md)).
- **No working collection cup** (§2.2), and no arc melter for master alloys with Zr, Ti or Hf, though bought
  foundry master alloys of Ti, Zr or Sc can stand in (estimate, §2.1).
- **No microscope and no machine tools.** Powder imaging already goes to BYU's electron microscopy facility (SEM/EDS),
  and made parts to BYU's shops (EB 117 and the CTB shop) ([`inventory.csv`](../pareto/byu-built/inventory.csv)).
  Sectioned tracks would go the same way. For composition, BYU's Spectroscopic Facility runs an Agilent 8900
  triple-quadrupole ICP-MS at $35/h for BYU users
  ([atomic analysis](https://labs.chem.byu.edu/byu-spectroscopic-facility/atomic-analysis)). At the wt% levels of Mg,
  Si, Cu and Zn it needs large dilutions, so ICP-OES may suit the major elements better (estimate). The lab's Genesis
  proposal lists a BYU metallographic polishing lab and a BYU micro-hardness indenter
  ([Appendix 2](../../genesis-mission-proposal/flaime-genesis-proposal.tex)).
- **Powder handling: partly.** CB 154 has a dehumidifier, a Class D extinguisher and an explosion-proof vacuum whose
  nameplate still needs checking for Class II, Division 1, Group E. Its power plan sets aside receptacles for a
  particle sizer and a glovebox, but no glovebox was bought and the inventory lists no particle sizer
  ([`cb154-facility.md`](../fast-track/day0/cb154-facility.md), [`inventory.csv`](../pareto/byu-built/inventory.csv)).
  The lab already sieves at 250 and 63 µm (the Oct 27 bronze). The 2026-12-04 count found about 250 g of commercial
  AlSi10Mg powder ([`details.md`](../pareto/byu-built/details.md)), enough to commission rank 1's method and rank 3's
  calorimetry, not for new compositions.

## 3. How far 200 W reaches (models)

[`models/meltpool_200w.py`](models/meltpool_200w.py) reuses the fast-track Eagar–Tsai model
([`process_model.py`](../fast-track/analysis/configurations/process_model.py),
[`meltpool.py`](../fast-track/process/meltpool.py)): a Gaussian beam on a half-space with constant properties, the
AlSi10Mg absorptivity fit (A = 0.20 for a powder layer) and the repo's keyhole and lack-of-fusion rules (King's
normalized enthalpy below 22.5, Gan's keyhole number Ke below 12
([Gan et al. 2021](https://doi.org/10.1038/s41467-021-22704-0), with the AlSi10Mg bands that the fast-track
[process README](../fast-track/process/README.md) takes from Patel et al. 2022), Tang's overlap rule with a 0.45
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
  at 25 °C at all. Trapp's ground 1100 absorbed 0.08 and melted from about 100 W (below). So every cast sample gets
  the same blasted finish, and its absorptivity is measured. Going 10× slower on bead-blasted 6061 at 25 °C (0.1 instead
  of 1.0 m/s) adds only 7 µm of depth, from 17 to 24 µm, though at 0.1 m/s 6061 is past King's keyhole margin (23.1),
  where this conduction model underestimates depth. Al conducts heat away faster than a slower beam can add it, so the
  levers are A·P/(T_liq − T0), the spot, and the layer.
- **Cooling rates are in LPBF's range** (10⁵–10⁷ K/s for Al-Si, §4 and Edison's
  [absorptivity review](edison/absorptivity-calorimetry/answer.md)). At 0.5 m/s, cooling is 5.9–9.1 × 10⁶ K/s on
  bead-blasted surfaces at 25 °C, 1.2–3.6 × 10⁶ K/s for powder layers on a 200 °C plate, and 0.5–2.2 × 10⁶ K/s on
  bead-blasted surfaces at 400 °C (trailing-edge G·v); at 1 m/s it doubles. Rosenthal's formula agrees within about 10
  % where the pool is at least three spot radii long (226 of the 304 bead-blasted and powder cases); in the short
  pools of 1100 and Al-Fe on bead-blasted surfaces it gives up to 1.46× the cooling rate
  ([`out/tracks_200w.csv`](out/tracks_200w.csv)).
- **Checks against measurements.** The fast-track process README predicts 20–48 µm deep and 70–117 µm wide for bare
  6061 at 200 W and 0.5 m/s (A = 0.10–0.20), for rung 1 of its commissioning ladder
  ([`process/README.md`](../fast-track/process/README.md) §2.2). That is the same Eagar–Tsai code, so it agrees by
  construction; rung 1 will be the first measurement. Sonawane (2021, PhD thesis,
  [theses.fr/2021GRALI062](https://theses.fr/2021GRALI062)) measured conduction-mode tracks 13–24 µm deep on bulk 6061
  with a 70 µm spot over 300–1400 J/m (from Edison's [thin-layer review](edison/preplaced-thin-layers/answer.md),
  which describes them as tracks of pre-alloyed powder on the plate; the thesis wasn't checked, §11). The model gives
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
  reopen, at up to about 80 mm²/s. A 110 µm spot does worse on cooler plates. On a 25 °C plate the four alloys
  that open lose 10–16 % of their rate. At 200 °C pure Al closes and most others lose 4–22 % (6061: 44 instead of 50
  mm²/s); at 300 °C pure Al and Al-Fe still lose 12–14 %. At 400 °C the two spots come within 2 %, except AlSi10Mg,
  which gains (187 against 145 mm²/s). All from the model at A = 0.20 and Ke ≤ 12,
  [`out/windows_200w.csv`](out/windows_200w.csv).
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
  (whether they crack is a separate question, §6.2), but only by spending the margin that a new composition's unknown
  absorptivity needs. Edison's [preheat review](edison/preheat-induction/answer.md) lists more low-power builds:
  AlSi10Mg also on a Renishaw AM250 (Edison's [low-power review](edison/low-power-thin-layers/answer.md) says
  Renishaw's lasers expose point by point rather than scanning continuously, from an AM400 study); early SLM work in
  which AlMg3, AlMgSi0.5, AlSi12 and AlSi10Mg reached about 100 % density, and which needed at least 150 W at a slow
  50 mm/s for 50 µm layers (as Buchbinder et al. 2011 summarize it, in the text Edison extracted); and a 6061 refined
  with Ti and B₄C, crack-free at 80–95 W with 15 µm layers. In the builds these sources describe, unmodified 6061 and
  7075 cracked (Rosito 2023 in the preheat review; Velikajne 2026 for 7075 on plates up to 400 °C, §6.4), and 2024
  cracked at all but the closest point spacing (Del Guercio 2024, §6.2). Changing the parameters reduced 6061's cracks
  without removing them (as Rosito 2023 summarizes earlier work), and a 500 °C plate stopped them (Uddin 2018, §6.4).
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
  4–23 %, so the gap more likely lies in absorptivity than in conduction (estimate). So at slow scans the model may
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
  lays 15–25 µm Al layers (its one thin-layer packing study is on 316L). The screens care less: their
  calorimetry (§6.3) measures absorbed energy against the power taken as incident, so the loss folds into the measured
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
is why calorimetry on the lab's own powders and surfaces comes first (§6.3, §8).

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
- **Absolute pools are 4–23 % smaller** than the constant-property model's, because solid 6061 conducts better than
  the model's effective 150 W/m·K and melting absorbs latent heat. So on conduction alone the windows in §3.2 lean
  optimistic, though a 95 W build suggests the opposite at slow scans (§3.2); both are reasons to calibrate
  absorptivity on the lab's own tracks.

### 3.5 What the models leave out

The window and reach-map model uses constant properties and no latent heat (the repo's convention); §3.4a bounds what
that costs. Both models leave out Marangoni flow, evaporation and keyhole dynamics, and both treat a powder layer as a
solid surface with A = 0.20. Absorptivity is the largest unknown, and the absorptivity mapping (§6.3) measures it.

### 3.6 Single layers of atomizer powder on a hot block

A spread powder layer packs at about half the metal's density, so a layer spread 60 µm deep melts down to about 30
µm (estimate; LPBF beds run at about 0.4–0.6, and Solyaev's spread layers packed at 0.38–0.51, [arXiv:2507.23422](https://arxiv.org/abs/2507.23422)
Table 1). The window search of §3.2 applies to one such layer on a substrate of
the same alloy held at the block's temperature. That is the LPBF rule set (Tang's overlap with the 0.45 margin, King's
margin, Ke ≤ 12, hatch ≥ 50 µm), with the plate replaced by the hot block. Alloys with a window, of eight, at powder
absorptivity 0.20 (and 0.15), 76 µm spot ([`out/windows_hot_layers.csv`](out/windows_hot_layers.csv);
`python models/meltpool_200w.py hotlayer`):

| Power at the powder | Layer as melted (as spread) | 25 °C | 200 °C | 300 °C | 400 °C |
|---|---|---:|---:|---:|---:|
| 174 W (200 W through the optics as drawn) | 30 µm (60 µm) | 2 (0) | 6 (4) | 8 (6) | 8 (8) |
| 174 W | 40 µm (80 µm) | 0 (0) | 4 (1) | 6 (4) | 8 (7) |
| 200 W (all of it at the surface) | 30 µm (60 µm) | 4 (1) | 8 (5) | 8 (7) | 8 (8) |
| 200 W | 40 µm (80 µm) | 0 (0) | 4 (3) | 8 (5) | 8 (8) |
| 348 W (400 W through the optics) | 30 µm (60 µm) | 8 (6) | 8 (8) | 8 (8) | 8 (8) |
| 348 W | 40 µm (80 µm) | 0 (0) | 8 (7) | 8 (8) | 8 (8) |
| 400 W | 30 µm (60 µm) | 8 (7) | 8 (8) | 8 (8) | 8 (8) |

![Which alloys one 30 µm powder layer fuses at 174 W on a 25–400 °C block, and at what scan rate](img/single-layer-windows-174w.png)

- **At 174 W, 30 µm layers on a 300 °C block open every alloy at A = 0.20**, at 33–117 mm²/s, and all but pure Al and
  Al-Fe at 0.15. A 400 °C block opens all eight at either absorptivity, at 82–145 mm²/s (38–135 at 0.15). On a 200 °C
  plate, 1100 and Al-Fe stay closed. On a 25 °C plate only AlSi10Mg and Al-Mg open (23–38 mm²/s).
- **The 40 µm row is why the powder has to be sieved.** Ultrasonically atomized Al runs coarse (§5), and a layer must be
  spread deeper than its largest particles. A 60 µm spread wants powder under about 63 µm, and an 80 µm one melts down
  to 40 µm, where 174 W opens every alloy only on a 400 °C block (six of eight at 300 °C). A 63 µm sieve and a 50–63 µm
  shim frame keep the layer at 30 µm (estimate).
- **At 174–200 W no layer thickness modeled opens every alloy on a 25 °C plate, and at 40 µm none opens, even at 400
  W.** Pure Al stays closed at 15–40 µm (200 W at 15 µm wasn't run).
  King's margin caps how deep the 76 µm spot can melt without keyholing. A 40 µm layer needs a pool at least
  40/√0.45 ≈ 60 µm deep by Tang's rule before the hatch term is counted, and on a cold plate the capped pools don't
  get there (model). A hot block, or 400 W with a 200 °C plate, is what opens the thicker layers.
- **Coarse powder absorbs less.** Solyaev et al. (2025, [arXiv:2507.23422](https://arxiv.org/abs/2507.23422), a preprint) fused single tracks on 60 µm
  layers of sieved AlSi10Mg fractions with an 80 µm spot, close to this setup. The absorptivity they fitted fell from
  0.35–0.38 at a d50 of 28 µm to 0.20–0.26 for ordinary LPBF powder (d50 44 µm) and 0.11–0.16 at 63 µm.
  - **The 15–63 µm cut** of a run like Singh's, or like the lab's bronze, has a d50 of 50–54 µm if the sieve cuts
    the measured sizes at its openings, so about 0.14–0.23. Sieved powder measures larger than its sieve, though:
    Solyaev's fractions between the 32 and 40 µm sieves and between 40 and 50 µm measured 35.5–48.3 µm and
    43.7–60.6 µm from d10 to d90 (its Table 1). At 1.1–1.2× the openings the cut's d50 is 54–64 µm and its band
    about 0.11–0.21. The model's 0.20 is inside the band, and so is 0.15.
  - **The 15–45 µm cut** has a d50 of 37–40 µm at the openings and 44–47 µm at 1.2×, so about 0.18–0.30, but a
    300 g charge gives only about 1–11 g of it (at 50–90 % of the charge made into powder).
  - Both from `sieved_cut_absorptivity` in [`out/atomizer_powder.json`](out/atomizer_powder.json). It is an estimate
    that treats a sieve cut like a sieved gas-atomized fraction of the same d50. Read against the model's own fit
    instead, which is 0.20 for ordinary powder where Solyaev fitted 0.20–0.26, the cut sits lower still.
  - So plan on the 400 °C block. In the model it keeps all eight alloys open down to A = 0.13, at 18–119 mm²/s,
    which covers most of that range. Pure Al closes at 0.12 and Al-Fe at 0.11, so at the low end those two need the
    15–45 µm cut. On a 300 °C block pure Al and Al-Fe are already closed at 0.15, and 6061 and Al-Ce close at 0.13
    ([`out/low_absorptivity_check.json`](out/low_absorptivity_check.json); `python models/low_absorptivity_check.py`).
    Measure each cut's absorptivity (rank 3) before adding a 300 °C slice.
- **Hold times are short.** A single layer on a 20 × 20 mm face at 33–145 mm²/s takes 3–12 s of scanning (model). The
  block's soak, not the scan, sets how long the alloy sits at 300–400 °C. That is minutes, against hours in an LPBF
  build on a heated plate, though Velikajne 2026 saw 7075 lose about 1 wt% Zn and 0.3 wt% Mg at every preheat up to
  400 °C in builds (§6.4).
- **A hot block slows the cooling.** By §3.4's scaling at the same power, a 300 °C block cools a powder pool about
  (640 − 200)² / (640 − 300)² ≈ 1.7× slower than a 200 °C LPBF plate, and a 400 °C block about 3.4× slower (constant
  properties; §3.4a found the temperature-dependent case slower still). By λ ∝ Ṫ^(−0.324), cells come out about 20 %
  and 50 % coarser (estimate).

## 4. Can the induction module cast the lab's aluminum alloys without atomizing?

**Yes, in two ways, both off-label until AMAZEMET agrees in writing. AMAZEMET has also offered an ingot-casting
option for this furnace. Whether the lab's unit has it is unknown; the lab's notes suggest it has no casting option
fitted.**
- **The makers meant the furnace to cast as well.** The furnace head comes from a line built for "melting, pouring
  and vacuum casting ... of copper- or aluminium-alloys" (Indutherm's GU500 manual, §2.1). Announcing the unit that
  became the AUS 500, Blue Power and AMAZEMET said "The machine can also be used for granulating and ingot casting"
  ([Metal AM, 2020-11-12](https://www.metal-am.com/blue-power-and-amazemet-develop-compact-ultrasonic-atomiser/);
  [2021-09-27](https://www.metal-am.com/blue-power-to-showcase-ultrasonic-atomiser-at-formnext/) gives the name).
  AMAZEMET's rePOWDER page of 2023 offered the induction version "for granulating or ingot casting as an option"
  ([archived copy, 2023-04-02](https://web.archive.org/web/20230402090716/https://www.amazemet.com/repowder/)). The current page lists
  suction casting among the platform's processes and no longer mentions ingot casting
  ([rePOWDER page](https://www.amazemet.com/repowder), checked 2026-12-15).
- **The lab's unit may have no casting option fitted.** AMAZEMET's manual has a vacuum-casting procedure, which
  the lab's notes mark as a casting option not fitted on its unit, inferred from its induction and ultrasonic
  configuration
  ([manual notes L228](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/93fdb547ce49e31f58368f2d65255cf56393af78/atomizer-training/manual.md#L228)).
  They don't record which module it belongs to. Nothing public says what the ingot-casting option's hardware is.
  AMAZEMET's FAQ says upgrades to a basic unit "can be integrated with minimal disruption and at any time", possibly
  at extra cost, without naming this one ([FAQ](https://www.amazemet.com/faq/), read 2026-12-15). So the first
  question for AMAZEMET is whether the lab's unit can take it.
- **As the unit stands, the rePOWDER uses the furnace to feed a sonotrode,** and no record in the lab's notes shows
  AMAZEMET allowing or forbidding a melt that isn't atomized. No publication does it either: Edison's
  [rePOWDER casting review](edison/atomizer-melt-casting/answer.md) found "no publication ... that diverts part of a
  single rePOWDER induction melt into a cast coupon", and no AMAZEMET instruction approving a pour onto a stopped
  sonotrode. The closest published work, on a rePOWDER at Mintek, made Al-10Cu powder by induction and a separate 50 g
  rod in the machine's arc module (Ukabhai et al. 2025,
  [doi:10.1051/matecconf/202541703001](https://doi.org/10.1051/matecconf/202541703001); from its abstract and Edison's
  extraction, since the publisher's page showed a captcha). The lab's unit has no arc module.

The routes, with the casting model ([`models/repowder_casting.py`](models/repowder_casting.py),
[`out/repowder_casting.json`](out/repowder_casting.json)):

| Route | What it gives | Cooling (model) | What it needs | Risks to the machine |
|---|---|---|---|---|
| **A. Freeze in the crucible.** Melt, hold, power off with the rod down; the charge freezes where it is, as a generator trip before the pour would leave it | A ring 57 mm across around the 12.6 mm rod: 100 g is 15 mm tall, 300 g 46 mm, 499 g 76 mm. Enough to slice many substrates | Starts to freeze 1.5–10 min after power-off and finishes at 3–24 min; local freezing 78–850 s; SDAS 43–95 µm. Reaches the 400 °C opening limit after 7–40 min and 100 °C after 46–93 min | AMAZEMET's agreement. A KF-50 blank to close the cone while the cup is off (estimate). Cooling water on throughout, as the trainer says for "a large unpoured chunk". No Si-bearing alloys | "Unpoured silicon cracks the crucible on cooling" (trainer). A skull left in the crucible pulled the BN coat off on Oct 28. The rod freezes into the ring: aluminum shrinks onto graphite, so the ring has to be cut or pressed off it (estimate), which costs a rod per casting. The crucible stays tied up for the cool-down. With the rod seated the nozzle bore should stay empty, but any melt that leaks past the seat freezes in it. The bore is known to freeze: the nozzle froze when the generator tripped mid-pour on Nov 5, with the rod lifted ([runs table](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13623c7961fcce12ee4d5d2033f4d8c9936/atomizer-runs/runs.csv), §2.3). Check the bore and clear or replace the nozzle before the next melt (estimate) |
| **B. Pour into a chill mold.** Ultrasonic stack out (AMAZEMET has a door cap for that), a BN-coated copper mold where the catch bowl sits, the rod lifted | A 100–150 g ingot 30–40 mm across from the whole charge. The lab's rule for stopping a pour partway is still waiting on AMAZEMET, so the mold must take the whole charge | Freezes in 5–61 s; SDAS 17–39 µm. Smaller 5–25 g buttons, if a pour could be split: 2–32 s, 12–32 µm | AMAZEMET's agreement; a 1–2 mm bore and the turbo, so the ingot fills in seconds (a 2 mm bore passes 150 g in 3–8 s; the 0.5–0.7 mm atomizing bores take 68–134 s at the graining pressure, and a slow fill builds a layered, cold-lapped casting, estimate); the mold kit (§6.2) | The melt falls 130–230 mm onto copper and can splash (estimate). With the stack out nothing sits in the stream. A mold that can't take the whole charge would overflow into the cone and down to the cup, which is how the cup was lost on Nov 13. The 1–2 mm nozzle has to be swapped in, and back out before the next powder run, and a pour that stops early freezes in its bore, as the Nov 5 pour did (estimate) |
| **C. Keep the catch bowl's puck from a powder run.** What the bowl already does | Whatever didn't atomize: on Oct 28 most of an 858 g bronze charge ran off the plate into the bowl as one puck | Uncontrolled; the bowl is a jewelry melting dish (its material isn't recorded) | Nothing new. Weigh it and section it | None beyond the run's. AMAZEMET's trainer said bowl metal can be reused "without an issue"; the lab's position is only after cleaning, since its O, C and B pickup is unknown |
| **Not: pour onto a stopped plate** | | | | On Oct 6 the stream landed on the upper sonotrode and the vibration wasn't on when the pour began ("I forgot to turn on the ultrasonic system"); most of a 180 g Al charge ended up frozen on the sonotrode, the plate and the bowl, or as unatomized metal (the lab's estimate from a photo). On Oct 8 the drips froze on the plate's tip. On bare carbon fiber Al "wets and penetrates". Worse, a plate that vibrates without atomizing throws liquid shot into the cone: that wrecked the cup on Nov 13 |

Sources for the table: freezing a large unpoured chunk
([trainer, notes L236](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/notes/groupA.md#L236);
SOP [L264–L267](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L264-L267),
[L293–L295](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L293-L295));
the BN coat
([Oct 28 log](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/README.md#L230))
and the Oct 28 puck
([Nov 13 analysis L23, L171](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d2d0d04daf289ed3f77ca9c634dfeeaf5e15c900/atomizer-runs/2026-11-13/README.md#L171));
where unatomized metal went on each bronze run
([Nov 13 analysis](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d2d0d04daf289ed3f77ca9c634dfeeaf5e15c900/atomizer-runs/2026-11-13/README.md#L165-L180));
the door cap
([AMAZEMET chat](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1ea7c0e22fcf15501060b6c4a0b2e68f81f962ec/atomizer-runs/2026-11-13/amazemet-chat/transcript.md#L107));
stopping a pour
([reference L154](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/repowder-reference/README.md#L154);
[Nov 13 analysis L228–L231](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d2d0d04daf289ed3f77ca9c634dfeeaf5e15c900/atomizer-runs/2026-11-13/README.md#L228-L231));
Oct 6 ([run notes](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/runs/2026-10-06.md#L259));
Oct 8 ([runs table](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13623c7961fcce12ee4d5d2033f4d8c9936/atomizer-runs/runs.csv));
bowl metal
([Oct 21 log](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5d1cf0c7fec34babb471c8691f7f4694b4132c10/atomizer-runs/2026-10-21/README.md#L323-L324),
[Oct 28 log](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/README.md#L285)).

**What the model assumes, and its checks.**
- **Route A** lumps the charge and a graphite crucible of 392 g (an 8 mm wall and a 15 mm base, estimates around the
  scaled bore). It brackets the heat loss after power-off between two cases. In one the crucible radiates straight
  to the water-cooled coil (emissivity 0.8). In the other a 10 mm ceramic sleeve sits in between. Those give 1,224
  and 334 W at 700 °C. As a check, the 3.9 kW the generator held at 1300 °C on Oct 28 implies 2.0–3.1 kW lost from
  the crucible, at 50–80 % coil efficiency (an estimate). Scaled to 700 °C that is 283–1,646 W, and the model's two
  cases, 334 and 1,224 W, fall inside that range.
- **Route B** lumps the casting and the mold, with an interface coefficient of 300–3,000 W/m²·K (estimate). Run on a
  19 mm rod, it gives SDAS of 31 µm at 300 W/m²·K and 15 µm at 3,000. Measured castings in 19 mm copper molds run
  26–59 µm (Khajeh 2011, [doi:10.14288/1.0072022](https://doi.org/10.14288/1.0072022), as Edison extracted it). The
  model matches that only at about 45–530 W/m²·K, mostly below its slow end of 300. Real molds form air gaps and warm
  up, so
  read route B's SDAS as a lower bound.
- **The SDAS rule** is λ₂ = 10 µm·(t_f/1 s)^⅓, mid-range for Al alloys (estimate). It is the rule the first answer
  used for the custom furnace, so the two compare.
- **The pour rates** come from an orifice with a 0.5 mm bore and a discharge coefficient of 0.6. That gives 1.1 g/s
  for Al at 0.19 bar and 5.6 g/s for bronze at 1.48 bar, against at least 0.8 g/s on Oct 21 (169 g in at most
  3.5 min) and 5.1 g/s (Oct 27, an average from the display and narration,
  [estimates L45](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/estimates.md#L45)).

**How the routes compare with each other and with LPBF.** The rePOWDER and custom-furnace rows are models. The
arc-melting row and LPBF's cells are ranges from Edison's first-round
[casting review](edison/small-melt-casting/answer.md). LPBF's cooling rate is from its
[absorptivity review](edison/absorptivity-calorimetry/answer.md), which gives 10⁵–10⁷ K/s for Al; the casting
review gives 10⁴–10⁷.

| Route | SDAS | Notes |
|---|---:|---|
| rePOWDER crucible, frozen in place (route A) | 43–95 µm | slowest; coarse primary intermetallics |
| rePOWDER pour into a copper mold (route B) | 17–39 µm | a lower bound; needs a fast pour |
| Custom furnace, 17 g button in its cup, or on a copper chill (§7) | about 38 and 21 µm | the first answer's model |
| Arc melting on a water-cooled copper hearth | 10–50 µm | the lab has no arc melter |
| LPBF, for comparison | 0.5–2 µm cells | 10⁵–10⁷ K/s |

No casting route reaches LPBF's cooling rate, and none needs to: the laser remelts the surface. The casting has to be
sound, homogeneous, of the right composition, and fine enough that its primary intermetallics dissolve in the laser
pool. On that last point the rePOWDER's crucible is the weakest route of all, which matters most for the Zr, Sc, Ti,
Mn and Fe alloys (§6.2).

**Heat into the machine.** An aluminum charge carries less heat than the bronze runs the chamber and cup have
survived. Melt at 800 °C holds 1.22 kJ/g above room temperature, so 250 g is 305 kJ, about half the 641 kJ of the
816 g bronze charge poured at 1300 °C on Nov 13. At 800 °C it radiates 0.22 times as much as melt at 1300 °C (model).
What wrecked the cup was not the heat but where it went: "Runs that made powder, or that left a puck in the catch
bowl, put almost no heat into the cup"
([Nov 13 analysis](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d2d0d04daf289ed3f77ca9c634dfeeaf5e15c900/atomizer-runs/2026-11-13/README.md#L268-L269)).

**Contamination between alloys.** The lab already keeps a crucible, rod, nozzle and plate for each alloy family,
cleans for about 1 h between alloys, and keeps Cu and Al residues apart because together they make thermite
([lab SOP L204–L205, L225–L226, L235](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/863a73d37526aa1a715fd4ff433a49df103b0782/SOP/atomizer-sop.md#L225-L226);
SOP [L177](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L177)).
AMAZEMET's FAQ gives 2–4 h for a full material change. A casting adds nothing new here. The plate is the bigger
source of pickup in powder:
- Mo-enriched swirls in Al-Zr-X powder atomized on a TZM sonotrode (Ekaputra et al. 2026);
- 5–10 µm carbon fibers shed into aluminum-bronze powder from a woven carbon plate (Müller et al. 2023,
  [doi:10.1088/1757-899X/1296/1/012036](https://doi.org/10.1088/1757-899X/1296/1/012036)).

Both are as Edison extracted them in the [rePOWDER casting review](edison/atomizer-melt-casting/answer.md). No study
measures carryover between alloys in a rePOWDER, so section and analyze the first casting or powder of each family by
ICP.

**Composition.** The rePOWDER's washes pump the chamber down to the gauge's floor near −850 mbar. At BYU's altitude
the standard atmosphere is about 856 mbar, so that is a few to a few tens of mbar absolute (estimate)
([lab SOP L257](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/863a73d37526aa1a715fd4ff433a49df103b0782/SOP/atomizer-sop.md#L257); the system is rated to
0.4 mbar, [charge notes L49](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c258fa11284420a054c2192d83feb57149/atomizer-charge/README.md#L49)).
Under vacuum, Zn and Mg leave fast. A vacuum induction furnace removed 6 % of the Zn from Al-6.3Zn at 1000 Pa and 953
K, and 96 % at 10 Pa and
1103 K (Smalcerz et al. 2021, [doi:10.3390/ma14216641](https://doi.org/10.3390/ma14216641)). So wash only while the
charge is solid, melt under the 150 mbar argon overpressure, and add Mg and Zn last. The first answer's Edison
[Mg and Zn review](edison/mg-zn-recovery/answer.md) found no measured losses for small melts under argon. It
extrapolated under 1 % for Zn and 1–5 % for Mg, mostly as dross, and gave starting overcharges of 3–5 % Mg and 1–2 % Zn.

**So the casting answer is:**
- **Ask AMAZEMET about its ingot-casting option first:** whether the lab's unit can take it, what mold and charge it
  uses, and whether it suits aluminum. If it can, it does route B's job with AMAZEMET's own parts.
- **Route A** for non-Si alloys, as a source of same-melt substrates and as a fallback for a composition that won't
  atomize. It needs AMAZEMET's OK and costs a rod each time.
- **Route B** only if AMAZEMET agrees to a pour with the stack out and a bigger bore.
- **Route C** on every powder run, for free.
- **The custom furnace** (§7) for Al-Si buttons and for anything the lab doesn't want to risk the atomizer's
  consumables on.

## 5. Powder: how much one run gives, what size, and how fast

**Published aluminum distributions** ([`models/atomizer_powder.py`](models/atomizer_powder.py),
[`out/atomizer_powder.json`](out/atomizer_powder.json)). Each was fitted as a split lognormal through its reported
D10, D50 and D90, and the mass in a size cut read off it:

| Source | Machine and settings | D10 / D50 / D90 (µm) | In 15–63 µm | In 20–63 µm |
|---|---|---|---:|---:|
| Singh et al. 2025, [arXiv 2510.06446](https://arxiv.org/abs/2510.06446) (JHU): pure Al | AMAZEMET induction module, BN-coated graphite crucible, stopper and overpressure pour, carbon-fiber-composite plate at 60 kHz; powder under 300 µm, 80–90 % of the charge | 42 / 70 / 159 | 40 % | 40 % |
| same: Al-13Si | as above | 44 / 80 / 162 | 30 % | 30 % |
| same: Al-33Cu | as above | 45 / 91 / 194 | 25 % | 25 % |
| same: Al-33Mg | as above | 66 / 128 / 230 | 9 % | 9 % |
| Priyadarshi et al. 2024, [doi:10.1016/j.addma.2024.104033](https://doi.org/10.1016/j.addma.2024.104033): pure Al, 60 % power | AMAZEMET co-authors (the paper doesn't name the model): 250 g of granules melted by induction in a graphite crucible at 800 °C under argon, 0.5 mm nozzle, 200 mbar pour (about 50 cm³/min), carbon-fiber plate at 60 kHz; yield "consistently exceeded 80%" | 18.2 / 31.8 / 59.1 | 88 % | 78 % |
| same, 100 % power | as above | 21.3 / 41.7 / 82.8 | 75 % | 70 % |
| Yankin et al. 2025, [doi:10.1038/s41598-025-06086-7](https://doi.org/10.1038/s41598-025-06086-7): AlSi12 | ATO Lab+ at 35 kHz, wire melted by arc (not a rePOWDER) | 38.7–44.7 / 52.3–54.7 / 66.4–72.7 | 74–84 % | 74–84 % |

Singh's and Priyadarshi's numbers were read in the papers (arXiv full text; the UCL Discovery copy of Priyadarshi's,
Table A3 and section 2.3), Yankin's in its PMC copy. Priyadarshi put the fine, narrow powder down to the slow pour,
about 50 cm³/min: "larger stream of molten metal results in coarser particles". Two more rePOWDER aluminum results
come from Edison's [powder review](edison/ua-al-powder-yield/answer.md) and weren't checked against the papers:
- induction runs of an Al-SiC composite gave at best "nearly 50" % powder, and 40 kHz was about twice as efficient as
  60 kHz (Jedynak et al. 2024, [doi:10.21741/9781644903131-17](https://doi.org/10.21741/9781644903131-17));
- in an AMAZEMET-authored study of plate coatings (2026,
  [doi:10.3390/ma19132803](https://doi.org/10.3390/ma19132803)), CuSn8 runs of about 500 g gave 80–90 %. That is
  bronze, not aluminum.

Two 2026 reports on ultrasonic aluminum powder give no yield, so neither enters the model:
- Induction-based ultrasonic runs of 7075, and of 7075 with CoCrMo from recycled AM residue, gave very spherical,
  free-flowing powder (mean sphericity 0.97, Hausner ratio 1.07). The abstract names no machine, yield or size
  distribution (Powder Technology 2026,
  [doi:10.1016/j.powtec.2025.121985](https://doi.org/10.1016/j.powtec.2025.121985); abstract only, from
  [Gazi University's repository](https://avesis.gazi.edu.tr/yayin/7ae0ccca-92e2-4099-b66b-3b6b71d6f126/toward-novel-am-feedstocks-ultrasonically-atomized-7075-and-alznmgcucocrmo-powders)).
- 3D Lab, which makes the ATO atomizers, reported a sieved fine fraction with D10/D50/D90 of 29.9/41.4/55.4 µm from
  the "final high-frequency" trials of its aluminum project, without the yield or the frequency
  ([Metal AM, 2026-11-26](https://www.metal-am.com/3d-lab-completes-ultrasonic-atomisation-research-into-advanced-aluminium-alloys-for-am/),
  read through the lab Pi). That D50 matches Solyaev's 41 µm AlSi10Mg fraction, whose fitted absorptivity
  was 0.22–0.27 (its Table 3; §3.6).

**At the lab's 40 kHz.** Lang's capillary-wave relation puts the median droplet at 0.34 times the wavelength (Lang
1962, [doi:10.1121/1.1909020](https://doi.org/10.1121/1.1909020)), so size scales as f^(−2/3). Moving a 60 kHz distribution to 40 kHz makes it 1.31× coarser, which matches AMAZEMET's own d50
ranges (35–45 µm at 60 kHz, 45–60 µm at 40 kHz). For liquid Al, Lang gives d50 = 61 µm at 40 kHz and 47 µm at 60 kHz
(σ = 0.87 N/m, an estimate within 0.80–0.91; ρ = 2375 kg/m³ near the melting point, a handbook value;
Assael et al. 2006 put the reference density's uncertainty at ±0.7 %, [doi:10.1063/1.2149380](https://doi.org/10.1063/1.2149380)). Singh's measured D50s are 1.5–2.8× Lang's (model),
probably because the melt arrived faster than the plate could atomize it (estimate). The lab's own aluminum looked
closer to Singh's
than to Priyadarshi's: groups at 40–60 and 90–110 µm (§2.3).

**The lab's one measured run points to Singh's rows.** The Oct 27 bronze is the only distribution measured on the
lab's machine (§2.3).
- Its D50 of 104 µm is 2.2× what Lang gives for bronze at 40 kHz (46 µm, at an estimated 1.2 N/m and 7,500 kg/m³).
  That is inside Singh's 1.5–2.8×.
- By Lang's (σ/ρ)^(1/3), aluminum run the same way would come out 1.32× coarser still: D50 about 137 µm, with 11 % of
  the powder in 15–63 µm. That is 17–30 g from a 300 g charge (model, `lab_bronze_check` in
  [`out/atomizer_powder.json`](out/atomizer_powder.json)).
- 10 % of the pooled bronze charge passed 63 µm.
- The furnace's maker said bronze can reach a d50 of 40–60 µm on the AUS 500, without giving the frequency
  ([Metal AM, 2021-09-27](https://www.metal-am.com/blue-power-to-showcase-ultrasonic-atomiser-at-formnext/)). At
  40 or 60 kHz that is 0.9–1.7× Lang, against the lab's 2.2×, so the lab's 104 µm isn't the machine's limit
  (Lang's 46 µm at 40 kHz from `lab_bronze_check`, and 35 µm at 60 kHz by its f^(−2/3) scaling).

So plan on the Singh rows until a weighed aluminum run says otherwise.

**Grams of 15–63 µm powder per run** (model, at 40 kHz; each cell spans 50, 80 and 90 % of the charge made into
powder):

| Distribution, moved to 40 kHz | Its D50 | 169 g (the lab's Oct runs) | 300 g (the trainer's charge) | 499 g (the rim) |
|---|---:|---:|---:|---:|
| Singh, pure Al | 92 µm | 15 / 23 / 26 | 26 / 42 / 47 | 43 / 69 / 78 |
| Singh, Al-13Si | 105 µm | 12 / 19 / 21 | 21 / 33 / 37 | 34 / 55 / 62 |
| Singh, Al-33Cu | 119 µm | 10 / 17 / 19 | 18 / 29 / 33 | 31 / 49 / 55 |
| Singh, Al-33Mg | 168 µm | 2 / 4 / 4 | 4 / 7 / 8 | 7 / 12 / 13 |
| Priyadarshi, 60 % power | 42 µm | 67 / 107 / 121 | 119 / 191 / 214 | 198 / 317 / 357 |
| Priyadarshi, 100 % power | 55 µm | 51 / 81 / 91 | 90 / 144 / 161 | 149 / 239 / 269 |

At 60 kHz as published, the same 300 g charge gives 13–107 g on Singh's distributions and 113–237 g on Priyadarshi's.

![Grams of 15–63 µm powder from one 300 g charge at 40 kHz for each distribution, against what a pad and one
composition need](img/powder-per-run.png)

**What that feeds** (estimates from geometry, at a packing of 0.5 and 2.7 g/cm³):
- One 60 µm layer on a 20 × 20 mm face: 0.03 g.
- What a hand spreader pushes across a 25 mm face: about 0.5 g a pass, most of it not reusable.
- A 10-layer pad: about 5 g.
- A 10 mm calorimetry cup filled 1 mm deep: 0.1 g.
- One load of FT-1's 25 mm sleeve: 15 g ([`fast-track/README.md`](../fast-track/README.md)).

So even the worst row, Al-33Mg at 4–8 g from a 300 g charge, covers a calorimetry cup and single layers, and a pad
only at the higher yields. The other Singh rows give 18–47 g, three to nine pads or one to three FT-1 loads, and
the Priyadarshi rows dozens of pads. Four things to keep in mind:
- The lab's runs so far probably haven't reached even the 50 % column (estimate, from notes such as "little
  powder"). No aluminum powder has been weighed (§2.3).
- A 63 µm sieve throws away most of a Singh-like run (model).
- The pour rate probably isn't what holds the lab back. Priyadarshi credited their fine powder to a slow pour of
  about 50 cm³/min, about 2 g/s of liquid Al. The lab's Oct 21 pour moved 169 g in at most 3.5 min, so 0.8 g/s or
  more, and the orifice model gives 1.1 g/s at the lab's 0.19 bar (§4): the same order. Their pour pressure, 200 mbar
  through a 0.5 mm nozzle, matches the lab's 0.19 bar. The lab's nozzle size isn't recorded.
- What the lab's own run notes blame is placement and timing
  ([`runs.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13623c7961fcce12ee4d5d2033f4d8c9936/atomizer-runs/runs.csv)):
  - the plate too far from the stream, or too low;
  - the stream landing on the upper sonotrode;
  - the vibration starting after the pour;
  - too little amplitude for a carbon-fiber plate.

  After Oct 21 the notes ask for a gauge to set the plate height the same way every run. Oct 22, with the plate
  nearly in place, "went a lot better".
- AMAZEMET's 1.5:1 booster gives the finest powder, but it "needs good wetting and a slow controlled pour"
  (SOP [L132](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L132)).

**How fast.**
- **The pour.** 0.8 g/s or more on Oct 21 and 1.1 g/s by the orifice model, so a 300 g charge pours in about 4–6
  min (model).
- **One run, end to end.** AMAZEMET's trainer: "Full run with cleaning and prep: ~1 h for Al"
  ([timestamps L304](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/timestamps.md#L304)).
  The lab's Oct 21 run took 25 min from the cold wash to the pour and "about … 35 minutes to do the whole run", then
  2 h of clean-up
  ([Oct 21 log](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5d1cf0c7fec34babb471c8691f7f4694b4132c10/atomizer-runs/2026-10-21/README.md#L196-L222)).
- **A change of alloy.** About 1 h of cleaning
  ([lab SOP L235](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/863a73d37526aa1a715fd4ff433a49df103b0782/SOP/atomizer-sop.md#L235)),
  or 2–4 h with purging by AMAZEMET's FAQ.
- **Per day.** Two aluminum runs of one alloy, or one new composition with its change (estimate). That makes two to
  five compositions a week if every run atomizes (estimate). The lab managed three aluminum runs in a day only with
  the trainer, on Sep 29
  (SOP [L304–L306](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L304-L306)),
  and one a day since
  ([`runs.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13623c7961fcce12ee4d5d2033f4d8c9936/atomizer-runs/runs.csv)).
- **Argon.** About ten runs per cylinder by the operator's estimate
  ([Oct 20 notes](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5d1cf0c7fec34babb471c8691f7f4694b4132c10/atomizer-runs/2026-10-20/README.md#L87-L88)),
  or 11–18 from the cylinder gauge at 100–160 psi a run
  ([`argon.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5d1cf0c7fec34babb471c8691f7f4694b4132c10/atomizer-runs/2026-10-20/argon.md#L55)).

## 6. The options in detail

### 6.1 Rank 1: atomizer powder on the hot block (issue options 2 and 3, and the heated cup)

**What you do.**
1. Atomize one 250–300 g charge of the composition (§5).
2. Keep a substrate from the same melt:
   - the catch bowl's puck, if the run leaves one (route C, §4);
   - otherwise a slug frozen in the crucible (route A, no Si) or a chill ingot (route B) from a casting run of the
     same charge material.

   Slice it 1–2 mm thick, grind it flat and bead-blast it (estimate).
3. Sieve the powder under 63 µm, the cut the lab already makes, and under 45 µm for thinner layers.
4. Set the slice flush in a pocket of the same depth in a top plate on the hot block. Hold it at 400 °C under argon
   cover (and use a second slice at 300 °C once calorimetry shows the powder absorbs about 0.20, §3.6), and spread one
   layer with a straight-edge blade over a 50–63 µm shim frame. That spread layer melts down to about 25–30 µm (§3.6).
5. Lase single tracks, then hatched single layers, at the powers and speeds the window search opens for that alloy
   (§3.6).
6. Build 3–10-layer pads by adding a 25 µm shim a layer, so the layers settle at about 25 µm, as LPBF's own layers
   do (estimate).
7. Measure the powder's absorptivity in a 10 mm calorimetry cup on its own insulated holder (rank 3).

This covers the issue's "small heated cup": a shallow pocket that holds a slice and a frame. A deep cup of loose
powder only tells you absorptivity (§6.5).

**What it tells you**
- Whether the real feedstock consolidates at 200 W: balling, lack of fusion within a layer, denudation and spatter.
- Cracking in layers made from powder, counted per mm of line on pad sections (Hyer's method, §8).
- The powder's own absorptivity, about twice a bare surface's (Trapp 2017).
- Cell size, primary intermetallics, pore types and hardness.
- The powder's size, shape, satellites and oxide, which no casting option sees.

**How well it predicts LPBF**
- **The closest of the options.** It uses the powder LPBF would use, in layers of LPBF thickness, at LPBF scan
  speeds.
- **Ultrasonic powder at 200 W has printed dense AlSi10Mg.** Medapati et al. (2026,
  [doi:10.2351/7.0001913](https://doi.org/10.2351/7.0001913)) atomized recycled AlSi10Mg in two ultrasonic systems
  and built 10 × 10 × 4 mm cubes on a 200 W One Click Metal machine. The run used 180 W, 1.2 m/s, 20 µm layers and
  0.11 mm hatch. All the cubes were more than 99.3 % dense (the density is from the abstract; the settings are as
  Edison extracted them, [powder review](edison/ua-al-powder-yield/answer.md)). That is a build, not a screen, but
  it shows the powder route and the power class work together for the reference alloy. Their set comes to about
  132 mm²/s (1.2 m/s × 0.11 mm), past the windows' margin: at 20 µm and 200 W they allow AlSi10Mg 85 mm²/s on a
  25 °C plate, with the hatch held to 68 µm ([`out/windows_200w.csv`](out/windows_200w.csv)). With the lab's 76 µm
  spot (Edison's extract gives none for theirs), the model gives the set Tang sums of 1.06 at A = 0.20 and 0.77 at
  0.26 on a 25 °C plate, and 0.66 at 0.20 on a 200 °C one. Their ultrasonic powders had D50s of 49 and 52 µm and
  their gas-atomized powder 44 µm (Edison's extract), for which Solyaev's fits give about 0.15–0.24 and 0.20–0.26
  (§3.6). Over those bands the sum runs 0.76–1.56 on a 25 °C plate and 0.48–0.96 on a 200 °C one
  ([`out/medapati_check.json`](out/medapati_check.json)). On a cold plate that spans Tang's own limit of 1, as
  Kempen's dense sets did (1.01 and 1.11, §3.2), and on either plate it is past the 0.45 margin the windows keep.
  Yet every cube was dense. So either the model is conservative for AlSi10Mg builds, the plate was heated (Edison's
  extract gives no plate temperature), or the settings as extracted are off. Rank 3's calibration tells which.
- **One layer misses what stacking does:** lack of fusion between layers, heat build-up, in-situ aging, residual
  stress and liquation in reheated layers. Pads of 3–10 layers catch part of it. Rank crack resistance on pads, not
  on single tracks: Del Guercio et al. (2024, §6.2) saw single tracks stay crack-free at settings where LPBF cubes
  cracked.
- **The substrate dilutes the first layers.** On a substrate of another composition, the first layer is 67–86 %
  substrate. It takes 10–30 layers to reach 98 % of the powder's composition (Böhm et al. 2020,
  [doi:10.3390/met10091222](https://doi.org/10.3390/met10091222)). A same-melt slice removes that. The pool still
  remelts some of the casting, with its coarse intermetallics, so read cracks and cells from the top of the layer
  and from the pads.
- **A hot block cools the pool more slowly than an LPBF plate.** At the same power and speed, a 300 °C block cools a
  pool about 1.7× slower than a 200 °C LPBF plate, and a 400 °C block about 3.4× slower. Cells come out about 20 %
  and 50 % coarser (estimate, §3.6).
- **The block also ages the layer.** The soak lasts minutes, against hours in an LPBF build, so it ages less than a
  build on a heated plate does (§6.4). Velikajne 2026 saw 7075 lose about 1 wt% Zn and 0.3 wt% Mg in builds at
  every preheat up to 400 °C.
- **Powder from these runs may carry more oxide than a commercial lot.** The chamber read 352 ppm O₂ during the Nov 13
  pour, against the SOP's purge limit of 29 ppm (§2.1, §2.2), and no powder's oxygen has been measured. Measure it
  before reading porosity as an alloy effect.

**Hardware beyond what the lab owns** ([`out/costs.json`](out/costs.json))

| Item | Cost | Basis |
|---|---|---|
| 200 W laser station: L1b laser, L3 scan head, L4 lens, L5b RTC4 card, supplies and cables, L8 window, L9 power check, L10 chiller, PC and Pi I/O, E1 box, S1/S5/S6 interlocks, three pairs of S2 eyewear, labels, G1–G4 argon and HEPA | **$10,500–15,500** | parts.csv rows; $2,500–5,500 of it is the rows' own estimates (chiller, PC, safety relay, argon, cables) |
| Hot block: H2 controller with an independent limit, H3 thermocouples, H4b standoffs, four cartridge heaters, a drilled block | **$740–1,500** | parts.csv rows, search-result prices for the heaters, an estimate for the block (§6.4) |
| Powder-layer kit: a pocketed top plate, shim frames and blade, a No. 325 (45 µm) sieve, a powder calorimetry cup, and the powder-safety rows S13–S21 | **$2,500–6,000** | the sieve at $74.50 (a 2026-10-07 search result in byu-vcl's sieve order, [Gilson V3SF](https://www.globalgilson.com/3-inch-sieve-all-stainless-full-height-number-325)); estimates for the plate, frames and cup; parts.csv for S13–S21. The S20 vacuum is $0 if the room's explosion-proof vacuum is listed for Class II, Division 1, Group E dust (§2.5), and about $3,000 if not |
| A working collection cup for the atomizer, which any powder run needs first, whichever option is chosen. Repairing the stock cup, building the lab's B′ 316L cup, and buying one were all still open on 2026-12-12 (§2.2) | about $200–1,000, not in the total | the cup README's comparison ([L43](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/eb6ebcaca82ba92e0f82489074e45fd3322b2da8/atomizer-collection-cup/README.md#L43)): $260 in generic parts for a repair, $198 for a catalogue KF-nipple cup as a stopgap, and about $1,000 for B′, every line priced on 2026-12-05; AMAZEMET's spares, plates, boosters and consumables are left out |
| **Total** | **about $14,000–23,000** | the station, hot block and powder-layer kit |

**Safety**
- **Laser.** The Class 4 beam stays inside a Class 1 box with an interlocked lid (E1, S1, S5), as in the fast-track
  [safety kit](../fast-track/day0/safety-equipment.md). Use LG1 eyewear for alignment, and get the LSO's approval
  first.
- **Back-reflection.** Aluminum absorbs only 5–20 % of the beam and reflects the rest (§3). Light that comes back up
  the beam path can damage the fiber laser itself. The lab's
  [back-reflection study](../analysis/optics/back-reflection/README.md) (#454) found:
  - at 400 W, a polished plate square to the beam sends 309–357 W back into the lens;
  - at the nearest scanned point, a ground or as-machined face puts about 0.2–2 W into the fiber's core, and a
    bead-blasted one about 0.04 W;
  - even a smooth conduction-mode pool may return up to 0.2–2 W (its upper-bound estimate).

  So:
  - bead-blast every slice and calorimetry disk, and never lase a ground or polished face;
  - tilt only in the directions the study gives;
  - check the laser's back-reflection status bit before arming;
  - start each test with 50 W lines, and never park the beam.

  A powder layer scatters more than a blasted face, so this rule set covers it (estimate).
- **Fine aluminum powder** is a combustible metal dust under NFPA 484, 652 and 660
  ([`safety.md`](../safety.md) §7). AlSi10Mg tested at Kst 151 bar·m/s with an MIE of 80 mJ, pure Al at 4 mJ, and
  LPBF condensate below 1 mJ. Precautions:
  - ground and bond everything, and use non-sparking tools;
  - sieve in a closed, grounded stack with a lid and pan (the lab has no glovebox,
    [`inventory.csv`](../pareto/byu-built/inventory.csv) GB1);
  - store powder sealed and dry;
  - keep the room's Class D extinguisher and dry sand at hand;
  - don't dry-sweep; use a vacuum listed for combustible metal dust (S20);
  - wear the FR coat (S15) and a respirator.

  The lab's powders have no layer-ignition temperature on record. So spread powder only inside the frame, under
  argon cover, and keep loose powder off the 300–400 °C block (estimate).
- **Hot surfaces.** Use S24 gloves, hot-surface labels, the block's independent limit controller, and ceramic
  standoffs to keep heat off the box's seals.
- **Molten aluminum in the atomizer.** The rePOWDER's own procedure applies:
  - dry charges and tools;
  - argon at overpressure;
  - open the door at or below 400 °C
    ([SOP L264](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/sop.md#L264));
  - face shield and gloves at the bowl.

**Time to a first result**
- **On the lab's shelf AlSi10Mg (about 250 g).** Single layers at first light on a 25 °C plate: AlSi10Mg is one of
  the two alloys that opens there at 174 W (§3.6). The station takes 2.4–6.9 weeks, as FT-0
  ([`fast-track/README.md`](../fast-track/README.md)). On the hot block, 1–2 weeks after that (estimate).
- **On a new composition.** It waits on the atomizer. First a working cup: a repair, a stopgap, or B′, which is
  designed but not ordered (§2.2). Then the O₂ check. Then an aluminum recipe whose powder is weighed: two to five
  runs, each weighed and sieved before the next is set up, so 1–3 weeks (estimate). No firm date can be given until
  the cup is chosen and ordered; §8's plan puts the first new compositions at weeks 8–12.

**Repo results it reuses**
- [`meltpool_200w.py`](models/meltpool_200w.py)'s `hotlayer` mode (§3.6) and
  [`atomizer_powder.py`](models/atomizer_powder.py) (§5).
- The hot block's sizing (§6.4).
- The fast-track station: [`parts.csv`](../fast-track/parts.csv), the [day-0 safety kit](../fast-track/day0/README.md),
  the [execution plan](../fast-track/execution-plan.md), and FT-0's hand-spread layer and 48 mm spreader bar.
- The powder-hazard data in [`safety.md`](../safety.md) §7.
- The atomizer's training SOP and run records (§2), and the B′ cup design.
- [`kou_index.py`](models/kou_index.py) and Hyer's Al–Si calibration series (§6.2, §8).

### 6.2 Rank 2: cast-and-lase from the same melt (issue options 1 and 4)

**What you do.**
1. Cast each composition in the rePOWDER by one of the routes in §4:
   - a slice of a charge frozen in the crucible (route A, not for Si alloys);
   - a 100–150 g chill ingot (route B);
   - the catch bowl's puck from a powder run (route C).
2. Section, grind and bead-blast the castings to one finish.
3. Lase on each one:
   - Single tracks at 174 W and 0.1–1.0 m/s.
     - At 200 W, the model's 0.1 m/s tracks pass King's keyhole margin in five of the eight alloys (King's number
       23–31 against the margin of 22.5; the threshold is about 30). At the 174 W the optics deliver, they pass it
       in three (model, `king` in [`out/tracks_200w.csv`](out/tracks_200w.csv); §3.1).
     - On the hot block at T0*, all eight also pass Gan's keyhole number (Ke 16–28 against the conduction limit of
       12), and so does AlSi10Mg at 0.5 m/s (Ke 12.4; model, `Ke` in the same file).
     - So the slow tracks show which alloys keyhole at 0.1 m/s.
   - 5 × 5 mm pads at 50–80 µm hatch. These add the overlap and restraint a single track lacks, and the crack
     ranking comes from them.
   - The same tracks and pads at 25 °C and 200 °C, then at the pool-matching preheat on the hot block (§6.4).
4. Calibrate absorptivity by calorimetry on disks cut from the same castings (rank 3).
5. Age the tracks on the hot block under argon, with its thermocouple.

**What it tells you**
- **Solidification-crack susceptibility at LPBF cooling rates.** Count cracks per mm of line on pad sections (Hyer's
  method, §8) and per mm of track. Rank them against Kou's index |dT/d(f_S^½)| from a Scheil calculation.
  - The index can't see grain refiners (Zr, Sc, Ti, TiB₂). They stop cracking by making the grains equiaxed, not by
    changing the freezing path (Edison's [crack-index review](edison/crack-indices/answer.md)).
  - Compositions that rely on a refiner are where an experimental screen adds the most.
- **Melt-pool width, depth and shape** against power, speed and preheat. These calibrate absorptivity and the model
  for each alloy, so later LPBF parameters start from data.
- **Porosity type:** keyhole pores in the slow tracks, pores where a keyhole meets coarse intermetallics (below), and
  gas pores carried over from the casting.
- **Microstructure:** cell size, columnar or equiaxed grains (Zr, Sc or Ti-B refiners), and primary intermetallics,
  by SEM and EBSD.
- **Hardness:** as lased, and after direct aging. Direct aging is how Al-Zr, Al-Sc and Al-Ce LPBF alloys get their
  strength.
- **It works for a composition that won't atomize,** or before the atomizer makes aluminum powder again.

**How well it predicts LPBF**
- **Crack ranking: good for solidification cracking within an alloy family.**
  - Hyer et al. (2021, [doi:10.1016/j.actamat.2021.116698](https://doi.org/10.1016/j.actamat.2021.116698)) printed
    six Al–Si binaries (0.5, 1, 2, 4, 12.6 and 16 % Si). Al-1Si and Al-2Si cracked, Al-0.5Si showed hairline
    cracks, and 4 % Si and up didn't. The computed Kou index was large for the first three and small for the rest,
    though it peaked at 0.5 % rather than at 1–2 %.
  - Wimmer et al. (2023, [doi:10.1007/s40964-023-00523-7](https://doi.org/10.1007/s40964-023-00523-7)) mixed 2, 4
    and 6 wt% of fine Si powder into 7075 powder and built 5 × 5 × 0.5 mm³ cuboids on a test bench. Cracks fell as
    Si rose, and 4 wt% Si and up was crack-free. Their Kou index, taken to f_S^½ = 0.97, fell about 65 % at 2 wt% Si
    and barely moved after that. So it caught the trend but not the line between 2 and 4 % (checked against the
    paper).
  - Both were LPBF builds, Wimmer's only 0.5 mm tall and from blended powder. Neither was a remelting screen.
  - Laser remelting itself has been used to screen:
    - Al-Cu 224 with TiB (Pourkhorshid et al. 2025, next bullet);
    - Al-Ce (Roseiro et al. 2026, [doi:10.1007/s13632-026-01350-2](https://doi.org/10.1007/s13632-026-01350-2));
    - Al-1.5Fe (Bertelli et al. 2011, [doi:10.1016/j.optlaseng.2011.01.007](https://doi.org/10.1016/j.optlaseng.2011.01.007));
    - AlSi10Mg with and without Ni (de Moura et al. 2022,
      [doi:10.1007/s00170-022-09263-4](https://doi.org/10.1007/s00170-022-09263-4)).
- **This screen has a close published precedent.** Pourkhorshid et al. (2025,
  [doi:10.3390/ma18030516](https://doi.org/10.3390/ma18030516)) did it on five Al-4.5Cu (224) alloys (checked
  against the paper).
  - **Method.** They cast the alloys, with and without TiB added as Al-5Ti-1B, into 4 mm copper-mold plates. They
    sand-blasted and ground coupons and set them on the build plate of an SLM 125. Then they lased single tracks
    (370 W, 100 µm spot, 0.3–0.7 m/s) and 20-track pads (130 µm hatch).
  - **Results.** The two alloys without TiB cracked in every pool. In the base alloy, 0.34 % Ti stopped it. The other
    variant needed 0.65 % Ti: at about 0.3 % its single tracks showed light cracks while its pad cracked badly.
    Grains fell from 13–15 µm to 5.5 and 3.2 µm.
  - **Limits.** They didn't print the alloys. They name the missing powder, thermal cycling and layer overlap as the
    study's limits.
  - It also shows that an LPBF machine will lase cast coupons set on its build plate.
- **Microstructure and hardness carry over, but hardness reads about 20 % low.** Ge, Calderon and Taheri-Mousavi
  (2026, [doi:10.1016/j.matdes.2026.116142](https://doi.org/10.1016/j.matdes.2026.116142); open version
  [arXiv 2407.06138](https://arxiv.org/abs/2407.06138)) tested this on an Al-2.73Ni-3.19Zr-2.34Er alloy (checked
  against the arXiv text).
  - **Scanned sheet.** They induction-melted the alloy, rolled it to 2 mm sheet, and laser-scanned multi-track areas
    on room-temperature sheet: 400 W at 0.3 m/s with a 70 µm beam, and 350 W at 1.1 m/s with a 100 µm beam on an
    EOS M290.
  - **LPBF cubes.** They compared these with cubes of the same alloy (350 W, 1.1 m/s, 70 µm beam, 200 °C plate),
    printed from ultrasonically atomized powder, the lab's own powder route.
  - **Results.** Grain and phase sizes matched within 20 % at SEM and TEM scale, though the pools differed in shape.
    Both scanned areas measured about 113 HV against 142 HV for the cubes, 20 % softer, which the authors put down to
    thermal history and phase fractions. A second alloy dropped the same way.
  - So read hardness on a casting as a ranking, tested on two alloys so far, not as an LPBF value.
  - Carnegie Mellon had described a similar format in 2017: arc-melted buttons, up to 16 at a time in a printer,
    lased with tracks and pads
    ([CMU news](https://engineering.cmu.edu/news-events/news/2017/08/10-webler-industrial-heating.html)). No
    comparison against printed parts was reported.
  - A DLR group used castings as the first experimental filter for aluminum alloys made from scrap mixtures. It cast
    and remelted the candidates that its CALPHAD and machine-learning screen picked and ran laser line scans on them
    at different solidification rates. Only then did it make powder, of one composition, for in-situ LPBF under
    synchrotron microtomography (Euromat 2025 talk, [abstract](https://elib.dlr.de/215298/); not peer-reviewed, no full
    text).
- **A patent claims a similar coupon screen as a step in making powder.** US 12,422,424 B1 (Tailored Alloys LLC,
  granted 2025-09-23, [USPTO copy](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12422424)) claims
  methods of producing feedstock powder for melt-based AM (read from the patent's claims and examples).
  - **The claims.** A region of a coupon of the alloy is laser-melted at one energy and remelted at another
    (claim 1), or melted over several cycles (claim 5). The melted volumes are checked for defects such as cracks,
    for changes in grains, precipitates and texture, and for hardness. The alloy is then rendered into a
    fine-grained, homogeneous form (claim 1) or into powder (claim 5). Dependent claims add coupons made by induction
    or arc melting (claim 7), and a second heat source to preheat the region (claim 2).
  - **The examples.** They lase arc-melted Cu-Nb-Ti and another Cu alloy on an AconityONE, and S7 tool steel. They
    compare the remelted structure with what LPBF typically gives, not with builds of the same alloys. The S7 example
    agrees with Del Guercio's lesson: hatched and remelted S7 cracked, while single lines without overlap at the
    lowest energy didn't.
  - **For the lab.** The claims put the coupon screen before the powder. Rank 1 makes the powder first, and this
    option, followed by atomizing what passes, follows the claimed order. Whether either falls within the claims is
    a question for BYU's technology transfer office, which wasn't asked.
- **Published index values for the reference alloys.**
  - Kou (2021, [doi:10.3390/met11091442](https://doi.org/10.3390/met11091442)) computed his index with Pandat's PanAl
    database and Scheil, up to f_S^½ = 0.99 (his Figure 7, checked against the paper):

    | Alloy | Kou index (°C) |
    |---|---:|
    | 6061 | 4,848 |
    | 7075 | 4,152 |
    | 2024 | 3,309 |
    | 2014 | 2,564 |
    | 2219 | 1,649 |

    That matches the order in which they crack in welds, and the first three all crack in LPBF.
  - Thermo-Calc's TCAL6 gives 6,504 °C for 7075 (Li et al. 2020,
    [doi:10.1007/s11661-020-06073-9](https://doi.org/10.1007/s11661-020-06073-9)). So values from different
    databases can't be mixed.
  - Hyer's index for binary Al–Si falls from 5,875 °C at 0.5 % Si through 2,292 at 1 %, 945 at 2 % and 449 at 4 %, to
    95 at 10 % and 0 at the eutectic.
  - No published values were found for AlSi10Mg, Al-Mg-Sc-Zr, Al-Ce, Al-Fe or Al-Mn-Cr-Zr.
  - An unpublished 2026 validation that Edison read (no public copy found) scored 101 published Al alloys as crack or
    no crack. It reached 70 % balanced accuracy with classic Scheil (thresholds 1,468–1,664 °C, TCAL9), and 80 % with
    a solute-trapping Scheil (threshold 2,212 °C). `models/kou_index.py` uses classic Scheil, so expect the lower
    figure. From Edison's [crack-index review](edison/crack-indices/answer.md).
- **A free check on the index, and why Hyer's peaked at 0.5 % Si.**
  [`models/kou_index.py`](models/kou_index.py) computes Kou's index from any tabulated Scheil curve, such as a
  Thermo-Calc export. The lab already runs Thermo-Calc on BYU's HPC
  ([`alloy-databases.md`](../../alloy-databases.md)).
  - **Against Hyer's values.** For binary Al–Si, a closed-form Scheil with a straight liquidus, sampled at 1 K,
    comes within −4 % to +20 % of Hyer's Pandat values (model, `out/kou_index.json`):

    | Si (%) | This model (°C) | Hyer (°C) |
    |---:|---:|---:|
    | 0.5 | 5,860 | 5,875 |
    | 1 | 2,576 | 2,292 |
    | 2 | 1,128 | 945 |
    | 4 | 459 | 449 |
    | 10 | 91 | 95 |

  - **Why the peak sits at 0.5 %.** Hyer's index peaked at 0.5 % while 1 % and 2 % cracked. The index is largest for
    the composition whose eutectic starts right at the cutoff. At Kou's cutoff, f_S^½ = 0.99, that is 0.42 % Si. At
    0.97 it moves to 1.1 %, and at 0.95 to 1.7 %, between the two alloys that cracked (model,
    [`out/kou_index.json`](out/kou_index.json)).
  - Rapid solidification also traps solute, which this Scheil model leaves out. So compute the index at more than one
    cutoff, and let the Al–Si calibration pads pick the one that fits pads made at these cooling rates.

![Kou's index for binary Al–Si against composition at three cutoffs, with Hyer's values and LPBF results](img/kou-index-cutoff.png)

- **Single tracks under-call cracking, so rank on pads.** Del Guercio et al. (2024,
  [doi:10.1007/s43939-024-00154-x](https://doi.org/10.1007/s43939-024-00154-x)) lased single tracks on 10 mm × 0.5 mm
  AA2024 disks.
  - **Setup.** A 200 W laser with an 80 µm spot, close to this station's. Their beam was pulsed point by point
    (120 µs per point, 0.1–0.4 m/s equivalent) rather than continuous.
  - **Results.** Tracks at the two closest point spacings (15 and 30 µm) didn't crack, yet LPBF cubes built at
    30 µm did. The trend carried over (15 µm was crack-free in both), but builds cracked more easily. They put it
    down to the far larger number of last-to-freeze regions in a build, any of which can crack where it meets a
    high-angle grain boundary.
  - Multi-track pads on bulk 6061 did crack, at 15–37 cracks/mm² (Sonawane 2021, PhD thesis,
    [theses.fr/2021GRALI062](https://theses.fr/2021GRALI062)).
  - So rank alloys on pads, read a crack-free single track as weak evidence, and expect builds to crack more than
    pads.
- **Melt-pool size: within about 10 %.** Bogdanova et al. (2024,
  [doi:10.3390/jmmp8010007](https://doi.org/10.3390/jmmp8010007)) lased bare, ground AlSi10Mg plates at 325–375 W and
  0.3–1.2 m/s with an 80 µm spot (checked against the paper).
  - Pools on an LPBF-built plate came out wider and deeper than on a gravity-cast one every time, by 10 % on average.
    The authors concluded that cast plates will do for pool size and model checks.
  - NIST's AM Bench used bare plates (IN625, not Al) because their tracks match single-powder-layer tracks in length
    and cooling rate without the powder variables (Lane et al. 2020,
    [doi:10.1007/s40192-020-00169-1](https://doi.org/10.1007/s40192-020-00169-1)).
- **The lab's version would sit closer to LPBF than most published remelting.** Published laser remelting of Al cools
  at 10⁴–10⁵ K/s (de Moura 2022: 1.3–5.0 × 10⁴ K/s; Edison's [remelting review](edison/lsr-surrogate/answer.md)),
  mostly with larger spots and slower scans. The single-mode 76 µm spot at 0.5–1.0 m/s gives 0.5–18 × 10⁶ K/s, the
  low end on a 400 °C plate (model).
- **What it misses:** lack of fusion between layers, heat build-up and in-situ aging, oxide and moisture from powder,
  and liquation cracking in reheated layers.
  - Wimmer 2023 saw signs of liquation cracking in LPBF 7075: curved crack flanks, with Cu, Mg, Zn and Si segregated
    next to them.
  - Liquation needs a layer that the next one partly remelts, which a single track on a casting only roughly
    imitates. Wimmer's single 7075 tracks did crack at their centers (checked against the paper).
  - Pads catch some of it. Rank 1's powder pads and real LPBF catch the rest.
- **The casting's own intermetallics, a bigger problem in the rePOWDER's slow castings.** An LPBF pool is liquid for
  about 0.1–2 ms at 0.5 m/s (model: pool length over scan speed in [`out/tracks_200w.csv`](out/tracks_200w.csv)),
  so coarse primary Al₃Zr, Al₃Ti, Al₆Mn or Al₁₃Fe₄ from a slow casting may not dissolve.
  - Al₃Zr can dissolve at a pool's center and survive or re-form at its edges (Michi et al.,
    [doi:10.1080/09506608.2021.1951580](https://doi.org/10.1080/09506608.2021.1951580)).
  - Laser tracks refined Al₁₁Ce₃ in cast Al-Ce about tenfold (first-round casting review, next bullet).
  - Atomized powder keeps Zr and Sc in solution instead. So a refiner that works in powder may look weaker on a
    casting (from Edison's first-round [casting review](edison/small-melt-casting/answer.md)).
  - A slug frozen in the crucible has an SDAS of 43–95 µm, and a 100–150 g chill ingot 17–39 µm, a lower bound
    (model, §4). That makes route B the casting to lase when a refiner is in play.
  - Coarse intermetallics also make pores. Guo et al. (2026,
    [doi:10.1016/j.addma.2026.105229](https://doi.org/10.1016/j.addma.2026.105229)) watched single tracks on an
    as-cast Al-Ni-Ce-Mn-Fe alloy and on rolled 6061 with synchrotron X-rays. Where the keyhole met the casting's
    large columnar intermetallics it made a new kind of pore, and the effect faded over the first layers as the
    structure homogenized (from the abstract).
  - So read cracks and microstructure only from tracks and pads in conduction mode, count pores at intermetallics
    apart from the rest, and check at least one composition against rank 1's powder pads.

**Hardware beyond what the lab owns**

| Item | Cost | Basis |
|---|---|---|
| Laser station and hot block | **$11,500–17,000** | as in §6.1 |
| rePOWDER casting kit: a KF-50 blank, centering ring and clamp to close the cone with the cup off, a copper chill mold for the catch bowl's place, BN aerosol, metallography consumables, heat gloves (S24) | **$640–1,500** | estimates for the blank, mold and metallography; search-result prices for the BN; parts.csv for S24 ([`out/costs.json`](out/costs.json)) |
| AMAZEMET consumables: crucibles, sealing rods, a 1–2 mm nozzle for route B | not priced here | AMAZEMET's prices are left out |
| Characterization: SEM/EBSD, microhardness, ICP-MS | facility fees | BYU shared facilities (§2.5): ICP-MS is $35/h for BYU users, and a polishing lab and a micro-hardness indenter are listed in the lab's proposal; the rest isn't priced |
| **Total** | **about $12,000–18,500** | station, hot block and casting kit |

**Safety**
- **Laser:** as in §6.1. Bead-blast every casting face.
- **Fume:** remelting Al, Mg and Zn makes a fine condensate. Run argon cover (G1–G3) and exhaust through the HEPA
  (G4).
- **Molten aluminum in the rePOWDER.** It stays inside the machine's own vessel, interlocks and argon. Specific
  precautions:
  - dry the charge;
  - preheat and dry the chill mold, since molten aluminum that meets water can explode as steam;
  - open the door only at or below 400 °C (§4);
  - follow the trainer's warning about Si alloys frozen in the crucible.
- **Powder:** no loose powder on the laser side, but the fume condensate on the HEPA filter is a fine aluminum dust.
  Handle the filter as the filter section of
  [`safety.md`](../safety.md#72-filter-and-cyclone-the-controlled-oxidation-window) says: passivate fresh condensate
  before vacuuming it.

**Time to a first result**
- **Castings.** Once AMAZEMET agrees in writing and the O₂ check passes. Route A doesn't need the cup.
- **First tracks.** At first light (§6.1).
- **First ranked compositions.** 2–4 weeks after first light (estimate).

**Repo results it reuses**
- [`process_model.py`](../fast-track/analysis/configurations/process_model.py) and
  [`meltpool.py`](../fast-track/process/meltpool.py), with the AlSi10Mg absorptivity fit.
- The commissioning ladder in [`process/README.md`](../fast-track/process/README.md) §2 (rung 1 is bare 6061).
- The spot from [`lasers.py`](../fast-track/analysis/configurations/lasers.py) and
  [`analysis/optics/`](../analysis/optics/).
- [`repowder_casting.py`](models/repowder_casting.py) (§4) and [`kou_index.py`](models/kou_index.py).

### 6.3 Rank 3: absorptivity and window mapping (issue option 4)

**What you do.**
1. **Bulk calorimetry.** Cut a 10 mm disk 0.5–0.6 mm thick from each casting and bead-blast it like the casting's
   face. Use Trapp's method as Edison's [absorptivity review](edison/absorptivity-calorimetry/answer.md) lays it out:
   - a porous alumina holder;
   - two 76 µm type K thermocouples on the back;
   - a 5–6 mm track;
   - A = m∫c_p dT/(P·L/v), with a back-extrapolated temperature.

   The method had about 8 % uncertainty, measured on pure copper rather than aluminum (Gargalis et al. 2021,
   [doi:10.1016/j.jmatprotec.2021.117130](https://doi.org/10.1016/j.jmatprotec.2021.117130)). At 200 W, 0.5 m/s and
   A = 0.10, one track puts in A·P·L/v ≈ 0.22 J and warms a 0.12 g disk by about 2 K (calculation).
2. **Powder calorimetry.** Do the same with a 10 mm cup holding 0.1 g of each powder, after Boley et al. 2016 (§3.2a).
   Measure each sieve cut on its own: in Solyaev's sieved AlSi10Mg, absorptivity fell from about 0.37 at a d50 of
   28 µm to about 0.13 at 63 µm (§3.6).
3. **Pool sizes.** Section single tracks at 0.1–1.0 m/s and 25–400 °C. Fit each alloy's absorptivity, then rerun the
   window search of §3.2 and §3.6 with the fitted values.

**What it tells you.** The absorptivity that every window in §3 depends on, measured on the lab's own powders and
surfaces. It also gives a fitted pool model for each alloy, and where keyholing starts.

**How well it predicts LPBF**
- **It predicts the process window, not cracking or density.**
- **One number swings the thin windows.** The model's bare-surface value of 0.10 sits in a measured spread of
  0.08–0.20, and its powder value of 0.20 is a fit to 15 AlSi10Mg tracks (§3.2a). On a 300 °C block, a powder at 0.15
  instead of 0.20 closes two of the eight alloys (§3.6). A coarse 15–63 µm cut of atomizer powder may sit anywhere in
  about 0.11–0.23 (§3.6).
- **Cast plates will do for pool size.** Pools on cast plates came within about 10 % of those on LPBF-built plates
  (Bogdanova 2024, §6.2).

**Hardware:** a calorimetry cup and thermocouples ($50–150, estimate, in the powder-layer kit), on the station, and
the hot block (§6.4, $740–1,500) for the tracks at 300–400 °C.

**Safety:** as in §6.1. The powder comes in tenths of a gram.

**Time:** calorimetry and 25 °C tracks in the first week after first light, on the shelf AlSi10Mg powder and 6061
plate; the 300–400 °C tracks once the hot block is in, 1–2 weeks after first light (§6.4).

**Reuses:**
- [`meltpool_200w.py`](models/meltpool_200w.py) and the fast-track
  [`meltpool.py`](../fast-track/process/meltpool.py) with its AlSi10Mg absorptivity fit.
- The commissioning ladder.
- Edison's absorptivity review.

### 6.4 The hot block (resistive, 300–500 °C), which ranks 1 and 2 share

**What it does.**
- **For powder layers (rank 1),** it opens every alloy in the window model at 174 W (§3.6).
- **For castings (rank 2),** at the pool-matching preheat T0* (§3.4), a 200 W bead-blasted pool is the size of an
  LPBF pool in a powder layer on a 200 °C plate.
- **Preheat is itself a crack remedy worth screening:**
  - Uddin et al. (2018, [doi:10.1016/j.addma.2018.05.047](https://doi.org/10.1016/j.addma.2018.05.047)) printed 6061
    crack-free at 500 °C, with an induction-heated platform.
  - Riener et al. (2022, [doi:10.1007/s00170-022-08673-8](https://doi.org/10.1007/s00170-022-08673-8)) saw 6182's
    cracks fall at 400 °C, and the parts were crack-free at 500 °C (as Edison extracted it; the open copy sits behind
    a bot wall).
  - Velikajne et al. (2026, [doi:10.3390/ma19050970](https://doi.org/10.3390/ma19050970)) still saw 7075 crack at
    100–400 °C. Preheats of 100 and 200 °C didn't lower the crack density, and at 400 °C the cracks turned into
    columnar networks. It lost about 1 wt% Zn and 0.3 wt% Mg at every preheat (checked against the paper).

**How well it predicts LPBF**
- **Good for pool size,** within 5 % in §3.4a, and for how cracking changes with preheat.
- **It cools more slowly than LPBF.** At the matching preheat, the pool cools 3–3.4× slower, so cells come out
  43–49 % coarser (§3.4a).
- **Preheat overages the material.**
  - AlSi10Mg is already overaged as built on a 160 °C platform (Casati et al. 2018,
    [doi:10.3390/met8110954](https://doi.org/10.3390/met8110954)).
  - At 250 °C, AlSi10Mg lost much of its hardness as its fine Al–Si cells coarsened, though the preheat removed
    distortion (Buchbinder et al., J. Laser Appl. 2014, [doi:10.2351/1.4828755](https://doi.org/10.2351/1.4828755),
    as Edison's [preheat review](edison/preheat-induction/answer.md) summarizes it).

**Hardware: $740–1,500.** The parts:
- the H2 controller (PID, SSR and an independent limit, $420–650);
- H3 thermocouples and H4b ceramic standoffs;
- four 3/8 in. cartridge heaters, $28–101 each in search results on 2026-12-15 (Tempco LDC01951 at Zoro, and
  [Omega's CIR line](https://in.omega.com/pptst/CIR_38.html)). Check the sheath
  rating for 450–500 °C;
- a drilled block (estimate).

FT-0's own heated plate is built for 200 °C, and its block cuts out at 240 °C ([`heat.md`](../heat.md)). So the
300–400 °C the plan uses needs this separate block.

**Does it hold temperature?** Yes, with a wide margin (estimates: ε 0.1 or 0.8, h ≈ 8 W/m²·K):
- At 450 °C, a 60 × 60 × 20 mm block loses about 60 W with a bright surface and about 190 W oxidized, by radiation
  and natural convection. That brackets the priced stainless or copper block.
- Four standoffs add about 60 W if they are alumina and about 10 W if steatite. The glass-mica rod priced for them
  (H4b) should conduct less than either.
- The worst case, oxidized faces on alumina standoffs at 450 °C, is about 250 W. Four of the cheapest 60 W
  cartridges priced (240 W) fall just short of it, so buy 100 W or larger ones for margin; the Omega line priced as
  the upper bound has them (estimate).

**Safety:** hot surfaces (S24 gloves, hot-surface labels), the independent limit controller, argon cover against
oxidation, and ceramic standoffs to keep heat off the box's seals.

**Time:** 1–2 weeks after the station (estimate).

**Reuses:** [`heat.md`](../heat.md); parts.csv rows H1–H5; [`preheat_500.py`](../preheat_500.py)'s vapor pressures
and solidus checks; and [`plate_thermal.py`](models/plate_thermal.py) for sizing.

### 6.5 Options set aside

- **Single layers on a 25 °C plate.** At 174 W, only AlSi10Mg and Al-Mg open with 30 µm layers, and none with 40 µm
  (§3.6). Keep them for commissioning on the shelf AlSi10Mg.
- **Single layers on a foreign substrate** (6061 plate under a new composition). The first layer is mostly substrate
  (Böhm 2020), so it says little about the new composition. Use a same-melt slice. Use a foreign plate only for pads
  of ten or more layers, or for commissioning.
- **Blends of elemental powders meant to alloy in a single layer.** One pass mixes them less than a build would.
  Ni formed Al₃Ni lumps, and Zr and Ti particles up to 80 µm stayed unmelted even in builds (Edison's
  [thin-layer review](edison/preplaced-thin-layers/answer.md)). Si and Cu blends worked in builds (Wimmer 2023), but
  the atomizer makes prealloyed powder anyway.
- **A deep cup of loose powder.** A laser track in a bed several millimeters deep makes balls on loose powder, not a
  layer on a substrate (estimate). It is worth doing only as the calorimetry cup (rank 3).
- **Induction preheat under the laser.** The rePOWDER's 10 kW, 7 kHz generator drives the coil around its crucible
  inside the sealed melting head (§2.1). So it can't heat a plate under the laser without rebuilding the head
  (estimate). The custom furnace's generator could, at some tuning cost (§7). A plate at a given temperature gives the
  same pool, cooling rate and overaging whatever heats it, so the resistive block does the same job below 500 °C,
  which a preheat for aluminum doesn't need to exceed (estimate).
- **LPBF of new compositions at 200 W on a 25 °C plate.** With FT-0's hand-spread 30 µm layers, the windows are
  closed or thin with the model's margin. Without the margin there is no room for a new composition's unknown
  absorptivity. Layers of 20 and 15 µm reopen six or seven of the eight at the 174 W the optics deliver, but they
  need FT-1's recoater (§3.2). Medapati 2026's 20 µm builds at 180 W (§6.1) show what that route can do for
  AlSi10Mg.
- **The University of Utah's Aconity MIDI and BYU's Concept Laser M2,** as ways to lase a first round. The MIDI is
  down. The M2 is broken and set up for industrial work, not research. The lab's own laser is the only route.

### 6.6 200 W now, 400 W later (issue option 5)

- **First, phone OCO.**
  - **The listing.** The 400 W L1 that FT-0 and FT-1 were drawn around was still listed on OCO Industrial's store at
    about $2,000, "1 in stock · ready to ship", with a 30-day guarantee, at 06:11 UTC on 2026-12-15
    ([read through a lab Pi](sourcing/2026-12-15-oco-l1-store.md), as the 2026-12-11
    [sourcing note](../fast-track/sourcing/2026-12-11-laser-and-used-parts.md) was). With freight that's about
    $2,500 (parts.csv L1), the price of L1b.
  - **Its history.** Its first eBay listing ended on 2026-12-06, but OCO relisted the same unit (serial 15012220)
    with "30-Day Returns". The [used-laser search](../pareto/process/used-lasers/README.md) (#449) read that at
    04:12 UTC on 2026-12-15.
  - **Power.** Its label reads 200–240 V, so it needs a two-pole 208/240 V circuit (circuit A in
    [`control/README.md`](../fast-track/control/README.md)). The used-laser search found that the two-pole breaker it
    planned on is also planned for the atomizer's heat exchanger. Facilities is being asked whether CB 154 has a free
    one ([`cb154-facility.md`](../fast-track/day0/cb154-facility.md)). The circuit isn't priced here: its cost depends
    on that answer.
  - Confirm by phone, and buy L1b only if L1 is gone.
- **What 400 W opens.**
  - **Bare window search** (76 µm spot, 30 µm layers,
    [`out/windows_200_vs_400.csv`](out/windows_200_vs_400.csv); `python models/meltpool_200w.py compare400`):

    | Plate, powder absorptivity | 400 W | 200 W |
    |---|---|---|
    | 25 °C, A = 0.20 | all eight, at 73–85 mm²/s | four (AlSi10Mg, 7075, 2024 and Al-Mg), at 31–54 mm²/s |
    | 25 °C, A = 0.15 | seven, all but pure Al | AlSi10Mg only |
    | 200 °C, A = 0.20 | all eight, at 112–126 mm²/s | all eight |
    | 200 °C, A = 0.15 | all eight | five |

    At 0.20, seven of 400 W's eight best points stop at the keyhole margin and the scan head's 1.25 m/s, at
    260–390 W. So the head, not the laser, sets the rate.
  - **After the optics' losses** (0.870 as drawn, §3.2; [`out/windows_delivered.csv`](out/windows_delivered.csv)):
    400 W still opens all eight on a 25 °C plate at 0.20, at 52–85 mm²/s, and six at 0.15. 200 W opens two
    (AlSi10Mg and Al-Mg) and none.
  - **With 20 µm layers** (same file), 400 W opens all eight on a 25 °C plate at both absorptivities, at 51–105 mm²/s,
    and on a 200 °C plate at 88–140 mm²/s. On a 25 °C plate, 200 W opens six at 0.20 and three at 0.15.
  - **With single layers** (§3.6), 348 W opens all eight on a 25 °C plate with 30 µm layers at A = 0.20, and six at
    0.15 ([`out/windows_hot_layers.csv`](out/windows_hot_layers.csv)).
  - Turned down, it runs every test in this README.
- **Safety and time.**
  - The Class 4 controls are the same as at 200 W. The enclosure, window and interlocks in
    [`day0/`](../fast-track/day0/README.md) were specified for L1's 400 W.
  - Back-reflection matters more: a polished plate square to the beam at 400 W sends 309–357 W back into the lens, and
    the fiber laser is what's at risk. So bead-blast every target and follow the back-reflection study's tilt rules
    (§6.1).
  - Powder and molten aluminum: as in §6.1. The NFPA 484 precautions and the rePOWDER's procedure don't change with
    the laser.
  - First results come as fast as rank 1's, since only the laser changes.
- **Pool size carries over; cooling rate doesn't.** In the model, 400 W on a 200 °C plate makes the same pool as
  200 W on a plate at (T_liq + 200 °C)/2, about 390–430 °C, and §3.4a confirms it within 5 % with
  temperature-dependent properties. So what the screen learns about pool size on the hot block carries over to a 400 W
  machine. Cooling rates don't: the 400 W pool on a 200 °C plate cools about 3× faster.
- **If L1 is gone.** The next 400 W unit costs $4,000–4,500 (L1d, the same model). 500 W costs $1,500–2,000 for a
  water-cooled unit with no returns (L1g), or $7,000–7,500 air-cooled (L1e) ([`parts.csv`](../fast-track/parts.csv)).
- Everything in the station except the laser is FT-0's: head, lens, card, box, interlocks, eyewear and chiller. The
  200 W laser can stay on as the screening station.

## 7. Backup: the custom induction furnace

The first answer's furnace results still hold. They are in the
[merged README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/84b4ef03de1db47f0812ca1bd5999f7486218d72/desktop-lpbf/200w-induction/README.md#4-can-the-furnace-cast-the-labs-aluminum-alloys)
and in [`furnace_casting.py`](models/furnace_casting.py), [`induction_em.py`](models/induction_em.py) and
[`plate_thermal.py`](models/plate_thermal.py), which stay in this folder.

- **It casts 10–20 g buttons about 20 mm across, frozen in place.** That needs a new BN-washed graphite cup, because
  the furnace's own cup holds about 2 g (model, [`out/furnace_casting.json`](out/furnace_casting.json)). There is no
  pouring, since the 35 mm tube has no room for a mold (the furnace's
  [BOM](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/supplementary/bill-of-materials.md)).
  - A button freezes in 53 s in the cup, with an SDAS of about 38 µm, or in 9 s on a copper chill, about 21 µm
    (model). A route B chill ingot in the rePOWDER would come out at 17–39 µm or coarser (§4).
  - Melt under argon only, and never pump on a melt: in vacuum, Zn and Mg boil off in seconds to minutes (model,
    and Smalcerz et al. 2021, [doi:10.3390/ma14216641](https://doi.org/10.3390/ma14216641)).
  - The kit, with its safety items, comes to $2,000–4,000 ([`out/costs.json`](out/costs.json)).
- **Induction preheat under the laser works physically but isn't worth it below 500 °C.**
  - A 4-turn pancake coil under a 6061 plate couples at 32–42 %, and holding 400 °C takes only 33–35 W, 1–2 % of
    what the generator can deliver (model, [`out/induction_em.json`](out/induction_em.json) and
    [`out/plate_thermal.json`](out/plate_thermal.json)).
  - That coil would resonate above the generator's 30–60 kHz band
    ([CEIA](https://induction.ceia.net/en/product/power-cube-series-50-generators)) on the furnace's head (model). A two-layer 8-turn coil
    would tune only if the furnace coil runs at 30 kHz to just under 45 kHz, which nobody has measured.
  - The hot block does the same job (§6.4). The first answer's figures of the induction-held plate are kept:
    [its temperature and power](img/induction-plate-hold.png) and
    [the radial power profile](img/induction-radial-profile.png).
- **When to use it instead of the rePOWDER:**
  - AMAZEMET won't allow runs that don't atomize, or the rePOWDER is down;
  - a composition is too scarce for a 250–300 g charge (a button uses a fifteenth of the metal);
  - aging and annealing at 150–400 °C (estimate) under argon, once its kit's thermocouple is in.

## 8. One-page plan for the best option: atomizer powder on the hot block

**Goal.** Rank new aluminum compositions for LPBF before the lab has an LPBF machine. Atomize each composition in
the rePOWDER and lase its powder at 174 W (200 W through the optics) on a 400 °C hot block, as single layers and
3–10-layer pads on a slice of the same melt. Add a slice at 300 °C once calorimetry shows the powder absorbs about 0.20
(§3.6). Rank by consolidation, cracking, pores, cells and hardness. Absorptivity (rank 3) comes first, and castings
(rank 2) are the fallback.

**Gates before the first new composition**
1. The laser station is built, approved by the LSO, and checked.
2. The atomizer runs again: a working collection cup (the stock cup repaired, a stopgap, or the lab's B′; §2.2) and a
   passed O₂ rate-of-rise and sensor check. Casting the same-melt slices by route A or B also needs AMAZEMET's
   written answer on non-atomizing runs and on its ingot-casting option (§4); until then, use route C pucks.
3. An aluminum recipe gives a weighed 20 g or more under 63 µm from a 300 g charge. That covers one composition's
   calorimetry, six single-layer slices and three 10-layer pads, at about 0.5 g a spreader pass (estimate).

**Prove it first** on alloys whose LPBF behavior is published. AlSi10Mg shelf powder, as pads on bead-blasted 6061,
should come out dense and crack-free (Medapati 2026, §6.1). 4047 (Al-12Si, atomized on Oct 21 and 22, §2.3)
shouldn't crack, like Hyer's Al-12.6Si. 6061 cracks in LPBF on a cold plate, and a 500 °C plate stopped it (Uddin
2018); at 174 W it has no window on a 25 °C plate, so expect fewer cracks at 400 °C than at 300 °C. It hasn't been
atomized, and whether the lab holds 6061 bar wasn't checked. If 6061 comes out as crack-free as 4047, the screen
can't rank: go to rank 2's Al–Si calibration castings.

| Weeks (estimate) | Atomizer | Laser station | Decision |
|---|---|---|---|
| 0–3 | Repair, order or build the cup. Run the O₂ check. Ask AMAZEMET about its ingot-casting option, routes A and B, and stopping a pour. Make a plate-height gauge | Phone OCO. Order L1 (with a two-pole 208/240 V circuit) or L1b, the rest of the station, the hot block and the powder-layer kit. Ask IPG to confirm back-reflection protection by serial number (#454). Start the LSO steps in [`day0/`](../fast-track/day0/README.md) | Cup in, O₂ check passed? |
| 3–10 | 4047 and 6061 runs: weigh the yield, sieve at 250, 63 and 45 µm, keep the bowl's puck; a route B ingot of each if AMAZEMET agrees | First light 2.4–6.9 weeks after the order (FT-0, §6.1). Power check (L9) and a focus ladder on bead-blasted 6061, tilted as #454 says. Calorimetry on AlSi10Mg and 6061 (rank 3). AlSi10Mg single layers at 25 °C, then at 200–400 °C once the hot block is in, 1–2 weeks after first light | 20 g or more under 63 µm a run? Measured A against the model's 0.20? |
| 8–12 | The first new compositions, two runs each | Calibration: 4047 and 6061 single layers and pads on same-melt slices at 400 °C, and at 300 °C where calorimetry allows; AlSi10Mg pads for density | Does the screen reproduce the known ranking? |
| 12–18 | The next round, from what the first one ranks | 6–10 new compositions. SEM/EBSD and microhardness at BYU. Rank 2 for any composition that won't atomize | Pick 2–3 compositions for kilogram lots and LPBF at 400 W |

**Per composition**
- The charge, weighed yield, sieve weights, an SEM size distribution, the O₂ log and the puck.
- ICP on 0.1–1 g of the powder and of the slice (Edison's [Mg and Zn review](edison/mg-zn-recovery/answer.md)).
- Calorimetry on 0.1 g of powder (§6.3).
- Single layers at 400 °C, and at 300 °C too if the cut absorbs about 0.20, each block temperature on its own slice,
  since heating a slice ages the tracks already on it. Then 3–10-layer pads at the best settings.
- Sections: layer thickness, density, cracks per mm of line (five micrographs with five 1 mm lines each, as Hyer
  counted; Edison's [crack-index review](edison/crack-indices/answer.md)), pores by type, cell size, and HV0.05 as
  lased and after aging on the block.
- A Kou index from a Thermo-Calc Scheil curve, through [`kou_index.py`](models/kou_index.py) at cutoffs of 0.95, 0.97
  and 0.99.

**Budget.** About $14,000–23,000 for the station, the hot block and the powder-layer kit, or about $14,500–24,500
with the rePOWDER casting kit ([`out/costs.json`](out/costs.json)). A working cup, about $200–1,000
([cup README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/eb6ebcaca82ba92e0f82489074e45fd3322b2da8/atomizer-collection-cup/README.md#L43)),
and AMAZEMET's consumables are outside these totals. Argon runs about a cylinder per 10–18 runs (§5).

**Throughput and people (estimate).** About two compositions a week once routine, one 300 g charge each: a 1 h run
plus 1–4 h to change alloy (§5), half a day to sieve, a day of lasing, mostly soak time, and about a day of sections
if batched. One student half time on the station, the lab's trained atomizer operator for the runs, and BYU shop time
(EB 117) for the plate, frames and block.

**What could go wrong**
- **The atomizer stays down.** Run rank 2 on route A slugs, which need no cup, or on the custom furnace's buttons (§7).
- **The powder stays coarse.** Even §5's worst published case leaves 4–8 g under 63 µm a run, enough for single
  layers. Fix the plate placement and vibration timing first (§5), and spread 45 µm powder if 63 µm
  layers are too thick.
- **The slice spoils the first layer** with pores or coarse intermetallics. Read the pads' upper layers, and use
  route B ingots, which freeze faster than slugs.
- **Back-reflection or a powder fire.** Bead-blast every slice, follow #454's tilt rules, check the status bit, and
  follow the NFPA 484 and 660 items in §6.1.
- **The patent.** US 12,422,424 B1 claims a coupon screen followed by making powder (§6.2). Ask BYU's technology
  transfer office before atomizing a composition that a coupon screen picked.

## 9. Models

| File | What it settles | Outputs | Checks |
|---|---|---|---|
| [`models/atomizer_powder.py`](models/atomizer_powder.py) | Grams of powder per rePOWDER run in LPBF and other size cuts, from published aluminum distributions moved to the lab's 40 kHz; Lang's droplet size; how much powder each test needs | `out/atomizer_powder.json` | The split lognormal passes through each source's D10, D50 and D90 exactly. Lang's 60 to 40 kHz factor of 1.31 against AMAZEMET's own d50 ranges, 1.29–1.33. The lab's own bronze D50 is 2.2× Lang's, inside Singh's 1.5–2.8× (`lab_bronze_check`). Each sieve cut's d50 is mapped onto Solyaev 2025's absorptivity by d50, with the sieve cutting at 1.0, 1.1 and 1.2× its openings (`sieved_cut_absorptivity`, an estimate) |
| [`models/low_absorptivity_check.py`](models/low_absorptivity_check.py) | The hot-layer search (174 W, 30 µm layers) on 300 and 400 °C blocks at A = 0.20 down to 0.10, for coarse sieve cuts | `out/low_absorptivity_check.json` | All eight open on a 400 °C block down to A = 0.13; six of eight on a 300 °C block at 0.14–0.15 (§3.6) |
| [`models/medapati_check.py`](models/medapati_check.py) | Medapati 2026's dense AlSi10Mg set (180 W, 1.2 m/s, 20 µm, 0.11 mm hatch) run through the window model at A = 0.20–0.30, and over the absorptivity bands Solyaev's fits give for the three powders they printed, on 25 and 200 °C plates | `out/medapati_check.json` | Tang sums of 0.76–1.56 (25 °C) and 0.48–0.96 (200 °C) over those bands, for cubes all over 99.3 % dense; Kempen's sets come to 1.01–1.11 (§3.2, §6.1) |
| [`models/repowder_casting.py`](models/repowder_casting.py) | Freezing a charge in the rePOWDER's crucible (route A), pouring into a chill mold (route B), pour rates through each nozzle, and the heat a run puts into the chamber | `out/repowder_casting.json` | Heat loss bracketed against the 3.9 kW the generator held at 1300 °C; a 19 mm chill rod against Khajeh 2011's castings; the orifice against the measured pours of Al (0.8 g/s or more) and bronze (5.1 g/s) (§4) |
| [`models/meltpool_200w.py`](models/meltpool_200w.py) | Pools, cooling rates, LPBF windows and the reach map at 200 W | `out/tracks_200w.csv`, `windows_200w.csv`, `reach_map_200w.json`, `meltpool_200w.json`. By mode: `compare400` gives `windows_200_vs_400.csv`; `trapp` gives `trapp_onset.json`; `delivered` gives `windows_delivered.csv`; `margins` gives `windows_margins.csv`, `kempen_check.json` and `martucci_check.json`; `hotlayer` gives `windows_hot_layers.csv` (single powder layers on a 25–400 °C block, §3.6) | Rosenthal within about 10 % of the Eagar–Tsai cooling rate where pools are at least three spot radii long; bare 6061 against the commissioning ladder and Sonawane 2021; the melting onset against Trapp 2017 (§3.1); Kempen 2011's 99 % dense 200 W sets at Tang's limit, and Martucci 2022's dense 95 W sets past it (§3.2) |
| [`models/fd_check.py`](models/fd_check.py) | Steady 3D finite-volume conduction with temperature-dependent properties and latent heat: do the preheat and pool-matching rules hold? | `out/fd_check.json`; `out/fd_sections.npz` (`sections` mode) | Constant-property runs match Eagar–Tsai's depth and width within 0.5 % (length 1.2 %); a 1.5× grid moves depth and width by under 1 % (length 1.1 %); every case converged to 0.05 K |
| [`models/kou_index.py`](models/kou_index.py) | Kou's crack index from any Scheil curve (a Thermo-Calc or Pandat export); a closed-form check on binary Al–Si, and where the index peaks for each cutoff | `out/kou_index.json` | Within −4 % to +20 % of Hyer's Pandat values at seven Al–Si compositions; 1 K sampling within 1.4 % of the closed form; a solubility of 1.56 instead of 1.65 wt% moves the index by up to 2 % |
| [`models/costs.py`](models/costs.py) | Option costs from parts.csv rows, search-result prices and labeled estimates; this round adds the powder-layer kit and the rePOWDER casting kit | `out/costs.json` | Every line keeps its basis and URL |
| [`models/furnace_casting.py`](models/furnace_casting.py), [`models/induction_em.py`](models/induction_em.py), [`models/plate_thermal.py`](models/plate_thermal.py) | The custom furnace, kept as the backup (§7): melting, freezing and cooling 10–20 g buttons; coupling and tuning of its coil and of a pancake coil; holding a plate at 400 °C by induction under the laser | `out/furnace_casting.json`, `induction_em.json`, `induction_em_profiles.npz`, `plate_thermal.json`, `plate_thermal_traces.npz` | As in the first answer: fitted skin depth 0.4717 mm against the formula's 0.4745 mm; halving the mesh changes plate power by 0.9 %; hold power against radiation and convection by hand |
| [`models/plots.py`](models/plots.py) | The eight figures; this round added the single-layer windows (§3.6) and the powder per run (§5) | `img/*.png` | Viewed; palette from the dataviz rules, the three categorical colors checked with its validator |

**How to run them.** Run from this folder with Python 3 and numpy, scipy, pandas and matplotlib.
- `python models/atomizer_powder.py`, `python models/repowder_casting.py` and `python models/medapati_check.py` take
  a few seconds each, and `python models/low_absorptivity_check.py` about 10–25 s from an empty cache.
- `python models/meltpool_200w.py` takes about 100 s from an empty cache. Its modes then reuse that cache:
  `hotlayer` takes about 12 s, and `compare400`, `delivered`, `margins` and `trapp` 1–3 s each.
- `python models/fd_check.py` takes about 4 min, and `python models/fd_check.py sections` about 30 s.
- `python models/kou_index.py` and `python models/costs.py` take a second each.
- The backup models: `python models/induction_em.py` takes about 90 s, `python models/plate_thermal.py` about 3 min,
  and `python models/furnace_casting.py` about 10 s.
- Finally `python models/plots.py`, a few seconds.

**The rerun.** Every model was rerun on 2026-12-15 at 21:01–21:08 UTC from an empty cache, in a clean checkout of
the branch. The powder model and the Medapati check were rerun again after their last change.
- **Byte-identical:** the melt-pool, casting, powder, cost, Kou-index and furnace outputs, the Medapati and
  low-absorptivity checks, and all eight figures.
- **Not byte-identical:** the induction, plate and finite-volume outputs. They differ only in their recorded run
  times and by at most 5 parts in 10⁹ (solver rounding). The committed files were kept, and no number here
  changes.

## 10. Literature

Edison runs (LITERATURE_HIGH) are in [`edison/`](edison/), each with its query, answer, artifacts and references.
[`edison/README.md`](edison/README.md) indexes them and lists the corrections. This round added two runs and had a
third refused:

| Run | Topic | Round |
|---|---|---|
| [`ua-al-powder-yield`](edison/ua-al-powder-yield/answer.md) | Aluminum powder from ultrasonic atomizers: yields, size distributions, sonotrode and crucible materials, and LPBF with that powder | rePOWDER |
| [`atomizer-melt-casting`](edison/atomizer-melt-casting/answer.md) | Using an ultrasonic atomizer's induction module to cast, pour or catch unatomized melt; risks to crucible, nozzle and sonotrode; contamination between alloys | rePOWDER |
| [`mini-powder-bed`](edison/mini-powder-bed/NOT_RUN.md) | Screening with grams of powder in small beds | refused: `402 Payment Required` at both tiers, and again on retries at 20:03, 20:52 and 22:09 |
| [`lsr-surrogate`](edison/lsr-surrogate/answer.md) | Laser surface remelting of cast Al as an LPBF screen, and how well it predicted LPBF | first |
| [`preheat-induction`](edison/preheat-induction/answer.md) | What preheat does for Al LPBF, induction-heated systems, LPBF of Al at 200 W or less | first |
| [`preplaced-thin-layers`](edison/preplaced-thin-layers/answer.md) | Pre-placed powder layers and single- and few-layer pads | first |
| [`small-melt-casting`](edison/small-melt-casting/answer.md) | Melting and casting 10–30 g Al buttons in the custom furnace: crucibles, losses, casting routes, intermetallics, temperature measurement, safety | first |
| [`absorptivity-calorimetry`](edison/absorptivity-calorimetry/answer.md) | Al absorptivity at 1070 nm by calorimetry, melt-pool scaling, keyhole thresholds, cell spacing, a calorimetry protocol | first |
| [`crack-indices`](edison/crack-indices/answer.md) | Published Kou-index, CSC and freezing-range values for reference Al alloys; how well they ranked LPBF cracking; crack metrics from single tracks and pads; additions that stop cracking | first |
| [`mg-zn-recovery`](edison/mg-zn-recovery/answer.md) | Measured Mg, Zn and Li losses in small melts under argon and vacuum, starting overcharges, and composition checks | first |
| [`low-power-thin-layers`](edison/low-power-thin-layers/answer.md) | Al LPBF at 200 W or less with 15–25 µm layers, the minimum power against layer thickness, how evenly recoaters lay thin Al layers, and the same alloy at 200 W and 400 W | first |

**Read by hand this round.**
- The aluminum size distributions and settings of Singh et al. 2025 (arXiv full text), Priyadarshi et al. 2024 (the
  UCL Discovery copy: section 2.3 and Table A3) and Yankin et al. 2025 (its PMC copy).
- AMAZEMET's public rePOWDER page and FAQ, fetched as HTML for the quotes in §2.1, and the same page as the Wayback
  Machine archived it on 2023-04-02, for the ingot-casting option and the O₂ claim (§2.2, §4).
- Metal AM's news items on the AUS 500 of 2020-11-12 and 2021-09-27, and on 3D Lab's aluminum project of 2026-11-26,
  read through the lab Pi because the site blocks the runner (§4, §5).
- The abstract of the 2026 study of ultrasonically atomized 7075, from Gazi University's repository (§5).
- Solyaev et al. 2025 (arXiv full text, a preprint): Table 3's absorptivity of sieved AlSi10Mg fractions, Table 1's
  measured sizes of those fractions, and its setup, for §3.6, §5, §6.1 and §6.3.
- Medapati et al. 2026, in the abstract Edison's trajectory quotes. Its settings are as Edison extracted them.
- A DLR group's Euromat 2025 abstract, from DLR's own repository, for the cast-then-powder funnel in §6.2.
- Ukabhai et al. 2025: only its abstract. The publisher's page showed a captcha through the lab Pi, so it wasn't read
  further.
- Jedynak et al. 2024, the AMAZEMET-authored CuSn8 study and Khajeh 2011 are as Edison extracted them.

**The first round's checks still stand.** Ten papers were checked against their open-access text. Nine are cited
here: Kou 2021, Del Guercio 2024, Bogdanova 2024, Pourkhorshid 2025, Velikajne 2026, Casati 2018, Wimmer 2023, Boley
2016 and Martucci 2022. The tenth, Hu 2022, is cited only in the first answer. Ge 2026 was read in its arXiv
version, Guo 2026 in its abstract, and US 12,422,424 B1 in the USPTO's copy. All 37 DOIs cited here resolve at
doi.org (checked 2026-12-15). The twelve new this round have Crossref or DataCite titles that match what they are cited
for.

**Corrections to this round's queries.**
- The casting query gave the lab's plate as "for example molybdenum" and said the lab "has no separate casting
  furnace". The lab runs Mo and carbon-fiber plates (§2.3), and it has the custom furnace (§7).
- Neither error changes what the answer found in the literature. That answer found no publication of a rePOWDER
  induction module used to cast without atomizing (§4).

## 11. Done and not done

**Done**
- Read the lab's rePOWDER records:
  - AMAZEMET's training and the lab's SOPs, and the charge and reference notes;
  - the manual excerpts and the HMI and generator notes;
  - every run log from Oct 2 to Nov 13, and the runs table;
  - the Nov 13 analysis, the requirements, the collection-cup design, and CB 154's facility notes.

  Also AMAZEMET's public pages and the papers that used a rePOWDER. Together these give the induction module's
  crucible and its options, charge, power and frequency, temperature limit, atmosphere, melt path and controls, and
  where the machine stands: commissioned on 2026-09-28, with no run recorded since the Nov 13 cup failure (§2).
- **Answered the casting question.** Two routes would work with AMAZEMET's agreement:
  - freezing the charge in the crucible, which isn't for Si alloys;
  - pouring into a chill mold with the stack out.

  AMAZEMET has offered an ingot-casting option for this furnace (its 2023 page, archived). Whether the lab's unit
  has it is unknown, so ask about it first.

  One route to avoid: pouring onto a stopped plate. Also covered: what each needs, and the risks to the crucible,
  nozzle, sonotrode and chamber, and from one alloy to the next (§4).
- **Modeled the castings.** A new model covers freezing in the crucible, the chill mold, pour rates through each
  nozzle, and the heat a run leaves in the chamber. It was checked against the logged hold power, a published chill
  casting and two measured pours (§4).
- **Modeled the powder per run.** A new model covers each published aluminum distribution moved to 40 kHz, and how
  much powder each test needs. It was checked against the lab's own bronze, which points to the coarser published
  runs (§5). It also estimates each sieve cut's absorptivity from a published size effect (§3.6).
- **Searched windows for single powder layers on a hot block.** At 174 W, 30 µm layers on a 300–400 °C block open
  every alloy the model covers. A 400 °C block keeps all eight open down to an absorptivity of 0.13, which covers
  most of the 0.11–0.23 estimated for a coarse 15–63 µm cut (§3.6).
- **Checked a dense 200 W build from ultrasonic powder against the model.** Medapati's AlSi10Mg settings printed
  cubes over 99.3 % dense. At the absorptivities their powders likely had, the model puts them at Tang sums of
  0.76–1.56 on a 25 °C plate, around Tang's own limit of 1, as it does Kempen's sets. So the model may be
  conservative for AlSi10Mg builds, their plate was heated, or the settings as extracted are off (§6.1).
- **Re-ranked the options.** For each: what it tells you, how well it predicts LPBF, hardware and prices, safety,
  time and reuse. New cost bundles for the powder-layer kit and the rePOWDER casting kit (§1, §6).
- **Wrote the plan** for the best option, with gates and a calibration on the shelf AlSi10Mg, the 4047 the lab
  atomized in October, and 6061 (§8).
- **Dropped the outside machines.** Utah's Aconity MIDI and BYU's Concept Laser M2 are out, and the custom furnace is
  kept as a backup (§6.5, §7).
- **Ran two Edison runs** and fetched and committed them, with e-mail addresses removed. A third was refused (§10).
  Part of its topic was covered by hand: the absorptivity of sieve cuts, a DLR group's cast-then-powder funnel, and
  two 2026 reports on ultrasonic aluminum powder (§3.6, §5, §6.2).
- **Kept what doesn't depend on the furnace:**
  - the 200 W and 400 W window models;
  - the finite-volume check;
  - the absorptivity review;
  - the hot block;
  - the back-reflection rules;
  - the Kou-index tool;
  - the literature on cast-and-lase (§3, §6).

**Not done**
- **No experiment.** Nothing was cast, atomized or lased. Every powder yield is a published one moved to 40 kHz, and
  every pool size is a model calibrated on AlSi10Mg.
- **AMAZEMET wasn't asked** whether the induction module may be run without atomizing, whether its ingot-casting
  option can be fitted to the lab's unit, or how to stop a pour. Ask in writing before any casting run (§4, §8).
- **The crucible wasn't measured.** Its bore, wall and rod are scaled from a drawing. The casting model's wall and
  base thicknesses are estimates.
- **The lab's aluminum yield is unknown,** since no aluminum run has been weighed. Whether the O₂ readings were a leak
  or the sensor is still the lab's open question (§2.2).
- **The third Edison query wasn't run.** Small-quantity powder-bed screening was refused with `402 Payment Required`
  at 18:54 UTC, and again at 20:03, 20:52 and 22:09. That topic rests on manual searches.
- **Papers not read in full:**
  - Ukabhai 2025 (abstract only; captcha) and Medapati 2026 (abstract only);
  - Guo 2026, the 2026 7075 study and the DLR group's Euromat 2025 talk (abstracts only);
  - Jedynak 2024, the AMAZEMET-authored CuSn8 study, and Khajeh 2011 (as Edison extracted them);
  - the Sonawane thesis (first round) and Riener 2022 (§6.4), which were behind bot walls.
- **No layer-ignition temperature** was found for the lab's powders. The rule to keep loose powder off the 300–400 °C
  block is an estimate (§6.1).
- **The single-layer windows assume** a spread layer packs at 0.5 and melts to a uniform 30 µm. Hand-spread layers
  can vary by ±10–20 µm or more (Edison's thin-layer review), and the windows haven't been checked against
  single-layer experiments.
- **Carried over from the first answer:**
  - OCO wasn't phoned, so L1's availability rests on its store page and eBay relisting of 2026-12-15;
  - no Scheil calculation was run for the candidate compositions;
  - BYU's technology transfer office wasn't asked about US 12,422,424 B1;
  - BYU's ICP-MS wasn't asked about digesting aluminum;
  - access to the polishing lab and micro-hardness indenter wasn't checked;
  - no vendor quotes were taken.
- **The new trajectories keep published author and inventor lists.** `answer.md`, `references.txt` and
  `task_verbose.json` of both new runs, and `artifact-00.md` of `ua-al-powder-yield`, name the authors of
  AMAZEMET-authored papers, whose co-authors include AMAZEMET's trainer. Earlier trajectories on `main` name AMAZEMET
  staff the same way. This README names none of them. Say if the trajectories should be redacted too.
- **Some linked lab records name AMAZEMET staff.** Several of the lab's atomizer files that this README links at
  pinned commits name AMAZEMET's trainer, and the reference notes also name its service contact. The manual notes link
  a private Slack thread. They sit on older analysis branches, for example
  `atomizer-charge/repowder-reference/README.md` on `claude/issue-222-20260925-0343` and `atomizer-training/manual.md`
  on `claude/issue-126-20261013-2022`. This README repeats none of it. Removing it is the lab's call: editing those
  branches wouldn't change the pinned commits unless their history is rewritten.
