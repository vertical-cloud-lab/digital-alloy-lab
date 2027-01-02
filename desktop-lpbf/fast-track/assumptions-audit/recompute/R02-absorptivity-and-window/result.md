# R02 result: absorptivity at 1070 nm and the AlSi10Mg (and 316L) process window

All numbers come from `recompute.py` (output saved in `out.txt`). Sources were recalled from memory of the
literature; I did not open web pages in this run, so DOIs and page numbers are the ones I am confident of and
every table value is marked as "literature range" where I could not re-read the table. Nothing from the repository
outside this folder was used.

## Short answer (low / expected / high)

| Quantity | Low | Expected | High |
|---|---|---|---|
| A, AlSi10Mg flat solid at 1070 nm (polished -> as-built, 20-200 C) | 0.06 | 0.10 | 0.20 |
| A, AlSi10Mg powder bed (static, ray-trace/in-situ) | 0.35 | 0.50 | 0.65 |
| A, AlSi10Mg melt pool, conduction mode (effective, used in model) | 0.25 | 0.35 | 0.50 |
| A, AlSi10Mg melt pool, keyhole mode | 0.60 | 0.75 | 0.90 |
| A, 316L flat solid (polished -> as-built) | 0.30 | 0.38 | 0.50 |
| A, 316L powder bed | 0.55 | 0.65 | 0.75 |
| A, 316L conduction / keyhole | 0.30 / 0.65 | 0.38 / 0.75 | 0.45 / 0.90 |
| A, 6061 plate (polished / machined or blasted, oxidized after 200 C hold) | 0.06 | 0.12 | 0.30 |
| AlSi10Mg, 30 um, 75 um spot: keyhole-free ceiling set power at 1.0 m/s | 180 W | 265 W | 380 W |
| Same at 2.0 m/s | 250 W | 375 W | 540 W |
| AlSi10Mg least set power for a lack-of-fusion-free window at 0.5 m/s | 40 W | 60 W (model) | 200 W (with latent heat, A 0.25) |
| Same at 1.0 m/s | 50 W | 70 W | 230 W |
| AlSi10Mg max build rate, 400 W, v <= 3 m/s | 5.7 mm3/s | 14.9 mm3/s (edge 16.9) | none, over keyhole ceiling at all v <= 3 m/s at A 0.5 |
| Same, 300 W | 3.2 | 12.5 | 16.0 |
| Same, 200 W | 0.8 | 9.4 | 12.4 |
| 316L min set power at 0.5 / 1.0 m/s | 80 / 140 W | 100 / 180 W | 120 / 220 W |
| 316L max build rate at 200 / 300 / 400 W | 1.5 / 2.3 / 3.1 mm3/s | 1.8 / 2.8 / 3.7 | 2.5 / 3.7 / 5.0 |

Plain reading:

1. With a 75 um spot the limit is not a shortage of power. It is a keyhole ceiling. By King's normalized enthalpy
   (threshold 30), 400 W at 75 um keyholes below about 2.3 m/s (A 0.35), below about 1.2 m/s (A 0.25), and below
   about 4.7 m/s (A 0.5). At 0.5 m/s the keyhole-free power is only about 190 W (A 0.35). So "full density at
   0.5 m/s or more" needs 60-200 W, not 400 W, and 400 W is usable only at about 2 m/s or faster.
2. The two-sided window at 30 um (expected case, hatch at margin 0.8 of the Tang criterion): 250 W, 1.0 m/s,
   hatch 70 um (VED about 110 J/mm3); 300 W, 1.5 m/s, 80 um (78 J/mm3); 350 W, 2.0 m/s, 90 um (60 J/mm3);
   400 W, 2.5 m/s, 120 um (41 J/mm3). These are all inside the window for A 0.25 to 0.35. At A 0.5 each of them
   approaches or exceeds the keyhole threshold (dH/hs 36-41).
3. Build rate is set mostly by how fast the scan can go without balling or spatter, not by power. At a practical
   2 m/s cap: 200 W gives 7.7, 300 W gives 10.1, about 375 W gives about 11 mm3/s (expected case); in the
   pessimistic case (A 0.25, latent heat) 300 W gives 3.2 and 400 W gives 5.0 mm3/s.
4. Buying decision: 300 W covers the expected window to about 2 m/s and sits above the pessimistic least power
   (270 W at 1.5 m/s, 300 W at 2.0 m/s) only barely. 200 W works only in the expected-to-optimistic case, at about 7 mm3/s
   at 2 m/s, and fails at 1.0 m/s in the pessimistic case (needs 230 W). 400 W buys margin against low absorption
   and latent heat (the pessimistic window needs 360 W at 3 m/s), and is otherwise throttled by the keyhole
   ceiling. The decision flips toward 400 W if the measured effective A in conduction mode is at most 0.25, or if the
   first coupons need more than about 270 W at 1.0 m/s; it favors 300 W if A is 0.35 or more.

