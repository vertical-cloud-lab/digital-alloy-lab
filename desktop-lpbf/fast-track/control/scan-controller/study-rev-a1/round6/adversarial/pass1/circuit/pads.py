import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
want = sys.argv[2].split(',')
for fp in b.GetFootprints():
    ref = fp.GetReference()
    if ref in want or any(ref.startswith(w.rstrip('*')) and w.endswith('*') for w in want):
        pos = fp.GetPosition()
        print(f"{ref} {fp.GetValue()} at ({pcbnew.ToMM(pos.x):.2f},{pcbnew.ToMM(pos.y):.2f}) rot {fp.GetOrientationDegrees():.0f} layer {fp.GetLayerName()}")
        for p in fp.Pads():
            pp = p.GetPosition()
            print(f"   pad {p.GetNumber():>3} net {p.GetNetname():<16} ({pcbnew.ToMM(pp.x):.2f},{pcbnew.ToMM(pp.y):.2f}) size {pcbnew.ToMM(p.GetSize().x):.2f}x{pcbnew.ToMM(p.GetSize().y):.2f}")
