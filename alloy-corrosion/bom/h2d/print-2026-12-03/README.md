# The corrosion reprint on the H2D's 0.2 mm nozzle, 2026-12-03

Ben asked on [#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7394126961)
for a reprint of the electrode caps, electrode carriers, coupon tray, tube rack and coupon tray lids on
the H2D's 0.2 mm nozzle, in white PETG, with supports, and to see the plate before it was sent. He then
[dropped the tube rack and asked for all seven lids](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7395250428),
and [said go](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7395400803).
A `@claude-print` run sent it at **23:25:32 UTC** (16:25 in Provo) from Bambu Studio, logged in to the
lab account. The timeline, the checks and the Send options are in [`print.json`](print.json); the
thread's [tracking comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7394143104)
has the progress.

| | |
| --- | --- |
| Printer | *BYU VCL H2D - Théoden*: left nozzle 0.2 mm stainless steel, standard flow (prints); right 0.6 mm TPU high flow (unused) |
| Filament | AMS slot A3: white PETG, sliced with the Bambu PETG Basic profile for the 0.2 mm nozzle |
| Plate | textured PEI, 70 °C |
| File | [`../reprint-0.2/h2d-reprint-0.2.gcode.3mf`](../reprint-0.2/h2d-reprint-0.2.gcode.3mf) at 14a86a2, from [`../make_h2d_reprint.py`](../make_h2d_reprint.py) |
| Sent | that file's G-code-only copy (sha256 `4bae28ed…`, plate G-code MD5 `d195f869…`). It isn't committed, because [`../gcode_only_3mf.py`](../gcode_only_3mf.py) rebuilds it byte for byte from the file above |
| Pieces | 13: five P03 lids (-006), one P04 (-008), one P05 (-010), the P06 coupon tray, two P01 electrode caps, three P02 carriers |
| Estimate | 26 h 42 min, 97.5 g, 215 layers of 0.1 mm. One pause, before layer 57 (z 5.7), for 14 magnets, 851 min after layer 1 starts by the G-code; then 743 min more |

## The plate before Send

| 22:40:41, the first frame | 23:20:49, after Ben's go | 23:24:52, right before Send |
| --- | --- | --- |
| ![](frame1-224041Z.jpg) | ![](frame2-232049Z.jpg) | ![](frame3-232452Z.jpg) |

The plate is clear in all three frames. The four thin outlines of rectangles in the front centre are
marks in the plate's surface, the same as in the [1 Dec frames](../print-2026-12-01/). The last frame
was taken because the Send dialog had been open for three minutes, so the run closed it, took a new
frame and opened it again. Compared over the plate, after blurring and matching exposure, the three
frames differ by at most 4.9/255 on average.

## Studio's preview of the file it sent

![Studio's preview of the G-code-only file](studio-preview.png)

Studio opened the G-code-only copy in its preview-only mode: 1 d 2 h 42 min, 97.48 g, with the pause
marked on the layer slider. *Print plate* sent that file as it is, so nothing was sliced in the GUI.

## The pause: 14 magnets

The G-code puts the pause about 14.2 h after layer 1 starts. On 1 Dec this H2D ran 7 % behind its
estimate. Layer 1 started at 23:44:24 UTC, so the pause should come between about 06:55 and 07:55
in Provo on Thursday 4 Dec (13:55–14:55 UTC). Follow
[the H2D plate's pause steps](../README.md): a 4 × 2 mm magnet (B08) in each pocket, two per lid,
**same pole up in every lid**, each fixed with a small drop of cyanoacrylate. Wipe off any PETG string
or blob hanging from the nozzle, then press *Resume*. The print then needs about 12.4 h more, or about
13.2 h if it runs as slow as on 1 Dec.

**Mark the two calibration lids before taking them off the plate:** the -008 lid (P04) is second from
the right in the front row, and the -010 lid (P05) is at the right end.

## The extruder switch

At 22:54:36, while finding which side the 0.2 mm nozzle was on, the run clicked the Left/Right switch
in the extruder panel of Studio's Device page, taking it for a display toggle. It is a printer
control: Studio showed *Switching…*, so the printer may have changed which nozzle was lowered. The
printer was idle and cold, and nothing else on the control panel was touched. The job's start G-code
selects the left nozzle itself, and the job heated only the left nozzle.

## The first layer

![Layer 1 at 23:44:42 UTC](layer1-234442Z.jpg)

Layer 1 started at 23:44:24 UTC, 18.9 min after Send. Before it, the printer checked the bed for
foreign objects, changed filament, calibrated the flow, cleaned the nozzle, levelled the bed and ran
its vibration compensation. The bed is up at the nozzle here, and the textured PEI plate's
PLA/ABS/PETG label shows at its right edge.
