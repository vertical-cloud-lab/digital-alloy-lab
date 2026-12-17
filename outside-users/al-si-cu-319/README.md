# Outside user: 319-type Al-Si-Cu bar, rod fit, runs and 15–63 µm yield

For [issue 480](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/480). An outside academic group plans
to send about 5 kg of a 319-type casting alloy (about 6–7 wt % Si, 3–4 wt % Cu) as 1-inch round bar, due in
mid-February 2027, and wants about 3 kg of 15–63 µm powder. This folder answers four questions:

1. Does the bar fit the crucible?
2. How much goes in per run, and how many runs does 5 kg take?
3. What share of the bar would come out at 15–63 µm?
4. Is the atomizer expected to run by mid-February?

Nothing here needed hardware, and nobody was contacted. Every number says whether it is a **measurement**, a
**calculation** from measurements, a **literature** value or an **estimate**. The group is not named, and costs,
agreements and correspondence are kept out of this repo.

## Answers

### 1. Rod fit: 1-inch bar does not fit. Ask for 3/4-inch bar before the order is placed

- **The limit is 20 mm across.** The bar stands in the gap between the sealing rod, which sits on the crucible's
  axis, and the crucible wall. The lab's SOP says "at most 20 mm across" (SOP PRs
  [325](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/325)/[326](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/326),
  step 4.7). The training SOP, written from AMAZEMET's pre-install call and training videos, says
  "Maximum diameter 20 mm (sealing rod to crucible wall), inner height ~10–12 cm".
- **The crucible.** It is graphite, 225 cm³ in AMAZEMET's quote. Its bore is about Ø57 mm and the sealing rod about
  Ø12.6 mm, which leaves a gap of about 22 mm. AMAZEMET's engineer gave the gap as "around 20 mm". These two diameters
  are scaled from Indutherm's drawing of the same furnace, not measured
  (`atomizer-charge/` on branch `claude/issue-222-20260925-0343`).
- **1-inch (25.4 mm) bar is 5.4 mm over the SOP limit, and 3.2 mm wider than the whole scaled gap.** A round slug of
  it doesn't fit however short it is cut.
- **3/4-inch (19.05 mm) bar fits, with 0.95 mm to spare.** It is what the lab already runs. The NAB charges were four
  slugs of 3/4-inch rod about 125 mm long. They stood above the 10–11 cm crucible and sank into the melt as they
  melted, which the trainer describes as normal.

| Option | Fits? | Bar lost | Work at BYU | Contamination risk | Verdict |
|---|---|---|---|---|---|
| **Supplier sends 3/4-inch (19.05 mm) bar** | Yes, 0.95 mm under the limit | About 2 % to saw cuts | Cut to about 125 mm lengths, about 1 h for 5 kg (estimate) | Lowest: two sawn ends per piece, IPA wipe | **Recommended** |
| 1-inch bar turned down to 3/4 inch at BYU | Yes, after turning | **44 % of the bar** as chips (calculation): 9 kg of 1-inch bar for 5 kg of charge | About 3.5 m of bar in lathe lengths, 2 passes each, roughly 4–6 h of shop time (estimate) | Cutting fluid and tool wear. It needs a dry or light-oil cut and a solvent flush (as in `atomizer-charge/`) | Only if the order can't be changed |
| 1-inch bar cut into short slugs | **No** as round slugs: any slug is still 25.4 mm across. Quartered lengthwise, the pieces are 18 mm across and would fit | 15 % to two 1.5 mm kerfs (calculation) | Long rip cuts down a round bar, hard to hold, about a day (estimate) | Saw debris and burrs, and more cut surface to oxidize | Not recommended |
| 1-inch discs stood on edge | Perhaps, if 14 mm thick or less (scaled model) | 2–5 % | Many cuts | Discs wedge between the rod and the wall. Al grows about 1 % more than graphite by 600 °C, so a wedged disc can crack the crucible or unseat the rod | Not recommended |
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
  - **NAB runs:** 816–1,080 g, which is 108–142 cm³ of metal. The same volume of 319 weighs **299–396 g**.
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

| Lot | What | Particles | 15–63 µm, % of powder mass (95 % CI, particles; fields) | Volume D10 / D50 / D90 (µm) |
|---|---|---|---|---|
| `k7m2q9` | NAB, Oct 27 | 5,937 | 30.5 (27.4–34.0; 14.2–53.6) | 46 / 104 / 208 |
| `4yghtr` | Al 6063, Oct 6 | 1,101 | 11.7 (10.2–13.5; 6.3–18.0) | 61 / 97 / 150 |
| `c3k0n5` | Al 4047, Oct 22 | 725 | 3.9 (3.1–4.9; 3.3–4.6) | 71 / 106 / 205 |
| `abc57t` | Al, run not recorded | 976 | 11.2 (9.7–12.9; 8.4–14.1) | 62 / 84 / 131 |
| `9fxeqt` | Al, run not recorded | 424 | 2.3 (1.7–3.0; 0.5–4.2) | 99 / 161 / 257 |
| `09pol5` | Al, run not recorded | 1,002 | 3.0 (2.3–3.9; 2.2–4.0) | 80 / 141 / 284 |
| `by02uy` | Al, run not recorded | 491 | 1.9 (1.4–2.5; 1.6–2.3) | 84 / 127 / 179 |
| `lo7ty1` | Al, run not recorded | 533 | 1.6 (1.1–2.2; one field) | 101 / 159 / 219 |

