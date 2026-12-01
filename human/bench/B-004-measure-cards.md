# B-004: Measure real cards — size, thickness, stack height, curl

Requested by: T-0051 · Status: requested

**Runnable today. Nothing to buy, nothing to print. About ten minutes.**

## Why

Every pocket in the machine is drawn around the size of a card, and we do not know that size. One source says
63 × 88 mm `[verified: https://mtg.wiki/page/Card, 2026-12-01]`, another says 2.5 × 3.5 in = 63.5 × 88.9 mm
`[verified: https://draftsim.com/mtg-card-size/, 2026-12-01]`. The gap, 0.5 × 0.9 mm, is most of the clearance the
original pocket had (audit items C-02, C-07, O-01 in `docs/evidence-audit.md`). Nobody has measured how tall a
loose stack of 100 real cards stands, or how thick a foil is; both are `[assumed]` today.

Four decisions wait on this: the pocket's inside size, whether the pocket pitch of 72 × 97 mm survives, the pocket
depth, and whether one card thickness can be used to count cards by stack height. The rules are in "What follows
from the result" below, so the numbers you write down decide them directly.

## You need

| Item | ID | Printed or bought | Notes |
| --- | --- | --- | --- |
| Calipers, digital or dial, 150 mm | — | owned | Reads to 0.01 mm; trust it to about ±0.03 mm `[assumed]`. **No calipers? Use the ruler method at the end; do not buy any for this.** |
| Steel or plastic ruler, 300 mm, millimetre marks | — | owned | Needed only for the ruler method and as a check on stack height |
| A flat, hard table | — | owned | Not a play mat or a cloth |
| 3 old cards (printed before about 2010, played) | — | owned | Unsleeved, non-foil |
| 3 new cards (from a pack opened in the last year) | — | owned | Unsleeved, non-foil |
| 3 foil cards | — | owned | Unsleeved; any age |
| 3 visibly curled cards | — | owned | The worst you have; foil or not, note which |
| 100 unsleeved non-foil bulk cards, as you would load them | — | owned | Mixed ages. Do not pick flat ones on purpose |
| 20 foil cards | — | owned | Fewer is fine: write down how many |

The 12 single cards may come out of the 100 and the 20.

## Steps

Hold the calipers gently: close the jaws until they touch, do not squeeze. A card edge dents under a firm grip
and reads small.

1. Close the caliper jaws on nothing and set zero. Write down what they read after opening and closing once more (Z1).
2. **Width and height, 12 cards.** For each of the 3 old, 3 new, 3 foil and 3 curled cards: measure the short
   side across the middle of the card, then the long side across the middle. Flatten a curled card with a finger
   while you measure it. Write both numbers down (W and H rows).
3. **Thickness, plain.** Count off 20 of the non-foil cards, square them up, pinch the stack between the caliper
   jaws near one corner with firm pressure, and read it (T1). Do it once more at the opposite corner.
4. **Thickness, foil.** The same with the 20 foils (T2). If you have fewer, write the count.
5. **Pressed stack of 100.** Square up the 100 non-foil cards and pinch the whole stack in the jaws at the middle
   of one long side, firmly (S1).
6. **Loose stack of 100.** This is the one that needs care, so it is done three times:
   1. Hold the 100 cards loosely, tap the long edge and then the short edge on the table until the stack is square.
   2. Set it flat on the table and let go. Do not press it down or pat the top.
   3. Stand the calipers upright beside the stack with the thin depth rod (it comes out of the far end) on the
      table. Lower the body until its end just touches the **highest point** of the top card, with no weight on it.
      Read it. If your calipers have no depth rod, stand the ruler on end beside the stack and read the highest point
      with your eye level with the top card, to the nearest 0.5 mm.
   4. Pick the stack up, cut it once like a deck, and repeat from step 6.1. Three readings in all (S2).
7. **Loose stack of foils.** Step 6 once, with the 20 foils (S3).
8. **Curl.** Take the most curled of the 12 cards. Lay it on the table as an arch (edges down, middle up) and
   measure from the table to the top of the arch the same way as step 6.3 (K1). Note whether it arches along the
   long side or the short side, and whether it is a foil.
9. Fill in the Record table and set Status to `results in`. Tell a session, or just commit the file.

### If you have no calipers

Use the ruler for everything; the result still settles which of the two published sizes is right.

- **Width**: lay 4 cards side by side, long edges touching, against the ruler on the table. Read the total. Expect
  252 mm if cards are 63.0 mm and 254 mm if they are 63.5 mm (4 × 63.0, 4 × 63.5). Write the total and that it was 4 cards.
- **Height**: lay 3 cards end to end, short edges touching. Expect 264 mm or 266.7 mm (3 × 88.0, 3 × 88.9).
- Do each once with old cards, once with new, once with foils.
- **Thickness**: skip T1 and T2; press the 100-card stack flat under a book and read its height with the ruler on end (S1).
- **Loose stack and curl**: steps 6 to 8 with the ruler on end.
- Write "ruler" in the Method line of the results. A ruler places the size to about 0.15 mm per card
  (0.5 mm reading ÷ 4 or ÷ 3), so the design allowance below is doubled.

## Record

"Replaces" is the number in the design today that this measurement takes over from. There are no pass thresholds:
this is a measurement, not a test. "Expected" is what the sources predict, so a wildly different reading is worth a second look.

