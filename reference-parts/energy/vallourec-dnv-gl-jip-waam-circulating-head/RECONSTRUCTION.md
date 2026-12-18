# Vallourec WAAM circulating head, DNV GL AM JIP demonstrator (about 1.2 m, tested to 9,000 psi): reconstruction

Rig-floor circulating head: a surface well-construction tool that screws into the top of a casing string so that drilling fluid can be pumped through it while the casing is run (tool type; S1 names the part only). Made as a full-scale WAAM demonstrator for the DNV GL joint industry project that wrote the AM guideline (S1).

Catalog row `vallourec-dnv-gl-jip-waam-circulating-head` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), machined, material Steel (grade not stated). **Fidelity C**: The outer profile (collar, shoulder, slender body, cone and large body) is measured from the paper's one photo of the whole part, side on (S1, Fig. 11), and scaled to the stated length of about 1.2 m, taken over the photographed length with both thread protectors on. The threaded ends under the protectors and the bores are not visible and are plausible; the alloy is the paper's high-strength low-alloy steel only by inference.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`vallourec-dnv-gl-jip-waam-circulating-head.step`](vallourec-dnv-gl-jip-waam-circulating-head.step), [`vallourec-dnv-gl-jip-waam-circulating-head.stl`](vallourec-dnv-gl-jip-waam-circulating-head.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Evaluation of high strength low alloy carbon steel produced with wire arc additive manufacturing technology and its possible application in the oil and gas sector](https://www.vallourec.com/app/uploads/sites/2/2023/11/CBMADi_Vallourec_article.pdf) (Vallourec Research Centers (France and Brazil) and Vallourec Tubes France, I Brazilian Conference on Additive Manufacturing (I CBMAdi), 2020) | copyrighted, cited only | Sec. 5 and Fig. 11: a circulating head produced by WAAM during the development of the DNV GL guideline (ref. [2], DNVGL-ST-B203, May 2020), manufacturing and tests led by Vallourec, 'length about 1.2 meters', successfully tested up to 9,000 psi internal pressure, made to raise WAAM's technology readiness level; the photo (1386 x 363 px) shows the whole part side on, painted, with thread protectors on both ends, and is read here for its proportions. Sec. 2.4: the study's WAAM components were tubular, 4 to 14 in OD, walls 15 to 80 mm; Table 4: typical O&G accessory requirements (yield 125 to 140 ksi); the paper studies high-strength low-alloy carbon steel (forged SAE 4140-like parts are the conventional route) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's Fig. 11 shows the whole part side on, painted, with a thread protector on each end. Its outline was read in
   pixels along the axis, and the stated length of about 1.2 m was set over the photographed length (1,255 px, both
   protectors included), 0.956 mm per px.
2. The revolved profile: a 107 mm collar 96 mm long at the small end, a 38 mm conical shoulder, an 83 mm slender body
   541 mm long, a 63 mm cone (about 40 deg half angle) and a 190 mm large body 149 mm long.
3. The ends under the protectors are not visible: a 98 mm threaded small end 60 mm long and a 150 mm threaded pin that
   tapers from 190 to 180 mm stand in for them, with annular saw-teeth for threads. A 50 mm bore runs through the small
   end and slender body and opens to 150 mm in the large body and pin.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length_seen` | 1200 mm | S1 (stated: about 1.2 m); taken over the whole photographed length, both protectors included (1,255 px), since the thread ends under them are hidden | +-5 % |
| `top_cap_len` | 88.9 mm | S1 Fig. 11: small-end protector, 93 px (its rounded, notched end and rim are visible) | +-3 |
| `collar_od` | 107.1 mm | S1 Fig. 11: 112 px | +-5 % |
| `collar_len` | 95.6 mm | S1 Fig. 11: 100 px from the protector rim to the start of the shoulder | +-5 % |
| `shoulder_len` | 38.2 mm | S1 Fig. 11: 40 px, a lit conical shoulder from the collar down to the slender body | +-10 % |
| `neck_od` | 83.2 mm | S1 Fig. 11: 86 to 88 px along the slender body | +-5 % |
| `neck_len` | 541.2 mm | S1 Fig. 11: 566 px | +-5 % |
| `cone_len` | 63.1 mm | S1 Fig. 11: 66 px (a steep cone, about 40 deg half angle) | +-10 % |
| `body_od` | 190.3 mm | S1 Fig. 11: 199 px; close to 7 5/8 in casing (193.7 mm), a check, not used for the scale | +-5 % |
| `body_len` | 149.2 mm | S1 Fig. 11: 156 px, from the cone to the large-end protector | +-5 % |
| `bottom_cap_od` | 212.3 mm | S1 Fig. 11: 222 px (protector, not modeled) | +-5 % |
| `bottom_cap_len` | 223.7 mm | S1 Fig. 11: 234 px (protector, not modeled) | +-5 % |
| `pin_len` | 150 mm | plausible: threaded pin under the large-end protector (casing-size thread, not visible) | +-40 |
| `pin_od_nose` | 180 mm | plausible: pin taper from the body OD at the thread run-out | +-8 |
| `top_pin_len` | 60 mm | plausible: threaded end under the small-end protector (not visible) | +-20 |
| `top_pin_od` | 98 mm | plausible: under the 115 mm protector | +-8 |
| `bore_small` | 50 mm | plausible: through bore of the small end and the slender body (not visible) | +-15 |
| `bore_large` | 150 mm | plausible: bore of the large body and pin, about a 20 mm wall (not visible) | +-20 |
| `thread_pitch` | 5.08 mm | plausible: 5 threads per inch, drawn as annular saw-teeth | +-1 |
| `thread_depth` | 1.6 mm | plausible | +-0.5 |

## What the evidence pins down

- a full-scale circulating head made by WAAM during the DNV GL guideline JIP, manufacturing and tests led by Vallourec (S1)
- about 1.2 m long, tested to 9,000 psi internal pressure (S1)
- the outer profile from the photo: a 107 mm collar, a conical shoulder, an 83 mm slender body 541 mm long, a steep cone and a 190 mm large body (S1, Fig. 11)

## Still guessed

- the connections under the protectors (type, size and length)
- every bore and wall
- the alloy and heat treatment of this part
- the overall length to within about 5%
- **Plausible, not from evidence:** the threaded ends under both protectors: a 98 mm, 60 mm small end and a 150 mm casing-size pin tapering to 180 mm, drawn as annular saw-teeth
- **Plausible, not from evidence:** the through bore: 50 mm in the small end and slender body, 150 mm in the large body and pin, with a 45 deg step inside the cone
- **Plausible, not from evidence:** the scale: the stated 'about 1.2 m' applied to the photographed length with the protectors on
- **Plausible, not from evidence:** no WAAM surface texture or machining stock (the photo shows a painted, machined part)

## Model and FT-1

- Bounding box 1097.3 × 189.8 × 190.3 mm, volume 6394.8 cm³ (50199.6 g in Steel (grade not stated) by handbook density; 17074.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.058x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.058 (up axis y, height 189.77 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0324 (up axis z, height 190.3 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0188 (up axis z, height 190.3 mm)
- Fine features: none flagged
- Full-size section that fits: print/cone-wall-slab-11mm, an axial slab 11 mm thick across the cone and large-body wall (the step from the 83 mm neck to the 190 mm body), 105 x 11 x 46 mm, full size on T3

## Printing it on FT-1

The head is about 1.1 m long without its protectors and 190 mm across the large body, so FT-1 can only take a coupon: an
axial slab 11 mm thick through the wall at the cone, which shows the steep neck-to-body step. It is a WAAM part with no
fine features, so the use of a printed coupon is to compare LPBF steel with wire-arc properties.
