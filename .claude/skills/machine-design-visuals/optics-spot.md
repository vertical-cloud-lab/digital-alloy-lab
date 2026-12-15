# Optics: spot size, focus and field from the fibre to the plate

**Contents:** [The prompts](#the-prompts) · [Inputs, with sources (the SRC block of beam_path.py)](#inputs-with-sources-the-src-block-of-beam_pathpy) · [Scripts (permalinks)](#scripts-permalinks) · [How it ran](#how-it-ran) · [The figure](#the-figure) · [Headline numbers](#headline-numbers) · [Checks that caught wrong numbers or assumptions](#checks-that-caught-wrong-numbers-or-assumptions) · [What another group needs](#what-another-group-needs)

How the desktop LPBF's beam-path checks were made, from the record of PR #266 and PR #281. The checks follow a Gaussian (M²) beam from the 500 W single-mode fibre laser through the collimator, galvo,
f = 160 mm f-theta, chamber window and cover slide to the plate. They add a thermal lens for the glass and, in PR 281,
a ray trace of stand-in f-theta designs. Nothing was built, measured or reviewed by a laser safety officer.

## The prompts

1. **First pass.** sgbaird, 2026-11-22 05:13 UTC, run 44988489128,
   https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7074629386:
   > "`@claude` I switched Edison accounts and the key. [...] Run and simulate whatever you left undone [...]
   > Have you considered what will be needed in terms of electrical? Do we need custom PCBs or no? Have you been
   > thorough in terms of both mechanical and electrical components? And optical of course "
2. **Draw the fixes.** 2026-11-23 22:13 UTC, run 45277676390,
   https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7115494383:
   > "`@claude` do these
   > > * **Model:** [...] the liners, and the optics and electrical patches above aren't drawn. [...]"
3. **Pick the collimator.** 2026-11-25 00:31 UTC, run 45518785837,
   https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7148602067. It quotes the bot's
   question, then answers it:
   > "> * **Collimator.** A custom f ≈ 23 mm unit for 75 µm, or IPG's 2.5 mm (96 µm), or Wavelength's f = 30 mm (57 µm)?
   >
   > I don't know how much these cost or why I would choose one or another."
4. **PR 281's f-theta trace.** 2026-11-25 06:20 UTC, run 45559848102,
   https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7154686793:
   > "`@claude` open a new PR (nitty gritty in description, brief final comment here) focused on fleshing out [...]
   > including modeling the mechanics, optics, fabrication, melt and plume dynamics, and using Edison as needed."

Runs were matched to prompts by commit time; the commits fall inside each run's window (11-22 05:52–06:12,
11-23 22:54–23:51, 11-25 01:38–02:47 and 07:08–08:38 UTC).

## Inputs, with sources (the `SRC` block of `beam_path.py`)

| Input | Value | Source |
|---|---|---|
| Laser | 1070 nm; M² 1.05 typical, 1.1 max; bare-QBH divergence 130/140/150 mrad full angle at 86 % | IPG spec sheet for the YLR-500-U3-SM-AC, as transcribed in the repo's quote notes |
| Fibre MFD | not published; the divergence implies 4M²λ/(πθ) = 10.2 µm (9.5–11.0) | derived |
| Collimators | IPG 5 or 7.5 mm (spec sheet); IPG affixed 2.5 mm (YLR series datasheet rev 2/26); Wavelength COL-1070-D25-F30, f 30 mm; custom f ≈ 23 mm | vendor documents |
| f-theta | Thorlabs FTH160-1064: EFL 160, beam ≤ 12 mm, WD 182.5, FFL 191.7, A1 = 7.5 mm to the galvo. No prescription: its Zemax file is a black box | Thorlabs page and drawing |
| Galvo | SCANLAB basiCube 20, 20 mm aperture; mirror positions not published | SCANLAB page |
| Window | Edmund 38-990 fused silica, 9.53 ± 0.20 mm, clear aperture Ø45.72 (8 mm drawn until 2026-11-25) | Edmund page |
| Cover slide | Edmund 36-299, Ø50 × 2.00 +0.15/−0 mm, clear aperture Ø42.5 (3 mm drawn until 2026-11-25) | Edmund page |
| Index | n = 1.44956 at 1070 nm (Sellmeier) | Malitson 1965, doi:10.1364/JOSA.55.001205 |
| Heights | lens, galvo, glass, field stop | read at run time from the CAD model's `P` block (`cad/lpbf_low.py`) |

