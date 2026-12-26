import sys, pcbnew
from shapely.geometry import LineString, Point, box
for f in sys.argv[2:]:
    b = pcbnew.LoadBoard(f); mm = pcbnew.ToMM
    segs = [t for t in b.GetTracks() if t.GetNetname() == sys.argv[1]]
    print('==', f.split('/')[-1], sys.argv[1], len(segs), 'items')
    edge = box(0, 0, 166, 100).exterior
    for t in segs:
        if t.GetClass() == 'PCB_VIA':
            print('   via', round(mm(t.GetPosition().x),3), round(mm(t.GetPosition().y),3))
        else:
            s = (round(mm(t.GetStart().x),3), round(mm(t.GetStart().y),3)); e = (round(mm(t.GetEnd().x),3), round(mm(t.GetEnd().y),3))
            L = LineString([s, e])
            print('   seg', b.GetLayerName(t.GetLayer()), s, e, 'w', mm(t.GetWidth()), 'edge_dist %.2f' % (L.distance(edge) - mm(t.GetWidth())/2), 'MH2 pad dist %.2f' % (L.distance(Point(5, 93)) - 3.2 - mm(t.GetWidth())/2))
