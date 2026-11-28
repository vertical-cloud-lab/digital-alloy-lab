# Advanced Materials collection article: build
#
#   make draft    manuscript + SI with line numbers and visible [TBD] markers (default)
#   make clean-pdf  same text, markers hidden (to read the prose as a reviewer would)
#   make refs     rebuild references.bib from tools/refs.tsv and re-check it against Crossref
#   make figs     regenerate the figures that have scripts
#   make atomizer RUNS='<glob of run.yaml>'   Fig. 2/3b and the repeatability check from run records
#   make bofn     rerun the optimizer benchmark's statistics and redraw its two SI figures and Fig. 6b's draft
#                 (needs the benchmark's pinned environment, BOFN_PY; see ../benchmarks/bofn-paper/requirements.txt)
#   make all      refs + figs + draft + clean-pdf
#   make clean    remove LaTeX intermediates
#
# Needs: pdflatex, biber, latexmk (TeX Live with biblatex-chem), Python 3 with requests + matplotlib.

LATEXMK = latexmk -pdf -interaction=nonstopmode -halt-on-error -file-line-error
CLEANDEF = \def\cleanbuild{}

# The optimizer's synthetic benchmark (the BOFN methods work, issue #121) is reported only in this article
# (decision M2, 2026-11-28: folded in, no companion paper). ../benchmarks/bofn-paper/paper_stats.py writes
# paper-stats/ there (numbers.tex: every number as a \stat{key} macro; curves.csv; table-contrasts.tex), and
# paper_figures.py writes figures/figS-bofn-curves and figures/figS-bofn-speedup here. Never edit those by
# hand: `make bofn` reruns both.
BOFN_PY ?= python  # the Python of the benchmark's pinned environment (its requirements.txt)
BOFN_DEPS = $(wildcard ../benchmarks/bofn-paper/paper-stats/*)

.PHONY: all draft clean-pdf refs figs atomizer bofn clean

draft: manuscript.pdf supporting-information.pdf

manuscript.pdf: manuscript.tex references.bib $(wildcard figures/*) $(BOFN_DEPS)
	$(LATEXMK) manuscript.tex

supporting-information.pdf: supporting-information.tex references.bib $(wildcard figures/*) $(wildcard si/*) $(BOFN_DEPS)
	$(LATEXMK) supporting-information.tex

clean-pdf:
	$(LATEXMK) -jobname=manuscript-clean -usepretex='$(CLEANDEF)' manuscript.tex
	$(LATEXMK) -jobname=supporting-information-clean -usepretex='$(CLEANDEF)' supporting-information.tex

refs:
	python tools/build_bib.py
	python tools/check_refs.py

figs:
	python tools/make_figures.py

atomizer:
	python tools/atomizer_analysis.py --runs '$(RUNS)' --out figures/

bofn:
	cd ../benchmarks/bofn-paper && $(BOFN_PY) paper_stats.py && $(BOFN_PY) paper_figures.py
	python tools/make_figures.py

all: refs figs draft clean-pdf

clean:
	latexmk -C manuscript.tex supporting-information.tex
	latexmk -C -jobname=manuscript-clean manuscript.tex
	latexmk -C -jobname=supporting-information-clean supporting-information.tex
