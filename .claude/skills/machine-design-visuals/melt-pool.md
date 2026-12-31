# Checking a melt-pool model against published single tracks

**Contents:** [What to do](#what-to-do-and-why) · [Models](#models-cheapest-first) · [Thresholds](#thresholds-and-their-conventions) · [Procedure](#procedure) · [Cost](#cost) · [Worked example](#in-the-worked-example)

An optional recipe for any process with a moving heat source (laser powder bed fusion, laser welding, cladding,
directed energy deposition): before trusting a power and speed from a model, check the model against single tracks
that someone melted and sectioned in your alloy. Every melt-pool model has a poorly known input, the absorptivity A,
that can make almost any model match widths, so the check is only as good as the split between the data you fit and
the data you test.

## What to do and why

1. **Collect measured tracks near your conditions**: alloy, spot size and how it is defined, layer, plate temperature,
   power, speed, width, depth, and where the depth is measured from (powder top or substrate). Read the paper behind
   every number; a summary from a search tool can pair the wrong values or drop the conditions.
2. **Don't fit and validate on the same data.** Fit A on one set and test on held-out tracks, or fit widths and then
   test depth and regime, which the fit didn't see. A match on fitted data only shows that the fit worked.
3. **Fit A per model and per regime.** A fitted A is a constant of that model, not a material property (Whalen et al.
   2021, doi:10.1007/s40192-021-00238-z). For AlSi10Mg at 1070 nm, measured A is 0.24 ± 0.05 (0.17-0.36) in
   conduction mode and 0.65 ± 0.16 in transition and keyhole mode (Patel et al. 2022, doi:10.1016/j.addma.2022.103112),
   so one A can't span powers that cross regimes. A flat aluminum surface absorbs about 0.05, and at low power a powder
   layer about twice what bare plate does (Trapp et al. 2017, doi:10.1016/j.apmt.2017.08.006). An A fitted to pool
   widths can sit well below the A a heat balance needs.
4. **Check that a published threshold applies to your material, and compute it the paper's way** (below).
5. **Report a match only after every case has finished.** A table with cases still running can look better than the
   finished one.

## Models, cheapest first

- **Rosenthal** (moving point source): T − T₀ = Q/(2πkR) along the trailing centerline. It ignores the spot size, but
  it is a check on the others.
- **Eagar-Tsai** (moving Gaussian, σ = w₀/2, constant properties, no latent heat), integrated numerically. Check the
  integration against `scipy.integrate.quad`, against Rosenthal at a tiny (2 µm) spot, and against the stationary
  Gaussian closed form. With A fitted, it predicts width well in the literature.
- **3D conduction** in the beam's frame: ∇·(k∇T) + ρv ∂H/∂x = 0 with enthalpy as the unknown, so latent heat is
  carried, solved by Newton iteration with pyamg (Ruge-Stüben AMG + GMRES) on a half domain with cells of a few
  micrometers over the pool (6 × 5 × 4 µm). Top boundary: the Gaussian flux minus evaporation (Hertz-Knudsen-Langmuir)
  and radiation; a powder layer at low conductivity (0.2 W/m·K at 50 % packing) until it melts. Marangoni flow is
  stood in for by raising the liquid's k (× 2.5 here), which is ad hoc: published factors run from about 1.8 to 33,
  some anisotropic (Nikam et al. 2022, doi:10.1016/j.addma.2022.102870), so calibrate it on cross-sections. No free
  surface, vapor depression or flow. Check it on three grids and with a heat balance that closes.
- **Properties**, each with a source: solid k inside the measured range, liquid k from Wiedemann-Franz, vapor
  pressures with Raoult's law for the alloy.

## Thresholds and their conventions

With absorptivity A, power P, speed v, density ρ, specific heat c, diffusivity α, melting and liquidus temperatures
T_m and T_l, plate temperature T₀, and beam size σ or r₀:

- **King et al. 2014** normalized enthalpy ΔH/h_s = AP/(ρcT_m√(παvσ³)), keyhole above 30 ± 4, measured on 316L
  (doi:10.1016/j.jmatprotec.2014.06.005). Use its conventions: h_s = ρcT_m and σ = w₀/2 (the paper doesn't say which
  beam size goes in; σ = D4σ/4 fits its own Table 3). The form AP/(πh_s√(αvw₀³)) with the 1/e² radius comes out
  √(8π) ≈ 5 times smaller. Forien et al. 2020 (doi:10.1016/j.addma.2020.101336) show how it moves with definitions.
- **Gan et al. 2021** keyhole number Ke = AP/[(T_l − T₀)πρc√(αvr₀³)]: conduction below 1.4, transition 1.4-6, keyhole
  above 6, for Ti-6Al-4V, Al6061 and 316L (doi:10.1038/s41467-021-22704-0). It doesn't hold for aluminum powder
  alloys: for AlSi10Mg, Patel et al. 2022 found conduction up to Ke 12, transition 12-20 and keyhole above 20.
- **Lack of fusion** (Tang et al. 2017, doi:10.1016/j.addma.2016.12.001): (h/W)² + (t/D)² > 1 for hatch h and layer
  t. It needs the depth, which a width fit doesn't test.
- **Balling**, L/W > π, never triggered in either model. Continuity measured on real tracks worked better: in one data
  set (Bosio et al. 2019, doi:10.1016/j.matdes.2019.107949) a depth of 45 µm or more into a 50 µm layer separated
  stable tracks from unstable ones.
- An onset of keyhole porosity (stable to unstable keyholes, about 20 ± 3 in a normalized enthalpy product for an
  Al-Zn-Mg-Cu alloy) is not the keyhole transition.

## Procedure

1. Tabulate the tracks with their conditions, and mark which ones you fit and which you hold out.
2. Fit A per model by minimizing the summed squared log error in width (`scipy.optimize.minimize_scalar`).
3. Test on the held-out widths, then on depth and regime separately.
4. Draw a power-speed map: regions from the thresholds you chose, depth and width contours, the measured tracks on top
   as circles, and the planned starting set. State any extrapolation, such as a fit made on larger spots than yours.
5. Plan the first tracks on your own machine to re-fit A before building parts: a 5 × 5 power-speed matrix on one
   layer, cold and at the plate temperature you will use.

## Cost

Python with numpy, scipy and matplotlib, plus pyamg for 3D. Eagar-Tsai over a whole map ran in under a minute (42 s
and 150 MB as reported; no log confirms it). The 3D model took 23-534 s per solve at 0.22-0.95 million cells, about
1.2 h on one core for 34 solves (`OMP_NUM_THREADS=1`). Neither was re-run for this recipe. Save the 3D fields somewhere
that lasts if you may need them again.

## In the worked example

Two runs modeled a desktop LPBF machine's AlSi10Mg tracks. A 3D conduction solve with A 0.35 matched six published
widths within −9 to +10 %, but A had been fitted on those same widths; Rosenthal and Eagar-Tsai, with A from a formula,
came out 14-44 % narrow. Eagar-Tsai with A fitted on 15 tracks from three papers gave A 0.20 (rms log error 0.17).
Widths matched while Gan's keyhole depth was 1.8-3.2 times the measured one, and a first draft claimed "0 to +8 %"
before two cases had finished. No track has been melted on the machine.

Source scripts: [analytic.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/analysis/monitoring/melt/analytic.py), [moving_source.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/analysis/monitoring/melt/moving_source.py), [fv3d.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/analysis/monitoring/melt/fv3d.py), [run_cases.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/analysis/monitoring/melt/run_cases.py), [props.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5e15ceeaf90f6b31c121a7cebdd3f39bb071458c/desktop-lpbf/analysis/monitoring/melt/props.py), [meltpool.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a2e3b226088c0d0b0c9650fee5cc1c34bc87321a/desktop-lpbf/fast-track/process/meltpool.py) (Eagar-Tsai fit)
