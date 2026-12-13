# EWIRA aileron hinge fitting, strut-based EBM Ti-6Al-4V (Aciturri / MTC, Clean Sky 2): reconstruction

A fitting that attaches the aileron of the EWIRA wing demonstrator (Clean Sky 2 regional aircraft, Airbus Defence and Space as topic manager) to the wing structure and carries its hinge. Aciturri and the MTC redesigned the conventional machined fitting by topology optimization into a strut-based EBM Ti-6Al-4V part, 15 % lighter with about 90 % less waste, backed by a design-allowables coupon program and surface finishing for fatigue, for demonstration in flight testing (S2, S3).

Catalog row `aciturri-ewira-aileron-hinge-fitting` in [`../catalog.md`](../catalog.md). Process EBM, material Ti-6Al-4V. **Fidelity C**: topology from the MTC photo of four printed fittings (S2): four foot pads, A-frame strut legs, two top pads and a central hub with a bore; the scale rests on assuming the foot-pad holes are 1/4 in (about 10 px), so sizes are +-40 %.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`aciturri-ewira-aileron-hinge-fitting.step`](aciturri-ewira-aileron-hinge-fitting.step), [`aciturri-ewira-aileron-hinge-fitting.stl`](aciturri-ewira-aileron-hinge-fitting.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design for additive manufacturing with case studies on aircrafts and propulsion systems (O. Poyraz, M. C. Kushan)](https://doi.org/10.19062/2247-3173.2019.21.23) (Scientific Research and Education in the Air Force (AFASES), 2019) | copyrighted, cited only | the catalog row (EBM Ti-6Al-4V hinge fitting, topology-optimized, milled-and-drilled baseline); its Table 2 shows the original and the AM fitting without dimensions (read through the lab network for the catalog; not used for geometry here) |
| S2 | [EWIRA: External Wing for Regional Aircraft demonstrator](https://www.the-mtc.org/insights/ewira-external-wing-regional-aircraft-demonstrator) (Manufacturing Technology Centre (MTC), c. 2022) | copyrighted, cited only | the photo of four printed fittings (topology: four foot pads, A-frame legs, two top pads, a central hub with a bore); EBM Ti-6Al-4V, topology optimization, strut-based design, 15 % weight reduction, design allowables test program, surface finishing for fatigue, flight-test demonstration planned |
| S3 | [EWIRA project page](https://web.archive.org/web/20240226095400/https://ncam.the-mtc.org/resources/publicly-funded-collaborative-projects/ewira/) (MTC / National Centre for Additive Manufacturing, c. 2022) | copyrighted, cited only | project facts (April 2016 to March 2022, Clean Sky 2, Aciturri, MTC, Caetano Aeronautic, Airbus D&S topic manager); 15 % weight and 90 % waste reduction for the redesigned hinge fitting (search summary) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Topology from S2's photo (four fittings, two machined and polished, one as-built): four round foot pads with a
   hole each, A-frame strut legs, two diamond top pads with holes, a central hub on the long axis.
2. Scale: the only small known-type feature is the foot-pad hole, about 10 px across; assuming 1/4 in (6.35 mm)
   gives 0.635 mm/px, so the fitting is about 125 x 95 x 70 mm over the foot pads (+-40 %).
3. Struts are drawn straight, 7 mm across; the hub is a 29 mm boss with an estimated 12 mm bore.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pad_hole` | 6.35 mm | est.: 1/4 in fastener; about 10 px in S2 — sets the photo scale | +-40 % |
| `foot_span_x` | 101.6 mm | S2 photo (front fitting), scaled at 0.635 mm/px from the assumed 1/4 in foot-pad hole; 160 px between foot centers along the hinge line | +-40 % |
| `foot_span_y` | 73.025 mm | S2 photo (front fitting), scaled at 0.635 mm/px from the assumed 1/4 in foot-pad hole; 115 px across (foreshortened, est.) | +-45 % |
| `height` | 69.85 mm | S2 photo (front fitting), scaled at 0.635 mm/px from the assumed 1/4 in foot-pad hole; 110 px from feet to top pads | +-40 % |
| `foot_pad_dia` | 24.13 mm | S2 photo (front fitting), scaled at 0.635 mm/px from the assumed 1/4 in foot-pad hole | +-40 % |
| `foot_pad_t` | 4 mm | est.: machined foot pads | +-1.5 |
| `hub_od` | 29.21 mm | S2 photo (front fitting), scaled at 0.635 mm/px from the assumed 1/4 in foot-pad hole; the round boss on the hinge axis | +-40 % |
| `hub_len` | 53.975 mm | S2 photo (front fitting), scaled at 0.635 mm/px from the assumed 1/4 in foot-pad hole | +-40 % |
| `hub_bore` | 12 mm | est.: hinge pin / bushing bore; S2 shows a small central hole | +-50 % |
| `strut_dia` | 6.985 mm | S2 photo (front fitting), scaled at 0.635 mm/px from the assumed 1/4 in foot-pad hole; struts about 11 px | +-40 % |
| `top_pad` | 19.05 mm | S2 photo (front fitting), scaled at 0.635 mm/px from the assumed 1/4 in foot-pad hole; diamond top pads about 30 px | +-40 % |

## What the evidence pins down

- EBM Ti-6Al-4V, topology-optimized strut design, 15 % lighter than the conventional fitting (S2)
- the topology: a four-footed strut node with two top pads and a central hub (S2 photo)

## Still guessed

- absolute scale (+-40 %)
- what bolts to the feet and what pins through the hub
- strut diameters
- **Plausible, not from evidence:** the exact strut layout (the photo shows about 16 struts and curved webs, drawn here as 17 straight struts)
- **Plausible, not from evidence:** the hinge bore (12 mm) and which features carry the hinge pin
- **Plausible, not from evidence:** the y spacing of the feet (foreshortened in the photo)

## Model and FT-1

- Bounding box 125.7 × 97.1 × 70.8 mm, volume 62.5 cm³ (277.0 g in Ti-6Al-4V by handbook density; 167.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.212x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.155 (up axis z, height 70.82 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.212 (up axis z, height 70.82 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.154 (up axis y, height 97.14 mm)
- Fine features: none flagged
- Full-size section that fits: one foot pad with the roots of its two legs, full size (about 30 x 25 x 11 mm), on the T3 plate

## Printing it on FT-1

At about 125 x 95 x 70 mm the fitting is too tall for FT-1. Print the whole node at the scale the wrapper reports
(foot pads down; the struts lean less than 45 deg from vertical, so most build without supports), or a full-size
11 mm slice through the feet and legs to test 7 mm struts. The real part is EBM Ti-6Al-4V; an AlSi10Mg print is a
shape check only.
