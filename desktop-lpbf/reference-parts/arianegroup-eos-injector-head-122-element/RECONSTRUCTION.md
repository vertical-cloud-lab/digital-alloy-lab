# ArianeGroup all-in-one injector head, 122 coaxial elements (LOX/LH2 upper stage, IN718, EOS M 400-4): reconstruction

Injector head of an ArianeGroup upper-stage LOX/LH2 engine (a future Ariane upper-stage propulsion module, Vinci class): 122 coaxial elements mix hydrogen with oxygen at the top of the thrust chamber. The printed IN718 head replaces 248 parts, including copper sleeves with over 8,000 drilled cross holes, and is fed through its own distribution dome and feed pipes (S1).

Catalog row `arianegroup-eos-injector-head-122-element` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity D**: topology from EOS's description (122 elements, face and base plates, distribution dome, feed pipes in one piece, S1) and the outline of the full-scale demonstrator in S3 Fig. 11; the size is set by a Vinci-class throat from S4's thrust and pressure, so all dimensions are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`arianegroup-eos-injector-head-122-element.step`](arianegroup-eos-injector-head-122-element.step), [`arianegroup-eos-injector-head-122-element.stl`](arianegroup-eos-injector-head-122-element.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Future Ariane Propulsion Module: Simplified by Additive Manufacturing (success story)](https://uk.eos.info/01_parts-and-applications/case_studies_applications_parts/_case_studies_pdf/en_cases/cs_m_aerospace_arianegroup_en.pdf) (EOS, 2017) | copyrighted, cited only | 122 injection elements; 248 parts to 1; over 8,000 cross holes in copper sleeves in the old design; 'the 122 injection nozzles, the base and front plates, and the distribution dome with the corresponding feed pipes' printed as one; IN718; EOS M 290 pilots then M 400-4; 65 h (M 400) and 35 h (M 400-4) |
| S3 | [Design and testing of liquid rocket engine injectors for additive manufacturing (EUCASS2017-306)](https://www.eucass.eu/doi/EUCASS2017-306.pdf) (Airbus Safran Launchers (Soller et al.), 2017) | copyrighted, cited only | Fig. 9 Vinci injector cartridge; Fig. 10 manifold studies for an expander-engine injector; Fig. 11 the full-scale integral expander-engine injector printed on an EOS M400 (bell-shaped dome, a side lug with two teardrop ports) |
| S4 | [Vinci (rocket engine)](https://en.wikipedia.org/wiki/Vinci_(rocket_engine)) (Wikipedia, 2026) | CC BY-SA 4.0 text, cited only | 180 kN vacuum thrust, 60.8 bar chamber pressure, LOX/LH2 expander cycle |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Stated (S1): 122 elements; face plate, base plate, distribution dome and feed pipes in one IN718 part; EOS M 400-4.
2. Size (est.): taken as Vinci-class (S4: 180 kN, 60.8 bar, 457 s). Mass flow 40.2 kg/s, c* 2270 m/s (est.),
   At = mdot c* / Pc = 14995 mm^2; face = chamber diameter at contraction ratio 2.6: 223 mm.
3. Layout (est.): elements on a center plus six rings (17.1 mm ring pitch), coax shear elements (LOX post
   6.5 mm OD, 3.6 mm bore, hydrogen annulus to 8.6 mm).
4. Outline (S3 Fig. 11, est. scale): a bell-shaped dome about 0.4 x the flange width tall with a flat top, a side
   lug with two ports.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `elements` | 122 count | S1 (stated) | exact |
| `thrust` | 180 kN | S4: Vinci vacuum thrust; the head is taken to be Vinci-class (press links it to the Ariane 6 upper stage; S3 Figs. 9-11 are the Vinci / expander-engine injector work) | +-5 % |
| `pc` | 60.8 bar | S4 (stated for Vinci) | +-1 bar |
| `isp` | 457 s | S4: Vinci vacuum Isp about 457 s | +-8 s |
| `cstar` | 2270 m/s | est.: LOX/LH2 at MR 5.8, 99 % of theoretical | +-3 % |
| `contraction` | 2.6 - | est.: expander-engine chamber | +-0.4 |
| `face_t` | 8 mm | est.: front (face) plate | +-3 mm |
| `h2_cav_h` | 22 mm | est.: hydrogen manifold between face and base plates | +-8 mm |
| `base_t` | 10 mm | est.: base plate | +-4 mm |
| `dome_h` | 105 mm | S3 Fig. 11 proportions (dome height about 0.4 x the flange width), scaled from the estimated face diameter | +-25 % |
| `dome_top_frac` | 0.45 - | S3 Fig. 11 (flat top about 0.45 x the base width) | +-0.1 |
| `dome_wall` | 5 mm | est.: dome wall (S1: wall thickness 'reduced considerably' versus the casting) | +-2 mm |
| `flange_w` | 32 mm | est.: radial width of the mounting flange | +-10 mm |
| `flange_t` | 14 mm | est. | +-5 mm |
| `bolts` | 32 count | est.: flange bolt count (M10) | +-8 |
| `lox_post_od` | 6.5 mm | est.: LOX post outer diameter of a coax shear element | +-1.5 mm |
| `lox_bore` | 3.6 mm | est.: LOX post bore | +-1 mm |
| `h2_annulus_od` | 8.6 mm | est.: hydrogen sleeve bore around the post (annulus 1.05 mm) | +-1.5 mm |
| `port_d` | 42 mm | S3 Fig. 11, two ports in one side lug, each about 0.14 x the base width (est.) | +-30 % |

## What the evidence pins down

- 122 elements, one-piece IN718 (S1)
- face diameter about 223 mm: Vinci-class mass flow 40.2 kg/s (180 kN / 457 s) gives At = mdot c* / Pc = 14995 mm^2 (Dt 138 mm) and a contraction ratio of 2.6 (est.)
- the head fits the EOS M 400-4's 400 x 400 x 400 mm envelope, consistent with S1

## Still guessed

- which engine the head belongs to (S1 says only 'a future upper stage propulsion module')
- every dimension
- the internal manifold routing (S3 Fig. 10 shows radial-spoke and ring studies)
- **Plausible, not from evidence:** element layout (center plus rings of 6, 12, 18, 24, 30 and 31) and coax shear element sizes
- **Plausible, not from evidence:** a hydrogen manifold between the face and base plates crossed by the LOX posts; the LOX dome above
- **Plausible, not from evidence:** the side lug with two oxygen ports into the dome (S3 Fig. 11 shows two teardrop ports; which propellant each carries is not stated), the radial hydrogen pipe into the manifold, the 32-bolt flange

## Model and FT-1

- Bounding box 317.8 × 287.3 × 147.7 mm, volume 1842.3 cm³ (15088.7 g in IN718 by handbook density; 4919.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.103x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0759 (up axis z, height 145.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.103 (up axis z, height 145.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0655 (up axis z, height 145.0 mm)
- Fine features: smallest wall 0.109 mm at 0.103 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.372 mm at 0.103 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 36 mm-diameter, 15 mm-tall core of the face and base plates with 7 elements on the D40 plate

## Printing it on FT-1

At about 0.3 m across the head is far beyond FT-1. The useful full-size test is a 36 mm core of the face plate,
hydrogen manifold and base plate with seven elements (1.05 mm hydrogen annuli, 3.6 mm LOX bores) on the D40 plate:
it checks that the annuli print open and concentric, which is the point of the one-piece design.
