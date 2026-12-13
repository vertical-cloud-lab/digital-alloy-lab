# SpaceX SuperDraco regeneratively cooled combustion chamber (DMLS Inconel, Crew Dragon abort engine): reconstruction

Combustion chamber of SpaceX's SuperDraco, the NTO/MMH engine of Crew Dragon's launch-abort system (eight per capsule in four two-engine pods, 16,000 lbf each, throttling 100-20 %). The printed Inconel chamber is regeneratively cooled and runs from the injector flange to the nozzle exit, which sits flush with the pod's shroud on the capsule wall. Qualified 2014 (over 80 firings, over 300 s); pad abort May 2015, in-flight abort January 2020 (S1).

Catalog row `spacex-superdraco-chamber` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity C**: the nozzle exit diameter (8.0 in), thrust, mass flow and exhaust velocity are stated in an FAA record (S9) and the chamber pressure in press (S1); the throat follows from them, and the barrel is scaled from SpaceX's CC0 photos against the exit; lengths, walls and channels are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`spacex-superdraco-chamber.step`](spacex-superdraco-chamber.step), [`spacex-superdraco-chamber.stl`](spacex-superdraco-chamber.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SuperDraco](https://en.wikipedia.org/wiki/SuperDraco) (Wikipedia (citing SpaceX releases of 2014-05-27 and 2014-07-31 and NASASpaceflight 2014-05-29), 2026) | CC BY-SA (text, cited) | 16,000 lbf sea level, 1,000 psi chamber pressure, Isp 235 s, throttle 100-20 %, Inconel DMLS, regeneratively cooled, over 80 firings and 300 s by July 2014; SpaceX's CEO's 'hourglass chamber whose wall is entirely internal cooling channels' (2015 talk) |
| S3 | [SpaceX tests 3D printed SuperDraco thruster](https://www.digitalengineering247.com/article/spacex-tests-3d-printed-superdraco-thruster) (Digital Engineering 24/7, 2014-06) | copyrighted, cited only | 16,000 lbf per engine; printed Inconel combustion chamber |
| S7 | [SuperDraco engine pod on display at SpaceX Hawthorne (File:SuperDraco engine jet pack.jpg)](https://commons.wikimedia.org/wiki/File:SuperDraco_engine_jet_pack.jpg) (SpaceX (via Wikimedia Commons), 2014-05-29) | CC0 (SpaceX release) | a two-engine pod with the frame cut away: injector crown, barrel with a circumferential band, throat behind the frame cross-member, nozzle exits with matte printed lips inside polished shrouds; barrel-to-exit proportion (committed, downsized) |
| S8 | [SuperDraco rocket engines at SpaceX Hawthorne facility (Flickr 16789102495)](https://commons.wikimedia.org/wiki/File:SuperDraco_rocket_engines_at_SpaceX_Hawthorne_facility_(16789102495).jpg) (SpaceX (via Wikimedia Commons), 2014-05-29) | CC0 (SpaceX release) | second view of the same pod: the exit lips and the nozzle shrouds |
| S9 | [Noise Study in Support of the EA for Issuing an Experimental Permit to SpaceX for Operation of the DragonFly Vehicle at McGregor Test Site, TX (Draft EA, Appendix A)](https://www.faa.gov/about/office_org/headquarters_offices/ast/media/20140513_DragonFly_DraftEA_Appendices%28reduced%29.pdf) (FAA Office of Commercial Space Transportation (Blue Ridge Research and Consulting), 2014-05) | US government record (public) | Table 4 p. 12: nozzle exit diameter 20 cm (8.0 in), exhaust velocity 2,300 m/s, mass flow 31 kg/s at 15,325 lbf, 16,400 lbf maximum; Table 3: DragonFly 3.7 m diameter |
| S10 | [SuperDraco hot fire on the McGregor test stand (KSC-20180102-PH_SPX01_0005)](https://commons.wikimedia.org/wiki/File:SpaceX_superdraco_on_a_test_stand_KSC-20180102-PH_SPX01_0005~orig.jpg) (SpaceX via NASA (Wikimedia Commons), 2014-05-21) | CC0 (SpaceX release) | single engine wrapped in foil: bulbous barrel, short convergence, nozzle |

Committed reference images (public domain or openly licensed only):

- [`ref-superdraco-pod-cc0.jpg`](ref-superdraco-pod-cc0.jpg): two-engine SuperDraco pod, frame open: injector crowns, barrels, exit lips (downsized to 1100 px) (S7; CC0 (SpaceX release via Wikimedia Commons))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S9 (the FAA's DragonFly noise study, Table 4) states the exit diameter, 20 cm (8.0 in), the exhaust velocity
   (2,300 m/s) and the mass flow (31 kg/s at 15,325 lbf). S1 gives 16,000 lbf and 1,000 psia.
2. The throat is solved from F = Cf Pc At, with Cf the ideal sea-level thrust coefficient (gamma 1.24) at the area
   ratio the 8.0 in exit gives, times 0.93 for divergence, friction and the short nozzle: Dt = 95.5 mm, area
   ratio 4.53. The stated mass flow then implies c* = 1526 m/s (89 % of
   ideal), which fits a film-cooled hypergolic engine whose stated Isp (235 s) is about 86 % of ideal. Putting all
   of that loss in the nozzle or all in c* bounds the throat at about 94 and 99 mm.
3. The barrel is 0.82 of the exit lip's diameter in SpaceX's CC0 photos of the pod (S7, S10), giving
   167 mm and a contraction ratio of 3.04. The barrel length follows from an estimated L* of 0.80 m.
4. Convergence (30 deg), throat radii (1.5 and 0.382 Rt) and an 80 % bell (30 to 8 deg) are standard estimates.
5. Channels, manifolds, flange and ports are plausible: S1 records SpaceX's CEO describing an hourglass chamber whose wall
   is entirely cooling channels, which is what is drawn, but no section is public.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 16000 lbf | S1 (SpaceX 2014 release): 16,000 lbf sea level; S9 Table 4 gives 16,400 lbf maximum | nominal |
| `pc` | 1000 psia | S1 (citing NASASpaceflight 2014-05-29): 6.9 MPa (1,000 psi) | +-10 % (secondary source) |
| `De` | 203.2 mm | S9 Table 4: nozzle exit diameter 20 cm (8.0 in) (stated) | +-0.1 in |
| `ve` | 2300 m/s | S9 Table 4: exhaust velocity 2,300 m/s (S1: Isp 235 s sea level) |  |
| `mdot` | 31 kg/s | S9 Table 4: mass flow 31 kg/s per engine at 15,325 lbf |  |
| `gamma` | 1.24 - | est.: NTO/MMH combustion products | +-0.02 |
| `nozzle_eff` | 0.93 - | est.: divergence, friction and short-nozzle factor on the ideal sea-level Cf; the stated Isp (235 s) is only about 86 % of ideal, so the losses are split between Cf and c* | +-0.03 (Dt 94-99 mm) |
| `cstar_ideal` | 1720 m/s | est.: ideal c* of NTO/MMH near O/F 1.65 at 1,000 psia (standard tables) | +-30 |
| `Dt` | 95.5 mm | derived: At = F / (Cf Pc), with Cf the sea-level thrust coefficient at the area ratio set by the stated exit diameter (solved together) | +-5 % |
| `eps` | 4.53 - | derived: (De / Dt)^2 | +-10 % |
| `Dc_over_De` | 0.82 - | S7 and S10 photos: the barrel is about 0.8 of the exit lip's width after allowing for perspective | +-0.08 |
| `Lstar` | 800 mm | est.: typical NTO/MMH L* (0.76-0.89 m) | +-0.1 m |
| `conv_half_angle` | 30 deg | est.: S10 shows a short, steep convergence | +-5 deg |
| `R1_over_Rt` | 1 - | est. | 0.5-1.5 |
| `R2_over_Rt` | 1.5 - | est.: Rao convention |  |
| `Rd_over_Rt` | 0.382 - | est.: Rao convention |  |
| `bell_theta_n` | 30 deg | est. | +-5 deg |
| `bell_theta_e` | 8 deg | est.: S7 shows a nozzle that is nearly straight near the exit | +-4 deg |
| `bell_len_frac` | 0.8 - | est.: 80 % bell | +-0.1 |
| `hot_wall` | 1 mm | plausible, not published | +-0.3 |
| `chan_h` | 2.5 mm | plausible, not published | unknown |
| `outer_wall` | 1.5 mm | plausible, not published | +-0.5 |
| `chan_count` | 72 count | plausible, not published (S1: the wall is 'entirely internal cooling channels') | unknown |
| `chan_w_barrel` | 3 mm | plausible, not published; narrows to about 1.6 mm at the throat | unknown |
| `manifold_w` | 14 mm | est. | +-4 |
| `manifold_h` | 8 mm | est. | +-3 |
| `fwd_flange_t` | 12 mm | est.: injector flange | +-4 |
| `fwd_flange_extra` | 18 mm | est.: flange rim beyond the manifold | +-6 |
| `bolts` | 16 count | est. | +-4 |
| `bolt_hole` | 6.6 mm | est.: M6 clearance | +-1 |
| `exit_lip_t` | 6 mm | est.: the matte lip at the exit in S7 | +-2 |
| `exit_lip_w` | 5 mm | est. | +-2 |
| `inlet_port_od` | 20 mm | est.: boss for a 1/2 in fuel line | +-5 |
| `inlet_port_bore` | 10 mm | est. | +-3 |
| `L_cyl` | 204.6 mm | derived from L* on this contour | follows L* |

## What the evidence pins down

- exit diameter 8.0 in (S9); with 16,000 lbf at 1,000 psia the throat is 95.5 mm and the area ratio 4.53 (sea-level Cf 1.441)
- cross-check: the stated 31 kg/s then gives c* = 1526 m/s, 89 % of the ideal NTO/MMH value, plausible with fuel-film cooling; putting all the loss in c* or all in the nozzle moves the throat between about 94 and 99 mm
- barrel 167 mm (contraction ratio 3.04) from the photos; an hourglass printed in one piece from injector flange to exit (S1, S7: the matte printed lip shows inside the pod's polished shroud)

## Still guessed

- L* (0.80 m) and so the barrel length (205 mm) and overall length (459 mm)
- nozzle contour (80 % bell)
- every wall and channel size
- the injector, valves and igniter above the flange are not drawn
- **Plausible, not from evidence:** 72 axial channels (3.0 mm wide in the barrel, about 1.6 mm at the throat, 2.5 mm tall) under a 1.0 mm hot wall, running the full length (S1 says the wall is 'entirely internal cooling channels', but no section is public)
- **Plausible, not from evidence:** coolant inlet manifold near the exit and outlet manifold behind the injector flange, with one radial port each
- **Plausible, not from evidence:** injector flange size and 16 M6 bolts
- **Plausible, not from evidence:** IN718: SpaceX says only 'Inconel'

## Model and FT-1

- Bounding box 240.0 × 223.6 × 459.6 mm, volume 1190.0 cm³ (9745.7 g in IN718 by handbook density; 3177.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0673x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0493 (up axis y, height 223.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0673 (up axis y, height 223.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0408 (up axis x, height 239.67 mm)
- Fine features: smallest wall 0.0673 mm at 0.0673 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.118 mm at 0.0673 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 100 mm arc of the barrel's channel wall, 10 mm tall (72 channels of 3 x 2.5 mm under a 1 mm hot wall), on the T3 plate

## Printing it on FT-1

At about 225 mm across and 440 mm long the chamber is far beyond FT-1 (best whole-part scale about 0.03). Useful
prints:
- **Channel-wall coupon, full size:** a 100 mm arc of the barrel wall, 10 mm tall, with 3 x 2.5 mm channels under
  a 1 mm hot wall, on the T3 plate; check that powder clears from 10 mm channels before trying longer ones.
- **Throat ring at 0.4 scale** (about 40 mm across) on the D40 plate as a geometry check of the steep convergence.
The real part is Inconel; IN718 is an FT-1 candidate alloy, AlSi10Mg or 316L stand in for geometry checks.
