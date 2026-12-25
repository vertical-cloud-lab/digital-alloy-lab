"""Collect checks.json and wicking.json into results.json (the summary table as data). Usage: python -I results_json.py <out_dir>"""
import json, sys
from pathlib import Path
out = Path(sys.argv[1])
c = json.load(open(out / 'checks.json')); w = json.load(open(out / 'wicking.json'))
vp = c['via_in_pad']; s = c['silk']
res = dict(
    what='JLCDFM results on the released scan controller Gerbers (zip sha256 5414f062...8828), issue 551, 2026-12-25',
    labels='distances measured from the Gerbers and drill file; refs and nets from kicad/scan-controller.kicad_pcb (read only); solder numbers are an estimate (model)',
    items=[
        dict(item='Via placed within a pad', jlcdfm='warning, 203 results on top copper',
             found=f"{vp['counts']['via hole touches an SMD pad (Dec 23 definition)']['vias']} of {vp['vias_total']} vias in {vp['counts']['via hole touches an SMD pad (Dec 23 definition)']['pads']} SMD pads, all same net, open on top, tented bottom, unfilled; 287 under paste",
             counts=vp['counts'], reproduced=False, matters='yes: assembly yield (starved, voided or bridged joints)',
             action='accept for this order; inspect the bottom side and the gate-chain joints at 10x before power-up; next revision: vias off pads or filled and capped'),
        dict(item='Via to pad', jlcdfm='2 shown: 0 and 0.03 mm',
             found='0.03 mm: GND via at (101.037, -39.549), hole edge 0.032 mm from D5 pad 1 (GND); 0 mm: 18 vias whose ring touches a same-net pad (9 at 0.000, 9 within 0.002 mm); 14 vias partly in a pad',
             closest_different_net_mm=c['via_to_pad']['closest_different_net'][0]['ring_to_pad'],
             closest_different_net=c['via_to_pad']['closest_different_net'][0], matters='no (same net, not a short)', action='none'),
        dict(item='Mask opening to trace', jlcdfm='1 shown: 0.03 mm',
             found=f"{len(c['mask_to_trace']['within_0p05'])} same-net tracks within 0.05 mm of their own pad's opening (mask expansion 0), e.g. D5:1 GND 0.032, U34:3 0.027, U53:3 0.027, U12:8 0.003; none exposed",
             closest_different_net_mm=c['mask_to_trace']['closest_different_net'][0]['dist'], matters='no', action='none'),
        dict(item='Through-hole to SMD spacing', jlcdfm='19 shown, closest 1.43 mm',
             found='reproduced: pad edge to pad edge < 2.0 mm, mounting holes excluded: 19 pairs, closest 1.425 mm (J4:1-4 to R41-R44 pad 1, same nets); 6 different-net pairs at 1.51-1.99 mm',
             pairs=c['th_to_smd']['component_pairs_below_2mm'], matters='no: THT pins soldered from the bottom; no bottom-side SMD parts',
             action='none; look for solder balls near J3, J4, J7, JP1, JP2 at inspection'),
        dict(item='Silkscreen to pads and holes', jlcdfm='red, count not given',
             found=f"legend already clipped by KiCad at every mask opening ({s['clipped_by_kicad_mm2']} of {s['legend_area_mm2']} mm2); {s['touching_mask_opening']} items touch an opening, {s['within']['0.15']} within 0.15 mm; clipped: {s['clipped_by_kind']} (79 labels and the board-level gate-permit frame, which crosses the J9 pin 1-2 and J7 pin 4 holes); {len(s['over_via_holes'])} items over tented via holes",
             polarity_or_pin1_marks_clipped=len(s['marks_clipped']), matters='no', action='none; check polarity against the Dec 23 placement CHECKLIST'),
    ],
    via_in_pad_model=dict(summary=w['summary'], assumptions=w['assumptions'],
                          most_at_risk=[{k: q[k] for k in ('rank', 'ref', 'pad', 'net', 'footprint', 'solder_mm3', 'barrel_over_solder_nom', 'barrel_over_solder_max', 'lost_sealed_bottom_nom', 'gap_to_other_net_mm', 'nearest_other_net', 'hole_frac_in_pad', 'gate_chain')} for q in w['joints'] if q['bridge_consequence'] == 'high'],
                          u57_pins_4_5=[{k: q[k] for k in ('ref', 'pad', 'net', 'solder_mm3', 'barrel_mm3_nom', 'barrel_mm3_max', 'barrel_over_solder_nom', 'barrel_over_solder_max', 'lost_sealed_bottom_nom', 'gas_room_to_peak_mm3', 'gas_after_melt_mm3', 'gas_after_melt_sphere_mm', 'gap_to_other_net_mm', 'nearest_other_net')} for q in w['joints'] if q['ref'] == 'U57' and q['pad'] in ('4', '5')]),
)
json.dump(res, open(out / 'results.json', 'w'), indent=1)
print('ok', len(json.dumps(res)))
