# Inbox — `docs`

The synthesizer routes other lanes' findings here. Newest first.

- from T-0035: wording for the three recognition outcomes is in the vision report's decision 3 table; whether "load the card data" is a user step is undecided until T-0108 → see `lanes/vision/RECORD.md`
- from T-0021 (own lane): `release/MANIFEST.md` still shows the guides as not started; the checker's "starts with a verb" test only checks for a capital letter; T-0106 drafts the shell chapters → see `lanes/docs/findings/T-0021.md`
- from T-0020: the manual can say "a new deck usually needs one visit; filing 100 cards usually needs none" `[assumed targets]` → see `lanes/qa/thresholds.md`
- from T-0022: Tyler needs accounts or guest checkout at nine sellers; a one-seller kit is not possible today → see `human/orders/order-01-bench.md`
- from T-0023: "never reach inside" needs the qualifier "in normal use; lid off to clear a fault" (conflict 11, T-0070) → see `docs/interfaces/README.md`
- from T-0033: the electronics chapter can state "two plugs, no mains wiring, no soldering" only once the three doubts in the elec report's decision 3 are closed (T-0087) → see `lanes/elec/RECORD.md`
- from T-0075: the user guide gains one concept, a **missing** card (the machine knows it left a pocket and not where it is; found when fed in again, or written off) → see `docs/interfaces/ICD-05-catalog-schema.md` section 3.7
- from ADR-0017 (Tyler, 2026-12-04): **the demo is the project's blueprint**: direction and outcome for every lane. A headline decision is not done until the blueprint shows it. Guide illustrations can come from the blueprint's pictures once T-0080 lands → see `docs/decisions/ADR-0017-demo-is-the-blueprint.md`
- from T-0058: describe the data source as the Scryfall bulk-data listing's JSON Lines file, not the JSON array → see `lanes/vision/findings/T-0058.md`
- from T-0059: the user guide needs two prompts explained: "a card is stuck in pocket N: pushed in / taken out" and "a card is loose inside" → see `software/service/STATE_MACHINE.md`
- from T-0036: the eight screens in the app report are the outline for the user manual's chapters → see `lanes/app/RECORD.md`
- from T-0064 and T-0065: the build guide gains "adding a bin" and "adding a level" (steps in ADR-0016); assembly order is base, keys, bin, back panel, next bin, lid → see `docs/decisions/ADR-0016-bin-module-mechanics.md`
- from ADR-0015 addendum 2 (Tyler, 2026-12-04): **front eject trays replace the lid caddies.** Feed, retrieved and reject piles slide out through the front of one input/output bin; the lid is unbroken. The user manual's steps are 'set the stack on the feed tray and push it shut' and 'take the pile from the retrieved tray' → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0015 addendum (Tyler, 2026-12-04): **the user never reaches inside**: feed, retrieved and reject piles sit in **lift-out caddies**; retriever-raised presentation is an upgrade. The user manual's intake and retrieve steps are 'load a caddy' and 'lift the caddy out' → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0015 (Tyler, 2026-12-04): the machine is **enclosed, stackable tissue-box bins** with the track and retriever inside a back corridor, and **feed / retrieved piles under openings on top**. Guides describe bins that stack and latch, a lid and a base module → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from T-0002: RK-27 is retired only at G4; → see `lanes/sys/findings/T-0002.md`
- from T-0013: B-003 is runnable today and is the first thing Tyler can do on the bench. → see `lanes/cad/findings/T-0013.md`
- from T-0017: nothing changes. → see `lanes/vision/findings/T-0017.md`
- from T-0050: assembly steps cite `S-`, `P-` and `F-` IDs only. → see `lanes/sys/findings/T-0050.md`
- from T-0057: the CI `print-files` artifact now contains `pocket_study`. → see `lanes/cad/findings/T-0057.md`
- from T-0014: if ADR-0005 stands, the electronics chapter has no mains wiring and no soldering → see `docs/decisions/ADR-0005-controller-and-power.md`
- from T-0012: print files are one `.3mf` per part from CI; a plate-level 3MF with print settings does not exist yet → see `lanes/cad/findings/T-0012.md`
- from T-0011: the builder assembles V-slot rail, V-wheels, GT2 belts and a leadscrew; the guide can lean on common 3D-printer practice → see `docs/decisions/ADR-0003-axes.md`
- from ADR-0011: the setup guide gains one optional section, "Reach your catalog away from home", if Tyler says yes to Q-007 → see `docs/decisions/ADR-0011-remote-access-and-interop.md`
- from T-0019: the user manual should say that pulling a new deck is a long job and that returning a deck together makes the next pull fast → see `lanes/app/findings/T-0019.md`
- from T-0073: the user guide should say the machine knows the card but will often ask which version (about half of cards on today's figures) → see `lanes/vision/findings/T-0073.md`
- from T-0067: the shell's assembly order is in the finding; the input/output bin goes on the top level → see `lanes/cad/findings/T-0067.md`
- from T-0034: the build guide needs a way to flash the board without compiling → see `lanes/fw/findings/T-0034.md`
- from T-0066 and T-0030: the architecture's "What it does" outline and the sys report's plain-words scope list can seed the user manual → see `docs/ARCHITECTURE.md`
- from T-0039: guides are judged by a cold reader who sees only `release/`; say so in `STYLE.md` (T-0115) → see `lanes/qa/RECORD.md`
- from T-0106: (own lane) eight format changes proposed, checker gaps (T-0115); chapter 10's tray steps can be written once T-0069 places the latch; chapter 12 waits on how the lids go on (T-0093) and what holds a pane → see `lanes/docs/findings/T-0106.md`
- from T-0090: "Set up the Pi" is written twice, in B-001 and B-002; the setup guide should be the one place → see `lanes/qa/findings/T-0090.md`
- from T-0103: the builder's guide can take part names and ids from `demo/components.json` → see `lanes/demo/findings/T-0103.md`
- from T-0093: chapter 12's `OPEN` is answered: rail into its end seats with the follower in the slot, then lids pressed on; upper-bin steps use a printed prop and back panels go on after the bins (T-0115) → see `lanes/mech/findings/T-0093.md`
