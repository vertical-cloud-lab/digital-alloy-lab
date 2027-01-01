# FeNC-14 RRDE review: run B (Dec 15) vs run A (Oct 28)

## Short answer

Your data don't show FeNC-14 degrading. Run B was measured on station 2 with a different tip (RRDE-3) and a different reference electrode (SCE-3), but `rrde_analysis.py` processed it with run A's constants: RE-1's +0.267 V, RRDE-1's 0.247 cm² disk and N = 0.37. Given run B's own constants, your script gives E1/2 = 0.805 V and j_lim = 5.65 mA/cm², against 0.800 V and 5.62 mA/cm² in October. The 30 mV and the 20 % come from the analysis, not from the powder.

So: tell your PI before group meeting, hold off on remaking the batch, fix the script, and do the Fig. 3 replicate under matched conditions (details below).

## Run B with its own constants

| | Run A, Oct 28 | Run B as analyzed | Run B, own constants |
|---|---|---|---|
| Station / tip / reference | 1 / RRDE-1 / RE-1 (Ag/AgCl) | treated as station 1 | 2 / RRDE-3 / SCE-3 (sat. calomel) |
| E(RHE) − E(ref) | +0.267 V (10/27) | +0.267 V | +0.302 V (M.K., 12/01) |
| Disk area | 0.247 cm² | 0.247 cm² | 0.196 cm² |
| Collection efficiency N | 0.37 | 0.37 | 0.249 (provisional, see point 3) |
| Loading | 0.61 mg/cm² | 0.61 mg/cm² (as written) | 0.77 mg/cm² |
| Onset at −0.1 mA/cm² | 0.948 V | 0.913 V | 0.954 V |
| E1/2 | 0.800 V | 0.770 V | **0.805 V** |
| j_lim at 0.2 V | −5.62 mA/cm² | −4.48 mA/cm² | **−5.65 mA/cm²** |
| H2O2 at 0.4 V | 3.2 % | 1.45 % | 2.2 % (provisional) |
| n, 0.2–0.6 V | 3.94 | 3.97 | 3.96 (provisional) |
| Tafel slope, 0.83–0.90 V | 86 mV/dec | | 86 mV/dec |

Potentials are vs RHE. The right-hand column uses the same exports and your script's own functions; only the three constants change.

## What went wrong

1. **The reference electrode accounts for the whole 30 mV.** Station 2's cell has SCE-3 in it, not RE-1. M.K. calibrated SCE-3 at +0.302 V vs RHE in 0.1 M HClO4 on 12/01 (station 2 log). Your p. 59 entry and the script both used RE-1's +0.267 V, so every run B potential sits 35 mV too negative on the RHE scale. Corrected, E1/2 goes from 0.770 to 0.805 V.

2. **The disk area accounts for the whole 20 %.** RRDE-1 doesn't fit station 2's rotator, so you used RRDE-3, a ChangeDisk tip with a 5.0 mm GC insert (0.196 cm²). The script divided by RRDE-1's 0.247 cm². 0.196/0.247 = 0.79, which is your 20 % drop (4.48/5.62 = 0.80). Corrected, j_lim is 5.65 mA/cm².

   The data flagged this one. At n ≈ 4 the limiting current is set by O2 transport and rotation rate (Levich), not by how active the catalyst is. A catalyst that loses some of its sites shifts the wave negative but still reaches the same plateau, unless it also starts making much more peroxide, and yours made less. A 20 % lower plateau at n ≈ 4 points to the area, the rotation rate or the O2 saturation.

3. **The collection efficiency is wrong, so the peroxide numbers are too.** N = 0.37 belongs to RRDE-1. RRDE-3's is 0.256 by geometry and was 0.249 as measured in Nov 2025, but its ring was re-polished with 1 µm and 0.3 µm alumina on 9/22 and hasn't been recalibrated. The wiki asks for a new ferricyanide run after any polish coarser than 0.05 µm, and M.K.'s 12/16 note says not to report H2O2 from RRDE-3 until then. With 0.37 the script under-reports run B's peroxide by about a third. With 0.249 it comes to 2.2 % at 0.4 V, and that is still provisional.

