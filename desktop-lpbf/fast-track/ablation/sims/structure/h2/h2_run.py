"""H2 no_bed_insulation: run ft_thermal's T3 set-point cases with the Macor standoffs and fiberglass rope replaced by metal.
Usage: python h2_run.py <variant> <ft_thermal.py path>   (cwd = output folder; nothing in the repo copy is edited)
Patch (plus a gmsh workaround for the platform body, see below) = monkeypatching ft_thermal's tables before main-like steady runs (no source edit):
  standoffs: MAT['macor'] <- ss304 or al6061 properties, EPS['macor'] <- 0.30 (steel) / 0.10 (bare Al)
  rope:      MAT['rope']  <- same metal, EPS['rope'] likewise; H_CONTACT rope pairs 200 (kept) or 1000 (metal, firm contact)
Cases: MK-27 as drawn (as_drawn=True, the current CAD), fan / still air x argon on / off, set point 200 C."""
import importlib.util, json, os, sys, time
variant, path = sys.argv[1], sys.argv[2]
os.environ.setdefault("FT_THERMAL_OUT", os.path.abspath("out"))
os.environ.setdefault("FT_THERMAL_RUN", os.path.abspath("scratch"))
spec = importlib.util.spec_from_file_location("ft_thermal", path); F = importlib.util.module_from_spec(spec)
sys.modules["ft_thermal"] = F; spec.loader.exec_module(F)
V = {  # variant: (standoff metal, rope metal or None, rope contact h)
 "baseline": (None, None, None), "steel_standoffs": ("ss304", None, None), "al_standoffs": ("al6061", None, None),
 "al_standoffs_al_rope": ("al6061", "al6061", 1000.0), "al_standoffs_al_rope_h200": ("al6061", "al6061", 200.0),
 "steel_standoffs_steel_rope": ("ss304", "ss304", 1000.0)}
so, rope, hr = V[variant]
EPSM = {"ss304": 0.30, "al6061": 0.10}
if so:
    F.MAT["macor"] = dict(F.MAT[so]); F.EPS["macor"] = EPSM[so]
if rope:
    F.MAT["rope"] = dict(F.MAT[rope]); F.EPS["rope"] = EPSM[rope]
    F.H_CONTACT[("heater plate", "rope")] = hr; F.H_CONTACT[("block", "rope")] = hr
F.BED = "t3"
# gmsh 4.15 (the ORC venv) aborts ("munmap_chunk(): invalid pointer") in HXT (Algorithm3D 10) on the X-VSR20A platform's
# BREP; mesh that one body with Delaunay (Algorithm3D 1), the script's own fallback algorithm. All other bodies unchanged.
import gmsh
_mb, _sn = F.mesh_body, gmsh.option.setNumber
def mesh_body(b, scale=1.0):
    if b["name"] != "platform":
        return _mb(b, scale)
    gmsh.option.setNumber = lambda k, v: _sn(k, 1 if (k == "Mesh.Algorithm3D" and v == 10) else v)
    try:
        return _mb(b, scale)
    finally:
        gmsh.option.setNumber = _sn
F.mesh_body = mesh_body
R = {"variant": variant, "steady": {}}
for air in ("fan", "still"):
    for gas in (True, False):
        key = f"t3_pz0_{air}" + ("" if gas else "_gasoff") + "_asdrawn"
        t0 = time.time(); print("steady", key, flush=True)
        m = F.model_mount(None, "FT-1", 0.0, air, gas=gas, scale=1.0, as_drawn=True)
        T, Q = m.steady()
        s = F.summarize(m, T, Q, key); s["box_air_from_load"] = F.box_air(s["flows_W"]["box_air_load_W"])
        s["gas_on"] = m.gas_on; s["seconds"] = round(time.time() - t0, 1)
        R["steady"][key] = s
        print(f"  {s['heaters_W']} stages {s.get('stages')} {s['seconds']} s", flush=True)
        json.dump(R, open(f"h2_{variant}.json", "w"), indent=1, default=float)
