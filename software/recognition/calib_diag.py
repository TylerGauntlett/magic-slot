"""One-off of T-0548: where the outline search puts each card at a calibration."""
import os, sys, pathlib, multiprocessing
import cv2, numpy as np
import recog, synth, real_eval as R
W = {}
def pose(seed):
    r = np.random.default_rng(seed); a = r.uniform(-2, 2) + (180 if r.random() < 0.5 else 0); s = r.uniform(.995, 1.005)
    return a, r.uniform(-1.45, 1.45), r.uniform(-1.45, 1.45)
def job(j):
    lvl, mode, k = j
    li = R.BOWED_LEVELS.index(lvl); rows, spare = W["rows"], W["spare"]
    bows, px = (synth._FLAT,), synth.PX_PER_MM
    if mode: bows, px = synth._SET, synth.HELD_PX_PER_MM
    out = []; empty = None
    for n in range(5):
        c = rows[spare[(5 * k + n) % len(spare)]]; seed = (508, li, k, n)
        m = cv2.resize(cv2.imread(str(W["data"] / "large" / R.face_file(c, c["face"]))), (synth.MW, synth.MH), interpolation=cv2.INTER_CUBIC)
        ph, em, _ = synth.station_photo(m, np.random.default_rng(seed), level=lvl, margin=1.36, bridge=synth.StationBridge(), bow=bows[(k + n) % len(bows)])
        if empty is None: empty = em
        a, dx, dy = pose(seed)
        q = recog.locate_on_difference(ph, empty)
        if not q: out.append((k, n, c, None)); continue
        (cx, cy), (rw, rh), ang = cv2.minAreaRect(q[0]); w, h = min(rw, rh) / px, max(rw, rh) / px
        ex, ey = (cx - ph.shape[1] / 2) / px - dx, (cy - ph.shape[0] / 2) / px - dy
        if a > 90: ex, ey = -ex, -ey                      # error in the card's own frame, + = right / toward its bottom
        g = cv2.cvtColor(m, cv2.COLOR_BGR2GRAY)
        col = [int(np.percentile(b, 90)) for b in np.array_split(g[:, 60:-60], 18, axis=0)]; row = [int(np.percentile(b, 90)) for b in np.array_split(g[60:-60], 12, axis=1)]
        ed = [int(np.median(e)) for e in (g[8:30, 100:-100], g[-30:-8, 100:-100], g[100:-100, 8:30], g[100:-100, -30:-8])]
        out.append((k, n, c, (cx / px, cy / px, ex, ey, w, h, a > 90, ed, col, row)))
    return lvl, mode, out
def main():
    d = pathlib.Path(sys.argv[1]); N = int(sys.argv[3]); cv2.setNumThreads(1)
    s, *_ = R.load_sample(d, sys.argv[2]); rows, *_ = R.build_index(d, s)
    order = [int(i) for i in np.random.default_rng(508).permutation(len(rows))]
    W.update(rows=rows, spare=order[250:], data=d); print("rows", len(rows), "spare", len(order) - 250)
    seen = {}
    with multiprocessing.get_context("fork").Pool(os.cpu_count()) as p:
        for lvl, mode, out in p.imap(job, [(l, m, k) for l in R.BOWED_LEVELS for m in (0, 1) for k in range(N)]):
            seen.setdefault((lvl, mode), []).append(out)
    for key, sets in seen.items():
        ref, E = 0, []
        for out in sets:
            c = np.array([o[3][:2] for o in out if o[3]]); off = np.abs(c - np.median(c, axis=0)).max(axis=1)
            bad = off.max() > 3.4 or len(c) < 5; ref += bad
            E += [o[3][2:6] for o in out if o[3]]
            for o in out:
                if o[3] is None: print("NONE", key, o[0], o[1], o[2]["name"]); continue
                x = o[3]
                if max(abs(x[2]), abs(x[3])) > 2 and key[1] == 0:
                    r = o[2]
                    print(f"{key} set {o[0]} card {o[1]+1} {'REFUSED ' if bad else ''}{r['name']} [{r['set']} {r['collector_number']}, {r['frame']}, {r['layout']}, {r.get('set_type')}, {r['released_at']}] off {x[2]:+.1f} {x[3]:+.1f} size {x[4]:.1f}x{x[5]:.1f} edges TBLR {x[7]} col {x[8]} row {x[9]}")
        E = np.array(E); m = np.abs(E[:, :2]).max(axis=1)
        print("SUM", key, "sets", len(sets), "refused", ref, "cards", len(E), "err>1", (m > 1).sum(), ">2", (m > 2).sum(), ">3.4", (m > 3.4).sum(), "mean err", E.mean(axis=0).round(2), "size pct w", np.percentile(E[:, 2], [1, 5, 25, 50, 75, 95, 99]).round(1), "h", np.percentile(E[:, 3], [1, 5, 25, 50, 75, 95, 99]).round(1))
main()
