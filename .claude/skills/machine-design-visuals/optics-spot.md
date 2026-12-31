# Laser beam path: spot size, focus and apertures

**Contents:** [What to do](#what-to-do-and-why) · [Inputs](#inputs) · [Formulas](#formulas) · [The assert](#the-assert) · [Choosing among options](#choosing-among-options) · [Other checks](#other-checks-in-the-same-script) · [Worked example](#in-the-worked-example)

An optional recipe for following a laser beam from its fiber to the work plane before buying the optics or machining
the parts that hold them: a scanner over a powder bed, a beam heating a sample through a furnace or vacuum window, a
camera or pyrometer looking back along the beam. It is mostly arithmetic, a minute or two of compute, and it catches a
wrong spot size, a focus in the wrong place and apertures that clip the beam.

## What to do and why

- **Keep one input block with a source for every number** (spec sheet, drawing, paper, or "derived from ..."), and use
  the parts you would buy: glass thickness and clear aperture as sold, not as first drawn.
- **Read every height from the CAD parameters at run time**, and **assert that the model puts the lens where the optics
  put the focus.** The assert fails as soon as a design edit moves the lens or swaps a window.
- **Put the beam into the model.** Add the beam's envelope to the interference check, so a mount with no hole for the
  beam, or a lens nose that hits its bore, shows up as a clash.
- **Check every aperture at the edge of the scan field**, not only on axis.

## Inputs

| Input | Source |
|---|---|
| wavelength λ; M², typical and maximum | laser spec sheet |
| fiber mode-field diameter, or bare-fiber divergence θ (full angle) | spec sheet; MFD = 4M²λ/(πθ) if only θ is given |
| collimator focal length f_c, or the collimated beam diameter D | collimator data |
| scan lens focal length f, flange focal length, working distance, distance from the scan mirrors | lens page and drawing |
| scanner aperture | scanner data |
| window and cover-slide thickness, glass and clear aperture | the parts as bought |
| refractive index at λ | Sellmeier fit (fused silica: 1.44956 at 1070 nm; Malitson 1965, doi:10.1364/JOSA.55.001205) |
| heights of lens, scanner, glass and any field stop | the CAD parameters, read at run time |

## Formulas

- **Beam and spot:** D = f_c·θ; spot (1/e² diameter) d = 4M²λf/(πD); Rayleigh range z_R = πw₀²/(M²λ) with w₀ = d/2.
  Away from focus the spot grows as √(1 + (Δz/z_R)²): 10 % at 0.46 z_R.
- **Glass in a converging beam:** a plate of thickness t and index n moves the focus away from the lens by t(1 − 1/n).
  Sum it over the window and the cover slide.
- **Field:** the chief ray reaches the work plane at k times the scan angle (k = 0 for a telecentric lens), so an
  aperture above the plate clips the field's edge sooner as k grows. Bound k with a thin-lens model, then measure it
  before machining the aperture: burn marks at two plate heights give k = Δr/(Δz·θ_scan).
- **Apertures:** treat each opening as an erfc edge clipping a Gaussian; pass at under 0.1 % of the power clipped.
- **Thermal lens** of glass that absorbs: a dioptric power D, estimated as D₀ = χP_abs/(πkw²) (χ the glass's
  thermo-optic constant, k its conductivity, w the beam radius on it) or taken from an r-z finite-volume solve, moves
  the focus by Δz = h²D/(1 + hD) for glass a distance h from it. Cross-check with an FE solve (a 2° CalculiX sector
  served). The absorption is an assumption (30 ppm per coated face and 20 ppm/cm in fused silica were used); a film or
  fog on a cover slide raises it far above that, so compare the shift with z_R for plausible contamination.
- **Other wavelengths** (a camera or pyrometer looking down the beam) focus elsewhere. Trace them through a
  multi-element stand-in with Sellmeier glasses (a Spencer-Murty ray trace worked); a singlet model underestimated the
  chromatic focal shift.

## The assert

A sketch; the names are placeholders for your own parameter block:

```python
P = load_params()                                        # the CAD model's own parameter block
glass = sum(t * (1 - 1 / n) for t, n in P["glass"])      # (thickness, index) of window and cover slide
needed = P["lens_ffl"] + glass                           # lens flange to work plane for focus on the plane
drawn = P["lens_flange_z"] - P["work_plane_z"]
assert abs(drawn - needed) < tol, f"lens flange at {drawn:.3f} mm, focus needs {needed:.3f} mm"
```

Choose `tol` as a small fraction of z_R, and put the assert in the script that every design change re-runs.

## Choosing among options

Plot spot diameter against height above focus for each collimator or lens option (±6 mm worked), and mark the work
plane and its tolerance band (leveling, thermal growth of the plate). A smaller spot has a shorter z_R, so the same
focus error costs it more. Choose by the process window the spot gives at the power and speed you can reach (a
melt-pool or keyhole number, such as Ke ∝ P/√(v r³) from Gan et al. 2021, doi:10.1038/s41467-021-22704-0) and by focus
tolerance, not by the smallest spot. When a lens maker doesn't publish the prescription (a black-box optical file),
design stand-ins to the published specs to bound its behavior, or ask the maker for a trace.

## Other checks in the same script

- The scan lens's specified distance from the scan mirrors: the mounting may not allow it.
- Back-reflection from a flat, shiny work surface at focus into the fiber, against the laser's limit.
- Laser-safety estimates (nominal ocular hazard distance, eyewear optical density), labeled as estimates for the
  laser safety officer to review.

**Untested:** no beam profile, burn test or Z-scan was made; the vendor's mode-field diameter, back-reflection limit
and CW ratings were not confirmed; the thermal lens rests on assumed absorption; nobody has reviewed the safety numbers.

## In the worked example

A 500 W single-mode fiber laser, a scanner and an f = 160 mm f-theta lens over a desktop LPBF build plate. The planned
5 mm beam gave a 48 µm spot, not the 75 µm assumed. The window and cover slide put the focus 3.4 mm below the powder
(3.58 mm with the glass as bought), so the lens went up on shims, tied to the computed shift by the assert. The scanner
riser had no hole for the beam, and after the raise the lens nose hit its new bore. A field stop clipped the field's
edge on the larger plates. A 2.5 mm beam (96 µm) was chosen: a 1 mm focus error grows it 1 %, the 48 µm spot 19 %.

Source scripts: [beam_path.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/43c20a44971d868051dc584b0df484d9d1e380ee/desktop-lpbf/analysis/optics/beam_path.py), [thermal_lens.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/05a9d7d84402d6eb96baa55ebe768a66a0a7b5af/desktop-lpbf/analysis/optics/thermal_lens.py), [thermal_lens_ccx.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/05a9d7d84402d6eb96baa55ebe768a66a0a7b5af/desktop-lpbf/analysis/optics/thermal_lens_ccx.py), [ftheta.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/bd6ecc84036dd9815fedface22512f63ffd99e16/desktop-lpbf/analysis/monitoring/optics/ftheta.py), [raytrace.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/bd6ecc84036dd9815fedface22512f63ffd99e16/desktop-lpbf/analysis/monitoring/optics/raytrace.py)
