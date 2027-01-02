# Weightlifting adapter: EBM titanium socket overlay and lifting hook in one piece (Walter Reed; laminated into a partial-hand socket): reconstruction

A terminal device for weight training: the overlay is laminated into a partial-hand amputee's carbon-fiber socket, and the hook takes a barbell or dumbbell handle for both pushing and pulling, centered under the residual limb so the lift keeps normal biomechanics.

Catalog row `walter-reed-ebm-ti-weightlifting-hook-socket-overlay` in [`../catalog.md`](../catalog.md). Process EBM (Arcam A1), material Ti-6Al-4V. **Fidelity D**: S1 describes the design (an overlay extruded from the CT-reconstructed socket surface, a hook designed for the barbell position, merged into one piece) and the build (Arcam A1, titanium alloy), with photos and no dimensions. The overlay is drawn as a cylindrical shell segment and the hook as a J of round bar sized for a barbell; all sizes are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`walter-reed-ebm-ti-weightlifting-hook-socket-overlay.step`](walter-reed-ebm-ti-weightlifting-hook-socket-overlay.step), [`walter-reed-ebm-ti-weightlifting-hook-socket-overlay.stl`](walter-reed-ebm-ti-weightlifting-hook-socket-overlay.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Using computed tomography and 3D printing to construct custom prosthetics attachments and devices (3D Print Med 3:15)](https://doi.org/10.1186/s41205-017-0016-1) (Liacouras P, et al., Walter Reed National Military Medical Center, 2017) | CC BY 4.0 (cited only; no figure reproduced) | example 1 and fig. 2a-g: the carbon-fiber socket CT scanned at 1 mm slices and reconstructed; the overlay made by extruding the socket surface; the hook designed in SolidWorks 'with the anatomy of a human hand in mind', centered on the residual limb at the height that keeps proper biomechanics, to mimic the barbell position for pushing and pulling; the two merged into one piece; fit checked in SLA resin, then made on an Arcam A1 EBM machine from titanium alloy; laminated into the socket with carbon fiber; a ratchet strap around the elbow holds the socket on. No dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the design steps and the machine, no sizes.
2. The overlay is a 2.5 mm shell on a 38 mm radius, 70 mm long, wrapping +-42 deg
   around the socket's palm side.
3. The hook is a 10 mm round bar: a 16 mm stem, then a tangent arc wrapping
   215 deg around a 32 mm opening, curling toward the fingers, with a rounded tip and a
   flared collar at its root.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `sock_r` | 38 mm | est.: radius of the socket's outer surface under the overlay (a partial-hand socket around the palm) | +-10 mm |
| `ov_t` | 2.5 mm | est.: overlay shell thickness ('the surface of the socket was extruded', S1) | +-1 mm |
| `ov_l` | 70 mm | est.: overlay length along the socket | +-20 mm |
| `ov_half_ang` | 42 deg | est.: overlay wraps +-42 deg around the socket (about 56 mm of arc) | +-10 deg |
| `bar_d` | 10 mm | est.: hook bar diameter | +-3 mm |
| `stem` | 16 mm | est.: straight stem from the overlay to the start of the hook's curve | +-8 mm |
| `open_d` | 32 mm | est.: hook's inner opening, for a 25-30 mm barbell or dumbbell handle | +-5 mm |
| `sweep` | 215 deg | est.: angle the hook wraps around the bar | +-30 deg |

## What the evidence pins down

- one titanium piece: an overlay shaped to the socket's CT surface and a hook, laminated into the carbon-fiber socket (S1)
- built on an Arcam A1 EBM machine after an SLA fit check (S1)
- the hook is centered on the residual limb, placed for pushing and pulling barbell exercises (S1)

## Still guessed

- every dimension
- the hook's real profile and plane
- the titanium grade (S1: titanium alloy)
- **Plausible, not from evidence:** a cylindrical overlay in place of the patient's socket surface
- **Plausible, not from evidence:** a round-bar J hook in the plane of the forearm, curling toward the fingers
- **Plausible, not from evidence:** the collar at the hook's root
- **Plausible, not from evidence:** all sizes

## Model and FT-1

- Bounding box 53.4 × 82.0 × 53.8 mm, volume 18.6 cm³ (82.4 g in Ti-6Al-4V by handbook density; 49.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.281x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.206 (up axis x, height 53.36 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.281 (up axis x, height 53.36 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.235 (up axis x, height 53.36 mm)
- Fine features: none flagged
- Full-size section that fits: the hook alone (about 52 x 10 x 52 mm) at 0.75 scale on D40, or the overlay flat on T3

## Printing it on FT-1

The adapter is about 70 x 60 x 75 mm and exceeds FT-1's beds. The overlay alone is a curved 2.5 mm shell that fits T3
lying on its edge only as a strip; the hook is a solid round bar that FT-1 can print at reduced scale. Ti-6Al-4V EBM is
the real route; FT-1 stand-ins are 316L or 17-4PH.
