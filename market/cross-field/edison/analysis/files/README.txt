METAL AM MARKET TABLE AUDIT

Tables:
  derived_fields.csv       Row-level formula and weighted-price checks; raw residuals and rounding allowances.
  unit_reconciliation.csv  Counted units vs. total row, by part and level.
  method_text_checks.csv   Transcribed/checkable arithmetic from total-row text. Background market comparisons are not validations of column values.
  source_key_checks.csv    One record per reference in the draft. Tests key existence only, not source credibility.
  monte_carlo.csv          Spend and faster-qualification percentiles in USD, plus counts/proportions ranked first.
  one_at_a_time.csv        Low/high input and resulting value, plus the rank and leader holding all other inputs at mid.

Reproduction: put the supplied part_volumes.csv and sources.csv in the current directory and run
  python /path/to/reproduce_audit.py
Requires NumPy, pandas and Matplotlib. Outputs are written in am_market_audit/.

The qualification thread's source file was not provided. Mid time and cost are copied from the draft prose; row checks allow rounding in these displayed inputs. For the simulation, those mid values are fixed and only total-row units, AM price and benefit are independently drawn. In sensitivity, time and cost ranges come from the total row, while benefit endpoints are 0.5x and 2x mid. Dollar differences are typed minus recomputed unless the table header states otherwise.
