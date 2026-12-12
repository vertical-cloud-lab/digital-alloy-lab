# Electrical parts library (#352)

The fast-track model's electrical parts, reconstructed from the makers' own CAD, their dimensioned drawings and, where
neither exists, their photos scaled from a known dimension. [`FIDELITY.md`](FIDELITY.md) grades every part (A: the
maker's CAD, B: a dimensioned drawing, C: scaled photos, D: an envelope; none is D) and gives the source and the date
read. [`../../../fast-track/cad/ft_electrical.py`](../../../fast-track/cad/ft_electrical.py) places them in the
fast-track machines.

| Module | What it builds |
|---|---|
| [`geom.py`](geom.py) | the `Item` container (bodies with color keys, named ports: a point and the way a plug comes off), solids, and `route()`: a cable as straight runs joined by true circular bends, so its bend radius is a number the checks read |
| [`catalog.py`](catalog.py) | `SPEC`: every part's numbers, with where they come from |
| [`din.py`](din.py) | the DIN rail, end brackets, terminals, breakers, the Mean Well HDR/DDR supplies, the safety relay, contactors, PLC-RSC relays, the Weidmüller MOS output modules, SSRs on their heat sinks, wiring duct |
| [`supplies.py`](supplies.py) | the enclosed (HRP-600, LRS-350) and DIN (SDR-240) Mean Well supplies, the Zaber brick |
| [`panel_devices.py`](panel_devices.py) | the SOLO and CN708 controllers, the PATLITE stack light; the 22 mm operators (from `idec.py`) |
| [`idec.py`](idec.py) | the interlock station: IDEC's FB3W-413Z box, its XW1E E-stop and HW key switch, button and lamp |
| [`enclosures.py`](enclosures.py) | the control cabinet (Saginaw SCE-24H2408LP, drawn to Saginaw's STEP: its back panel, door, hinges, screw clamps, hasp, keyhole feet) |
| [`computing.py`](computing.py) | the PC, the RTC4 card, the Pi 5 with its HATs on a DIN plate, the DIN boards |
| [`dell_tower.py`](dell_tower.py) | the Dell Pro Tower QCT1250, drawn from Dell's owner's manual: its front, back and top views, its slot plane and card-retention rail (#363, wave 2) |
| [`rtc4.py`](rtc4.py) | the SCANLAB RTC4 PCIe card, its x1 edge and I/O bracket to the PCI Express CEM r2.0, its DB-25 and DE-9 placed from SCANLAB's photo (#363, wave 2) |
| [`mcc_hat.py`](mcc_hat.py) | the MCC 134 and MCC 128 HATs and their stack on the Pi, from Digilent's drawings and STEP files (#363, wave 2) |
| [`el_clip.py`](el_clip.py) | the before-and-after clip of #363's child 6: the RTC4, the RTC4 in its slot from behind, the tower, and the Pi with its HATs, each as drawn at 184e3951 beside today's, under one camera ([unlisted on YouTube](https://youtu.be/-pxKQa6Zbmc), re-rendered by #364's integration with `pl.render()` before each frame; the first upload, [8sLPN_9ydrM](https://youtu.be/8sLPN_9ydrM), held one frame per part) |
| [`fan.py`](fan.py) | the ebm-papst 4414 F fan, its LZ30-4 guard and the bent bracket |
| [`connectors.py`](connectors.py) | D-sub plugs and hoods, IEC C13, RJ45, USB-A, M8, cable glands |
| [`vendor_cad.py`](vendor_cad.py), [`fetch_vendor.py`](fetch_vendor.py) | the makers' files (see below) |

## The makers' files

None of the makers' STEP files used here may be redistributed: Mean Well grants no right to, AutomationDirect's are
for its customers' use, ebm-papst reserves its rights, and IDEC's terms forbid copying its materials. This repo is
public, so it holds only each file's URL, size and sha256 (`vendor_cad.FILES`), and a drawn model of every part made
from the same maker's drawing and from measurements of the STEP. The drawn model is what a fresh checkout builds;
it is grade B or C.

```bash
cd desktop-lpbf/cad
python -m vendor.electronics.fetch_vendor             # download into ~/.cache/digital-alloy-lab/vendor-electronics
python -m vendor.electronics.fetch_vendor --check     # only check what is cached
python -m vendor.electronics.fetch_vendor --from DIR  # copy from a folder you downloaded into by hand
```

With a file in the cache and its sha256 matching, the build swaps the drawn bodies for the maker's solids (grade A)
and keeps the drawn part's ports. A file whose sha256 differs is refused: the maker may have revised it, so measure it
before updating the table. `DAL_VENDOR_CAD=0` builds the drawn models even with the cache present. IDEC's download page
runs in a browser (its button asks IDEC's API with a session token), so fetch those four files by hand from the parts'
CAD tabs on idec.com and use `--from`.

## Fits and checks (#363, wave 2, child 6)

```bash
cd desktop-lpbf/cad
python -m vendor.electronics.fit.sources                   # the sources to /tmp/dal-fit-sources, sha256-checked
python -m vendor.electronics.fit.rtc4_photo                # fit/out/rtc4_photo.json: SCANLAB's photo solved on the CEM
xvfb-run -a python -m vendor.electronics.fit.dell_views    # fit/out/dell_views.json: the tower against Dell's views
python -m vendor.electronics.verify_wave2                  # the HATs against Digilent's STEP files (from the cache)
xvfb-run -a python vendor/electronics/el_clip.py           # the before-and-after clip, to /tmp/el-clip
```

`rtc4_photo` fits the plane of SCANLAB's photo to the CEM's card edges (310 samples, 0.55 px RMS) and reads the
D-subs' axes and the headers from it; `dell_views` renders the tower at the views' scale and scores the openings
(back: IoU 0.874, 445 of 526 matched at 0.09 mm) and the front's I/O inset (IoU 0.931). The overlays go to `/tmp`:
Dell's and SCANLAB's images are not committed.

[`rtc4-slot-clip.png`](../../../fast-track/img/electrical/rtc4-slot-clip.png), a frame of the clip: the RTC4 in its slot from behind, at 184e3951 (left: its bracket at the rear panel) and now (right: the slot plane 10.57 inside the panel, between the covers).

## Renders

`python desktop-lpbf/fast-track/cad/ft_electrical.py parts` (under `xvfb-run`) draws every part alone:
[`parts-drawn.png`](../../../fast-track/img/electrical/parts-drawn.png) as the repo draws it, and
[`parts-maker.png`](../../../fast-track/img/electrical/parts-maker.png) with the makers' files from the cache.
