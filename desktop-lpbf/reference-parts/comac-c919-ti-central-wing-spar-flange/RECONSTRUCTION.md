# COMAC C919 central wing spar flange (3.07 m titanium spar cap, laser additive manufacturing, NPU/BLT, 2012): reconstruction

A flange (cap) of a spar in the C919's center wing box, the structure that carries wing bending through the fuselage. It was printed in titanium by Northwestern Polytechnical University's laser additive manufacturing team and the company it spun out (BLT) because no domestic forging of that size was available; it passed COMAC's performance tests in 2012 and was used on the first design-verification aircraft in 2013 (S1).

Catalog row `comac-c919-ti-central-wing-spar-flange` in [`../catalog.md`](../catalog.md). Process DED-powder (laser solid forming, est.), material Ti-6Al-4V. **Fidelity D**: only the length (3.07 m) and mass (196 kg) are public (S1); the T cross-section is an estimate whose area is set by the mass, so the envelope and mass are right but the section shape is not evidence-based.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`comac-c919-ti-central-wing-spar-flange.step`](comac-c919-ti-central-wing-spar-flange.step), [`comac-c919-ti-central-wing-spar-flange.stl`](comac-c919-ti-central-wing-spar-flange.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D printing a 3.07 m C919 central wing spar flange (in Chinese)](https://m.huanqiu.com/article/9CaKrnKhf7P) (Huanqiu (Global Times Chinese edition), 2019-01-21) | copyrighted, cited only | length 3.07 m, mass 196 kg, titanium alloy, printed 22 January 2012, COMAC tests 2012, verification aircraft 2013 |
| S2 | [Going large on 3D printed aerospace parts](https://3dprintingindustry.com/news/going-large-on-3d-printed-aerospace-parts-4791/) (3D Printing Industry, 2013-01-24) | copyrighted, cited only | about 3 m titanium central wing spar from NPU's in-house laser additive manufacturing systems |
| S3 | [Printed Airplane Parts](https://avweb.com/news/printed-airplane-parts/) (AVweb, 2013) | copyrighted, cited only | reports 5 m (conflicts with S1 and S2; not used) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Length 3,070 mm and mass 196 kg are stated in S1 (S2 rounds the length to 3 m; S3's 5 m is treated as an error).
2. With Ti-6Al-4V (4.43 g/cm3) the mass gives a mean cross-section of about 14,400 mm2 over the length.
3. The section is drawn as a T: a 180 x 40 mm flange plus a 48 mm vertical leg whose height closes the area
   (about 150 mm). These proportions are estimates for a near-net spar cap, not read from any figure.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 3070 mm | S1 (stated, 3.07 m) | +-5 mm (rounded to 10 mm in S1) |
| `mass` | 196 kg | S1 (stated) | +-0.5 kg |
| `area` | 14411.7 mm2 | derived: S1 mass / (Ti-6Al-4V density 4.43 g/cm3 x S1 length) — mean cross-section of the near-net part | +-5 % (alloy assumed) |
| `flange_w` | 180 mm | est.: a center-wing spar cap flange width, chosen with the web to match the derived area | +-40 mm |
| `flange_t` | 40 mm | est.: near-net (pre-machining) flange thickness | +-10 mm |
| `web_t` | 48 mm | est.: near-net vertical leg (web attachment) thickness | +-12 mm |
| `web_h` | 150.2 mm | derived: (area - flange_w x flange_t) / web_t | +-30 % |

## What the evidence pins down

- overall length 3,070 mm and the mean cross-section area (about 14,400 mm2) from the stated mass

## Still guessed

- section shape and proportions
- taper, joggles, end fittings and fastener lands
- how much machining stock the as-printed part carries
- **Plausible, not from evidence:** the T-shaped cross-section (a flange plus a vertical leg for the spar web), constant along the length
- **Plausible, not from evidence:** Ti-6Al-4V: S1 says titanium alloy only
- **Plausible, not from evidence:** a straight part: real spar caps taper and kink with the wing box

## Model and FT-1

- Bounding box 3070.0 × 180.0 × 190.2 mm, volume 44243.8 cm³ (196000.0 g in Ti-6Al-4V by handbook density; 118130.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0369x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0369 (up axis z, height 190.24 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0116 (up axis z, height 190.24 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0068 (up axis z, height 190.24 mm)
- Fine features: none flagged
- Full-size section that fits: a 0.25x slice of the T cross-section (45 x 47 mm, 11 mm thick) on the T3 plate

## Printing it on FT-1

At 3.07 m the part is about 28x longer than the T3 plate, so only a scale model (0.035x, about 108 x 6 x 7 mm) or a
slice fits. A 0.25x slice of the T section (45 x 47 mm, 11 mm tall) on the T3 plate shows the section; at full
size even one cross-section (180 x 190 mm) is larger than any FT-1 bed. The real part is laser-DED titanium, so an
AlSi10Mg print is a shape check only.
