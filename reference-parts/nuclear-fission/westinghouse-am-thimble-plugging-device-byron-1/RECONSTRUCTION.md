# Thimble plugging device with LPBF 316L rodlets (Westinghouse, Byron Unit 1): reconstruction

Seats on the fuel assembly top nozzle and plugs the upper ends of the 24 guide thimbles in assemblies that hold no control rods or other inserts, cutting core bypass flow; its spring is compressed by the upper core plate (S6, S8).

Catalog row `westinghouse-am-thimble-plugging-device-byron-1` in [`../catalog.md`](../catalog.md). Process LPBF (rodlets printed onto a wrought base plate), material 316L (LPBF rodlets) on a wrought 304 plate. **Fidelity C**: The 24 rodlet positions are fixed by the 17x17 lattice (S5, S9: pitch 12.598 mm) and the rodlet must fit the 11.23 mm guide-thimble bore (S5); the frame, rodlet length, tips, spring and holddown bar are scaled from Westinghouse's photo (S2) against that lattice. No drawing or stated dimension of the device itself is public.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`westinghouse-am-thimble-plugging-device-byron-1.step`](westinghouse-am-thimble-plugging-device-byron-1.step), [`westinghouse-am-thimble-plugging-device-byron-1.stl`](westinghouse-am-thimble-plugging-device-byron-1.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Westinghouse Installs First-of-a-Kind 3D-printed Fuel Component Inside Commercial Nuclear Reactor](https://info.westinghousenuclear.com/news/westinghouse-installs-first-of-a-kind-3d-printed-fuel-component-inside-commercial-nuclear-reactor) (Westinghouse Electric Company, 2020-05-04) | copyrighted, cited only | installation at Byron 1 in the spring 2020 refueling outage |
| S2 | [Westinghouse unveils 'industry first' with 3D-printed component](https://world-nuclear-news.org/articles/westinghouse-3d-printed-component-installed-in-ind) (World Nuclear News, 2020-05-05) | copyrighted, cited only | photo of the 3D-printed thimble plug assembly (image credit Westinghouse); powder bed fusion program |
| S3 | [PIE of AM 316SS Thimble Plugging Device After Three Cycles of Operation in Byron Unit 1 (2025 CFA project abstract 25-34084, NSUF-2)](https://neup.inl.gov/content/uploads/14/2026/03/2025-CFA-Project-Abstract-25-34084-1.pdf) (INL Nuclear Energy University Program / Westinghouse, INL, EPRI, 2026-03) | US-gov public domain | LPBF 316L rodlets on wrought 304 base plate; inserted 2020, removed Fall 2024; ~1.8 dpa; PIE plan and deliverables |
| S4 | [Westinghouse's Additive Manufacturing Innovation Improves Safety and Efficiency in Operating Nuclear Reactors](https://www.world-nuclear-exhibition.com/content/dam/sitebuilder/ref/wne/wne-2025/innovation-awards/pdf%20WH1.pdf.coredownload.604566037.pdf) (Westinghouse Electric Company (copy in WNE 2025 innovation awards file), 2024-06-26) | copyrighted, cited only | TPD called the first-ever safety-related AM component installed in an operating commercial reactor (2020) |
| S5 | [BEAVRS: Benchmark for Evaluation and Validation of Reactor Simulations, specification rev. 2.0.2 (Westinghouse 4-loop PWR, 193 17x17 assemblies)](https://bpb-us-e1.wpmucdn.com/sites.mit.edu/dist/9/643/files/2024/07/BEAVRS_2.0.2_spec.pdf) (MIT Computational Reactor Physics Group, 2018) | copyrighted, cited only | Table 1 (17x17, 264 rods, 193 assemblies); guide tube radii 0.56134/0.60198 cm (above dashpot), 0.54610 cm OR at dashpot; assembly pitch 21.50364 cm, pin pitch 1.25984 cm; Fig. 32 axial planes (upper nozzle 423.049-431.876 cm, top of fuel rod 419.704 cm, bottom of fuel rod 35.0 cm, bottom of support plate 20.0 cm); Fig. 14 guide tube map |
| S6 | [Westinghouse AM Thimble Plugging Device / Advanced Debris Filtering Bottom Nozzle Implementation Process (US NRC Workshop on Advanced Manufacturing), ADAMS ML20344A013](https://www.nrc.gov/docs/ML2034/ML20344A013.pdf) (Westinghouse Electric Company (Non-Proprietary Class 3) / US NRC, 2020-12) | copyrighted, cited only | TPD selected Dec 2014; form-fit-function equivalence; 10 CFR 50.59; MIT-reactor irradiated AM 316 SS and Alloy 718 tensile specimens (~50 each, RT and 572 F); autoclave 2016-2018; three confirmatory builds; axial pull, lateral bending, baseplate weld tests; dye penetrant; 50x microstructure; density; ASTM E8 bars; PIE plan; AM ADFBN LTA plan (4 to 8) with GSI-191 |
| S7 | [DNP-TIP-2021-08, Additively Manufactured Thimble Plugging Device at Byron Unit 1](https://www.nei.org/resources/delivering-the-nuclear-promise/dnp-tip-2021-08-additively-manufactured-thimble-p) (Nuclear Energy Institute, 2021) | copyrighted, cited only | title only; page body not retrieved |
| S8 | [Additive Manufacturing at Westinghouse (2023 NRC Workshop on AMTs for Nuclear Applications), ADAMS ML23324A243](https://www.nrc.gov/docs/ML2332/ML23324A243.pdf) (Westinghouse Electric Company / US NRC, 2023-10) | copyrighted, cited only | EOS M 290 (250 x 250 x 325 mm build volume; 718, 316L, 304, 17-4PH, MS-1); TPD installed Byron 1 March 2020, outage 25 inspection, removal expected after Cycle 27; StrongHold AM thresholds; VVER-440 AM top flow plate; AM PWR bottom nozzle (Spire) tests |
| S9 | [AP1000 Design Control Document, Tier 2 Chapter 4 Reactor, Rev. 16, Table 4.1-1 (ADAMS ML071580895)](https://www.nrc.gov/docs/ML0715/ML071580895.pdf) (Westinghouse Electric Company / US NRC, 2007) | copyrighted, cited only | Table 4.1-1: 17x17 rod pitch 0.496 in, overall assembly dimensions 8.426 x 8.426 in, system pressure 2250 psia, inlet temperatures (AP1000 535.0 F, typical XL plant 561.2 F); section 4.1 text on bottom nozzle, top nozzle and thimble plugs |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rodlet centers come from the standard 17x17 guide-thimble pattern (`nf_common.GT_17x17`) at the BEAVRS pitch (S5). Westinghouse's photo of the printed device (S2, not committed) was scaled against that pattern: the outer rodlets sit on a rounded-square frame whose corner arc passes through the four corner-diagonal rodlets (corner radius 43 mm), an inner web of ribs carries the rest, and each rodlet has a reduced tip with a conical point. The holddown spring is drawn as five stacked round-wire coils joined by short links (not a helix, so the half section cuts cleanly) around a central post that carries the bent holddown bar. The wrought 304 plate and the printed 316L rodlets are one solid here.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pitch` | 12.598 mm | S5 (pin pitch 1.25984 cm, stated); S9 Table 4.1-1 gives 0.496 in (12.60 mm) — 17x17 rod and guide-thimble pitch; fixes the rodlet positions | +-0.01 |
| `n_rodlets` | 24 count | S5 (17x17 assembly: 24 guide thimbles plus a central instrument tube) and S2 photo (24 rodlets) — one rodlet per guide thimble; none at the instrument tube | +-0 |
| `gt_id` | 11.227 mm | S5 (guide tube inner radius 0.56134 cm above the dashpot, stated) — mating bore: the rodlet must slide into it | +-0.01 |
| `rodlet_d` | 10.7 mm | S2 photo: rodlet about 0.28 of the 3-pitch (37.8 mm) spacing between neighbors; capped below the 11.23 mm thimble bore — rodlet body diameter | +-0.4 |
| `rodlet_len` | 180 mm | S2 photo: rodlets about 1.1x the frame width when the frame is scaled from the outer rodlets at +-6 pitches — rodlet length below the plate | +-30 |
| `tip_d` | 8.5 mm | S2 photo: reduced section near the tip about 0.8 of the body — reduced tip diameter | +-1 |
| `tip_len` | 28 mm | S2 photo: the reduced section is about 1/6 of the rodlet — reduced tip length (with the cone) | +-8 |
| `cone_len` | 12 mm | S2 photo: conical point — cone length | +-4 |
| `frame_halfwidth` | 75.6 mm | S5 pitch x 6: the outer rodlets lie on the frame centerline (S2 photo) — frame centerline half-width | +-0.1 |
| `frame_corner_r` | 43 mm | geometry: the corner arc that passes through the four (4,4)-type rodlets at (+-63.0, +-63.0) mm, as the photo shows — frame centerline corner radius | +-3 |
| `frame_w` | 12 mm | S2 photo: frame strip a little wider than a rodlet — frame and rib width | +-3 |
| `plate_t` | 12 mm | S2 photo: plate edge about one rodlet diameter deep — base plate thickness | +-4 |
| `boss_d` | 17 mm | S2 photo: round bosses around each rodlet root — rodlet boss diameter | +-3 |
| `hub_d` | 40 mm | S2 photo: central hub ring the spring sits on — central hub diameter | +-8 |
| `spring_mean_d` | 48 mm | S2 photo: spring about 0.3 of the frame width — holddown spring mean coil diameter | +-8 |
| `spring_wire` | 6 mm | S2 photo — spring wire diameter | +-2 |
| `spring_h` | 40 mm | S2 photo: about 5 coils — free spring height | +-10 |
| `post_d` | 22 mm | S2 photo: post inside the spring — central post diameter | +-5 |
| `bar_w` | 20 mm | S2 photo — holddown bar width | +-5 |
| `bar_t` | 8 mm | S2 photo — holddown bar thickness | +-3 |
| `bar_len` | 95 mm | S2 photo: bar reaches about the frame half-width beyond the post — holddown bar length from the post axis | +-20 |
| `bar_hook` | 18 mm | S2 photo: bent end — bent end height | +-6 |

## What the evidence pins down

- 24 rodlets on the standard 17x17 guide-thimble pattern (S5) at a 12.598 mm pitch
- rodlet diameter below the 11.23 mm thimble bore (S5)
- rounded-square frame through the outer rodlets, central coil spring and bent holddown bar (photo S2)
- LPBF 316L rodlets printed onto a wrought 304 plate (S3); installed March 2020, removed fall 2024 (S3, S8)

## Still guessed

- rodlet length (+-30 mm) and tip shape
- plate thickness and rib layout
- spring size and holddown bar length
- **Plausible, not from evidence:** the inner rib web (ribs on the 3-pitch rows and columns) is a simplification of the windows in the photo
- **Plausible, not from evidence:** spring drawn as five stacked round-wire coils joined by short links (not a helix); post and holddown bar shapes simplified

## Model and FT-1

- Bounding box 179.1 × 168.2 × 258.0 mm, volume 606.3 cm³ (4820.2 g in 316L (LPBF rodlets) on a wrought 304 plate by handbook density; 1618.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0892x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0654 (up axis y, height 168.18 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0892 (up axis y, height 168.18 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.074 (up axis x, height 179.09 mm)
- Fine features: none flagged
- Full-size section that fits: one rodlet with its boss and a 20 mm piece of frame, full size, laid on its side on T3 (about 105 x 17 x 11 mm); or a 35 mm frame corner with three rodlet stubs on D40

## Printing it on FT-1

The device is about 175 mm across and 250 mm tall: far beyond FT-1. Full-size test pieces that matter: (1) a rodlet coupon, the 10.7 mm rod with its 8.5 mm reduced tip and cone, cut to 100 mm and printed lying down on T3 (watch the round underside; the real rodlets were built standing on the plate, S3); (2) a frame corner with three rodlet roots on D40, to check the boss-to-plate joint that the axial pull, bending and baseplate weld tests loaded (S6). The 316L coupon pairs with the ORNL HFIR data in `../qualification.md`.
