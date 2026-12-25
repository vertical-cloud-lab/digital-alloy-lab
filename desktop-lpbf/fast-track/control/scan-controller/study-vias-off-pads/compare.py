"""STUDY: compare the study board with the released one: parts, pad nets, copper reach per net, track widths."""
import json, pathlib, sys
import pcbnew
from collections import Counter, defaultdict
H = pathlib.Path(__file__).resolve().parent
a = pcbnew.LoadBoard(str(H.parent / "kicad" / "scan-controller.kicad_pcb"))
b = pcbnew.LoadBoard(str(H / "scan-controller-STUDY.kicad_pcb"))
mm = pcbnew.ToMM
def parts(x): return {f.GetReference(): (f.GetPosition().x, f.GetPosition().y, f.GetOrientationDegrees(), f.GetValue(), f.IsFlipped()) for f in x.GetFootprints()}
def pads(x): return Counter((f.GetReference(), p.GetNumber(), p.GetNetname(), p.GetPosition().x, p.GetPosition().y) for f in x.GetFootprints() for p in f.Pads())
print("parts identical (place, angle, value):", parts(a) == parts(b), len(parts(b)))
print("pads and their nets identical:", pads(a) == pads(b), sum(pads(b).values()))
def stats(x):
    L, V, W = defaultdict(float), Counter(), defaultdict(lambda: 1e9)
    for t in x.GetTracks():
        n = t.GetNetname()
        if t.GetClass() == "PCB_VIA": V[n] += 1
        else: L[n] += mm(t.GetLength()); W[n] = min(W[n], mm(t.GetWidth()))
    return L, V, W
(La, Va, Wa), (Lb, Vb, Wb) = stats(a), stats(b)
print("vias", sum(Va.values()), "->", sum(Vb.values()), "| track mm", round(sum(La.values())), "->", round(sum(Lb.values())))
print("narrowest track got narrower:", {n: (Wa[n], Wb[n]) for n in Wb if Wb[n] < Wa[n] - 1e-6 and n in Wa} or "none")
print("biggest length changes:", sorted(((round(Lb[n] - La[n], 1), n) for n in Lb), reverse=True)[:8])
