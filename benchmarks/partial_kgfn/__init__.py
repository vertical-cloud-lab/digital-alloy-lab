"""Bayesian optimization of function networks on the lab's LPBF network (issues 343 and 464).

``READING_GUIDE.md`` says what to read and in what order. The code to review is at this level:

- ``lpbf_problem.py``: the LPBF network, its noise and its objective;
- ``saas_network.py``: SAAS node GPs, the network's posterior with aligned draws, its expected
  improvement, and the recommendation;
- ``eifn_lpbf.py``: EIFN, one evaluation at a time, on new or already made powder;
- ``pkgfn_lpbf.py``: pKGFN, one group of experiments at a time.

The subfolders are not needed to follow the methods: ``batch/`` is the batch (q > 1) benchmark
and the other ways of handling the MCMC draws, ``port/`` the port of frazier-lab/partial_kgfn to
current BoTorch, ``extras/`` probes and plots, ``orc/`` the supercomputer runs, their command
lines, analyses and results, and ``video/`` the video.
"""
