# The second gate sweep: the helper's report

This is the report as it came back at 10:42 UTC on Dec 26, 2026, with one HTML escape undone and nothing else
changed. Paths under `/tmp/r6c/` are where things were on the runner: the script is now
[`gate_sweep.py`](gate_sweep.py) in this folder, its output [`run_output.txt`](run_output.txt), and the data-sheet
texts it cites by file and line are not in the repository. What this folder is, and how to run it, is in
[`README.md`](README.md).

---

**Result.** Round 6 has no point in case A or B where the gate could be high (0 of 545,748), provided a TI driver whose lockout has released works normally, as its lockout section says, even below its recommended minimum supply. Without that, round 6 gets 82,488 (A) and 119,541 (B); chain at the end. Round 4 has 252,260 (46 %) in each of A, B and D.

| Round, case | Could be high, of 545,748 | With a working 78L05 (assumed: 4.75–5.25 V out, dropout anywhere in 1.0–2.75 V; the sheet gives 1.7 V typical only), of 100,667 | With exactly 1.7 V dropout, of 39,055 | Where, in volts |
|---|---|---|---|---|
| 4 A, B, D (three identical sets) | 252,260 | 34,217 | 8,003 | +12V_L ≥ 3.5 with +5V_L 1.1–2.6 or 3.7–4.4 at any +3V3; or with +5V_L 2.7–3.6 or 4.5–5.5 at +3V3 0.95–1.60. With a 78L05: +12V_L 3.5–7.1 at any +3V3; any +12V_L ≥ 3.7 at +3V3 0.95–1.60 |
| 4 C, possible | 351,460 | 63,777 | 27,323 | +12V_L ≥ 3.5 and +5V_L ≥ 1.1, with +3V3 ≥ 0.95 (any +3V3 where +5V_L is 1.1–2.6 or 3.7–4.4) |
| 4 C, guaranteed | 35,370 | 10,260 | 7,200 | +3V3 ≥ 2.90, +12V_L ≥ 4.7, +5V_L 2.7–3.6 or 4.5–5.5 (assumed: a 74LVC high no lower than its table row for a lower supply; indicator LEDs drop at least 1.4 V) |
| 6 A | 0 | 0 | 0 | none |
| 6 B | 0 | 0 | 0 | none |
| 6 C, possible | 165,048 | 22,256 | 12,688 | +3V3 ≥ 2.35, +12V_L ≥ 4.7, any +5V_L |
| 6 C, guaranteed | 36,900 | 6,075 | 6,075 | +3V3 ≥ 2.90, +12V_L ≥ 8.0, +5V_L 0–0.8, 2.7–3.6 or 4.5–5.5 (assumed: the same, and U20's high within 0.1 V of its rail) |
| 6 D, possible | 103,740 | 4,472 | 208 | +3V3 ≥ 2.35, +12V_L ≥ 4.7, +5V_L 0–2.6 or 3.7–4.4. With a 78L05: +12V_L 4.7–7.1 only |
| 6 D, certain | 11,385 | 0 | 0 | +3V3 ≥ 2.90, +12V_L ≥ 8.0, +5V_L 0–0.8 |
| 6 A without the proviso | 82,488 | 10,296 | 562 | +12V_L 4.7–5.9, or +3V3 2.35–2.95 with +12V_L ≥ 4.7; and +5V_L 0–2.6 or 3.7–4.4, or +3V3 0.95–1.60 |
| 6 B without the proviso | 119,541 | 22,698 | 6,991 | same supply bands; and +3V3 ≥ 0.95, or +5V_L 0–2.6 or 3.7–4.4 |
| Proviso dropped for U27 too: 4 A, B, D / 6 A / 6 B | 266,131 / 112,053 / 149,106 | 36,779 / 23,436 / 35,838 | 8,062 / 1,292 / 7,721 | adds every point with +12V_L 3.5–4.4 |

**Why round 6 has none.** U20 drives high only if both lockouts may have released, +3V3 ≥ 2.35 V and +12V_L ≥ 4.7 V (C2878299:393-398, 906-929), and its input is above 0.8 V (401-402). From 1.65 V the 74LVC holds GATE_FINAL ≤ 0.1 V (C22046:127, 186), so that input is ≤ 0.08 V; below 1.65 V it can reach 1.31 V, but the input lockout is certain. A low, locked-out or unpowered U20 output is ≤ 2.1 V (36-37, 420, 872-876), so U27 IN+ is ≤ 0.68 V and reads low (limit 1.0 V, C99395:323).

**Other data-sheet lines** (files `/tmp/r6c/ds/txt/lcsc_<number>_*.txt`)
- 6N137S-L, C92651 (also `liteon_6N137-L_series.txt`:202-208): two supply ranges (224-226), LED currents (228-230), VF (261), leakage and low level (293-297, 355-360).
- UCC27517, C99395: lockout (312-315), low in lockout (842), runs down to VOFF (1289-1294), thresholds independent of VDD (320, 1176).
- UCC5304: proper output after release (C2878299:782-791, 902-903, 1180-1182).
- 74LVC1G08: C7666:222, 294. 78L05: C347258:163, 197.

**Assumed where a sheet is silent**
- UCC5304: thresholds given at VCCI 3.3 and 5 V hold down to 2.35 V; a driven low (no maximum given) stays under the 2.1 V clamp (the conclusion needs under 3.1 V).
- UCC27517: "low" in lockout has no level; taken as not high.
- 6N137: outside its two ranges it may conduct, LED lit or not; the LED passes under 250 µA below 0.9 V.
- Internal pull resistors 0.5–2 × typical; external resistors 1 %.
- BSS138P on at 2.0 V, off at 0.7 V (decides no point).
- U11 alone drives ARM; the Pico pin on it is an input.
- Others are marked "assumed" in the table.

**Round 6 has, round 4 lacks**
- A request isolator defined at every voltage of both its supplies. Round 4's 6N137 is undefined below 2.7 V and at 3.6–4.5 V.
- A request that is active-high into a pull-down and independent of +5V_L. In round 4 a low +5V_L itself read as a request.
- Cover for the 74LVC's undefined range: in round 4 a logic rail at 0.95–1.60 V could light both LEDs.

**Round 4 has, round 6 lacks**
- +5V_L as an interlock: under 1.1 V, round 4's gate cannot open at all. In round 6 a missing +5V_L reads as "armed" (NARM low at U27 IN−), so a request alone opens the gate, certainly at ≤ 0.8 V. No such point survives a working 78L05.

**Not determined**
- The laser's gate threshold, and whether its input pulls up.
- What a 6N137 does outside its ranges; the 3.7–4.4 V gap between them holds all 208 of round 6 D's 1.7 V-dropout points.
- The 78L05's dropout at this load.
- Dynamics: fast edges, +5V_L held up by its capacitor, common-mode transients.

**Without the proviso.** Treat a driver between lockout release and its recommended minimum supply (C2878299:218-219, footnote 199-201) as unspecified. Case B at +3V3 3.3 V, +12V_L 5.0 V, +5V_L 3.3 V:
1. ARM lights U21 (supply in range): NARM ≤ 0.6 V, so U27 IN− reads low.
2. U20's input is low, but 5.0 V lies between its lowest lockout (4.7 V) and 6.0 V: its output may be anything up to 5.0 V.
3. R31/R33 make that up to 1.61 V, inside U27's 1.0–2.4 V band: IN+ may read high, and U27, running at 5.0 V, may drive high.

Likewise at +3V3 2.35–2.95 V with any +12V_L ≥ 4.7 V. I kept the proviso because each recommended minimum sits at the top of its lockout band (6.0 against 5.9 V, 3.0 against 2.85 V), so there the part is either locked out or working.

**Script.** `/tmp/r6c/second/gate_sweep.py`; run `python3 -B /tmp/r6c/second/gate_sweep.py` (25 s; checks both design files' wiring first). Adding `--point round6 B 3.3 5.0 3.3 --strict-u20` shows the example. Output is saved in `/tmp/r6c/second/run_output.txt`. Nothing was written in the repository. Against the brief, I ran one read-only `git status` to confirm that.