**Formulas.**
- **Beam and spot:** D = f_c·θ, then d = 4M²λf/(πD) and z_R = πw₀²/(M²λ). The spot grows 10 % at 0.46 z_R.
- **Glass in the converging beam:** the focus moves away by t(1 − 1/n).
- **Field:** k = chief-ray angle at the plate / scan angle. It is bounded with a thin lens.
- **Apertures:** a Gaussian clipped by an erfc edge at each lid opening; it passes at < 0.1 % clipped.
- **Thermal lens:** D₀ = χP_abs/(πkw²), plus an r-z finite-volume solve. Δz = h²D/(1 + hD).
- **Collimator choice:** Ke ∝ P/√(V r³) (Gan 2021, doi:10.1038/s41467-021-22704-0). The baseline is a ~100 µm spot
  on AlSi10Mg at 370 W and 1.3 m/s (Liu & Gibbons, SFF 2023, EOSINT M 280).

**Assumptions** (`optics.md` §7): a paraxial lens; AR coatings absorb 30 ppm per face and fused silica 20 ppm/cm;
the scan speed is the galvo's 1.1 m/s marking speed.

## Scripts (permalinks)

- **Beam path:** `beam_path.py`, [first pass](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d8222ee6ec57c26abbe43e29f81f7c102b28d0d1/desktop-lpbf/analysis/optics/beam_path.py)
  and [final](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/43c20a44971d868051dc584b0df484d9d1e380ee/desktop-lpbf/analysis/optics/beam_path.py)
  (sections A–I: inputs, spot, focus, apertures, field, irradiance, back-reflection, safety, collimator choice) →
  [`beam_path.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/43c20a44971d868051dc584b0df484d9d1e380ee/desktop-lpbf/analysis/out/optics/beam_path.md).
- **Thermal lens:** [`thermal_lens.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/05a9d7d84402d6eb96baa55ebe768a66a0a7b5af/desktop-lpbf/analysis/optics/thermal_lens.py),
  cross-checked by [`thermal_lens_ccx.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/05a9d7d84402d6eb96baa55ebe768a66a0a7b5af/desktop-lpbf/analysis/optics/thermal_lens_ccx.py)
  (CalculiX, a 2° sector, 840 C3D6/C3D8 elements).
- **Layer light:** [`layer_light.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/9be40f1ad1a77ea8098238065982e45fffddaa2d/desktop-lpbf/analysis/optics/layer_light.py)
  places the layer camera's LED. Write-up: [`optics.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/optics.md).
- **PR 281:** [`ftheta.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/bd6ecc84036dd9815fedface22512f63ffd99e16/desktop-lpbf/analysis/monitoring/optics/ftheta.py)
  designs three 3-element f = 160 mm lenses to Thorlabs' published specs (all fused silica, all N-SF11, N-SF11 +
  N-BK7) and traces them from 600 to 1700 nm with [`raytrace.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/bd6ecc84036dd9815fedface22512f63ffd99e16/desktop-lpbf/analysis/monitoring/optics/raytrace.py)
  (Spencer–Murty, Sellmeier glasses). [`radiometry.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/41acb3d353750edd9deb31ace080277f48da9ce3/desktop-lpbf/analysis/monitoring/optics/radiometry.py)
  carries the melt pool's light back through the same optics. Write-up:
  [`monitoring/optics.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6d1a786d67a67e13ed6dac2c889cd1ee71517482/desktop-lpbf/monitoring/optics.md).

## How it ran

