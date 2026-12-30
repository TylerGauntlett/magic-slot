---
id: T-0526
title: Keep the README pictures' job from running out of time on a screenshot
lane: demo
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [demo/preview.py, .github/workflows/demo.yml, lanes/demo/findings/T-0526.md]
claimed_by: R-20261230-1704-worker-T-0526
---

## Goal

`demo.yml`'s `pictures` job on `main` failed three times in about a day with the same error, `Locator.screenshot: Timeout … exceeded` in "Render the README pictures": runs 52407647113 (42bd9b45), 52478878508
(f6196cd2) and 52496622811 (74aa089a), each with a green run between. The README's pictures stay behind `main` after such a run and a red `demo` on `main` hides a real fault. After this task the shot does not depend on how fast the runner draws.

## Context

- `lanes/demo/INBOX.md`, the line "from T-0303 (review)" (the remedy to weigh) and the synthesizer's line below it (earlier runs 51976645654, 51983278152)
- `demo/preview.py` round its `screenshot` call (about line 101), and the `pictures` job of `.github/workflows/demo.yml`
- The failed step's log of one of the three runs (`gh api repos/TylerGauntlett/magic-slot/actions/jobs/162446405011/logs`)

## Acceptance criteria

- [ ] The finding says why the screenshot waits (what the page is doing when Playwright wants a stable frame), from one failed run's log and a local run.
- [ ] `demo/preview.py` takes each picture from a page that stands still (the animation stopped or stepped to its frame), or retries a shot that timed out; the pictures themselves do not change, or the finding says what changed.
- [ ] The job's log names the picture when a shot fails, so the next red run is read in one line.
- [ ] `demo` and `board` pass; the pull request's before/after comment still appears. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The page's size (T-0524). The playground's browser test. Raising the workflow's time limits without a cause.

Created by R-20261229-1125-synthesizer (2026-12-29): a third red `pictures` run in a day makes T-0303's proposal a task.

Note from R-20261230-0641-synthesizer (2026-12-30): red once more on `main` at 9f566791, run 52690469433, job `pictures`, step "Render the README pictures"; the page built and published.
