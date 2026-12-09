# R-20261209-0454-worker — T-0108 (vision)

(Saved as `-vision`: another run started the same minute and its log has this name.)

- Took T-0108 (lock #217). An earlier run's claim of the same task (#216, R-20261209-0449) had lost the worker-cap race and closed itself; its one-commit branch was replaced.
- **Index:** ICD-06 section 5. Built in CI, kept as a GitHub Release (`index-YYYYMMDD`, `index.npz` + `index.json`), fetched by the install (no user step), refreshed monthly in CI on new faces only and published only when the renumber audit and the 1,200-photo score pass, updated on the Pi when the user asks. Format 2 (columns) decided, not written. **The first release must be cut from run 47404038115's artifact before 2027-03-04.**
- **Background:** ICD-06 section 1a. Matte neutral grey, picture median 110 to 170, window = card place + tolerance + 2.5 mm, no band over 1 mm at the card's edge, and the card found against an empty-station picture. Closes conflict 8 for vision.
- New `lanes/vision/background_sweep.py` and `BACKGROUND-SWEEP.md` (stand-ins, about an hour of CPU).
- Surprising: today's `recog.locate` fails completely on a background that varies by ±30 levels, and a 3 mm dark band at the card's edge leaves only 8 to 14 % confident. T-0088's station (in review) has exactly such a band, 2.9 × 3.8 mm. Finding the card against the empty station recovers 89 % (100 % with the slope alone).
- Proposed: release task (priority 1), monthly refresh with a held-out-set test, format 2, the empty-station locate, app calibration and setup-screen work, SETUP.md chapter 6 text, conflict 8 closure.
