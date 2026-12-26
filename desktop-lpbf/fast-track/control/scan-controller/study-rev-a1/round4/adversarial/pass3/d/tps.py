import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1])
want = ["TP2","TP3","TP15","TP16","TP40","TP41","TP42","TP43","TP44","TP45","U22","J3","D11","R34","C79","U27","Q2","R33"]
pos = {}
for fp in b.GetFootprints():
    r = fp.GetReference()
    if r in want:
        p = fp.GetPosition()
        pos[r] = (p.x/1e6, p.y/1e6)
        pads = [(pd.GetNumber(), pd.GetNetname(), round(pd.GetPosition().x/1e6,2), round(pd.GetPosition().y/1e6,2)) for pd in fp.Pads()]
        print(r, fp.GetValue(), "layer", fp.GetLayerName(), pads)
tp = [k for k in pos if k.startswith("TP4")]
print("pairwise TP4x center distances (mm):")
for i,a in enumerate(sorted(tp)):
    for c in sorted(tp)[i+1:]:
        print(" ", a, c, round(math.dist(pos[a], pos[c]),2))
