# Full-scale AM scramjet test article (Purdue PARI HAMTC), envelope only: reconstruction

Ground test article: a full-scale scramjet (supersonic-combustion ramjet) combustor and nozzle, fed by Zucrow's combustion air heater to simulate flight above Mach 5 (S1). The hand-off scope includes hypersonic hardware that is not an aircraft or launch vehicle; this one is university research hardware with no qualification route (OSD ManTech research, with a Navy warfare center and a prototyping consortium as partners). It is reconstructed as an envelope only, with none of the propulsion-specific internals.

Catalog row `purdue-pari-full-scale-am-scramjet` in [`../catalog.md`](../catalog.md). Process Laser powder bed fusion on a GE Concept Laser X Line 2000R at PARI (S2); alloy not published (a nickel superalloy assumed), material IN718. **Fidelity D**: only the end flange and bore are seen (end-on, in a copyrighted press photo scaled from a person, about +-25 %); the length is an estimate for an X-51A-class direct-connect engine. The flowpath is drawn as a plain round duct with constant wall: the real combustor, fuel injection and embedded cooling channels are not published and are not drawn. Useful for size, mass and print behavior only.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`part.yaml`](part.yaml), [`render.png`](render.png). `purdue-pari-full-scale-am-scramjet.step` and `purdue-pari-full-scale-am-scramjet.stl` are in the release zip, not in git ([STEP and STL files](../README.md#step-and-stl-files)). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [PARI students successfully test full-scale, additively manufactured scramjet](https://www.purdue.edu/research/features/stories/pari-students-successfully-test-full-scale-additively-manufactured-scramjet/) (Purdue University, 2024-12-18) | copyrighted (photo not committed) | text: a full-scale 3D printed scramjet 'similar in scale to the X-51A Waverider', designed and printed at PARI's HAMTC by a graduate team, with embedded cooling channels; ignited at simulated flight above Mach 5 with heater air above 2,000 F, fired several times and undamaged. Lead photo (800 x 533 px): the engine on the Zucrow test stand seen end-on, a flanged round duct ringed by fuel and instrument lines, with a researcher's hands on it for scale |
| S2 | [Scramjet prototype tests Purdue hypersonics additive-manufacturing capabilities](https://www.purdue.edu/research/features/stories/scramjet-prototype-tests-purdue-hypersonics-additive-manufacturing-capabilities/) (Purdue University, 2024-03-15) | copyrighted, cited only | the printer and process: 'This effort is accomplished with the GE Concept Laser X Line 2000R, a printer used for large-scale metal manufacturing. The X Line 2000R employs a process called laser-powder bed fusion'; its large capacity means 'fewer parts are required to build the engine'. One of five projects funded by the OSD Manufacturing Science and Technology Program, with NSWC Crane and NSTXL S2MARTS. No alloy or dimension |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's lead photo shows the engine end-on: a flanged round duct (flange about 115 px, bore about 85 px) with a
   researcher's hands on it. Taking an adult hand (about 85 mm) and head (about 155 mm) as scale gives about 2 mm/px,
   so a flange about 230 mm across with a bore about 170 mm (both +-25 %).
2. The length is not visible; 1.2 m is an estimate for an X-51A-class direct-connect isolator, combustor and nozzle.
3. The duct is drawn as a plain revolve with a constant 15 mm wall: a 110 mm isolator bore, a step to 130 mm, then a
   cone to the 170 mm exit. None of this is published. The cooling channels, injectors and combustor shaping are
   deliberately not drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_od` | 230 mm | S1 lead photo, end flange about 115 px at about 2 mm/px (from the hand and head, est.) | +-25 % |
| `exit_bore` | 170 mm | S1 lead photo, bore about 85 px of the flange's 115 px (ratio 0.74) | +-25 % |
| `length` | 1200 mm | est.: not visible in the end-on photo; taken as a direct-connect isolator, combustor and nozzle of X-51A class (S1 gives the scale class only) | +-40 % |
| `inlet_bore` | 110 mm | est.: plausible isolator bore, smaller than the exit; the flowpath is not published | +-40 % |
| `comb_bore` | 130 mm | est.: a plain step at the combustor; the real combustor shape is not published and is not drawn | +-40 % |
| `wall` | 15 mm | est.: a thick cooled wall (the cooling channels in it are not drawn) | +-50 % |
| `flange_t` | 20 mm | est.: flange thickness | +-50 % |

## What the evidence pins down

- a flanged round duct, about 230 mm across the end flange with a bore about 170 mm, ringed by fuel and instrument lines on the Zucrow test stand (S1 photo)
- printed in one center with embedded cooling channels, hot-fired several times above simulated Mach 5 conditions without damage (S1)

## Still guessed

- the length
- the internal flowpath
- the alloy (a nickel superalloy is assumed)
- everything about the cooling channels and fuel injection, which are left out on purpose
- **Plausible, not from evidence:** the whole internal flowpath (isolator bore, combustor step, conical nozzle)
- **Plausible, not from evidence:** the wall thickness
- **Plausible, not from evidence:** the flange bolt circles

## Model and FT-1

- Bounding box 1200.0 × 229.9 × 229.9 mm, volume 9098.7 cm³ (74518.5 g in IN718 by handbook density; 24293.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0479x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0479 (up axis z, height 229.86 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0293 (up axis y, height 229.93 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.017 (up axis y, height 229.93 mm)
- Fine features: smallest channel/hole 0.527 mm at 0.0479 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a short ring cut from the exit flange (OD about 230 mm), scaled to the D40 plate

## Printing it on FT-1

At about 230 mm across and 1.2 m long this is a scaled print only (about 0.05x lying on the T3 plate), or a short
ring cut from the exit flange. Because the reconstruction leaves out the cooling channels on purpose, it says nothing about
whether FT-1 could print them; for channel printability use the aerospace catalog's cooled chambers instead.
