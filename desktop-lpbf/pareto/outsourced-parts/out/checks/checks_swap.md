# ft_checks with the simplified pieces swapped in (issue 391)

What changes in the assembled machine. Eleven of the 12 simplified pieces leave BYU with the geometry they were drawn with: the holes, slits and notches taken off the vendor's job come back by hand at BYU (simplified.json, "byu"), and an eased tolerance moves no nominal surface. The one shape that changes is the Ø40 substrate disc, MK-05-S: Ø39.60 instead of Ø39.80 in the Ø40.00 bore. So the checks run with every MK-05 part in ft_model cut down to Ø39.60 about its own axis (holes kept), for the states that carry the Ø40 bed.

| state | parts | MK-05 parts swapped | clashes | designed contacts | beam hits | nearest to the beam | as drawn (r3): clashes, beam hits |
|---|---|---|---|---|---|---|---|
| FT-0 | 457 | 1 | 0 | 107 | 0 | Well block, Ø40.00 bore (MK-03) 0.0; Substrate disc Ø39.8 x 6 (MK-05) 0.0 | 0, 0 |
| FT-1 | 551 | 0 | 0 | 137 | 0 | Substrate 112 x 51 x 6 (MK-26) 0.0; Well block 136 x 91 x 40, 112.2 x 51.2 R 2.76 | 0, 0 |
| FT-1 (bed d40) | 544 | 1 | 0 | 134 | 0 | Well block, Ø40.00 bore (MK-03) 0.0; Substrate disc Ø39.8 x 6 (MK-05) 0.0 | 0, 0 |