| Measurement | Expected | Replaces | Result |
| --- | --- | --- | --- |
| Z1. Caliper reading with jaws closed after zeroing, mm | 0.00 ± 0.02 `[assumed]` | nothing; shows how far to trust the rest | |
| W1. Width of 3 old cards, mm | 63.0 to 63.5 `[verified: sources above]` | Design card width 63.5 mm (`docs/ARCHITECTURE.md` Concept; ADR-0003 input table) | |
| W2. Width of 3 new cards, mm | same | same | |
| W3. Width of 3 foil cards, mm | same `[assumed]`: no source gives a foil size | same | |
| W4. Width of 3 curled cards, held flat, mm | same | same | |
| H1. Height of 3 old cards, mm | 88.0 to 88.9 `[verified: sources above]` | Design card height 88.9 mm (same places) | |
| H2. Height of 3 new cards, mm | same | same | |
| H3. Height of 3 foil cards, mm | same `[assumed]` | same | |
| H4. Height of 3 curled cards, held flat, mm | same | same | |
| T1. 20 non-foil cards pinched, two readings, mm | 6.10 (20 × 0.3048 `[verified: https://mtg.wiki/page/Card, 2026-12-01]`) | Card thickness 0.3048 mm (audit C-03; ADR-0003 stack-height row) | |
| T2. Foil cards pinched, two readings, mm, and how many cards | 6.10 for 20 `[assumed]`: foil thickness was not found | No number exists; today foils are assumed as thick as plain cards | |
| S1. 100 non-foil cards pinched, mm | 30.5 (100 × 0.3048) | "100 cards make a 30 mm stack" (audit C-04) | |
| S2. 100 non-foil cards loose, highest point, three readings, mm | above 30.5; how far above is unknown `[assumed]` | Pocket depth 35 mm (audit C-07), which has never been checked against a loose stack | |
| S3. Foil cards loose, highest point, mm, and how many cards | unknown `[assumed]` | No number exists | |
| K1. Height of the arch of the most curled card, mm; long or short side; foil or not | unknown `[assumed]` | Camera flatness allowance ±2.5 mm (ADR-0006) | |

## What follows from the result

Worked out by the next `mech` or `cad` session from your numbers; shown here so you can see what each reading does.
The clearance `c` = 1.0 mm per side, lead-in `f` = 2.5 mm per side and pitch 72 × 97 mm are from ADR-0003 and are
`[assumed]`. Every threshold below marked `[assumed]` is this request's choice and open to review.

**Design card size** = largest reading in W1–W4 (and H1–H4), plus 0.2 mm for cards you did not sample `[assumed]`,
rounded up to 0.1 mm. With the ruler method the allowance is 0.4 mm `[assumed]`.

**Rule A — pocket size and pitch.** Pocket inside at the floor = design card + 2 × `c` = design card + 2.0 mm.
The wall left between two pocket mouths is pitch − design card − 2`c` − 2`f` = 65.0 mm − design width, and
90.0 mm − design height. That wall must stay at least 0.8 mm, two passes of a 0.4 mm nozzle `[assumed]`.

| Design card width | Design card height | What happens |
| --- | --- | --- |
| up to 63.5 mm | up to 88.9 mm | Pitch 72 × 97 mm and the 216 × 194 mm block stand. Pocket = design card + 2.0 mm. Example: cards measure 63.1 × 88.1 at most → design card 63.3 × 88.3 → pocket 65.3 × 90.3 mm, 1.7 mm of wall each way |
| 63.6 to 64.2 mm | 89.0 to 89.2 mm | Pitch still stands; the mouth wall thins to between 1.4 and 0.8 mm (width) or 1.0 and 0.8 mm (height). Example: cards measure 63.5 × 88.9 at most → design card 63.7 × 89.1 → pocket 65.7 × 91.1 mm, walls 1.3 and 0.9 mm |
| over 64.2 mm | over 89.2 mm | Pitch must grow to design card + 7.8 mm on that axis, and the block by three times the increase in width or twice the increase in depth. Goes to `sys` because block size is a headline number |

In every row the spec's 64.5 × 89.5 mm pocket (audit C-07) is retired: it was drawn for 0.75 mm per side around a
63 × 88 mm card, before the lead-in existed.

**Rule B — pocket depth.** Needed depth = largest of the three S2 readings + 2 mm so the top card sits below the
lead-in `[assumed]`.

| Largest loose height of 100 (S2) | What happens |
| --- | --- |
| up to 33 mm | Pocket stays 35 mm deep, 100 cards |
| over 33, up to 38 mm | Pocket deepens to S2 + 2 mm, rounded up to a whole millimetre (at most 40 mm). Block height and lift travel grow by the same amount |
| over 38 mm | Goes to `sys`: either fewer cards per pocket or a taller block, and both change capacity or size |

**Rule C — one thickness or two.** Card thickness = T1 ÷ 20; foil thickness = T2 ÷ its card count. If they differ
by more than 0.05 mm `[assumed]`, or S3 scaled to 100 cards is more than 5 mm above S2 `[assumed]`, the machine
cannot count cards from stack height with a single thickness: `fw` and `app` get a requirement to treat foils
separately, and foils may need their own pocket. S3 scaled up is only a rough guide; curl does not add up evenly.

**Rule D — curl.** K1 of 2.5 mm or less: the camera's flatness allowance covers your worst card as it lies. More:
`vision` and the pick-rig test (B-002) are told the actual figure. A card held by the cup at its centre will not
have the same shape as one lying on a table, so this is a warning light, not a verdict.

## Results (Tyler fills in)

Date:

Method (calipers or ruler):

Anything that surprised you (cards of clearly different sizes, a set that is thicker, foils that will not lie flat):
