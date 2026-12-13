# Airbus A320 nacelle hinge bracket, topology-optimized DMLS Ti-6Al-4V (EADS IW / AVLAM, 2011): reconstruction

One of eight hinges on each A320 fan-cowl (nacelle) door: the bracket bolts to the door with six bolts and its clevis eye pins to a matching bracket on the nacelle's main structure, so the door can swing up for engine access. EADS Innovation Works redesigned the cast-and-milled HC101 steel original by topology optimization for laser powder-bed fusion in Ti-6Al-4V (AVLAM project), cutting it from 918 g to 326 g with the hinge-line stiffness held to the original's (S2); the 2014 EOS/EADS study put the saving at about 10 kg per aircraft (S3), i.e. 16 brackets x 0.59 kg.

Catalog row `airbus-a320-nacelle-hinge-bracket` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity C**: topology and proportions from the published CAD figures of the original and the optimized bracket (S2 figs. 1, 6, 8); no dimension is published, so the absolute size is set from the two stated masses (918 g steel, 326 g Ti-6Al-4V) with the stated densities, about +-15 % in length.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`airbus-a320-nacelle-hinge-bracket.step`](airbus-a320-nacelle-hinge-bracket.step), [`airbus-a320-nacelle-hinge-bracket.stl`](airbus-a320-nacelle-hinge-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Metal additive manufacturing in aerospace: a review](https://doi.org/10.1016/j.matdes.2021.110008) (Materials & Design, 2021) | copyrighted, cited only | the catalog row's original source (titanium replacing HC101 steel, about 10 kg per aircraft) |
| S2 | [Topology optimization of an additive layer manufactured (ALM) aerospace part (M. Tomlin, J. Meyer, EADS Innovation Works; 7th Altair CAE Technology Conference)](https://pfonline.com/cdn/cms/uploadedfiles/topology-optimization-of-an-additive-layer-manufactured-aerospace-part.pdf) (Altair Engineering, 2011) | copyrighted, cited only | the part and its job (6 bolts to the nacelle door, a hinge to the nacelle structure, 8 hinges per nacelle), HC101 steel 918 g original vs 326 g Ti-6Al-4V optimized, densities 7.7 and 4.42 g/cm3, 400,000-cycle fatigue case; topology from Fig. 1 (original), Fig. 2 (loading diagram), Fig. 6 and Fig. 8 (final design) |
| S3 | [EADS, EOS pair for AM sustainability study](https://www.digitalengineering247.com/article/eads-eos-pair-for-am-sustainability-study/additive-manufacturing) (Digital Engineering 24/7, 2014-02-05) | copyrighted, cited only | DMLS titanium vs rapid-investment-cast steel A320 nacelle hinge brackets: about 10 kg per aircraft, about 40 % less lifetime energy and CO2 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Topology from S2: fig. 1 (the original: a wedge-shaped trough with six bolt holes in its floor and a forked hook
   ending in the eye), fig. 2 (the eye overhangs the deep end; bolt reactions R1, R2 along the flange) and figs. 6
   and 8 (the optimized design: a flat flange, a two-lug clevis eye, a hood over the crest with perforated side webs,
   and struts down to the flange between the bolts).
2. Scale: nothing is dimensioned. The drawing is made with a 130 mm flange, with width, eye size and crest height as
   proportions read off figs. 1, 6 and 8. A simple model of the original wedge-and-hook in the same units (the
   `orig` solid in build.py, walls 5 to 6 mm) comes to 100.6 cm3, i.e. 775 g at S2's 7.7 g/cm3 against the stated
   918 g, so the whole drawing is scaled by K = (918/775)^(1/3) = 1.058: the flange is 137.5 mm long as built
   (+-15 %). Bolt holes and the hinge bore are cut after scaling, at their estimated true sizes.
3. The optimized part's volume is fixed by S2's 326 g at 4.42 g/cm3 = 73.8 cm3. The web, hood and strut
   thicknesses were set so the model comes out close to that: 75.0 cm3, i.e. 332 g at the handbook 4.43 g/cm3.
4. Six 1/4 in bolt holes (three rows of two) and an 8 mm hinge bore are estimates; the clevis slot is left open
   around the eye for the mating lug.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `mass_opt` | 326 g | S2 sec. 6 (stated): optimized Ti-6Al-4V design |  |
| `mass_orig` | 918 g | S2 sec. 6 (stated): original HC101 steel part |  |
| `rho_ti` | 4.42 g/cm3 | S2 sec. 2.2 (stated) |  |
| `vol_target` | 73.8 cm3 | S2: 326 g / 4.42 g/cm3 (derived) — the optimized part's volume, used to size the webs and struts | +-3 % |
| `flange_len` | 130 mm | drawing value; the finished model is scaled by K (see K) | +-15 % |
| `K` | 1.058 - | scale applied to the drawing so that a model of the ORIGINAL steel part (S2 fig. 1) weighs the stated 918 g at 7.7 g/cm3: (918 / 775)^(1/3) (see method); the flange is 137.5 mm long as built | +-15 % in length |
| `flange_wid` | 44 mm | S2 fig. 1 and fig. 6: flange width about 1/3 of its length | +-20 % |
| `flange_t` | 4 mm | S2 fig. 8: thin flat bolting flange; thickness est. | +-1.5 |
| `bolt_dia` | 6.35 mm | est.: 1/4 in fastener clearance; S2 says 6 bolts (count stated, size not) | +-1.5 |
| `bolt_pitch_x` | 46 mm | S2 fig. 1 and fig. 6: three rows of two, evenly along the flange | +-20 % |
| `bolt_gauge_y` | 28 mm | S2 fig. 6: the pair spans about 2/3 of the flange width | +-20 % |
| `eye_od` | 24 mm | S2 fig. 8: eye OD about 1/5 of the flange length | +-25 % |
| `eye_bore` | 8 mm | S2 fig. 1 and fig. 8: bore about 1/3 of the eye OD (pin size not published) | +-25 % |
| `lug_t` | 8 mm | S2 fig. 8: each clevis lug about 1/3 of the eye OD thick | +-25 % |
| `clevis_gap` | 10 mm | S2 fig. 1 and fig. 8: slot for the mating bracket's single lug | +-30 % |
| `eye_x` | -14 mm | S2 fig. 1 and fig. 8: eye overhangs the flange's hinge end | +-6 |
| `eye_z` | 34 mm | S2 fig. 1: eye at about mid-height of the hinge end | +-8 |
| `crest_z` | 60 mm | S2 fig. 1 and fig. 8: crest of the arch about 0.45 x flange length above the flange | +-12 |
| `web_t` | 5.5 mm | S2 fig. 8: side webs about as thick as the lugs' outer half; sized with vol_target | +-2 |
| `roof_t` | 3.5 mm | S2 fig. 8: the hood joining the webs over the crest; sized with vol_target | +-1.5 |
| `strut_dia` | 7.5 mm | S2 fig. 8: struts about 1/3 of the eye OD; sized with vol_target | +-2 |

## What the evidence pins down

- the topology: a flat bolting flange with six bolts in three rows of two, a two-lug clevis eye overhanging the hinge end, and an arched hood-and-strut structure between them (S2 figs. 6, 8)
- the mass, hence the volume: 326 g / 4.42 g/cm3 = 73.8 cm3 (S2)
- the job: 6 bolts to the nacelle door, the eye to a mating bracket on the nacelle structure; 8 hinges per nacelle with slightly different geometry and loads; fatigue case of 400,000 cycles at moderately elevated temperature (S2)

## Still guessed

- absolute scale (+-15 %), from the masses only
- fastener and pin sizes
- web, hood and strut thicknesses beyond matching the total volume
- **Plausible, not from evidence:** the exact web outline, the window, the hood and the strut layout: S2 fig. 8 shows a hood over the crest, perforated side webs and about six struts, redrawn here as straight cylinders
- **Plausible, not from evidence:** bolt size (1/4 in) and the hinge pin bore (8 mm): not published
- **Plausible, not from evidence:** the flange outline (S2 fig. 6 shows it with rounded corners and slightly tapered)

## Model and FT-1

- Bounding box 165.0 × 46.6 × 63.5 mm, volume 75.0 cm³ (332.2 g in Ti-6Al-4V by handbook density; 200.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.236x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.236 (up axis y, height 46.55 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.213 (up axis z, height 63.48 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.124 (up axis z, height 63.48 mm)
- Fine features: none flagged
- Full-size section that fits: one clevis lug with its eye and the root of the web, full size, lying on the lug face (about 35 x 30 x 9 mm) on the D40 plate; the 137 x 47 mm flange is longer than the T3 plate's 108 mm

## Printing it on FT-1

At about 165 x 47 x 64 mm the bracket is far taller than FT-1's 11 mm (T3) and 15 mm (D40) builds. Useful prints: (a)
the whole bracket at the best scale the wrapper reports, flange down, as a shape check; (b) a full-size slice of the
clevis eye, lying on a lug face (a 25 mm eye on an 8.5 mm lug fits the D40 plate and its 15 mm builds, one lug at a time). In AlSi10Mg either is a geometry demonstrator only; the real part is Ti-6Al-4V.

## Notes

Overall dims follow from the stated masses; the topology follows S2's figures. Copies of S2 figs. 1, 2, 6 and 8 are in the lab's private cache, not in this repo.