## Assumptions, sources, bounds

### 1. Absorptivity

- **Flat Al.** Normal-incidence reflectance of Al at 1.06 um is 0.92-0.95 (handbook; Rakic et al., Appl. Opt.
  37, 5271 (1998), https://doi.org/10.1364/AO.37.005271, Al row at 1.0-1.1 um), so A = 0.05-0.08 at room
  temperature. The Drude-only estimate in the script gives only 0.01-0.05 because it omits the interband
  absorption peak near 0.8-1.5 eV and alloy scattering; I treat it as a lower bound. Rising temperature and
  oxide raise it to about 0.10 at 200 C and 0.1-0.2 as-built (rough, oxidized).
- **Powder bed.** Boley et al., Appl. Opt. 54, 2477 (2015), https://doi.org/10.1364/AO.54.002477 (ray trace;
  multiple reflections raise a low-A metal by a factor of about 3-5); Trapp et al., Appl. Mater. Today 9, 341
  (2017), https://doi.org/10.1016/j.apmt.2017.08.006 (integrating-sphere calorimetry at 1070 nm on 316L, Ti-6Al-4V,
  Al and Cu powders, including the rise with keyhole depth). I recall powder bed values near 0.6-0.7 for steel and
  Ti, and lower, 0.3-0.6, for Al; this is the least well pinned number, hence the wide range.
