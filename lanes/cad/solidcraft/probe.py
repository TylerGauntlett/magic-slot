"""SolidCraft, headless: joints, interference, motion study, URDF/MJCF export, and whether its design
file is diff-friendly text that rebuilds identically (T-0056).

The test part is T-0012's, so the numbers compare with build123d's directly: a tray 70 x 95 x 30 mm with a
64 x 89 x 28 mm pocket (2 mm floor), a card 63 x 88 x 0.3 mm on a slider joint in the pocket, and a
66 mm wide card that overlaps the pocket walls by 1 mm a side (expected overlap 2 x 1 x 88 x 0.3 = 52.8 mm^3).

    python3 lanes/cad/solidcraft/probe.py --out probe-out

Writes probe-out/results.json (one entry per check) and the exported files; prints a summary. Exits 1 if
any check did not give the expected answer, so the workflow shows it. Needs `pip install solidcraft`, whose
first run downloads the engine from GitHub releases (agent sessions cannot; runners can).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys
import time
import traceback
import xml.etree.ElementTree as ET
from pathlib import Path

import solidcraft as sc

EXPECTED_OVERLAP_MM3 = 2 * 1.0 * 88.0 * 0.3  # 52.8, the same check T-0012 ran in build123d
TRAVEL_MM = 40.0

results: dict[str, dict] = {}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(name: str, fn, expect=None):
    """Run fn(); record its value, time and whether `expect(value)` holds. Never raises."""
    t0 = time.monotonic()
    entry: dict = {}
    try:
        value = fn()
        entry["value"] = value
        entry["ok"] = bool(expect(value)) if expect else True
    except Exception as e:  # noqa: BLE001 - every failure is a result here
        entry["error"] = f"{type(e).__name__}: {e}"
        entry["trace"] = traceback.format_exc(limit=3)
        entry["ok"] = False
    entry["s"] = round(time.monotonic() - t0, 3)
    results[name] = entry
    flag = "PASS" if entry["ok"] else "FAIL"
    shown = json.dumps(entry.get("value", entry.get("error")), default=str)
    print(f"[{flag}] {name} ({entry['s']} s): {shown[:1500]}", flush=True)
    return entry.get("value")


def build_tray_and_card(d, card_width: float = 63.0, card_corner=(3.5, 3.5, 2.0), card_name: str = "Card"):
    """The T-0012 tray (grounded) and one card, each its own component. Returns the replies."""
    out = {}
    out["tray_component"] = d.cmd.component.create(name="Tray", grounded=True)
    out["tray_box"] = d.cmd.solid.box(length=70, width=95, height=30, corner=[0, 0, 0], body_name="TrayBody")
    out["pocket_cut"] = d.cmd.solid.box(length=64, width=89, height=28, corner=[3, 3, 2], operation="cut")
    d.cmd.component.activate(component="root")
    out["card_component"] = d.cmd.component.create(name=card_name, grounded=False)
    out["card_box"] = d.cmd.solid.box(length=card_width, width=88, height=0.3, corner=list(card_corner), body_name=f"{card_name}Body")
    d.cmd.component.activate(component="root")
    return out


def bbox_of(d, body: str):
    m = d.measure(body=body)
    return m


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="probe-out")
    ap.add_argument("--steps", help="folder from export_steps.py: real build123d parts to import")
    args = ap.parse_args()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    steps = Path(args.steps).resolve() if args.steps else None
    os.chdir(out)  # headless() allows the working directory for file writes

    results["environment"] = {
        "ok": True,
        "value": {"python": sys.version.split()[0], "platform": platform.platform(), "package": sc.__version__ if hasattr(sc, "__version__") else "?"},
    }

    # --- Session 1: slider joint, drive, sweep, limits, motion study, exports, save --------------------
    t0 = time.monotonic()
    d = check("start headless engine", lambda: sc.headless())
    if d is None:
        return finish(out)
    results["start headless engine"]["value"] = {"server_version": d.server_version, "start_s": round(time.monotonic() - t0, 2)}

    check("build tray and card", lambda: build_tray_and_card(d))
    check("bodies after build", lambda: d.inspect_design(bodies=True))

    # Slider: pocket floor (z = 2, facing up) against the card's underside (z = 2, facing down).
    check(
        "joint.create slider",
        lambda: d.cmd.joint.create(
            a={"occurrence": "Tray", "face": [35, 47.5, 2.0]},
            b={"occurrence": "Card", "face": [35, 47.5, 2.0]},
            type="slider",
            name="Lift",
            limits=[[0, TRAVEL_MM]],
        ),
    )
    check("joint.list", lambda: d.cmd.joint.list())
    check("joint.drive to 25 mm", lambda: d.cmd.joint.drive(joint="Lift", value=25), lambda v: v.get("moved") is True)
    check("card bounding box at 25 mm (expect z 27.0 to 27.3)", lambda: bbox_of(d, "CardBody"))
    check("joint.drive back to 0", lambda: d.cmd.joint.drive(joint="Lift", value=0))
    check(
        "joint.sweep 0 to 40 mm, card against tray (expect clear: stopped_at null)",
        lambda: d.cmd.joint.sweep(joint="Lift", from_=0, to=TRAVEL_MM, occurrences=["Card"], against=["Tray"]),
        lambda v: v.get("stopped_at") is None,
    )
    check(
        "joint.sweep 0 to -5 mm (expect stop at 0, card meets floor)",
        lambda: d.cmd.joint.sweep(joint="Lift", from_=0, to=-5, occurrences=["Card"], against=["Tray"]),
        lambda v: v.get("stopped_at") is not None and abs(float(v["stopped_at"])) < 0.05,
    )
    check("joint.find_limits", lambda: d.cmd.joint.find_limits(joint="Lift", occurrences=["Card"], against=["Tray"]))

    check(
        "motion.study 0 to 40 mm over 100 steps",
        lambda: d.cmd.motion.study(name="Lift study", steps=100, keys=[{"joint": "Lift", "points": [[0, 0], [100, TRAVEL_MM]]}]),
    )
    check(
        "motion.interference over the study (expect clear)",
        lambda: d.cmd.motion.interference(study="Lift study", occurrences=["Card"], against=["Tray"], samples=101),
        lambda v: v.get("clear") is True,
    )
    check("motion.export (samples)", lambda: d.cmd.motion.export(study="Lift study", path=str(out / "lift_study.json"), samples=11))

    for sub in ("mjcf_parts", "urdf", "mjcf", "urdf2", "mjcf2", "a", "b", "c"):
        (out / sub).mkdir(exist_ok=True)
    check("export URDF", lambda: d.cmd.file.export_urdf(path=str(out / "urdf" / "tray_card.urdf")))
    check("URDF contents", lambda: describe_robot_xml(out / "urdf" / "tray_card.urdf"), lambda v: "prismatic" in v["joint_types"])
    check("export MJCF", lambda: d.cmd.file.export_mjcf(path=str(out / "mjcf" / "tray_card.xml")))
    check("MJCF contents", lambda: describe_robot_xml(out / "mjcf" / "tray_card.xml"), lambda v: "slide" in v["joint_types"])
    check("export URDF and MJCF again: same bytes?", lambda: export_twice(d, out))
    check("MuJoCo loads the MJCF and drives the slide", lambda: mujoco_check(out / "mjcf" / "tray_card.xml"), lambda v: v.get("ok"))
    check("MuJoCo loads the URDF", lambda: mujoco_check(out / "urdf" / "tray_card.urdf"), lambda v: v.get("ok"))
    check("export STL (whole design) twice", lambda: stl_twice(d, out))

    check("save design as JSON", lambda: d.cmd.file.save(path=str(out / "a" / "design.json"), format="json"))
    check("save design as container", lambda: d.cmd.file.save(path=str(out / "a" / "design.sc"), format="container"))
    d.close()

    # --- Session 2: the same script again; does the saved design come out byte-identical? -------------
    d2 = check("start second engine", lambda: sc.headless())
    if d2 is not None:
        check("rebuild in a fresh session", lambda: build_tray_and_card(d2))
        check(
            "rebuild joint",
            lambda: d2.cmd.joint.create(
                a={"occurrence": "Tray", "face": [35, 47.5, 2.0]},
                b={"occurrence": "Card", "face": [35, 47.5, 2.0]},
                type="slider",
                name="Lift",
                limits=[[0, TRAVEL_MM]],
            ),
        )
        check("rebuild: same drives as session 1 (25 mm and back)", lambda: [d2.cmd.joint.drive(joint="Lift", value=25), d2.cmd.joint.drive(joint="Lift", value=0)])
        check("rebuild study", lambda: d2.cmd.motion.study(name="Lift study", steps=100, keys=[{"joint": "Lift", "points": [[0, 0], [100, TRAVEL_MM]]}]))
        check("save rebuild as JSON", lambda: d2.cmd.file.save(path=str(out / "b" / "design.json"), format="json"))
        check("save rebuild as container", lambda: d2.cmd.file.save(path=str(out / "b" / "design.sc"), format="container"))
        d2.close()
    check("JSON design: identical across two builds?", lambda: compare_text(out / "a" / "design.json", out / "b" / "design.json"))
    check("container design: identical across two builds?", lambda: {"same_bytes": sha(out / "a" / "design.sc") == sha(out / "b" / "design.sc"), "magic": (out / "a" / "design.sc").read_bytes()[:16].hex()})
    check("JSON design: is it line-oriented text?", lambda: text_shape(out / "a" / "design.json"))

    # Session 3: open the saved JSON and save it again (round trip).
    d3 = check("start third engine on the saved JSON", lambda: sc.headless(design=str(out / "a" / "design.json")))
    if d3 is not None:
        check("joints after reopen", lambda: d3.cmd.joint.list())
        check("save reopened design as JSON", lambda: d3.cmd.file.save(path=str(out / "c" / "design.json"), format="json"))
        d3.close()
    check("JSON design: identical after open and save?", lambda: compare_text(out / "a" / "design.json", out / "c" / "design.json"))

    # --- Session 4: static interference, the 66 mm card in the 64 mm pocket -----------------------------
    d4 = check("start fourth engine", lambda: sc.headless())
    if d4 is not None:
        check("build tray and wide card", lambda: build_tray_and_card(d4, card_width=66.0, card_corner=(2.0, 3.5, 12.0), card_name="WideCard"))
        check(
            f"inspect.interference wide card (expect {EXPECTED_OVERLAP_MM3:.1f} mm^3)",
            lambda: d4.cmd.inspect.interference(),
            lambda v: abs(total_volume(v) - EXPECTED_OVERLAP_MM3) < 0.5,
        )
        d4.close()

    # --- Session 5: our own build123d parts, imported as STEP -------------------------------------------
    if steps:
        expected = json.loads((steps / "expected.json").read_text())
        d5 = check("start fifth engine", lambda: sc.headless(allow_paths=[str(steps)]))
        if d5 is not None:
            for name, exp in expected.items():
                ins = check(f"insert_step {name}", lambda name=name: d5.cmd.file.insert_step(path=str(steps / f"{name}.step"), name=name)) or {}
                made = (ins.get("created_bodies") or [""])[0]
                check(
                    f"{name}: volume matches build123d's {exp['volume_mm3']} mm^3 (within 0.1 %)",
                    lambda made=made, exp=exp: imported_matches(d5, made, exp),
                    lambda v: v["ok"],
                )
            check("export MJCF of the imported parts", lambda: d5.cmd.file.export_mjcf(path=str(out / "mjcf_parts" / "parts.xml")))
            d5.close()

    return finish(out)


def total_volume(reply: dict) -> float:
    total = 0.0
    for item in reply.get("interferences") or []:
        for key in ("volume_mm3", "volume", "overlap_mm3"):
            if isinstance(item, dict) and isinstance(item.get(key), (int, float)):
                total += float(item[key])
                break
    return total


def imported_matches(d, made: str, exp: dict) -> dict:
    """The body an insert made (by the name its reply gave), against build123d's numbers."""
    bodies = d.inspect_design(bodies=True)["bodies"]
    body = next(b for b in bodies if b["name"] == made)
    size = [round(hi - lo, 3) for lo, hi in zip(body["bbox"]["min"], body["bbox"]["max"])]
    vol = body.get("volume_mm3") or 0.0
    rel = abs(vol - exp["volume_mm3"]) / exp["volume_mm3"]
    return {
        "body": body["name"],
        "volume_mm3": round(vol, 3),
        "relative_error": rel,
        "size_mm": size,
        "expected_size_mm": exp["size_mm"],
        "faces": body.get("faces"),
        "expected_faces": exp["faces"],
        "closed": body.get("closed"),
        "ok": rel < 1e-3 and all(abs(a - b) < 0.01 for a, b in zip(sorted(size), sorted(exp["size_mm"]))),
    }


