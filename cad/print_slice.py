#!/usr/bin/env python3
"""Slice every printed piece and every plate of the print plan with Bambu Studio's own A1 profiles (T-0473).

  python3 cad/print_slice.py --slicer squashfs-root --stl cad/out --out cad/sliced.json

Runs on a GitHub runner (.github/workflows/print-slice.yml), because an agent session cannot fetch the slicer. The result,
cad/sliced.json, is committed: cad/print_set.py reads grams and minutes from it, and only while the piece's `stl_sha256` in
cad/manifest.lock.json is the one that was sliced and its `plastic` is still the one the plan names. Each piece is sliced alone, as its file lies; then each plate of
print_set.PLATES that holds more than one print, arranged by the slicer without turning anything: a plate that does not come
out as exactly one plate is an error.

The stock presets are used as they are but for the brim: none, except on print_set.BRIM's pieces. Supports are off: the plan
paints them by hand. The pieces that need them are sliced once more with automatic tree supports, as an upper bound.
A slicer's figures are a calculation, not a print.
"""
import argparse, hashlib, json, os, pathlib, re, subprocess, sys, tempfile, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "cad"))
MACHINE, PROCESS = "Bambu Lab A1 0.4 nozzle", "0.20mm Standard @BBL A1"
FILAMENT = {"PLA": "Generic PLA @BBL A1", "PETG": "Generic PETG @BBL A1"}     # not Bambu's own filament, so not its faster preset
PLATE = "Textured PEI Plate"      # the one the A1 comes with; the command line's own default is a plate that takes no PETG
KEEP = ("layer_height", "wall_loops", "sparse_infill_density", "top_shell_layers", "top_shell_thickness", "bottom_shell_layers",
        "outer_wall_line_width", "wall_generator", "elefant_foot_compensation", "filament_density", "filament_max_volumetric_speed",
        "filament_flow_ratio")


def flatten(folder, name):
    """A preset with everything it inherits and includes, as the command line wants it."""
    d = json.loads((folder / f"{name}.json").read_text())
    out = {}
    if d.get("inherits"):
        out.update(flatten(folder, d["inherits"]))
    for inc in d.get("include", []):
        out.update({k: v for k, v in flatten(folder, inc).items() if k not in ("name", "type", "from", "instantiation")})
    out.update({k: v for k, v in d.items() if k not in ("inherits", "include")})
    return out


def run(app, presets, plastic, files, brim=False, support=False):
    """Slice `files` = [(stl, count)] on one plate: {'g', 'min', 'plates'}."""
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        process = dict(presets["process"], brim_type="outer_only" if brim else "no_brim", curr_bed_type=PLATE)
        process["enable_support"] = "1" if support else "0"
        if support:
            process["support_type"] = "tree(auto)"
        for k, v in (("machine", presets["machine"]), ("process", process), ("filament", presets[plastic])):
            (t / f"{k}.json").write_text(json.dumps(v))
        cmd = ["xvfb-run", "-a", str(app / "AppRun"), "--orient", "0", "--arrange", "1", "--load-settings", f"{t}/machine.json;{t}/process.json",
               "--load-filaments", f"{t}/filament.json", "--slice", "0", "--outputdir", str(t), "--export-3mf", "out.3mf"]
        if any(n > 1 for _, n in files):
            cmd += ["--clone-objects", ",".join(str(n) for _, n in files)]
        r = subprocess.run(cmd + [str(f) for f, _ in files], capture_output=True, text=True, timeout=900)
        made = t / "out.3mf"
        if not made.exists():
            res = t / "result.json"
            raise RuntimeError(f"exit {r.returncode}: {res.read_text()[:600] if res.exists() else ''} {(r.stdout + r.stderr)[-900:]}")
        with zipfile.ZipFile(made) as z:
            info = z.read("Metadata/slice_info.config").decode()
    secs = [int(float(x)) for x in re.findall(r'key="prediction" value="([\d.]+)"', info)]
    grams = [float(x) for x in re.findall(r'<filament [^>]*used_g="([\d.]+)"', info)]
    if not secs or not grams:
        raise RuntimeError(f"no figures in slice_info.config: {info[:900]}")
    return {"g": round(sum(grams), 2), "min": round(sum(secs) / 60, 1), "plates": len(secs)}


def main():
    import print_set as ps
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--slicer", type=pathlib.Path, required=True)
    ap.add_argument("--stl", type=pathlib.Path, default=ROOT / "cad" / "out")
    ap.add_argument("--out", type=pathlib.Path, default=ROOT / "cad" / "sliced.json")
    ap.add_argument("--only", nargs="*", help="these pieces only, no plates (a trial)")
    a = ap.parse_args()
    os.environ.setdefault("LIBGL_ALWAYS_SOFTWARE", "1")
    bbl = a.slicer / "resources" / "profiles" / "BBL"
    presets = {"machine": flatten(bbl / "machine", MACHINE), "process": flatten(bbl / "process", PROCESS)}
    presets |= {k: flatten(bbl / "filament", v) for k, v in FILAMENT.items()}
    settings = {f"{k}.{x}": v[x] for k, v in presets.items() for x in KEEP if x in v}
    out = {"slicer": os.environ.get("SLICER_NAME", "Bambu Studio"), "machine": MACHINE, "process": PROCESS, "filament": FILAMENT, "plate": PLATE,
           "settings": settings, "pieces": {}, "plates": {}}
    bad = []
    for name in a.only or ps.printed():
        stl = a.stl / f"{name}.stl"
        try:
            got = run(a.slicer, presets, ps.plastic(name), [(stl, 1)], brim=name in ps.BRIM)
            if name in ps.supports()[1]:
                try:
                    got["g_auto_support"] = run(a.slicer, presets, ps.plastic(name), [(stl, 1)], brim=name in ps.BRIM, support=True)["g"]
                except Exception as exc:      # a 247 mm piece has no room left on the plate once the slicer adds its margin for supports
                    print("note", name, "not sliced with automatic supports:", str(exc)[-300:], flush=True)
        except Exception as exc:
            bad.append(f"{name}: {exc}")
            print("FAIL", bad[-1], flush=True)
            continue
        got["volume_mm3"] = ps.manifest()[name]["volume_mm3"]
        got["plastic"] = ps.plastic(name)
        got["stl_sha256"] = hashlib.sha256(stl.read_bytes()).hexdigest()
        out["pieces"][name] = got
        print("ok  ", name, got, flush=True)
    for p in [] if a.only else ps.PLATES:
        if sum(p.pieces.values()) < 2:
            continue
        kinds = {ps.plastic(n) for n in p.pieces}
        try:
            got = run(a.slicer, presets, kinds.pop(), [(a.stl / f"{n}.stl", c) for n, c in p.pieces.items()])
            if got["plates"] != 1:
                raise RuntimeError(f"does not fit one plate: {got}")
        except Exception as exc:
            bad.append(f"plate {p.id}: {exc}")
            print("FAIL", bad[-1], flush=True)
            continue
        got["pieces"] = dict(p.pieces)
        out["plates"][p.id] = got
        print("ok   plate", p.id, got, flush=True)
    a.out.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print("-----BEGIN sliced.json-----")          # an agent session cannot fetch artifacts, but it can read the log
    print(json.dumps(out, sort_keys=True))
    print("-----END sliced.json-----")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
