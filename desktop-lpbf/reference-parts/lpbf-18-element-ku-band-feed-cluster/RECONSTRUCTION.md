# Integrated 18-element Ku-band multibeam feed cluster (spline horns, side-coupling OMTs, routing) in one LPBF build: reconstruction

Feed cluster demonstrator (Airbus Defence and Space, EuCAP 2019) for a single-feed-per-beam multibeam antenna: a 40-beam European Ku-band coverage from three reflectors (S1). Each of the 18 spline horns illuminates its reflector to form one spot beam, its side-coupling orthomode transducer separates Tx and Rx polarizations, and the waveguide routing brings the ports to the test interface; printing all of it as one aluminum part removes flanges and bolts and cuts mass by almost 90 % (S1).

Catalog row `lpbf-18-element-ku-band-feed-cluster` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity D**: stated (S1): the envelope 191 x 392 x 305 mm, the mass (about 2270 g), the element count (18) and each element's topology (spline-profile horn, side-coupling OMT, waveguide routing). Estimated: the layout (an 18-feed 3 x 6 grid fills the stated face exactly), horn size and profile, OMT and routing geometry. The photo (S1 Fig. 18(a), (c) Airbus DS) was not available to scale from, so grade D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`lpbf-18-element-ku-band-feed-cluster.step`](lpbf-18-element-ku-band-feed-cluster.step), [`lpbf-18-element-ku-band-feed-cluster.stl`](lpbf-18-element-ku-band-feed-cluster.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [How 3D-Printing Is Changing RF Front-End Design for Space Applications (Peverini, Lumia, Addamo, Virone, Fonseca)](https://doi.org/10.1109/JMW.2023.3250343) (IEEE Journal of Microwaves 3(2), 2023) | CC BY 4.0 article text; its Fig. 18 is credited (c) 2019 Airbus Defence and Space, so not reused (cited only) | Sec. IV-C and Fig. 18 (page text read through the lab network 2026-12-13): eighteen Ku-band Tx/Rx feed chains, each a spline-profile horn, a side-coupling OMT and waveguide routing to the test interface, one LPBF aluminum-alloy part; 191 mm x 392 mm x 305 mm; about 2270 g, almost 90 % lighter than machining; 40-beam European coverage from a three-reflector single-feed-per-beam antenna |
| S2 | [Ku-band SFB-cluster manufactured by additive manufacturing techniques (Kilian et al.)](https://ieeexplore.ieee.org/search/searchresult.jsp?queryText=Ku-band%20SFB-cluster%20manufactured%20by%20additive%20manufacturing%20techniques) (Proc. 13th European Conference on Antennas and Propagation (EuCAP 2019), Airbus Defence and Space, 2019) | copyrighted, cited only (S1 ref. [82]; original not retrieved) | original report of the cluster (S1 ref. [82]); URL is an IEEE Xplore title search |
| S3 | [Multiple spot beam reflector antenna for high throughput satellites using additive manufacturing technology (Sommer et al.)](https://ieeexplore.ieee.org/search/searchresult.jsp?queryText=Multiple%20spot%20beam%20reflector%20antenna%20for%20high%20throughput%20satellites%20using%20additive%20manufacturing%20technology) (Proc. EuCAP 2019, Airbus Defence and Space, 2019) | copyrighted, cited only (S1 ref. [81]; original not retrieved) | the antenna the cluster serves (S1 ref. [81]); URL is an IEEE Xplore title search |
| S4 | [Ku-band sidearm orthomode transducer manufactured by additive layer manufacturing (Szymkiewicz, Konkel, Hartwanger, Schneider)](https://doi.org/10.1109/EuCAP.2016.7481434) (EuCAP 2016, Airbus Defence and Space, 2016) | copyrighted, cited only | the same group's printed Ku-band side-arm OMT, the OMT type drawn here (topology only) |
| S5 | [Additive manufacturing of RF components for multiple beam antennas (abstract, ESA 5B.121 ADMAC)](https://indico.esa.int/event/236/contributions/2237/) (Airbus Defence and Space at an ESA/ESTEC workshop (indico), 2018-10) | copyrighted, cited only | context: single-feed-per-beam horn clusters for VHTS; Airbus designed, printed and measured feed chains including network and horn under ESA's ADMAC activity |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Envelope, mass, element count and element topology from S1's text (read through the lab network on 2026-12-13;
   its Fig. 18(a) photo is (c) 2019 Airbus DS and its sources S2 and S3 are paywalled EuCAP papers, none retrieved).
2. 18 feeds on a 3 x 6 grid fill the 191 x 392 mm face at 63.7 x 65.3 mm pitch, so that layout is drawn; spline
   horns (type from S1) with an S-shaped sine-squared profile, apertures 58 mm, length 130 mm, 18 mm circular throats
   (TE11 cutoff 9.8 GHz).
3. WR-75 (from the band) side-coupled OMTs and straight routing to a back plate; 1.0 mm walls and 2 mm plates,
   chosen so the model weighs close to the stated 2,270 g in AlSi10Mg. All plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `env_w` | 191 mm | S1 (stated envelope) | +-1 |
| `env_l` | 392 mm | S1 (stated envelope) | +-1 |
| `env_h` | 305 mm | S1 (stated envelope) | +-1 |
| `mass` | 2270 g | S1 (stated, about) | +-5 % |
| `grid` | 18 count | plausible: 3 x 6 grid; at a 63.7 mm pitch it fills the stated 191 x 392 mm face exactly (191/3 = 63.7, 392/6 = 65.3) | unknown |
| `pitch_x` | 65.3 mm | derived: 392 mm / 6 | +-2 |
| `pitch_y` | 63.7 mm | derived: 191 mm / 3 | +-2 |
| `horn_aperture` | 58 mm | est.: aperture inner diameter just inside the pitch (about 2.2 wavelengths at 11.7 GHz) | +-5 |
| `horn_len` | 130 mm | est.: spline-profile horn length (S1 states the profile type, not its size) | +-30 |
| `spline_a` | 0.75 - | est.: weight of the sine-squared term in the spline profile r(u) = Rt + (Ra - Rt) * ((1 - a) u + a sin^2(pi u / 2)); gives the S-shaped flare typical of spline horns | unknown |
| `throat_dia` | 18 mm | est.: circular waveguide carrying the Ku-band TE11 mode (cutoff 9.8 GHz) | +-1.5 |
| `omt_len` | 60 mm | est.: side-coupled OMT section | +-15 |
| `wg_a` | 19.05 mm | standard WR-75 (10-15 GHz), chosen from the band | +-0 |
| `wg_b` | 9.525 mm | standard WR-75 | +-0 |
| `wall` | 1 mm | est.: printed aluminum waveguide wall, set so the model's mass comes near the stated 2,270 g | +-0.5 |
| `plate_t` | 2 mm | est.: aperture and back plates | +-1 |

## What the evidence pins down

- envelope 191 x 392 x 305 mm and about 2270 g, almost 90 % lighter than a machined equivalent (S1)
- 18 Ku-band Tx/Rx feed chains, each a spline-profile horn, a side-coupling OMT and waveguide routing to the measurement interface, printed as one LPBF part in an aluminum alloy (S1, citing S2 and S3)
- 18 elements were printed because that size fits the printer's build volume; the antenna it demonstrates is a 40-beam European coverage from a three-reflector single-feed-per-beam antenna (S1)
- a 3 x 6 grid at 65.3 x 63.7 mm pitch matches the 392 x 191 mm face

## Still guessed

- the real feed arrangement (could be hexagonal or staggered)
- horn type and size
- OMT type, the routing paths and port positions
- wall thickness
- **Plausible, not from evidence:** 3 x 6 grid
- **Plausible, not from evidence:** spline horns 58 mm across and 130 mm long with an S-shaped profile (the type is stated, the size and profile are not)
- **Plausible, not from evidence:** side-coupled OMTs with one side arm and one in-line port each (type stated, geometry not)
- **Plausible, not from evidence:** straight WR-75 routing to a back plate
- **Plausible, not from evidence:** corner posts

## Model and FT-1

- Bounding box 392.0 × 191.0 × 305.0 mm, volume 883.6 cm³ (2359.1 g in AlSi10Mg by handbook density; 2359.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0721x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0576 (up axis y, height 191.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0721 (up axis y, height 191.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0477 (up axis z, height 305.0 mm)
- Fine features: smallest wall 0.0721 mm at 0.0721 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.687 mm at 0.0721 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: one horn's throat-to-OMT junction (about 40 mm tall, 25 mm across) cut 11 mm tall on the T3 plate, or a 60 mm WR-75 bend

## Printing it on FT-1

At 392 x 305 x 191 mm the cluster is about 0.04x on FT-1, which is meaningless for RF. Print full-size RF details:
a WR-75 straight or bend section (22 x 12.5 mm outside) on the T3 plate lying flat, or an OMT junction cut to 11 mm,
to check internal surface roughness and the 1.0 mm walls. AlSi10Mg is FT-1-compatible.
