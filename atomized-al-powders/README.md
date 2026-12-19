# Atomized Al powders: size, shape, composition and the Dec 17 EDX session (issue 159)

Analysis of the four Al lots in [issue 159](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/159):
9fxeqt and c3k0n5 (logged as 4047), 4yghtr (6063, Oct 6) and u23y78 (Oct 2: 4047 powder packed in a hollowed
6063 bar with a 6063 plug). The EDX data are Ronnie's Dec 17, 2026 session: eight EDAX spectra (a dense
"cluster" and a low-magnification "broad" area per lot) and his NIST DTSA-II report. Both were posted as
attachments to the issue.

## In short

- **Dec 18 update ([section 0](#0-dec-18-update-ronnies-requant-at-5-kv)):** Ronnie's 5 kV standards settle the beam
  energy at 5 kV, his 5 kV requant reproduces exactly, and it agrees with this analysis's 5 keV route. The
  mixture u23y78 still reads like 6063: at the design's 18.6 wt % powder, Si sits 0.32 wt % below the straight
  line between the lots.
- **No public Box share holds these files.** Through the CubXL Pi (BYU network) every Box share posted in this repo and
  its related repos was listed. The only SEM-related one (caliber issue 8) is an EBSD "example" folder for AlSi10Mg from
  July. Everything here comes from the GitHub attachments.
- **The DTSA-II analysis reproduces.** DTSA-II Polaris 2026-10-07 (EPQ 15.1.58, the version named in the report) was run
  headless on the runner.
  - From Ronnie's k-ratios, its XPP correction returns his mass fractions to the fourth decimal.
  - Refitting the spectra against standards that DTSA-II simulates returns nearly the same normalized Si and Mg.
  - The analysis is therefore reproducible, and his standards are not the problem.
- **Why the totals are 4–8 %:** the continuum in all eight spectra ends at **5.04–5.09 keV** (Duane-Hunt limit), not
  at the 15 keV in the file headers. The X-rays were excited by electrons landing at about 5 keV, while the standards
  were measured at 15 keV (their Duane-Hunt limits are 14.8–15.5 keV in the report). With DTSA-II's standards
  simulated at 5 keV instead of 15 keV, the totals rise about sixfold.
  - **Most likely cause: the beam was at 5 kV.** The Oct 26 and Oct 28 SEM sessions on these powders ran at 5 kV
    (0.1 nA and 3.2 nA, from the image data bars). The edge is identical on all four stubs, including 4yghtr, which was
    loaded after a vent.
  - **The other possibility is charging:** the whole powder layer sitting at about −10 kV.
  - One spectrum on the bare stub or tape at the same settings settles it.
- **No lot has 4047's Si.** For simulated nominal 4047 at 5 keV, Si Kα/Al Kα is 0.096. The two "4047" lots give
  0.009–0.013, 4yghtr 0.006 and u23y78 0.005. Depending on the method, that puts the "4047" lots at **1.3–2.7 wt % Si**,
  against 11–13 % for 4047. The EDAX screenshot of 9fxeqt posted in issue 157 on Oct 29 shows the same small Si peak.
  - Either the rod stock logged as 4047 is not 4047, or the top ~0.3 µm that a 5 keV beam samples is far from the bulk.
  - Mg reads 1.5–3.6 wt % in every lot, above both specifications. At 5 keV that is weighted toward the surface
    oxide, where Mg concentrates.
- **Linear mixing cannot be tested with these data.**
  - The cup, plug and powder masses for u23y78 were never recorded.
  - The mixture sits at the 6063 end. The 4047 fraction it implies is **−0.17 ± 0.11 from Si and +0.08 ± 0.14 from
    Mg**, consistent with zero.
  - Had the packed powder been real 4047, each 10 % of it in the charge would have added about 1.2 wt % Si, which
    these spectra would show.
- **Size and shape** (from the Oct 26 and 28 SEM fields): number D50 is 60–78 µm for the three earlier lots and 120 µm
  for u23y78 (rough; clusters merged). Volume D50 is 97–106 µm for 4yghtr and c3k0n5, 161 µm for 9fxeqt and 267 µm
  for u23y78. The share with b/l ≥ 0.9 is 70–73 % for 4yghtr and c3k0n5, 54 % for 9fxeqt and 32 % for u23y78.
  - All are coarse for LPBF.
- **The charging Ronnie saw** fits electrically floating particles. A few-nm oxide skin and the tape's adhesive leave
  megohm contacts, so a particle charges negatively. It looks bright because its field pushes its secondary electrons
  out. It darkens its neighbors because the same field deflects theirs. Charge spreading and local breakdown in the
  oxide make the moving "lava" contrast (literature below).

## 0. Dec 18 update: Ronnie's requant at 5 kV

Ronnie made copies of the eight spectra with the header's beam energy set to 5 kV and quantified them in DTSA-II
against MgO, Al and Si standards he measured at 5 kV
([report](https://github.com/user-attachments/files/36576965/5kV.edited.Al.Atomized.samples.Dec.17.2026.pdf),
[spectra](https://github.com/user-attachments/files/36577018/5kV.edited.copies.of.EDX.atomized.Al.Dec.17.2026.zip)).
The script for this section is `scripts/edx_5kv.py` (with `scripts/dtsa2_matrix_check_5kv.py` for the DTSA-II step).

**The copies and the beam energy**

- **Only the header changed.** In all eight copies the one difference from the original is line 18,
  `#BEAMKV -kV: 15.0` → `5.0`. Every channel is identical (`data/edx-2026-12-17/MANIFEST_5kV_copies.csv` has the
  sha256 sums).
- **The beam was at 5 kV.** His 5 kV standards are bulk (Al and Si also conductive), and DTSA-II puts their
  Duane-Hunt limits at 5.055 (Al), 5.076 (Si) and 5.107 keV (MgO). With the header at 5 kV, the same routine now works on the powder
  spectra and gives 5.016–5.092 keV (mean 5.050), in line with the straight-line fits above (5.04–5.09).
  - Charging would put the powder's limit below the standards' by the charging voltage. The two agree to within a
    few tens of volts, so the powders did not charge enough to matter for EDS.
  - His screenshots in the issue (9fxeqt next to the Al standard at 5 and at 15 kV) show the same thing.
  - So the 15.0 kV in the header is wrong. Why TEAM wrote it is still open (see `edx-metadata/README.md`).

**The DTSA-II numbers reproduce, and the first analysis predicted them**

| Check | Result |
|---|---|
| His k-ratios through XPP at 5 keV, standards at 5 keV, MgO entered as MgO, 35° take-off | His mass fractions and sums to the 4th decimal, all eight spectra (`data/dtsa2/matrix_check_5kV.csv`) |
| The first analysis's fit against standards DTSA-II simulates at 5 keV | Normalized Si 0.04–0.05 wt % higher than his, Mg 0.1–0.3 wt % (about 8 %) higher |
| Un-normalized sums, simulated standards ÷ his measured standards | 2.568 ± 0.003, the same for all eight spectra: the simulated detector collects 2.57× fewer X-rays than the real one, which cancels on normalizing |
| The same k-ratios with the MgO standard entered as pure Mg (the mistake to avoid) | Mg about 1.8× too high (9fxeqt cluster: 3.65 instead of 2.06 wt %); Al and Si barely move |

**The totals are now 23–47 %, not 4–8 %.** The rest of the gap is geometry. The raster covers gaps, tape and particle
faces turned away from the detector. The broad areas, with more tape, total 23–27 %; the dense clusters 34–47 %.

**Composition at 5 kV** (normalized to Mg + Al + Si; `data/edx_5kv_summary.csv`)

| Lot | Si, wt % (cluster / broad) | Mg, wt % (cluster / broad) | Total (cluster / broad) |
|---|---|---|---|
| 9fxeqt (logged as 4047) | 2.12 / 2.67 | 2.05 / 2.35 | 0.47 / 0.24 |
| c3k0n5 (4047, Oct 22) | 2.66 / 2.61 | 3.21 / 2.86 | 0.38 / 0.27 |
| u23y78 (4047 powder in a 6063 cup, Oct 2) | 1.51 / 1.50 | 1.39 / 1.72 | 0.34 / 0.25 |
| 4yghtr (6063, Oct 6) | 1.69 / 1.65 | 1.51 / 1.40 | 0.35 / 0.23 |
| 4047 specification | 11–13 | ≤ 0.10 | |
| 6063 specification | 0.2–0.6 | 0.45–0.9 | |

The counting uncertainties are 0.04–0.17 wt % (1σ, from the report).

- **The conclusions of sections 3 and 4 hold, now with measured standards.**
  - The two "4047" lots carry about 1.5× the Si of the 6063 lot, but only about a fifth of 4047's 11–13 %.
  - Mg reads high in every lot, and highest in c3k0n5, a lot logged as 4047.
- **The 6063 lot reads about 1 wt % high in both Si (1.65–1.69 against 0.2–0.6) and Mg (1.40–1.51 against
  0.45–0.9).** Either the top ~0.3 µm a 5 keV beam samples is richer in Si and Mg than the bulk (for Mg, an oxide film
  enriched in Mg is well documented), or the method has an offset at these levels.
  - One check separates the two: quantify the 5 kV Al standard spectrum as if it were an unknown. More than about
    0.2 wt % Si or Mg there would be an instrumental floor.

**Rule of mixtures at 5 kV.** The ratio of powder to rod for u23y78 comes from the charge design, not a weighing.
byu-vcl's [`atomizer-charge/composition_spread.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/2a608d69/atomizer-charge/README.md#composition-spread-4047-powder-in-6063-cups-264)
records the Oct 2 run as one full as-made cup:

- 38.7 ± 0.7 g of 6063 (cup and plug);
- 8.8 ± 0.4 g of 4047 powder, at 1.60 g/cm³ tapped;
- so **18.6 wt % powder**. Since the tapped density was assumed, the gray band in the figure spans 16–20 %.

![5 kV mixing test](figures/edx_5kv_mixing.png)

*Si (A) and Mg (B) from Ronnie's 5 kV quant, plotted against the share of 4047 in each charge. The two 4047 lots
both sit at 100 % and are drawn side by side. Bars are the report's 1σ counting uncertainties. The dashed line joins
the mean of the 6063 lot to the mean of the two 4047 lots. The diamond is where that line puts u23y78 at the design
fraction.*

| | Si, wt % | Mg, wt % |
|---|---|---|
| 4047 lots (mean of four areas) | 2.52 | 2.62 |
| 6063 lot (4yghtr) | 1.67 | 1.46 |
| u23y78 predicted by the line at 18.6 % | 1.83 ± 0.07 | 1.67 ± 0.12 |
| u23y78 measured | 1.50 | 1.55 |
| 4047 fraction the measurement implies (design: 0.19) | −0.20 ± 0.11 | +0.09 ± 0.15 |
| For comparison: nominal bulk at 18.6 %, from the specifications | 2.2–2.9 | 0.37–0.75 |

The uncertainties use half the difference between a lot's two areas, at least 0.05 wt %, as in section 4.

- **Si: the mixture is not on the line.** It reads 0.32 wt % below it (3.8σ) and 0.17 wt % below the 6063 lot itself.
  The same holds on every route and with either 4047 lot as the end member: f from Si is −0.15 to −0.24
  (`data/mixing_5kv.csv`).
- **Mg is consistent with the line, but tests little.** At 18.6 % the line rises only 0.2 wt % above 6063. That is less
  than the 1.2 wt % spread between the four 4047 areas.
- **Read this as "no sign of the packed powder's Si in the product", not as a measured fraction.**
  - The 0.17 wt % gap below 6063 is about 10 % relative. That is the size of bias to expect between a coarse,
    irregular lot (u23y78, volume D50 267 µm) and a finer, rounder one (4yghtr, 97 µm): Al absorbs Si Kα about 9×
    more strongly than Al Kα (3,300 against 372 cm²/g; Mg Kα 593), so particle shape moves Si/Al far more than
    Mg/Al.
  - Measured against the nominal compositions instead, 18.6 % of real 4047 powder would add about 2.2 wt % Si
    (bulk). Nothing like that is seen.
- **Three ways the powder's Si could be missing:**
  1. **The powder never joined the melt.** Each particle's oxide skin keeps it from coalescing, so packed powder can
     stay behind as dross. The Oct 2 run also atomized only part of its charge.
  2. **The powder that atomized came early in the pour,** before the melt was mixed.
  3. **The 5 kV signal comes from a surface that doesn't follow the bulk** (above).
- **What would test linear mixing:**
  - weigh the cup, plug and powder before the run, and the product and crucible residue after;
  - keep a sample of each input;
  - measure bulk composition: ICP-OES, or polished cross-sections at 15 kV against standards also measured at 15 kV.
  - The `gd4e` (7.5 %) and `8mmz` (15 %) cups in byu-vcl's charge plan, already dosed with 3.04 g and 6.57 g of
    powder, would add two more points on the line, if they haven't been run yet.

## 1. Box

Sterling asked for the files through whatever public Box share had been posted. With the Pi as a SOCKS proxy, the shares
posted in this repo, byu-vcl, caliber, powder-doser, tensegrity-optimization, digital-wetlab and custom-induction-furnace
were listed (about 40 links). They hold drop-test data, videos, photos, furnace documents and, in caliber issue 8, the AlSi10Mg
EBSD patterns. None holds the Dec 17 session or the Oct 26/28 SEM sessions. A share of the Dec 17 folder would add:

- the SEM images of the charging particles;
- the MgO, Al and Si standard spectra;
- the DTSA-II session.

The share links themselves are not repeated here. No file was written on the Pi.

## 2. The DTSA-II analysis, reproduced

| Step | How | Result |
|---|---|---|
| Matrix correction | `scripts/dtsa2_matrix_check.py`: Ronnie's k-ratios (MgO, Al, Si standards, 15 keV), XPP "Non-normal", SuperSet MACs, 35° take-off | His mass fractions to the 4th decimal for all eight spectra (`data/dtsa2/matrix_check.csv`); 38.7° (the EDAX header's take-off) does not match |
| Peak fit | `scripts/dtsa2_requant.py`: DTSA-II filter fit against simulated MgO, Al and Si standards for an SDD like the Octane Plus (130.4 eV), at 15 keV | Normalized Si 2.3–4.0 wt %, Mg 1.8–4.0 wt %, close to the report's 1.9–3.6 and 1.4–3.5 (`data/dtsa2/requant.csv`) |
| Control | Same procedure on simulated nominal 4047 and 6063 | Returns 12.0 wt % Si (4047) and 0.40 Si / 0.68 Mg (6063) |
| At the landing energy | Same fit with standards and XPP at 5 keV | Totals rise about 6× over the 15 keV fit (to 0.88–1.20 for clusters, 0.58–0.69 for broad areas, which include tape); normalized Si 1.5–2.7 wt % |

![EDX spectra](figures/edx_spectra.png)

*A. Cluster spectra of the four lots (colored) against DTSA-II's simulation of Al at 15 and 5 keV (gray). The
measured continuum ends at 5.04–5.09 keV. B. The Mg, Al and Si region, scaled to the Al Kα peak, against nominal 4047
and 6063 simulated at 5 keV. The simulated background is about half the measured one, so compare each peak's height
above its own background.*

**Duane-Hunt limit** (`scripts/edx_analysis.py`).

| Measurement | Value |
|---|---|
| Edge, all eight spectra (straight-line fit of N(E)·E over 3.4–4.8 keV, extrapolated to zero) | 5.04–5.09 keV, ±0.02 each |
| Same fit on DTSA-II's simulated 5 keV spectrum (method check) | 4.99 keV |
| Counts above 5.5 keV, out of ~1.1 million per spectrum | 17–43 (pile-up) |

DTSA-II's own Duane-Hunt routines return 0 for these spectra (`data/dtsa2/duane_hunt_epq.csv`), matching "D-H = ?" in
the report.

**What it means for the numbers.** Each electron landing at 5 keV excites roughly a tenth as much Al K as one at
15 keV. Simulating the standards at 5 keV instead of 15 keV raises DTSA-II's totals about sixfold. The rest of the gap
to 100 % comes from two things: the powder's geometry (gaps, tape in the broad areas, shadowing) and a simulated
detector solid angle that is not the real one. Geometry alone does not produce 4–8 %. Edison's review of rough-target
EDS found that Newbury's tests on 50–80 µm alloy spheres gave raw totals of 64–104 %
([10.1002/sca.4950260302](https://doi.org/10.1002/sca.4950260302)). A total below about 50 % is a standard sign of a
landing-energy problem.

**Beam at 5 kV, or charging to −10 kV?** The Duane-Hunt limit equals the accelerating voltage plus any surface potential
([Newbury 2002, J. Res. NIST 107:567](https://doi.org/10.6028/jres.107.048);
[X-ray microanalysis of insulators in a variable pressure environment](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/F4B9933849C47CFBB930425DB6F3E93B/S1431927602104028a.pdf/xray_microanalysis_of_insulators_in_a_variable_pressure_environment.pdf)),
so the spectra alone cannot tell the two apart.

- **For a 5 kV beam:** the earlier sessions on these powders used 5 kV (3.2 nA on Oct 28, the current Ronnie measured
  on Dec 17), and the edge is the same on all four stubs within 60 V.
  - Charging varies from particle to particle, and the broad areas include tape (their C Kα/Al Kα is 0.22–0.34, against
    0.05–0.26 for the clusters). Any part of a field that stayed near ground would add continuum up to 15 keV, yet only
    17–43 of ~1.1 million counts lie above 5.5 keV. A 15 kV beam would need the particles and the tape in all eight
    fields, on four stubs and across a vent, to sit at the same −10 kV.
  - The standards in the report do reach 15 keV, but they were measured apart from the powders (3.95–3.96 nA against
    3.32 nA, in a DTSA-II session dated Dec 16; the powder spectra are from 9:28–10:20 on Dec 17). They show the
    column was at 15 kV for the standards, not for the powders.
- **For charging:** Ronnie saw charging particles in this session.
- **To decide:** check the HV in the Dec 17 image data bars, or take one spectrum on the bare tape or the stub at the
  same settings. A 15 keV edge there and a 5 keV edge on the powder would mean charging.

## 3. Composition of the three powders

![Si and Mg](figures/edx_composition.png)

*Si and Mg of each lot by three routes. Open circles: Ronnie's DTSA-II run (measured standards, 15 keV). Squares:
DTSA-II with simulated standards at 5 keV. Triangles: fitted peak ratios scaled to DTSA-II's simulated alloys at
5 keV. Two points per route are the cluster and the broad area. Shaded bands: the alloy specifications.*

| Lot | Si/Al (net counts) | Si, wt % (5 keV routes) | Mg, wt % (5 keV routes) |
|---|---|---|---|
| 9fxeqt (logged 4047) | 0.009–0.013 | 1.3–2.7 | 2.2–2.7 |
| c3k0n5 (4047) | 0.013 | 1.8–2.7 | 3.1–3.6 |
| u23y78 (mixture) | 0.005 | 0.7–1.6 | 1.5–2.0 |
| 4yghtr (6063) | 0.006 | 0.9–1.7 | 1.5–1.8 |
| simulated 4047, 5 keV | 0.096 | 12.0 (input) | 0.1 (input) |
| simulated 6063, 5 keV | 0.004 | 0.4 (input) | 0.68 (input) |

- **The "4047" lots carry about 2× the Si of the 6063 lot, but a seventh to a tenth of 4047's.** That needs a bulk check
  before these lots are used as 4047 anywhere.
  - Particle geometry at 5 keV does not explain a 7× Si deficit: absorption is weak at that energy, and Newbury's
    sphere tests moved element ratios by tens of percent, not 7×.
  - A Si-depleted skin is possible: the top ~0.3 µm (Kanaya-Okayama range 0.41 µm in Al at 5 keV) of a rapidly
    solidified particle can start as α-Al on the oxide.
  - So is rod stock that is not 4047.
- **Mg reads high in every lot, including 6063** (1.5–1.8 against 0.45–0.9 wt %), and highest in a lot logged as 4047
  (≤ 0.10 wt % Mg). In Al-Si-Mg powders, Mg concentrates in the surface oxide
  ([Mater. Trans. 42 (2001) 1373](https://www.jstage.jst.go.jp/article/matertrans/42/7/42_7_1373/_article/-char/en)).
  - At 5 keV, a 5–10 nm Mg-rich film can add on the order of 1 wt % apparent Mg (estimate from the film's share of
    the X-ray depth).
  - Mg that evaporates from the melt and condenses on the powder would do the same.
  - Read these Mg values as surface values.
- **Absolute values carry the method's bias.** For Si, the two 5 keV routes differ by about 0.8 wt %, a fit floor under
  the Al peak's tails. The differences between lots, measured the same way, are more reliable than any single value.
  The peak fits' reduced χ² is 8–14, so the spread between the two areas is a better uncertainty than the fit errors.

## 4. Did the mixture follow a rule of mixtures?

For each element, x_mix = f·x_4047 + (1 − f)·x_6063, where f is the 4047 mass fraction of the charge. Each element
gives its own estimate of f (`data/mixing.csv`; both "4047" lots as the 4047 end):

| Route | f from Si | f from Mg |
|---|---|---|
| peak ratios vs simulations, 5 keV | −0.17 ± 0.11 | +0.08 ± 0.14 |
| DTSA-II, simulated standards, 5 keV | −0.20 ± 0.11 | +0.09 ± 0.15 |
| DTSA-II as run (measured standards, 15 keV) | −0.21 ± 0.09 | +0.08 ± 0.15 |

- **The mixture is indistinguishable from 6063.** f is consistent with zero, and Si and Mg do not agree on a positive
  fraction.
- **The test is weak on these data, for three reasons:**
  - The cup, plug and powder were not weighed, so there is no f to compare against.
  - The measured end members differ by only ~1 wt % Si and ~1.3 wt % Mg, close to the spread between two areas of one
    stub.
  - The powder packed into the cup was "freshly atomized 4047" from Sep 29–30. It is not 9fxeqt or c3k0n5, and its
    own composition is unknown.
- **If that powder had been real 4047,** the mixture's Si would sit about 11.6·f wt % above 6063's: 2.3–4.6 wt % for a
  typical f of 0.2–0.4 in a hollow bar. Nothing like that is seen.
  - So either little of the packed powder reached the atomized product (the Oct 2 run atomized only part of its charge),
    or the packed powder had the same low Si as the "4047" lots.
- Edison found no measured homogenization time for such a charge. Induction stirring should mix a fully molten charge
  within minutes, faster than diffusion (√(2Dt) ≈ 2 mm in 3–5 min). Mg loss by evaporation is alloy- and
  temperature-specific: 0.56 against 0.65 wt % Mg for gas and rotating-disk atomization of one AlSi10Mg ingot batch
  ([Ruan 2025](https://doi.org/10.1016/S1003-6326(24)66734-8)).

**What a real test needs:**

- weights of the cup, plug and packed powder;
- a bulk assay (ICP-OES) of each input and of the product;
- powder taken from early and late in the pour, to check for an unmixed start.

## 5. Size and shape

From the SEM fields on GitHub (issue 157, copied on PR 288's branch), segmented with PR 226's pipeline. Three lots come
from [`feedstock-mechanisms/`](../feedstock-mechanisms/) (Oct 26, 137×, 0.98 µm/px). u23y78 is new here
(`scripts/u23y78_psd.py`: Oct 28, 150×, from two downscaled 1100 px exports at 2.51 µm/px, labels inpainted). Values are
equivalent-circle diameters. Shape uses particles ≥ 20 px across, and b/l is the aspect ratio normalized for
pixelation (`data/psd_shape_by_lot.csv`).

| Lot | Particles | Number D10 / D50 / D90 (µm) | Volume D10 / D50 / D90 (µm) | Median circularity | b/l ≥ 0.9 |
|---|---|---|---|---|---|
| 9fxeqt | 424 | 24 / 70 / 157 | 99 / 161 / 257 | 0.978 | 54 % |
| c3k0n5 (4047) | 725 | 55 / 78 / 114 | 71 / 106 / 205 | 0.992 | 73 % |
| 4yghtr (6063) | 1,101 | 27 / 60 / 102 | 61 / 97 / 150 | 0.989 | 70 % |
| u23y78 (mixture) | 206 | 31 / 119 / 271 | 188 / 267 / 373 | 0.922 | 32 % |
| u23y78, unflagged particles only | 91 | 27 / 38 / 167 | 129 / 180 / 199 | 0.987 | 73 % (22 particles) |

- **u23y78 is rough.** Its two images are downscaled, annotated exports. Touching particles merge into clusters (54 of
  206 counted regions are flagged as agglomerated or elongated), and nothing below ~25 µm is counted. It is a coarse lot with many satellites
  and irregular particles, as expected from a run that "shot out" and mostly did not atomize.
- **None of the lots sits in an LPBF cut** (15–45 or 20–63 µm) by volume. Sieving and laser diffraction or dynamic
  image analysis would give PSDs comparable with the literature.

## 6. The charging Ronnie saw

The Dec 17 images are not public, so this is from his description:

- bright metallic particles whose whole surroundings go dark;
- some with moving, "lava-like" contrast.

Mechanisms below are from Edison's review (`edison/literature_high_powder_charging_sem.md`, about 20 sources) and a
manual search.

- **Why particles float:**
  - Aluminum powder carries a 2–4 nm amorphous Al₂O₃ film
    ([Trunov 2005](https://doi.org/10.1016/j.combustflame.2004.10.010)). Mg-bearing alloys also carry MgO or MgAl₂O₄.
  - Contacts through a few-nm alumina film are in the MΩ range until the oxide cracks.
  - The tape's adhesive is insulating. A particle resting on the adhesive or on other particles has no low-resistance
    path to the stub.
  - With a capacitance of a few fF, picocoulombs of charge put it at hundreds of volts to kilovolts.
- **Bright particle, dark surroundings:**
  - At these energies, Al's total electron yield is below 1, so a floating particle charges negatively.
  - Its field accelerates its own secondary electrons toward the detector, so it looks bright.
  - The same field retards or deflects the secondary electrons from the grounded tape and particles around it, so they
    look dark ([Cazaux, Scanning 26 (2004) 181](https://doi.org/10.1002/sca.4950260406)).
- **The moving "lava" contrast:**
  - Charge deposited by the raster spreads through and across the oxide over seconds (dielectric relaxation), and
    scan-history fields change pixel to pixel.
  - The fields across a 3 nm oxide exceed alumina's breakdown strength (4–5 MV/cm) at only 12–15 V. Local breakdown
    and surface discharge then give flickering, flowing patterns.
  - Beam-cracked hydrocarbons can add slowly changing contamination contrast.
- **Effect on EDS:** charging lowers the landing energy, and with it the Duane-Hunt limit, the k-ratios and the totals.
  Inspect the Duane-Hunt limit of every spectrum ([Newbury 2002](https://doi.org/10.6028/jres.107.048)).
  - Charging that builds up during a long acquisition can hide in a near-normal limit, so short or time-sliced
    spectra are the safer check ([Le Berre 2007](https://doi.org/10.1002/sca.20071)).
- **Fixes, with their trade-offs:**
  - Press the powder into genuinely conductive tape or indium foil, or mount it in conductive resin and polish. The
    polished mount is also the route to bulk composition.
  - A 10–20 nm carbon coat, on the standards too; it attenuates O Kα by a few percent.
  - Lower beam current for imaging.
  - Low-vacuum mode.

## 7. Next steps, fastest first

1. **From the Dec 17 session:** read the HV off an image data bar. Post a share of the folder with the SEM images, the
   three standard spectra and the DTSA-II session.
2. **One spectrum on the bare stub or carbon tape** at the session's settings, fitted for its Duane-Hunt limit. That
   separates a 5 kV beam from charging.
3. **EDS of the rod stock logged as 4047:** a polished slice at 15 kV, with the MgO, Al and Si standards measured at the
   same kV and working distance. That shows in one session whether the rods are 4047.
4. **Powder in a polished conductive mount** (or pressed into In foil), at 15 kV with matched standards. Check that the
   Duane-Hunt limit is 15 keV in every spectrum.
5. **ICP-OES** of each rod type and each lot (Si, Mg, Fe, Cu).
6. **For any future mixed charge:** weigh every part, and keep samples of each input.

## Files

- `data/edx-2026-12-17/`: the eight `.msa` spectra as attached to the issue, renamed `<lot>_<area>.msa`.
  `MANIFEST.csv` gives the original names and sha256 sums.
- `data/dtsa2/`:
  - `matrix_check.csv`, `requant.csv`: DTSA-II reruns.
  - `simulated_{5,15}keV.csv`: DTSA-II simulations of nominal 4047, 6063 and pure Al.
  - `duane_hunt_epq.csv`: DTSA-II's own Duane-Hunt routines, which return 0 for these spectra.
- `data/edx-2026-12-17/MANIFEST_5kV_copies.csv`: sha256 sums of Ronnie's 5 kV copies, his Dec 18 report and the zip.
- `data/dtsa2/matrix_check_5kV.csv`: his Dec 18 k-ratios through XPP at 5 keV (MgO, and pure Mg for contrast).
- `data/edx_5kv_summary.csv`, `data/mixing_5kv.csv`: the 5 kV compositions next to the first analysis's routes,
  and the mixing test on every route.
- `data/edx_summary.csv`: per spectrum: count rate, Duane-Hunt limit, net peak counts and ratios, and the compositions
  by every route.
- `data/mixing.csv`: the 4047 fraction implied by each element and route.
- `data/psd_shape_by_lot.csv`, `data/psd/u23y78/`: size and shape (u23y78 segmentation, overlays and summary).
- `data/simulation_ratios.json`: the simulated peak ratios used for scaling.
- `scripts/`:
  - `run_dtsa2.sh`: runs a Jython script against DTSA-II headless. Install DTSA-II Polaris with
    `java -jar dtsa2_Polaris_nojre.jar -options opts.properties`, and use a Java 26 runtime with `--enable-preview`,
    because EPQ 15.1.58 is built for it.
  - `dtsa2_matrix_check.py`, `dtsa2_requant.py`: the DTSA-II steps (Jython 2.7).
  - `edx_analysis.py`: Duane-Hunt fits, peak fits, mixing and figures.
  - `dtsa2_matrix_check_5kv.py`, `edx_5kv.py`: the Dec 18 requant at 5 kV (section 0).
  - `u23y78_psd.py`: segmentation of u23y78.
- `edison/`: the two Edison literature tasks (charging, and EDS on loose powder and mixed melts). Each has its query,
  answer and full trajectory, redacted with `scripts/edison_redact.py`. `run_edison.py submit | wait | fetch`.

To rebuild:

```
DTSA2_HOME=... JAVA26=... scripts/run_dtsa2.sh scripts/dtsa2_matrix_check.py
DTSA2_HOME=... JAVA26=... scripts/run_dtsa2.sh scripts/dtsa2_requant.py
DTSA2_HOME=... JAVA26=... scripts/run_dtsa2.sh scripts/dtsa2_matrix_check_5kv.py
cd scripts && python edx_analysis.py && python edx_5kv.py && python u23y78_psd.py
```

The last step needs PR 288's head (`9ae2c34`) fetched.