4. **The loading was not the same.** Same ink and the same 15 µL, so the same 0.150 mg of catalyst. On a 0.196 cm² disk that is 0.77 mg/cm², 26 % heavier than October's 0.61 mg/cm², which is why the film looked darker and thicker on p. 59. A thicker Fe-N-C film gives a slightly higher E1/2 (more sites per cm²) and less ring peroxide, because peroxide made deep in the film is reduced again before it escapes (see e.g. Bonakdarpour et al., Electrochem. Solid-State Lett. 2008). That fits the +5 mV and the lower H2O2 left after the corrections. A degrading Fe-N-C usually shows the opposite pattern: less activity and more peroxide.

The method file didn't make the runs the same either. It applies the same potentials vs whatever reference is in the cell, so with SCE-3 everything ran 35 mV more positive on the RHE scale: the sweep went from 1.08 to 0.08 V instead of 1.05 to 0.05 V, and the ring sat at 1.25 V instead of 1.22 V (the activation CV shifted too, if it came from the same file). That didn't change the result here, but "same method file" only means "same experiment" when the reference is the same.

Root cause: the script's constants carry the comment "same tip and reference for every run", and p. 59 copied station 1's calibration and loading. The BP-2 export header already says `SCE-3`, `RRDE-3 ChangeDisk` and `0.196 cm2`, so the script could have caught this (fix below).

## How sure I am

- **The catalyst's own redox wave confirms the 35 mV.** Both N2 backgrounds show a small reduction wave from a surface redox couple of the catalyst. It sits at 0.320 V vs RE-1 in run A and at 0.284 V vs SCE-3 in run B. The two are 36 mV apart, which matches the two calibrations (0.302 − 0.267 = 0.035 V). With each run's own calibration, both waves fall at 0.587 V vs RHE and carry the same charge within about 1 %. The double-layer current is also the same, about 0.10 mA at matched RHE potentials. So the same amount of accessible catalyst was on both disks, and the N2 background shows no sign that the surface changed (air oxidation of the carbon would normally grow both).
- **The ORR curves have the same shape.** Normalized to j_lim and shifted by 5 mV, run B lies on run A with an RMS difference of 0.2 % of j_lim. The Tafel slope is 86 mV/dec in both.
- **Run A stands.** RE-1's +0.267 V was measured the day before and confirmed by A.S. on 11/18 (+0.266 V), and RRDE-1's N is less than a year old. Run A's plateau is smooth (0.04 % scatter) and matches run B's after correction, so nothing suggests that the station 1 rotator fault logged on 12/09 was already affecting it on 10/28. The matching plateaus also show that the 25-minute O2 purge was enough. The higher resistance on station 2 (27.1 vs 24.6 Ω, both 85 % compensated) leaves under 3 mV uncompensated in either run. Nothing points to the new acid bottle or the new Nafion lot.
- **These two runs can't rule out a small change.** Per milligram, run B's kinetic current at 0.80–0.90 V is about 9 % lower (2.2 vs 2.4 A/g at 0.85 V), which is about 3–4 mV on the potential axis. That's the direction you'd expect when the same catalyst is spread 26 % thicker and not every extra site gets used, and it's within normal film-to-film scatter. These runs can't exclude a change of a few mV, but they do exclude 30 mV.
- Two inputs weren't measured on the day. SCE-3's +0.302 V is two weeks old, though the N2 wave says it was still right to about 1 mV. RRDE-3's N predates the ring polish.

## What to do next

