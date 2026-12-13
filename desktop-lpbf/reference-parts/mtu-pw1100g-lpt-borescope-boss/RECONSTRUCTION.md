# MTU PW1100G-JM LPT borescope boss, SLM nickel alloy (shape from the published photo, size assumed): reconstruction

Boss on the PW1100G-JM (A320neo) low-pressure turbine case that carries a borescope port, so the case and blading can be inspected for wear and damage without teardown (S2); a bolt-on fitting whose spigot enters the case hole and whose two slotted arms bolt to the case. MTU builds it by selective laser melting in a nickel alloy on EOS machines (S1).

Catalog row `mtu-pw1100g-lpt-borescope-boss` in [`../catalog.md`](../catalog.md). Process LPBF, material nickel-based alloy (IN718 unverified). **Fidelity D**: the topology follows the photo of the printed boss in S2 (threaded bore in a round collar with a notch, faceted body, rear spigot, two flat arms with slotted holes), but no size is published and the photo has no scale object; it is scaled from an assumed 7/8 in borescope-plug thread, so every size is an estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`mtu-pw1100g-lpt-borescope-boss.step`](mtu-pw1100g-lpt-borescope-boss.step), [`mtu-pw1100g-lpt-borescope-boss.stl`](mtu-pw1100g-lpt-borescope-boss.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Advances in aerospace applications: MTU produces A320neo borescope bosses with AM](https://www.metal-am.com/articles/mtu-produces-airbus-a320neo-borescope-bosses-with-3d-printing/) (Metal AM, 2016) | copyrighted, cited only | first turbine with AM borescope bosses; nickel-based alloy; EOS machines (page refuses the runner) |
| S2 | [P&W to deliver first entry-into-service jet engine parts produced by AM](https://3dprint.com/55492/pratt-whitney-jet-engine-parts/) (3DPrint.com, 2015-04) | copyrighted, cited only | photo of the printed PW1100G-JM borescope boss (file AM_MTU_Borescope_Boss_PW1100G-JM.jpg): the shape; the LPT case gets borescope bosses for inspecting the case and blading; made by SLM (private copy, not committed) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Shape from the photo published with S2: front collar with the threaded bore and a notched lobe, a faceted body behind it, a round spigot at the back, and two thin arms with obround slots. 2. Scale: the photo has none, so the bore (98 px) is taken as a 7/8 in (22.2 mm) borescope-plug thread, an assumption, giving 0.23 mm/px. 3. Other sizes are pixel measurements times that scale (+-30 %); the body length along the axis is estimated because the axis is foreshortened.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thread` | 22.2 mm | est.: assumed 7/8 in UNJ borescope-plug thread (the scale reference; not published) | unknown (+-30 %) |
| `collar_dia` | 38.5 mm | est.: S2 photo scaled from an assumed 7/8 in (22.2 mm) borescope-plug thread (0.23 mm/px): front collar about 170 px across | +-30 % |
| `collar_len` | 8 mm | est.: S2 photo scaled from an assumed 7/8 in (22.2 mm) borescope-plug thread (0.23 mm/px): machined front ring | +-3 mm |
| `notch_w` | 6.8 mm | est.: S2 photo scaled from an assumed 7/8 in (22.2 mm) borescope-plug thread (0.23 mm/px): anti-rotation notch in the collar's right lobe | +-40 % |
| `body_af` | 34 mm | est.: S2 photo scaled from an assumed 7/8 in (22.2 mm) borescope-plug thread (0.23 mm/px): faceted body across flats | +-30 % |
| `body_len` | 30 mm | est.: collar face to arm plane along the axis (foreshortened in S2's photo) | +-10 mm |
| `thread_depth` | 16 mm | est.: threaded length | +-5 mm |
| `port` | 14 mm | est.: through port for the borescope behind the thread | +-4 mm |
| `spigot_dia` | 20.4 mm | est.: S2 photo scaled from an assumed 7/8 in (22.2 mm) borescope-plug thread (0.23 mm/px): rear spigot about 90 px across | +-30 % |
| `spigot_len` | 8 mm | est.: spigot into the case hole | +-4 mm |
| `arm_t` | 2.7 mm | est.: S2 photo scaled from an assumed 7/8 in (22.2 mm) borescope-plug thread (0.23 mm/px): flat arms about 12 px thick | +-1 mm |
| `arm_w` | 13.6 mm | est.: S2 photo scaled from an assumed 7/8 in (22.2 mm) borescope-plug thread (0.23 mm/px): arm end lobes about 60 px tall | +-30 % |
| `span` | 106 mm | est.: S2 photo scaled from an assumed 7/8 in (22.2 mm) borescope-plug thread (0.23 mm/px): arm end to arm end about 470 px | +-30 % |
| `slot_l` | 19.3 mm | est.: S2 photo scaled from an assumed 7/8 in (22.2 mm) borescope-plug thread (0.23 mm/px): obround bolt slots about 85 px long | +-30 % |
| `slot_w` | 8.6 mm | est.: S2 photo scaled from an assumed 7/8 in (22.2 mm) borescope-plug thread (0.23 mm/px): and 38 px wide | +-30 % |

## What the evidence pins down

- a separate bolt-on boss, not part of the case: threaded borescope bore in a round collar with an anti-rotation notch, faceted body, rear spigot into the case hole, two thin arms with slotted bolt holes (S2 photo)
- SLM nickel alloy on EOS machines for the PW1100G-JM LPT case (S1, S2)

## Still guessed

- all dimensions (scaled from an assumed thread)
- arm angles and the bolt pattern on the case
- **Plausible, not from evidence:** the scale (the thread size is assumed)
- **Plausible, not from evidence:** body length along the axis and the arm plane position (foreshortened in the photo)
- **Plausible, not from evidence:** the hidden back and underside; the thread drawn as a plain minor-diameter bore
- **Plausible, not from evidence:** the right arm's dog-leg drawn in plane (it may also step along the axis)

## Model and FT-1

- Bounding box 119.6 × 39.3 × 38.0 mm, volume 28.5 cm³ (None g in nickel-based alloy (IN718 unverified) by handbook density; 76.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.299x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.289 (up axis z, height 38.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.299 (up axis y, height 39.3 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.174 (up axis y, height 39.3 mm)
- Fine features: none flagged
- Full-size section that fits: the collar with 10 mm of the faceted body (the thread bore and notch) at full size on D40

## Printing it on FT-1

About 115 x 40 x 38 mm as drawn: the whole boss fits FT-1 only at about 0.3x; better, print the arm plane (2.7 mm arms with their slots) lying flat on T3 at full size, or the collar and bore on D40.