def describe_robot_xml(path: Path) -> dict:
    root = ET.parse(path).getroot()
    joints = [(j.get("name"), j.get("type") or "") for j in root.iter("joint")]
    links = [l.get("name") for l in root.iter("link")] + [b.get("name") for b in root.iter("body")]
    meshes = [m.get("filename") or m.get("file") for m in root.iter("mesh")]
    limits = [l.attrib for l in root.iter("limit")]
    files = sorted(str(p.relative_to(path.parent)) for p in path.parent.rglob("*") if p.is_file())
    return {
        "root": root.tag,
        "links_or_bodies": links,
        "joints": joints,
        "joint_types": [t for _, t in joints],
        "ranges": [j.get("range") for j in root.iter("joint") if j.get("range")],
        "limits": limits,
        "meshes": meshes,
        "files": files,
        "bytes": path.stat().st_size,
    }


def export_twice(d, out: Path) -> dict:
    d.cmd.file.export_urdf(path=str(out / "urdf2" / "tray_card.urdf"))
    d.cmd.file.export_mjcf(path=str(out / "mjcf2" / "tray_card.xml"))
    res = {}
    for a_dir, b_dir in (("urdf", "urdf2"), ("mjcf", "mjcf2")):
        for f in sorted((out / a_dir).iterdir()):
            g = out / b_dir / f.name
            res[f"{a_dir}/{f.name}"] = g.exists() and sha(f) == sha(g)
    return res


