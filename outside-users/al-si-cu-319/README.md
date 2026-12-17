# Outside user: 319-type Al-Si-Cu bar, rod fit, runs and 15–63 µm yield

For [issue 480](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/480). An outside academic group plans
to send about 5 kg of a 319-type casting alloy (about 6–7 wt % Si, 3–4 wt % Cu) as 1-inch round bar, due in
mid-February 2027, and wants about 3 kg of 15–63 µm powder. This folder answers five questions:

1. Does the bar fit the crucible?
2. How much goes in per run, and how many runs does 5 kg take?
3. What share of the bar would come out at 15–63 µm?
4. Is the atomizer expected to run by mid-February?
5. How much of the off-size powder and machining chips can go back through the atomizer, and what does each pass do
   to oxygen?

Nothing here needed hardware, and nobody was contacted. Every number says whether it is a **measurement**, a
**calculation** from measurements, a **literature** value or an **estimate**. The group is not named, and costs,
agreements and correspondence are kept out of this repo.

## Data package to share

[`al-si-cu-319-data-package.pdf`](al-si-cu-319-data-package.pdf) (7 pages) is the version to send the group. It
names no one and holds no prices or correspondence. Each number is labeled as a measurement, calculation, literature
value or estimate, as in this README.

1. The machine, two frames from the lab's run videos, and the runs so far.
2. SEM images of the bronze lot and two Al lots, and particle roundness.
3. Size distributions of the bronze lot and the seven Al lots that were counted, and the bronze sieve result.
4. The 15–63 µm estimate for a 319-type alloy, one pass against re-charging the off-size side by side (with the
   tuned-setup row and the oxygen of each), and what moves the distribution finer.
5. Re-charging the off-size: routes, the loop yield, and the bar, runs and hands-on hours for 3 kg.
6. Oxygen per pass and the pass limit of each stream, and the test plan on the lab's own 4047.
7. Rod fit, charge per run and runs, what the lab needs from the group, and timing.

Page images: [1](figures/pages/page-1.png), [2](figures/pages/page-2.png), [3](figures/pages/page-3.png),
[4](figures/pages/page-4.png), [5](figures/pages/page-5.png), [6](figures/pages/page-6.png),
[7](figures/pages/page-7.png).

## Answers

### 1. Rod fit: 1-inch bar does not fit. Ask for 3/4-inch bar before the order is placed

- **The limit is 20 mm across.** The bar stands in the gap between the sealing rod, which sits on the crucible's
  axis, and the crucible wall. The lab's SOP says "at most 20 mm across" (SOP PRs
  [325](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/325)/[326](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/326),
  step 4.7). The training SOP, written from AMAZEMET's pre-install call and training videos, says
  "Maximum diameter 20 mm (sealing rod to crucible wall), inner height ~10–12 cm".
- **The crucible.** It is graphite, 225 cm³ in AMAZEMET's specifications. Its bore is about Ø57 mm and the sealing rod about
  Ø12.6 mm, which leaves a gap of about 22 mm. AMAZEMET's engineer gave the gap as "around 20 mm". These two diameters
  are scaled from Indutherm's drawing of the same furnace, not measured
  (`atomizer-charge/` on branch `claude/issue-222-20260925-0343`).
- **1-inch (25.4 mm) bar is 5.4 mm over the SOP limit, and 3.2 mm wider than the whole scaled gap.** A round slug of
  it doesn't fit however short it is cut.
- **3/4-inch (19.05 mm) bar fits, with 0.95 mm to spare.** It is what the lab already runs. The Oct 27 NAB charge was
  four slugs of 3/4-inch rod, about 125 mm long by their mass. Slugs that long stand above the 10–11 cm crucible
  and sink into the melt as they melt, which the trainer describes as normal. A check scaled from the drawing before the first run warned that
  the rod adapter, which hangs over the axis, leaves a band of only about 18 mm beside it, too narrow for a 3/4-inch
  slug to go straight down (`atomizer-charge/repowder-reference/README.md` §4.3 on the same branch). The Oct 27 and
  Oct 28 bronze charges were slugs of one 3 ft, 3/4-inch rod ([provenance](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f136/atomizer-runs/2026-10-27-nab-k7m2q9/provenance.md)),
  so in practice they get past it.

