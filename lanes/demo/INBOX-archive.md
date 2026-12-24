# Inbox archive — `demo`

Older entries, oldest first. Agents do not read this file.

- from T-0084 (merged): the blueprint panel is live. With T-0068 merged it lists `retriever_envelope` as "in cad/ but not on this page" and counts it as a printed part: add it to `not_machine_parts` in `demo/blueprint.json` (one line; T-0103 or T-0080). T-0103's `demo/components.json` overlaps the `parts` table in `blueprint.json`: keep one → see `lanes/sim/findings/T-0084.md`
- from T-0068: `retriever()` in `cad/parts/retriever_envelope.py` returns named boxes for the whole retriever, ready to draw; T-0081 (collisions) is no longer waiting on T-0068. Reach is limited to 108.2 mm with a card held → see `lanes/cad/findings/T-0068.md`
- from T-0072: the lift's home switch is on the beam at the top and there is a fixed stop in the tower; show both when the retriever is drawn. `HOME` raises the lift first → see ADR-0020
- from T-0021: the assembly guide wants one generated picture per step that can go wrong, `img/A-<step>.png`, after T-0080 → see `release/guide/STYLE.md` ("Pictures")
- from ADR-0022 (Tyler, 2026-12-04): **this lane is new and is the top of the worker queue.** It owns the blueprint
  (`demo/`). First task T-0103: every part of the full build in the blueprint — motors, belts, leadscrew, rails,
  electronics, power adapter, pneumatics, wiring. Then T-0080 (draw from CAD meshes, after cad's T-0079) and T-0081
  (collision check, after T-0079 and T-0068), both priority 0; T-0083 after T-0080. Still in lane `sim`: T-0084
  (blueprint panel, in flight as PR #73), T-0063 (in review as PR #70), T-0082 (real move times). Everything routed
  to `sim` about the demo before this date applies here too → see `lanes/sim/INBOX.md`, `docs/decisions/ADR-0022-demo-lane.md`
- from T-0079: draw from `assembly.json` (artifact `blueprint`; wall (x, y, z) = glTF (x, −z, y) × 1000, no normals); two files now state positions and disagree, cad's manifest is the source (T-0110, T-0080) → see `lanes/cad/findings/T-0079.md`
- from T-0090: `track_rail`, `top_guide` and `cart` in `demo/blueprint.json` point at B-002, which tests none of them; a passed B-002 would colour them proven (T-0110) → see `lanes/qa/findings/T-0090.md`
- from T-0106: ten guide pictures are named (`img/A-1.1.png` … `A-12.2`), new part highlighted, the rest grey, from the front; they need the real meshes → see `lanes/docs/findings/T-0106.md`
- from review of #79: tag counts are 31 verified and 48 assumed, not 34 and 45; about 15 `[verified]` tags cite repo files; `preview.py` has no offline route (T-0111); the lane report was set to Proposed by the synthesizer with a note → see `lanes/demo/RECORD.md`
- from T-0082: `stats.time_by` is in the page's data, not shown yet; `demo/README.md` still lists distance-based move times as to do in two places; one sentence of `demo/template.html` and a few lines of `demo/build.py` changed; the session now takes 518 s of machine time (T-0111) → see `lanes/sim/findings/T-0082.md`
- from T-0093: the machine now draws the head back to the rear row before a carried card crosses the wall, and upper bins gain webs on the front lands; the page shows both once the twin (T-0123) and the CAD (T-0121) change → see `lanes/mech/findings/T-0093.md`
- from T-0077: looked-up sizes for coupler, V-wheel, pulley, motor, switch and tee nut replace `[assumed]` envelopes in `components.json` (T-0111) → see `lanes/bom/findings/T-0077.md`
- from T-0096: ADR-0021 accepted: the blueprint rules on what the machine is and does, never on a value; cad's manifest states a position once; the collision sweep is part of G2 → see `docs/decisions/ADR-0021-authority-order-and-freeze.md`
- from T-0091: two workers took the run id R-20261205-0126-worker; T-0081's run log is `sync/runs/R-20261205-0126-worker-T-0081.md` → see that file
- from Tyler's override O-4 (2026-12-05), which overrides C-110: every component as lifelike and functional as possible, real dimensions; the demo is the integration environment (T-0127, P0). O-2: a screen on the machine makes the "no screen" phone note and its test out of date (after T-0125) → see `human/REVIEW.md` section 0
- from T-0121: `collide.py` `goto()` was changed by cad to carry the travel rule (review it as yours; T-0123 removes the copy); manifest has `bin_tower_top`, `bin_cap_top`, `bin_prop` → see `lanes/cad/findings/T-0121.md`
- from T-0086: rails and mast are S-023, chain loops S-039, extra switches S-015; a new register row needs an entry or exclusion in `components.json` (T-0134) → see `lanes/bom/findings/T-0086.md`
- from T-0118: order-point lines OP-3 to OP-7 are this lane's and cad's: no box, every bought part a model, `stated_twice` empty, the full sweep, everything Tyler asked for shown → see `docs/decisions/ADR-0023-one-order-at-the-order-point.md`
- from T-0104: nothing to change; the replay is 12 s shorter and frames carry level 1 after HOME and PARK → see `lanes/sim/findings/T-0104.md`
- from the review of T-0083: the `blueprint-diff` job holds a write token while pull-request code runs (T-0132); `pictures` on `main` was not proven at merge → see `sync/runs/R-20261205-0802-synth.md`
- from the reviews of T-0110 and T-0127 (own lane): cable loops still stated twice; report counts disagree; rail tags are for other makers' bars; shaft test weak on Y and Z (T-0134) → see `sync/runs/R-20261205-0802-synth.md`
- from T-0070: the blueprint does not show the covers yet: three tall back covers and lift-off steps for a jam and a loose card, after T-0124 (proposed, not yet a task; OP-7) → see `lanes/mech/findings/T-0070.md`
- from T-0112: the page draws 19 amber see-through retriever envelopes with no rotation; five `stated_twice` rows added; the sweep still reads `retriever()`; the manifest's placeholders still lie in the retriever's path (T-0135 amended, now ready) → see `lanes/cad/findings/T-0112.md`
- from T-0123: travel frames carry `path` and the page animates along the corners; the demo session never shows a draw-back (T-0145) → see `lanes/sim/findings/T-0123.md`
- from T-0125: draw the screen and retire the 'no screen' note and test (T-0145, after T-0144) → see `lanes/sys/findings/T-0125.md`
- from T-0132: script changes to `diff.py` and `publish_pictures.sh` take effect on pull requests only after merge; closed pull requests lose their comment pictures on Mondays; follow-up T-0148 → see `lanes/demo/findings/T-0132.md`
- from T-0126: roller, sockets and `components.json` entries come with T-0147 → see `lanes/mech/findings/T-0126.md`
- from T-0124: machine height 275 mm; back covers, keepers and magnets are instances; the label still reads "Bin back panel" and no cover lift-off is shown (T-0152) → see `lanes/cad/findings/T-0124.md`
- from T-0136: tube size tags and three exclusions updated in `components.json`; T-0127's "S1 replaced by S2" motor note is wrong → see `lanes/bom/findings/T-0136.md`
- from T-0076: the panel's Home frame is the picture for the tower screen (T-0145) → see `lanes/app/findings/T-0076.md`
- from T-0133 (review): the D2F hole datum is `[assumed]` and doubted; a click on a lever identifies nothing; `loose()` handles only two model kinds (T-0151) → see `lanes/demo/findings/T-0133.md`
- from T-0142: the Pi's drawn position will move with T-0089; the Pi 4 drawing read (T-0111) also serves elec's T-0159 → see `lanes/elec/findings/T-0142.md`
- from T-0155: show a column joining (T-0171, after cad's T-0167); the track belt is gone (T-0151 amended) → see `docs/decisions/ADR-0027-wall-grows-by-columns.md`, `lanes/sys/findings/T-0155.md`
- from T-0147: the mast cap and roller ride the top rail on the page; 137 instances of 56 parts, 49 meshes; the bearings have no `turns` block → see `lanes/cad/findings/T-0147.md`
- from T-0069: `demo/build.py:1119` still requires a tray pop; the tray hold is now a magnet and lip → see `lanes/mech/findings/T-0069.md`
- from T-0055: the page, the envelope and `nema17.py` still show a NEMA 17 on the reach (cad T-0168) → see `lanes/mech/findings/T-0055.md`
- from T-0166: widths 634 / 850 / 1,066, cap with rack stub, riding motor, joint frames: nothing is drawn; the page still shows 818 mm and a belt (T-0167, then T-0171) → see `lanes/mech/findings/T-0166.md`
- from T-0071: `dc-jack` leaves the end cap for the tower base's left end wall; tray wires go to the Pi; one track loop → see ICD-02 section 7
- from T-0163: `measure_wall` and `add_column` are recordable twin actions (T-0171) → see `lanes/sim/findings/T-0163.md`
- from T-0056: no change; the collision sweep stays in build123d → see `lanes/cad/findings/T-0056.md`
- from T-0165: the lip is 4 mm to z 67 with a grub screw and a visible magnet; six tray springs and the pop go (`demo/build.py` 183-185, 1118-1120); the switches are hidden in the lintel (cad draws it in T-0182) → see `lanes/mech/findings/T-0165.md`
- from T-0089: eight parts in `demo/components.json` (pump, valve, tee, board, pi, regulator, vacuum-sensor, dc-jack) stand at old places; T-0183 moves them when the bases are drawn → see `lanes/mech/findings/T-0089.md`
- from review of T-0060 (#180, sent back): the head will arrive as five instances riding X, Z and Y (cage, plunger, mount, two posts); `test_assembly_page.py:179` assumes one; the rework edits that one assertion → see `tasks/T-0060-draw-the-pick-head-and-peel-post.md` "Rework"
- from T-0060: the head is in the blueprint (141 instances of 61 parts, 54 meshes); place the cup, fitting, switch and spring from `pick_head.in_place()` / `bought_parts()` and animate the plunger (proposed); `demo/tests/test_assembly_page.py:190-191` types in the 3.0 mm plate and 2.0 mm set-back, and its union tolerance (0.2 mm) has no margin → see `lanes/cad/findings/T-0060.md`
- from T-0087: the regulator is a named part (Mean Well DDR-15G-5) → see `docs/decisions/ADR-0019-*.md`
- from T-0167: T-0171 now waits on T-0192 (the assembly as starter plus add-on); the bases gained a rack curb, nothing moves → see `lanes/cad/findings/T-0167.md`
- from T-0144: the page draws the screen while its text says 'no screen'; a false 'display_cable in the beam band' line is on the blueprint: amended into **T-0145** (now ready); read the display's mechanical drawing through CI (proposed, in T-0145's amendment) → see `lanes/cad/findings/T-0144.md`
- from T-0094: ADR-0016's D5 bullet now says the tray switches are hidden in the lintel → see `lanes/mech/findings/T-0094.md`
- from T-0168: the reach is drawn (155 instances of 72 parts); the placeholder `track_idler` lies 4.0 mm in the NEMA 11's path (T-0151 amended); the page turns the reach shaft by 40 until fw sets 32 (T-0201); `photo_station` and its frame go in `not_machine_parts` when T-0061 merges → see `lanes/cad/findings/T-0168.md`
- from T-0102 and T-0143: relink drawn parts to S-044 to S-054 (T-0134's amendment), S-043 and S-056 (T-0145's amendment)
- from T-0088 (proposed): move the light strips to x 6.1 / 65.9 and clear the `replaced_by` notes, after T-0208 → see `lanes/elec/findings/T-0088.md`
- from T-0116 (proposed, two tasks): render the guide pictures to spec (1200 × 900 PNG, at most 250 KB, no words); build the guide pages with print CSS in the `demo` workflow → see `lanes/docs/findings/T-0116.md`
- from T-0115 (proposed): the first render list is 13 pictures → see `lanes/docs/findings/T-0115.md`
- from T-0187: labels updated in that PR; the blueprint is 148 instances of 72 parts
- from T-0129: `collide.py` `ceiling_b()` uses the cup switch's 1.5 mm for the lift's trip; should be 1.0 + 0.20, home row 0.70 mm (T-0135 amended) → see `lanes/fw/findings/T-0129.md`
- from T-0120: the numbers panel now reads one order, O-003, and `none` for owned rows; no change needed → see `lanes/bom/findings/T-0120.md`
- from T-0061: the stand's three pieces are in `not_machine_parts`; the strips move to ±29.9 mm when T-0217 draws the station → see `lanes/cad/findings/T-0061.md`
- from T-0134 (review): stale conflict text and the track motor's links are T-0218; (proposed) draw the cable chains as rolling loops
- from T-0138: (proposed, with sim) `collide.json` carries `envelopes` and `bought_obstacles` counts so OP-6 reads the run (T-0215 needs it; T-0135 is in the same file) → see `lanes/qa/findings/T-0138.md`
- from T-0138: `board.yml` and the demo's workflows are dispatched by `order point`: keep `workflow_dispatch:`
- from T-0135 (review): a moving bought part can drop out of the sweep with no test failing, the lift motor's conflict is hidden under the bracket's, and `collide.json` lacks the counts OP-6 needs: T-0222; `not_machine_parts` still names `retriever_envelope`: T-0218 (amended); the T8 nut against the tower is T-0151's (amended); (proposed) sweep the wire and tube runs once elec places them (T-0179, T-0194) → see `lanes/demo/findings/T-0135.md`
- from T-0215: OP-6 reads `drawn_retriever`, `bought_obstacles`, `interferences` and `accepted` from `collide.json` (T-0222) → see `lanes/qa/findings/T-0215.md`
- from T-0145 (own lane, review): merged; reading the Touch Display 2 drawing through CI and showing attention prompts on the glass are (proposed) → see `lanes/demo/findings/T-0145.md`
- from T-0182: Z home switch into its cradle, drop the `tray_release` label (T-0218 amended); tray switches are placed from `instance:plugN` → see `lanes/cad/findings/T-0182.md`
- from T-0177: `FILE_TO` and the page are in the new ids; tray switches are `tray-switch-10` to `-12` → see `lanes/sim/findings/T-0177.md`
- from T-0148 (own lane): merged; first run of `pictures` and `pictures-publish` on `main` to be checked; (proposed) strip nested markers in `bound_text`, correct the "nothing written" wording, add a `dependabot.yml` for `github-actions` → see `lanes/demo/findings/T-0148.md`
- from T-0151 (own lane): sent back as rework (#251 closed): D2F drawing misread, and `bin_shell` shares volume with the read D2F after T-0182; branch `task/T-0151` holds the reviewer's merge and correction → see `tasks/T-0151-draw-the-belt-drives-as-they-are.md`
- from T-0151: (own lane, merged) `cad/bought/d2f.py:64`'s `EVIDENCE` string still calls the lugs' width `[assumed]` though page 4 was read; the screw's turning is not visible (a marker under 60 kB, proposed); `ACCEPTED` is two entries (T-0183, T-0190) → see `lanes/demo/findings/T-0151.md`
- from T-0208: the station's strips are at ±29.9 mm (`demo/components.json:1630` draws ±31) with polarisers over strips and lens → see `lanes/vision/findings/T-0208.md`
- from T-0179: the wall-end switch wires and the track motor's lead run from the loop's arm at +44; no shape changed → see `lanes/elec/findings/T-0179.md`
- from T-0183: four new parts have no label in `demo/blueprint.json` (T-0218 amended); the track loop's rolling bend inside `base_umbilical` is (proposed) → see `lanes/cad/findings/T-0183.md`
- from T-0198: the stop tab gains slots (a 1.5 mm feature under the tower lid); nothing that shows changes → see `lanes/mech/findings/T-0198.md`
- from T-0203: after cad (T-0248) the cart plate in `components.json` ends at y 208 and the drop bracket becomes a web plus a foot (`demo/components.json:201,3382`) → see `lanes/mech/findings/T-0203.md`
- from T-0201: `demo/cad_positions.json` regenerated: the reach shaft's turn follows `machine.cfg`'s 32 mm → see `lanes/fw/findings/T-0201.md`
- from T-0199: the before/after comment is now also built when `lanes/fw/home_overtravel.py` or `lanes/cad/magnet_pull.py` changes → see `lanes/sys/findings/T-0199.md`
- from T-0204: five drawn wires still name S-035; point them at S-066, S-067, S-068 (T-0218, amended) → see `lanes/bom/findings/T-0204.md`
- from T-0212: the install can serve guide pages from an archive `guide-pages.tar.gz` with a top-level `index.html` on a `guide-YYYYMMDD` release; nothing publishes one yet. Build and publish it, then fw sets the `GUIDE_*` pins (proposed) → see `lanes/fw/findings/T-0212.md`
- from T-0206: the guide's render list changed (A-1.1, A-1.2 new; A-1.4 gone; A-6.1's reason) (T-0218, amended) → see `lanes/docs/findings/T-0206.md`
- from T-0228: draw the Z home lever pressed at travel height (in T-0254) → see `lanes/mech/findings/T-0228.md`
- from T-0188: no drawn shape changed; the frames, narrower lids and rail pieces arrive with T-0251 and T-0252 → see `lanes/cad/findings/T-0188.md`
