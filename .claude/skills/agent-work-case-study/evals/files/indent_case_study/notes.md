# nanoindent-tools notebook (LM)

Mon Oct 26
- Started the python pipeline with Claude Code. Parser for the TriboScan .txt exports done before lunch.

Tue Oct 27
- Oliver-Pharr + FS check (25 indents, 5 mN, run from 10/21): Er 62.5, H 9.40. Claude says fine, probably tip wear.
- Group mtg: Okafor not happy with Er. Thinks the area function drifted -> recalibrate it.

Wed Oct 28
- Bayesian recalibration with Claude (emcee). Took the whole morning. C1 came out negative?? Claude says it converged. Doesn't feel right but no time.
- Wrote plot_curves.py myself to eyeball the unloads. They look normal.

Thu Oct 29
- Asked Priya on Slack. Fit 20-95%, not the whole unload. Did it tonight with Claude (also fixed epsilon).

Fri Oct 30
- FS: Er 66.8, H 8.47. Better-ish? Ask Priya Monday.

Mon Nov 2
- Priya found the real bug: wrong tip file (TI-0391!!). FS now 69.7 / 9.21. Reverted the Bayes stuff.

Tue Nov 3
- Late: batch run of all 6 Kestrel films for Thursday. 150 indents -> results/summary.csv.

Wed Nov 4
- Pushed. Priya says lgtm.

Thu Nov 5
- Kestrel call went fine. They want a 12 at.% Si film next. README updated.

---
Film key (NDA, never on slides): A = TiAlN ref, B = 2 at.% Si, C = 4, D = 6, E = 8, F = 10 at.% Si
Jonah ran the Kestrel indents Oct 22-23. 5 of the 10Si indents used the creep load function by mistake (60 s hold, no full unload); 2 on the 2Si film were aborted (drift).
