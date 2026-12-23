# Cranfield WAAM titanium wing spar demonstrator (1.2 m, BAE Systems design, 2014): reconstruction

A wing-spar section designed by BAE Systems engineers and built in titanium by Cranfield University's wire + arc additive manufacturing in 37 hours (2014): one of the WAAMMat program's demonstrators of large structural parts deposited as walls on a plate; a research demonstration, not flown (S1, S5).

Catalog row `cranfield-waam-wing-spar-demonstrators` in [`../catalog.md`](../catalog.md). Process WAAM (wire + arc DED), material Ti-6Al-4V. **Fidelity C**: the outline (straight lower flange, wavy upper flange tapering from about 160 to 105 mm deep, six stiffeners) is scaled from a face-on photo of the spar on its substrate plate (S5) using the stated 1.2 m length; the wall standoff (45 mm) and the 8 mm web left from the plate are estimates, chosen so the mass comes near the quoted 17 kg (S4).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`cranfield-waam-wing-spar-demonstrators.step`](cranfield-waam-wing-spar-demonstrators.step), [`cranfield-waam-wing-spar-demonstrators.stl`](cranfield-waam-wing-spar-demonstrators.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [WAAMMat](https://www.cranfield.ac.uk/case-studies/waammat) (Cranfield University, unknown) | copyrighted, cited only | stated lengths: 1.2 m titanium and over 2.5 m aluminum demonstrators |
| S2 | [Wire + Arc Additive Manufacturing (review)](https://doi.org/10.1179/1743284715Y.0000000073) (Materials Science and Technology 32(7):641-647 (Cranfield University), 2016) | CC BY 4.0 (not reached: publisher, CORE and Cranfield's repository refused the runner) | 1.2 m, about 20 kg Ti-6Al-4V wing spar (via search summary, unverified) |
| S4 | [Directed energy deposition (DED) process: state of the art](https://doi.org/10.1007/s40684-020-00302-7) (International Journal of Precision Engineering and Manufacturing-Green Technology, 2021) | copyrighted, cited only | Ti-6Al-4V wing spar about 1.2 x 0.2 m and about 17 kg (as quoted in the catalog row; not reread here) |
| S5 | [Research at Cranfield yields large scale 3D printing metal process](https://3dprintingindustry.com/news/research-cranfield-yields-large-scale-3d-printing-metal-process-21754/) (3D Printing Industry, 2014-01-02) | copyrighted, cited only | text: 1.2 m titanium spar section designed by BAE Systems engineers, WAAM, built in 37 hours; photo (492 x 277 px) of the spar face-on on its substrate plate, from which the outline is scaled |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S5's photo shows the spar face-on on its substrate plate. Its length, 466 px, is the stated 1.2 m (S1, S5), so
   2.58 mm/px.
2. Read off the photo: a straight lower flange; an upper flange whose top edge sits 63 px (162 mm) above the lower
   flange's bottom at one end, waves, and falls to 41 px (106 mm) at the other end; flanges about 8 px (21 mm)
   wide; six stiffeners about 6 px (15 mm) wide.
3. The walls are drawn 45 mm proud of an 8 mm web left from the plate, both estimates; the model then weighs about
   the 17 kg quoted in S4.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 1200 mm | S1, S5 (stated 1.2 m); 466 px in S5's photo — sets the photo scale, 2.58 mm/px | +-30 mm |
| `h_left` | 162.2 mm | S5 photo, 63 px from the lower flange's bottom to the upper flange's top at the left end — S4 quotes about 0.2 m for the overall size (plate included, est.) | +-10 mm |
| `h_right` | 105.6 mm | S5 photo, 41 px at the right end (the spar tapers) | +-10 mm |
| `flange_w` | 21 mm | S5 photo, flanges about 8 px wide as deposited | +-40 % |
| `stiff_w` | 15 mm | S5 photo, stiffeners about 6 px wide | +-40 % |
| `n_stiff` | 6 count | S5 photo | exact |
| `standoff` | 45 mm | est.: wall height off the plate, chosen so the mass comes near S4's 17 kg | +-15 mm |
| `web_t` | 8 mm | est.: the substrate plate kept as the web | +-4 mm |
| `top_profile` | [(0.0, 162.2), (95.3, 164.8), (224.0, 157.1), (424.9, 131.3), (625.8, 144.2), (867.8, 131.3), (1022.3, 105.6), (1200.0, 105.6)] mm | S5 photo, upper flange top edge at 8 stations (x, z mm) | +-8 mm |
| `model_mass` | 17.8 kg | model volume x 4.43 g/cm3 — S4 quotes about 17 kg, S2 (unverified) about 20 kg | +-30 % |

## What the evidence pins down

- 1.2 m length (stated)
- the outline in the plane of the plate: a straight lower flange, an upper flange that waves and tapers from about 160 mm deep at one end to about 105 mm at the other, and six stiffeners (S5 photo, +-10 mm)
- built as walls on a plate, in 37 hours, to a BAE Systems design (S5)

## Still guessed

- wall standoff and web thickness
- the machined final section
- flange widths (+-40 %)
- **Plausible, not from evidence:** the web: the substrate plate kept between the flanges, 8 mm thick
- **Plausible, not from evidence:** 45 mm standoff of the deposited walls off the plate
- **Plausible, not from evidence:** square-ended stiffeners (the photo shows flared T ends)
- **Plausible, not from evidence:** the over-2.5 m aluminum demonstrator is not drawn

## Model and FT-1

- Bounding box 1200.0 × 53.0 × 164.9 mm, volume 4018.8 cm³ (17803.4 g in Ti-6Al-4V by handbook density; 10730.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0916x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0916 (up axis y, height 53.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0298 (up axis z, height 164.94 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0173 (up axis z, height 164.94 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm-tall slice of the spar's cross section at one stiffener (web, both flanges, about 165 x 53 mm) cut to 104 mm, or one flange with the web, on the T3 plate

## Printing it on FT-1

At 1.2 m the spar is 11x the T3 plate's length. Print a full-size slice through a flange and the web (21 mm wall on
an 8 mm web, 11 mm tall) on the T3 plate, or the whole outline at 0.09x lying flat (walls under 2 mm). WAAM walls
are machined after deposition, so an LPBF print only stands in for the geometry.
