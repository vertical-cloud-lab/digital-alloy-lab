"""Second, independent check of the holder against MK-22b's flange in haas/O12223 (setup C, the clamp-screw hole).

The CAD solid comes from fab/parts.py (PR 504); the holder is a plain cylinder above the drill's stick-out on the
hole's axis. Setup C maps machine X = part x, machine Y = -part z, machine Z = part y (read off the G-code: the
hole is at G54 X24 Y-22 and the part's hole is at x 24, z 22, drilled from y +6 downward).
usage: /tmp/venv/bin/python holder_check_mk22b.py   (from any scratch directory)
"""
import sys, json
sys.path.insert(0, '/tmp/pr504/desktop-lpbf/fast-track/fab')
import cadquery as cq
import parts

pc = parts.mk22_adapter()
solid = pc.solid
bb = solid.BoundingBox() if hasattr(solid, 'BoundingBox') else solid.val().BoundingBox()
print('MK-22b solid bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax))
shape = solid if isinstance(solid, cq.Shape) else solid.val()
out = []
z_bottom = {'T11 3.3 jobber, stick-out 42': (-7.49, 42.0), 'T12 4.5 long, stick-out 92': (-0.75, 92.0)}
for name, (zb, so) in z_bottom.items():
    nose_y = zb + so                      # part y of the holder's nose at the bottom of the hole
    for hd in (22.0, 28.0, 34.0, 42.0, 50.0):   # ER16 mini nut, ER16, ER20, ER25, ER32 nut diameters (nominal)
        # holder: cylinder along part +y from nose_y up 60 mm, on the hole's axis (x 24, z 22)
        cyl = cq.Workplane('XZ', origin=(24.0, nose_y, 22.0)).circle(hd / 2.0).extrude(-60.0).val()
        cb = cyl.BoundingBox()
        common = shape.intersect(cyl)
        vol = common.Volume() if common is not None else 0.0
        out.append(dict(tool=name, holder_d=hd, nose_part_y=round(nose_y, 2), holder_y=(round(cb.ymin, 2), round(cb.ymax, 2)),
                        overlap_mm3=round(vol, 1)))
        print('%-28s holder D%-4.0f nose at part y %.2f (cyl y %.1f..%.1f): overlap with the part %.1f mm3'
              % (name, hd, nose_y, cb.ymin, cb.ymax, vol))
json.dump(out, open('/tmp/audit/desktop-lpbf/fast-track/audit-dec26/mechanical/programs/holder-check-mk22b.json', 'w'), indent=1)
