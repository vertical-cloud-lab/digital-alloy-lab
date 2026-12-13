# V-22 Osprey nacelle link and fitting assembly (titanium): reconstruction

One of four link and fitting assemblies that attach a V-22 engine nacelle to the primary wing structure; printed in titanium at NAWCAD Lakehurst, and the first safety-critical printed part to fly on a Navy aircraft (MV-22B, Patuxent River, July 29 2016) [S1][S4]. The link carries nacelle loads into the fitting, which bolts to the wing structure.

Catalog row `v22-nacelle-link-and-fitting` in [`../catalog.md`](../catalog.md). Process Powder-bed AM (process not stated), material Titanium (Ti-6Al-4V assumed). **Fidelity C**: Link redrawn from US Navy photo 160728-N-JM744-166e [S4] (public domain), which shows the finished printed link in a mechanic's hand: the large eye (55 mm), its bearing bores, the eye thickness and the web width are scaled from his thumb (about 21 mm, +-15 %). The center distance (150 mm, +-30 %) and window length depend on a foreshortening factor read from the large eye's ellipse, and the small eye is partly hidden. Nothing is stated. The fitting appears in no photo found and is a plausible clevis fitting (grade D on its own).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`v22-nacelle-link-and-fitting.step`](v22-nacelle-link-and-fitting.step), [`v22-nacelle-link-and-fitting.stl`](v22-nacelle-link-and-fitting.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NAVAIR marks first flight with 3-D printed, safety-critical parts](https://dsiac.dtic.mil/articles/navair-marks-first-flight-with-3-d-printed-safety-critical-parts) (DSIAC (reprint of US Navy article), 2016-08-02) | US-gov public domain (Navy release) | names the assembly: one of four that attach the engine nacelle to the primary wing structure; titanium; no dimensions |
| S2 | [NAWCAD members enable Osprey flight with 3D-printed parts](https://www.jbmdl.jb.mil/News/Article-Display/Article/883173/nawcad-members-enable-osprey-flight-with-3d-printed-parts/) (Joint Base McGuire-Dix-Lakehurst (US DoD), 2016) | US-gov public domain | printed at NAWCAD Lakehurst; link and fitting assembly |
| S4 | [NAVAIR marks first flight with 3-D printed, safety-critical parts (NAVAIR news page with two US Navy photos)](https://www.navair.navy.mil/node/23951) (Naval Air Systems Command, 2016-07-29) | US-gov public domain (both photos credited "U.S. Navy photo") | photo 160728-N-JM744-166e (https://navair-pub-sites.s3.amazonaws.com/160728-N-JM744-166e.jpg, 3110 x 4665 px): a NAVAIR aviation mechanic holds the printed titanium link in his right hand before fitting it to the MV-22 nacelle, July 28 2016 (caption); every link dimension here is scaled from his thumb |

Committed reference images (public domain or openly licensed only):

- [`ref-usn-160728-N-JM744-166-link-in-hand.jpg`](ref-usn-160728-N-JM744-166-link-in-hand.jpg): a NAVAIR mechanic holds the printed titanium link before installing it in the MV-22 nacelle (downsized to 1200 px) (S4; U.S. Navy photo, public domain)
- [`ref-usn-160728-N-JM744-166-crop.jpg`](ref-usn-160728-N-JM744-166-crop.jpg): full-resolution crop of the link in his hand: large eye with spherical bearing, windowed web, small eye behind the fingers (S4; U.S. Navy photo, public domain)

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S4's photo 160728-N-JM744-166e (3110 x 4665 px, US Navy, public domain) shows the printed link in a NAVAIR mechanic's
   right hand, held about 16 deg from edge-on just before installation. The large eye's polished outer face is an
   ellipse 214 px wide and 56 px deep, so lengths along the link axis appear at 0.26 of their true size.
2. Scale: the thumb is 82 px across near the nail, taken as 21 mm (adult male, +-3 mm), giving about 0.26 mm/px. The
   hand and link are at nearly the same distance from the camera.
3. Across the image (true size): large eye boss 214 px = 55 mm; bearing outer race about 165 px = 42 mm (the housing
   bore); bearing ball bore about 55 px = 14 mm; web across the rails about 140 px = 36-40 mm; window width 14 mm.
   The eye's side band is 45 px = 12 mm thick.
4. Along the link (foreshortened): eye centers 157 px apart, so about 150 mm true (+-45 mm); window 35 px tall, so
   about 35 mm. The small eye shows about 64 px of polished ring between the fingers; with perspective it is drawn
   32 mm across with a 20 mm bore.
5. The fitting appears in neither S4 photo; it is drawn as two 8 mm clevis ears straddling the large eye on an
   80 x 70 x 8 mm flange with four 9 mm bolt holes, all estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thumb` | 21 mm | reference: adult male thumb breadth near the nail (anthropometric, est.) — 82 px across in the full-resolution photo at the link, so about 0.26 mm/px (+-15 %) | +-3 mm |
| `eye1_od` | 55 mm | S4 photo 166e, scaled from the thumb (214 px across the large eye boss) | +-8 mm |
| `eye1_bore` | 42 mm | S4 photo 166e, scaled (the polished bearing outer race, about 165 px) — bore for a pressed-in spherical bearing; the bearing itself is not drawn | +-6 mm |
| `eye1_ball_bore` | 14 mm | S4 photo 166e, scaled (dark bore of the bearing ball, about 55 px) — sets the clevis pin of the fitting | +-4 mm |
| `eye_t` | 12 mm | S4 photo 166e, scaled from the side band of the large eye (45 px, eye seen about 16 deg from edge-on) | +-4 mm |
| `eye2_od` | 32 mm | S4 photo 166e, scaled; partly hidden by the index finger and thumb, perspective corrected | +-10 mm |
| `eye2_bore` | 20 mm | S4 photo 166e, est. from the visible polished ring of the small eye | +-6 mm |
| `link_cc` | 150 mm | S4 photo 166e: 157 px between eye centers, divided by the 0.26 foreshortening read from the large eye's ellipse (56/214 px) — the link points away from the camera; the least certain link number | +-45 mm |
| `web_w1` | 40 mm | S4 photo 166e, scaled across the side rails next to the large eye (about 140 px, right edge behind the thumb) | +-8 mm |
| `web_w2` | 26 mm | est.: web narrows to suit the small eye | +-8 mm |
| `web_t` | 10 mm | est.: web a little thinner than the eye bosses | +-4 mm |
| `win_l` | 35 mm | S4 photo 166e: dark window 35 px tall between the rails, divided by the 0.26 foreshortening | +-15 mm |
| `win_w` | 14 mm | S4 photo 166e, scaled between the side rails | +-5 mm |
| `fit_ear_t` | 8 mm | est.: clevis ear thickness | +-3 mm |
| `fit_gap` | 1 mm | est.: side clearance each side of the eye | +-1 mm |
| `fit_reach` | 52 mm | est.: pin center to the fitting base | +-20 mm |
| `fit_base_w` | 80 mm | est.: base flange width | +-25 mm |
| `fit_base_h` | 70 mm | est.: base flange height | +-25 mm |
| `fit_base_t` | 8 mm | est.: base flange thickness | +-3 mm |
| `bolt` | 9 mm | est.: four flange bolt holes (about 5/16 in bolts) | +-3 mm |

## What the evidence pins down

- one of four link-and-fitting assemblies attaching the V-22 engine nacelle to the wing; titanium [S1]
- the link is a two-eye link: a large eye with a pressed-in spherical bearing, a smaller eye at the far end, and a windowed web between them [S4 photo 166e]
- large eye about 55 mm across and about 12 mm thick, bearing housing about 42 mm, bearing bore about 14 mm (scaled) [S4]

## Still guessed

- center distance (+-30 %)
- small eye size (+-30 %)
- every fitting dimension
- web thickness
- **Plausible, not from evidence:** the whole fitting: two clevis ears on a four-bolt flange, all sizes
- **Plausible, not from evidence:** the small eye's bore and the web taper toward it
- **Plausible, not from evidence:** web thickness
- **Plausible, not from evidence:** which eye the fitting holds (drawn at the large eye)

## Model and FT-1

- Bounding box 226.0 × 80.0 × 70.0 mm, volume 154.4 cm³ (None g in Titanium (Ti-6Al-4V assumed) by handbook density; 412.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.157x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.157 (up axis z, height 70.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.155 (up axis y, height 80.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0898 (up axis y, height 80.0 mm)
- Fine features: none flagged
- Full-size section that fits: the large eye with 30 mm of web (55 x 40 x 12 mm, lying flat) full size on the T3 plate, or the whole link at 0.5x

## Printing it on FT-1

The link alone is about 194 x 55 x 12 mm; the assembly with the fitting about 226 x 80 x 70 mm. Lying flat, the link is only 12 mm thick, so **the large eye and the start of the web** (55 x 40 x 12 mm) fit the T3 plate full size if trimmed to 11 mm thick, and the whole link fits at 0.5x (97 x 28 x 6 mm). It checks the 6.5 mm wall around the bearing housing and the windowed web. Titanium is not an FT-1 alloy yet.
