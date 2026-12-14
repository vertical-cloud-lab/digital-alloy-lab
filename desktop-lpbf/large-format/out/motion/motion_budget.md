Set-ups:

- **G0**: Gantry as first drawn: 2 m steel bridge 1.4 m above the carriages (Z on the gantry), 8 heads, calibrated once per 8 h, scale not mapped, no temperature control
- **G1**: G0 with a fiducial fix every pass, a mapped scale and a conditioned enclosure
- **G2**: G1 with the bridge 0.6 m above the carriages (Z moved to the bed)
- **G3**: G1 (tall bridge) with active galvo correction of measured head-to-bed vibration
- **G4**: CFRP bridge 0.6 m up, conditioned, but no fiducials (calibrated once per 8 h)
- **F0**: Fixed galvo array on a stiff frame (one mode at 80 Hz), water-cooled scanners, calibrated once per build
- **F1**: F0 with a fiducial fix every 5 min

| term (1 sigma per exposure, um; office floor) | kind | G0 | G1 | G2 | G3 | G4 | F0 | F1 |
|---|---|---|---|---|---|---|---|---|
| floor vibration | fast | 26.88 | 26.88 | 3.96 | 1.29 | 9.76 | 10.18 | 10.18 |
| X drive ripple | fast | 1.99 | 1.99 | 0.37 | 1.99 | 0.32 | - | - |
| leveler drag | fast | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 | - | - |
| on-the-fly timing | fast | 0.06 | 0.06 | 0.06 | 0.06 | 0.06 | - | - |
| speed changes | fast | 0.11 | 0.11 | 0.02 | 0.11 | 0.01 | - | - |
| galvo repeatability | fast | 1.10 | 1.10 | 1.10 | 1.10 | 1.10 | 1.10 | 1.10 |
| galvo thermal drift | slow | 15.30 | 0.32 | 0.32 | 0.32 | 3.82 | 3.82 | 0.32 |
| galvo long-term drift | slow | 19.05 | 0.20 | 0.20 | 0.20 | 19.05 | 19.05 | 0.20 |
| bridge bow (gradient) | slow | 9.64 | 0.16 | 0.16 | 0.16 | 0.08 | - | - |
| bridge growth vs bed | slow | 6.75 | 0.11 | 0.11 | 0.11 | 0.06 | - | - |
| X scale | static | 1.15 | 1.00 | 1.00 | 1.00 | 1.00 | - | - |
| Abbe (pitch, yaw) | static | 1.15 | 1.00 | 1.00 | 1.00 | 1.00 | - | - |
| plate growth | slow | 7.51 | 1.50 | 1.50 | 1.50 | 7.51 | 7.51 | 1.50 |
| fiducial fix | fiducial | - | 3.00 | 3.00 | 3.00 | - | - | 3.00 |
| **1 sigma per exposure** | | **39.0** | **27.2** | **5.5** | **4.5** | **23.1** | **23.2** | **10.8** |
| **stitch mismatch, 2 sigma, office floor (400 um/s)** | | **110** | **77** | **16** | **13** | **65** | **66** | **30** |
| **stitch mismatch, 2 sigma, quiet floor (100 um/s)** | | **82** | **23** | **11** | **12** | **60** | **59** | **12** |
| first mode (Hz) | | 15 | 15 | 39 | 15 | 48 | 80 | 80 |
| turn deflection / settle to 1 um (um / s) | | 22 / 1.6 | 22 / 1.6 | 3 / 0.2 | 22 / 1.6 | 2 / 0.1 | - | - |

G2's 2 sigma mismatch (office floor) against the fiducial fix (1 sigma): 1 um: 14 um, 3 um: 16 um, 5 um: 19 um, 10 um: 31 um.

Tolerances: 10 um (no flaws), 60 um (flaws start), 150 um gap (porosity up tenfold in angled IN718 walls). Active-correction residual 2 sin(pi f tau) at tau = 0.5 ms: 15 Hz: 0.047, 40 Hz: 0.126, 80 Hz: 0.251.
