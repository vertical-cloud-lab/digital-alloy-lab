# Perseverance MOXIE heat exchanger plate (outline and channel field from JPL X-ray PIA24100): reconstruction

Heat exchanger in MOXIE (the Mars oxygen experiment on Perseverance): recovers heat between the hot product gas and the incoming Martian air before the electrolyzer. Printed as one piece instead of two welded.

Catalog row `perseverance-moxie-heat-exchanger` in [`../catalog.md`](../catalog.md). Process LPBF, material nickel superalloy (grade not stated). **Fidelity C**: outline, header regions, port positions and the channel count are read from NASA/JPL images (S2, S3) scaled from an assumed 110 mm plate length; thickness, channel height and width are plausible (D).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`perseverance-moxie-heat-exchanger.step`](perseverance-moxie-heat-exchanger.step), [`perseverance-moxie-heat-exchanger.stl`](perseverance-moxie-heat-exchanger.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NASA's Perseverance Rover Bringing 3D-Printed Metal Parts to Mars](https://www.jpl.nasa.gov/news/nasas-perseverance-rover-bringing-3d-printed-metal-parts-to-mars/) (NASA JPL, 2020-10) | NASA/JPL-Caltech; JPL image use policy allows any use with credit (Caltech copyright, not public domain) | six palm-size nickel-alloy plates, each printed as one piece at Caltech (the conventional design needs two welded halves), hot isostatic pressed; X-ray used to confirm channels were free of powder |
| S2 | [PIA24100: X-ray image of a 3D-printed MOXIE part](https://mars.nasa.gov/resources/25328/x-ray-image-of-3d-printed-moxie-part/) (NASA/JPL-Caltech, 2020-10) | NASA/JPL-Caltech; JPL image use policy allows any use with credit (Caltech copyright, not public domain) | plate outline, header regions and about 50 parallel channels, scaled from an assumed 110 mm plate length |
| S3 | [PIA24171: Close-up of 3D printed MOXIE heat exchanger](https://www.jpl.nasa.gov/images/pia24171-close-up-of-3d-printed-moxie-heat-exchanger/) (NASA/JPL-Caltech, 2020-10) | NASA/JPL-Caltech; JPL image use policy allows any use with credit (Caltech copyright, not public domain) | a cut-open plate showing ribbed channels, two through holes and a port |

Committed reference images (public domain or openly licensed only):

- [`ref-jpl-pia24100-xray.jpg`](ref-jpl-pia24100-xray.jpg): X-ray image of the part (PIA24100) (S2; NASA/JPL-Caltech; JPL image use policy allows any use with credit (Caltech copyright, not public domain))
- [`ref-jpl-pia24171-closeup.jpg`](ref-jpl-pia24171-closeup.jpg): close-up of a cut-open plate (PIA24171), 1000 px (S3; NASA/JPL-Caltech; JPL image use policy allows any use with credit (Caltech copyright, not public domain))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The X-ray image PIA24100 (1280 x 720 px) is traced: the plate occupies about 1100 x 610 px, so with an assumed
   plate length of 110 mm one pixel is 0.1 mm. Outline points are the polygon in build.py (pixels, listed there).
2. Channel field: the X-ray shows about 50 parallel fins (about 9.6 px pitch) across the central region and smoother
   headers on both sides: drawn as 48 slots 0.56 mm wide and 1.5 mm tall, 52 mm long, joined to two header pockets.
3. Two round ports (4 mm) at the X-ray's two small circles. Plate 8 mm thick (assumed); channel layer in the middle.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_len` | 110 mm | S1 'palm-size' (a palm is about 85 mm wide; the plate is about 1.8:1), assumed | +-20 |
| `plate_w` | 61 mm | from S2 aspect ratio at the assumed length | +-12 |
| `plate_thk` | 8 mm | assumed; not published | +-3 |
| `n_channels` | 48 count | S2: about 50 parallel fins counted over the channel field | +-4 |
| `chan_pitch` | 0.96 mm | S2: field height 47 mm / 49 fins, at the assumed plate length | +-0.2 |
| `chan_w` | 0.56 mm | plausible (rib 0.4 mm); the photo shows coarser, ridged channels | +-0.2 |
| `chan_h` | 1.5 mm | plausible | +-0.7 |
| `port_dia` | 4 mm | S2: the two small round ports, scaled | +-1 |

## What the evidence pins down

- plate outline, two ports, header regions, about 50 parallel channels (S2)
- one piece in nickel alloy, printed at Caltech, six built, HIPed (S1)

## Still guessed

- alloy, absolute size, internal height, the second flow path (the photo suggests a ridged, two-sided plate)
- **Plausible, not from evidence:** plate thickness 8 mm, channel height 1.5 mm and width 0.56 mm, the pillars in the headers
- **Plausible, not from evidence:** the plate length of 110 mm (the only scale cue is 'palm-size')

## Model and FT-1

- Bounding box 110.0 × 60.8 × 8.0 mm, volume 40.7 cm³ (None g in nickel superalloy (grade not stated) by handbook density; 108.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.82x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.82 (up axis z, height 8.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.306 (up axis z, height 8.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.189 (up axis y, height 60.8 mm)
- Fine features: smallest wall 0.4 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.328 mm at 0.82 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.56 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.459 mm at 0.82 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the channel field cut out of the plate (about 55 x 50 x 8 mm), full size, on the T3 plate

## Printing it on FT-1

The whole plate is about 110 x 61 x 8 mm: 61 mm exceeds the T3 plate's usable 47 mm width, so print it at 0.8
scale, or cut a 52 x 47 x 8 mm piece through the channel field at full size. Channels 0.56 mm wide and 1.5 mm tall with
0.4 mm ribs are near FT-1's limits (0.4 mm walls, 0.8 mm powder-clearing threshold): the real part was X-rayed to confirm
the channels were clear of powder, so print the field piece and test powder removal and the pressure drop with air.
Printing the channels on edge (horizontal channels along the build) avoids a 52 mm flat roof; nickel superalloy is
not an FT-1 alloy yet.
