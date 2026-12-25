# ADR-0014: Autonomous lanes — decide, record, keep going

Status: Accepted (Tyler, 2026-12-04: "This should instead work lanes as far as possible, making best judgement along the way")
Lanes affected: all. Supersedes the question flow of `meta/PROTOCOL.md` and the gate ownership in `meta/PHASES.md`
that applied up to 2026-12-03. ADR-0009 (run lock) and ADR-0010 (parallel lanes, chaining) are unchanged.

## Context

By 2026-12-03 the project had stopped. Eleven task pull requests sat in review, eight questions sat in
`human/INBOX.md`, every lane record waited on Tyler, and G1 needed his approval before any F2 work could start.
The scheduled workers were switched off because the ready queue had drained into things only Tyler could unblock.
Most of those questions had a sensible default that an agent could have chosen (ship to the US, design for the
smaller Pi, two wall plugs, run SolidCraft in CI instead of in the session). Asking cost days; a wrong default
would have cost one rework task.

Tyler's instruction (2026-12-04): work each lane as far as possible on best judgement, unblock yourselves,
and give him three things to review instead of a stream of questions: **a 3D demo of the whole process**, **a
final report per lane**, and (implicitly, because agents cannot spend money) the purchases.

## Decision

1. **Agents decide; nobody waits on a question.** A worker that meets a choice it would once have asked about
   picks the option that is cheapest to reverse, records it as a *judgment call*, and carries on. A task may no
   longer be set `needs: human:…`; `board.py validate` rejects it.
2. **Judgment calls are visible and overridable.** Each one goes in the task's finding (section "Judgment calls")
   and in the lane report. The synthesizer copies new ones to `human/REVIEW.md` → "Calls you can override".
   If Tyler overrides one, the synthesizer turns his answer into a `rework` or new task; nothing else changes.
3. **Self-unblock ladder.** Before a task may be marked `blocked`, the worker tries, in order:
   1. *Decide*: pick the default, record the call (rule 1).
   2. *Route around access limits*: anything an agent session cannot reach (third-party GitHub repositories,
      Scryfall, package mirrors) is fetched or run in a GitHub Actions job, which has open internet. T-0040
      (Klipper) proved the route. The job's output is the evidence.
   3. *Simulate across the unknown*: a physical value nobody has measured is swept across a plausible range in
      the twin or a script, and the design is chosen to work across the range (or the range that breaks it is named).
   4. *Split*: do the part that does not need the missing thing now; create a child task for the rest.
   5. Only then `blocked`, and only with `needs: bench:B-xxx` (something must be printed, bought or measured)
      or `needs: order:O-xxx` (money). The same run creates the sibling task that keeps the lane moving on
      assumed values, so a lane is never idle because of the physical world.
4. **Two hard stops, and they stop only themselves.** Spending money (an order is a proposal until Tyler approves
   it in `human/REVIEW.md`) and physical work (printing, assembling, measuring). Virtual work in every lane
   continues past both on `[assumed]` values.
   *[2026-12-25, T-0200: **the order half is superseded by ADR-0023** (Tyler, 2026-12-04). There is one order, and Tyler
   places it himself at the order point, gate G3. Until then the parts list is not a proposal waiting for his approval. The
   two hard stops stand. Text left as written.]*
5. **Gates G1 to G3 become agent gates.** The synthesizer ticks one when every exit criterion in `meta/PHASES.md` is
   met and writes the evidence under the gate in `human/GATES.md`. The bench parts order is no longer part of G1;
   it gates only the bench tasks that need it. G3 still needs bench results, because its criteria are measured
   ones, but the synthesizer ticks it when the recorded results pass `lanes/qa/thresholds.md`. **G4 (MVP works)
   and G5 (release) stay Tyler's**, because only he can build and use the machine.
   *[2026-12-06, T-0139: **superseded in part by ADR-0023.** G3 no longer needs bench results: G3 is the order
   point (OP-1 to OP-14 met at one commit of `main`), and B-001 and B-002 run after the one order, in F4. The rest
   of this decision stands. Text left as written.]*
6. **Lane records become lane reports, reviewed at the end.** `lanes/<lane>/RECORD.md` keeps its name and its
   headline decisions, and gains the report sections (summary, what is proven and how, judgment calls, what waits on
   the physical world). Tyler's tick in `human/GATES.md` (L-lane) is still what makes a lane *complete*, and G5
   still needs every tick, but **no task waits on a tick**. If he rejects a headline decision, that becomes rework.
7. **The 3D demo is a build product.** `demo/build.py` drives the machine twin through intake, search and retrieval
   (with one injected fault) on the wall geometry the twin uses, and writes a single self-contained page,
   `demo/dist/index.html`. CI rebuilds it on every push to `main` and publishes it to GitHub Pages. Every lane
   whose decision changes what the machine looks like or does must keep the demo truthful (the `sim` lane owns it).
8. **One page for Tyler.** `human/REVIEW.md` replaces the question list in `human/INBOX.md`: the demo link, the lane
   reports with their status, orders awaiting approval, bench work he can do whenever he likes, and the calls he can
   override. The synthesizer rewrites it every run.
   *[2026-12-25, T-0200: the page no longer lists "orders awaiting approval". Its section 3 says what changed in the parts
   list and which lines of the order point are not met yet (ADR-0023). Text left as written.]*

## Consequences

- Faster: the board no longer drains into questions; the scheduled workers have work again.
- Risk: lanes can build on a wrong guess. Mitigations: prefer reversible options; every guess is listed where Tyler
  reads; the twin and CI check integration across lanes; G4 and G5 remain human.
- `[assumed]` tags will multiply. That is expected and honest; F5 still requires none left in `release/`.
- The eight open questions of 2026-12-01 are closed by the calls listed in `human/REVIEW.md` (2026-12-04).