def mujoco_check(path: Path) -> dict:
    import mujoco  # pinned in requirements.txt

    m = mujoco.MjModel.from_xml_path(str(path))
    data = mujoco.MjData(m)
    joints = []
    for j in range(m.njnt):
        joints.append({"name": mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_JOINT, j), "type": int(m.jnt_type[j]), "range": [float(x) for x in m.jnt_range[j]], "limited": bool(m.jnt_limited[j])})
    res = {"nbody": m.nbody, "njnt": m.njnt, "ngeom": m.ngeom, "nmesh": m.nmesh, "nu": m.nu, "joints": joints, "timestep": m.opt.timestep}
    slide = [j for j in range(m.njnt) if m.jnt_type[j] == mujoco.mjtJoint.mjJNT_SLIDE]
    if slide:
        j = slide[0]
        adr = m.jnt_qposadr[j]
        data.qpos[adr] = 0.025  # 25 mm, if the model is in metres
        mujoco.mj_forward(m, data)
        body = m.jnt_bodyid[j]
        res["body_pos_at_q_0.025"] = [round(float(x), 6) for x in data.xpos[body]]
        data.qpos[adr] = 0.0
        mujoco.mj_forward(m, data)
        res["body_pos_at_q_0"] = [round(float(x), 6) for x in data.xpos[body]]
        for _ in range(500):
            mujoco.mj_step(m, data)
        res["qpos_after_1s_free_fall"] = round(float(data.qpos[adr]), 6)
        res["contacts_after_1s"] = int(data.ncon)
    res["ok"] = m.njnt >= 1 and bool(slide)
    return res


