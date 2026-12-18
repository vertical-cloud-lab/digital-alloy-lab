# Channel fastener (fuel assembly bracket) for ATRIUM 10XM BWR fuel, LPBF 316L (ORNL / Framatome, Browns Ferry Unit 2): reconstruction

Bolts the fuel channel to the upper tie plate of a BWR fuel assembly and carries the leaf spring that sets the assembly against its neighbors in the core cell (S3).

Catalog row `ornl-framatome-am-channel-fastener-browns-ferry-2` in [`../catalog.md`](../catalog.md). Process LPBF (direct metal laser melting, powder bed fusion; S9), then machining and heat treatment (S6, S9), material 316L. **Fidelity D**: No dimension is public. The shape follows one photo (S4) with no scale object; sizes are scaled from an estimated 13 mm bolt head. Only the printed body is modeled; its underside and the bolt seat are not visible in any source.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-framatome-am-channel-fastener-browns-ferry-2.step`](ornl-framatome-am-channel-fastener-browns-ferry-2.step), [`ornl-framatome-am-channel-fastener-browns-ferry-2.stl`](ornl-framatome-am-channel-fastener-browns-ferry-2.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [TVA and Framatome to load first 3D-printed fuel assembly bracket in commercial reactor](https://www.ornl.gov/?p=43479) (Oak Ridge National Laboratory, 2020-12-01) | US-gov public domain | four brackets, Browns Ferry 2, spring 2021 load, six years, digital build data |
| S2 | [TVA Installs 3D-printed Fuel Assembly Brackets in a Commercial Reactor](https://www.energy.gov/node/4811894) (US DOE Office of Nuclear Energy, 2021-08-23) | US-gov public domain | first safety-related 3D-printed components in a commercial reactor; MDF; TCR |
| S3 | [3D-printed components in service at TVA reactor](https://world-nuclear-news.org/articles/3d-printed-components-in-service-at-tva-reactor) (World Nuclear News, 2021-08-10) | copyrighted, cited only | function; castings replaced; Richland installation on ATRIUM 10XM; outage ended 22 April; photo |
| S4 | [3D printed channel fasteners for Framatome's boiling water reactor fuel assembly (image)](https://www.eurekalert.org/multimedia/781508) (EurekAlert / ORNL (credit Framatome), 2021) | CC BY 4.0 | photo of one fastener |
| S5 | [3D-printed fuel component installed at Swedish reactor](https://world-nuclear-news.org/articles/3d-printed-fuel-component-installed-at-swedish-rea) (World Nuclear News, 2022-09-21) | copyrighted, cited only | states the Browns Ferry part is a 3D-printed stainless steel channel fastener |
| S6 | [Quality Procedures for TCR Metal Core Structure Advanced Manufacturing Processes Report (ORNL/TM-2020/1736), section 4](https://info.ornl.gov/sites/publications/Files/Pub147089.pdf) (Oak Ridge National Laboratory, 2020-09) | US-gov public domain | main body section 4 only: part-specific plan TCR-AM-PLAN-001 'TCR Framatome Fuel Assembly Bracket Fabrication and Test Plan' (design, build, heat treat, machine, test, characterize, clean, inspect); job traveler with hold points; 18 qualified personnel incl. EDM/machining and heat-treatment technicians. Appendix K (the plan itself) is marked 'NOT AVAILABLE FOR VIEWING, REFERENCE ONLY' and was not used |
| S7 | [Framatome release on the Browns Ferry channel fasteners](https://www.framatome.com/medias/?p=2063) (Framatome, 2021) | copyrighted, cited only | NOT OPENED (server refused); search summary: PBF-LB on a Concept Laser M2, PIE plan from 2023 with poolside visual exams after each cycle |
| S8 | [US 5,519,746 A, Large BWR fuel channel design (background)](https://patents.google.com/patent/US5519746A/en) (General Electric Co., 1996-05-21) | US patent (public domain drawings) | background: typical BWR fuel assembly (channel) size 5.518 x 5.518 in square by 166.9 in long |
| S9 | [Framatome Additive Manufacturing Overview: Applications, Challenges and Progress (US NRC Advanced Manufacturing Technologies Workshop), ADAMS ML20342A033](https://www.nrc.gov/docs/ML2034/ML20342A033.pdf) (Framatome / US NRC, 2020-12-07) | copyrighted, cited only | channel fastener slides: design modified for direct metal laser melting (powder bed fusion); built from 316L powder on a solid base plate, then secondary machining and heat treatment; four fasteners for Browns Ferry 2, Cycle 22, three cycles; full pre-irradiation dimensional, mechanical, chemical and NDE characterization |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Drawn from the Framatome photo (S4, CC BY; not committed): a front block that carries the bolt along the length of the part, a flat base strip with a raised wedge-shaped ridge under the leaf spring, two triangular wings that flare down at the back, and a short lip under the bolt head. Proportions are scaled from the bolt head, estimated at 13 mm across. Only the printed bracket is modeled; the spring, bolt and locking cup are conventional parts.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `overall_length` | 75 mm | est.: photo [S4] shows body ~5-6x the bolt head diameter; bolt head est. ~13 mm — overall length of the printed body | +-20 |
| `overall_width` | 35 mm | est. from photo [S4] (across the rear wings) — overall width | +-10 |
| `overall_height` | 30 mm | est. from photo [S4] — overall height with the leaf spring (the spring is not modeled) | +-10 |
| `bolt_nominal_diameter` | 10 mm | est. from photo [S4] — bolt nominal diameter | +-3 |
| `typical_bwr_assembly_channel_outer_width` | 140.16 mm | S8 (5.518 in, stated as typical for BWR assemblies; not specific to this plant's fuel) — typical BWR assembly / channel outer width (context) | +-1 |
| `channel_inner_width` | 134.5 mm | est.: 140.16 mm outer [S8] minus two walls of ~2.5-3 mm — channel inner width (est., context) | +-2 |
| `bolt_hole` | 10.5 mm | est.: clearance for the 10 mm bolt — bolt bore diameter | +-0.5 |
| `front_len` | 22 mm | est.: S4 photo, front block about 1.7 bolt-head diameters long — front (bolt) block length | +-6 |
| `front_w` | 26 mm | est.: S4 photo, front block about 2 bolt-head diameters wide — front block width | +-6 |
| `front_h` | 24 mm | est.: overall height 30 mm less the spring strip and its arch — front block height | +-6 |
| `bolt_z` | 13 mm | est.: S4 photo, bolt axis a little above mid-height of the front block — bolt axis height above the base | +-3 |
| `base_w` | 22 mm | est.: S4 photo, body narrower than the front block behind it — beam base width | +-6 |
| `base_t` | 6 mm | est.: S4 photo, flat base strip — beam base thickness | +-2 |
| `ridge_w` | 10 mm | est.: S4 photo, raised ridge along the top that the spring rests on — ridge width | +-3 |
| `ridge_h_front` | 20 mm | est.: wedge-like side view (S4): ridge top falls from the front block toward the back — ridge top height at the front block | +-5 |
| `ridge_h_back` | 10 mm | est.: wedge-like side view (S4) — ridge top height at the back end | +-4 |
| `wing_x0` | 45 mm | est.: S4 photo, wings start a little past mid-length — wing start from the front face | +-8 |
| `wing_len` | 27 mm | est.: S4 photo — wing length | +-8 |
| `wing_drop` | 6 mm | est.: S4 photo, wings flare down below the base — wing tip below the base | +-3 |
| `wing_t` | 3 mm | est.: S4 photo — wing plate thickness | +-1 |
| `lip_len` | 6 mm | est.: S4 photo, step below the bolt at the front — front lip length | +-3 |
| `lip_h` | 5 mm | est.: S4 photo — front lip height | +-2 |
| `spring_groove_w` | 14 mm | est.: S4 photo, the leaf spring is about as wide as the ridge plus its edges — spring groove width on the front block | +-4 |
| `spring_groove_d` | 1.5 mm | est.: leaf spring thickness — spring groove depth | +-0.5 |

## What the evidence pins down

- an elongated, non-symmetric printed body with a flat base, a raised ridge, rear side wings and a front block that carries the bolt (S3, S4)
- a conventional bent leaf spring over the top, clamped at the front by the bolt with a locking cup (photo S4)
- 316L, built by laser powder bed fusion on a base plate, then machined and heat treated (S6, S9)
- four fasteners on ATRIUM 10XM assemblies, loaded at Browns Ferry 2 in spring 2021 (S2, S3, S9)

## Still guessed

- every size (+-30 % on length, width and height)
- bolt size and bore position
- wing and ridge shapes
- **Plausible, not from evidence:** the underside, the length of the bolt bore and the front lip
- **Plausible, not from evidence:** rear wings drawn as flat triangular side plates
- **Plausible, not from evidence:** the ridge drawn as a straight wedge from the front block to the back

## Model and FT-1

- Bounding box 81.0 × 35.0 × 30.0 mm, volume 26.0 cm³ (206.4 g in 316L by handbook density; 69.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.429x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.367 (up axis z, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.429 (up axis z, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.255 (up axis y, height 35.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole part fits FT-1 only at reduced scale; a full-size front block with the bolt bore (22 x 26 x 24 mm) fits D40 standing on its base

## Printing it on FT-1

The bracket is about 81 x 35 x 30 mm: it fits T3 lying on its side at about 0.37 scale, or full size as a front-block section on D40. Print it standing on the flat base; the bolt bore is then a horizontal hole, best printed drop-shaped or undersize and machined afterwards (the real part was built up from a solid base plate, then machined and heat treated, S6, S9).
