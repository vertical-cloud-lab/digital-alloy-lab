# SDL / Velo3D half-ESPA volume-optimized Ti-6Al-4V propellant tank with integral printed PMD (envelope model): reconstruction

Propellant tank for a half-ESPA-class small satellite, printed by Velo3D (Sapphire LPBF) for the Space Dynamics Laboratory in Ti-6Al-4V as a cuboid that fills the bus volume better than a sphere or capsule, with the propellant management device printed inside; MEOP 400 psi, for hydrazine or green monopropellant (S1).

Catalog row `sdl-velo3d-half-espa-titanium-propellant-tank` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: only the topology (cuboid tank with an integral printed PMD), alloy and MEOP are known (S1 abstract); the paper with figures and dimensions refused the runner, so size, wall, internal ties, PMD and ports are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`sdl-velo3d-half-espa-titanium-propellant-tank.step`](sdl-velo3d-half-espa-titanium-propellant-tank.step), [`sdl-velo3d-half-espa-titanium-propellant-tank.stl`](sdl-velo3d-half-espa-titanium-propellant-tank.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Qualification of 3D-Printed Titanium Volume-Optimized Propulsion Tanks for Small Satellites (SmallSat 2024, paper 128; abstract)](https://digitalcommons.usu.edu/smallsat/2024/all2024/128) (Space Dynamics Laboratory and Velo3D, 2024) | copyrighted, cited only | abstract: Ti-6Al-4V, cuboid volume-optimized tank with integral printed PMD, MEOP 400 psi, half-ESPA size, heat-treated, post-machined, precision cleaned, qualification tested; a full-ESPA tank also printed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's abstract gives the topology (cuboid tank, integral printed PMD), alloy, MEOP and processing; the paper's
   figures were not reachable (403).
2. A plausible 350 x 300 x 150 mm rounded cuboid (about 15 L) with a 2.5 mm wall is drawn; at 400 psi a flat wall
   needs support, so a 55 mm grid of tension posts is drawn (flat-plate estimate in the dims table).
3. A four-vane PMD around a bottom outlet, a top pressurant port and four mounting tabs are plausible only.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `meop` | 2.7579 MPa | S1 abstract 'maximum expected operating pressure of 400 psi' (stated) | +-0 |
| `length` | 350 mm | est.: cuboid sized for a half-ESPA satellite (about 15 L); not published | +-30 % |
| `width` | 300 mm | est. | +-30 % |
| `height` | 150 mm | est. | +-30 % |
| `edge_radius` | 30 mm | est.: rounded cuboid edges | +-15 |
| `wall` | 2.5 mm | est. | +-1 |
| `tie_pitch` | 55 mm | derived: flat plate between ties, 0.5 p (s/t)^2 <= 600 MPa at 2.5 x MEOP gives s <= 33 mm at proof-burst margins; 55 mm with the 2.5 mm wall at MEOP only (est.) | +-15 |
| `tie_dia` | 6 mm | plausible: internal tension posts carrying the flat walls | unknown |
| `port_od` | 16 mm | plausible: welded boss for a 1/4 in tube | unknown |
| `port_bore` | 6.4 mm | plausible: 1/4 in tube bore | unknown |
| `port_height` | 15 mm | plausible | unknown |
| `pmd_vanes` | 4 count | plausible: S1 says an integral printed PMD; vane PMD drawn | unknown |
| `vane_thk` | 1 mm | plausible | unknown |
| `tab_thk` | 6 mm | plausible: mounting tabs at mid-height | unknown |
| `tab_hole` | 5.5 mm | plausible: M5 clearance | unknown |

## What the evidence pins down

- cuboid ('volume-optimized ... in the desired cuboid mission geometries') Ti-6Al-4V tank with an integral printed PMD, MEOP 400 psi (2.76 MPa), heat-treated, post-machined, precision cleaned and qualification tested (S1)
- half-ESPA satellite class; a full-ESPA tank was also designed, printed and heat treated (S1)

## Still guessed

- all dimensions and internal volume
- how the flat walls carry pressure (ties, ribs or lobes)
- PMD type (vanes, sponge, screens)
- ports, mounts, wall thickness
- **Plausible, not from evidence:** the 350 x 300 x 150 mm envelope
- **Plausible, not from evidence:** a grid of 6 mm internal tension posts carrying the flat walls
- **Plausible, not from evidence:** a four-vane PMD around a bottom-center outlet
- **Plausible, not from evidence:** port bosses and mounting tabs

## Model and FT-1

- Bounding box 350.2 × 336.0 × 180.0 mm, volume 1044.1 cm³ (4625.6 g in Ti-6Al-4V by handbook density; 2787.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.082x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0611 (up axis z, height 180.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.082 (up axis z, height 180.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0477 (up axis z, height 180.0 mm)
- Fine features: smallest wall 0.082 mm at 0.082 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.525 mm at 0.082 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 100 x 45 mm corner patch of wall with two tension posts, 11 mm tall, on the T3 plate

## Printing it on FT-1

The envelope (about 380 x 300 x 165 mm with tabs) is far beyond FT-1; at 0.07x the 1 mm PMD vane would be 0.07 mm.
Print a full-size wall-and-post patch (100 x 45 mm, 11 mm tall) on the T3 plate to test the post-to-wall junctions,
the detail that sets a cuboid tank's burst strength.
