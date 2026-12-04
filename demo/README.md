# Demo — the whole process in 3D

`python3 demo/build.py` drives the machine twin (`simulation/twin`) through one scripted session and writes a
single self-contained page, `demo/dist/index.html` (open it in a browser; it loads three.js from a CDN).

The session: ten cards dropped into the input pocket are picked, photographed over the photo station and filed
(one pick is forced to miss, and the controller recovers); the catalog is searched; two cards are retrieved, one of
them from under three others (dig onto scratch, deliver to output, restore). Every frame is a real twin command.
A "Lanes & reports" drawer shows each lane's task progress and report status, read from the repo at build time.

- **Source of truth.** Geometry comes from `simulation/twin/params.py` and `twin.default_pockets()` only. To change what the
  demo shows, change the twin; do not type dimensions into the template. Card stacks are drawn 4× thicker.
- **CI.** `.github/workflows/demo.yml` runs `build.py --check` on every pull request (the session must end with the
  catalog matching the machine, the fault recovered and both cards delivered) and publishes the page to
  GitHub Pages from `main`: https://tylergauntlett.github.io/magic-slot/
- **Owner.** `sim` lane (ADR-0014). Any lane whose change alters what the machine looks like or does keeps the demo truthful.
- **Not shown yet** (each is a task or proposal): the real part outlines from `cad/`, distance-based move times,
  the photo station as its own pockets (ADR-0013, T-0063).
