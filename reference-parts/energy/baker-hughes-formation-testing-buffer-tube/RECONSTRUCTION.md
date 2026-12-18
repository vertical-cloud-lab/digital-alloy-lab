# Baker Hughes pressure-temperature buffer tube for a wireline formation tester (printed, one metal, 7 parts in 1): reconstruction

Part of the fluid system of a wireline formation tester: it holds a buffer volume between the tool's internal oil and the formation fluid being sampled, so the pressure and temperature sensors stay clean while staying hydraulically connected to the flowline (S1).

Catalog row `baker-hughes-formation-testing-buffer-tube` in [`../catalog.md`](../catalog.md). Process Metal AM (type not stated) plus heat treatment, material Steel (grade not stated). **Fidelity D**: S1 gives the function, the 7-to-1 consolidation, the enclosed channels and the powder removal before heat treatment, but no dimensions, alloy or drawing. The tool is assumed to be the FTeX (98.55 mm OD, 30,000 psi, 177 C; S2), which only bounds the size. The helical buffer channel, the body, the sealing spigots and the ports are a plausible buffer coil.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`baker-hughes-formation-testing-buffer-tube.step`](baker-hughes-formation-testing-buffer-tube.step), [`baker-hughes-formation-testing-buffer-tube.stl`](baker-hughes-formation-testing-buffer-tube.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Formation-Testing Buffer Tube (case study)](https://bakerhughes.com/case-study/formation-testing-buffer-tube) (Baker Hughes, n.d. (launched 2016)) | copyrighted, cited only | buffer volume between the tool's internal oil and the sampled formation fluid that keeps the sensor clean while keeping the hydraulic connection; a 7-part welded subassembly in dissimilar metals redesigned as one printed part in one metal, with fully enclosed fluid channels that must be free of powder before heat treatment; redesigned to fit a smaller-diameter formation testing tool; launched 2016, thousands of operating hours with zero quality alerts |
| S2 | [FTeX advanced wireline formation pressure testing service (datasheet)](https://www.bakerhughes.com/sites/bakerhughes/files/2020-10/Ftex-advanced-wireline-formation-pressure-testing-service-slsh.pdf) (Baker Hughes, 2020) | copyrighted, cited only | tool OD 3.88 in (98.55 mm), 30,000 psi (207 MPa), 350 F (177 C), boreholes 4.75-16 in; that the buffer tube is in this tool is our assumption |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the function, the 7-to-1 consolidation into one metal and the enclosed channels; it gives no dimension. We take the tool to be Baker Hughes' smaller-diameter FTeX (98.55 mm OD, 30,000 psi, 177 C; S2) and size the tube to fit beside the flowline inside it.
2. The body is a 22 mm cylinder with O-ring spigots and wrench flats; inside, a 2 mm helical channel (19 turns, 6.5 mm radius, 6 mm pitch) is fed by axial drillings from ports at both ends.
3. Everything inside is plausible: the real part may use a serpentine or a different volume; only the existence of enclosed channels is sourced.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tool_od` | 98.55 mm | S2 (FTeX tool OD; that the part is in the FTeX is our assumption) | +-0 |
| `body_od` | 22 mm | est.: fits beside the flowline inside the 98.55 mm tool (S2) | +-6 |
| `length` | 150 mm | est. | +-50 |
| `end_od` | 19 mm | est.: sealing spigots at each end | +-4 |
| `end_len` | 14 mm | est. | +-4 |
| `oring_w` | 2.4 mm | est.: AS568-0xx gland width for a 1.78 mm cross-section O-ring | +-0.4 |
| `oring_d` | 1.4 mm | est.: gland depth | +-0.3 |
| `coil_r` | 6.5 mm | est.: helix centerline radius | +-2 |
| `chan_d` | 2 mm | est.: buffer channel diameter | +-0.8 |
| `pitch` | 6 mm | est. | +-2 |
| `turns` | 19 count | est.: sets the buffer volume (about 2.5 cm3 here) | +-8 |
| `port_d` | 4 mm | est.: end port counterbore | +-1.5 |
| `port_depth` | 8 mm | est. | +-3 |
| `flat_w` | 17 mm | est.: wrench flats across the middle | +-3 |

## What the evidence pins down

- function: a buffer volume between the tool oil and the sampled fluid, keeping the hydraulic link (S1)
- one printed metal part with enclosed channels replacing a 7-part welded assembly of dissimilar metals; powder removed before heat treatment; launched 2016 (S1)
- if the tool is the FTeX: 98.55 mm tool OD, 30,000 psi, 177 C (S2)

## Still guessed

- the alloy
- the body size and length
- the channel's form (helix, serpentine or lattice), size and volume
- the end connections
- **Plausible, not from evidence:** 22 mm body, 150 mm long, with 19 mm O-ring-sealed spigots and wrench flats
- **Plausible, not from evidence:** enclosed 2 mm helical channel, 19 turns on a 6.5 mm radius at 6 mm pitch (about 2.5 cm3 in a 784 mm path)
- **Plausible, not from evidence:** axial feed drillings and 4 mm port counterbores at each end

## Model and FT-1

- Bounding box 150.0 × 22.0 × 22.0 mm, volume 49.4 cm³ (387.8 g in Steel (grade not stated) by handbook density; 131.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.5x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.5 (up axis y, height 22.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.237 (up axis y, height 22.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.138 (up axis y, height 22.0 mm)
- Fine features: none flagged
- Full-size section that fits: the 22 mm body cut lengthwise into a 104 x 22 mm half (11 mm thick) on T3, opening the helix; or a 15 mm length of the coil standing up on D40

## Printing it on FT-1

The tube is 150 mm long, too long for any FT-1 bed standing up, but a full-size 15 mm length of the coil fits D40 (the 22 mm
body is just too wide for D25's 20.8 mm circle) and a lengthwise half fits T3 lying down. The piece that matters is the enclosed 2 mm helical channel: S1 says the channels had
to be free of powder before heat treatment, so a printed coil that can be blown or flushed clean, then sectioned or CT'd,
is the test.
