# Guide style: how every step is written

Status: **Proposed** (T-0021, 2026-12-04). Applies to `ASSEMBLY.md`, `SETUP.md` and `USER_MANUAL.md` in this folder.
`python3 lanes/docs/check_guides.py` checks the rules marked ✔.

## Who we write for

One reader: a reasonably technical person who has never seen this project and has never worked with belts, gears,
motors or displays (requirement R11). They own a Bambu Lab A1 and can print a file on it. They can use a
screwdriver and a hex key. They do not solder and do not wire mains; the electrical design aims for neither, with
three parts still in doubt (`lanes/elec/RECORD.md`, decision 3). They are building alone, with the guide on a
phone or laptop beside the parts.

## The three guides

| Guide | Covers | The reader is |
| --- | --- | --- |
| `ASSEMBLY.md` | From a pile of printed and bought parts to a closed machine that has never been switched on | Building |
| `SETUP.md` | From first power to a calibrated machine that has filed its first cards | Installing |
| `USER_MANUAL.md` | Everything after that: adding cards, finding them, getting them back, answering the machine | Using |

A guide never sends the reader to another guide in the middle of a chapter. Ordering and printing are covered by
`release/bom/bom.csv` and `release/print/print-plan.md`; the assembly guide starts with the parts on the table.

## A step

A step is the smallest thing the reader does and can then check. Every step has the same fields, in the same order.

| Field | Rule | Needed in |
| --- | --- | --- |
| Heading | `### Step <chapter>.<n> · <title>`; the title starts with a verb ✔ | all |
| **Parts** | Each new part this step uses: quantity, plain name, ID. Parts already on the machine are not listed. `none` if none ✔ | assembly |
| **Tools** | Each tool this step uses, or `none` ✔ | assembly, setup |
| **Screen** | The app screen the step happens on, by its name in the app | user manual |
| **Picture** | `required (<reason>)` or `none needed`, then the file once it exists | all |
| **Warning** | Only if the step can hurt the reader, the cards or the machine. It comes before **Do** | when it applies |
| **Do** | **One action.** Say where first, then what, starting with a verb: "At the left end of the rail, slide…" ✔ one **Do** per step | all |
| **Check** | What the reader can see, feel or hear when the step went right, without a measuring tool unless one is in **Tools** ✔ | all |
| **If not** | What to do when the check fails. If nobody knows yet, write `OPEN` and the task that will find out | all |

Rules that make this work:

1. **One action per step.** If the sentence under **Do** needs "then", it is two steps. The same action repeated on
   identical parts is one step, with the count in the title or the sentence ("press in both keys").
2. **Every step has a check.** A step whose result cannot be checked is joined to the next one that can.
3. **Parts are cited by ID** (`S-` bought, `P-` printed, `F-` fasteners; ADR-0012), with the plain name beside it. An
   assembly step may use only IDs that are in the BOM or the print plan (`release/MANIFEST.md`). ✔ for `S-` IDs today.
   A printed part with no `P-` ID yet is cited by its CAD file name in code type and marked `P- not allocated`; the
   checker counts these, and a guide cannot be released with any.
4. **Chapters are short**: at most 12 steps `[assumed; a limit chosen here, not a tested one]`. Each chapter opens
   with the parts and tools it needs, gathered from its steps, and ends with one check of the whole chapter.
5. **Step numbers are addresses.** A stumble in the first build is logged against a step number (`meta/PHASES.md`,
   F4). Once that build starts, a step keeps its number; a new step between 2.3 and 2.4 is 2.3a.
6. **Nothing is filled in to look finished.** Where the design is not settled, the guide says
   `> OPEN: <what is missing> → <task>` and stops. A plausible sentence is worse than a gap.