| Option | Fits? | Bar lost | Work at BYU | Contamination risk | Verdict |
|---|---|---|---|---|---|
| **Supplier sends 3/4-inch (19.05 mm) bar** | Yes, 0.95 mm under the limit | About 2 % to saw cuts | Cut to about 125 mm lengths, about 1 h for 5 kg (estimate) | Lowest: two sawn ends per piece, IPA wipe | **Recommended** |
| 1-inch bar turned down to 3/4 inch at BYU | Yes, after turning | **44 % of the bar** as chips (calculation). The group's 5 kg (about 3.6 m of 1-inch bar) gives 2.8 kg of charge; 5 kg of charge needs 9 kg (6.4 m) | 2 passes per lathe length, roughly 4–6 h of shop time for 3.6 m (estimate) | Cutting fluid and tool wear. It needs a dry or light-oil cut and a solvent flush (as in `atomizer-charge/`) | Only if the order can't be changed |
| 1-inch bar cut into short slugs | **No** as round slugs: any slug is still 25.4 mm across. Quartered lengthwise, the pieces are 18 mm across and would fit | 15 % to two 1.5 mm kerfs (calculation) | Long rip cuts down a round bar, hard to hold, about a day (estimate) | Saw debris and burrs, and more cut surface to oxidize | Not recommended |
| 1-inch discs stood on edge | Perhaps, if thin enough to stand in the band of about 18 mm beside the rod adapter (scaled, not checked) | 2–5 % | Many cuts | Discs wedge between the rod and the wall. Al grows about 1 % more than graphite by 600 °C, so a wedged disc can crack the crucible or unseat the rod | Not recommended |
| The 400 cm³ crucible | Unknown. No document gives its bore. A 1-inch bar needs a bore of at least ~65 mm beside the rod | None | A purchase. AMAZEMET would have to confirm it fits this coil and insulation | New part, new BN coat | Not by February. A bigger melt doesn't raise the yield |

**What to ask the group to order:**
- **3/4-inch (19.05 mm) round bar.** The diameter with its tolerance should stay at or below 19.5 mm, and never over
  20 mm. Anything from 5/8 inch (15.9 mm) up is fine, and smaller bar loads more easily.
- **Straight, clean bar.** No paint, ink, lubricant or coating.
- **Any length.** BYU cuts it to about 125 mm (5-inch) pieces. If the supplier cuts, ask for 4–5-inch pieces.
- **A certificate of composition for the heat,** with Si, Cu, Fe, Mg, Mn, Zn and Ti.
- **0.5 kg more than they need,** for a first tuning run (see §2).

### 2. Charge per run, and runs for 5 kg

