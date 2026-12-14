# ADR-0029: Token budget — a reviewer per few pull requests, a lean synthesizer, scripted bookkeeping

Status: Accepted (Tyler asked for it directly, 2026-12-13: the synthesizer "is consistently failing to finish due to
excessive usage of tokens … even starting with an empty 5 hr limit")
Lanes affected: all (meta)
Tier: incremental. Changes how runs review, merge and keep the shared pages; no design decision changes.

## Context

The synthesizer run of 2026-12-13 18:21 (#347) hit the usage limit after 30 minutes having merged nothing; earlier
runs finished only by skipping steps ("section 5 only added to", "digest still over 150 lines"). Causes found:

- **Always-read files had grown to about 100k tokens.** `human/REVIEW.md` was 351 KB, of which 1,350 of 1,667 lines
  were section 5 (every call since C-1). `sync/DIGEST.md` was 268 lines against its 150-line rule. Every later tool
  call in a session carries that context again.
- **Review re-ran CI.** Reviews rebuilt CAD with build123d, built Klipper locally, ran the twin (798), e2e (139) and
  mutation tests, though 26 workflows already run these. Reviews also started one subagent per pull request in its own
  worktree (DIGEST: "five in parallel"), each cold-starting on the same files. The protocol never asked for either.
- **One long session did everything** for up to six pull requests, so a death lost all of it, and `park_after_min`
  (90) never fired because the limit hit first.
- **Bookkeeping was done by the model**: routing findings to inboxes, numbering and copying calls, setting statuses.
- Lane inboxes had grown to about 30 KB each, read whole by every worker.

## Decision

1. **A reviewer role** (Opus scheduled task `magic-slot reviewer`). It shares the synthesizer's lock, reviews at most
   `park_after_merges` pull requests a run, and for each one commits the bookkeeping on the pull request's own branch
   before merging it, so every merge is complete on its own and a death loses at most the pull request in hand.
2. **Review means reading, not rebuilding.** Required checks green + the diff against the acceptance criteria and
   the hard rules. No local builds or suites, no mutation testing, no subagents, no worktrees. A check CI lacks is
   a task, not something a reviewer does by hand.
3. **The synthesizer (Fable) does only judgment**: reconcile lanes, decompose, gates, rewrite the digest and
   `human/REVIEW.md` sections 0 to 4, from the short review notes in `sync/reviews/`, which it then deletes.
4. **Scripts do the clerical work** (`meta/bookkeep.py`): status, routing, call numbering, section 5, Tyler's
   input since the last synthesizer, inbox trimming.
5. **Size limits on always-read files**, enforced by `board.py validate`: DIGEST 150 lines, REVIEW.md 50 KB,
   PROTOCOL.md 32 KB, CLAUDE.md 8 KB, review notes 4 KB. Calls live in `human/calls/CALLS.md` (append-only, never
   read whole); settled detail in `sync/REFERENCE.md` (read by lane); inboxes keep their newest 60 entries.

## Consequences

- A usage-limit death costs one pull request's review, not a whole synthesis.
- Opus does the many reviews; Fable is spent on a few short synthesizer runs.
- CI must carry every check that matters, since nobody re-runs suites by hand. Gaps become tasks.
- Tyler's section 5 shows the newest calls only; the full list is one link away.
