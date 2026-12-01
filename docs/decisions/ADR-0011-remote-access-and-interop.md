# ADR-0011: Remote access and collection interop

Status: Proposed (human-assist session with Tyler, 2026-12-01)
Lanes affected: `app` (owner), `docs`, `sim`, `sys`
Tier: mixed. Decisions 2 and 4 are things Tyler would notice when using the machine, so they are **input to
headline 1 of `lanes/app/RECORD.md`** (T-0036) and are approved there, not here. Decisions 1, 3, 5 and 6 are incremental.

## Context

Tyler asked whether the project needs a separate "web lane" so the catalog can be viewed remotely, exported, and
synced with other systems such as Moxfield. The project exists to remove hand-syncing with a digital collection
(`docs/REQUIREMENTS.md`, Purpose), so the question is in scope. What the repo already says:

- R4 already requires "export for Moxfield", and the `app` lane's scope already lists the web app and Moxfield export
  (`lanes/app/LANE.md`). The companion app is already a web app served by the Pi (`docs/ARCHITECTURE.md`).
- ICD-05 already keys every printing on the Scryfall card `id` and already contains the export query.

What is not decided anywhere: reaching the app from outside the home network, whether "sync" means more than a
file export, and whether decks can be pulled in from Moxfield.

Facts that shape the choice:

| Claim | Tag |
| --- | --- |
| Moxfield collections accept a CSV import | [verified: https://gist.github.com/Jerakin/24be913c6106546136c45d1d028f9af9, 2026-12-01] (third-party copy of Moxfield's help text) |
| The exact CSV header Moxfield expects is still unverified | see ICD-05 section 4; needs a real export file from Tyler |
| A third-party tracker reports that Moxfield's own CSV export carries a Scryfall ID column | [verified: https://www.echomtg.com/blog/124/scryfall-ids-are-live-on-echomtg-import-from-moxfield-archidekt-and-manabox-in-one-click/, 2026-12-01] |
| Moxfield publishes no API documentation: a user on its feedback board reports building against its API by trial and error and asks for documentation | [verified: https://moxfield.nolt.io/1431, 2026-12-01] |
| Client libraries for Moxfield describe themselves as unofficial | [verified: https://github.com/spoved/moxfield.cr, 2026-12-01] |
| There is no official, documented way to write to a Moxfield collection from a program | [assumed] (none was found; absence is not proof) |
| Third-party tools read **public** Moxfield decks by URL through an undocumented endpoint | [verified: https://www.echomtg.com/blog/125/import-a-moxfield-deck-into-echomtg-in-30-seconds/, 2026-12-01] |
| Tailscale ships packages for Raspberry Pi OS, 32-bit and 64-bit | [verified: https://tailscale.com/docs/install/rpi, 2026-12-01] |
| Tailscale's Personal plan is free for non-commercial use | [verified: https://tailscale.com/plans/, 2026-12-01] |
| Tailscale's Personal plan device limit covers one Pi plus a few phones and laptops | [assumed] (sources checked give different limits; the lowest seen was 20 devices) |

## Options

| Option | For | Against | Cost |
| --- | --- | --- | --- |
| A. New `web` lane with a cloud-hosted copy of the catalog | Viewable anywhere with no setup on the phone | A second system to build, host, secure and keep in sync; needs accounts and a hosting bill; duplicates what `app` already owns | Hosting fee [assumed]; a lane's worth of work |
| B. Keep it in `app`: the Pi-served web app, reached remotely over a private overlay network; file export; no automated push | No new system; nothing exposed to the public internet; works with what ICD-05 already defines | Each device that views the catalog remotely must join the private network; Moxfield update is a manual import | None beyond a free account [verified: https://tailscale.com/plans/, 2026-12-01] |
| C. Option B plus automated push to Moxfield through its undocumented endpoints or a scripted browser | No manual import step | Depends on something Moxfield does not document and can change without notice; needs Tyler's Moxfield login stored on the Pi | Ongoing breakage risk |
| D. Do nothing beyond R4 | Least work | No remote view; no path from a Moxfield deck to a retrieval job | None |

## Decision

Option B.

1. **No new lane.** Remote view, export and interop belong to `app`, which already owns the web app and the Moxfield export.
2. **Remote view is the same app, not a second one.** The Pi-served web app is reached from outside the home over a
   private overlay network (Tailscale proposed). The service is never port-forwarded and never put behind a public
   tunnel in the MVP. On the home network the app works with no overlay at all, so remote access is an optional setup step.
3. **Export is a file and a URL.** The catalog exports as (a) a Moxfield collection CSV and (b) a plain-text decklist
   (`count name (SET) collector-number`). Every CSV row also carries `scryfall_id`. Each export is both a download
   button in the app and a plain HTTP GET on the service (shape defined in ICD-04), so a script or another tool can
   pull the current catalog on its own schedule. That GET is the project's whole "sync with other systems" surface for the MVP.
4. **Moxfield sync is one-way and user-triggered in the MVP**: export from the machine, import into Moxfield by hand.
   Automated push (Option C) is out until Moxfield documents a supported way to do it.
5. **Decks come in by pasted decklist (already R3).** Fetching a public Moxfield deck from its URL may be added as a
   convenience in front of the same parser. Because the endpoint is undocumented it must fail soft (the app asks for
   a pasted list instead), nothing else may depend on it, and tests use recorded fixtures, never the live site.
6. **Scryfall `id` stays the interchange key.** ICD-05 needs no change for any of the above.

## Consequences

- `app`: ICD-04 gains export endpoints and, optionally, a deck-fetch endpoint. T-0036 states decisions 2 and 4 in the
  record's headline 1 and lists "exposing the app to the public internet" and "storing a Moxfield login on the Pi"
  under "Would need re-approval".
- `app`: the service must not assume every client is on the home network; whether it needs its own login once an
  overlay network is in front of it is an open question for the remote-access task below.
- `docs`: the setup guide gains one optional section, "Reach your catalog away from home".
- `sim`: the end-to-end suite covers export (byte-for-byte against a fixture) and deck import from a recorded fixture.
- `docs/REQUIREMENTS.md` is **not** changed by this ADR. R4 already covers export. Remote view from outside the home is
  new scope; it is put to Tyler as Q-002 in `human/INBOX.md` and becomes a Want only on his answer.
- R5 (no foil, condition or language) means every exported row is a non-foil, default-language card. Accepted.
- Revisit if: Moxfield publishes an API (reconsider Option C); Tyler wants people outside his own devices to see the
  catalog (reconsider Option A or a read-only static export); the overlay network's free plan changes.

## Proposed next tasks (for the synthesizer to decompose; the ready queue is already full)

- [app] Verify the Moxfield collection CSV header and write the exporter — already proposed by T-0018; this ADR adds the
  plain-text format and the `scryfall_id` column. Needs Tyler's real export file.
- [app] Decide remote access in detail — confirm Tailscale on the Pi 4 against its current docs, how the service
  binds, whether the app needs its own login, and what the phone needs. Output: a finding plus the setup steps.
- [app] Add export and deck-import endpoints to the ICD-04 draft.
- [app] Evaluate fetch-by-URL for public Moxfield decks — record one real response as a fixture, define the fail-soft behaviour.
- [docs] Draft the optional remote-access section of the setup guide (after the `app` remote-access task).
