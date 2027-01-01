"""T-0592: how much a rack tooth's rounded root raises the stress, by a flat elastic model, beside the gear makers' formula in section_check.py.

By hand only, no workflow runs it: `pip install scikit-fem gmsh` (gmsh wants the system library libGLU), then `python3 lanes/mech/rack_root_fe.py`.
Three teeth's length of curb with one tooth, plane stress, the push spread over the top 0.05 mm of one flank, square to it. The answer is the
largest pull at the root as a multiple of section_check.py's `rk_mpa()`, and of the plain bar's figure without the slope or the corner. It says
nothing about printed plastic: lines, voids and yielding are not in it.
"""
import contextlib
import io
import math
import sys
from pathlib import Path

import gmsh
import numpy as np
import skfem as sk
from skfem.models.elasticity import linear_elasticity

sys.path.insert(0, str(Path(__file__).parent))
with contextlib.redirect_stdout(io.StringIO()):
    import section_check as S

A = math.radians(S._rack["PRESSURE_DEG"])
TAN, H, PITCH = math.tan(A), S.RK_H, S.RACK_PITCH
HR, HT = S.RK_ROOT / 2, S.RK_TIP                                    # half the tooth at the root and at the tip
PATCH = 0.05                                                        # mm of flank the push is spread over


def mesh(r, h):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    g = gmsh.model.geo
    u0, ang = r * math.tan((math.pi / 2 - A) / 2), math.pi / 2 - A
    foot, end = (HR + u0, 0), (HR + u0 - r * math.sin(ang), r * (1 - math.cos(ang)))
    pt = lambda x, y, l: g.addPoint(x, y, 0, l)
    a = [pt(-1.5 * PITCH, -6, .4), pt(1.5 * PITCH, -6, .4), pt(1.5 * PITCH, 0, .2)]
    f1, c1, e1 = pt(*foot, h), pt(foot[0], r, h), pt(*end, h)
    t1, m0, t0 = pt(HT, H, .05), pt(-(HT + PATCH * TAN), H - PATCH, .01), pt(-HT, H, .01)
    e0, c0, f0, b = pt(-end[0], end[1], h), pt(-foot[0], r, h), pt(-foot[0], 0, h), pt(-1.5 * PITCH, 0, .2)
    ln = g.addLine
    edge = [ln(a[0], a[1]), ln(a[1], a[2]), ln(a[2], f1), g.addCircleArc(f1, c1, e1), ln(e1, t1), ln(t1, t0), ln(t0, m0), ln(m0, e0),
            g.addCircleArc(e0, c0, f0), ln(f0, b), ln(b, a[0])]
    g.addPlaneSurface([g.addCurveLoop(edge)])
    g.synchronize()
    gmsh.model.mesh.generate(2)
    tag, xyz, _ = gmsh.model.mesh.getNodes()
    tri = gmsh.model.mesh.getElements(2)[2][0].astype(int)
    gmsh.finalize()
    at = np.zeros(int(tag.max()) + 1, int)
    at[tag.astype(int)] = np.arange(len(tag))
    used, tri = np.unique(at[tri], return_inverse=True)
    return sk.MeshTri(np.ascontiguousarray(xyz.reshape(-1, 3)[used, :2].T), np.ascontiguousarray(tri.reshape(-1, 3).T))


def pull(r, h):
    """Largest pull at the root (MPa) for 1 N along the wall on RK_FACE of tooth."""
    m, el, e, nu = mesh(r, h), sk.ElementVector(sk.ElementTriP2()), S.E_PLA, S.NU_PLA
    lam, mu = e * nu / (1 - nu ** 2), e / (2 * (1 + nu))            # plane stress
    basis = sk.Basis(m, el)
    flank = m.facets_satisfying(lambda x: (abs(x[0] + HT + (H - x[1]) * TAN) < 1e-6) & (x[1] > H - PATCH), boundaries_only=True)
    on = sk.FacetBasis(m, el, facets=flank)
    size = sk.Functional(lambda w: 1.0 + 0 * w.x[0]).assemble(on)
    load = sk.LinearForm(lambda v, w: (v[0] - TAN * v[1]) / size / S.RK_FACE).assemble(on)
    fixed = basis.get_dofs(lambda x: x[1] < -6 + 1e-6).all()
    du = basis.interpolate(sk.solve(*sk.condense(linear_elasticity(lam, mu).assemble(basis), load, D=fixed))).grad
    sx, sy = (2 * mu * du[i, i] + lam * (du[0, 0] + du[1, 1]) for i in (0, 1))
    most = (sx + sy) / 2 + np.sqrt(((sx - sy) / 2) ** 2 + (mu * (du[0, 1] + du[1, 0])) ** 2)
    x = basis.global_coordinates().value
    return float(most[(x[1] < 0.45) & (abs(x[0]) > HR - 0.4)].max())


if __name__ == "__main__":
    plain = S.RK_H / (S.RK_FACE * S.RK_ROOT ** 2 / 6)
    drawn = S._rack["ROOT_R"]
    for r, h in ((drawn, 0.02), (drawn, 0.01), (0.38, 0.01), (0.05, 0.004)):
        S._rack["ROOT_R"] = r
        p = pull(r, h)
        print(f"root {r:.2f} mm, mesh {h:.3f}: {p / plain:.2f} times the plain bar, {p / S.rk_mpa(1.0):.2f} times rk_mpa(); "
              f"steady push {p * S.tr_push(S.TRACK_RUN_A, True):.1f} MPa")