- **Density of the alloy: 2.76 g/cm³** (calculation). It is the rule-of-mixtures density of Al with 6.5 Si, 3.5 Cu,
  0.5 Fe, 0.3 Mn and 0.5 Zn wt %, and 2.73–2.80 g/cm³ across the composition window. Databases give 2.6–2.9 kg/dm³
  for 319.0 ([Total Materia](https://www.totalmateria.com/en-us/material/3250896)), and MakeItFrom rounds it to
  2.9 g/cm³ ([MakeItFrom](https://www.makeitfrom.com/material-properties/319.0-F-Cast-Aluminum)).
- **What the crucible holds.** 225 cm³, less about 12 cm³ for the sealing rod, leaves about 210 cm³ to the rim. At
  about 2.5 g/cm³ for the liquid, that is about 0.52 kg (estimate). The scaled model gave 0.50 kg for pure Al.
- **What the lab has melted** (measurement, PR 286's run table):
  - **Al runs:** 169–180 g.
  - **NAB runs:** 816–1,080 g, which is 108–142 cm³ of metal. The same volume of 319 weighs **297–393 g**.
- **What the SOP says.** 250–300 g per Al run. The trainer's reasons: a small charge is gone before the plate is
  tuned, and a full crucible "can kill the plate". Mo plates react with Al in long runs of about 0.5 kg.

**Usable charge: 300 g per run.** That is three 125 mm pieces of 3/4-inch bar (98 g each, calculation): the SOP's top
end, and the volume of the lab's smallest NAB charges. 250 g is the fallback if the plate struggles, and 400 g (four
pieces, the volume of the Oct 27 NAB charge) is a stretch the lab hasn't tried with Al.

**Runs for 5 kg of bar** (5,000 g × 0.98 after saw cuts ÷ charge, rounded up):

| Charge per run | Runs |
|---|---|
| 170 g (the Al runs so far) | 29 |
| 250 g | 20 |
| **300 g (plan)** | **17** |
| 400 g (stretch) | 13 |

**Plan on 17 runs, plus one tuning run.** The lab hasn't run Al since Oct 22, and the first run of a new alloy sets
the plate height, amplitude and pour. An Al run takes about 1 h of hands-on time. With cool-down (the furnace opens
below 400 °C), that is two or three runs a day, so **6–9 lab days** for 17 runs, plus sieving.

### 3. Yield in 15–63 µm

**The lab's lots, measured.** This is the share of each lot's *collected powder* by mass, from SEM particle counts
(PR 226's pipeline; `feedstock-mechanisms/`). It is not a share of the charge: no Al run was weighed.

| Lot | What | Particles | 15–63 µm, % of powder mass (95 % CI, particles; fields) | Volume D10 / D50 / D90 (µm) | Count D50 (µm) |
|---|---|---|---|---|---|
| `k7m2q9` | NAB, Oct 27 | 5,937 | 30.5 (27.4–34.0; 14.2–53.6) | 46 / 104 / 208 | 47 |
| `4yghtr` | Al 6063, Oct 6 | 1,101 | 11.7 (10.2–13.5; 6.3–18.0) | 61 / 97 / 150 | 60 |
| `c3k0n5` | Al 4047, Oct 22 | 725 | 3.9 (3.1–4.9; 3.3–4.6) | 71 / 106 / 205 | 78 |
| `abc57t` | Al, run not recorded | 976 | 11.2 (9.7–12.9; 8.4–14.1) | 62 / 84 / 131 | 69 |
| `9fxeqt` | Al, run not recorded | 424 | 2.3 (1.7–3.0; 0.5–4.2) | 99 / 161 / 256 | 70 |
| `09pol5`† | Al, run not recorded | 1,002 | 3.0 (2.3–3.9; 2.2–4.0) | 80 / 141 / 284 | 54 |
| `by02uy`† | Al, run not recorded | 491 | 1.9 (1.4–2.5; 1.6–2.3) | 84 / 127 / 179 | 84 |
| `lo7ty1`† | Al, run not recorded | 533 | 1.6 (1.1–2.2; one field) | 101 / 159 / 219 | 24 |

† Images with burned-in labels that the segmentation keeps as particles (`feedstock-mechanisms/README.md`). The
label pieces are small, so they barely move the mass shares, but they pull the count D50 down (lo7ty1's 24 µm).
Lot u23y78 (Oct 2) was imaged but not counted.

**The only sieved powder** (measurement: sieve weights, [issue 219](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6509252104)):
- **Pooled Oct 27 + 28:** the NAB charge was 1,938 g. 9.7 % of it was below 63 µm and 52.4 % below 250 µm.
  61.8 % came out of the plate as powder or shot. Of the other 741 g, 732 g was left in the crucible or ran out
  unatomized, most of it from Oct 28, which failed ("most of the charge ran into the catch crucible", run log), and 9 g
  is unaccounted for.
- **Oct 27 alone:** the lab split the pooled sub-250 µm powder between the two runs by estimate (Oct 28 gave about
  3 %, [comment 6509485831](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6509485831)),
  which puts 91.2 % of the Oct 27 charge below 250 µm. If both runs had the same fine share, about **17 % of the
  Oct 27 charge was below 63 µm** (calculation). Under 15 µm is negligible: 0.00–0.06 % of the SEM mass in every
  lot, though particles are only counted from about 7–11 µm up.
- **SEM against sieve.** SEM put 33 % of NAB's sub-250 µm powder below 63 µm, and the sieve 18.5 %. SEM's
  field-to-field spread on that basis is about 16–59 %, so the sieve value is inside it. The SEM shares may run
  high (one possible reason, not tested: fines may stick to the carbon tape better than large particles do), and the
  sieve is the better number for the bronze.

**Estimates for the 319-type bar.** "Per pass" is the share of the bar charged that ends up as 15–63 µm powder in
one run. "Loop" charges the off-size again in later runs (section 5, [`recycling.md`](recycling.md)): the skull,
the shot above 250 µm, the 63–250 µm oversize and the machining chips, until the bar is used up or the oxygen cap
stops it. All estimates, central oxygen case, 300 g per run:

<!-- BEGIN yield_side -->
| Estimate | 15–63 µm per pass | From 5 kg of bar: one pass | Loop, foil packets (lab can do now) | Loop, pressed pellets (needs a press) | Pellets, plus all-revert charges once the bar is gone (untested) | Bar for 3 kg: one pass / foil / pellets / all-revert | O in the 15–63 µm powder: one pass / pellet loop |
|---|---|---|---|---|---|---|---|
| Low | **5 %** | 0.24 kg, 17 runs | 0.71 kg, 59 runs | **1.01 kg**, 77 runs | 1.02 kg, 79 runs | 61 / 20.9 / 14.6 / 14.6 kg | 367 / 437 ppm |
| Mid | **10 %** | 0.49 kg, 17 runs | 0.82 kg, 33 runs | **0.91 kg**, 34 runs | 1.63 kg, 64 runs | 30 / 17.9 / 16.1 / 9.1 kg | 355 / 400 ppm |
| Tuned setup | **20 %** | 0.98 kg, 17 runs | 1.67 kg, 35 runs | **1.88 kg**, 35 runs | 2.43 kg, 47 runs | 15 / 8.9 / 7.9 / 6.1 kg | 356 / 405 ppm |
| High | **30 %** | 1.47 kg, 17 runs | 2.58 kg, 34 runs | **3.05 kg**, 38 runs | 3.06 kg, 38 runs | 10 / 5.8 / 4.9 / 4.9 kg | 359 / 403 ppm |
<!-- END yield_side -->

The kg columns allow 2 % of the bar for saw cuts. O is the mean oxygen of the 15–63 µm powder, weighted by mass
(estimate; section 5). In the two loop columns every charge holds at least as much solid metal (bar slugs or sawn
skull pieces) as loose revert, so the packets or pellets drop into a pool, and the loop stops when the bar runs out.
At mid the pellet loop leaves about 2.7 kg of oversize unused (2.0 kg with foil). The next column also charges revert on its own once the bar is
gone. Nobody has tried such a charge, so it is an upper case until the 4047 test (section 5) runs one.
*Corrections (Dec 17): an earlier version of this table had two more columns for re-melting the oversize in cups
(44 / 22 / 7 kg), which left out the metal bored out of each cup. The next version counted that metal as lost. It
isn't: the chips can be charged again, and cups plus chips give what re-charging the skull and shot alone gives
(below). The first loop version charged revert on its own once the bar was used up without saying so; those results
are now the untested column (mid 1.63 kg, tuned 2.43 kg).*

- **Low.** SEM puts 4 % (4047) and 12 % (6063) of the collected Al powder in range, and that method may run high
  (on NAB it put 1.8× the sieve's share below 63 µm). The logs say the Al runs made "little powder". 5 % assumes the restart fixes get most of the charge
  through the plate; without them it would be 1–4 %.
- **Mid.** Oct 27 put 16.9 % of its charge below 63 µm. At the machine's fixed 40 kHz, Lang's capillary-wave relation
  (literature) gives a count-median droplet of 59 µm for an Al-Si-Cu melt and 48 µm for NAB, 1.23× larger. Scaling NAB's
  measured distribution up by 1.23× keeps 60 % of its in-range mass: 10.1 % of the bar.
- **Tuned setup (new).** No Al run so far used the setup the AMAZEMET trainer recommends for fine Al, the 1.5:1
  reducing booster under a large Mo plate, and the booster and plate changed from run to run
  ([`recycling.md` §5](recycling.md#5-setup-audit-which-runs-show-what-the-machine-can-do)). The Oct 22 4047 lot's
  measured size spread, scaled so its count median sits at Lang's 59 µm, puts 23.5 % of the powder in 15–63 µm
  (calculation). With 90 % of the charge atomized (estimate), that is 21 %, rounded to **20 %**. The 6063 and abc57t
  spreads, scaled the same way, put 13 % and 29 % of the powder in range. Published Al runs on AMAZEMET induction atomizers at 60 kHz,
  scaled to 40 kHz the same way, give 14–21 % of the charge in range for Singh 2026's Al-13Si and pure Al (a Johns
  Hopkins group; [doi:10.1007/978-3-032-13832-3_51](https://doi.org/10.1007/978-3-032-13832-3_51)) and 49–65 % for
  Priyadarshi 2024's slow-poured pure Al (with AMAZEMET co-authors;
  [doi:10.1016/j.addma.2024.104033](https://doi.org/10.1016/j.addma.2024.104033))
  (calculation: log-normal through the published Dv10/50/90, `published_al_at_40khz()` in `scripts/analysis.py`).
  So 20 % is the cautious end of what the machine has done elsewhere.
- **High.**
  - Al-10Cu on an AMAZEMET rePOWDER had D10/D50/D90 of 36/65/78 µm (Dyal Ukabhai 2025,
    [doi:10.1051/matecconf/202541703001](https://doi.org/10.1051/matecconf/202541703001)), so a little under half
    of it was below 63 µm (47 % by interpolating between D10 and D50). Those sizes were measured on mounted,
    polished cross-sections (TIMA), which read smaller than the particles (a random section averages π/4 of the
    diameter), so 40 % is used, and even that may be high. The paper's text is also reported to say that 90 % of the
    powder was below 70 µm, which doesn't match its D90 (an Edison extraction; not checked against the paper).
  - CuAl9.5Fe on a rePOWDER turned 77 % of its charge into powder (Müller 2023,
    [doi:10.1088/1757-899X/1296/1/012036](https://doi.org/10.1088/1757-899X/1296/1/012036)).
  - 40 % below 63 µm × 77 % of the charge to powder = 31 %, rounded to 30 %. The lab has not reached either yet.
  - The published Al runs on AMAZEMET machines above bracket it (14–21 % to 49–65 % at 40 kHz). AMAZEMET's web page gives
    d50 45–60 µm at 40 kHz and "up to 80%" of the powder usable (vendor,
    [rePOWDER page](https://www.amazemet.com/repowder/)).

**The request needs 60 % of the bar in 15–63 µm.** One pass gives at most half of that. Charging the off-size again
closes part of the gap. From 5 kg of bar, the loop with pressed pellets gives about 0.9 kg (mid), 1.9 kg (tuned
setup) or 3.0 kg (high), against 0.5, 1.0 and 1.5 kg from one pass, in 34, 35 and 38 runs instead of 17. If charges
of revert alone turn out to work, mid and tuned rise to 1.6 and 2.4 kg, in 64 and 47 runs. For 3 kg in range, plan
on about 8 kg of bar and 56 runs if the tuned setup works, or 16 kg and 110 runs at mid (6 and 9 kg if revert-only
charges work). A first batch would measure the real yield before the rest of the bar is ordered.

**Bar, runs and hands-on hours for 3 kg in range** (estimates; hands-on is 1.75 h a run for the run, sieving and
weighing, plus preparing the revert):

<!-- BEGIN loop_3kg -->
| Estimate | One pass | Skull and shot re-charged | + oversize in foil packets | + oversize pressed into pellets | Pellets, plus all-revert charges (untested) | O in the 3 kg: one pass / foil / pellets / all-revert (ppm) |
|---|---|---|---|---|---|---|
| Low | 61 kg, 200 runs, 350 h | 40.0 kg, 207 runs, 397 h | 20.9 kg, 249 runs, 508 h | **14.6 kg, 228 runs, 502 h** | 14.6 kg, 229 runs, 504 h | 367 / 423 / 438 / 438 |
| Mid | 30 kg, 100 runs, 175 h | 27.5 kg, 101 runs, 193 h | 17.9 kg, 122 runs, 249 h | **16.1 kg, 110 runs, 240 h** | 9.1 kg, 117 runs, 271 h | 355 / 396 / 401 / 441 |
| Tuned setup | 15 kg, 50 runs, 88 h | 14.3 kg, 51 runs, 98 h | 8.9 kg, 63 runs, 129 h | **7.9 kg, 56 runs, 124 h** | 6.1 kg, 58 runs, 132 h | 356 / 400 / 406 / 425 |
| High | 10 kg, 34 runs, 60 h | 8.3 kg, 34 runs, 65 h | 5.8 kg, 40 runs, 81 h | **4.9 kg, 37 runs, 79 h** | 4.9 kg, 38 runs, 81 h | 359 / 394 / 403 / 404 |
<!-- END loop_3kg -->

#### What shifts the distribution finer, and what the lab can change

| Lever | What it does (literature, unless marked) | On the lab's machine |
|---|---|---|
| **Frequency** | The count-median droplet scales as f^(-2/3) (Lang 1962, [doi:10.1121/1.1909020](https://doi.org/10.1121/1.1909020)). For this alloy: about 94 µm at 20 kHz, **59 µm at 40 kHz** and 45 µm at 60 kHz (calculation). AMAZEMET's product specifications give d50 80–100 µm at 20 kHz, finer at 40 kHz and finer again at 60 kHz, which is induction-only. On a rePOWDER, Al–SiC composite powders made by plasma, arc and induction melting averaged 88.2–120 µm (Jedynak 2024 abstract, [doi:10.21741/9781644903131-17](https://doi.org/10.21741/9781644903131-17)); an Edison summary of the full text gives about 170 µm at 40 kHz against 120 µm at 60 kHz, which doesn't match the abstract and wasn't checked against the paper | **Fixed at 40 kHz.** The lab has a single-frequency 40 kHz generator and transducer. 60 kHz would mean buying a new transducer, generator and plates: not by February |
| **Melt flow rate** (nozzle bore, pour pressure) | Less melt per second keeps the film on the plate thin, so it breaks into smaller drops. Too much flow floods the plate and drips. In molten SAC305 at 20 kHz, more feed raised the median from 118 to 143 µm (Wisutmethangoon 2011, [doi:10.1016/j.powtec.2011.02.016](https://doi.org/10.1016/j.powtec.2011.02.016)) | **The main lever.** Graphite nozzles: 0.5 mm standard, 0.7 mm for Al-Si-Mg, which clogs less. The graining pressure was 0.17–0.23 bar, with turbo at 1.5 bar. The Oct 2 Al run poured too fast, so "most of it did not get atomized" (training notes). Use the smallest bore that pours without clogging and the lowest pressure that keeps the stream on the plate |
| **Amplitude** | Too little and the melt freezes on the plate (Oct 8). More than enough makes the drops *coarser* and the spread wider: raising SAC305 from 60 to 90 % took the median from 100 to 116 µm (Wisutmethangoon 2011) | Slider 50–100 %, plus a choice of booster (1:1, 1.5:1 reducing, 1:1.5 amplifying). Use the lowest amplitude that keeps the whole stream atomizing: about 90 % on a Mo plate with the reducing booster |
| **Superheat** | Hotter melt is a little less viscous and less likely to freeze on the plate or in the nozzle. SAC305 270 → 350 °C: median 143 → 130 µm (Wisutmethangoon 2011). More superheat also means more oxide | The setpoint is 800–840 °C on the wall thermocouple, against a liquidus of about 600–607 °C for 319.0 ([MakeItFrom](https://www.makeitfrom.com/material-properties/319.0-F-Cast-Aluminum), [Total Materia](https://www.totalmateria.com/en-us/material/3250896)). A small lever: mainly against clogging, since 319 freezes over 60–100 K |
| **Where the stream lands** | The plate's amplitude varies along its length, and a stream that misses the plate or lands on a frozen lump doesn't atomize (lab runs Oct 6, 8 and 21) | A gauge now sets the plate height the same way every run ([issue 164](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/164)). Check where the stream lands before heating (SOP) |
| **Charging the off-size again** | Puts the skull, shot, >63 µm powder and machining chips back into later runs (section 5) | Raises the 15–63 µm output per kg of bar about 1.9× at mid and tuned (mid: 0.49 → 0.91 kg from 5 kg), or about 3× at mid and 2.5× tuned if charges of revert alone work, at the cost of more runs. The fines below 15 µm never go back (oxygen) |
| **Sieving** | Sets the cut, not the yield | The lab has 45, 63, 106, 150 and 250 µm sieves, and nothing finer. The lab's powders put under 0.1 % of their counted mass under 15 µm (counted from about 7–11 µm up), so a 63 µm pass is in effect 15–63 µm. A 15 or 20 µm sieve, or air classification, is needed only if the group wants the fines removed and certified. The 63 µm sieve was used for bronze; Al needs its own (SOP) |

**What the lab can actually change** is flow (nozzle and pressure), amplitude, superheat and where the stream lands,
all at 40 kHz. Lang's relation predicts the *count* median: 48 µm for NAB, where the Oct 27 lot measured 47 µm,
and 59 µm for this alloy, where the 6063 lot already measured 60 µm (count D50 from the SEM counts). So the drop
size the capillary waves set is already there. What puts most of the mass above 63 µm is a coarse tail: the Al
lots' *volume* D50 is 84–161 µm. Flooding, dripping and partial atomization make that tail, and the levers above act
on it. Shrinking it is the step from the low to the mid estimate. A 60 kHz conversion would move the whole
distribution down by about a quarter (Lang: 45 against 59 µm), but the mid estimate doesn't need it.

#### Re-melting the oversize: the Oct 2 cup method, corrected

**How it was done.** On Oct 2 the lab charged a cup turned from 3/4-inch 6063 bar:
- **The cup:** 2.75 in long and bored 1/2 in to 2.25 in deep (training SOP; `atomizer-charge/composition_spread.py`).
- **The fill:** 4047 powder tapped in on the lab's powder doser. The training notes say about 8 g; a full cup holds
  8.8 g, 18.6 % of the filled cup's mass (calculation in `composition_spread.py`). That this cup was the Oct 2 charge comes
  from the run log ("Al 4047 powder packed in an Al 6063 cup").
- **The plug:** press-fit, turned from the offcut, with a #60 vent drilled through. The vent lets air trapped under the
  plug leave during pump-down rather than through the powder.
- **Loading:** cups stand plug-up, so the powder drops into metal that is already liquid.

**What happened.** The run melted and poured, but "most of it did not get atomized": the pour pressure was too high
and the plate too far away. PR 179 records the 4047 core as melted, but nothing was weighed, so how much of the powder joined the melt was never
measured.

**For this alloy, cups neither lose nor add much.** The cups would be turned from the group's own 3/4-inch bar, so
the composition doesn't change. Boring a thin cup turns 37.3 g of bar into chips for every 15.9 g of oversize it
carries (calculation, `cup_route()` in `scripts/analysis.py`):

| Cup | Wall | Bar used per cup | Metal charged | Chips | Oversize powder carried |
|---|---|---|---|---|---|
| As made | 0.120 in | 71 g | 40 g | 31 g | 8.8 g |
| Thin | 0.060 in | 65 g | 27 g | 37 g | 15.9 g |

Bar used is the cup and plug stock plus about 3 mm per piece for kerf and facing (`atomizer-charge/` bar budget), at
2.76 g/cm³. The chips are not lost: machined dry, they go back in like any other revert (section 5). Counted that way,
cups with their chips charged again give 0.54 kg of 15–63 µm powder from 5 kg (mid), the same as re-charging only
the skull and shot, against 0.49 kg from one pass (estimates, `scripts/recycle.py`). Each cup carries 16 g of the
roughly 230 g of oversize a run makes, and the cups run out when the bar does, so most of the oversize is still left
over. Foil packets or pressed pellets carry it instead (section 5). *Corrections (Dec 17): the first version of this
section counted only the cup's own metal and gave ×1.14–1.36 more output; the second counted the chips as lost and
gave ×0.58–0.65.*

### 4. Timing: is the atomizer expected to run by mid-February?

**Probably, if the stock cup is repaired or the lab-built cup is made in January. There is little slack. AMAZEMET's
replacement, ordered in early January, would arrive about mid-February, which puts the first run in late February.**

**Where it stands** (issues [269](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/269) and
[450](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/450), PRs
[302](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/302) and
[331](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/331)):
- **The damage.** On Nov 13 a bronze run made shot instead of powder. It burned the stock collection cup's valve seat
  and cracked its glass. No run is recorded since.
- **The open decision.** As of Dec 15, how to replace the cup is still open, and nothing is recorded as ordered or
  made. The O₂ read 352 ppm during that pour, so the chamber also needs a leak or sensor check.

**What is left, and how long each takes:**

| Step | Time | Notes |
|---|---|---|
| Pick the cup route and get the cup: | | |
| (a) repair the stock cup | days, once 4 sets of measurements are taken and the glass and seals are in hand | No spare glass for the cup is recorded. The spare glass and seal the trainer showed are for the melt chamber's viewport (training notes, video 9 at 36:58), which the Dec 4 inventory lists as "Melt Chamber replacement windows + seals"; `atomizer-collection-cup/repair.md` reads them as the cup's. AMAZEMET offered replacement seals and a whole glass container (issue 269). It is the design that failed, so it needs the cone shields, the splash plate the right way round and the stop rule |
| (b) AMAZEMET's replacement container | about 4 weeks from order, plus shipping and customs | Lead time AMAZEMET gave on Dec 3 (issue 269). Ordered in the first week of January, it arrives around early-to-mid February |
| (c) the lab-built B′ cup | days to weeks | 5 lathe parts (one from 4 in bar) and a milled weld fixture, 2 TIG welds, then hydro and leak tests (`atomizer-collection-cup/procedure.md`) |
| O₂ leak or sensor check, cone shields fitted | about a day | Rate-of-rise on the machine; check the O₂ sensor's flow |
| Change from bronze back to Al | about 1 h | The full clean, an Al crucible, a Mo plate (38 in stock), a 0.5 or 0.7 mm graphite nozzle (59 in stock), and Al-only sieves |
| **An Al restart run with the lab's own 4047, weighed and sieved** | 1 day | Four 8-inch 4047 rods are in stock. This measures the lab's real 15–63 µm yield for Al before the group's bar arrives. No Al has been run since Oct 22 |

**The risks:**
- The holiday break falls in the middle of this window.
- If the AMAZEMET container is the route, it arrives about mid-February, and the leak check, the clean-out and the
  restart run then put the first run for the group in late February.
- The first Al run after three months is a tuning run.

**Recommendation.** Repair the stock cup, or build B′, in January. Then run the 4047 restart in late January with
every cut weighed, and send the group the measured yield before their bar arrives.

### 5. Re-atomizing the off-size, and oxygen per pass

The full write-up is [`recycling.md`](recycling.md): what the lab has tried, the routes, oxygen and hydrogen, the loop
model, the setup audit and the tuned-setup row, a test plan on the lab's own 4047, and the literature. The model is
[`scripts/recycle.py`](scripts/recycle.py). In short:

- **What the lab has tried.** One powder-in-a-cup re-melt (Oct 2), not weighed; no re-melt or powder has ever had its
  oxygen measured. The SOP already says "Unatomized metal is feedstock, not waste".
- **What can go back:** everything but the fines. That is the skull cut below its dross cap, the shot above 250 µm,
  the 63–250 µm oversize, a failed run's metal, and dry machining chips (including a cup's bored-out chips).
- **How.** The crucible is filled before pump-down and has no feed port, so revert goes in with the bar, on top of the
  slugs. At 7 kHz loose powder barely couples to the field (skin depth 1–3 mm against 15–250 µm particles), so the
  oversize has to be packed (calculation):

  | Route | Share of its metal back in a later pour (estimate) | Lab can do it now? |
  |---|---|---|
  | Skull and shot (skull pieces count as solid metal) | 0.92 and 0.85 | Yes |
  | Oversize in thin Al-foil packets | 0.60 | Yes |
  | Oversize pressed into pellets, chips into pucks | 0.80 and 0.85 (chip briquettes without flux: 83–94 %, literature) | Needs a press and a die under 20 mm (one may be borrowable on campus) |
  | Oversize in cups bored from the bar, chips charged again | 0.70 and 0.75 | Yes, but adds little (section 3) |
  | Loose powder into a melt that is already liquid | – | No |

- **Oxygen per pass** (simulation; no lot measured). A re-melt carries the oxide film of what is charged: about
  1,350 ppm O on fines below 15 µm, 150 ppm on the oversize, 54 ppm on shot and 45 ppm on chips, for the 4–5 nm film
  measured on atomized Al powder. Pickup in flight follows the chamber's O₂ during the pour. With the chamber near
  50 ppm O₂, one pass gives 15–63 µm powder at about 355 ppm, and the pellet loop 400 ppm on average and 402 ppm in
  its worst full charge at mid (441 and 515 ppm if charges of revert alone are used). For comparison, virgin gas-atomized AlSi10Mg is about 500 ppm (Raza 2021,
  [doi:10.1016/j.matdes.2020.109358](https://doi.org/10.1016/j.matdes.2020.109358), measured), and SAE AMS7018
  allows 1,000 ppm for 20–63 µm AlSi10Mg ([doi:10.4271/AMS7018](https://doi.org/10.4271/AMS7018), specification).

<!-- BEGIN o_short -->
| Stream charged again (central case) | Share of each charge | O in the 15–63 µm powder, melts 1 / 2 / 3 / 6 (ppm) | Re-melts under 500 ppm | Under 1,000 ppm |
|---|---|---|---|---|
| 63–250 µm oversize | 100 % | 355 / 438 / 480 / 517 | 2 | >5 |
| 63–250 µm oversize | 50 % | 355 / 397 / 407 / 410 | >5 | >5 |
| >250 µm shot | 100 % | 355 / 392 / 410 / 427 | >5 | >5 |
| Skull, dross cap cut off | 100 % | 355 / 365 / 370 / 374 | >5 | >5 |
| Dry chips | 100 % | 355 / 382 / 382 / 382 | >5 | >5 |
| <15 µm fines | 100 % | 355 / 1039 / 1380 / 1680 | 0 | 0 |
| <15 µm fines | 50 % | 355 / 697 / 782 / 810 | 0 | >5 |
<!-- END o_short -->

- **Pass limits** (central case): skull, shot and chips more than five re-melts under 500 ppm; the oversize two as
  the whole charge and more than five at half a charge; **fines never**: one re-melt puts the in-range powder at
  1,039 ppm as the whole charge, and at 697 ppm even as half of it, well over virgin powder's 500 ppm. If the
  chamber O₂ during the pour stays near the 240 ppm read on Oct 27 with a leak feeding it, fresh bar alone gives about
  765 ppm, and about 860 ppm if the film is 5 nm and all its oxide is carried: **the
  chamber's O₂ during the pour matters more than the number of passes.**
- **Countermeasures:** O₂ under 50 ppm during the pour, logged at 1 Hz; revert dried (under vacuum, below about
  110 °C); loose revert at most half of each charge, on bar slugs or skull pieces; the skull's dross cap cut off; no salt flux (it adds Na, which modifies
  the Al-Si eutectic, and attacks the crucible). In-crucible degassing and filters don't fit this furnace.
- **Before the group's bar arrives**, run the lab's own 4047 through three passes (five runs) and measure O, N and H by
  inert gas fusion on each sieve cut, 27 analyses at an outside lab, about 4 lab days ([`recycling.md` §6](recycling.md#6-test-plan-the-labs-own-4047-before-the-bar-arrives)).
- **Edison** refused all seven queries with HTTP 402 (five times on Dec 17, the last at 13:28 UTC); the literature came from a manual search, cited in
  [`recycling.md` §7](recycling.md#7-literature-and-edison).

## Files

- `scripts/analysis.py`: every number in sections 1–4. It reads `feedstock-mechanisms/data/particles_all_lots.csv`
  and writes `data/`.
- `data/rod_fit.csv`, `data/charges_run_so_far.csv`, `data/psd_15_63_by_lot.csv`, `data/lang_d50.csv`,
  `data/yield_scenarios.csv`, `data/summary.json`.
- `scripts/recycle.py`: the recycle-loop model and the oxygen-per-pass model (section 5, `recycling.md`). It writes
  `data/recycle_loop.csv`, `data/oxygen_per_pass.csv`, `data/recycle_sensitivity.csv` and
  `data/recycle_summary.json`, and fills the tables between `<!-- BEGIN … -->` markers in this README and in
  `recycling.md`.
- `recycling.md`: the re-atomization write-up.
- `edison/run_edison.py`: the Edison queries, and `edison/_refused_*.json`, the five 402 refusals.
- `scripts/figures.py`: the eight figures in `figures/`, from `data/`, the particle table and the SEM images. The SEM
  images are read with `git show` from commit `9ae2c34` on PR 288's branch
  (`preliminary-data/sem-eds-atomized-powders/`), which isn't on `main`; if it's missing, run
  `git fetch origin pull/288/head` first.
- `scripts/build_pdf.py`: the PDF and its page images (`figures/pages/`). The two run photos are
  `docs/static/images/run_melt.jpg` and `run_pour.jpg`.
- `al-si-cu-319-data-package.pdf`: the data package.

To rebuild:

```bash
pip install pandas numpy matplotlib pillow reportlab pymupdf
python scripts/analysis.py && python scripts/recycle.py && python scripts/figures.py && python scripts/build_pdf.py
```
