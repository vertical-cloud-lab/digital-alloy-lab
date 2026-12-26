# Round 2 with the one fix: the three files to upload

Round 2 needs one change before it can be ordered: U50's part number in the BOM (finding 1 in
[`../../REPORT.md`](../../REPORT.md)). The BOM here has that change, so nobody has to apply a patch to place the
order. Nothing in `round2/` or `kicad/` was edited.

| File for JLCPCB's form | Where it is | sha256 |
|---|---|---|
| Gerbers and drill files | [`../../../../round2/rev-a1-round2-gerbers.zip`](../../../../round2/rev-a1-round2-gerbers.zip), as it is | `35dfa721128c30fc9e6af96ff514620f868eea2ab83a303e4db56a77541c453a` |
| BOM | [`scan-controller-bom.csv`](scan-controller-bom.csv), in this folder | `01e9e5adcba75e5d4f7c2bf0d0d75b5e1d2c98e59f48932df84b7d5463443d33` |
| Placement file | `kicad/out/jlc/scan-controller-cpl.csv`, the released one, as it is | `7602cc4bb843dab4c83b0eaed2b45e4daff585925f078c4e1bbb5c288aa10887` |

For round 2b instead, the zip is [`../round2b/rev-a1-round2b-gerbers.zip`](../round2b/rev-a1-round2b-gerbers.zip)
(sha256 `97aa582f47e9cf8ad77b0a94b6bf1fff45213219e6e1750b646261c7c90dc31a`), with the same BOM and placement file: no
part moves between round 2 and round 2b.

## The BOM

It is the released BOM (`kicad/out/jlc/scan-controller-bom.csv`) with one line changed:

```
-74LVC1G02,U50,SOT-23-5,C16360
+74LVC1G02,U50,SOT-23-5,C2859595
```

It has 84 rows and 77 part numbers, like the released one. It was written by the repo's own `export.py gerbers jlc`
on `round2.kicad_pcb` with patches 01 and 02 applied in a scratch copy
([`../make_order_files.sh`](../make_order_files.sh)), at 11:27 UTC on 2026-12-25, and again at 11:48 UTC with the
repo's resolver run live first (`RESOLVE=1`): the same file both times, byte for byte. Applying patch 01 to the
released BOM by hand gives the same file too.

The live run read every line's stock at 11:48 UTC and raised no stock flag. Its only notes are the Pico 2's:
Standard assembly only, and X-ray inspection.

## What the export's gate said

[`ORDER-CHECKS.md`](ORDER-CHECKS.md) and [`order-checks.json`](order-checks.json) are the gate's record from the
11:48 UTC run: passed, on the board with sha256 `5eb25e9adbae…` (round 2's board file). The one override is patch 02's: the
two test pads under the Pico that round 2 leaves without paste on purpose. The placement file the export wrote is
identical to the released one.

The zip hash in that record (`dad9b419…`) is the export's own fresh zip, not round 2's. The two hold the same
plots ([`zip_vs_round2_zip.json`](zip_vs_round2_zip.json)): each Gerber differs in four header lines (the date, the
KiCad build string twice, the project name), each drill file in three header lines, and no other line differs. The export's zip
also has two drill maps (`-drl_map.gbr`), as the zip of the first order did. They are drawings for a person, and
round 2's zip leaves them out; JLC needs neither.

## Still to do by hand on the form

The list is in the report's Answer: via covering "Tented", assembly type Standard, tick all 84 BOM rows, a remark
that the four vias under U1 are intended, and stock read again on the day (`python3 kicad/jlc_parts.py` after
patch 01).
