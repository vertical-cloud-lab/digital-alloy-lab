# Atomized Al powders: size, shape, composition and the Dec 17 EDX session (issue 159)

Analysis of the four Al lots in [issue 159](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/159):
9fxeqt and c3k0n5 (logged as 4047), 4yghtr (6063, Oct 6) and u23y78 (Oct 2: 4047 powder packed in a hollowed
6063 bar with a 6063 plug). The EDX data are Ronnie's Dec 17, 2026 session: eight EDAX spectra (a dense
"cluster" and a low-magnification "broad" area per lot) and his NIST DTSA-II report. Both were posted as
attachments to the issue.

## In short

- **Dec 20 update, second ([section 0000](#0000-dec-20-update-2-which-4047-and-6063-compositions-and-can-particle-shape-make-mg-read-high)):**
  - The comparisons use the Aluminum Association limits (4047: Si 11.0–13.0, Mg ≤ 0.10; 6063: Si 0.20–0.6, Mg
    0.45–0.9), and simulated alloys at the middle of those ranges. Ronnie's DTSA-II quant uses no alloy composition,
    only the MgO, Al and Si standards.
  - Particle shape can't make Mg read high. Al absorbs Mg Kα only a little more than Al Kα, and a Monte Carlo of a
    rastered 60 µm sphere reads 3 % less Mg than a flat surface, at 5 and at 15 kV.
  - A MgO skin 1–4 nm thick (or 4–15 nm of spinel) does give the measured 1.4–3.2 wt % at 5 kV. At 15 kV the
    same skin would read 0.35–0.8 wt %, so a 5/10/15 kV series on one field separates skin from bulk.
- **Dec 20 update ([section 000](#000-dec-20-update-the-oct-26-session-and-a-refit-against-ronnies-measured-standards)):**
  - "Oct 26" is the SEM session filed on Box as `2026-10-27`. All 20 of its images record HV 5.00 kV, and its three
    spectra end at 5.05–5.10 keV, while TEAM wrote 20.0 kV and a 30.00 mm working distance. The beam was at 5 kV.
  - Fitting the raw spectra against Ronnie's measured MgO, Al and Si standards reproduces his k-ratios to the fourth
    decimal, at 5 kV and at 15 kV. Against the same standards, AlSi10Mg reads 11.7–11.9 wt % Si.
- **Dec 19 update ([section 00](#00-dec-19-update-what-the-box-copy-adds)), from the Box copy:**
  - The SEM's own record in every Dec 17 TIFF is 5.00 kV. TEAM's 15 kV was stale, and so were its working distance and
    take-off angle. The same happened on Oct 26, when TEAM wrote 20 kV.
  - An Al standard read as an unknown shows no Si floor. AlSi10Mg on the same SEM at 5 kV reads 6–9× the Si/Al of the
    "4047" lots, so those lots really are Si-poor.
  - The lots' Si/Al and Mg/Al repeat across sessions about as well as two areas on one stub. With all sessions
    pooled, u23y78 still shows no sign of the packed powder's Si (f = −0.03 ± 0.07 against 0.19).
  - The "charging particle" is a thin, crumpled flake, likely oxide, not a metal sphere.
  - Volume D50 repeats within 2–15 % on new fields; number-weighted sizes don't.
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

## 0000. Dec 20 update (2): which 4047 and 6063 compositions, and can particle shape make Mg read high?

Ronnie asked which 4047 and 6063 compositions the EDX results are compared against. He also suggested that Mg reads
high because the particles are spheres rather than a polished surface, through absorption. The scripts are
`scripts/dtsa2_sphere_mc.py` (DTSA-II Monte Carlo) and `scripts/sphere_mc_summary.py` (tables and figure).

### The reference compositions

| | 4047 | 6063 |
|---|---|---|
| Aluminum Association limits, wt % (the "specification" rows and the shaded bands in the figures) | Si 11.0–13.0, Mg ≤ 0.10, Fe ≤ 0.8, Cu ≤ 0.30, Mn ≤ 0.15, Zn ≤ 0.20 | Si 0.20–0.6, Mg 0.45–0.9, Fe ≤ 0.35, Cu, Mn, Cr, Zn and Ti ≤ 0.10 each |
| Simulated alloy, wt % (`dtsa2_requant.py`, `edx_analysis.py`) | Al 86.40, Si 12.00, Fe 0.80, Cu 0.30, Zn 0.25, Mn 0.15, Mg 0.10 | Al 98.74, Mg 0.68, Si 0.40, Fe 0.18 |

- **Ronnie's DTSA-II quant, and the refits against his standards, use no alloy composition.** Only the MgO, Al and Si
  standards enter. The alloy limits are only what the results are compared with.
- **The simulated alloys** put Si and Mg at the middle of their ranges (12.0 and 0.68 wt %). They are the controls in
  section 2 and set the scale of the peak-ratio route: Si Kα/Al Kα is converted to wt % with the simulated 4047, and
  Mg Kα/Al Kα with the simulated 6063.
- **The mixing tests use the measured lots as end members,** not either composition.
- **These are the registered limits, not the rods' own analysis.** The supplier's certificate (mill test report)
  would give each heat's actual composition; none is in this repo.
- One slip: the simulated 4047 has Zn 0.25 wt %, above the 0.20 limit. It moves 0.05 wt % between Zn and Al and changes
  nothing above.

### Particle shape lowers Mg a little; it can't raise it

![Mg from a simulated sphere and a skin](figures/sphere_mc_mg.png)

*A: Mg that a 60 µm sphere would read, against the flat surface it was simulated from and the lots as measured.
B: the same spheres under a MgO skin. Gray bands: the alloy limits (A) and the lots' 5 kV Mg (B).*

- **Why it's small:** what counts is how strongly the Al around it absorbs each line. Mg Kα (1.25 keV) is below
  Al's K edge (1.56 keV), so Al absorbs it only a little more than Al Kα: 593 against 372 cm²/g. Si Kα
  (1.74 keV) is above the edge, and Al absorbs it about 9× more (3,300 cm²/g). Section 0's remark about particle shape
  and absorption was about Si.
- **Why it's downward:** on the half of a sphere facing the detector, X-rays leave along shorter paths than from a
  flat surface at 35°; on the other half, along longer ones or through the particle. A line that Al absorbs more than
  Al Kα gains a little on the near half and loses more on the far half.
- **Monte Carlo** (`scripts/dtsa2_sphere_mc.py`): DTSA-II's NISTMonte, the beam rastered evenly over a 60 µm sphere
  on carbon, 35° take-off, characteristic X-rays only, compared with a flat surface of the same alloy. The sphere is
  far larger than the electron range (0.4 µm at 5 kV, 2.6 µm at 15 kV), so the result holds across these lots'
  sizes. 6063 is the simulated alloy above; 4047 is Al-12Si-0.1Mg, without the minor elements, which triple the run
  time and barely change how Mg, Al and Si Kα are absorbed.

| Simulated | Mg/Al, sphere ÷ flat | Si/Al, sphere ÷ flat | Mg, wt %: flat → sphere | Si, wt %: flat → sphere |
|---|---|---|---|---|
| 6063, 5 kV | 0.970 | 0.919 | 0.68 → 0.66 | 0.40 → 0.37 |
| 6063, 15 kV | 0.974 | 1.040 | 0.68 → 0.66 | 0.40 → 0.42 |
| 4047, 5 kV | 0.967 | 0.919 | 0.10 → 0.10 | 12.0 → 11.1 |
| 4047, 15 kV | 0.971 | 1.021 | 0.10 → 0.10 | 12.0 → 12.2 |

- **Measured at 5 kV:** 4yghtr (6063) reads 1.41–1.51 wt % Mg, 2.1–2.2× 6063's mid-range of 0.68. 9fxeqt and c3k0n5
  (logged as 4047) read 2.06–3.22 wt %, 20–30× 4047's 0.10 maximum. Shape alone moves Mg by 3 %, and downward.
- **Neighbors push the same way.** The simulated sphere stands alone. In packed powder, neighboring particles also block
  part of each X-ray path, which costs the more strongly absorbed lines most. That lowers Mg/Al and Si/Al further.
  - The one powder-and-polished pair on this detector agrees. AlSi10Mg at 15 kV gives Mg Kα/Al Kα 0.0087 ± 0.0011 on
    the Apr 17 powder and 0.0127 ± 0.0012 on the Apr 30 polished print; Si Kα/Al Kα is 0.050 against 0.061.
  - They are different samples and the print's fit is poor (reduced χ² 113), so read this as a direction, not a size.
- **The method doesn't inflate Mg on a flat surface.** Against the same 5 kV standards, AlSi10Mg (the polished Aug 19
  sample, and Sep 16 and 23) reads 0.24–0.27 wt % Mg (limits 0.20–0.45), and the Al standard read as an unknown gives
  0.00 (section 000).

### What can make Mg read high: Mg at the surface

- **A 5 kV beam takes its X-rays from the top ~0.3 µm,** so an oxide skin a few nm thick counts. Here shape does
  matter: over most of a sphere the beam crosses the skin at a slant. The same skin therefore adds about twice as much
  Mg on a sphere as on a flat surface (5 nm of MgO on 6063: +3.6 wt % against +1.9 wt % at 5 kV).
- **On a 60 µm sphere, each nm of MgO adds about 0.73–0.75 wt % Mg at 5 kV, but only 0.10 wt % at 15 kV.**

| Lot | Mg at 5 kV, wt % (Ronnie's quant) | MgO skin that gives it | What 15 kV would then read, wt % |
|---|---|---|---|
| 4yghtr (6063; bulk taken as 0.68) | 1.41–1.51 | 1.1–1.2 nm | 0.76–0.78 |
| 9fxeqt (logged as 4047; bulk taken as 0.10) | 2.06–2.36 | 2.7–3.1 nm | 0.35–0.39 |
| c3k0n5 (4047; bulk taken as 0.10) | 2.87–3.22 | 3.8–4.3 nm | 0.46–0.51 |

- **A skin like that is likely.** It takes 1–4 nm of MgO, or 4–15 nm of spinel (MgAl₂O₄), which holds 3.5× less Mg
  per nm.
  - Al powder carries a 2–4 nm oxide once it meets air
    ([Trunov 2005](https://doi.org/10.1016/j.combustflame.2004.10.010)).
  - In Al-Si-Mg powder heated past about 400 °C, the dissolved Mg moves into that oxide until Mg/Al is about 0.5,
    spinel's ratio (synchrotron XPS of the top 1.5 nm,
    [Mater. Trans. 42 (2001) 1373](https://www.jstage.jst.go.jp/article/matertrans/42/7/42_7_1373/_article/-char/en)).
  - These melts sat at 810–840 °C under 13–140 ppm O₂. Of Al, Si and Mg, Mg is the most volatile and the most
    readily oxidized.
- **The thicknesses for 9fxeqt and c3k0n5 assume 4047's 0.10 wt % bulk Mg.** By their Si these lots aren't 4047, so
  their bulk Mg is unknown. If the rods hold more Mg, the skin is thinner.
- **A skin doesn't explain the Si.** 4yghtr also reads about 1 wt % more Si than 6063 allows (1.65–1.69 against
  0.2–0.6), and the "4047" lots far too little. A MgO skin lowers Si by a few % of its value; it can't add or remove
  whole percent. That still needs a bulk check.

### How to tell skin, bulk and shape apart in one session

1. **Measure one field at 5, 10 and 15 kV,** each against standards measured at the same kV (Ronnie has MgO, Al and
   Si at all three).
   - Mg in a skin falls steeply with kV: about 1.45 → 0.77 wt % for 4yghtr, and 2.1–3.2 → 0.35–0.51 for the "4047"
     lots.
   - Mg in the bulk reads the same at every kV.
   - Shape alone reads about 3 % low at every kV.
2. **Polish a mounted cross-section of the powder** and measure at 5 kV. With the skin cut away, Mg should drop to the
   bulk value.
3. **Take a 5 kV spectrum of the commercial AlSi10Mg powder** (Mg 0.20–0.45 %). It shows whether commercial powder
   carries the same skin or only ours does.
4. **ICP-OES on the rods and lots** gives the bulk without any skin.

## 000. Dec 20 update: the Oct 26 session, and a refit against Ronnie's measured standards

On Dec 20 Ronnie asked which run section 00's "Oct 26 (20 kV recorded, 5 kV beam)" refers to, and what voltage the
beam was supposed to have. He also posted the MgO, Al and Si standard spectra he quantifies against
([caliber issue 12](https://github.com/vertical-cloud-lab/caliber/issues/12#issuecomment-7877095979)). The scripts are
`scripts/oct26_session.py` (the session table, both figures, the standards' Duane-Hunt limits and the comparison with
his reports) and `scripts/dtsa2_fit_measured_standards.py` (DTSA-II).

### "Oct 26" is an SEM session, filed on Box as `2026-10-27`

It isn't an atomizer run. It is the SEM session Ronnie described in the issue that afternoon ("I went and looked at 4
of the powders under the SEM today"). Its files are in a Box folder named `2026-10-27`, but every TIFF and every
spectrum in it is dated Oct 26.

| Time (Oct 26, PM) | What | Lot | What was recorded |
|---|---|---|---|
| 2:22–2:58 | 20 SEM images (137× fields and close-ups) | abc57t, c3k0n5, 4yghtr, 9fxeqt | SEM's own record (TIFF metadata and data bar): **HV 5.00 kV**, 0.10 nA, spot 8, WD 10.03–10.06 mm |
| 3:12 | spectrum `EDS 9fxeqt`, 119 s live | 9fxeqt | TEAM: **20.0 kV** (`.msa` and `.spc`), WD **30.00 mm** (`.xml`), take-off 52.7°. Duane-Hunt limit **5.10 keV** |
| 3:19 | spectrum `EDS sun spot`, 79 s live | 4yghtr | the same TEAM values. Duane-Hunt limit **5.08 keV** |
| 3:22 | spectrum `EDS broader sarea`, 149 s live | 4yghtr | the same TEAM values. Duane-Hunt limit **5.05 keV** |

(`data/box-2026-12-20/oct26_session.csv`. `data/box-2026-12-20/MANIFEST.csv` gives the Box path, size and sha256 of
every file used. The three spectra were already committed as `data/box-2026-12-19/spectra/2026-10-26_*.msa`.)

- **The beam was supposed to be at 5 kV, and it was.** The SEM recorded 5.00 kV in every image of the session, and the
  continuum of all three spectra ends at 5.05–5.10 keV. A 20 kV beam on the same detector (the Nov 13 Al standard)
  gives continuum out to 20 keV. These spectra have 18–26 of about a million counts above 5.5 keV.
- **No image was saved while the spectra were taken.** The last image is from 2:58 PM, 14 minutes before the first
  spectrum. In that gap the current was raised: the spectra collected 6,800–12,900 counts/s, about what 3.3 nA gave on
  Dec 17 and some 30× what 0.10 nA would give. The kV didn't change; the Duane-Hunt limit pins it at 5 kV.
- **The lots:** 4yghtr is the 6063 from the Oct 6 run, the first run in this issue. 9fxeqt is the lot logged as 4047.
  abc57t and c3k0n5 were imaged but got no spectrum.
- **So TEAM's 20 kV, 30 mm and 52.7° did not come from the microscope that day.** The files don't say where they came
  from; they could be an earlier setup or TEAM's defaults. On Oct 28 TEAM's kV and working distance matched the SEM's
  record, and on Nov 11 and 13 its kV followed the beam through all five settings. So the link works on some days and
  not on others.

![Oct 26: what each record says](figures/oct26_session_kv.png)

*A: the SEM's own record for every image (blue circles), TEAM's header for each spectrum (orange crosses), and the
Duane-Hunt limit of the same spectra (green diamonds). B: the three Oct 26 spectra against the Nov 13 Al standard
measured at 5 kV (dashed) and at 20 kV on the same detector, each scaled to its Al Kα peak.*

![Oct 26 data bars](figures/oct26_databars.png)

*The data bars burned into three of the session's TIFFs: the first image, a 4yghtr field, and the last image before
the spectra.*

### Refit against the measured standards

The standards are in `data/standards-2026-11/`, renamed `<standard>_<kV>kV.msa` (`MANIFEST.csv` gives the original
names, the zips and sha256 sums). MgO and Si were measured on Nov 11 and Al on Nov 13, each at 5, 10, 15, 20 and 25 kV,
3.15–4.10 nA and about a million counts. Section 2 had taken them for part of the DTSA-II session dated Dec 16; they
are a month older.

- **Each file was excited at the energy in its name.** The Duane-Hunt limits of the 5 kV files are 4.99 keV (Al),
  4.96 keV (Si) and 5.26 keV (MgO, an insulator with a weak continuum). The higher-kV files follow their headers
  (`data/standards-2026-11/duane_hunt.csv`).
- **The fit reproduces both of Ronnie's reports from the raw spectra.** This is DTSA-II's filter fit against these
  standards, with MgO entered as MgO, the probe currents from the headers, a 35° take-off angle and an SDD of 127.9 eV
  at Mn Kα:
  - at 5 keV against the 5 kV standards (his Dec 18 requant of the 5 kV copies), every k-ratio rounds to his, within
    0.00005. Normalized Si and Mg agree within 0.02 wt %;
  - at 15 keV against the 15 kV standards (his Dec 17 run: physically wrong, but a check of the pipeline), every
    k-ratio again agrees within 0.00005, at most 1 report SD;
  - with 130.4 eV instead (the Dec 17 header's resolution, at 1.92 µs) the k-ratios move by up to 1.5 % relative at
    5 keV and up to 4 % at 15 keV. So his DTSA-II detector was evidently set to 127.9 eV, the resolution in the
    standards' headers.
- **Nothing in sections 0, 3 and 4 changes.** Section 0's compositions and mixing test were built from his numbers,
  and the refit returns them.
- **Controls against the same 5 kV standards.** These files carry no probe current, so 3.2 nA is assumed and only the
  normalized values mean anything:

| Spectrum | Si, wt % | Mg, wt % | Specification |
|---|---|---|---|
| AlSi10Mg, 5 spectra (Aug 19 polished, Sep 16, Sep 23) | 11.7–11.9 | 0.24–0.27 | Si 9–11, Mg 0.20–0.45 |
| Al standard of Nov 13, as an unknown | 0.06 | 0.00 | pure Al |
| "4047" lots, Dec 17 (9fxeqt, c3k0n5) | 2.1–2.7 | 2.1–3.2 | 4047: Si 11–13 |
| 4yghtr (6063), Dec 17 | 1.65–1.70 | 1.41–1.51 | 6063: Si 0.2–0.6, Mg 0.45–0.9 |
| Oct 26 spectra at 5 keV (9fxeqt; 4yghtr ×2) | 1.9; 1.2–1.3 | 2.3; 1.3–1.9 | |
| Oct 28 areas (u23y78, lo7ty1, by02uy, 09pol5) | 1.4, 1.2, 1.5, 4.4 | 0.9–1.4 | |

(`data/dtsa2/measured_standards_quant.csv`; the comparison with the reports is `measured_standards_vs_report.csv`.)

- **Against measured standards, AlSi10Mg reads 11.7–11.9 wt % Si**, 0.7–0.9 wt % above the top of its range, with its
  Mg inside its range. The method finds Si when it is there, so the "4047" lots' 2.1–2.7 wt % is real: about a fifth
  of 4047's.

## 00. Dec 19 update: what the Box copy adds

On Dec 19 Sterling shared a copy of Ronnie's SEM folder on Box, because the original can't be given a public link.
The link is in the issue and isn't repeated here. The copy has 454 items, and the runner can read it directly, with
no Pi needed. It holds:

- the Dec 17 session: the spectra in all four of EDAX's formats, an SEM image of each EDX area, and four images of
  the charging;
- the Oct 26 and Oct 28 sessions on the same lots, with spectra and full-resolution TIFFs;
- an Al standard measured at 5, 10, 15, 20 and 25 kV on Nov 13;
- AlSi10Mg spectra from April to September.

**It doesn't hold the MgO, Al and Si standard spectra or the DTSA-II session.** Ronnie posted the standards on Dec 20,
and section 000 refits against them. The scripts are `scripts/box_followup.py` (EDX, metadata and figures) and
`scripts/box_psd.py` (size and shape). Their outputs are in `data/box-2026-12-19/`, whose `MANIFEST.csv` gives the Box
path, size and sha256 of every file used. Renamed copies of the spectra used are in `spectra/`.

### The beam was at 5 kV; TEAM's record was stale on Oct 26 and Dec 17

All 12 Dec 17 TIFFs carry the SEM's own record (Thermo Fisher Apreo, FEI tag 34682): **HV 5.00 kV, 3.2 nA, spot 13,
working distance 9.60–10.11 mm**. The data bars burned into the images say the same, and Ronnie's own file names on
Box already say "5kV" (`data/box-2026-12-19/tiff_metadata.csv`).

| Session | TEAM's kV | TEAM's take-off / working distance | Amp time | Duane-Hunt limit | SEM's own HV |
|---|---|---|---|---|---|
| Aug 19, Sep 16, Sep 23 (AlSi10Mg) | 5 | 35.0–36.0° / 9.97–10.82 mm | 7.68 µs | 4.99–5.04 keV | 5.00 kV (Aug 19 TIFF) |
| **Oct 26** (9fxeqt, 4yghtr; Box folder `2026-10-27`) | **20** | **52.7° / 30.00 mm** | 7.68 µs | **5.05–5.10 keV** | 5.00 kV (all 20 TIFFs, 2:22–2:58 PM; WD 10.03–10.06 mm; section 000) |
| Oct 28 (u23y78, lo7ty1, by02uy, 09pol5) | 5 | 35.1–35.4° / 10.04–10.30 mm | 7.68 µs | 5.04–5.07 keV | 5.00 kV (TIFFs; WD 10.0–10.2 mm) |
| Nov 13 (Al standard, five kV) | 5, 10, 15, 20, 25 | 35.4° | 7.68 µs | 4.99, 9.82 keV, then past 12 keV | (no TIFF) |
| **Dec 17** (four lots) | **15** | **38.7° / 13.26 mm** | **1.92 µs** | **5.04–5.09 keV** | **5.00 kV (12 TIFFs; WD 9.60–10.11 mm)** |

(`data/box-2026-12-19/session_check.csv`. Above 10 kV the straight-line Duane-Hunt fit reads low, because the
detector's efficiency falls off. There it only shows that the continuum reaches past 12 keV.)

- **When TEAM's kV is right, its working distance matches the SEM's (about 10 mm) and its take-off angle is 35°.**
  - On Oct 26 and Dec 17, TEAM held a working distance the stage wasn't at (30.00 and 13.26 mm) and a kV the column
    wasn't at (20 and 15 kV). So in those sessions TEAM was not picking up the microscope's state. Where its values came
    from (an earlier setup, or TEAM's defaults) isn't in the files.
  - On Nov 13, TEAM's kV followed the column through all five settings.
  - The `.spc` files, TEAM's own format, carry the same 15.0 and 20.0 kV, so this is not an export problem.
  - On Dec 17 the amplifier time was also 1.92 µs instead of the usual 7.68 µs (resolution 130.4 eV against 127.9 eV).
    That is another sign that a different saved setup was loaded.
- **This also explains the 38.7° take-off angle** that section 2 found in the headers. TEAM computes the take-off
  angle from its working distance, so on Oct 26 and Dec 17 its own eZAF quant used 52.7° and 38.7°. Ronnie's DTSA-II
  runs used 35°, which is right for a 10 mm working distance.
- **A quick check for every session:** before acquiring, compare the kV and working distance in TEAM with the SEM's
  data bar. If they disagree, TEAM isn't reading the microscope. A Duane-Hunt fit on any spectrum catches the kV
  afterwards.

### No instrument floor, and the method finds Si when it is there

![Si/Al and Mg/Al by lot and session](figures/edx_sessions.png)

*Si Kα/Al Kα (A) and Mg Kα/Al Kα (B) of every 5 kV spectrum in the copy, from the same Gaussian fit as section 3.
Color is the session; open circles are the Dec 17 broad areas. The dashed lines are DTSA-II's simulated flat 4047 and
6063 at 5 keV. Gray squares are the controls (`data/box-2026-12-19/edx_sessions.csv`).*

- **The Al standard, quantified as an unknown** (Nov 13, 5 kV): Si/Al = 0.0000, and Mg/Al = 0.0024 ± 0.0011, about
  0.16 wt % on section 3's peak-ratio scale. There is no Si floor, and the Mg floor is a tenth of what the 6063 lot
  shows. That rules out the instrumental offset that section 0 left open.
- **AlSi10Mg on the same SEM and detector at 5 kV:** Si/Al = 0.0835–0.0851 across five spectra (the polished Aug 19
  sample, and four from Sep 16 and 23). TEAM's own eZAF puts these at 10.5–10.7 wt % Si.
  - The "4047" lots give 0.009–0.013, a sixth to a ninth of that. The 6063 lot gives 0.005–0.007.
- **Powder shape costs some Si signal, but not that much.** AlSi10Mg powder (Apr 17, 15 kV) gives Si/Al 0.048–0.050,
  against 0.061 for a polished AlSi10Mg print at the same kV: about 20 % lower, not 85 %.
- **So the "4047" lots really do carry only about 1–2 wt % Si.** Neither a 5 kV beam nor loose powder explains it.
  Either the rods logged as 4047 aren't 4047, or the lots are mislabeled.
  - One session settles it: a polished slice of a leftover rod at 5 kV, next to the AlSi10Mg sample.
- **Mg:** the polished AlSi10Mg reads Mg/Al 0.0060–0.0065, about 0.4 wt % Mg on the same scale, inside AlSi10Mg's
  0.20–0.45 %. So the peak ratio measures Mg correctly on a flat sample.
  - The powders' 2.4–5.4× the value for simulated 6063 is therefore real surface Mg, which fits a Mg-rich oxide skin.
  - TEAM's standardless eZAF reads 1.5–1.6 wt % Mg on that same AlSi10Mg, so don't use its Mg numbers at 5 kV.

### The same lots repeat across sessions

| Lot | Si Kα/Al Kα, Oct 26 or 28 | Si Kα/Al Kα, Dec 17 (cluster / broad) | Mg Kα/Al Kα, Oct 26 or 28 | Mg Kα/Al Kα, Dec 17 (cluster / broad) |
|---|---|---|---|---|
| 9fxeqt (logged 4047) | 0.0093 | 0.0094 / 0.0133 | 0.040 | 0.036 / 0.041 |
| 4yghtr (6063) | 0.0055 (broad), 0.0047 (one particle) | 0.0065 / 0.0063 | 0.025, 0.034 | 0.027 / 0.025 |
| u23y78 (mix) | 0.0058 | 0.0054 / 0.0054 | 0.024 | 0.025 / 0.030 |

- **Sessions seven to eight weeks apart differ about as much as two areas in one session do.** Across all of a lot's
  spectra, Si/Al varies by 4–21 % (coefficient of variation). The largest difference, 40 %, is between 9fxeqt's two
  Dec 17 areas. The ranking of the lots holds.
- **Rule of mixtures, with every session pooled** (`data/box-2026-12-19/mixing_pooled.csv`, standard errors of the
  means):
  - From Si/Al the implied 4047 fraction is **−0.03 ± 0.07**, 2.9σ below the design's 0.19.
  - From Mg/Al it is −0.08 ± 0.17, which can't tell 0 from 0.19.
  - Section 0's "3.8σ" used only the spread between two areas in one session. With the spread between sessions
    included, the conclusion stands at about 3σ: no sign of the packed powder's Si in u23y78.
- **The three other Oct 28 lots, whose alloy isn't recorded:**
  - lo7ty1 and by02uy read like 6063 (Si/Al 0.004–0.006, Mg/Al 0.024–0.025).
  - **09pol5 has the most Si of any lot** (Si/Al 0.026, roughly 3.5 wt %) and the least Mg. That is still only a
    third of AlSi10Mg's Si. If 09pol5 was a 4047 run, it is the only lot with a clear Si excess.

### The charging particle is a flake, not a sphere

![The charging flake on 4yghtr, Dec 17](figures/charging_flake.jpg)

*4yghtr on Dec 17, 5.00 kV and 3.2 nA. Left: 200x. The box is the right-hand field, placed from the two images' stage
coordinates. Right: 1500x of the bright object.*

- **Ronnie's four "charging" images of 4yghtr show one object:** a thin, crumpled sheet about 130 µm across, lying on
  top of a dog-bone particle.
  - It is bright, with streaked contrast that smears from scan line to scan line (at 1200x).
  - The spheres under and around it image normally. At 200x the field right around it is darker.
- **The 69x "charging line" image is a different object:** a bright, wavy filament that crosses the whole 3 mm field,
  probably a fiber.
- **A thin, folded sheet with torn edges looks like an oxide film skimmed from the melt surface (dross), not a
  metal droplet.**
  - An insulating sheet resting on other particles has no path to ground, which explains why it charges while the
    spheres don't.
  - It could also be a flake of crucible coating or of tape.
  - One 5 kV spot spectrum on it would tell: O, Mg and Al for oxide; B, N or C for coating or tape.
  - If it is oxide, it is an inclusion, which matters more for LPBF feedstock than the charging does.

### Size and shape from the new fields

`scripts/box_psd.py` runs PR 226's pipeline on two sets of fields. The first is the Dec 17 low-magnification EDX field
of each lot: a second, independent field, imaged seven to eight weeks later. The second is u23y78's
Oct 28 fields at full resolution, 0.90 µm/px instead of the 2.51 µm/px of the exports used in section 5
(`data/box-2026-12-19/psd/psd_by_session.csv`).

| Lot | Volume D50, Oct 26/28 (all / unflagged), µm | Volume D50, Dec 17 (all / unflagged), µm |
|---|---|---|
| 4yghtr | 97 / 93 | 112 / 99 |
| 9fxeqt | 161 / 147 | 169 / 158 |
| c3k0n5 | 106 / 99 | 115 / 103 |
| u23y78 | 267 / 180 (exports); **261 / 172 (full resolution)** | 252 / 169 |

- **Volume-weighted sizes repeat to within 2–15 %** between fields, and u23y78's full-resolution fields confirm its
  coarse volume D50.
- **Number-weighted D10 and D50, and the shape medians over all particles, do not repeat.** The Dec 17 fields count
  many more small regions: fines, fragments, and partial outlines of dim spheres. So those statistics depend on the
  field and the pixel size more than on the powder. For c3k0n5, number D50 drops from 78 to 23 µm.
  - Read the shape medians from the unflagged particles only; those agree (circularity 0.97–0.99 in every lot).
  - A sieve or laser-diffraction PSD is still needed for anything number-weighted.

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

*Superseded on Dec 19 by the copy in section 00.* Sterling asked for the files through whatever public Box share had been posted. With the Pi as a SOCKS proxy, the shares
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
    3.32 nA; MgO and Si on Nov 11 and Al on Nov 13, section 000. The powder spectra are from 9:28–10:20 on Dec 17). They show the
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

1. **Done (sections 00 and 000):** the Dec 17 and Oct 26 TIFFs record 5.00 kV, and the refit against Ronnie's measured
   standards reproduces his reports.
2. **Before each session, compare TEAM's kV and working distance with the SEM's data bar** (section 00). A mismatch
   means TEAM isn't reading the microscope. A spot spectrum on the flake in 4yghtr would say whether it is oxide.
3. **EDS of the rod stock logged as 4047:** a polished slice at 15 kV, with the MgO, Al and Si standards measured at the
   same kV and working distance. That shows in one session whether the rods are 4047.
4. **Powder in a polished conductive mount** (or pressed into In foil), at 15 kV with matched standards. Check that the
   Duane-Hunt limit is 15 keV in every spectrum.
5. **ICP-OES** of each rod type and each lot (Si, Mg, Fe, Cu).
6. **For any future mixed charge:** weigh every part, and keep samples of each input.

## Files

- Section 0000 (Dec 20, second update): `scripts/dtsa2_sphere_mc.py` (DTSA-II Monte Carlo, run with `run_dtsa2.sh`;
  about 15 min on four cores), `data/dtsa2/sphere_mc.csv` (emitted and generated Mg, Al, Si and O Kα per case),
  `scripts/sphere_mc_summary.py` (reads it, writes `data/sphere_mc_summary.csv`, `data/sphere_mc_skin_fit.csv`,
  `data/sphere_mc_skin_needed.csv` and `figures/sphere_mc_mg.png`).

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
- `data/box-2026-12-19/` (section 00): `MANIFEST.csv` (Box path, size and sha256 of every file used), `spectra/`
  (renamed copies), `session_check.csv` (TEAM's kV, take-off angle, amp time and the Duane-Hunt limit per spectrum),
  `tiff_metadata.csv` (the SEM's own record for every TIFF read), `edx_sessions.csv` (Si/Al and Mg/Al per 5 kV
  spectrum), `mixing_pooled.csv`, and `psd/` (sizes from the new fields, `psd_by_session.csv`).
- `scripts/box_followup.py`, `scripts/box_psd.py`: section 00. Both need a local copy of the Box folder for the TIFFs.
- Section 000: `data/box-2026-12-20/` (`oct26_session.csv`: the SEM's record of every Oct 26 image and TEAM's record
  and the Duane-Hunt limit of every Oct 26 spectrum; `MANIFEST.csv`; `team/`, TEAM's `.xml` and `.spc` for the three
  spectra), `data/standards-2026-11/` (Ronnie's MgO, Al and
  Si standards at 5–25 kV, `MANIFEST.csv`, `duane_hunt.csv`), `data/dtsa2/measured_standards_*.csv`,
  `figures/oct26_session_kv.png`, `figures/oct26_databars.png`, `scripts/oct26_session.py` (needs `--box-dir` with
  the Oct 26 TIFFs and TEAM files for the table and the data bars) and `scripts/dtsa2_fit_measured_standards.py`.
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
DTSA2_HOME=... JAVA26=... scripts/run_dtsa2.sh scripts/dtsa2_fit_measured_standards.py
python scripts/oct26_session.py [--box-dir <Oct 26 files from Box>]
cd scripts && python edx_analysis.py && python edx_5kv.py && python u23y78_psd.py
```

The last step needs PR 288's head (`9ae2c34`) fetched.
