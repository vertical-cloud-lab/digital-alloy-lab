#!/usr/bin/env python3
"""Search PDFs (untrusted) for patterns; print page number and a short snippet. Usage: pdfgrep.py <pdf> <regex> [maxhits]"""
import re, sys
import fitz
doc = fitz.open(sys.argv[1]); rx = re.compile(sys.argv[2], re.I); mx = int(sys.argv[3]) if len(sys.argv) > 3 else 8
n = 0
for i, pg in enumerate(doc, 1):
    t = re.sub(r'\s+', ' ', pg.get_text())
    for m in rx.finditer(t):
        print(f'p{i}: ...{t[max(0, m.start()-120):m.end()+200]}...'); n += 1
        if n >= mx: sys.exit()
