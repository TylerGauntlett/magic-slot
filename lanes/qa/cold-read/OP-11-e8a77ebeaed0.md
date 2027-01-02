# The narrower cold read for OP-11, at e8a77ebeaed0

Read by R-20270102-1201-worker-T-0616 on 2027-01-02, by the procedure in `lanes/qa/RECORD.md` (T-0138, as T-0550 left it), on
`git archive e8a77ebeaed0fa19b2f3aa1207e5de830a067584 release`. All three guides were read whole, every step in order.

**Verdict: not met. 2 gaps**, both corrected in T-0616's own pull request (#915). The corrected text is a new commit, which this read does not pass.

| Guide | Step | What is needed | Why it is a gap |
| --- | --- | --- | --- |
| ASSEMBLY | 1.3 (and the text after 2.10) | Ten small bags, one for each kind of sensor wire, each with a name on it; one more for the five coated screws | Step 1.3's "Do" and "Check" both use the bags. No row of `bom.csv`, and "Tools you must own" has only the strong bag for 3 litres of water (chapter 13) |
| ASSEMBLY | 13.8 (and its re-check in 13.9) | Something that holds the multimeter's two tips on the switch's wires while both hands work: the step says "clipped" and its picture "the meter's clips" | "Tools you must own" has "a multimeter". Most come with two pointed tips and no clips, and the list does not ask for them |

`OPEN` marks that stand by decision (the pump's seat, T-0413; the tubes and `W06` to `W08`, T-0414) are not counted, nor are the bench pages (T-0550).

## What was counted

| Guide | Steps | `S-` and `F-` IDs named | of them with no row in `bom.csv` | `P-` numbers and piece names with no row in the print plan |
| --- | --- | --- | --- | --- |
| ASSEMBLY | 316 | 99 | 0 | 0 |
| SETUP | 37 | 8 | 0 | 0 |
| USER_MANUAL | 147 | 11 | 0 | 0 |

The ID columns were counted by a script over the export; the parts and tools named in words only were matched by reading
`[measured: R-20270102-1201-worker-T-0616, 2027-01-02]`.

## Looked at, and not a gap

| Where | What | Why not |
| --- | --- | --- |
| ASSEMBLY, after 2.10 | A toothpick and a damp cloth | Only for a reader who uses another thread locker than the one on the list (S-088) |
| ASSEMBLY 7.4, 12.2, 26 | "Tape", without an ID | The one tape on the list, S-085 |
| ASSEMBLY 10.9; SETUP, after 4.6 | A second microSD card | In ASSEMBLY one of two ways; in SETUP it is in "What you need" |
| ASSEMBLY 18.3 to 18.6 | The screen's power lead and its screws | In the screen's box: S-043's row names both |
| ASSEMBLY 20.3 | The camera's own flat cable | Comes with S-002, as the step says |
| ASSEMBLY 21.4, 22.8 | A light to shine into a hole; a lamp | The phone of the tools list; a window does as well |
| ASSEMBLY 22.1 | Baking paper, "S- not allocated" | In "Tools you must own" |
| SETUP 6.3, 6.4 | A USB stick; a keyboard and screen on the Pi | Each is one of two ways, and the other way's computer is in "What you need" |
| USER_MANUAL 14.11, 20.2 | Pliers for a stuck clip | Inside an `OPEN` (B-005); small pliers are in the assembly guide's list |
| USER_MANUAL 18.1, 18.12 | A knife to scrape glue or break out a magnet | In the assembly guide's list, under "Small things most homes have" |

## How cold it was

This session has written and reviewed no guide. It was not without context: before the read it had seen `sync/DIGEST.md`, which names what the
first read found (the screen, the magnets, the panes), the task's text, and the first words of three lines of the lane's inbox. It did not open the first read's file or
finding before this page was written. None of what it had seen names either gap above.

## Against the first read (opened after the above was written)

`OP-11-bb13b776991a.md` found 10 gaps. All ten are closed at this commit: the screen has steps 18.3 to 18.12, the 40 magnets steps 19.2 to 19.6, the five
panes step 19.1, and the seven tools are in "Tools you must own". It names neither the bags nor the clips.
