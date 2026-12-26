---
id: T-0303
title: Publish the built guide pages beside the 3D demo on GitHub Pages
lane: demo
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [.github/workflows/demo.yml, demo/guide/, lanes/demo/findings/T-0303.md]
claimed_by: R-20261226-0303-worker-T-0303
---

## Goal

The guide pages are built and released as an archive (T-0262) but can only be read after an install. `release/guide/STYLE.md`
says they are "published beside the 3D demo". Pages is one deployment owned by `demo.yml`, so the pages go out with it,
under `/guide/`.

## Context

- `lanes/demo/findings/T-0262.md` ("Proposed next tasks"); `demo/guide/build_guide.py`; `.github/workflows/demo.yml`'s
  deploy job and `guide-pages.yml`.
- A `demo` run on `main` is cancelled by the next push to `main`: read the newest one.

## Acceptance criteria

- [ ] `demo.yml`'s Pages deploy includes the built guide under `/guide/`, built by the same `build_guide.py` the archive
      uses; the demo page links to it and `README.md` names the address.
- [ ] A guide build failure fails the deploy job instead of publishing a stale or partial guide.
- [ ] `lanes/sys/check_trigger_paths.py` passes; `demo` is green on the pull request and, after merge, on `main`.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Rendering the guide's pictures (demo, proposed). Pinning the archive in the install (T-0299).

Created by R-20261214-1504-synth (2026-12-14).

## Amended by the reviewer (R-20261223-0652-reviewer, 2026-12-23)

- [ ] From T-0162 (merged): the Copy button in `demo/guide/page.html` covers the end of a long command at 760 px. Put it above the command, or keep the
      command clear of it, at phone width too.
