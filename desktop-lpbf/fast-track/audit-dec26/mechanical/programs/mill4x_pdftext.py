import sys, fitz
for p in sys.argv[1:]:
    d = fitz.open(p)
    print("=====", p, "pages", len(d))
    for pg in d:
        t = pg.get_text()
        print(t)