def stl_twice(d, out: Path) -> dict:
    a, b = out / "stl_a.stl", out / "stl_b.stl"
    d.cmd.file.export_stl(path=str(a))
    d.cmd.file.export_stl(path=str(b))
    ra, rb = a.read_bytes(), b.read_bytes()
    first = next((i for i in range(min(len(ra), len(rb))) if ra[i] != rb[i]), None)
    return {"same": ra == rb, "bytes": len(ra), "header_a": ra[:80].decode("latin-1").rstrip("\x00 "), "header_b": rb[:80].decode("latin-1").rstrip("\x00 "), "same_after_header": ra[80:] == rb[80:], "first_differing_byte": first}


def compare_text(a: Path, b: Path) -> dict:
    ta, tb = a.read_text(errors="replace"), b.read_text(errors="replace")
    la, lb = ta.splitlines(), tb.splitlines()
    diff = [i for i in range(max(len(la), len(lb))) if (la[i] if i < len(la) else None) != (lb[i] if i < len(lb) else None)]
    return {
        "same_bytes": sha(a) == sha(b),
        "lines_a": len(la),
        "lines_b": len(lb),
        "differing_lines": len(diff),
        "first_differences": [{"line": i + 1, "a": (la[i] if i < len(la) else None), "b": (lb[i] if i < len(lb) else None)} for i in diff[:8]],
    }


def text_shape(path: Path) -> dict:
    raw = path.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    lines = text.splitlines()
    return {
        "bytes": len(raw),
        "lines": len(lines),
        "longest_line": max((len(l) for l in lines), default=0),
        "utf8": raw.decode("utf-8", errors="strict") is not None if _utf8(raw) else False,
        "head": text[:1200],
    }


def _utf8(raw: bytes) -> bool:
    try:
        raw.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False


def finish(out: Path) -> int:
    (out / "results.json").write_text(json.dumps(results, indent=1, default=str))
    failed = [k for k, v in results.items() if not v.get("ok")]
    print(f"\n{len(results) - len(failed)} of {len(results)} checks as expected")
    for k in failed:
        print(f"  not as expected: {k}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
