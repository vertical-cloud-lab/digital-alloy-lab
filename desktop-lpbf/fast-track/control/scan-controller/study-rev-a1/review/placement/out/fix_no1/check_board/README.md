# The layout review's board checks on round 2b with finding No. 1 fixed

`round2b_no1.kicad_pcb` (one folder up) run through the layout review's check chain,
[`review/layout/scripts/check_board.sh`](../../../../layout/scripts/check_board.sh), in a scratch folder, with the
schematic from `kicad/`, round 2b's rule file and round 2b's board as the reference. Commands, from this review's folder:

```bash
L=../layout; K=../../../kicad; W=/tmp/cb_no1; mkdir -p $W/sch
cp -r $K/*.kicad_sch $K/scan-controller.kicad_pro $K/fp-lib-table $K/lib $W/sch/
cp $L/fixes/round2b/round2b.kicad_dru $W/sch/scan-controller.kicad_dru
kicad-cli sch export netlist --format kicadsexpr -o $W/sch.net $W/sch/scan-controller.kicad_sch
python3 $L/scripts/dump_board.py $L/fixes/round2b/round2b.kicad_pcb $W/round2b.json
bash $L/scripts/check_board.sh out/fix_no1/round2b_no1/round2b_no1.kicad_pcb $W/board $W/sch $W/sch.net $W/round2b.json
```

[`SUMMARY.txt`](SUMMARY.txt) is the printed summary. Every line equals round 2b's own
([`review/layout/fixes/round2b/checks/SUMMARY.txt`](../../../../layout/fixes/round2b/checks/SUMMARY.txt)) except:
353 vias instead of 351; 11 vias between a two-pad part's pads instead of 15; 283 vias within 0.35 mm of a pad
opening instead of 285; 14 track segments on top of another instead of 17; and 12 mm² less pour. The differences
from round 2b's board file ([`against_round2b.json`](against_round2b.json)): C4, C5, D3 and C10 moved, 3 vias
removed and 5 added, 11 track segments removed and 30 added, on +5V, VSYS and GND.
