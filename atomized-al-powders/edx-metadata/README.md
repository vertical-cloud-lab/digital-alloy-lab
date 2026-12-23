# Wrong beam energy in the Dec 17 EDX headers (issue 159)

All eight spectra from the Dec 17, 2026 EDX session on the atomized Al powders say `#BEAMKV -kV: 15.0`
in their `.msa` headers. The operator set the column to 5 kV, and the Duane-Hunt limit (where the
continuum ends, which equals the landing energy) is 5.04-5.09 keV on every spectrum. The spectra, the
Duane-Hunt fits and the DTSA-II rerun are in `atomized-al-powders/` on branch
`claude/issue-159-20261217-2144`. This folder holds two Edison literature checks on how often SEM and
EDS files record wrong acquisition metadata, and what to do about it.

**Correction (Dec 18).** Ronnie confirmed that the probe current is the only field typed into TEAM; the
kV and the other beam fields come from the instrument, and he had not seen it record a wrong kV before.
So the "typed in, or left from an earlier session" failure that Edison describes below does not fit this
setup as written, and why the header says 15.0 kV is still open. The landing energy is settled, though:
his Al, Si and MgO standards measured at 5 kV (bulk; the Al and Si also conductive) have Duane-Hunt
limits of 5.06-5.11 keV, the same as the powder spectra (see section 0 of [`../README.md`](../README.md)). He made
labeled 5 kV copies of the eight files and quantified them against those standards, as recommended
below.

## The header fields

| Field (EDAX TEAM EDS v4.5 export) | Value in all eight files | Comment |
|---|---|---|
| `BEAMKV` | 15.0 kV | wrong: the spectra end at 5.04-5.09 keV, and the column was set to 5 kV |
| `PROBECUR` | 3.32 nA | the Faraday-cup reading taken before the session, typed in by the operator; it isn't measured per spectrum |
| `REALTIME` | 0.0 s | missing: the real time (and so the dead time) isn't recorded in the export |
| `ELEVANGLE` / `##TakeOff Angle` | 35.0 / 38.7 degrees | two angles that may use different conventions; check against the detector geometry |
| `##Elements` | includes 69 (Tm), 35 (Br), and on some 65 (Tb), 29 (Cu) | automatic peak identification: Br L and Tm M sit on Al K, Tb M on Mg K |

## What Edison found

Answers and full trajectories (redacted with `scripts/edison_redact.py`) are in `edison/`:
[how often metadata is wrong](edison/literature_high_metadata_error_prevalence.md) (high effort) and
[the Duane-Hunt check and what to do with the raw files](edison/literature_duane_hunt_check_and_raw_file_practice.md).

- **No study measures how often EDS files record a wrong beam energy.** The failure is recognized (the
  EDS software writes a kV that was typed in, or left from an earlier session, instead of one read from
  the microscope), but no audit of EDS header fields was found.
- **The nearest numbers are for other fields.** SEM magnification: across 49 instruments the error was
  1.77 % +/- 12.03 % (1 SD), up to 63 %, and a newly installed, uncalibrated SEM read about 9 % high
  ([Postek et al. 1993](https://doi.org/10.6028/jres.098.033); checked against the paper's Table 3).
  Automatic peak identification got major elements wrong in about 3-5 % of tested cases, with
  Br L read for Al K among the recurring confusions ([Newbury 2007](https://doi.org/10.1002/sca.20009),
  [Newbury 2009](https://doi.org/10.1002/sca.20151)). Among papers whose SEM images carry a readable
  instrument banner, 21 % name a different SEM in the text
  ([Richardson et al. 2025](https://doi.org/10.1371/journal.pone.0326754)); that one is about authors,
  not instruments.
- **The column's own high voltage is accurate to a few percent.** Duane-Hunt fits on grounded Cu at a
  nominal 15.0 kV gave 15.03-15.32 keV ([Le Berre et al. 2007](https://doi.org/10.1002/sca.20071)). A
  15 kV header on a 5 keV spectrum is therefore a record-keeping error, not miscalibration. Charging
  would need a steady -10 kV on all four stubs, which the earlier analysis argues against.
- **Why it is rarely caught:** standardless quantification normalizes to 100 %, so a wrong kV gives
  wrong compositions with no warning. Standards-based totals far from 100 % (4-8 % here) and the
  Duane-Hunt check expose it ([Newbury and Ritchie 2015](https://doi.org/10.1007/s10853-014-8685-2);
  [Donovan et al. 2024](https://doi.org/10.1093/mam/ozae044.097) on fitting the limit).

## What to do with the files

- Keep the exported `.msa` files (and the TEAM project) unchanged, with their sha256 sums
  (`MANIFEST.csv` on the Dec 17 branch).
- Record the correction beside them: header 15.0 kV, landing energy about 5.0 keV, the Duane-Hunt fits,
  and the operator's note that the column was at 5 kV. Then set 5 keV in DTSA-II, or make clearly
  labeled corrected copies with a script, never by hand-editing the originals.
- Quantify only against standards measured at the same 5 kV. The Dec 16 standards were measured at
  15 kV, so they can't be paired with these spectra.
- To find the cause, change the SEM's kV and watch whether the kV in TEAM follows. If it doesn't, TEAM
  isn't reading the column and the kV must be entered by hand in each session.

## Rerunning

```bash
pip install edison-client      # in a clean venv; needs EDISON_PLATFORM_API_KEY
python run_edison.py submit    # refuses to resubmit while edison/_task_ids.json exists
python run_edison.py wait      # foreground only
python run_edison.py fetch     # redacts before writing
```