1. **Before group meeting:** show the corrected table. Add a dated correction to p. 59: the reference was SCE-3 at +0.302 V, the tip was RRDE-3 at 0.196 cm², the loading was 0.77 mg/cm², and the peroxide is pending a new N. Tell your PI before the remake comes up.
2. **Don't make FeNC-15 to replace FeNC-14.** If your PI wants a second batch anyway for batch-to-batch reproducibility, that's a good reason, but measure it on the same station and tip as FeNC-14.
3. **Fix `rrde_analysis.py`** so the tip and reference constants live in each run's entry and get checked against the export header (snippet below). Re-run it; run B should give the right-hand column above.
4. **Do the Fig. 3 replicate under matched conditions.** Run B isn't one: it used a different tip, a 26 % heavier film and a ring that hasn't been recalibrated.
   - Best: station 1 once the rotator is back (~Jan 12), with RRDE-1, RE-1 calibrated against RHE that day, fresh ink and 15 µL. That repeats run A exactly. It is also the clean air-aging test, because everything is the same except that the powder is 11 weeks older.
   - If it can't wait for station 1, use station 2, but first get RRDE-3's N measured (ferricyanide) and calibrate SCE-3 vs RHE in the cell that day. Cast 12 µL (0.12 mg, or 0.61 mg/cm² on 0.196 cm²). Convert the method's potentials to SCE-3: with +0.302 V, sweep 0.745 to −0.255 V, ring 0.915 V, activation −0.302 to 0.798 V. That cell has been running Pt/C since 11/10, so acid-clean it first: a trace of Pt lowers an Fe-N-C film's peroxide yield and raises its activity.
   - A third film, if there's time, makes n = 2 less fragile.
5. **If you still want to know about air aging,** the January station 1 run answers it. From now on, keep an aliquot of each batch under Ar. On XPS, one O 1s spectrum can't show a change by itself. You'd need two samples of known age measured the same way, and the one at the facility has been aging too.
6. **Habit:** on every run's notebook page and in the script's run table, write down the tip, the disk area, N (with its date), the reference electrode and its same-day RHE calibration.

## Script fix

In `RUNS`, give each run its own constants:

```python
    {"run": "A", "date": "2026-10-28", "fmt": "eclab",
     "area_cm2": 0.247, "n_coll": 0.37, "e_to_rhe": 0.267, "ref": "Ag/AgCl",  # RRDE-1, RE-1
     ...
    {"run": "B", "date": "2026-12-15", "fmt": "bp2",
     "area_cm2": 0.196, "n_coll": 0.249, "e_to_rhe": 0.302, "ref": "SCE-3",   # RRDE-3, SCE-3; N is pre-polish
     ...
```

In `analyse()`, use `run["e_to_rhe"]`, `run["area_cm2"]` and `run["n_coll"]` in place of `E_TO_RHE`, `AREA_CM2` and `N_COLL`. Delete the three globals so nothing can fall back to them. Then make `load()` refuse a run whose export header disagrees:

```python
def header_info(path):
    """Disk area (cm2) and reference electrode as written in the export header."""
    with open(path, encoding="latin-1") as f:
        head = f.read(3000)
    area = re.search(r"(?:Electrode surface area|Disk geometric area)\s*:\s*([\d.]+)", head)
    ref = re.search(r"Reference electrode\s*:\s*(.+)", head)
    return float(area.group(1)), ref.group(1).strip()


def load(run):
    for key in ("o2", "n2"):
        area, ref = header_info(os.path.join(EXPORTS, run[key]))
        if abs(area - run["area_cm2"]) > 0.001 or run["ref"] not in ref:
            raise ValueError(f"run {run['run']}: {run[key]} says {area} cm2, {ref}")
    ...  # rest of load() unchanged
```

I tested this against your exports. It reproduces the table above, and when I put run A's constants back on run B it stops with "run B: ... says 0.196 cm2, SCE-3 ...". The headers don't record N or the RHE offset, so those two still depend on the run table being right.

I haven't changed anything in `fenc14_rrde/`.
