Rotary bed (estimate; arms taken as one 40 Hz mode, not modeled):

- **R0**: Rotary bed, conditioned, encoder and bearing not mapped, calibrated once per build
- **R1**: R0 with a fiducial fix on table marks every revolution (every 5 min at most), encoder and bearing mapped

| term (1 sigma per exposure, um; office floor) | kind | R0 | R1 |
|---|---|---|---|
| floor vibration | fast | 20.57 | 20.57 |
| galvo repeatability | fast | 0.22 | 0.22 |
| galvo thermal drift | slow | 1.88 | 0.16 |
| galvo long-term drift | slow | 8.66 | 0.09 |
| plate growth | slow | 7.51 | 1.50 |
| on-the-fly timing | fast | 0.58 | 0.58 |
| table angle (encoder) | static | 1.34 | 1.00 |
| bearing runout | static | 1.15 | 2.00 |
| table and arm growth | slow | 0.80 | 0.07 |
| fiducial fix | fiducial | - | 3.00 |
| **stitch mismatch, 2 sigma, office floor (400 um/s)** | | **67** | **59** |
| **stitch mismatch, 2 sigma, quiet floor (100 um/s)** | | **36** | **19** |

R1 against the arms' first mode (2 sigma, office / quiet floor): 20 Hz: 117 / 31 um, 40 Hz: 59 / 19 um, 80 Hz: 31 / 14 um.
