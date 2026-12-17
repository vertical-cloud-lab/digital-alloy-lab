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
  - Puga 2009 recovered 81–91 %, and less at higher pressing pressure.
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

<!-- ROUTES -->
<!-- OXYGEN -->
<!-- LOOP -->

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

**The setup to try first in the restart** (estimate, from the above):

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

