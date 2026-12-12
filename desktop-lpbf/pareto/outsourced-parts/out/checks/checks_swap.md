# ft_checks with the simplified pieces swapped in (issue 391)

What changes in the assembled machine. Eleven of the 12 simplified pieces leave BYU with the geometry they were drawn with: the holes, slits and notches taken off the vendor's job come back by hand at BYU (simplified.json, "byu"), and an eased tolerance moves no nominal surface. The one shape that changes is the Ø40 substrate disc, MK-05-S: Ø39.60 instead of Ø39.80 in the Ø40.00 bore. So the checks run with every MK-05 part in ft_model cut down to Ø39.60 about its own axis (holes kept), for the states that carry the Ø40 bed.

| state | parts | MK-05 parts swapped | clashes | designed contacts | beam hits | nearest to the beam | as drawn (r3): clashes, beam hits |
|---|---|---|---|---|---|---|---|
| FT-0 | 457 | 1 | 0 | 107 | 0 | Well block, Ø40.00 bore (MK-03) 0.0; Substrate disc Ø39.8 x 6 (MK-05) 0.0 | 0, 0 |
| FT-1 | 551 | 0 | 0 | 137 | 0 | Substrate 112 x 51 x 6 (MK-26) 0.0; Well block 136 x 91 x 40, 112.2 x 51.2 R 2.76 | 0, 0 |
| FT-1 (bed d40) | 544 | 1 | 0 | 134 | 0 | Well block, Ø40.00 bore (MK-03) 0.0; Substrate disc Ø39.8 x 6 (MK-05) 0.0 | 0, 0 |

## MK-09g cut from 3/8 in. plate (OSH Cut): the two trapezoid gussets 9.525 thick instead of 8.0

| state | parts | gussets thickened | clashes | designed contacts | beam hits | contacts with a gusset |
|---|---|---|---|---|---|---|
| S1 | 151 | 2 | 0 | 22 | 0 | 0 |
| S2 | 241 | 2 | 0 | 50 | 0 | 0 |
| FT-0 | 457 | 2 | 0 | 107 | 0 | 0 |
| FT-1 | 551 | 2 | 0 | 137 | 0 | 0 |

## MK-15d as quoted at OSH Cut: bent 0.080 in. sheet on the model's mold lines

| state | parts | clashes | designed contacts | beam hits | quoted part outside the model's |
|---|---|---|---|---|---|
| FT-1 | 551 | 0 | 137 | 0 | 25.71 mm3 of 1539.0 |
| FT-1V | 573 | 0 | 165 | 0 | 25.71 mm3 of 1539.0 |

Nearest parts to each trapezoid gusset that it doesn't bolt to (`g-near`, exact distances; the same in S1, S2, FT-0 and FT-1). "Cut, one side" keeps the drawn face next to the nearest part where it is and puts all 1.525 mm on the other face, with the M5 edge holes drilled 4.0 mm from the kept face instead of on the plate's mid-plane:

| gusset at y | nearest part | drawn, 8.0 thick | cut, centered | cut, one side | grown toward |
|---|---|---:|---:|---:|---|
| -100.6 | Flange-to-beam angle brackets (MK-09) | 1.25 | 0.49 | 1.25 | +y |
| -100.6 | hurrySCAN input plate (Ø48.7 port, facing up) | 2.00 | 2.00 | 2.00 | +y |
| -15.0 | Keep-out: the head's mating plugs and its Ø6 tubes (the cabl | 1.62 | 0.86 | 1.62 | -y |
| -15.0 | +-15 V plug at the head (DB-9) [plug] | 2.42 | 1.66 | 2.42 | -y |
