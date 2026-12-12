"""First version (v1) of the desktop LPBF: which machined parts it needs, and how they split into shop packages.

Reads `analysis/out/machining/hours.csv` (hours.py's 76 machined parts of the default M50 model, 4th-axis plan) and
`drawings/index.csv` (the 182 part sheets), and writes `analysis/out/execution/v1_parts.csv` and
`analysis/out/execution/v1_packages.md`. See execution-plan.md section 1 and 3.

v1 is B3 only (three flat sub-size E8 bars; tracks and cubes on the same 112 x 51 mm plate), worked by hand. It drops
the M50's own parts (B3 replaces them), the parts only the robots use, and keeps the rest of the default model.
B3's parts and the L reservoir's are not in hours.py's inventory (it reads the default model), so their hours here are
estimates scaled from the M50's matching parts: they are marked `est`.

Run from desktop-lpbf/:  python analysis/execution/v1_packages.py
"""
import csv
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
HOURS = ROOT / "analysis/out/machining/hours.csv"
INDEX = ROOT / "drawings/index.csv"
OUT = ROOT / "analysis/out/execution"

# hours.csv slugs (by prefix) that v1 defers.
M50_ONLY = [  # B3 takes their place in v1; they come back with the M50 in v1.1
    "build_module_m50", "module_m50_bottom_flange", "module_m50_handle", "zero_point_arms_m50", "build_plate_m50",
    "heater_block_m50", "macor_standoff_rings_m50", "piston_head_m50", "hollow_piston_rod_m50", "rod_end_m50",
    "striker_disc_m50", "port_insert", "field_stop_aperture_m50", "reservoir_m_lid", "reservoir_m_pull_tab",
]
ROBOT_ONLY = [  # used only by the robots (A1's bin sensor goes with the robot's step-confirm sensors)
    "apriltag_plates", "guard_door_handle_for_the_robot", "door_drive_bracket", "blade_cartridge_grip_fin",
    "overflow_bin_grip_fin", "overflow_bin_sensor_bracket",
]

# Work packages, by machine type, material and tolerance (execution-plan.md section 3).
PACKAGES = {
    "A": "Chamber shell and seal parts: 6061, 4th axis or 5-axis, O-ring glands, Ra 0.8 um seal faces, many inserts",
    "B": "B3 module and zero-point parts: 316L block with a wire-EDM bore, 316L weldments, 6061 heater stack, Macor",
    "C1": "Large plates: MIC-6 base plates, optics bridge and its welded posts, chamber legs (needs >= 30 in. of X travel)",
    "C2": "Small 6061 brackets and blocks: Z, recoater, layer light, door hardware, reservoir L (3-axis, general tolerance)",
    "D": "Mechanisms: the overflow bin's cam set and the door balance (17-4 PH, 303, acetal and their 6061 brackets), one shop for the fits",
}
PKG_A = [
    "process_chamber_body", "chamber_floor_plate", "chamber_lid", "chamber_door", "cover_slide_drawer",
    "window_flange", "window_retaining_ring", "camera_viewport_adapter", "camera_window_retaining_ring",
    "lp_blanking_cap", "lw_window_clamp_ring", "bw_window_clamp_frame", "recoater_feedthrough_spacer_ring",
    "recoater_floating_bearing_housing", "metering_base",
]
PKG_C1 = ["base_plate_process", "base_plate_gas", "optics_bridge_6061", "optics_bridge_posts", "chamber_legs"]
PKG_D = ["overflow_bin_cam", "overflow_bin_crank", "overflow_bin_shaft_front", "door_balance"]
PKG_B_FROM_HOURS = ["zero_point_module_plates", "zero_point_posts", "zero_point_valve_bracket"]

