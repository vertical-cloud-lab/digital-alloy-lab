# DMLS Ti-6Al-4V planar twice-folded front mass of a miniature ultrasonic bone cutter (Cleary et al. 2021): reconstruction

The front mass of a pencil-sized ultrasonic bone cutter for minimally invasive and robot-held surgery. The piezo stack drives it at about 20 kHz; folding the acoustic path into the flat slotted plate lets a 55 mm device work at a low frequency (more power for its size) and still deliver a large amplitude at the chisel. The DMLS version matched the machined one's gain (11.09 against 11.41) but had a lower Q, and it cracked at the curved surfaces of the 0.5 mm gaps after high-excitation runs (S1).

Catalog row `glasgow-dmls-ti64-planar-twice-folded-ultrasonic-bone-cutter` in [`../catalog.md`](../catalog.md). Process DMLS (LPBF), EOS M280, material Ti-6Al-4V. **Fidelity C**: S1 states the device's envelope (10 mm diameter, 55 mm long), the front mass's length (26.5 mm), the 0.5 mm gaps between the pillars and the ring sizes, and its Fig. 4 photo shows the layout: a round flange, a flat plate cut by nested slots into folded pillars, and a chisel blade out of the central pillar. The flange, plate and blade lengths are scaled from that photo using the four 2 mm rings; the plate's thickness and the pillar widths are estimates: C.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`glasgow-dmls-ti64-planar-twice-folded-ultrasonic-bone-cutter.step`](glasgow-dmls-ti64-planar-twice-folded-ultrasonic-bone-cutter.step), [`glasgow-dmls-ti64-planar-twice-folded-ultrasonic-bone-cutter.stl`](glasgow-dmls-ti64-planar-twice-folded-ultrasonic-bone-cutter.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Incorporating direct metal laser sintered complex shaped Ti-6Al-4V components in ultrasonic surgical devices](https://eprints.gla.ac.uk/245439/2/245439.pdf) (J Acoust Soc Am 150(3):2163-2173 (Cleary R, Li X, Lucas M), DOI 10.1121/10.0006379, 2021-09) | CC BY 4.0 | Fig. 4 photos of MA and DMLS folded devices; Fig. 8 surface; Fig. 11 cracks; Tables II-III. Text: a cutting device 10 mm in diameter and 55 mm long; four 10 mm x 2 mm PIC-181 rings; back and front masses 19.5 and 26.5 mm long; 0.5 mm gaps between the pillars of the planar, twice-folded front mass; the central pillar tapers to a chisel-shaped tip; DMLS on an EOS M280 (Protolabs, UK), axial build direction, 30 um layers; L1 mode close to 20 kHz; the DMLS front mass cracked at the curved gap surfaces |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the envelope (10 mm by 55 mm), the front mass's length (26.5 mm), the 0.5 mm gaps and the four 10 mm x
   2 mm rings. Its Fig. 4 shows the machined and DMLS devices side by side.
2. Scaled from Fig. 4 with the 9 mm ring stack: a 4 mm round flange, a 13 mm slotted plate and a blade running to the
   26.5 mm length.
3. The plate (9 x 4 mm, inside the 10 mm circle) is cut into an outer, a middle and a central pillar each side of the
   center line: outer and middle 1.0 mm wide, central 3.0 mm, with 0.5 mm gaps. A C-shaped gap frees the rear
   cross-member from the flange, so the path runs forward along the outer pillars, back along the middle ones and
   forward along the central pillar (twice folded).
4. The central pillar tapers over 2 mm to a 1.5 mm blade that ends in a 2.5 mm single bevel with a 0.2 mm edge.
5. A 2.5 mm tapped hole (M3, estimated) takes the pre-stress bolt.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `env_dia` | 10 mm | S1 (stated): a cutting device of 10 mm in diameter | exact |
| `front_len` | 26.5 mm | S1 (stated): front mass 26.5 mm long | +-0.2 mm |
| `gap` | 0.5 mm | S1 (stated): 0.5 mm gaps between the pillars | +-0.05 mm |
| `flange_len` | 4 mm | S1 fig. 4 (scaled from the four 2 mm rings): round flange between the stack and the plate | +-1 mm |
| `plate_len` | 13 mm | S1 fig. 4 (scaled): slotted plate length | +-2 mm |
| `plate_w` | 9 mm | est.: plate width, kept inside the 10 mm envelope with its thickness (S1 fig. 4 shows it about as wide as the flange) | +-0.5 mm |
| `plate_t` | 4 mm | est.: plate thickness (S1 fig. 4: a thick flat plate); 9 x 4 mm fits the 10 mm circle | +-1 mm |
| `outer_w` | 1 mm | est.: outer and middle pillar width (five pillars and four 0.5 mm gaps across 9 mm) | +-0.3 mm |
| `central_w` | 3 mm | S1 fig. 4 (scaled): the central pillar is about as wide as the blade it becomes | +-0.7 mm |
| `cross_len` | 1.5 mm | est.: length of the cross-members joining the pillars at each fold | +-0.5 mm |
| `blade_t` | 1.5 mm | est.: blade thickness (S1 fig. 4: much thinner than the plate) | +-0.5 mm |
| `taper_len` | 2 mm | est.: the central pillar tapers from the plate's thickness to the blade's over 2 mm | +-1 mm |
| `bevel_len` | 2.5 mm | est.: chisel bevel length at the tip | +-1 mm |
| `edge_t` | 0.2 mm | est.: thickness left at the chisel's edge | +-0.1 mm |
| `bolt_hole` | 2.5 mm | est.: tapped hole for an M3 pre-stress bolt (M3 tap drill); bolt size not stated for this device (the needle used M5 with 20 mm rings) | +-0.5 mm |
| `bolt_depth` | 3.5 mm | est.: depth of the tapped hole, kept inside the flange | +-1 mm |

## What the evidence pins down

- the 10 mm x 55 mm device and the 26.5 mm front mass (S1)
- 0.5 mm gaps between the pillars, the feature that cracked in the DMLS part (S1)
- the layout: flange, slotted plate, chisel blade from the central pillar (S1 fig. 4)

## Still guessed

- the plate's thickness and the pillars' widths
- the exact slot path at the folds and its corner radii (the cracks started at the curved gap surfaces)
- the blade's thickness and bevel
- the bolt size
- **Plausible, not from evidence:** five pillars (outer, middle, central) with the 0.5 mm gaps between them, joined at the two folds by 1.5 mm cross-members
- **Plausible, not from evidence:** a 9 x 4 mm plate inside the 10 mm envelope
- **Plausible, not from evidence:** a single-bevel chisel with a 0.2 mm edge
- **Plausible, not from evidence:** an M3 tapped hole for the pre-stress bolt

## Model and FT-1

- Bounding box 26.5 × 10.0 × 10.0 mm, volume 0.7 cm³ (3.1 g in Ti-6Al-4V by handbook density; 1.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis y, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.3 (up axis y, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.757 (up axis y, height 10.0 mm)
- Fine features: smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole front mass (26.5 x 10 x 10 mm) at full size on the T3 plate, lying on its side; or the slotted plate alone on the D25 sleeve, standing as built (axial)

## Printing it on FT-1

The whole front mass fits FT-1's T3 plate at full size. S1 built it axially (standing up) in 30 um layers; on FT-1 it
is 26.5 mm tall standing, so it has to lie on its side on T3 or be cut down to the plate for D40 or D25. The 0.5 mm
gaps are at FT-1's limit for open channels, and the 1.0 mm pillars are slender, which is the point: the printed part
cracked at the gaps' curved surfaces, so the as-built gap surface is what a test should look at.