- **Melt pool.** Conduction mode follows the flat-liquid value times a modest bed enhancement: 0.25-0.5. Keyhole
  mode multiple reflection: 0.6-0.9 (Trapp 2017; Khairallah et al., Acta Mater. 108, 36 (2016),
  https://doi.org/10.1016/j.actamat.2016.02.014; Simonds et al., J. Appl. Phys. 123, 024901 (2018)).
- **316L.** Polished reflectance at 1.06 um is 0.60-0.70, A 0.30-0.40; liquid and oxidized as-built surfaces 0.4-0.5.
- **6061.** As Al, with oxidation after the 200 C preheat and machining marks pushing A to 0.1-0.3. The plate only
  matters for first-layer fusion, where the 6061 melts at 580-650 C and the Si of the powder alloys with it.
- **Not pinned down:** temperature dependence of A for liquid AlSi10Mg at 1070 nm, and the effect of the 200 C
  preheat and argon oxygen level on oxide thickness. Bound: A in conduction mode 0.25-0.5. The model's A is
  an effective value (fraction of power that enters the pool), not a spectroscopic one.
- **Threshold that changes the decision:** if the in-situ effective A at 1.0 m/s turns out at most 0.25, 300 W is
  marginal and 400 W justified; at 0.35 or more 300 W suffices.

### 2. Process window

Model (all in `recompute.py`):

- Eagar-Tsai (Welding J. 62(12), 346s, 1983): moving Gaussian flux (sigma = D/4 from the 1/e2 diameter) on a
  semi-infinite solid, constant properties, solved by quadrature. Properties used: AlSi10Mg rho 2670 kg/m3,
  cp 920 J/kg K, k 130 W/m K (range 91-156), liquidus 595 C, preheat 200 C; 316L rho 7500, cp 700, k 24, liquidus
  1450 C. Check: Eagar-Tsai agrees with the Rosenthal point source within 3 % at these spot sizes (script
  section 2a), so the 75 um source behaves as a point for the pool size (width 250-300 um; model widths are likely
  20-40 % larger than measured because latent heat and powder conduction are ignored; the "+latent" scenario
  moves the melt isotherm by Lf/cp = 435 K for Al).
- Keyhole: King et al., J. Mater. Process. Technol. 214, 2915 (2014),
  https://doi.org/10.1016/j.jmatprotec.2014.06.005. dH/hs = A P / (rho hs sqrt(pi alpha v sigma^3)), threshold 30,
  sigma taken as the 1/e2 radius (37.5 um). The factor-of-2.8 ambiguity in whether sigma is the radius or D/4
  matters: with D/4 the ceiling at 1 m/s would be 94 W, which I consider unphysical for a 75 um spot (400 W at 0.5
  m/s must keyhole). Scaling check: a 100 um spot at 370 W, 1.3 m/s (typical commercial AlSi10Mg parameters, about
  50 J/mm3 with 190 um hatch and 30 um layer, recalled from the vendor parameter sheet, not re-read) gives dH/hs 24 in this
  scale, inside conduction mode, as observed. Threshold 20-40 was scanned; the ceiling scales as the threshold.
- Lack of fusion: Tang, Pistorius, Beuth, Addit. Manuf. 14, 39 (2017), https://doi.org/10.1016/j.addma.2016.12.001:
  (h/W)^2 + (t/D)^2 < 1 with D the depth below the powder top. I required <= 0.8 (margin) and h >= 50 um.
  Margin 1.0 raises rates by about 13 %.
- Balling risk: Plateau-Rayleigh, L/W > about 2.3; the model gives L/W 2.1-2.3 at 2.5-3 m/s and 400 W, so
  speeds above 2.5-3 m/s are extrapolation and should not be taken as a design point.
- Published process maps to compare against (recalled, not re-read): Read et al., Mater. Des. 65, 417 (2015)
  (AlSi10Mg full density near 200 W at VED of order 60 J/mm3) and the kW-class, high-preheat results of Buchbinder et
  al. (J. Laser Appl. 2011) at about 1-2 m/s, Aboulkhair et al., Addit. Manuf. 1-4, 77 (2014). They span VED 40-120 J/mm3 for full density, which
  contains my window (41-110 J/mm3).
- **Not pinned down:** powder-bed conduction (k of powder is 10-30 % of solid), latent heat, Marangoni flow,
  spatter and Mg evaporation under argon cross-flow at 200 C preheat. Bounded by the "pessimistic" (A 0.25, eta
  0.90, k x1.2, latent heat) and "optimistic" (A 0.5, eta 0.97) scenarios.
- Spot, layer: spot 65-90 um changes the least power by under 10 W; layer 20 um lowers the least power
  by about 10 W and lowers the max rate by about 30 % relative to 30 um; layer 40 um adds about 10-30 W
  and raises the max rate by about 25 %. Rate is proportional to layer, so 30 um is a roughness/accuracy choice, not a
  power-driven one; it stays valid with 300 W.

Starting set (30 um, 75 um spot, 93 % delivery): **250 W set, 1.0 m/s, hatch 70 um, VED about 110 J/mm3**,
with a DOE across 200-350 W and 0.8-1.5 m/s and hatch 60-80 um. It sits inside the window for A 0.25-0.35, is on
the keyhole edge at A 0.5, and uses 265 W as the expected ceiling at 1.0 m/s. A contour pass and a 200 C preheat are
assumed. Do not start with 400 W at 1 m/s (dH/hs about 45).

### 3. Is 400 W enough? Least power?

- 400 W is more than enough: the useful range at a 75 um spot is 100-375 W for 0.5-2 m/s. The least power for
  full density at 0.5 m/s or more is 60 W in the model and 200 W under the pessimistic assumptions; planning value
  about 150 W at 0.5 m/s and about 230 W at 1.0 m/s.
- 300 W: build rate about 10 mm3/s at 2 m/s (expected) or 3 mm3/s (pessimistic). 200 W: about 7.7 or 0.8 mm3/s
  (the pessimistic case has no usable window above 0.5 m/s at 200 W).
- 400 W set power is usable only at v >= about 2.3 m/s (A 0.35) at 75 um; wider spot (90 um) relaxes the
  ceiling by (90/75)^1.5 = 1.3.

### 4. 316L (brief)

316L at 30 um, 75 um spot: A_conduction 0.30-0.45 (0.35 used). dH/hs stays below 20 for all of 150-400 W at 0.6-2.5
m/s, so keyholing is not the limit; lack of fusion is. Max build rate (v <= 3 m/s, margin 0.8): 1.8 mm3/s at 200 W
(1.0 m/s, h 60 um, VED about 103 J/mm3), 2.8 at 300 W (1.5 m/s), 3.7 at 400 W (2.0 m/s); range with A 0.30-0.45:
1.5-2.5, 2.3-3.7, 3.1-5.0. Least power: 100 W at 0.5 m/s and 180 W at 1.0 m/s (expected), range 80-120 and 140-220 W.
A starting set: 200 W, 0.8 m/s, hatch 80 um (about 97 J/mm3; Tang index 0.87, edge case: lower the hatch to 70 um
for margin). 316L benefits from 300-400 W far more than AlSi10Mg does: 400 W is justified by 316L (about 3-5 mm3/s
vs 1.8 at 200 W) but not by the AlSi10Mg rate.

## Caveats

Constant-property Eagar-Tsai overestimates pool size without latent heat; keyhole threshold depends on the
radius convention; all absorptivity values are literature ranges rather than values measured on this powder.
The first coupons should measure single tracks at 3-4 powers and 3 speeds, with cross sections, to replace the effective A.
