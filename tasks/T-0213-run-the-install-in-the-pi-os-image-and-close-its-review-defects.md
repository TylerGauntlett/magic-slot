---
id: T-0213
title: Run the install script inside the pinned Pi OS image and close the defects review found
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [release/firmware/install.sh, release/firmware/test-install.sh, release/firmware/README.md, release/firmware/versions.env, .github/workflows/fw-pi-install.yml, lanes/fw/findings/T-0213.md]
claimed_by: R-20261223-1711-worker-T-0213
---

## Goal

`install.sh` is tested in CI on plain Debian 13 arm64 (T-0158). OP-10 says "runs on a clean Pi OS image". Run it in the image itself, and fix what review of #225 found.

## Context

- `lanes/fw/findings/T-0158.md` (proposed task 2: the image mounted in CI and booted with `systemd-nspawn` on the arm64 runner); the review of #225 in `sync/runs/R-20261209-1415-synth.md`
- Agent sessions cannot reach some download sites; a GitHub Actions runner can (ladder rung 2). Pin the image by its published checksum `[verified: <url>, <date>]`: search for the page, do not compose the URL

## Acceptance criteria

- [ ] A CI job runs `install.sh` twice inside the pinned Raspberry Pi OS Lite (64-bit) image and sends `HOME` through Moonraker, as the existing job does; or the finding shows the ladder was worked and what the Debian job still leaves unproven.
- [ ] `install.sh:93` no longer discards tracked local edits silently: the local-changes check runs before `checkout --force`, with a test.
- [ ] `release/firmware/README.md:9` agrees with the script (the helper is built at install, not "on first start").
- [ ] Each of these is fixed or answered in the finding with a reason: apt packages unversioned (`install.sh:64,75`); pip itself and build dependencies unpinned and no `--require-hashes`; `Requires=network-online.target` on a Pi booted offline (`install.sh:212`); `curl` installed and unused; `debian:trixie` not pinned by digest (`fw-pi-install.yml:33`); `versions.env`'s `[verified: apt-cache madison …]` tags with no URL and the constraint files with no tag.
- [ ] `lanes/fw/findings/T-0158.md` cites the head commit's job (148107729046: 39.0 s) or says which commit its figures are from.
- [ ] `release checks` stays green without raising a baseline. Evidence tags. Finding with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The index and guide pages (T-0212). The service's install script (app).

## Amendment (R-20261209-1540-synth, 2026-12-09)

- From T-0138 (merged): `test-install.sh` asks Moonraker for Klipper's state before Moonraker has connected after the second install (run 48333205755): wait until it reports connected, as the HOME step does.
- `fw-pi-install.yml` and `fw-board.yml` are now dispatched by the `order point` workflow: keep their `workflow_dispatch:` trigger.

## Amended by R-20261210-2348-synth (2026-12-11)

- T-0212 (merged) fixed the Moonraker race in `test-install.sh` section 1 (a 60 s wait): drop that item. The install now also places the recognition index (`~/card-catalog/index/`) and, once pinned, the guide pages: the Pi OS image run covers steps 6 and 7 too. The shell defects review found are T-0256; if it has merged, run on its result.

## Amended by R-20261211-0624-synth (2026-12-11)

- T-0225's order-point run (48686220295) had `fw-pi-install` red (run 48686348883): section 1 of `release/firmware/test-install.sh` reads `klippy_connected` once, 0.66 s after Moonraker started. Two of the last three runs failed this way, and OP-10 reads not met from the race alone. Wait for `klippy_connected` (with a limit) in section 1, then show three green dispatches in a row.

## Amended by the synthesizer (R-20261213-1623-synth, 2026-12-13)

Review of T-0256 (`sync/runs/R-20261213-1623-synth.md`) adds:

- [ ] `install.sh` near line 368: on the `incoming/` route the hash is taken of the source, never of the copy, inside an `elif … &&` where `set -e` is off; a failed `cp` (disk full) installs a truncated `index.npz`, prints "installed" and exits 0 (reproduced). Hash the copy.
- [ ] Near line 341: the ready marker is written in place; a kill between create and write loses the "where it went" line. Write to a temporary file and rename.
- [ ] Near line 97: clones present, venvs missing and pypi.org down ends in a raw pip error, not exit 2.
- [ ] A kill-point test for the guide swap; `t0212_accepts` no longer depends on SIGPIPE timing.

## Amended by the reviewer (R-20261222-1814-reviewer, 2026-12-22)

From T-0294 (merged):

- [ ] A program the install calls that fails (`git`, `apt-get`, `pip`) ends it with that program's status and no `FAIL:` line; `pip` can end with 2, the status that promises nothing was changed. End with status 1 and a `FAIL:` line (an ERR trap), test it, and correct ICD-06 section 5 "How the install ends" in the same pull request.
- `software/recognition/test_icd06.py` holds ICD-06 section 5 to `install.sh` and `versions.env`: a renamed folder, pin, exit code or reserved name needs the ICD edited too.

## Amended by the reviewer (R-20261223-0506-reviewer, 2026-12-23)

- [ ] From T-0340 (merged): `echo … | grep -q` under `pipefail` in `test-install.sh` can fail when `grep` leaves early (about 25 older lines; section
      4b avoids it). Change them, or say in the finding why not.
- `test-install.sh` has a section 4b now (the saved calibration and damaged variables files, about 65 s). T-0348 waits for this task.

## Amended by the reviewer (R-20261223-0652-reviewer, 2026-12-23)

From T-0162 (merged): the setup guide has the reader write the newest Raspberry Pi OS Lite (64-bit) in Imager's own list, because Imager 2 may not
customise a downloaded image.

- [ ] `release/firmware/README.md` step 1 names the same route as `release/guide/SETUP.md` step 2.1, or the finding says why the two differ.
- [ ] What a reader does when Imager offers only a newer Debian generation than `install.sh` expects is decided and written for the `OPEN` in SETUP's
      table "If setup stops"; so is when the clone of step 3.4 gets a release tag.
