import sys, pcbnew
MM=1e6
for path in sys.argv[1:3]:
    b=pcbnew.LoadBoard(path)
    out=[]
    for r in sys.argv[3:]:
        fp=b.FindFootprintByReference(r); f=fp.Reference()
        out.append((r, round(fp.GetPosition().x/MM,2), round(fp.GetPosition().y/MM,2), "text", round(f.GetPosition().x/MM,2), round(f.GetPosition().y/MM,2), "visible", f.IsVisible(), b.GetLayerName(f.GetLayer())))
    print(path.split("/")[-2], out)
