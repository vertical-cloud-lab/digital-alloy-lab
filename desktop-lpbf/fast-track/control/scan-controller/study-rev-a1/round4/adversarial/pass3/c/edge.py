import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
W, H = 166.0, 100.0
rows = []
for fp in b.GetFootprints():
    for lname, lid in (('CrtYd', pcbnew.F_CrtYd), ('Fab', pcbnew.F_Fab)):
        xs=[]; ys=[]
        for g in fp.GraphicalItems():
            if g.GetLayer() == lid:
                gb = g.GetBoundingBox()
                xs += [pcbnew.ToMM(gb.GetLeft()), pcbnew.ToMM(gb.GetRight())]; ys += [pcbnew.ToMM(gb.GetTop()), pcbnew.ToMM(gb.GetBottom())]
        if not xs: continue
        d = dict(left=min(xs), right=W-max(xs), top=min(ys), bottom=H-max(ys))
        for side, v in d.items():
            if v < 1.5: rows.append((round(v,2), side, fp.GetReference(), lname, fp.IsDNP(), round(min(xs),2), round(max(xs),2)))
for r in sorted(rows): print(r)
