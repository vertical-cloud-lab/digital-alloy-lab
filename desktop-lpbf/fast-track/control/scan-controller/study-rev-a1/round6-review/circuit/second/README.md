# The laser gate at every supply voltage, a second and independent way

The request asked for each finding that matters to be confirmed a second, independent way. The comparison of
round 4's gate with round 6's is what the verdict rests on, so it was worked out twice.

**Who and how.** A helper (a separate session of the same model) was given the two design files
(`round4/design.py`, `round6/design.py`), the makers' data sheets as text, the parts in each gate chain, each
supply's role, the four cases to count, one threshold whose sheet was not in the folder (Q2, 0.9 to 1.5 V), the grid to use and the rule from the
request ("where a data sheet is silent, assume the worst"). It was told not to open anything else in the
repository. It did not see my scripts in [`../checks/`](../checks/), my results in [`../out/`](../out/), my cold
list or any earlier review. It wrote its own model, in which every node is an interval of voltages, and its own
sweep.

| File | What it is |
|---|---|
| [`gate_sweep.py`](gate_sweep.py) | The helper's script. Two things were changed when it was copied here from the runner's `/tmp`: the path to the study folder is now found from the file's own place, and the run lines and the data-sheet note in its header say where things are. The model is untouched |
| [`results.json`](results.json) | Its counts. Running the copy here gave a file identical to the helper's |
| [`run_output.txt`](run_output.txt) | Everything the copy printed when run here at 11:07 UTC. It differs from the helper's own run in its last line only, the path it wrote to |
| [`NOTES.txt`](NOTES.txt) | The helper's working notes: the two circuits as it read them, the model, and the data-sheet lines |
| [`REPORT.md`](REPORT.md) | The helper's report as it came back |

**Run it** from `round6-review/circuit/`:

```
python3 -B second/gate_sweep.py                                          # about 25 s
python3 -B second/gate_sweep.py --point round6 B 3.3 5.0 3.3 --strict-u20  # one point, every node's interval
```

It reads the two `design.py` files, checks every pin on every gate net against the list its model assumes, and
writes `results.json` beside itself.

**What it found, against mine** (the full table is in [the report](../README.md#a-second-independent-way)):

| Quantity | Mine ([`../out/gate_compare.md`](../out/gate_compare.md)) | This sweep |
|---|---|---|
| Round 6, gate possible with no request, every part good | 0 of 545,748 | 0 of 545,748 |
| Round 4, the same | 256,498 | 252,260 |
| A stuck request with ARM low, at 3.3 V of `+3V3`: round 6 / round 4 | 3,990 / 3,106 | 3,990 / 2,980 |

The two differ by under 2 % on round 4's count and by 4 % on round 4's stuck-request count. The differences are
conventions: whether a value exactly on a threshold counts, and 0.9 V or 1.0 V for the least an optocoupler's LED
needs. This sweep also showed that one of my numbers was wrong (my "not armed" count for round 4), which is
corrected in the report.

**What it is not.** It is a second calculation from the same data sheets, by the same kind of reader, under the
same rule. It is independent of my code and my results, and it is not independent of the data sheets or of the
reading of them that both of us chose (a TI driver inside its lockout band is either locked out or working). The
report gives the counts under the stricter reading too. Nothing here was measured on a board.
