# Theory field tests: closed-form models that tie alloy properties to rotor vibration, stability and life

Scripts in this folder run with numpy/scipy only (`/tmp/sci/bin/python <script>`, under a second each
apart from the run-up integration). Inputs come from `../materials.json`, whose loss factors are
order-of-magnitude values.

## 1. Rotating (material) damping and whirl instability: Jeffcott rotor

`jeffcott_internal_damping.py`. In complex fixed-frame coordinates z = x + iy, with stationary damping c_e
(bearings, dampers) and rotating damping c_i (rotor material, shrink fits, joints):

    m z'' + (c_e + c_i) z' + (k − iΩ c_i) z = m ε (Ω² − iΩ') e^{iφ}

* **Viscous internal damping** (c_i = ηk/ω_n, i.e. loss factor η at the critical): forward whirl goes
  unstable above **Ω_th = ω_n (1 + c_e/c_i) = ω_n (1 + 2ζ_e/η)** (Kimball 1924, Newkirk 1924; Crandall 1980,
  NASA CP-2133).
* **Hysteretic internal damping** (equivalent c_i = ηk/|ω − Ω|): every speed above the first critical is
  unstable if **η > 2ζ_e**, and no speed is if η < 2ζ_e (Genta, *Dynamics of Rotating Systems*, 2005).
* Check: the largest real part of the characteristic roots changes sign within ±0.1 % of the formula
  for all 21 alloy × bearing cases (an `assert` in the script).

| rotor material (η) | passive magnetic / SMB, ζ_e = 0.002 | lightly damped, ζ_e = 0.01 | active magnetic, ζ_e = 0.05 |
|---|---|---|---|
| 4340, maraging, Fe–TiB₂ (3×10⁻⁴) | 14.3 ω_n | 67.7 ω_n | 334 ω_n |
| Ti-6Al-4V (5×10⁻⁴) | 9.0 ω_n | 41 ω_n | 201 ω_n |
| Al 7075-T6 (2×10⁻⁴) | 21 ω_n | 101 ω_n | 501 ω_n |
| CFRP rim (3×10⁻³) | 2.3 ω_n | 7.7 ω_n | 34 ω_n |
| Mn–Cu high-damping alloy (3×10⁻²) | **1.13 ω_n**, hysteretic: unstable | **1.67 ω_n**, hysteretic: unstable | 4.3 ω_n |

Run-up at Ω' = 0.0015 ω_n² with ζ_e = 0.01 (the animation's scene 3): the steel rotor peaks at 25.9 ε at
1.07 ω_n and self-centres to 1.1 ε by 3 ω_n. The Mn–Cu rotor peaks the same way, then whirls out from
1.67 ω_n and reaches a 60 ε touchdown clearance at **2.42 ω_n**.

What this means: rotating damping only enters modes that strain the rotating part (shaft bending, disk
modes, hub–rim fits). A rigid disk on soft magnetic bearings runs above its rigid-body criticals with
the rotor barely strained, so rotor-alloy damping is irrelevant there. It matters for
(a) flexible or overhung shafts run above a bending critical, (b) rotors on passive or superconducting
magnetic bearings with little stationary damping, (c) interference-fit hubs and rims, where friction
acts as rotating damping. A high-damping alloy belongs in the stator: bearing housings, squeeze-film
or elastomer damper supports. Putting it in the rotor makes things worse.

## 2. Material damping mechanisms (`damping_fatigue_thermal.py`)

* **Zener thermoelastic damping**, Q⁻¹ = Δ_E ωτ/(1 + ω²τ²), Δ_E = Eα²T/(ρc_p), τ = h²/(π²D_th).
  Relaxation strength Δ_E: 4340 2.5×10⁻³, maraging 1.6×10⁻³, Ti-6Al-4V 1.1×10⁻³, Al 7075 4.4×10⁻³. At the
  86 Hz synchronous frequency of the baseline, the predicted Q⁻¹ is 1.4×10⁻⁸ for a 200 mm shaft and
  2.4×10⁻⁸ for the 150 mm disk. The peak sits at 0.5–0.8 mHz for those sections; it only reaches the
  operating range for millimetre walls (a 1 mm sleeve: 5×10⁻⁴). **For flywheel sections, TED is
  negligible.** The measured η ≈ 10⁻⁴ of steels comes from dislocation (Granato–Lücke) and, in
  ferromagnetic steels, magnetomechanical damping. Both depend on stress amplitude, and magnetomechanical
  damping is suppressed by magnetic bias fields and static stress, which a rotor inside a motor and
  magnetic bearings has.
