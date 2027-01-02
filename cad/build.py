#!/usr/bin/env python3
"""Build every part in a folder into print files and enforce the printer size limit (ADR-0004).

  python3 cad/build.py                      build cad/parts into cad/out, compare with cad/manifest.lock.json
  python3 cad/build.py --update-lock        accept the current geometry as the new reference
  python3 cad/build.py --parts DIR --out DIR --no-lock     build some other folder (used by the tests)
  python3 cad/build.py --no-blueprint       print files only, without the assembly's checks

Building cad/parts also writes what the 3D demo draws from (ADR-0017, T-0079) into <out>/blueprint/: one web mesh
per drawn part (meshes/*.glb) and assembly.json, which places every instance of every part in the MVP wall. It then
runs the assembly's checks (T-0112): no two static instances share volume, every pocket is where the twin says, every
part file has a row in the manifest, and the meshes stay under 10 MB. See cad/assembly.py.

Exit code 0 only if every part builds, is a valid solid, fits the size limit and matches the lock file.
Each part is a Python file defining `build()` that returns one build123d solid in print orientation.
"""
import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAX_MM = 250.0  # CLAUDE.md: A1 build volume is 256 mm; design to <= 250 mm on every axis
TOL_MM = 1e-6


def load(path):
    spec = importlib.util.spec_from_file_location(f"cadpart_{path.stem}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.build()


def build_one(path, out):
    from build123d import Mesher, export_step, export_stl

    name = path.stem
    part = load(path)
    box = part.bounding_box()
    size = [round(v, 4) for v in (box.size.X, box.size.Y, box.size.Z)]
    errors = []
    if not part.is_valid:
        errors.append("not a valid solid")
    if len(part.solids()) != 1:
        errors.append(f"expected 1 solid, got {len(part.solids())}")
    over = [f"{axis}={v} mm" for axis, v in zip("XYZ", size) if v > MAX_MM + TOL_MM]
    if over:
        errors.append(f"exceeds {MAX_MM:g} mm limit: " + ", ".join(over))
    if abs(box.min.Z) > 1e-3:
        errors.append(f"bottom is at Z={box.min.Z:.3f}, must sit on Z=0 (print orientation)")
    stl = out / f"{name}.stl"
    export_stl(part, str(stl))
    export_step(part, str(out / f"{name}.step"))
    mesher = Mesher()
    mesher.add_shape(part)
    mesher.write(str(out / f"{name}.3mf"))
    return {
        "size_mm": size,
        "volume_mm3": round(part.volume, 2),
        # The binary STL is byte-identical between builds; STEP and 3MF embed timestamps and ids.
        "stl_sha256": hashlib.sha256(stl.read_bytes()).hexdigest(),
    }, errors


def blueprint(out, keep_as=None):
    """Web meshes and the assembly manifest for the demo, and the assembly's checks. Returns True if either failed."""
    sys.path.insert(0, str(HERE))
    try:
        import assembly
        manifest, problems = assembly.export(out, check=True, keep_as=keep_as)     # about 15 s for the interference check
    except Exception as exc:
        print(f"FAIL blueprint: {type(exc).__name__}: {exc}")
        return True
    t = manifest["totals"]
    print(f"{'FAIL' if problems else 'ok  '} blueprint  {t['instances']} instances of {t['parts']} parts, "
          f"{t['mesh_files']} meshes, {t['mesh_bytes'] / 1e6:.2f} MB; interference, pocket and completeness checks run")
    for p in problems:
        print(f"     {p}")
    return bool(problems)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--parts", type=Path, default=HERE / "parts")
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--lock", type=Path, default=HERE / "manifest.lock.json")
    ap.add_argument("--no-lock", action="store_true")
    ap.add_argument("--update-lock", action="store_true")
    ap.add_argument("--no-blueprint", action="store_true", help="skip the web meshes, assembly.json and the assembly's checks")
    ap.add_argument("--keep-solids", type=Path, help="also keep the assembled solids in this file, for cad/tests (CAD_BUILD_SOLIDS, T-0598)")
    args = ap.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in args.parts.glob("*.py") if not p.name.startswith("_"))
    if not files:
        sys.exit(f"no part files in {args.parts}")
    manifest, failed = {}, False
    for path in files:
        try:
            manifest[path.stem], errors = build_one(path, args.out)
        except Exception as exc:  # a part that does not build is a failed part, not a crashed run
            manifest[path.stem], errors = {}, [f"build raised {type(exc).__name__}: {exc}"]
        info = manifest[path.stem]
        print(f"{'FAIL' if errors else 'ok  '} {path.stem}  {info.get('size_mm', '')}")
        for e in errors:
            failed = True
            print(f"     {e}")
    text = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    (args.out / "manifest.json").write_text(text)

    if args.update_lock and not failed:
        args.lock.write_text(text)
        print(f"lock updated: {args.lock}")
    elif not args.no_lock:
        locked = json.loads(args.lock.read_text()) if args.lock.exists() else {}
        if locked != manifest:
            failed = True
            changed = sorted(k for k in set(locked) | set(manifest) if locked.get(k) != manifest.get(k))
            print(f"FAIL geometry differs from {args.lock.name} for: {', '.join(changed)}")
            print("     if the change is intended, run: python3 cad/build.py --update-lock")
            # what this run measured, so a merge of two intended changes to one part can be locked from CI's log (T-0417's review)
            print("     as built: " + json.dumps({k: manifest.get(k) for k in changed}, sort_keys=True))
    if not failed and not args.no_blueprint and args.parts.resolve() == (HERE / "parts").resolve():
        failed = blueprint(args.out / "blueprint", args.keep_solids)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
