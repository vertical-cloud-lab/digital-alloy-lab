# Melt pool against measured single tracks

**Contents:** [The prompts](#the-prompts) · [Setup](#setup) · [The measured tracks](#the-measured-tracks) · [How well it matched](#how-well-it-matched) · [Scripts, commands, run time, figures](#scripts-commands-run-time-figures) · [Headline numbers](#headline-numbers) · [Checks that caught wrong numbers or assumptions](#checks-that-caught-wrong-numbers-or-assumptions) · [What another group needs](#what-another-group-needs) · [Literature check (2026-12-02)](#literature-check-2026-12-02)

Two runs modelled the desktop LPBF's melt pool with different models, data and absorptivities. No track has been melted
on this machine: every prediction below is **untested** on it.

| | PR 281 (in-situ monitoring) | PR 294 (fast track) |
|---|---|---|
| Model | Rosenthal, Eagar–Tsai and keyhole scaling laws, plus a 3D quasi-steady finite-volume (FV) conduction solve | Eagar–Tsai only |
| Measured tracks | 6 AlSi10Mg tracks (Patel & Vlasea), second-hand via Edison | 15 AlSi10Mg tracks: Bosio 2019 (11), Kempen 2011 (1), Tang thesis (3) |
| Absorptivity A | 0.35, fixed in 3D to fit widths; Gan's Eq. 6 in the scaling laws | 0.199, fitted on widths |
| Width match | 3D −9 to +10 %; Rosenthal and Eagar–Tsai 14–44 % too narrow at 0.917 m/s | rms log error 0.17 over 15, 0.10 on Bosio's 11 |
| Used for | sizing the coaxial camera, photodiode and pyrometer | P–v maps and the first build's starting set |

## The prompts

**PR 281.** The model came from run [45559848102](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45559848102) on PR 266, which opened PR 281 and gave the melt pool to one of six workers ([7154694167](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7154694167)).
The question behind it, sgbaird, 2026-11-25 05:15 UTC, https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7153592862:
> "`@claude` also, is a camera view of the chamber already built-in/assumed? We plan to record video of what happens inside the chamber as best as possible (and possibly at high-res, high-fps, and high-zoom) and collect extensive metadata, perhaps trying to install an optical pyrometer or some kind of other analysis method that gets us additional information about what's going on inside of the chamber especially as it relates to powder spreading and the melt pool, when cracking might happen during solidification, etc."

The request, 06:20 UTC, https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7154686793:
> "`@claude` open a new PR (nitty gritty in description, brief final comment here) focused on fleshing out https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7153599208 including modeling the mechanics, optics, fabrication, melt and plume dynamics, and using Edison as needed."

The worker committed from 07:21 to 08:09 UTC; the merge is [5e15cee](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c) (08:35).
The later PR 281 prompts (the "Not done" list, [7184966968](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/281#issuecomment-7184966968), and "try again", [7213197056](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/281#issuecomment-7213197056)) changed no file under
`analysis/monitoring/melt/` or `monitoring/melt-pool.md` (`git log`). The worker's own brief was not found in the record.

**PR 294.** sgbaird, 2026-11-27 08:07 UTC, https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7213184941, run [45963327959](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45963327959):
> "`@claude` quite lazy. Plan ahead so you'll use full 6 hrs, install and run what you need, etc. Run in parallel without running out of memory, etc.
>
> Consider most recent discussion and results in the parent PR
>
> You should use the pi with headed chromium and mouse automation for things, too"

The session then wrote the melt-pool task into its "worker D" brief (run log, 08:18:51 UTC; the agent's text, not a person's):
> "2. Process window for AlSi10Mg (note 6061/7075 where they differ) at P = 100-400 W with the spot from (1), v = 0.1-3 m/s: melt-pool width/depth (Eagar-Tsai, or Rosenthal with a Gaussian source; absorptivity range stated), the normalised-enthalpy keyhole threshold (King et al. 2014), lack of fusion (Tang et al. 2017 hatch/depth criterion), balling (length/width). Calibrate against published AlSi10Mg results at similar powers (e.g. Kempen et al. 2011 at 200 W, Aboulkhair et al. 2014, Bosio et al. 2019; find and cite DOIs). Output P-v maps with the regions and a recommended starting set for each rung of the commissioning ladder (bare-plate tracks, single tracks on one 50 µm layer at room temperature and at 200 °C, then 10 x 10 x 5 mm cubes)."

## Setup

**PR 281** ([`monitoring/melt-pool.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/monitoring/melt-pool.md) §1–3):
- Beam: IPG YLR-500 single-mode CW at 1,070 nm, the drawn 96 µm (1/e²) spot (48, 57, 75 µm options from `optics.md` §9.1),
  100–500 W, 0.2–1.1 m/s (the basiCube 20 galvo's cap), 30 µm layers, 0.10 mm hatch, plate at 25 or 200 °C.
- Properties ([`props.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/analysis/monitoring/melt/props.py)) for AlSi10Mg, 6061, 7075 and pure Al. AlSi10Mg solid k 150 W/m K sits inside the 124–183
  measured by [Van Cauwenbergh 2021](https://doi.org/10.1038/s41598-021-85047-2); liquid k by Wiedemann–Franz, checked against [Leitner 2017](https://doi.org/10.1007/s11661-017-4053-6); vapour
  pressures from [Alcock 1984](https://doi.org/10.1179/cmq.1984.23.3.309) with Raoult's law; powder 50 % packed at k 0.2 W/m K ([Rombouts 2005](https://doi.org/10.1063/1.1948509)).
- Scaling laws ([`moving_source.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/analysis/monitoring/melt/moving_source.py), [`analytic.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/analysis/monitoring/melt/analytic.py)): Rosenthal; Eagar–Tsai integrated numerically (it tends to
  Rosenthal at a 2 µm spot, 0.4 K apart, and matches the stationary Gaussian closed form to 0.01 %); [Gan 2021](https://doi.org/10.1038/s41467-021-22704-0)
  Ke = A P / [(T_l − T₀) π ρ c_p √(α v r₀³)], keyhole above 6; [King 2014](https://doi.org/10.1016/j.jmatprotec.2014.06.005) ΔH/h_s = A P / (ρ c T_m √(π α v σ³)), σ = w₀/2;
  [Tang 2017](https://doi.org/10.1016/j.addma.2016.12.001) lack of fusion (h/W)² + (t/D)² > 1; balling L/W > π. A from Gan's Eq. 6, 0.7 [1 − exp(−0.6 Ke_m L_d*)], floor 0.15.
- 3D ([`fv3d.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/analysis/monitoring/melt/fv3d.py), [`run_cases.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/analysis/monitoring/melt/run_cases.py)): ∇·(k∇T) + ρ v ∂H/∂x = 0 in the beam's frame, enthalpy as the unknown, Newton with
  pyamg (Ruge–Stüben AMG + GMRES); half domain, 6 × 5 × 4 µm cells over the pool; Gaussian top flux minus evaporation
  (Hertz–Knudsen–Langmuir) and radiation (ε 0.2); a 30 µm powder layer at k 0.2 until melted; Marangoni flow stood in for
  by the liquid's k × 2.5; A = 0.35. No free surface, no vapour depression, no flow.

**PR 294** ([`fast-track/process/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d39707b8a14c54dfca2646d21931631c85/desktop-lpbf/fast-track/process/README.md) §2.1, [`meltpool.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a2e3b226088c0d0b0c9650fee5cc1c34bc87321a/desktop-lpbf/fast-track/process/meltpool.py)):
- Eagar–Tsai with σ = w₀/2, constant properties, no latent heat; checked against `scipy.integrate.quad` to 3e-5 and against
  Rosenthal's Q/(2πkR) on the trailing centreline.
- AlSi10Mg from [Tang's thesis](https://doi.org/10.1184/R1/6720185.v1) Table 12: k 110 W/m K, c 915 J/kg K, ρ 2,670 kg/m³, T_m 849 K. Spot 76 µm
  (5 mm beam, M² 1.1, f = 254.4 mm).
- `calibrate()` fits one A with `scipy.optimize.minimize_scalar` on the summed squared log width error.
- Keyhole: King's ΔH/h_s > 30, with Patel et al. 2022's Ke bands for AlSi10Mg (conduction < 12, keyhole > 20) as a cross-check.
  Track continuity: model depth ≥ 45 µm on a 50 µm layer, the depth that split Bosio's stable from unstable tracks.

## The measured tracks

- PR 281: Patel & Vlasea, "Melting modes in laser powder bed fusion", https://doi.org/10.2139/ssrn.3490412 (AlSi10Mg,
  108 µm spot, 30 µm layer, 200–350 W at 0.688 and 0.917 m/s). The numbers came from Edison's r8-melt-plume answer, and
  the note says: "I could not check the source, and I paired the 0.688 m/s range ends with 200 and 350 W". Porter et al.
  2022 (SFF Symposium proceedings, no DOI; 352 tracks) was read for photodiode signals and balling, not fitted.
- PR 294: [Bosio et al. 2019](https://doi.org/10.1016/j.matdes.2019.107949) Table A1 (11 tracks, 100 µm spot, 100 °C plate, one 50 µm layer on a 40 mm
  disc); Kempen et al. 2011 (SFF Symposium proceedings, no DOI; 137 µm wide at 200 W, 1.4 m/s); Tang's thesis Table 13
  (3 tracks; the run assumed their spot and plate temperature). [Patel et al. 2022](https://doi.org/10.1016/j.addma.2022.103112) inferred A 0.24 ± 0.05 in conduction.

## How well it matched

PR 281, the Validation table of [`tables.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/analysis/out/monitoring/melt/tables.md) (error column computed for this skill):

| P (W), v (m/s) | Measured W / D (µm) | 3D, A 0.35: W (µm), error | Rosenthal; Eagar–Tsai W (µm) | Gan's keyhole depth (µm) |
|---|---|---|---|---|
| 200, 0.917 | 185 / 67 | 199, +8 % | 103; 120 | 47 |
| 250, 0.917 | 196 / 66 | 196, 0 % | 134; 148 | 85 |
| 300, 0.917 | 202 / 70 | 214, +6 % | 164; 174 | 128 |
| 350, 0.917 | 239 / 78 | 239, 0 % | 192; 201 | 175 |
| 200, 0.688 | 205 / 73 | 186, −9 % | 131; 145 | 81 |
| 350, 0.688 | 235 / 80 | 258, +10 % | 240; 246 | 253 |

- Measured depths (66–80 µm) fall between the model's depth below the powder top (75–114) and into the substrate (45–84);
  the paper's reference surface is unknown. At 300 W, A 0.30 gives 201 µm wide and A 0.40 gives 237 µm. Three grids move
  L, W and D by ≤ 3 %; the heat balance closes to < 10⁻³ W in every run (§3.1, §3.3).
- Gan's Ke calls keyhole from ~250 W at 1.1 m/s, but the tracks stay conduction-shaped (D/W 0.32–0.36) up to Ke 13, and
  Gan's keyhole depth is 1.8–3.2× the measured depth from 300 W. The run went with the measured tracks.

PR 294, [`out/process_window.json`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a2e3b226088c0d0b0c9650fee5cc1c34bc87321a/desktop-lpbf/fast-track/process/out/process_window.json): A = 0.199 over all 15 (rms log error 0.17), 0.175 on Bosio's 11
(0.10). Per track, as read from the JSON for this skill: −31 % (Tang, 360 W, 192 vs 278 µm) to +29 % (Bosio, 160 W at 1.5 m/s); too wide on
Bosio's fast tracks, too narrow on Tang's. Depth was not fitted. The README: "A = 0.20 is the effective value for this model's pool sizes. Use 0.3–0.6 for heat balances." So
0.35 and 0.20 are fitting constants of two different models, not measured absorptivities.

## Scripts, commands, run time, figures

- **PR 281**, all at [5e15cee](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/analysis/monitoring/melt): [`transient.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/analysis/monitoring/melt/transient.py), [`evap.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/analysis/monitoring/melt/evap.py), [`plots.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/analysis/monitoring/melt/plots.py), [`report.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/analysis/monitoring/melt/report.py) and the
  four above. Imports: numpy, scipy, matplotlib, pyamg. CPU only. The note's recipe: "one core, ~2 h in all: `analytic.py`;
  `run_cases.py ref+val+sens+map+ovh`; `run_cases.py collect`; `evap.py`; `transient.py`; `plots.py`; `report.py`, each
  under `OMP_NUM_THREADS=1`". The committed `fv_cases.jsonl` logs 34 solves of 0.22–0.95 million cells, 15–65 Newton
  iterations and 23–534 s each, 4,307 s in all, every one converged. The 3D fields stayed in `/tmp` and were not committed.
- **PR 294**: [`meltpool.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a2e3b226088c0d0b0c9650fee5cc1c34bc87321a/desktop-lpbf/fast-track/process/meltpool.py), run as `python desktop-lpbf/fast-track/process/meltpool.py` ("42 s, 150 MB" in the README;
  imports numpy, scipy, matplotlib). Commit [f350a39](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/f350a39e54e9b4e40766b70dc9c8f6cd98c738a6) corrected another of its run times (optics.py, 18 → 106 s).
  The 42 s is not confirmed by a log: the downloaded log of run 45963327959 stops at 08:23:52 UTC, before the worker ran it.
- **Figures** (matplotlib, Agg backend). `analytic.py`'s `plot_maps()` draws [`process_map.png`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/analysis/out/monitoring/melt/process_map.png): P–v regimes by Gan's
  Ke, lack of fusion by Tang, balling, with Patel & Vlasea's tracks as circles, Ke 13 dotted and King's 30 dashed.
  `meltpool.py`'s `figure()` draws [`pv-map.png`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a2e3b226088c0d0b0c9650fee5cc1c34bc87321a/desktop-lpbf/fast-track/process/img/pv-map.png): four panels with lack-of-fusion or too-shallow and keyhole (King > 30)
  regions, D and W contours, the cube set and the 5 × 5 track matrix. `plots.py` draws the 3D surface fields and sections.

## Headline numbers

- PR 281 (`melt-pool.md` §0): at 96 µm and ≤ 1.1 m/s, transition (a shallow vapour depression in a conduction-shaped
  pool) up to ~350 W; pools 200–440 × 160–320 µm; mushy zone 22–72 µs (AlSi10Mg, 6061) and 67–156 µs (7075). The 48 µm
  spot gives Ke 47 at 320 W, which confirmed the 96 µm collimator.
- PR 294 (README short answer): cubes at 255 W, 1.25 m/s, 0.10 mm hatch and 30 µm layers on a 200 °C plate give a pool
  176 µm wide and 83 µm deep, King 22, Tang 0.45, 68 J/mm³. Keyhole onset for the 76 µm spot: P ≈ 310 W·√(v / 1 m/s).

## Checks that caught wrong numbers or assumptions

1. **Match claimed before the runs finished.** The first draft ([cb12ac1](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/cb12ac1dc41f8da4915f7f6edc9c93592083c6b6)) said the 3D widths matched "0 to +8 %" with
   the two 0.688 m/s rows still "(running)". With them in, [5f117cd](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/5f117cdb7e66834c67cdadc03fbeb44a4c186095) says −9 to +10 %.
2. **Edison's summary against the paper.** The draft gave Edison's Van Cauwenbergh cooling rates (8.3 ± 2.0 × 10⁵ K/s
   centre, 1.6–4.4 × 10⁵ edge); after reading the paper, 5f117cd gives 9.5 and 1.6 × 10⁵ from cell spacing, 8.3 and 4.4 × 10⁵
   from their model. §7 also takes Ke from Gan's paper, not Edison's paraphrase Ke ≈ (ΔH/h_m)/√π; does not use its ~3,360 K
   peak (a generic plume model, not Al); and reads its 0.18–1.0 ms "solidification time" as the pool's passage (mushy 22–290 µs).
3. **Huang's threshold mis-stated.** The draft called Huang's ~20 ± 3 (an Al-Zn-Mg-Cu alloy) the keyhole transition; [c7f210c](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/c7f210ca14864932c20f18b6957faae8b8c4d644)
   corrects it to the onset of keyhole porosity (stable-to-unstable keyholes), at a normalised enthalpy product of ~20 ± 3.
4. **Gan's Ke > 6 does not fit Al powder tracks** (PR 281 §2.1). PR 294's first cut ([ad63009](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/ad630097ef2d1aa5cac98becce502670c0f4cc34)) still classed keyhole
   by Ke > 6; [96d15e0](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/96d15e02dceef5f4cf0bcf146c6415cc1d44ef11) switched to King > 30 and Patel's bands, which put Bosio's and Kempen's tracks at King 8–23 and
   Kempen's "deep penetration" track at ~29.
5. **King's formula.** The first cut computed A P / (π h_s √(α v w₀³)) with w₀ the 1/e² radius; 96d15e0 uses Eq. 2.6,
   A P / (h_s √(π α v σ³)) with σ = w₀/2, √(8π) ≈ 5.0× larger (computed for this skill). The README notes that the paper doesn't say
   which beam size goes in and that σ = D4σ/4 fits its own Table 3. The first cut also used c 1,000, k 130, 557/596 °C and A = 0.4
   hard-coded in its track table; 96d15e0 moved to Tang's set and the fitted A.
6. **Balling.** L/W > π never triggers in either model. PR 281 read Porter 2022 (tracks break up as speed rises at the
   same line energy) and called its boundary optimistic ([decada0](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/decada06a5441241aa14f906dc65912c07af4c7f)); PR 294 drew continuity from Bosio's stable and
   unstable tracks instead (D ≥ 45 µm, ±3 µm).

## What another group needs

- Measured single tracks (width and depth) for your alloy near your spot size. Fit A per model; don't reuse 0.35 or 0.20.
  PR 294 calibrated on 100–150 µm spots and applies them to 76 µm, an extrapolation (README §7).
- Python 3 with numpy, scipy and matplotlib (pyamg for the 3D solve). One core: ~1.2 h of solver time for PR 281's 34
  cases, ~42 s for `meltpool.py`. Neither was re-run for this skill.
- Read the papers behind every number (checks 2–3). Fit width, then check depth and regime on their own: the widths
  matched while Gan's keyhole depth was 1.8–3.2× too deep.
- On the machine: PR 294's rung 2 (a 5 × 5 track matrix, 155–355 W × 0.62–2.5 m/s, on one 50 µm layer) and rung 3
  (the same at 200 °C) re-fit A before any cube. **untested**: nothing has been run on hardware.

## Literature check (2026-12-02)

From Edison's `lpbf_design_checks` answer ([`edison-trajectories/skills-pr312-check/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/issue-310-20261202-0409/edison-trajectories/skills-pr312-check)) and a manual search on 2026-12-02. Every DOI below was checked against Crossref.

- **Both absorptivities are plausible fits.** Patel et al. 2022
  ([10.1016/j.addma.2022.103112](https://doi.org/10.1016/j.addma.2022.103112)) measured, for AlSi10Mg at 1,070 nm,
  A = 0.24 ± 0.05 (range 0.17–0.36) in conduction mode and 0.65 ± 0.16 in transition and keyhole mode. So 0.20 and 0.35
  both fit conduction mode, but one A across 100–500 W doesn't.
  - For comparison, a flat aluminium surface absorbs about 0.05, and at low power a powder layer absorbs roughly twice
    what bare plate does (Trapp et al. 2017, [10.1016/j.apmt.2017.08.006](https://doi.org/10.1016/j.apmt.2017.08.006)).
  - Edison read an older Patel and Vlasea preprint ([10.2139/ssrn.3490412](https://doi.org/10.2139/ssrn.3490412)). It
    put conduction mode at about 0.15 and called 0.35 high. The 2022 measurements supersede that.
  - Quote both values as fits, not as material properties (Whalen et al. 2021,
    [10.1007/s40192-021-00238-z](https://doi.org/10.1007/s40192-021-00238-z), on the uncertainty of A in
    Eagar–Tsai).
- **With A fitted, Eagar–Tsai predicts width well** in the literature, and in PR 294's own fit (rms log error 0.17).
  PR 281's 14–44 % shortfall came with A taken from Gan's Eq. 6, while the 3D model's A was fitted to the same six
  widths. It says more about the A than about the models.
- **Liquid k × 2.5 for Marangoni flow** is widely used, but it's ad hoc. Factors in use run from 1.76× (Ti-6Al-4V)
  and 2.73× (SLM Al7075 at 150 W) to 7–33×, some of them anisotropic (Nikam et al. 2022,
  [10.1016/j.addma.2022.102870](https://doi.org/10.1016/j.addma.2022.102870), and the sources it cites). Calibrate it
  against AlSi10Mg cross-sections rather than treating 2.5 as a constant.
- **Say which keyhole scale sets a limit.** The scales below differ several-fold.
  - King et al. 2014's ΔH/h_s = 30 ± 4 was measured on 316L
    ([10.1016/j.jmatprotec.2014.06.005](https://doi.org/10.1016/j.jmatprotec.2014.06.005)). It comes with its own
    conventions (h_s = ρcT_m, and the paper's beam σ and absorptivity), so compute it the same way before comparing.
    Forien et al. 2020 ([10.1016/j.addma.2020.101336](https://doi.org/10.1016/j.addma.2020.101336)) show how the value
    moves with the definitions.
  - Gan et al. 2021 ([10.1038/s41467-021-22704-0](https://doi.org/10.1038/s41467-021-22704-0)) put conduction below
    Ke 1.4, transition at 1.4–6 and keyhole above 6, for Ti-6Al-4V, Al6061 and 316L.
  - For AlSi10Mg, Patel et al. 2022 found conduction up to Ke 12, transition at 12–20 and keyhole above 20, and
    report that Gan's thresholds don't hold for aluminium alloys. Edison retrieved a different Gan paper, so this
    point comes from the manual search.
