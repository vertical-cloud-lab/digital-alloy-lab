# Integrated 18-element Ku-band multibeam feed cluster (horns, side-coupled OMTs, routing) in one LPBF build: reconstruction

Feed cluster of a space-borne multibeam reflector antenna: each of the 18 horns illuminates the reflector to form one spot beam, its orthomode transducer separates two polarizations, and the waveguide routing brings the 36 ports to the back face for the payload; printing all of it as one aluminum part removes flanges and bolts and cuts mass by nearly 90 % (S1).

Catalog row `lpbf-18-element-ku-band-feed-cluster` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity D**: the envelope (191 x 392 x 305 mm) and mass (about 2,270 g) are stated (S1), but the layout is not known here: an 18-feed 3 x 6 grid fills the stated face exactly, so it is drawn with plausible horns, OMTs and straight routing.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`lpbf-18-element-ku-band-feed-cluster.step`](lpbf-18-element-ku-band-feed-cluster.step), [`lpbf-18-element-ku-band-feed-cluster.stl`](lpbf-18-element-ku-band-feed-cluster.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [How 3-D printing is changing RF/microwave components](https://doi.org/10.1109/jmw.2023.3250343) (IEEE Journal of Microwaves, 2023) | CC BY 4.0 journal (figure not retrieved; cited only) | Fig. 18: 18-element Ku-band feed cluster, 191 x 392 x 305 mm, about 2,270 g, nearly 90 % lighter than machined (row data; the PDF refused the runner) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Envelope and mass from S1 (row data; the paper's Fig. 18 was not reachable).
2. 18 feeds on a 3 x 6 grid fill the 191 x 392 mm face at 63.7 x 65.3 mm pitch, so that layout is drawn; horn
   apertures 58 mm, length 130 mm, 18 mm circular throats (TE11 cutoff 9.8 GHz).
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
| `horn_len` | 130 mm | est.: smooth-wall horn length | +-30 |
| `throat_dia` | 18 mm | est.: circular waveguide carrying the Ku-band TE11 mode (cutoff 9.8 GHz) | +-1.5 |
| `omt_len` | 60 mm | est.: side-coupled OMT section | +-15 |
| `wg_a` | 19.05 mm | standard WR-75 (10-15 GHz), chosen from the band | +-0 |
| `wg_b` | 9.525 mm | standard WR-75 | +-0 |
| `wall` | 1 mm | est.: printed aluminum waveguide wall, set so the model's mass comes near the stated 2,270 g | +-0.5 |
| `plate_t` | 2 mm | est.: aperture and back plates | +-1 |

## What the evidence pins down

- envelope 191 x 392 x 305 mm and about 2,270 g, nearly 90 % lighter than a machined equivalent (S1)
- horns, side-coupling OMTs and waveguide routing printed as one part in an aluminum alloy (S1)
- a 3 x 6 grid at 65.3 x 63.7 mm pitch matches the 392 x 191 mm face

## Still guessed

- the real feed arrangement (could be hexagonal or staggered)
- horn type and size
- OMT type, the routing paths and port positions
- wall thickness
- **Plausible, not from evidence:** 3 x 6 grid
- **Plausible, not from evidence:** smooth-wall conical horns 58 mm across
- **Plausible, not from evidence:** side-coupled OMTs with one side arm and one in-line port each
- **Plausible, not from evidence:** straight WR-75 routing to a back plate
- **Plausible, not from evidence:** corner posts

## Model and FT-1

- Bounding box 392.0 × 191.0 × 305.2 mm, volume 884.2 cm³ (2360.9 g in AlSi10Mg by handbook density; 2360.9 g in AlSi10Mg), valid solid: True.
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
