# Bradley Fighting Vehicle transmission mount cap, cold-spray printed in Al 6061 (DEVCOM ARL demonstration, 2024): reconstruction

Cap that clamps one of the two mounts holding the Bradley's transmission in the hull; the mounts isolate the chassis from powertrain vibration and keep the powerpack from shifting into the frame (S3, S5). The OEM part is BAE-produced cast steel and has been scarce since about 2012 (S5). In August 2024 a 278th Armored Cavalry Regiment soldier trained within a week printed it in Al 6061 on a WarpSPEE3D at the Livingston armory; after heat treatment and machining it was fitted beside an OEM mount and driven through the regiment's field test area, and showed no degradation (S1, S2, S5).

Catalog row `bradley-transmission-mount-spee3d-cold-spray-utk-2024` in [`../catalog.md`](../catalog.md). Process Cold spray AM (SPEE3D WarpSPEE3D), heat treated and machined, material Al 6061. **Fidelity D**: shape read from SPEE3D's photos (S1: the cast original beside printed copies; S5: the machined part and the as-sprayed part on its substrate): a semicircular arch band with straight legs and two foot blocks, each with a vertical counterbored bolt hole. No dimension is published and no object of known size is in any frame, so the scale is set from the stated 3.9 kg of Al 6061 printed (S5), taking about 82 % as the finished part (+-20 % on every length); the hole then reads as a 1/2 in bolt clearance, which is consistent. Alloy stated (S5).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`bradley-transmission-mount-spee3d-cold-spray-utk-2024.step`](bradley-transmission-mount-spee3d-cold-spray-utk-2024.step), [`bradley-transmission-mount-spee3d-cold-spray-utk-2024.stl`](bradley-transmission-mount-spee3d-cold-spray-utk-2024.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SPEE3D successfully participates in the Army Research Lab advanced additive manufacturing demonstration in Tennessee](https://www.spee3d.com/spee3d-successfully-participates-in-the-army-research-lab-advanced-additive-manufacturing-demonstration-in-tennessee/) (SPEE3D, 2024-10-03) | copyrighted, cited only (photos kept out of the repo) | photo 'Bradley Fighting Vehicle's transmission mount (before and after)' (1536 x 1026 px): the painted original and six cold-spray copies (as-sprayed, machined aluminum, one bronze-colored) standing on a table; shape and proportions are read from the original in front |
| S2 | [U.S. Army successfully tests SPEE3D's additive manufacturing technology in field conditions](https://3dprintingindustry.com/news/u-s-army-successfully-tests-spee3ds-additive-manufacturing-technology-in-field-conditions-232954/) (3D Printing Industry, 2024) | copyrighted, cited only | the field test by the 278th Armored Cavalry Regiment |
| S3 | [DEVCOM Sees SPEE3D 3D Print Transmission Mount for Bradley Fighting Vehicle](https://3dprint.com/313003/devcom-sees-spee3d-3d-print-transmission-mount-for-bradley-fighting-vehicle/) (3DPrint.com, 2024-09-19) | copyrighted, cited only | the mount's function (isolates the chassis from engine vibration) |
| S4 | [New Ground (Tennessee Guard cold spray demonstration)](https://www.ngaus.org/magazine/new-ground) (NGAUS National Guard magazine, 2024-12) | copyrighted, cited only | 'a critical part, a transmission mount cap'; about two hours to print; brief heat treatment and machining |
| S5 | [BFV Transmission Mount (CSAM application case study)](https://page.spee3d.com/hubfs/SPEE3D%20WEBSITE%20FILES/Application%20case%20studies/BradleyTransmissionMount_CaseStudy.pdf) (SPEE3D, 2024) | copyrighted, cited only (photos kept out of the repo) | 'Print: 2.5 hours, Aluminum 6061, 3.9kg of material'; 'Cook: 11.5 hours' (air furnace heat treatment); 'Cut: 2 hours, critical surfaces machined on a CNC'; the OEM part is BAE-produced 'typically made from cast steel', two per vehicle; photos of the machined part, the print path (the arch printed lying on its side) and the as-sprayed part on its square substrate; an engine-bay photo marks the SPEE3D and OEM mounts fitted side by side |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 shows the painted cast original in front of six cold-spray copies; S5 adds the machined part alone, the print
   path (the arch lies on its side, its axis vertical) and the as-sprayed part on its square substrate.
2. Ratios read from the original (end face 165 px wide, foot 260 px tall at about 24 deg elevation, counterbore 100
   px, hole 50 px) and from S5's plan view (rise about 0.6 of the chord), in units of the axial width w: foot
   height 1.7 w, band 0.7 w, inner radius 1.9 w with straight legs up to 1.4 w, feet reaching 0.8 w past the arch.
3. Scale: the model's volume is 9.6 w^3; with about 82 % of the stated 3.9 kg of Al 6061 left after machining (1190
   cm3), w = 50 mm, so the cap is about 340 mm across the feet and 200 mm tall, and the hole reads as a 1/2 in bolt
   clearance.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 50 mm | sized so the model's volume (9.6 w^3) is about 82 % of the stated 3.9 kg of Al 6061 printed (S5), the rest taken as machining allowance — sets the scale of the rest | +-20 % |
| `foot_h` | 85 mm | S1, foot height about 1.7 widths (260 px over 165 px, corrected for the 24 deg view) | +-15 % |
| `band` | 35 mm | S1/S5, the arch band's radial thickness about 0.7 of its axial width | +-20 % |
| `r_in` | 95 mm | S1, the opening rises about 1.9 foot heights above the table and the arch about 2.3 (inner radius about 1.9 widths) | +-20 % |
| `center_h` | 70 mm | S1/S5, the inner faces run straight up to about 1.4 widths before the arch turns (rise to chord about 0.6 in S5's plan view) | +-25 % |
| `foot_l` | 40 mm | S1, each foot reaches about 0.8 widths beyond the arch's outer face | +-25 % |
| `hole` | 14.5 mm | S1, hole about 0.3 of the end-face width; 9/16 in clearance for a 1/2 in bolt (est.) | +-25 % |
| `cbore` | 29 mm | S1, counterbore about 0.6 of the end-face width | +-25 % |
| `cbore_depth` | 10 mm | est.: shallow spot face or counterbore (S1, S5 machined photo) | +-5 mm |
| `notch_h` | 15 mm | S1/S5, a step at the bottom of each leg's inner face (size est.) | +-50 % |
| `notch_d` | 6 mm | S1/S5, depth of that step (est.) | +-50 % |

## What the evidence pins down

- an arch-shaped cap: semicircular band of rectangular section, straight legs and two outward foot blocks, each with a vertical counterbored bolt hole (S1, S5)
- Al 6061, 3.9 kg of material printed in 2.5 hours, 11.5 hours heat treatment, 2 hours machining of critical surfaces (S5)
- the OEM part is cast steel, two per vehicle (S5)
- printed lying on its side, the arch's axis vertical (S5 print path and as-sprayed photo)

## Still guessed

- absolute size (from the mass)
- the inner radius, which must match the mount it clamps
- bolt size and counterbore
- the original's raised rib along the crown (left off: the printed and machined copies in S1 and S5 are plain)
- **Plausible, not from evidence:** the step at the bottom of each leg's inner face (size)
- **Plausible, not from evidence:** counterbore depth
- **Plausible, not from evidence:** the straight legs below the arch's center
- **Plausible, not from evidence:** edge rounds

## Model and FT-1

- Bounding box 340.0 × 50.0 × 200.0 mm, volume 1156.3 cm³ (3122.0 g in Al 6061 by handbook density; 3087.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.22x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.22 (up axis y, height 50.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.102 (up axis y, height 50.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0607 (up axis z, height 200.0 mm)
- Fine features: none flagged
- Full-size section that fits: one foot with its counterbored hole and the leg's inner step, about 70 x 50 mm, sliced to 11 mm builds

## Printing it on FT-1

At about 340 x 50 x 200 mm the cap does not fit FT-1's beds whole; a 0.15x copy fits the T3 plate lying on its side
(as SPEE3D printed it, arch axis vertical). Full-size pieces: a foot block with its counterbored hole and the leg's
inner step, about 70 x 50 mm, in 11 mm slices; or a 47 mm-wide arc of the band lying flat (11 mm of its 50 mm
width). The real part is cold-sprayed Al 6061; AlSi10Mg is the LPBF stand-in.
