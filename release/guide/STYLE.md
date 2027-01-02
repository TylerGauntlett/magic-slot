# Guide style: how every step is written

Status: **Proposed** (T-0021, 2026-12-04; changed by T-0115, 2026-12-09, T-0257, 2026-12-13, T-0292, 2026-12-23, T-0375, 2026-12-24, T-0461, 2026-12-26, and T-0590, 2027-01-01). Applies to `ASSEMBLY.md`, `SETUP.md` and
`USER_MANUAL.md` in this folder. `python3 lanes/docs/check_guides.py` checks the rules marked ✔; its own tests are
`python3 -m pytest lanes/docs -q`.

## Who we write for

One reader: a reasonably technical person who has never seen this project and has never worked with belts, gears,
motors or displays (requirement R11). They own a Bambu Lab A1 and can print a file on it. They can use a
screwdriver and a hex key. They are building alone, with the guide on a phone or laptop beside the parts, and the
guide is the only help they have.

What the reader is and is not asked to do:

| Asked to | Not asked to | Source |
| --- | --- | --- |
| Solder parts' own lugs and leads at the bench, before the part goes into the machine: about 80 joints (eight switches, eight reeds, three plugs, the joint contacts, the two light strips) | Solder inside the machine, solder any power connection or any join at the board or the Pi (those are plugs and lever connectors), or crimp | ADR-0019 section 6, which narrowed the elec report's no-solder promise (`lanes/elec/RECORD.md`, decision 3) |
| Plug in two sealed power adapters | Wire mains | ADR-0005, `lanes/elec/RECORD.md` |
| Copy one ready-made firmware file to a microSD card and run one script | Compile firmware or choose versions | `lanes/fw/RECORD.md`, decision 4 ("nobody compiles"; a setup step that asks the builder to compile is on its re-approval list) |
| Drill thirteen holes in the steel beam and tap ten of them M2; drill and tap two M3 holes in the lift plate; tap the plunger's M5 ports | Drill the cart plate | ADR-0016 Amendment 3, finding T-0164, and C7 items 8 and 9; finding T-0205 (S-075) |
| Cut the light strip on its marks with scissors; cut four rail pieces and the mast from two 1.5 m bars and trim the lift screw from 200 to 175 mm and the steel beam to 191.5 mm, by hand with a hacksaw in a mitre box; cut the lift motor's shaft to 15.5 mm in a vice and file its flat longer; cut the shim strip with tin snips | Cut on a machine (every cut is by hand), or cut anything the guide's cut list does not name | ADR-0019; finding T-0205 (C-1078: hand cuts, which replaced T-0115's "no hacksaw", C-559); ADR-0016 C8 (T-0374: the shaft, 175 mm) |

Every tool the guides need is listed once, at the start of `ASSEMBLY.md` ("Tools you must own"), and each step names
the ones it uses.

**The cold read.** A guide is judged by a reader who is given only the `release/` folder and nothing else from this
repository (`lanes/qa/RECORD.md`, decision 3: release check 3, and OP-11 before the order). So a step may rely only
on what is in `release/`: a part ID in the parts list or the print plan, a tool in the tool list, a file in
`release/`. A guide that sends the reader to a file outside `release/` has a gap, and says so with `OPEN`.
One exception: the first build's bench pages in `human/bench/`. The assembly and setup guides say at their start that the
first build needs the whole repository, so a step may name one without an `OPEN` (T-0550).

## The three guides

| Guide | Covers | The reader is |
| --- | --- | --- |
| `ASSEMBLY.md` | From a pile of printed and bought parts to a closed machine whose board has its firmware and whose Pi has started once | Building |
| `SETUP.md` | From the closed machine to a calibrated machine that has filed its first cards | Installing |
| `USER_MANUAL.md` | Everything after that: adding cards, finding them, getting them back, answering the machine | Using |

A guide never sends the reader to another guide in the middle of a chapter. Ordering and printing are covered by
`release/bom/bom.csv` and `release/print/print-plan.md`; the assembly guide starts with the parts on the table.

## A step

A step is the smallest thing the reader does and can then check. Every step has the same fields, in the same order.

| Field | Rule | Needed in |
| --- | --- | --- |
| Heading | `### Step <chapter>.<n> · <title>`; the title starts with an imperative verb from the checker's list ✔; step n.m sits in chapter n, in order ✔ | all |
| **Parts** | Each new part this step uses: quantity, plain name, ID or marker (rule 3) ✔. Parts already on the machine are not listed. `none` if none | assembly |
| **Tools** | Each tool this step uses, or `none` ✔ | assembly, setup |
| **Screen** | The app screen the step happens on, by its name in the app | user manual |
| **Picture** | `none needed`, or `required (<reason>) — `img/A-6.1.png``, followed by `, not rendered yet` until the file exists ✔ | all |
| **Way round** | How to hold or turn the piece: which side up, which end first, what faces the front. Only when it matters | when it applies |
| **Warning** | Only if the step can hurt the reader, the cards or the machine. It comes before **Do** | when it applies |
| **Do** | **One action**, one sentence, at most 25 words ✔. Say where first, then what: "At the left end of the rail, slide…" No "then" ✔ | all |
| **Check** | What the reader can see, feel or hear when the step went right, without a measuring tool unless one is in **Tools** ✔ | all |
| **If not** | What to do when the check fails. If nobody knows yet, write `OPEN` and the task that will find out | all |

Rules that make this work:

1. **One action per step.** If the sentence under **Do** needs "then", it is two steps. The same action repeated on
   identical parts is one step, with the count in the title or the sentence ("push in all three clips").
2. **Every step has a check.** A step whose result cannot be checked is joined to the next one that can.
3. **Parts are cited by ID** (`S-` bought, `P-` printed, `F-` fasteners; ADR-0012), with the plain name beside it.
   Every item under **Parts** carries an ID or a marker ✔. An assembly step may use only IDs that are in the BOM or
   the print plan (`release/MANIFEST.md`); ✔ for `S-` and `F-` IDs today. A part with no ID yet is marked
   `P- not allocated` (printed: cite its CAD file name in code type), `S- not allocated` (bought) or `F- not allocated`
   (fastener). The checker counts all three ✔, and a guide cannot be released with any ✔.
4. **Chapters are short**: at most 12 steps ✔ (a limit chosen here, not a tested one). In the assembly
   guide each chapter opens with one line, `Parts for this chapter: … Tools: …`, gathered from its steps ✔. Each entry has
   a number, the sum of what the steps pick up, and the steps' own name for the part, or a shorter one ✔ (`lanes/docs/parts_sums.py`).
   Only what is cut or used up (wire, tape, glue) has none. What comes ready from an earlier chapter says so: "the cart from chapter 7". Each
   chapter with steps ends with a paragraph that starts `**Chapter check.**` after its last step ✔: one check of the
   whole chapter. Where that check cannot be written yet, a `> OPEN:` line stands in its place ✔. A chapter may have
   a single step; its chapter check then looks at the machine as a whole, not at the step again.
5. **Step numbers are addresses.** A stumble in the first build is logged against a step number (`meta/PHASES.md`,
   F4). Once that build starts, a step keeps its number; a new step between 2.3 and 2.4 is 2.3a.
6. **Nothing is filled in to look finished.** Where the design is not settled, the guide says so in one of two
   forms, both with an arrow to the task or lane that will settle it ✔:
   - a whole chapter or part of one: a line `> OPEN: <what is missing> → <task>`, and the chapter stops there;
   - inside a field, usually **If not**: `` `OPEN`: <what is not known> → <task> ``.
   A plausible sentence is worse than a gap. The release check finds `OPEN` in either form ✔.
7. **A step that leaves a part unsupported** says so in **Warning** and names the later step that secures it:
   "Keep a hand near it until step 7.3 is done" ✔ (the named step must exist and come later). Prefer a printed prop or
   jig to a hand, so the **Check** can be made with both hands free.
8. **Two or more steps repeated on further parts** are written once, followed by one line of exactly this form ✔:
   `Do steps 7.1 to 7.4 twice more for the two other bins.` (`and` for two steps; `once more`, `twice more` or
   `<n> more times`). It may name only steps above it. Anything more varied is written out. No other form of repeat
   is allowed: "Repeat 7.1-7.4" fails the checker ✔.
9. **Every step a guide mentions exists** ("as in step 6.2", "steps 1.2, 1.3 and 1.4") ✔, every number of a list
   included ✔. A range of steps is written with "to" ("steps 7.1 to 7.4"), never with a dash; a dash between two
   step numbers, or "repeat" followed by a step number, is an error ✔: a repeat is the line of rule 8.
   A place in another guide is named by its chapter or step number, next to that guide's name: `chapter 3 of the setup guide`,
   `steps 3.1 to 3.5 of the setup guide`, `the assembly guide's chapter 10`. It is looked up in that guide ✔, and the pages link
   it to that guide's page. A step number with no guide's name beside it is this guide's own, and links to its own step. The
   step's title may stand with it, so that a reader on paper finds the place: `"Run the install" in chapter 3 of the setup guide`.
10. **A reading for the first build** stands after the step's last field, in a line that starts `**First build:**`. It names the reading as
   "reading 1.7 of B-007", never "step 1.7": the pages turn "step" with a number into a link to this guide's own step. `lanes/docs/test_check_guides.py`
   holds the lines to B-007: every reading has one, at each step its "When" names. The lines go out once the page's results are in.

The first two rules follow common practice for written instructions: "Use a separate step for each instruction",
start each with an imperative verb, and make sure readers "know where the action should take place before you
describe the action" [verified: https://learn.microsoft.com/en-us/style-guide/procedures-instructions/writing-step-by-step-instructions, 2026-12-04];
and list tools, parts and materials up front [verified: https://about.ifixit.com/Tech_Writing/chapter/8, 2026-12-04].

## Worked example

This is a real step for the drawn base joint (`cad/parts/bin_shell.py`, finding `lanes/cad/findings/T-0187.md`),
written as a draft step looks today. The step number is illustrative. Nothing has been printed, so the fit is a guess.

### Step 2.2 · Push the next base onto the pins of the one before it

- **Parts:** 1 × base (`bin_base`, P- not allocated)
- **Tools:** none
- **Picture:** required (the two holes face the pins; where the latch is) — `img/A-2.2.png`, not rendered yet
- **Way round:** Open side up, the pedestals toward the back, the wall with two holes toward the row.
- **Do:** From the right, slide the base along the table onto the two pins until the latch clicks.
- **Check:** The two front walls make one straight line with no gap at the joint, and a pull by hand does not part them.
- **If not:** If the latch does not click, look for strings of plastic on the pins and in their holes. To part the two bases, press a 2 mm hex key into the small round hole in the front of the right-hand base, halfway up beside the joint, and pull. `[assumed remedy; no joint has been printed]`

Where the example's facts come from:

| Fact | Tag | Source |
| --- | --- | --- |
| Two pins on the left-hand base's right face, tapered 6.0 to 4.0 mm and standing 6 mm out, one near the front and one about half-way back (22 and 112 mm behind the pocket block's front) | [derived from CAD] | `_base_joint()` in `cad/parts/bin_shell.py`; finding T-0187 |
| A printed latch arm next to the front wall hooks the inside of the right-hand base's wall; a 2 mm hex key through a 2.5 mm hole in that base's front wall pushes it free; the hole's centre is about 36 mm up the 71.6 mm wall, 3 to 5.5 mm from the joint face | [derived from CAD] | finding T-0187, "Latch" row; finding T-0276 |
| The pins slide in by hand: 0.2 mm clearance per side in their holes | [assumed] | finding T-0187; bench request B-003 measures what this printer holds |

## Pictures

- Pictures are **made by a script from the CAD parts and the 3D demo**, the project's blueprint (ADR-0017), so a
  changed part changes its picture. Nobody draws or retouches one by hand. Photos come only from the first real build.
- A step **needs** a picture when the reader could get it wrong without one: a part that fits more than one way
  round, a feature that is hidden once the part is in, a cable or tube route, or a connector. Otherwise it needs none.
- One picture shows one step: the new part highlighted, everything already built in grey, viewed from where the
  builder stands.
- File name: the guide's letter and the step, `img/A-2.2.png` (`A` assembly, `S` setup, `U` user manual), in
  `release/guide/img/`. A step that needs a picture names its file from the day the step is written, with
  `, not rendered yet` after it, so the demo lane knows what to render ✔. The marker comes off when the file exists ✔.
- No picture exists yet. CI can render pictures from the real pieces and publish them, as it does the README's
  (`demo/preview.py`, `demo/publish_pictures.sh`, T-0083).

## Words

- Speak to the reader: "press", "you will hear". Present tense. Sentences under about 25 words.
- **One name per thing**, the name used in `docs/ARCHITECTURE.md`: bin, pocket, tray (feed, retrieved, reject), base,
  lift tower, end cap, lid, back cover, corridor, retriever, track, lift, reach, mast, beam, pick head, cup, photo
  station; and for pieces: clip, window pane, rail keeper, assembly prop, top guide rail, track rail, lift
  tower segment (and top lift tower segment), end cap segment (and top end cap segment), joint frame, first lid, first
  back cover, board tray, window plug, screen frame (T-0257: the names in the assembly guide's parts table); and for the joint between
  two bases: pin, latch, release hole. Never a second word for the
  same thing.
- **Directions**: *front* is the side the trays slide out of; *left* is the lift tower's end; *top* is the lid.
  State them once at the start of each guide and use no others.
- Millimetres only. A screw is named as its bag is labelled.
- No "simply", "just" or "carefully". If care is needed, say what goes wrong and how to tell.
- A command to type is in a code block, exactly as typed, alone on its line. Its **Check** is what it prints.
- In the user manual the machine "asks" and the reader "answers"; error codes appear only in troubleshooting.

## Numbers and evidence in a guide

- A draft guide carries the project's evidence tags like any other file: `[verified: <url>, <date>]`,
  `[measured: B-xxx]`, `[assumed]`.
- A figure the design fixes, or that follows from another, says so: `[derived: <source>]`, or `[derived from CAD: <file>]`. If the
  source itself rests on an assumption, the tag begins "derived from assumed" and counts as one. One line may carry the tag for the
  figures of several steps, if it names the steps. There is no tag "decided": a decision is not evidence, its ADR is the source.
- A step whose figures rest on an assumption is a draft step. The released guides contain none (`meta/PHASES.md`, F5); the
  checker's `--release` mode fails on any, anywhere in the guide ✔. (This file's worked example stays a draft step and
  is not held to the release rules.)
- A guide does not state a time, a force or a count that no bench result or test supports.

## Status line

Each guide starts with one status line, and it is one of:

| Status | Means |
| --- | --- |
| `Skeleton` | Headings only. Each heading has a comment naming where it came from ✔ no other text |
| `Draft` | Steps written from the design; not yet followed on hardware |
| `Built once` | Followed by Tyler on the first build; stumbles fixed |
| `Released` | Cold-read passed; no assumption tag, no `OPEN`, no unallocated part |

## How the guides reach the reader

Decided in T-0116 (`lanes/docs/RECORD.md`, decision 4). **The Markdown files in this folder are the source; what the
reader opens is a web page per guide, built from them by CI**, with the pictures in place, published beside the 3D
demo on the project's site and shipped in the release bundle for reading offline. The same page prints from the
browser, so there is no separate PDF. The user manual is the same page; the Pi keeps a copy from the release it
was installed from, and the app's help link opens that copy, so it works with no internet.

What that means when writing a guide and rendering its pictures:

| Subject | Rule | Tag |
| --- | --- | --- |
| Markdown | Plain Markdown plus pipe tables (Python-Markdown with its `tables` extension, which ships with the library). No raw HTML, no footnotes, no other extension | tables: [verified: https://python-markdown.github.io/extensions/tables, 2026-12-09, "This extension is included in the standard Markdown library"] |
| Where a picture goes | Nowhere in the Markdown: the **Picture** field names the file in code type, and the build puts the image under the step's heading, with the field's reason as its alt text. So the Markdown read on GitHub shows no broken image, and pictures are never committed (they are rendered, like the README's) | build rule, chosen here |
| Picture size | PNG, 1200 × 900 px: a 600 × 450 view rendered at scale 2. Shown at the page's full width on a phone, at most 600 px wide on a laptop, 120 mm wide on paper | [assumed]: chosen here; phones 360 to 430 px wide are taken as the narrow case |
| Picture weight | At most 250 KB each, so a whole guide loads on a phone signal | [assumed] |
| Picture content | No words, numbers or arrows drawn in: the step says it. White background; the new part in one colour, everything else grey, from where the builder stands | so a picture never disagrees with its step's text |
| Links | Only relative links to files inside `release/` (the parts list, the print plan, another guide's chapter). No link into the rest of the repository (the cold read sees only `release/`). Shop links live in `release/bom/bom.csv`, not in a guide | cold read: `lanes/qa/RECORD.md`, decision 3 |
| Step references | Written as plain text, "step 6.2"; the build turns each into a link to that step (anchor `#step-6-2`). Never a hand-written anchor | build rule, chosen here |
| Page breaks (print) | A step never splits across pages (CSS `break-inside: avoid` on each step, which "avoids any break (page, column, or region)" inside the box); each chapter starts a new page | [verified: https://developer.mozilla.org/en/docs/Web/CSS/break-inside, stored copy of 2026-12-04, read 2026-12-09] |
| Commands to type | In a code block alone on its line (rule above); the page gives the block a copy button | build rule, chosen here |

**The first build's stumble log** is kept in `human/bench/` by step number (form in finding T-0116); a stumble is
fixed in the Markdown, never in the built page.
