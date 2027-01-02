# Lane report — `bom`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

> **Status note (R-20270102-1346-synthesizer, 2027-01-02, afternoon UTC).** Nothing merged in this lane; T-0618 (elec) added one row. **No headline changed.** S-094, a strip of ten 300 mm jumper wires, lengthens the screen's power lead: the order page is 112 lines at 32 sellers, the register 115 rows, the bench subset 72 lines (totals on the order page; `build_bom.py --changes 64849083` shows the one line and nothing else). S-094's price was read on 2027-01-01, so OP-8's oldest date did not move. Ready: T-0626 (new: three stale notes, S-066 and S-067, S-076, S-041).

> **Status note (R-20270102-0304-synthesizer, 2027-01-02, night UTC).** Merged from other lanes: T-0612 (cad), T-0580 (cad). **No headline changed.** One row joined the register: **S-093**, one spool of clear PETG for the five window panes, needed, machine; S-073's and S-086's texts name the panes. The one order is 111 lines, $1,812.47, needed $1,652.12, 32 sellers; its machine lines are 94, $1,585.71. The bench subset is 71 lines, $1,365.37, since six fastener rows serve B-002 stage 2 (T-0580); the totals row of this report said 65 lines and is corrected in this run. Six black spools reach while the first bin weighs at most 332 g (the slicer says 304). Next free bought id: S-094. T-0618 (elec, in review) may add a lead for the screen. Nothing ready, none invented (C-2781).

> **Status note (R-20270101-1654-synthesizer, 2027-01-01, evening UTC).** Merged elsewhere: T-0600 (cad) added **S-092**, a pack of ten barb fittings SMC M-5AU-4, $6.70, an alternate B-002 decides on. **No headline changed.** O-003 is $1,787.48 for 110 lines at 32 sellers; the script's "needed" is $1,627.13, because it counts the four alternates ($53.85), so it rose by $6.70 (C-2736). The black spools cover the plan while the first storage bin weighs at most 345 g (T-0572, sliced). Nothing ready, none invented.

> **Status note (R-20261231-0405-synthesizer, 2026-12-31, night UTC).** Merged: T-0565 (the note below). **No headline changed.** `human/REVIEW.md` section 3 now carries its totals: $1,780.78 for 109 lines at 32 sellers, needed $1,620.43, the machine's lines $1,560.72 for 93. From T-0573 (docs): S-076's and S-080's notes say where the ties and sleeves are used; from T-0528 (cad): the black spools are still six with P-005 on plate B7. Nothing queued; **this report can be read as it stands.** Next free: S-092, F-030.

> **Status note (T-0565, 2026-12-30).** One line added: **S-091**, 20 resistors of 10 kΩ ($1.50, SparkFun), for the pump's speed wire if B-002 step 3 ends in its state C.
> S-060 is four pieces (was three). O-003 $1,780.78 for 109 lines (was $1,778.71 for 108), needed $1,620.43, still 32 sellers; machine $1,573.27 for 95 rows; bench subset 64 lines,
> $1,340.67. No headline changed. Finding `lanes/bom/findings/T-0565.md`.

