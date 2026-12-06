"""Builds a few of our real build123d parts to STEP for the probe's import check (T-0056).

    python3 lanes/cad/solidcraft/export_steps.py OUTDIR bin_tray bin_tower

Writes OUTDIR/<part>.step and OUTDIR/expected.json ({part: {volume_mm3, size_mm, faces}}) from build123d.
"""
import importlib.util
import json
import sys
from pathlib import Path

from build123d import export_step

PARTS = Path(__file__).resolve().parents[3] / "cad" / "parts"


def main() -> None:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    expected = {}
    for name in sys.argv[2:]:
        spec = importlib.util.spec_from_file_location(f"cadpart_{name}", PARTS / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        part = mod.build()
        export_step(part, str(out / f"{name}.step"))
        box = part.bounding_box()
        expected[name] = {"volume_mm3": round(part.volume, 3), "size_mm": [round(v, 3) for v in (box.size.X, box.size.Y, box.size.Z)], "faces": len(part.faces())}
        print(name, expected[name])
    (out / "expected.json").write_text(json.dumps(expected, indent=1))


if __name__ == "__main__":
    main()