# B3's parts and the L reservoir's, with hours scaled from the M50's matching row (est).
B3_EST = [
    # (drawing, part, analog slug prefix or None, hours, material, note)
    ("DLP-040", "Build module B3: port plug, flange and body, one 316L block (wire-EDM bore 112.52 x 51.4, R5)",
     "build_module_m50", 9.0, "ss316l", "milling only; the bore's 5-8 h of wire EDM is bought outside (BOM B1)"),
    ("DLP-051", "Module B3 bottom flange: gland plate (316L)", "module_m50_bottom_flange", None, "ss316l", ""),
    ("DLP-052", "Module B3 handle (6061)", "module_m50_handle", None, "al6061", ""),
    ("DLP-066/067", "Zero-point arms B3, right and left (6061)", "zero_point_arms_m50", None, "al6061", ""),
    ("DLP-045", "Build plate B3 (112 x 51 x 10, 6061-T6, pull stud), four for back-to-back builds",
     "build_plate_m50", 6.5, "al6061", "no bayonet; +1.5 h for three more plates in the same setups"),
    ("DLP-096", "Heater block B3 (6061-T6, six cartridge bores, four plunger holes)", "heater_block_m50", None, "al6061", ""),
    ("DLP-101/102", "Macor standoff rings B3", "macor_standoff_rings_m50", None, "macor", ""),
    ("DLP-060", "Piston head B3 (6061-T6, PTFE wiper and scraper grooves)", "piston_head_m50", None, "al6061", ""),
    ("DLP-049", "Hollow piston rod B3 (316 tube, welded into the rod end)", "hollow_piston_rod_m50", None, "ss316l", ""),
    ("DLP-110", "Rod end B3 (316L feedthrough block, seven weld-in feedthroughs)", "rod_end_m50", None, "ss316l", ""),
    ("DLP-065", "Striker disc B3 (416, hardened)", "striker_disc_m50", None, "steel", ""),
    ("DLP-113", "Field-stop aperture, B3 insert (80 x 37 slot)", "field_stop_aperture_m50", None, "al6061", ""),
    ("DLP-160", "Reservoir L lid with handle (6061)", "reservoir_m_lid", None, "al6061", "package C2"),
    ("DLP-161", "Reservoir L pull tab (6061)", "reservoir_m_pull_tab", None, "al6061", "package C2"),
    ("no sheet", "Reservoir L outlet insert for B3 (304, two plugs: 95 mm slot to 70 mm)", None, 3.5, "ss304",
     "package C2; in the model (cad/lpbf_low.py), no drawing sheet yet"),
]


def pkg_of(slug):
    for p in PKG_A:
        if slug.startswith(p):
            return "A"
    for p in PKG_C1:
        if slug.startswith(p):
            return "C1"
    for p in PKG_D:
        if slug.startswith(p):
            return "D"
    for p in PKG_B_FROM_HOURS:
        if slug.startswith(p):
            return "B"
    return "C2"


def main():
    rows = list(csv.DictReader(open(HOURS)))
    by_slug = {r["slug"]: r for r in rows}
    out = []
    for r in rows:
        s = r["slug"]
        h = float(r["total_h_4th"])
        if any(s.startswith(p) for p in M50_ONLY):
            status, pkg = "deferred: M50 (v1.1)", ""
        elif any(s.startswith(p) for p in ROBOT_ONLY):
            status, pkg = "deferred: robot", ""
        else:
            status, pkg = "v1", pkg_of(s)
        out.append(dict(part=r["part"], drawing="", source="hours.csv", material=r["mat"], hours=h,
                        hours_basis="hours.py", status=status, package=pkg, note=r["special"]))
    for dwg, part, analog, hrs, mat, note in B3_EST:
        if hrs is None:
            hrs = float(next(v for k, v in by_slug.items() if k.startswith(analog))["total_h_4th"])
        pkg = "C2" if note.startswith("package C2") else "B"
        out.append(dict(part=part, drawing=dwg, source="B3 / L reservoir (not in hours.py)", material=mat,
                        hours=hrs, hours_basis="est, from the M50's " + (analog or "smallest part"), status="v1",
                        package=pkg, note=note))
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "v1_parts.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)

    # Summary
    def tot(cond):
        sel = [o for o in out if cond(o)]
        return len(sel), sum(o["hours"] for o in sel)

    lines = ["# v1 machined parts and shop packages (generated by analysis/execution/v1_packages.py)", ""]
    n_all, h_all = tot(lambda o: o["source"] == "hours.csv")
    lines.append(f"- Default model (M50), hours.py: {n_all} parts, {h_all:.1f} h (4th-axis plan)")
    for st in ("deferred: M50 (v1.1)", "deferred: robot"):
        n, h = tot(lambda o, st=st: o["status"] == st)
        lines.append(f"- {st}: {n} parts, {h:.1f} h")
    n, h = tot(lambda o: o["status"] == "v1" and o["source"] == "hours.csv")
    lines.append(f"- kept from the default model: {n} parts, {h:.1f} h")
    n, h = tot(lambda o: o["status"] == "v1" and o["source"] != "hours.csv")
    lines.append(f"- added for B3 and the L reservoir (estimates): {n} parts, {h:.1f} h, plus 5-8 h of outside wire EDM")
    n, h = tot(lambda o: o["status"] == "v1")
    lines.append(f"- **v1 total: {n} machined parts, {h:.1f} h**")
    lines += ["", "| Package | What | Parts | Hours | Largest part (h) |", "|---|---|---:|---:|---|"]
    for k, desc in PACKAGES.items():
        sel = [o for o in out if o["status"] == "v1" and o["package"] == k]
        big = max(sel, key=lambda o: o["hours"])
        lines.append(f"| {k} | {desc} | {len(sel)} | {sum(o['hours'] for o in sel):.1f} | "
                     f"{big['part'].split('(')[0].strip()} ({big['hours']:.1f}) |")
    (OUT / "v1_packages.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