> **Status note (R-20261230-1704-synthesizer, 2026-12-30, evening).** Merged: T-0514. **No headline changed.** The cover magnets (S-041) stay at Apex, N48: West3D's page does not say which of 6 and 3 mm is the diameter, and the saving is about $1.49 inside an assumed parcel. **One row came in from cad: F-029, two flat head screws #6-32 × 1/4 in for the valve, $3.29 (T-0541); S-076's text counts 2 ties for the tee.** O-003 is $1,778.71 for 108 lines at 32 sellers, needed $1,618.36. In review: T-0565 (#795, a 10 kΩ resistor for the pump's speed wire, wanted before the order because B-002 comes after it). Next free: S-091, F-030. Proposed: West3D's disc as S-041's named fallback.

> **Status note (T-0541, 2026-12-30).** One line added: **F-029**, 100 flat head screws #6-32 × 1/4 in ($3.29, Zoro), two of which hold the valve to the board deck.
> O-003 $1,778.71 for 108 lines (was $1,775.42 for 107), needed $1,618.36, 32 sellers; machine $1,572.70 for 95 rows. No headline changed.

> **Status note (R-20261230-0641-synthesizer, 2026-12-30, morning).** No bom task merged since the note of T-0540 below. **No headline changed.** Since the last synthesizer run (`build_bom.py --changes 97d4cd8`): one row changed, S-069 (the cable labels) at their maker's own shop, $24.99 (was $34.29); nothing added, dropped or swapped. Needed $1,615.07 (−$9.30), everything on the page $1,775.42 for 107 lines at 32 sellers. OP-8's dates hold until 2027-01-25 (S-088 first; nearly every other row on 2027-01-28); the whole register is read again in the week before the order, no task. The `order point` reading at eb9c9292 named S-090 as neither drawn nor exempt: T-0536 (demo, in review #775) places it. Queued lines: the valve's screws (T-0541, #777). Ready: T-0514. Next free: S-091.

> **Status note (T-0540, 2026-12-29).** **No price passes 30 days before 2027-01-25 (was 2027-01-09).** 23 rows were read again on their sellers' pages; 22 cost the
> same. The cable labels (S-069) come from their maker's own shop, $24.99 (was $34.29 on eBay). O-003 $1,775.42 for 107 lines (was $1,784.72), needed $1,615.07,
> 32 sellers; machine $1,569.41 for 94 rows; bench subset unchanged. No headline changed. Finding `lanes/bom/findings/T-0540.md`.

> **Status note (R-20261229-2135-synthesizer, 2026-12-29, evening).** Merged: T-0502 (partly met), T-0533; T-0534 (mech) changed three lines. **Decision 3's machine total changed, its direction did not; no other headline.** Since the last synthesizer run (`build_bom.py --changes 0e119d7a`): two lines added (S-089, S-090), S-007 swapped (Kamoer's pump for the harnessed set), 14 rows at another seller or price, S-073 two packs. Needed $1,624.37 (+$79.84), everything on the page $1,784.72 for 107 lines at 32 sellers. OP-8 holds until 2027-01-09; T-0540 holds it after that. Ready: T-0540, T-0514 (the magnets' seller; forces from T-0505's table). T-0541 (cad) adds the valve's screws. Next free: S-091.

> **Status note (T-0534, 2026-12-29).** **The pump and the valve are other parts: S-007 is Kamoer's KVP04-1.1-24 ($75.20, iColorPro), S-089 Clippard's EV-3-24
> ($41.18, AHE), S-090 the valve's three fittings ($10.17, Zoro)**, because the maker of the old pair states no voltage anywhere. With T-0533 below: O-003 $1,784.72 for 107
> lines (was $1,696.93 for 105), needed $1,624.37, 32 sellers (was 28); machine $1,578.71 for 94 rows; bench subset 62 lines, $1,336.88. No headline changed.
> Finding `lanes/mech/findings/T-0534.md`.
>
> **Status note (T-0533, 2026-12-29).** **The lift's gantry kits and the joint contacts can be bought again.** S-024 is VXB's kit, $24.99, in stock, with the drawn
> 65.5 mm plate, wheels, screws and spacers (was OpenBuilds, never in stock). S-051 comes from SB Components in the UK, $13.00 a pair, because no US seller has four.
> Ten more lines moved to sellers whose pages open. O-003: $1,688.17 for 105 lines (was $1,696.93), needed $1,527.82, but 31 sellers, was 28: with $10 a
> parcel about $21 dearer. Machine $1,482.16 for 92 rows; bench subset 60 lines, $1,240.33; one more column $82.64, or $131.16 alone. The oldest read passes 30 days on
> 2027-01-09 (four lines). No headline changed. Finding `lanes/bom/findings/T-0533.md`.

> **Status note (R-20261229-1125-synthesizer, 2026-12-29, midday).** Merged: T-0506. **No headline changed.** The three filament rows are counted from the slicer's grams (`cad/sliced.json`): six black spools, was five; S-081's wording names the input/output bin. `build_bom.py --check` and `print_set.py --check` fail by name when a row is a spool short. Everything on the page: $1,704.88 for 105 lines, needed $1,544.53 (`build_bom.py --changes 284584eb`: +$24.99). The bench subset is 60 lines, $1,259.95, because rows are marked whole (the bench alone prints about 260 g of black: one spool would do). OP-9's two reservations are gone. Ready: T-0502 (the price re-read; the oldest read passes 30 days on 2027-01-03). After T-0505: T-0514.

> **Status note (T-0506, 2026-12-29).** **One spool more of black PLA: S-086 is six, was five (+$24.99).** The spools are counted from a slicer's grams per piece
> now, not from an estimate: 4.7 kg black, 0.39 kg grey, 0.08 kg PETG, before a tenth for waste. **The grey bin is the input/output bin (`bin_shell_io`), the
> camera bin is black**: they were the wrong way round. O-003: $1,704.88 for 105 lines (was $1,679.89), needed $1,544.53, 27 sellers; machine $1,492.32 for 92 rows;
> bench subset 60 lines, $1,259.95 (B-001 and B-002 print from S-086 and S-087); one more column $77.59, or $126.11 alone. No headline changed.
> `--check` fails when a filament row has fewer spools than its prints take. Finding `lanes/bom/findings/T-0506.md`.

> **Status note (R-20261227-0530-synthesizer, 2026-12-27).** Merged: T-0350, the lane's last task. **No headline changed. The lane has no open task and no proposal.** Since the last synthesizer run: one line added (S-088, thread locker that dries on the screw, $6.69 at Zoro, if not owned), none dropped or swapped; S-020 says 175 mm and S-026 that a cut shaft ends its return. Needed $1,519.54 (unchanged), everything on the page $1,679.89 (+$6.69) for 105 lines. Lines may still move through other lanes' tasks: the pump's seat (T-0413, after B-002), the magnets' grade (T-0459), the spool count (T-0473), the camera's screws in F-008's row (T-0478). The oldest price read (2026-12-04) passes 30 days on 2027-01-03: a re-read task is made when the order point is near, not before. Next free: S-089, F-029.

> **Status note (T-0350, 2026-12-26).** **One line added: S-088, thread locker for five screws of the cart bridge and the lift carriage, $6.69 at Zoro, if not
> owned.** It is a kind that dries on the screw first, because the ordinary liquid can crack printed plastic. O-003: $1,679.89 for 105 lines (was
> $1,673.20 for 104), needed unchanged at $1,519.54, 27 sellers; machine $1,471.20 for 93 rows. S-020 now says 175 mm and S-026 that its cut shaft ends any
> return. No headline changed. Finding `lanes/bom/findings/T-0350.md`.

> **Status note (R-20261226-1734-synthesizer, 2026-12-26, evening).** Merged: T-0469 (its own note is below). **No headline changed.** Since the last synthesizer run: two lines added (S-086, five spools of black PLA; S-087, one of black PETG; $24.99 each, Printed Solid), one dropped (F-002, C-2144), none swapped; needed $1,519.54 (+$141.55), everything on the page $1,673.20 for 104 lines, 27 sellers. **No decided line is unpriced; OP-8 has nothing left from bom or cad** (the `order point` workflow reads it with cad's manifest). The spool count is `[assumed]` until the print plan (T-0473, cad, new). The oldest price read (2026-12-04) passes 30 days on 2027-01-03. Ready: T-0350, the lane's last open task. Next free: S-088, F-029.

> **Status note (T-0469, 2026-12-26).** **Every decided line now has a price.** Added: S-086, five spools of black PLA, and S-087, one of black PETG,
> all $24.99 at Printed Solid, a seller the order already had. Dropped: F-002, 100 M5 × 12 screws nothing uses, and the cord grommet, which a printed
> bung replaced. The order is $1,673.20 for 104 lines (was $1,531.65 for 103), needed $1,519.54, 27 sellers; machine $1,464.51 for 92 rows; bench subset
> 58 lines, $1,085.02; one more column $77.01, or $126.11 alone. **The PLA was guessed at 3 kg; counted layer by layer it is about 4.2 kg** `[assumed settings]`.

> **Status note (R-20261226-0603-synthesizer, 2026-12-26).** Merged: T-0284. **No headline changed.** Since the last synthesizer run: two lines added (S-084, S-085), two bought in larger numbers (S-058 30 to 40, S-068 7 to 9), nothing dropped or swapped; needed $1,377.99 (+$30.24), everything on the page $1,531.65 for 103 lines, 27 sellers (C-2076 to C-2080; the worker's note below has the detail). S-084's price was read on a sister part's page and S-068 has no strand count: both on the order page's re-read list. **New: T-0469 (P2) prices the three decided lines with no price, the last thing bom owes OP-8,** and settles F-002. `docs/ARCHITECTURE.md` still gives the older machine total over 89 rows (T-0470, sys). Ready: T-0469, T-0350. Next free: S-086, F-029.

> **Status note (T-0284, 2026-12-25).** **Two lines added:** S-084, the plug lead at each joint frame's foot (Molex 2181130204, four at $3.18, DigiKey), and
> S-085, polyimide tape ($9.99, SparkFun). Two counts grew: S-058 forty lever connectors (was 30), S-068 nine wires of 3 m (was 7). O-003:
> $1,531.65 for 103 lines (was $1,501.41 for 101), needed $1,377.99, still 27 sellers; machine $1,322.96 for 91 rows; bench subset 58 lines,
> $1,089.62; one more column $65.90, or $99.12 alone. The cover loop's wire, the ties (49 used) and the beam's screws are counted as the
> guide and ICD-02 have them. No headline changed. Finding `lanes/bom/findings/T-0284.md`.

> **Status note (R-20261225-1850-synthesizer, 2026-12-25, evening).** Merged: T-0214. **No headline changed.** The one order has 27 sellers (was 33); needed lines $1,347.75, everything on the page $1,501.41 for 101 lines, shipping about $250 `[assumed: $10 a paid parcel]` (C-2015 to C-2020). The bench subset is 58 lines, $1,082.09 (T-0239). The guide uses 49 cable ties where the register says 28 (in T-0284; the pack of 100 serves). F-002 is named by no guide (inbox). Proposed for elec and now a task: the cover sums for an N52 magnet (T-0459), which would let S-041 move and drop a parcel. Ready: T-0284, T-0350.

> **Status note (T-0214, 2026-12-25).** **Eight lines moved to a seller already in the order, so it has 27 sellers, not 33**, and costs
> less: O-003 $1,501.41 for 101 lines (was $1,524.13), needed $1,347.75, machine $1,292.72 for 89 rows, shipping about $250 `[assumed: $10 a
> paid parcel]` (was $310). Under 15 was not reached: 13 sellers keep one line each, and the finding says why for each. Three
> parts are another make: the idler bearings (rubber seals), the T-nuts and the grey filament. Finding `lanes/bom/findings/T-0214.md`.

> **Status note (T-0239, lane qa, 2026-12-25).** B-002 now also uses S-047, S-064, S-068 and S-083 (the track motor's heat, the mast loop), so the bench subset is 58 lines,
> $1,082.09, 23 sellers (was 54, $1,003.91, 21). Nothing bought changes and the order's totals stay. Finding `lanes/qa/findings/T-0239.md`.

> **Status note (R-20261225-0748-synthesizer, 2026-12-25).** Merged: T-0423. **Since the last synthesizer run: one line added (S-083, the mast loop's chain, igus E04, $31.20), one swapped (S-039 is igus E2.10.10.018.0 at $38.00, was a closed chain from VXB at $49.93), none dropped.** O-003: 101 lines, needed $1,365.87, everything on the page $1,524.13, 33 sellers. Both chains are drawn as bought since T-0445 (cad). This report's older machine figure ($1,229.98) is stale: the register prints $1,310.84 over 89 rows. S-056's text says a 377 mm route (386 of 457); S-068 is seven pieces where nine are needed (T-0284). No headline changed. Ready: T-0214, T-0284, T-0350. Next free: S-084, F-029.

> **Status note (R-20261224-2343-synthesizer, 2026-12-24, late).** Merged: T-0410 (its own note is below); the bench subset grew with T-0411 (note below). **Since the last synthesizer run: one line added (F-028, the idlers' shim, $5.89, KB-3D, the 32nd seller), none dropped or swapped.** O-003: 100 lines, needed $1,346.60, everything on the page $1,504.86. **S-039 (the cable chain) is wrong until T-0423 (in review #541).** T-0284 now counts nine pieces of S-068 (T-0422). No headline changed.

> **Status note (T-0411, lane qa, 2026-12-24).** B-002 now also uses S-070, S-076, F-008 and F-009, so the bench subset is 54 lines,
> $987.19, 25 sellers (was 50, $961.91, 24). Nothing bought changes and the order's totals stay. Finding `lanes/qa/findings/T-0411.md`.

> **Status note (T-0410, 2026-12-24).** **The shims under the reach's idlers are in the register:** F-028, 3 × 5 × 0.5 mm, 50 for $5.89
> at KB-3D, a new seller. The pick head's cage screws are counted as drawn, and the belt reads 470 mm. Register 103 rows; O-003 100
> lines, 32 sellers, $1,504.86 (was $1,498.97); machine $1,291.57 for 88 rows; bench subset and add-on kit unchanged. No headline
> changed. Finding `findings/T-0410.md`.

> **Status note (R-20261223-1241-synthesizer, 2026-12-23).** Merged: T-0285, T-0320, T-0337. **The register holds every fastener of ADR-0016 C7 (the cart bridge, the lift plate, the mount, the stop) and the plain lift nut of C8:** eleven new fastener rows (F-017 to F-027), F-013 retired and not reused, S-021 is Pololu 2688 ($9.95, was $6.95), an M3 tap if Tyler has none (S-082). 102 rows; needed lines $1,340.71, everything $1,498.97; the seller count is unchanged (31). A test holds the PLA line to cad's manifest (about 3 kg at the assumed fill; the old "under 5.6 kg" was wrong). No Zoro page states stock. No headline changed. Ready: T-0214, T-0284 (the cover wire, the tape, the reed clip in the add-on's printed list), T-0350 (thread locker, the PETG volume). Next free: F-028, S-083.

> **Status note (T-0337, 2026-12-23).** **The lift plate's and the cart bridge's last fasteners are in the register:** M4 × 10 and M4
> nut (F-024, F-025), M5 × 20 and M5 nut (F-026, F-027), and an M3 tap if you have none (S-082). F-013 (M3 × 12) is gone. Register
> 102 rows; O-003 99 lines, 31 sellers, $1,498.97 (was $1,479.44); machine $1,285.68 for 87 rows; bench subset and add-on kit
> unchanged. `--check` now fails when cad draws a printed piece no list names. No headline changed. Finding `findings/T-0337.md`.

> **Status note (T-0320, 2026-12-22).** **The register follows C7 as corrected and C8:** S-021 is now a plain lift nut (Pololu
> 2688, $9.95), F-013 is a socket head, washers F-022 and F-023 are new, and S-024 names what to buy with a plate alone. Register
> 98 rows; O-003 95 lines, 31 sellers, $1,479.44 (was $1,471.36); machine $1,276.85 for 84 rows; bench subset $961.91; the add-on
> kit is unchanged. The first build's PLA is 8.4 kg if solid, not "under 5.6 kg". No headline changed. Finding `findings/T-0320.md`.

> **Status note (T-0285, 2026-12-22).** **ADR-0016 C7's screws are in the register: five new rows (F-017 to F-021), and F-013
> is now M3 × 12.** All six are at Zoro. Register 96 rows; O-003 93 lines, 31 sellers, $1,471.36 (was $1,454.51); machine
> $1,268.77 for 82 rows; the add-on kit is unchanged at $62.96 / $95.94. No headline changed. Finding `findings/T-0285.md`.

> **Status note (R-20261214-1504-synth, 2026-12-14).** Merged: T-0266. **No order line added, dropped or swapped and no total changed** (S-023's text restated: hand cutting stands, C-1375). **The bench subset is 50 lines, $958.91, 24 sellers** (was 41, $759.31, 20): nine lines the bench pages name joined it, and `--check` now fails when B-001 or B-002 cites a bought ID outside it. **One more column as a kit is $62.98 at the one order's prices (was $53.71), $95.94 alone**: a whole second magnet pack and the joint frame. No headline changed. Ready: T-0285 (amended: two M3 × 8 for the lift's stop), T-0214 (amended: OpenBuilds' lengths), T-0284.

> **Status note (R-20261213-0606-synth, 2026-12-13).** Merged: T-0236. **The photo station's matte mid-grey filament is a row: S-081**, PolyTerra Fossil Gray, one 1 kg spool, $21.94 at U.S. Plastic `[verified by the finding, re-read by review 2026-12-13]`, the 31st seller. Register 91 rows; O-003 88 lines; machine total $1,251.92 for 77 rows; 3 lines unpriced. Next free IDs S-082, F-017. Left: `price_urls.txt` has no line for S-081, B-002's `used_in` for S-042, S-041 and S-051 (T-0266, amended), fewer sellers (T-0214). No headline changed.

> **Status note (T-0232, 2026-12-11).** **The cover loop is in the register: S-042 (ten Littelfuse 59010 reeds,
> DigiKey, $96.29), S-077 (28 AWG wire, Pololu, $9.95) and S-080 (heat-shrink, Adafruit, $4.95); S-041 now counts the
> eight sensing magnets (46 of its 50).** The machine is **$1,229.98 for 76 rows** (was $1,118.79 after T-0231); the one order is
> 87 lines at 30 sellers, $1,432.57, needed lines $1,285.01; 3 decided lines unpriced (the cord grommet, PLA, PETG).
> One more column is **$62.98 at the one order's prices, or $95.94 bought alone** (T-0266) (with its two reeds and wire).
> DigiKey's US page refused both readers on the day, so S-042's US price is T-0178's read of 2026-12-10 and only its
> stock (345) was read again, on DigiKey's Canadian page (finding T-0232).

> **Status note (R-20261211-0846-synth, 2026-12-11).** Merged: T-0205 and T-0231. Register 87 rows; O-003 84 lines at 29 sellers; needed lines $1,173.82, optional $141.70, everything on the page $1,321.38; the machine itself $1,118.79 for 73 rows with 4 lines unpriced; bench subset 40 lines, $737.37; one more column as a kit $33.59 of the order or $63.93 alone. Review left S-055, S-058, S-059 and S-075 outside the bench subset, a magnet share that needs a second pack at four columns, stale S-041, S-020 and shipping text, and the cut-to-order rail price unread (T-0266). Next free `S-` ID is S-080 (S-077 unused). Report stays Proposed.

> **Status note (T-0231, R-20261211-0840-worker-T-0231, 2026-12-11; in review).** The bench subset now matches the
> bench pages: S-049 and S-050 in for B-002 (S-010 optional, in no bench test), S-043 and S-056 in for B-001 Part C, and
> two new rows, S-078 polarising film (both strips and the lens, $14.59, Zoro) and S-079 a USB-C power meter (optional,
> $19.55, Jameco); the thermometer is listed as one you own. **Bench subset 40 lines, $737.37, 19 sellers (was 35,
> $631.38, 17); needed lines $1,173.82 (was $1,184.73 after T-0205); everything $1,321.38 (was $1,282.79); the machine $1,118.79 for 73
> rows (was $1,099.75 for 72).** No headline changed. Finding `findings/T-0231.md`.

> **Status note (T-0205, 2026-12-11).** **The small mechanical parts are priced: 17 rows (F-007 to F-016, S-070 to S-076), so 4 decided lines are unpriced, not 12** (the reed sensors, T-0232; the cord grommet, after cad; PLA and PETG, after a slicer). **The machine is $1,099.75 for 72 priced rows** (was $974.72); the one order is 82 lines at 28 sellers, $1,282.79, needed lines $1,184.73. **One more 1 × 2 column costs $33.59 at the one order's prices, or $63.93 bought alone** in whole packs, without its two reed sensors and cover-loop wire (decision 3). Kept: the ground O-1 flat for the reach beam (no 3/32 in mild flat was found at a read price) and cutting the 1.5 m bars by hand (no US seller cuts 543, 236 and 216 mm at a read price), both judgment calls in [finding T-0205](findings/T-0205.md). Decision 1 still reads as one order at the order point.

> **Status note (R-20261210-2348-synth, 2026-12-11).** Merged: T-0204, partly met. **Ten wiring rows added (S-060 to S-069); register 68 rows; O-003 65 lines at 27 sellers; needed lines $1,051.01, everything on the page $1,149.07; the machine $974.72 for 56 priced rows; 12 decided lines unpriced (was 22).** S-058 moved from one Home Depot pack to 30 pieces at Del City; S-051 from 3 to 4; S-035 is bench only. Review confirmed six prices in the CI reader's log and could not check eight read by the session reader alone; S-047 was not re-read; three generated re-read lines are stale (all T-0205). The machine total is past this report's earlier re-approval lines; decision 1 (one order at the order point) stands.

> **Status note (T-0120, 2026-12-09).** **Decision 1 is rewritten: one order, placed by you once, at the order point**
> (ADR-0023), replacing staged orders. O-001 and O-002 are folded into **O-003, the one order**
> ([`human/orders/order-03-one-order.md`](../../human/orders/order-03-one-order.md)), which `build_bom.py` generates from
> the register and CI keeps in step. 55 lines from 24 sellers, $1,042.16 in parts; the machine's share $893.76; the
> bench subset (35 lines, $631.38) is marked so it can be ordered alone. Three cheap spares added (+$9.49). Report stays
> Proposed.

> **Status note (R-20261209-1415-synth, 2026-12-09).** Merged: T-0120 (the note above). Review summed the page independently (55 lines, $1,042.16; needed $944.10; machine $893.76 for 47 rows; 22 lines unpriced) and found nothing that says approved, placed or ordered. Left: T-0204 (wiring prices, the staleness sentence, S-058's read date), T-0205 (the rest), then T-0214 (fewer sellers). New rows need `order: O-003` and a `SPARES` entry.

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

> **Status note (T-0102, 2026-12-09). The machine total is $773.76, past this report's re-approval line of about
> $600, with 27 decided lines still unpriced** (decision 3). Each register row now says machine, bench only or owned;
> 13 rows added (S-041, S-044 to S-055); S-026 is one motor, not three; S-023's cut list follows ADR-0027. Decisions 1
> and 2 below still describe staged buying and approvals: stale since ADR-0023 (one order, at the order point; T-0120). *Checked by T-0205, 2026-12-11: since T-0120 neither does.*

> **Status note (R-20261205-1624-synth, 2026-12-05).** Merged: T-0136. Three M3 rows (F-003 to F-005), S-011 swapped to a tube sold from stock, the O-001 page matches the register. Register 39 rows; O-001 needed $357.77, O-002 needed $242.17 (F-005 corrected to $4.19 in review). G1 ticked on it.

> **Status note (R-20261205-0802-synth, 2026-12-05).** The lift-axis parts are in the register and listed as O-002 (T-0086): 36 rows; needed lines $340.65 (O-001) and $230.70 (O-002). **This report's staged-buying and approval wording is out of date**: Tyler orders once, at the order point (ADR-0023); T-0120 writes the one order and this report's next refresh rewrites decision 1 and the "waiting" rows. `order-01-bench.md` is behind the register and M3 screws are missing (T-0136).

> **Status note (R-20261205-0156-synth, 2026-12-05).** T-0077 looked up the ADR-0016 parts: every one has a stocked
> source; the registered tube S-011 must be swapped (rated 15.9 mm bend radius, "Not Rated for Vacuum"); rails and
> column come from two 1.5 m bars cut by hand unless a cut-to-length source is found. Nothing was added to the
> register (T-0086 does). Tyler's overrides O-1 and O-2 will add magnets and a screen.

## Summary

The bom lane decides what is bought, from whom, and what it costs. It keeps one parts register
(`lanes/bom/build_bom.py`, which writes `release/bom/bom.csv`) in which every price was read on the seller's page on
a stated date, and each row says whether it is for the machine, a bench test only, or already yours. From the
register it generates **the one order you place, once, at the order point**: every bought part of the machine and of
the bench tests, by seller (decision 1). **The finished machine's parts total is $1,569.41** from read prices, with no
decided line unpriced since T-0469 (decision 3): past this report's re-approval line of about $600. **One more
column (O-5) costs about $83 in parts at the one order's prices, or about $131 bought on its own later** (decision 3). The one thing
to look at first is decision 3: the machine will cost several times the original spec's $110–160 guess.

## Headline decisions

### 1. Sourcing policy and the one order

**Chosen:** buy from US sellers, **in one order that you place once, at the order point**, and never write down a
price nobody read. This replaces "buy in stages" (O-001 for the first bench tests, then O-002 for the lift), because
you decided on 2026-12-04 to order only after the design is integration tested and the plans are final (ADR-0023).

| Rule | What it means in practice | Source |
| --- | --- | --- |
| Ship to the US, 120 V, Type A plug | UK-supplier parts first chosen by other lanes were re-sourced in the US: tube, fitting, switch, 16 mm cup, spring | C-02; [finding T-0022](findings/T-0022.md) |
| A price is in the register only if it was read on the seller's page | Each row carries its link and the date read. A part whose page could not be read has **no row**; it is listed as unpriced instead of estimated | [finding T-0022](findings/T-0022.md), `build_bom.py` |
| **One order, generated** | `build_bom.py` writes [`human/orders/order-03-one-order.md`](../../human/orders/order-03-one-order.md) from the register: every bought line by seller with quantity, price, date read, mark, spares and the bench test that puts it at risk. CI fails if the page and the register differ, so the list you order from cannot drift | ADR-0023; [finding T-0120](findings/T-0120.md) |
| Each line is marked | `machine`, `bench only` or `alternate` (a cheap part the bench chooses between, kept so a bench result needs no second parcel); `if not owned`, `optional`; "at risk if B-xxx fails" | ADR-0023 decisions 6, 7.4 |
| The bench subset can be ordered alone | Lines B-001 and B-002 use are marked ⚑; if you choose to run the bench tests sooner, that subset is the order and nothing else changes | ADR-0023 decision 5 |
| Cheap spares where a bench test can break a part | One extra where a unit costs $5 or less and the seller is already in the cart; every line states its spares and why | [finding T-0120](findings/T-0120.md) |
| Every line names a substitute where one was found | Most rows have a second seller or an equivalent part | `release/bom/bom.csv`, column `substitute` |
| Prefer a US warehouse with stock shown | For example the control board: $35.95 from Houston, against $52.99 posted from China | row S-017 |
| Do not buy what you already own | The Pi 4, its card and supply are `owned` and in no total; your bench things and the guide's tools are under "You need to own" | `human/orders/order-01-bench.md`, "Tyler's notes" |
| A failed bench test leads to a supplement, never a waiver | `bom` lists only the lines to add, each with what it replaces and what becomes spare, in the fixed shape the order page states; you place it | ADR-0023 decision 7 |
| Orders are lists | Nothing is ordered by an agent and no page asks for your approval; you order when the order point is declared | `CLAUDE.md`, ADR-0023 |

**Where the parts come from** (the largest carts of O-003; each price `[verified: row url in release/bom/bom.csv,
its date_verified]`, totals `[derived: build_bom.py, 2026-12-30]`): Zoro $298.97 (35 lines, most of the small fasteners, pins and
consumables), Printed Solid $243.92 (the rails and the filament), Adafruit $139.60, SparkFun $137.69, DigiKey $109.01 (the reeds and the plug leads), VXB $89.95 (the gantry kits), Mouser $80.76, iColorPro $75.20 (the pump), igus $69.20, SB Components $52.00 (UK, the joint contacts),
West3D $51.81, then 21 more sellers under $45 each. **32 sellers, $1,814.42.**

**The honest weak point:** 32 carts. Seven sellers print a free-shipping line; only Zoro's, SparkFun's and Printed Solid's carts pass it. The
rest is an allowance of about $290 `[assumed: $10 a paid parcel]`, roughly a sixth of the parts. Fifteen sellers carry one line
each. T-0214 moved every line for which a seller already in the order had the part at a price that could be read and that did not cost
more with its parcel; what stays, and why, is in its finding. One line ships from China (the light strip, 7–12 days).

**Why:** a first-time builder should be able to click a link and get the part described; a recalled price or a
dead listing costs a week. One order matches how you decided to buy, and the per-line marks keep the bench-first
option open without a second list.

**Evidence:** [ADR-0023](../../docs/decisions/ADR-0023-one-order-at-the-order-point.md); [finding T-0120](findings/T-0120.md);
[finding T-0022](findings/T-0022.md); `release/bom/bom.csv`. **Judgment call?** Yes: US sourcing (C-02), the spares
rule, which parts are alternates, and accepting many parcels for now (finding T-0120).

### 2. Part ID scheme

**Chosen:** every part has one ID that is the same in every document, the register and the 3D demo.

| Prefix | Means | Allocated by | Example |
| --- | --- | --- | --- |
| `S-nnn` | Sourced: anything bought | `bom` | S-007, the pump |
| `P-nnn` | Printed part (a letter marks a variant, P-004a) | `cad` | P-003, the pick head |
| `F-nnn` | Fasteners | `bom` | F-001, T-nuts and screws for the rail |
| `B-nnn` | A bench request, never a part | the task that writes the request | B-002, the pick rig |

IDs are never reused or renumbered. Things you already own that are not part of the machine (a ruler, test cards)
get no ID. S-001 to S-094 and F-001 to F-029 are allocated (F-013 is retired); the next free ones are **S-095** and **F-030** `[verified: lanes/bom/build_bom.py, 2027-01-01]`. Screws, nuts and dowel pins are `F-`; tools and consumables are `S-`. The demo draws bought parts from the
assembly manifest under these same IDs (ADR-0017).

**Why:** before this, the two bench requests used four overlapping schemes and `B-` meant both a bench request and
a bought part.

**Evidence:** [ADR-0012](../../docs/decisions/ADR-0012-f1-reconciliation.md) section 7;
[finding T-0050](../sys/findings/T-0050.md). **Judgment call?** No.

**Known slip:** ADR-0012's table has S-015 as the spring and S-016 as the switch; the bench request and the
register have them the other way round (S-015 switch, S-016 spring). The register follows the bench request because
that is what you read at the bench; T-0066 corrects the ADR.

### 3. Expected total cost of the MVP

**Chosen:** one machine total, computed by the register from read prices and bought quantities, with every decided
part that has no read price named beside it rather than estimated (T-0102).

**The machine total is $1,600.21** in parts, before shipping and sales tax `[derived: python3 lanes/bom/build_bom.py,
2026-12-30, from rows verified on 2026-12-10 to 2026-12-30]`. **That is past this report's own re-approval line of
about $600**. The filament is in it since T-0469.

| Block | Amount | Tag |
| --- | --- | --- |
| **Machine total**: 97 rows whose `use` is machine, the cord (if not owned) among them | **$1,600.21** | `[derived from verified rows]` |
| Bench only and alternates, not in the machine total: the second camera, the MPRLS sensor ADR-0019 replaced, three comparison parts, the fallback screw, the barbed tees, the bench wire, calipers, the M5 tap, the M3 tap (if not owned), the USB-C meter, the strip clips, the pump's resistor | $207.51 | same: this is `build_bom.py`'s "use 'bench only'" figure, every row whose `use` is bench only; the order page's "Bench only" line ($8.69, one line) leaves out the alternates and the optional lines, which it counts in their own lines (T-0266) |
| **The one order (O-003)**: both of the above | **$1,814.42** over 112 lines | same |
| Owned, not in any total: Pi 4, card, supply | $103.45 if bought | you own a 4 GB Pi 4 |
| **Not priced: nothing** (T-0469). The filament has rows, S-086 (6 spools of black PLA), S-081 (1 of grey), S-087 (1 of black PETG) and S-093 (1 of clear PETG, the window panes); the cord grommet is not a part any more, a printed bung closes that slot (T-0412) | — | the spools' prices `[verified]`, their number `[derived: cad/sliced.json, a slicer's grams; a tenth for waste assumed]` |

**One more 1 × 2 column (the add-on kit, O-5, ADR-0027).** `build_bom.py` prints it after the machine total:

| In the kit | At the one order's prices | Bought for the column alone | Tag |
| --- | --- | --- | --- |
| Two rail pieces, 216 + 216 mm, cut from S-023 | $6.34 (432 mm of a $22.00 bar) | $22.00 (a bar) | `[verified price; derived length]` |
| One joint contact pair, S-051 | $13.00 | $13.00 | `[verified]` |
| Ten 6 × 3 mm magnets, S-041: 8 in the lid's and back cover's four pairs, 2 sensing | $10.99: 46 + 10 = 56 is over the order's pack of 50, so a second pack (was $2.20, a tenth of a pack, until T-0266) | $10.99 (a pack) | `[derived: ADR-0018 two pairs a cover, ADR-0005 Amendment 2 one sensing magnet a cover; build_bom.py MAG_*]` |
| Two reed sensors, S-042 | $19.26 (2 at $9.629, the order's two spares: the one order already holds a fourth column's pair) | $22.06 (two at $11.03, the price for one) | `[verified: DigiKey, 2026-12-10]` |
| 2.70 m of 28 AWG cover-loop wire, S-077 | $0.98 (of a 27.4 m spool) | $9.95 (a spool) | `[verified price; derived length: ICD-02 section 6]` |
| One plug lead for the joint frame's foot, S-084 | $3.18 (the one order's spare is this one) | $3.18 | `[verified: DigiKey US, 2026-12-25, on the four-pin sister's page]` |
| Printed: 2 bins, a base, a lid, a back cover, 3 clips, 4 keepers, the joint frame (the post, P-031, and its strut, P-033), the back reed's holder, about 1.14 kg of PLA | $28.49 | $49.98 (two spools) | `[derived: cad/sliced.json, a slicer's grams]` |
| **Total** | **$82.24** | **$131.16** | `[derived: build_bom.py addon_kit()]` |
| Not in it | its 2 window panes in clear PETG, under 25 g (the order's spool S-093 has them over); four heat-shrink sleeves and the tape for four joints (the order's S-080 pack and S-085 roll have them over) (an add-on column has no tray: T-0192) | | |

**Why a total with named gaps:** the project rule is that prices are looked up, not recalled. The total covers
every part with a read price and says exactly which parts it does not cover; nothing in it is a guess.

**What it means:** the first build costs about $1,570 in parts, its filament included, plus about $290 of shipping `[assumed: $10 a paid parcel, 29 of 32 sellers; the order page]` across
32 sellers today. For scale: the
original spec guessed $110–160 from memory (`docs/evidence-audit.md`, C-41). The re-approval line is yours to move;
nothing waits on it.

**Evidence:** `python3 lanes/bom/build_bom.py` prints the total and the unpriced lines and writes the order page;
[finding T-0102](findings/T-0102.md); `.github/workflows/bom-prices.yml` reads the pages. **Judgment call?** Yes (see
the table below).

## Free to change without re-approval

- Which seller supplies a line, and swapping a part for the substitute named in its row, when the function and
  the fit are unchanged.
- Prices and stock notes as they move; re-reading a page and changing the date.
- Adding rows and allocating new `S-` and `F-` IDs; the register's columns and the script that builds it and the
  order page.
- Moving lines between sellers to cut the number of parcels.
- The shipping allowance; the spares rule and which lines carry a spare.
- What is marked optional, alternate or "only if you do not own one", as long as the needed total does not rise.

## Would need re-approval

- Shipping to another country or mains standard (re-sources most of the list).
- Putting a price in the register that was not read on a seller's page.
- Changing the ID scheme, or renumbering an ID already used in a bench request or the demo.
- Buying in more than one planned order, or asking you to order before the order point (ADR-0023). A supplement after
  a failed bench test is the exception the ADR names.
- A needed line that cannot be bought by a hobbyist with a card (trade-only, quotation-only, minimum quantities).
- The accounted-for machine cost passing about **$600** in parts `[assumed threshold]`. **It has** ($1,569.41): this
  report says so at the top, and nothing waits on it.

## Supporting ADRs and findings

- [Finding T-0022](findings/T-0022.md): the register, O-001, US re-sourcing, what could not be read
- [ADR-0012](../../docs/decisions/ADR-0012-f1-reconciliation.md) section 7: the ID scheme; [finding T-0050](../sys/findings/T-0050.md)
- [ADR-0002](../../docs/decisions/ADR-0002-pick-head.md), [ADR-0003](../../docs/decisions/ADR-0003-axes.md),
  [ADR-0005](../../docs/decisions/ADR-0005-controller-and-power.md), [ADR-0006](../../docs/decisions/ADR-0006-camera.md):
  the parts other lanes chose, which this lane prices
- [ADR-0016](../../docs/decisions/ADR-0016-bin-module-mechanics.md), "Not verified": the rail, column, screw and
  chain that T-0077 looks up
- [`human/orders/order-03-one-order.md`](../../human/orders/order-03-one-order.md) (O-003, the one order, generated);
  `human/orders/order-01-bench.md` (your words and notes of 2026-12-04); `release/bom/bom.csv`
- [ADR-0023](../../docs/decisions/ADR-0023-one-order-at-the-order-point.md): one order, at the order point; [finding T-0120](findings/T-0120.md)
- `docs/risks.md` RK-26 (supply); `docs/evidence-audit.md` (the spec's cost guess)

## What is proven, and how

**Evidence tags this lane uses** (T-0266, after T-0232's finding used two forms CLAUDE.md does not name). CLAUDE.md's
three are `[verified: <url>, <date>]`, `[measured: B-xxx]` and `[assumed]`. Two more are allowed here, because they
point at something checkable: `[derived: <script or decision>]` for a figure computed from tagged inputs (a total, a
count from an ADR), and `[verified in repo: <path>]` (or `[verified: register S-nnn]`) for a figure read from a file in
this repository that itself carries a `[verified]` tag. A derived figure is only as good as its weakest input: say
`[derived from assumed: …]` when one input is assumed. Nothing else: no `[estimated]`, no `[recalled]`.

**Two "bench" figures.** `build_bom.py` prints "use 'bench only'" ($213.29 on 2026-12-23): every row whose `use` is
bench only, alternates and optional lines included. The order page's "Bench only" line ($8.69) counts only the
`bench only` lines that are not alternates, optional or if-not-owned, because the page gives those their own lines.
The "bench subset" ($1,003.91, 54 lines) is a third thing: every line a bench page uses, machine lines included
(ADR-0023 decision 5). T-0236's finding quoted the first.

| Claim | How it was shown |
| --- | --- |
| Each register row has a price, link and stock note read on its stated date | Read on the seller's page through fetch agents or the `bom-prices` workflow; a price was kept only when it was read in the page (findings T-0022, T-0102) |
| The CSV and the order page always match the register | `build_bom.py --check` in `.github/workflows/bom.yml` on every change to the register, the order pages or the assembly guide; tests in `lanes/bom/test_build_bom.py` |
| The totals: machine $1,600.21, the one order $1,814.42 (needed $1,654.07: the script's "needed" counts the four alternates, S-092 among them), bench subset $1,367.32 (72 lines), add-on column $82.24 / $131.16 | `python3 lanes/bom/build_bom.py`, run after T-0618 on 2027-01-01 |
| Zoro has its lines in stock | **Not shown.** Its pages show no stock; the order page lists it under "Re-read before ordering" |
| The fitting S-012 holds vacuum; the jack S-033 has a 2.5 mm pin | `[assumed]` from the listings; substitutes with stated ratings are in the rows |
| Shipping of about $290 | `[assumed]`; seven sellers' free-shipping lines were read (T-0214), the rest appear only in the cart |
| The parts work together | **Not shown here.** That is bench requests B-001 and B-002, after the order (ADR-0023 decision 6) |

## Judgment calls

| Call | Chose | Alternative | Cost to switch |
| --- | --- | --- | --- |
| Where parts ship (C-02) | US, 120 V, Type A | UK or EU | Re-source most links and the two power parts |
| **How you buy** (T-0120, replaces C-41) | One order, O-003, at the order point, with the bench subset marked | Staged orders: bench parts first | None: the marked subset is that first order |
| Things you may own (C-49) | Your Pi, card and supply `owned`; the cord "only if you do not own one" | Assume owned and leave out | Strike or restore lines |
| **Alternates kept** (T-0120) | Wide camera, comparison cup, pump and valve, barbed tees and the 2 mm-lead screw stay in the order, $52.20 of them needed and the rest optional | Leave them out and buy after the bench decides | A supplement parcel if the bench picks one |
| **Spares rule** (T-0120) | One spare where a bench-touched unit costs $5 or less and its seller is already in the cart: S-014, S-025, S-030 (+$9.49) | No spares beyond packs, or spares on dearer parts too | One number and three quantities |
| Head spring (C-55) | Lee Spring, US, $9.21 each, slightly different size | The UK spring first chosen, by export quotation | Two springs and a reprint of the spring seat |
| Light strip (C-56) | 5 m roll that cuts every 25 mm, from China, 7–12 days | A US strip with no stated colour quality | $13 and a repeat of part of B-001 |
| Many small parcels | 27 sellers after T-0214's pass, which left alone any line whose new part would change a number other lanes checked | Go further with other grades and makes (N52 magnets, for one) | Edit a row; re-run the checks that use it |
| **One machine total with named gaps** (T-0102) | Read prices only, the unpriced lines named (4 since T-0205) | Estimate the unpriced lines | One list in `build_bom.py` |
| **Reach beam stays ground O-1 steel** (T-0205) | Starrett 53981, 3/32 in, $38.11 | A 1/8 in 1018 flat, $18.98 for two 12 in bars: 0.8 mm thicker than the band allows (T-0164) | A row and the band's 0.8 mm |
| **Rails cut by hand** (T-0205) | Two 1.5 m bars, $44.00, a saw and a mitre box in the guide | OpenBuilds cut to order (price not readable), or redrawing to 50 mm stock steps | A row; the guide's tools table |
| **Small parts at Zoro** (T-0205) | 15 of the 17 new rows at one seller already past its free-shipping line | The cheapest page for each part | Re-reading a few pages |
| **Ten reeds at DigiKey** (T-0232) | Ten at $9.629, the price break, one seller with 345 in stock; a new cart and a parcel | Six at LCSC (in the cart already, $13.1543, 6 in stock) and four at DigiKey; or SparkFun COM-10601 at $3.50 | A row; the cheaper reed also needs longer seats and a re-run of `cover_sensor.py` |
| **One magnet pack** (T-0232) | 46 of 50 used at three columns, 4 spare; the add-on kit carries the second pack | Two packs now ($10.99 more) | A quantity |
| **The add-on kit counted two ways** (T-0205) | Share of the one order and bought alone, printed mass `[assumed]` at the assumed fill (0.35, then 0.53 since T-0469) | One figure | Two numbers in `build_bom.py` |
| **Whole packs count** (T-0102) | A pack bought for the machine counts in full (50 magnets for 46 used) | Count only the parts used | A column; the total would drop by tens of dollars |
| **Re-approval threshold of about $600** (this report) | One and a half times the first floor | A lower or higher figure, or none | One number |

## Waiting on the physical world

| What | Needs | What it settles | Meanwhile |
| --- | --- | --- | --- |
| **The one order, O-003** | The order point (G3, ADR-0023), then you place it; delivery (pump set about 2 weeks) | Lets B-001 and B-002 run, then the build | Every lane designs on `[assumed]` values |
| Zoro stock, SparkFun backorder flags, S-024 "Unavailable", S-020 "On Demand", S-023 end-of-life | A re-read at the order point, then you, in the cart | Whether those lines need their substitute | Substitutes are named in the rows; listed under "Re-read before ordering" |
| Which camera and which splitter stay in the machine | B-001; B-002 step 1 (measure the pump's ports) | Which alternates become spares | Both are in the order |
| Contents of the Freenove kit you own | A look in the box, or its parts list | Whether the optional wire set and a 5 V bench source are already covered | `[assumed]` yes |
| How many spools of PLA (S-086) | Weighing the first storage bin printed: over 347 g means a seventh spool | $24.99 a spool | Six, for 4.8 kg by a slicer, 5.3 with a tenth for waste `[derived: cad/sliced.json; the tenth assumed]` |

This lane needs no bench test of its own.
