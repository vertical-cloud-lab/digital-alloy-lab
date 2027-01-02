# DMLS Ti-6Al-4V helical-slot front mass and integral needle of an ultrasonic bone needle (Cleary et al. 2021): reconstruction

The front mass and needle of an ultrasonic device for reaching the petrous apex, deep in the skull, to take biopsies that today rely on CT and MRI alone. Two 20 mm piezo rings drive it at about 45 kHz; the helical slots in the taper turn part of the axial motion into twist, so the needle's tip moves in combined longitudinal-torsional vibration, which cuts bone faster and with less heating than axial vibration alone. The printed and machined needles performed alike (gain 8.22 against 8.25), so printing can make such slotted, one-piece front masses without machining (S1).

Catalog row `glasgow-dmls-ti64-ultrasonic-bone-needle-helical-front-mass` in [`../catalog.md`](../catalog.md). Process DMLS (LPBF), EOS M280, material Ti-6Al-4V. **Fidelity C**: S1 states the front mass's length (91 mm, needle included), the 20 mm rings it bolts to, the M5 bolt and that the taper carries helical slots and the needle has a four-point Franseen-style tip; its Fig. 3 photo shows the shape. The flange, taper and needle sizes and the slots' angle are scaled from that photo using the 20 mm rings; the slots' count and section and the tip's details are estimates: C.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`glasgow-dmls-ti64-ultrasonic-bone-needle-helical-front-mass.step`](glasgow-dmls-ti64-ultrasonic-bone-needle-helical-front-mass.step), [`glasgow-dmls-ti64-ultrasonic-bone-needle-helical-front-mass.stl`](glasgow-dmls-ti64-ultrasonic-bone-needle-helical-front-mass.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Incorporating direct metal laser sintered complex shaped Ti-6Al-4V components in ultrasonic surgical devices](https://eprints.gla.ac.uk/245439/2/245439.pdf) (J Acoust Soc Am 150(3):2163-2173 (Cleary R, Li X, Lucas M), DOI 10.1121/10.0006379, 2021-09) | CC BY 4.0 | Fig. 3 photo of MA and DMLS needles; text gives mass lengths, piezo ring sizes, bolt, layer thickness; Tables II-III frequencies, gain, Q. Text: two 20 mm, 4 mm thick PZT-26 rings; front and back masses 91 and 12 mm long; a conical taper with helical slots; the tapered front mass and the needle are one part; a symmetrical four-point tip inspired by a Franseen needle; tuned to the L-T2 mode at a nominal 45 kHz; DMLS on an EOS M280 (Protolabs, UK), axial build direction, 60 um layers; M5 pre-stress bolt hole machined in the front mass |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the 91 mm front mass (needle included), the two 20 mm, 4 mm thick rings, the M5 bolt and the helical
   slots and four-point tip; its Fig. 3 shows machined and DMLS needles.
2. Scaled from Fig. 3 with the 20 mm rings: an 8 mm round flange, a 22 mm taper from 20 to 5 mm, a 2 mm neck to a
   3 mm needle running to 91 mm. Drawn as one revolved profile.
3. Four round-bottomed slots (0.9 mm radius, centerline 0.4 mm under the surface) are swept along conical helices
   that follow the taper, 40 mm pitch, over 15 mm of it.
4. The tip is a crown: a 1.4 mm bore 5 mm deep and two V-notches across the end at 90 degrees leave four points.
5. A 4.2 mm hole 10 mm deep (M5 tap drill) takes the pre-stress bolt.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `front_len` | 91 mm | S1 (stated): front mass 91 mm long, needle included | +-0.5 mm |
| `ring_od` | 20 mm | S1 (stated): two 20 mm diameter PZT-26 rings; the flange matches them | exact |
| `flange_len` | 8 mm | S1 fig. 3 (scaled from the 20 mm rings): round flange before the taper | +-2 mm |
| `taper_len` | 22 mm | S1 fig. 3 (scaled): conical taper with the helical slots | +-4 mm |
| `taper_end` | 5 mm | S1 fig. 3 (scaled): diameter at the taper's small end | +-1.5 mm |
| `neck_len` | 2 mm | est.: short cone from the taper's end down to the needle | +-1 mm |
| `needle_dia` | 3 mm | S1 fig. 3 (scaled): needle diameter (the photo is small and the two needles look different widths) | +-1 mm |
| `n_slots` | 4 - | est.: four helical slots (S1 fig. 3 shows two or three on the near side) | +-1 |
| `slot_r` | 0.9 mm | est.: round-bottomed helical slot, 0.9 mm radius, centered 0.4 mm below the surface (about 1.6 mm wide and 1.3 mm deep) | +-0.4 mm |
| `slot_sink` | 0.4 mm | est.: depth of the slot's centerline below the taper's surface | +-0.3 mm |
| `slot_pitch` | 40 mm | S1 fig. 3 (scaled): the slots run at about 45 degrees to the axis on the taper | +-10 mm |
| `slot_z0` | 9 mm | est.: slots start 1 mm along the taper | +-1 mm |
| `slot_len` | 15 mm | est.: slots run over the wide two-thirds of the taper | +-4 mm |
| `bolt_hole` | 4.2 mm | S1 (stated): an M5 pre-stress bolt, drawn as the M5 tap drill (4.2 mm) | exact |
| `bolt_depth` | 10 mm | est.: depth of the M5 tapped hole | +-3 mm |
| `tip_bore` | 1.4 mm | est.: bore inside the four-point crown at the needle's end | +-0.4 mm |
| `tip_bore_len` | 5 mm | est.: depth of that bore | +-2 mm |
| `notch_depth` | 1.5 mm | est.: depth of the four V-notches that leave the four points | +-0.5 mm |
| `notch_w` | 1.6 mm | est.: width of each V-notch at the tip | +-0.5 mm |

## What the evidence pins down

- the 91 mm front mass with the needle printed in one piece (S1)
- the 20 mm flange set by the rings and the M5 bolt (S1)
- a conical taper with helical slots and a four-point tip (S1)

## Still guessed

- the needle's diameter (the photo is small)
- the slots' number, width, depth and pitch
- whether the needle is hollow along its length
- the tip's exact form
- **Plausible, not from evidence:** four round-bottomed helical slots about 1.6 mm wide and 1.3 mm deep at about 45 degrees
- **Plausible, not from evidence:** a solid needle with a short bore at the end so the four points form a crown
- **Plausible, not from evidence:** an 8 mm flange and a 22 mm taper from 20 to 5 mm

## Model and FT-1

- Bounding box 91.0 × 20.0 × 20.0 mm, volume 5.7 cm³ (25.1 g in Ti-6Al-4V by handbook density; 15.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.55x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.55 (up axis y, height 20.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.389 (up axis y, height 20.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.226 (up axis y, height 20.0 mm)
- Fine features: smallest channel/hole 0.77 mm at 0.55 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the flange and the helical-slot taper (the first 30 mm, 20 mm across) at full size on the D40 plate, standing as S1 built it (axially); or the whole part at about 0.5 scale on T3

## Printing it on FT-1

At 91 x 20 mm the whole front mass is too tall for FT-1 standing up and too thick lying down (20 mm against T3's
11 mm), so it fits only scaled down. The useful FT-1 piece is the flange and taper with the helical slots, which fits
the D40 plate standing up as S1 built it (axially, 60 um layers). The slots' downward-facing flanks are overhangs at
about 45 degrees, a fair test of a printed helix; the slender needle is the part to leave out.