* **Snoek relaxation of C in ferrite** (H = 84 kJ/mol, placed at 40 °C for 1 Hz): the peak moves to 72 °C
  at 20 Hz, 83 °C at 50 Hz, **90 °C at 86 Hz** and 94 °C at 120 Hz. A vacuum rotor running warm would sit on
  it. Its height scales with dissolved C and N, which is very small in quenched-and-tempered steel, so
  this pins down the position only, not a usable damping level.

## 3. Charge/discharge fatigue and cleanliness

Stress at the centre of a solid disk scales with ω², so cycling between 50 % and 100 % speed gives
R = 0.25 (75 % of the energy each cycle).

| | 4340 at 600 MPa peak (HV 350) | 18Ni(300) at 1,140 MPa peak (HV 560) |
|---|---|---|
| stress amplitude σ_a | 225 MPa | 428 MPa |
| Murakami allowable √area, interior inclusion | **258 µm** | **44 µm** |
| Murakami allowable √area, surface | 153 µm | 26 µm |
| non-propagating penny-crack radius (ΔK_th = 5 MPa√m) | 0.097 mm | 0.027 mm |
| critical penny radius at K_IC | 7.9 mm (K_IC 60) / 21.8 mm (K_IC 100) | 3.0 mm (K_IC 70) |
| cycles to burst from a 0.5 mm flaw | 3.8×10⁴ (K_IC 60) / 4.9×10⁴ (K_IC 100) | 6.0×10³ |
| cycles to burst from a 1 mm flaw | 2.7×10⁴ / 3.7×10⁴ | 3.5×10³ |

Murakami model with mean-stress term: σ_w = 1.56(HV + 120)/(√area)^{1/6} × ((1 − R)/2)^{0.226 + HV·10⁻⁴}
(Murakami, *Metal Fatigue*, 2002). Paris law with a threshold, da/dN = C(ΔK^m − ΔK_th^m), using Barsom's
constants for martensitic steels (C = 1.36×10⁻¹⁰ m/cycle, m = 2.25), embedded penny crack
ΔK = (2/π)Δσ√(πa). An annular disk doubles the bore stress, which shrinks every allowable size above.

What this means: maraging steel nearly doubles the stored energy of the same disk (scene 1), but
running it at 1,140 MPa means an inclusion six times smaller is tolerable (44 vs 258 µm √area), and
a 1 mm flaw lasts about ten times fewer cycles. Through a large forging's centre, that takes
vacuum-melted (VIM/VAR/ESR) metal and ultrasonic inspection sized to tens of micrometres. For
vibration, a growing crack makes a breathing stiffness asymmetry that shows up as a 2× component
(Gasch 1993; Bachschmid et al., *Cracked Rotors*, 2010).

## 4. Thermal bow and the α/k figure of merit

A side-to-side temperature difference ΔT across a shaft of diameter D bows it by δ = αΔT L²/(8D) at
mid-span. For the baseline (L = 1 m, D = 0.2 m), **1 K bows a 4340 shaft by 7.7 µm**. The 2.4 t disk then
carries a specific unbalance of 7.7 µm, which is balance grade **G4 at full speed: already outside a
G2.5 balance**. For a fixed heat-flux asymmetry ΔT ∝ q/k, so bow scales with α/k:

| alloy | α/k (m/W) | bow per K (µm) | grade per K at its own max speed (mm/s) |
|---|---|---|---|
| Al 7075-T6 | 1.8×10⁻⁷ | 14.8 | 9.4 |
| AISI 4340 | 2.8×10⁻⁷ | 7.7 | 4.1 |
| Fe–TiB₂ | 3.3×10⁻⁷ | 7.2 | 3.0 |
| 18Ni(300) | 4.0×10⁻⁷ | 6.3 | 4.6 |
| Ti-6Al-4V | **1.3×10⁻⁶** | 5.4 | 3.6 |

Rotor heating in vacuum (eddy currents, magnetic-bearing and motor losses) leaves only radiation to
cool the rotor, so a few kelvin of asymmetry is plausible. Titanium's low conductivity makes it the
worst of these for a given heat-flux asymmetry. This is the rotor-side analogue of the Morton effect
(de Jongh & Morton 1996; Keogh & Morton 1993).
