# Valland PVT compact double block and bleed valve body for Var Energi (LPBF super duplex F55): reconstruction

Accessory valve screwed into a cavity port of a main (double expanding gate) valve offshore: two needle-valve barriers with a bleed between them, to vent and monitor the main valve's cavity without hydrate trouble.

Catalog row `valland-var-energi-pvt-compact-dbb-valve` in [`../catalog.md`](../catalog.md). Process LPBF (EOS M 290), heat treated (Valland3D in-house parameters), material Super duplex F55 (S32760). **Fidelity C**: body outline, boss layout and sizes scaled from the maker's two renders (S1) using the stated 1/2 in NPT inlet (21.3 mm OD) as the scale; bores, ports and channel routing are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `valland-var-energi-pvt-compact-dbb-valve.step` and `valland-var-energi-pvt-compact-dbb-valve.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Compact Double Block & Bleed Valve for Safe Depressurization in Oil & Gas Applications](https://www.eos.info/industries/customer-success-stories/energy/compact-double-block-bleed-valve) (EOS GmbH, n.d. (read 2026-12)) | copyrighted, cited only | text: F55 super duplex on an EOS M 290, four channels in 35 mm, 1/2 in NPT interface, DNV-ST-B203; two renders ('valland-bleed-valve-side', 'valland-bleed-valve-above') used to scale the body from the inlet thread |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Both S1 images are maker's renders of the assembled valve. In the side render (downscaled to 800 x 600 px) the 1/2 in NPT male inlet thread spans 77 px, so 21.3 mm / 77 px = 0.277 mm/px. With that scale the dark printed body measures about 400 px (110 mm) from the DRAIN boss to the OUT face, the faceted hub about 270 px (75 mm) across and about 160 px (44 mm) tall, the needle-valve bosses about 105-110 px (30 mm) across. The hub is drawn as an octagonal prism with a chamfered top; the two needle-valve bosses lean 45 deg from the inlet axis on opposite sides (azimuths 120 and -50 deg), the OUT boss is horizontal and the DRAIN boss rises about 18 deg, as in the renders. Bores are cut from each boss face with a 4 mm channel to the core, a top bleed-plug port, and an 8 mm inlet bore up the nipple. S1's 'four independent internal channels within 35 mm of length' does not match the scaled body (about 60 mm from the inlet shoulder to the top): it may describe the channel block between the barriers rather than the whole body.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `npt_od` | 21.3 mm | standard: 1/2 in NPT male thread OD (0.840 in), the interface stated in S1 | +-0.2 mm |
| `npt_len` | 19 mm | S1 side render: thread about 68 px at 0.277 mm/px; 1/2 in NPT is 14 TPI | +-3 mm |
| `scale` | 0.277 mm/px | S1 side render (downscaled to 800 px): the thread spans 77 px = 21.3 mm | +-8 % |
| `neck_d` | 24 mm | S1 side render: neck about 58-62 px wide above the thread (wrench flats not drawn) | +-4 mm |
| `neck_h` | 16 mm | S1 side render: about 60 px | +-4 mm |
| `hub_af` | 74 mm | S1 side render: faceted hub about 270 px across between the bosses | +-8 mm |
| `hub_h` | 44 mm | S1 side render: about 160 px from the hub's underside to the top face | +-6 mm |
| `overall` | 110 mm | S1 side render: about 400 px from the drain boss to the OUT port face (check value, not an input) | +-10 mm |
| `valve_boss_d` | 30 mm | S1 renders: needle-valve bosses about 105-110 px across | +-4 mm |
| `valve_tilt` | 45 deg | S1 side render: both needle valves lean about 45 deg from the inlet axis | +-8 |
| `port_boss_d` | 28 mm | S1 renders: OUT and DRAIN bosses about 100 px across | +-4 mm |
| `bonnet_bore` | 18 mm | est.: female thread for a needle-valve bonnet of an instrument valve (about M20 or 1/2 in) | +-3 mm |
| `port_bore` | 18.6 mm | standard: tap drill for a 1/2 in NPT female outlet (est. that OUT is 1/2 in NPT) | +-2 mm |
| `drain_bore` | 11.4 mm | standard: tap drill for a 1/4 in NPT drain (est.) | +-2 mm |
| `plug_bore` | 14.5 mm | est.: 3/8 in NPT-sized bleed-plug port under the top hex plug | +-3 mm |
| `chan_d` | 4 mm | est.: internal channels of an instrument DBB (orifice 4-5 mm) | +-1 mm |
| `inlet_bore` | 8 mm | est.: inlet bore through the 1/2 in NPT nipple | +-2 mm |

## What the evidence pins down

- 1/2 in NPT male inlet that screws into the main valve's existing port (S1)
- two needle-valve barriers leaning about 45 deg, a top bleed plug, OUT and DRAIN ports (S1 renders, labels on the body)
- F55 super duplex, EOS M 290, DNV-ST-B203 AMC level 2, in service with Var Energi (S1)

## Still guessed

- internal channels and seat geometry
- port thread sizes
- the exact facet pattern of the body
- **Plausible, not from evidence:** octagonal hub with a chamfered top standing in for the faceted, as-printed body
- **Plausible, not from evidence:** bonnet, outlet and drain bores (thread sizes guessed); threads drawn as plain bores and a plain nipple
- **Plausible, not from evidence:** internal channel routing (four channels per S1, paths guessed)

## Model and FT-1

- Bounding box 111.1 × 82.5 × 105.2 mm, volume 233.0 cm³ (1826.8 g in Super duplex F55 (S32760) by handbook density; 622.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.182x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.133 (up axis y, height 82.53 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.182 (up axis y, height 82.53 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.182 (up axis y, height 82.53 mm)
- Fine features: smallest channel/hole 0.727 mm at 0.182 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: full size does not fit (about 110 x 100 x 80 mm); print a 0.4x whole body on T3, or a full-size 11 mm slice through the hub and two bosses (about 105 x 47 mm, trimmed) on T3

## Printing it on FT-1

The real body is an LPBF part already (EOS M 290), so a scaled copy is a fair FT-1 test: at about 0.4x it fits T3 with the inlet axis vertical. A full-size 11 mm slice through the hub and the two valve bosses shows the internal channels (4 mm) and the bonnet bores, and checks F55-like duplex powder for channel clearing.

## Notes

The bought parts seen in the renders (two T-handle needle valves, a hex bleed plug, a capped drain fitting, an Allen-head plug) are not modeled. The material key has no handbook density in refpart.py; super duplex is about 7.8 g/cm3.
