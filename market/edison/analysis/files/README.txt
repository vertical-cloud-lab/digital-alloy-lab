Market-table audit

Run `python reproduce.py` from a directory containing part_volumes.csv and sources.csv (requires NumPy, pandas and matplotlib). The script writes the tables and figure to market_audit/.

The audit transcribes the directly relevant free-text expressions before evaluating them; the method table retains each original text field. Reference benchmarks that do not purport to be a typed value are not audited as direct equations. No source URLs were opened; sources.csv was used to check that total-row keys resolve.

Formula differences use recomputed minus stored, with a half-dollar tolerance for values stored to whole dollars. Segment differences use counted minus stored. Simulation uses unedited total rows, 10,000 draws, NumPy default_rng seed 2026, and independent draws for units, AM price, and modeled annual benefit, also independent across parts. Qualification time and cost are fixed at their geometric midpoints in the simulation and vary only in the one-at-a-time tests. Rank classes use descending qualification value.

Input SHA-256 fingerprints:
part_volumes.csv: 4ce05a9e49be513114b15622ed2c64296c303746f9bb8fa02e61ff4f4730bfe0
sources.csv: 79a07b5a4a4cc20444f2e595fe16786e12eb398260dd901b42f72a36bcba60d1