- **Command:** `python desktop-lpbf/analysis/optics/<script>.py` under `/tmp/capmem 1.5` (`optics.md`, top);
  `ftheta.py` under `/tmp/capmem 2`. `capmem` is a session-written wrapper (`systemd-run --scope` with `MemoryMax`);
  its text is in [tools-and-versions.md](tools-and-versions.md#memory-caps-what-kept-the-runner-alive).
- **Dependencies:** numpy, scipy and matplotlib (Agg). `beam_path.py` imports `cad/lpbf_low.py`, which imports
  CadQuery. The CalculiX check needs `ccx` on PATH.
- **Machine:** CPU only, on a GitHub-hosted Ubuntu 26.04 runner, with `--model opus --effort max` (run 44988489128's log).
- **Run time:** "under a minute" per optics script (`optics.md`), "~1-2 min" for `ftheta.py`: the runs' own words.
  The four runs' logs hold no tool calls (0 `"command":` lines), so no log confirms them. The logs' result lines give
  the session lengths: 115 min (122 turns), 134, 248 and 170 min.

## The figure

The last block of `beam_path.py` draws it with matplotlib (7.5 × 4.4 in, 150 dpi). It shows the 1/e² spot diameter
against height above the focus (±6 mm) for the first four collimator options, with a dashed line where the powder
plane sat before the lens was raised (3.6 mm) and a grey band for the plate's 0.11 mm growth at 200 °C.
[beam_path.png](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/05a9d7d84402d6eb96baa55ebe768a66a0a7b5af/desktop-lpbf/analysis/out/optics/beam_path.png)
is byte-identical at the PR head. At that commit the 48 µm option isn't plotted, and the labels overlap at the left
edge. PR 281's colour plot is
[ftheta.png](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/bd6ecc84036dd9815fedface22512f63ffd99e16/desktop-lpbf/analysis/out/monitoring/optics/ftheta.png).

## Headline numbers

- **Spot** (f = 160, M² 1.1, 140 mrad; `beam_path.md` §B): a 5 mm beam gives 48 µm (z_R ±1.53 mm), 2.5 mm gives
  96 µm (±6.14), 3.2 mm (f_c 22.9) gives 75 µm (±3.75), and f_c 30 mm gives 4.2 mm and 57 µm. The search found no
  catalogued QBH collimator of f ≈ 20–25 mm rated for 500 W (`optics.md` §8.2).
- **Focus:** the glass moves the focus 3.41 mm (8 + 3 mm) or 3.58 mm (9.53 + 2 mm). Raised 3.58 mm on 2.83 mm of
  shims, the lens puts the focus at z = +0.004 mm (§C).
- **Field:** k is 0.33–0.63 as drawn. PR 281's three lenses give 0.48–0.50. L75 (r 38.1) is out of reach: 22.4, 27.0
  and 33.8 mm at k = 0.33, 0.48 and 0.63, limited by the Ø36 field stop. M50 with a Ø41 insert reaches 25.9–39.1 mm.
- **Thermal lens:** a 0.05 % film on the slide moves the focus 0.73–0.74 z_R, and 0.5 % fogging 5.6–6.9 z_R. CalculiX
  agrees with the finite-volume solve within 1–2 % (22.9 against 23.1 mm). Sapphire cuts the effect about tenfold.
- **Choice** (`optics.md` §9.1): IPG's 2.5 mm unit, 96 µm, the EOS M 290's spot. It needs ~320 W at 1.1 m/s for EOS's
  keyhole number, against ~113 W for the 48 µm spot. A 1 mm focus error costs it +1 %, against +19 % for the 48 µm spot.
- **Safety optics** (§H): NOHD from the bare fibre is 25.5 m; eyewear for the direct beam needs OD ≥ 5.4.
- **Chromatic focus (PR 281):** 850 nm focuses 1.7–2.8 mm above the 1070 nm focus, so every coaxial channel needs its
  own refocus.
- **Recomputed for this skill, scripts not re-run:** on 2026-12-02, plain Python with the formulas above gives 48.0, 95.9 and
  74.9 µm, 3.411 and 3.576 mm, n 1.44956, 25.5 m and OD 5.41. These match.

## Checks that caught wrong numbers or assumptions

1. **Spot.** `low-profile.md` assumed ~75 µm from the drawn 5 mm collimator, which gives 48 µm. Its "30 mm collimator
   gives a 3.2 mm beam" gives 4.2 mm and 57 µm. `beam_path.py` §B caught both
   ([d8222ee](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/d8222ee6ec57c26abbe43e29f81f7c102b28d0d1)).
   The 2.5 mm unit was drawn in [2f7d98a](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/2f7d98ab0c9fa20ae100b0eacd4acbbe2de5d03c)
   and argued for in [9be40f1](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/9be40f1ad1a77ea8098238065982e45fffddaa2d)
   once prompt 3 asked why.
2. **Focus 3.4 mm under the powder.** The model put the lens's flange focal length above the powder and ignored the
   glass (d8222ee). 2f7d98a raised the lens on ±3 mm of shims and added an `assert` that the model's raise matches
   the computed shift.
3. **Glass not as bought.** The drawn 8 + 3 mm became the BOM's 9.53 + 2 mm, a 3.58 mm shift
   ([05a9d7d](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/05a9d7d84402d6eb96baa55ebe768a66a0a7b5af)).
   The slide's Ø51.2 pocket had been cut through, leaving it nothing to sit on, so it gained a 1.7 mm seat.
4. **Galvo riser.** It had no hole: the drawn beam ran through solid aluminium. It got a Ø40 bore (2f7d98a). The
   0.17 mm raise then made the lens's Ø53 nose a 161 mm³ interference with that bore. The upper half of the shim range
   had never existed. The bore is now Ø56 (05a9d7d; `optics.md` §8.1, §9.3).
5. **Galvo spacing.** With the galvo bolted on the nose plane, Thorlabs' A1 = 7.5 mm can't be met: the nose won't enter
   the galvo's output. The second mirror is ≥ 30 mm away; 35 mm is drawn, down from 40
   ([ca392b5](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/ca392b5ff4c59e27d00b7294dd4d5207cfe9e542)).
   The thread was re-read as ~12.5 mm, not 12.8
   ([b227e49](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/b227e498f90aeab803b7bf03c73d6e967c351a6a)).
6. **Field stop.** The Ø36 stop clipped the M50 edge below k ≈ 0.45, so M50 gets a Ø41 insert
   ([43c20a4](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/43c20a44971d868051dc584b0df484d9d1e380ee)).
7. **Older thermal-lens number.** `mech.md` E gave a 43.8 mm shift, with the slide at 145 mm, not 126, and Δz = f²D.
   With the slide where the model has it, the shift is 23 mm (`thermal_lens.py` docstring, `optics.md` §2.2).
8. **Edison.** `optics.md` §6 quotes its r5 review: "Use f = 254 mm with the 7.5 mm beam for edge-spot quality." That
   pairing gives 51 µm, not 75
   ([45c120b](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/45c120b828786755403b44ca94f1c53625739321)).
9. **Singlet model.** The earlier singlet model of the f-theta under-estimated the chromatic focal shift 1.6–3×
   ([bd6ecc8](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/bd6ecc84036dd9815fedface22512f63ffd99e16)).
10. **Layer camera.** It saw only 40–56 % of the plate through the vertical lid hole. It got a Ø30 bore on its line of
    sight (2f7d98a). `layer_light.py` then moved the LED behind a low back-wall window: there, a 100 µm step casts a
    16–27 px shadow, against 2–3 px when lit from the lid (9be40f1).

## What another group needs

- **Inputs:** your laser's M² and divergence (or MFD), the collimator's f or D, the f-theta's EFL and FFL, and the
  window and slide thickness and glass.
- **Model link:** read heights from your CAD parameters, and keep the `assert` that ties the lens height to the focus
  shift. That link caught items 2–4.
- **Measure k before machining the lid:** burn marks at two plate heights give k = Δr/(Δz·θ) (`monitoring/optics.md`).
  Otherwise ask the lens maker to trace it.
- **Untested:** no beam profile, burn test or Z-scan; IPG's MFD, back-reflection limit and the CW ratings are
  unconfirmed; the thermal lens rests on assumed absorption; nobody has reviewed the safety numbers.
