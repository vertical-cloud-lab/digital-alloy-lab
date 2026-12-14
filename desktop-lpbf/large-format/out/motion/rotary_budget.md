Rotary bed (arms from rotary_modal.py's frame FEA; turntable terms are estimates):

- **R0**: Rotary bed, arms cantilevered from a central post, conditioned, encoder and bearing not mapped, calibrated once per build
- **R1**: R0 with a fiducial fix on table marks every revolution (every 5 min at most), encoder and bearing mapped
- **R2**: R1 with each arm also resting on a column outside the annulus

| term (1 sigma per exposure, um; office floor) | kind | R0 | R1 | R2 |
|---|---|---|---|---|
| floor vibration | fast | 8.28 | 8.28 | 1.32 |
| galvo repeatability | fast | 0.22 | 0.22 | 0.22 |
| galvo thermal drift | slow | 1.88 | 0.16 | 0.16 |
| galvo long-term drift | slow | 8.66 | 0.09 | 0.09 |
| plate growth | slow | 7.51 | 1.50 | 1.50 |
| on-the-fly timing | fast | 0.58 | 0.58 | 0.58 |
| table angle (encoder) | static | 3.36 | 1.00 | 1.00 |
| bearing runout | static | 3.51 | 2.00 | 2.00 |
| table and arm growth | slow | 0.80 | 0.07 | 0.07 |
| fiducial fix | fiducial | - | 3.00 | 3.00 |
| **stitch mismatch, 2 sigma, office floor (400 um/s)** | | **43** | **26** | **12** |
| **stitch mismatch, 2 sigma, quiet floor (100 um/s)** | | **36** | **13** | **12** |
| first mode of the arms (Hz) | | 54 | 54 | 139 |

R1's 2 sigma mismatch (office / quiet floor) against the fiducial fix (1 sigma): 1 um: 25 / 10 um, 3 um: 26 / 13 um, 6 um: 30 / 20 um, 8 um: 34 / 25 um, 10 um: 38 / 30 um.

R2's 2 sigma mismatch (office / quiet floor) against the fiducial fix (1 sigma): 1 um: 9 / 8 um, 3 um: 12 / 12 um, 6 um: 19 / 19 um, 8 um: 24 / 24 um, 10 um: 30 / 29 um.
