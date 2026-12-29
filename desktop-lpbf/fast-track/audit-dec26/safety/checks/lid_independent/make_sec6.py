import compare as C
S = []
S.append("""
## 6. Comparison with the audit's tables

Order of work: the audit's tables, scripts and README were opened only after sections 1, 2, 4 and 5 were in this file. The validation runs of section 3 were already running then; their script was not changed afterwards. The audit has two models, so there are two comparisons. I opened the audit's scripts (`burnthrough.py`, `burnthrough_lid_long.py`, `lid_lobe.py`, `lid_cad_height.py`) only to explain the two disagreements below.

**6a. Against the audit's axisymmetric model** (`out/burnthrough-lid-long.md`; 4.96 mm spot, 1.52 and 1.90 mm sheet). Mine is model A at the same spot and thickness.
""")
S.append(C.table_6a())
S.append("""
- **Same verdict in 15 of 16 cases; my through times are 1.06 to 1.43 times the audit's.** No time differs by a factor of 2.
- **The one disagreement on whether a case holds:** 1.90 mm, 225 W, absorptance 0.80. The audit says through at 73 s; mine holds, with the back face steady at 1,673 K (at the solidus).
- **Why.** The audit's axisymmetric model has the emissivity fixed at 0.5 for every absorptance (`EPS = 0.5` in `burnthrough.py`). Mine has emissivity = absorptance, as I was told to assume, and so does the audit's second model. With my model re-run at emissivity 0.5 this case goes through at 95 s, all sixteen verdicts match the audit's, and the time ratios shrink to 1.05 to 1.13 (1.30 for this one, which sits on the threshold). The audit's smaller disc (80 mm radius against my 200 mm) changes nothing. The 5 to 13 % that is left has several small sources that I can name but did not separate: the audit's coarser mesh (0.3 mm by 8 layers), its 298 K start, a linear cp that needs about 2 % less heat to reach the solidus than my table, and a conductivity about 1.5 % lower near melting. All push the audit's times shorter.
- **Which is right.** It is an input, not an error in either model. A face that absorbs 0.80 at 1.07 um because it is sooted or oxidized also emits strongly between 1 and 3 um, where a 1,700 to 2,100 K face radiates, so emissivity 0.8 is the consistent pairing and "holds, with the back face at the solidus" is the better model-A answer for that cell. It is not a safe cell: with emissivity 0.5 it goes through in 73 to 95 s, with 0.3 in 59 s (5.29 mm spot), and with the melt removed (B) in 30 to 62 s.

**6b. The audit's "front melts" and "back starts to melt" columns** (same file).
""")
S.append(C.table_6b())
S.append("""
- **The only times that differ by more than a factor of 2 are in the "front melts" column:** 360 W, 0.35, 1.90 mm (audit 149 s; my heated face is at the solidus at 36 s) and 225 W, 0.60, 1.90 mm (49 s against 24 s). The explanation below uses the first.
- **Why.** The audit's column is the time at which the first cell on the axis (0.3 mm in radius, 0.24 mm deep) is fully liquid, with emissivity 0.5. My column is the time the face itself reaches the solidus, with emissivity 0.35. With the audit's emissivity my face reaches the solidus at 41 s; with the audit's definition as well, my model gives 139 s against its 149 s. Across the table the two models agree within 1 to 7 % on the audit's definition. So the models agree; the definitions do not.
- **What it means.** Read as "when the lid's inner face starts to melt", the audit's column is late by a factor of 1.4 to 2.1 in most rows and by 4 in the marginal one. In one row (225 W, 0.45, 1.52 mm) my face reaches the solidus at 125 s where the audit's column says "not in 300 s". The face starting to melt is the moment the constant-absorptance assumption ends, so the earlier time is the one that matters.

**6c. Against the audit's thin-plate model** (`out/lid_lobe.md` part 1 at 4.96 mm, `out/lid_cad_height.md` mirror rows at 5.29 mm; emissivity = absorptance, as in mine).
""")
S.append(C.table_6c())
S.append("""
- **Same verdict in all 22 cases.** My through times are 0.92 to 0.97 of the thin-plate model's on 1.52 mm and 0.76 to 0.88 on 1.90 mm (its fixed allowance for the drop to the back face is cruder for the thicker sheet). Its "mean molten" times fall between my "heated face fully liquid" and my "through", as they should.

**6d. Against the README's F2 lid table.** The README's cells come from the axisymmetric model (4.96 mm, emissivity 0.5).
""")
S.append(C.table_6d())
S.append("""
What my numbers support in F2:

- Which cells hold and which go through, in 15 of 16 cells, and the times within a factor of 1.06 to 1.43 (mine longer).
- "At 5.3 mm the times are 3 to 35 % longer and the same cases hold": mine are 10 to 23 % longer under A, with the same A verdicts.
- "1.59 and 1.98 mm ... slightly on the safe side": mine are 17 to 48 % longer under A, with the same A verdicts.
- "An oxidized or sooted lid goes in 6 to 30 s at 14 gauge and 3 to 7 s at 16 gauge": at the audit's inputs my model A gives 7.0 to 23 s and 3.0 to 7.0 s. At the CAD spot and the stainless gauge thickness it gives 9.3 to 36 s and 3.8 to 9.5 s. With the melt removed (B) it is 4.0 to 12.5 s and 2.1 to 5.2 s.
- The README's warning that the two audit models "disagree on whether a case holds" at the margin: my runs show the same band of cases (heated face molten, back face just short of melting).

What my numbers do not support, or support only with a caveat:

1. **"14 ga at 250 W, sooted (0.80): 73 s."** That needs emissivity 0.5 on a face that absorbs 0.80. With emissivity 0.80, model A holds (back face 1,628 to 1,673 K); with the melt removed it goes through in 30 to 62 s. "Holds if the melt stays, about a minute if it does not" is what I get.
2. **"16 ga at 225 W, 0.60: back starts to melt at 80 s."** Also an emissivity-0.5 result (mine at 0.5: 100 s). With emissivity 0.60 the back face stays 7 to 55 K below the solidus (1,666 K at 4.96 mm and 1.52 mm; 1,618 K at 5.29 mm and 1.59 mm).
3. **The README puts the gap between its two models down to the model type.** Part of it is that the first uses emissivity 0.5 and the second emissivity = absorptance, which the README does not say anywhere. That is the whole of their disagreement on whether 14 gauge at 225 W and 0.80 holds, and most of the gap at 16 gauge, 225 W, 0.80 (13 s against 21 s; mine 14.5 s and 19.1 s with the two emissivities). At 14 gauge, 360 W, 0.60 (19 s against 31 s) emissivity explains little (mine 21 s and 23 s); there the thin-plate shortcut is the cause.
4. **"Mirror, 14 gauge, 360 W, 0.45: starts to melt after 1 to 3 min, not through in 5."** That describes the back face. The heated face is at the solidus after 7 to 10 s and has a pool after 9 to 14 s. "Not through in 5 min" holds only if the melt stays: with the melt removed it is through in 49 to 99 s.
5. **"A lid that stays clean and bright holds at either gauge."** True in model A for all sixteen runs at 0.35, with three caveats from my runs. At 360 W the heated face melts (solidus after 13 to 21 s on 16 gauge, 36 to 70 s on 14 gauge), so it does not stay bright. On 1.52 mm the whole thickness on the axis is then in the melting range (back face 1,674 to 1,691 K, 36 to 53 K short of fully liquid). With the melt removed, 16 gauge goes through in 68 to 267 s. At 225 W and 0.35 nothing melts (heated face 1,350 to 1,500 K).
6. **The "front melts" column** of `burnthrough-lid-long.md` is late as a time for the face starting to melt (6b).
""")
S.append("""
**6e. The two validations against Braunreuther's tests.** The audit ran its axisymmetric model at absorptance 0.35, 0.60 and 0.80 (`out/validate_burnthrough.md`, opened after my section 3 was written); I searched for the matching value.

| sheet (mm) | power (kW) | beam (mm) | measured (s) | audit: absorptance that would match | mine (model A, Gaussian, same diameter) |
|---|---|---|---|---|---|
| 1 | 1.0 | 16.8 | 13.15 | below 0.35 | 0.31 |
| 1 | 4.5 | 26.1 | 2.94 | below 0.35 | 0.27 |
| 1 | 4.5 | 35.3 | 3.64 | below 0.35 | 0.39 |
| 2 | 1.0 | 26.1 | 37.19 | between 0.60 and 0.80 | 0.70 |
| 2 | 4.5 | 16.8 | 3.45 | below 0.35 | 0.28 |
| 2 | 4.5 | 26.1 | 3.67 | 0.45 | 0.49 |
| 2 | 8.0 | 26.1 | 2.37 | 0.35 | 0.40 |
| 3 | 1.0 | 16.8 | 71.98 | between 0.60 and 0.80 | 0.61 |
| 3 | 4.5 | 26.1 | 5.05 | 0.56 | 0.62 |
| 3 | 4.5 | 35.3 | 7.02 | 0.67 | 0.75 |
| 3 | 8.0 | 26.1 | 2.72 | 0.52 | 0.59 |
| 3 | 8.0 | 35.3 | 3.49 | 0.67 | 0.78 |

- Same pattern, and my values are 0.04 to 0.11 above the audit's where it gives one (my model is a little slower at a given absorptance, as in 6a). The README's summary of its validation (six of twelve between 0.35 and 0.67; the short thin-sheet tests below 0.35; the two long 1 kW tests only between 0.6 and 0.8; "read the 0.60 and 0.80 columns" for a sheet heated in air for half a minute or more) is what I find too.
""")
open("sec6.md", "w").write("\n".join(S) + "\n")
print("sec6 written")