The first two rules follow common practice for written instructions: "Use a separate step for each instruction",
start each with an imperative verb, and make sure readers "know where the action should take place before you
describe the action" [verified: https://learn.microsoft.com/en-us/style-guide/procedures-instructions/writing-step-by-step-instructions, 2026-12-04];
and list tools, parts and materials up front [verified: https://about.ifixit.com/Tech_Writing/chapter/8, 2026-12-04].

## Worked example

This is a real step for the drawn shell (`cad/parts/bin_shell.py`, finding `lanes/cad/findings/T-0067.md`), written
as a draft step looks today. The step number is illustrative. Nothing has been printed, so the fit is a guess.

### Step 2.2 · Press both keys into the joint between two bases

- **Parts:** 2 × base key (`bin_key`, P- not allocated)
- **Tools:** none
- **Picture:** required (two recesses; which face is up) — no picture yet
- **Do:** Along the top edge where the two bases you have just set side by side meet, press one key into each bow-tie recess that crosses the joint, by thumb.
- **Check:** Each key sits level with the top edge of the bases or just below it: a fingernail drawn across does not catch. The two bases no longer slide apart sideways.
- **If not:** A key that stands proud will lift the bin that goes on top. Take it out and look for strings of plastic in the recess. Do not hammer it. `[assumed remedy; no key has been printed]`

Where the example's facts come from:

| Fact | Tag | Source |
| --- | --- | --- |
| Two keys per joint, one near the front and one about half-way back (5 mm and 115 mm behind the pocket block's front) | [derived from CAD] | `KEY_Y` in `cad/parts/bin_shell.py` |
| The key is 14 × 10 × 4 mm | [measured: `python3 cad/build.py`, finding T-0067] | piece table in the finding |
| The recess is cut down from the top edge of the base's side wall, 4.2 mm deep, so a 4 mm key sits level with the top or up to 0.2 mm below it | [derived from CAD] | `build_base()`, `KEY_T` |
| The key goes in by thumb: 0.2 mm clearance per side | [assumed] | `KEY_FIT`; bench request B-003 measures what this printer holds |

## Pictures

- Pictures are **made by a script from the CAD parts and the 3D demo**, the project's blueprint (ADR-0017), so a
  changed part changes its picture. Nobody draws or retouches one by hand. Photos come only from the first real build.
- A step **needs** a picture when the reader could get it wrong without one: a part that fits more than one way
  round, a feature that is hidden once the part is in, a cable or tube route, or a connector. Otherwise it needs none.
- One picture shows one step: the new part highlighted, everything already built in grey, viewed from where the
  builder stands.
- File name: the guide's letter and the step, `img/A-2.2.png` (`A` assembly, `S` setup, `U` user manual).
- No picture exists yet. The demo does not draw the real parts until T-0079 and T-0080.

## Words

- Speak to the reader: "press", "you will hear". Present tense. Sentences under about 25 words.
- **One name per thing**, the name used in `docs/ARCHITECTURE.md`: bin, pocket, tray (feed, retrieved, reject), base,
  lift tower, end cap, lid, back panel, corridor, retriever, track, lift, reach, mast, beam, pick head, cup, photo
  station. Never a second word for the same thing.
- **Directions**: *front* is the side the trays slide out of; *left* is the lift tower's end; *top* is the lid.
  State them once at the start of each guide and use no others.
- Millimetres only. A screw is named as its bag is labelled.
- No "simply", "just" or "carefully". If care is needed, say what goes wrong and how to tell.
- A command to type is in a code block, exactly as typed, alone on its line. Its **Check** is what it prints.
- In the user manual the machine "asks" and the reader "answers"; error codes appear only in troubleshooting.

## Numbers and evidence in a guide

- A draft guide carries the project's evidence tags like any other file: `[verified: <url>, <date>]`,
  `[measured: B-xxx]`, `[assumed]`.
- A step with an `[assumed]` in it is a draft step. The released guides contain none (`meta/PHASES.md`, F5); the
  checker's `--release` mode fails on any.
- A guide does not state a time, a force or a count that no bench result or test supports.

## Status line

Each guide starts with one status line, and it is one of:

| Status | Means |
| --- | --- |
| `Skeleton` | Headings only. Each heading has a comment naming where it came from ✔ no other text |
| `Draft` | Steps written from the design; not yet followed on hardware |
| `Built once` | Followed by Tyler on the first build; stumbles fixed |
| `Released` | Cold-read passed; no `[assumed]`, no `OPEN`, no unallocated part |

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