**The one weighed run** (measurement: sieve weights, [issue 219](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6509252104)):
- **Pooled Oct 27 + 28:** the NAB charge was 1,938 g. 9.7 % of it was below 63 µm and 52.4 % below 250 µm.
  61.8 % came out of the plate at all; the rest was skull and unatomized metal.
- **Oct 27 alone:** the lab's split of the pooled weights puts 91.2 % of the charge below 250 µm and about
  **17 % below 63 µm**. Under 15 µm is negligible: 0.01 % of the SEM mass.
- **SEM against sieve.** SEM put 33 % of NAB's sub-250 µm powder below 63 µm, and the sieve put 18.5 % there. So the
  SEM shares above are probably high, by up to 1.8×.

**Estimates for the 319-type bar** (% of the bar charged that ends up as 15–63 µm powder):

| Estimate | 15–63 µm, % of bar | Basis | Bar for 3 kg in range, one pass | Bar for 3 kg, oversize re-melted in 319 cups | In range from 5 kg of bar: one pass (with re-melt) |
|---|---|---|---|---|---|
| Low | **5 %** | The lab's Al runs as run so far (measurement plus estimate) | 60 kg | 44 kg | 0.24 kg (0.33) |
| Mid | **10 %** | The best weighed run (NAB, Oct 27), scaled to Al (measurement plus calculation) | 30 kg | 22 kg | 0.49 kg (0.66) |
| High | **30 %** | Tuned ultrasonic Al powder in the literature (literature) | 10 kg | 7 kg | 1.47 kg (1.99) |

- **Low.** SEM puts 4 % (4047) and 12 % (6063) of the collected Al powder in range, and that method ran about 1.8×
  high on NAB. The logs say the Al runs made "little powder". 5 % assumes the restart fixes get most of the charge
  through the plate; without them it would be 1–4 %.
- **Mid.** Oct 27 put 16.9 % of its charge below 63 µm. At the machine's fixed 40 kHz, Lang's capillary-wave relation
  (literature) gives a median droplet of 59 µm for an Al-Si-Cu melt and 48 µm for NAB, 1.23× larger. Scaling NAB's
  measured distribution up by 1.23× keeps 60 % of its in-range mass: 10.1 % of the bar.
- **High.**
  - Al-10Cu on an AMAZEMET rePOWDER had D10/D50/D90 of 36/65/78 µm (Ukabhai 2025,
    [doi:10.1051/matecconf/202541703001](https://doi.org/10.1051/matecconf/202541703001)), so roughly 40 % of the
    powder was below 63 µm.
  - CuAl9.5Fe on a rePOWDER turned 77 % of its charge into powder (Müller 2023,
    [doi:10.1088/1757-899X/1296/1/012036](https://doi.org/10.1088/1757-899X/1296/1/012036)).
  - The lab has not reached either yet.
- **Re-melt column.** Every charge after the first is built from cups turned from the same 3/4-inch bar and packed
  with oversize powder. Thin-walled cups carry 37 % powder, and the estimate assumes 60 % of it ends up in the pour.
  That gives 1.36× the in-range output for 1.59× the runs (calculation).

**The request needs 60 % of the bar in 15–63 µm.** That is twice the high estimate and six times the mid one. With
5 kg of bar, plan on roughly **0.5 kg** of 15–63 µm powder (mid), or 1.5–2 kg if the Al process reaches published
results. Getting 3 kg needs either about 10 kg of bar (high) to 30 kg (mid), or a wider cut, or a first batch to
measure the real yield before the rest is ordered.

### 4. Timing: is the atomizer expected to run by mid-February?

*In progress: this section is filled in later in the same PR.*

## Files

- `scripts/analysis.py`: every number above. It reads `feedstock-mechanisms/data/particles_all_lots.csv` and writes
  `data/`.
- `data/rod_fit.csv`, `data/charges_run_so_far.csv`, `data/psd_15_63_by_lot.csv`, `data/lang_d50.csv`,
  `data/yield_scenarios.csv`, `data/summary.json`.

To rebuild: `pip install pandas numpy && python scripts/analysis.py`.
