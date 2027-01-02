# Keep pytest out of Xavier's copied code: its test_*.py files are drivers that start runs.
collect_ignore = ["benchmarks/partial_kgfn_xavier"]
