# ADR-0025: A touch screen on the machine — a 5-inch panel on the Pi, showing the same app, on the front of the lift tower

Status: Proposed (T-0125, 2026-12-05; carries out Tyler's override O-2 of 2026-12-05). Supersedes ADR-0022 decision 5.
**Note 2026-12-06 (T-0097):** tags that read "brief above" or "product page above" now name the page and its date, as
`CLAUDE.md` requires; no figure changed.
Lanes affected: `app` (what it shows), `elec` (connection and power), `bom` (the part), `cad` and `mech` (mount,
cable way, where the Pi sits), `demo` (draw it), `docs` (guides), `vision` and `qa` (load on the Pi)
Tier: headline (a requirement changes: `docs/REQUIREMENTS.md` gains R14). Listed for Tyler in `human/REVIEW.md`.

## Context

Until now the machine had no screen: the companion app is a web app the Pi serves, used from a phone or laptop
(ADR-0022 decision 5, which said a screen "would be a requirements change for Tyler"). After looking at the demo
Tyler made that change:

> "Also potentially an lcd attached to the machine that lets you see the catalog, similar to a 3d printer screen"
> — and, asked which of his three points to take up: "All 3." (2026-12-05, `human/REVIEW.md` section 0, O-2)

What a 3D printer's screen does is the measure: you walk up, see what the machine is doing, start or stop a job,
and answer it when it needs you, without finding your phone. What constrains the choice: the computer is a
Raspberry Pi 4 (R9), the 2 GB one (register row S-001, call C-01); the builder has never wired a display (R11);
the Pi's supply is its own 5.1 V, 3 A plug (ICD-02); the lid is unbroken and bins stack (ADR-0015); the app is one
web app with eight screens and no second user interface exists (`lanes/app/RECORD.md`).

## Options

### Which class of screen

| Option | For | Against | Cost |
| --- | --- | --- | --- |
| **A. A touch panel on the Pi's display (DSI) socket, showing the web app in a full-screen browser** | The screen shows the app that already has to exist: no second interface to write, test or document. One flat cable and two power wires, no soldering. The maker's driver is in Raspberry Pi OS and the panel is found by itself. Touch comes down the same cable | A browser on a 2 GB Pi costs memory that recognition also wants (below). The flat cable is short, so the Pi must sit near the screen | $40 list |
| B. A small serial display on the control board, as most 3D printers have (BIGTREETECH TFT35, 3.5 in) | It is literally a printer's screen; made for the control board we use | It shows the motion firmware's own menus. It is driven by the control board, which knows nothing of the catalog (ICD-03: "the firmware decides nothing"). Showing a search result on it would mean writing a second, custom interface in the display's firmware, for a 3.5-inch screen | $43.89 [verified: https://biqu.equipment/products/bigtreetech-tft35-v3-0-display-two-working-modes, 2026-12-05] plus the custom firmware |
| C. An HDMI touch monitor | Any size | Three cables instead of one (video, USB for touch, power), a micro-HDMI adapter on a Pi 4, and a 5 V load on the Pi's USB | Similar price; more wiring |

### Candidates of class A, looked up

| | Raspberry Pi Touch Display 2, 5-inch | Raspberry Pi Touch Display 2, 7-inch | Tag |
| --- | --- | --- | --- |
| Pixels, orientation | 720 × 1280, portrait | 720 × 1280, portrait | [verified: https://raspberrypi.com/products/touch-display-2, 2026-12-05] |
| Outline | 91.5 × 143.4 mm | 120.24 × 189.32 mm | 5-inch [verified: https://pip-assets.raspberrypi.com/categories/1083-raspberry-pi-touch-display-2/documents/RP-010430-MM-1-touch-display-2-5-inch-product-brief.pdf, 2026-12-05]; 7-inch from a fetch summary of https://www.sparkfun.com/raspberry-pi-touch-display-2.html, not page text: `[assumed]` |
| Depth | 16 mm | 15 mm | `[assumed]`: from a fetch summary of the maker's documentation page, not its text |
| Active area | 62.1 × 110.4 mm | 86.94 × 154.56 mm | [verified: https://raspberrypi.com/products/touch-display-2, 2026-12-05] |
| Touch | capacitive, five fingers | the same | [verified: https://pip-assets.raspberrypi.com/categories/1083-raspberry-pi-touch-display-2/documents/RP-010430-MM-1-touch-display-2-5-inch-product-brief.pdf, 2026-12-05]; [verified: https://raspberrypi.com/products/touch-display-2, 2026-12-05] |
| Power | 1.4 W: backlight 5 V at 250 mA, panel 3.3 V at 55 mA | not stated on the pages read | [verified: https://pip-assets.raspberrypi.com/categories/1083-raspberry-pi-touch-display-2/documents/RP-010430-MM-1-touch-display-2-5-inch-product-brief.pdf, 2026-12-05] |
| Connection | flat cable to the DSI socket, two wires to the Pi's header for 5 V; cables and eight M2.5 screws in the box; works on a Pi 4 | the same | [verified: https://pip-assets.raspberrypi.com/categories/1083-raspberry-pi-touch-display-2/documents/RP-010430-MM-1-touch-display-2-5-inch-product-brief.pdf, 2026-12-05]; which header pins: `[assumed]` 2 and 6, from a fetch summary |
| Maker's list price | $40 | $60 | [verified: https://raspberrypi.com/products/touch-display-2, 2026-12-05] |
| A US shop | SparkFun LCD-29427, $53.95, "only 5 left" | SparkFun LCD-26685, $84.95, in stock; CanaKit RSP-DISPLAY-V2, $87.95 | prices [verified: https://www.sparkfun.com/raspberry-pi-touch-display-2-5-portrait.html, https://www.sparkfun.com/raspberry-pi-touch-display-2.html, https://www.canakit.com/raspberry-pi-touch-display-2.html, 2026-12-05]; stock wording and SKUs at SparkFun come from fetch summaries: `[assumed]` |
| Made until | at least January 2030 | the same | [verified: https://raspberrypi.com/products/touch-display-2, 2026-12-05] |

A Waveshare 4.3-inch DSI panel was to be the third candidate; its page could not be fetched in this session and it
is not compared.

## Decision

1. **Class A: a touch panel driven by the Pi, showing the same web app full screen.** The control board and the
   motion firmware are not touched.
2. **The 5-inch Raspberry Pi Touch Display 2.** It is the one that fits the only face that can take a screen
   (decision 5) with room for a frame: 91.5 mm on a 120 mm front. The 7-inch is 120.24 mm wide, wider than the
   tower. It is also $20 to $31 cheaper and its power draw is stated.
3. **What it costs the Pi 4.**

   | | Cost | Tag |
   | --- | --- | --- |
   | Sockets | The DSI display socket. The camera is on the CSI socket, so both fit | [verified: https://pip-assets.raspberrypi.com/categories/1083-raspberry-pi-touch-display-2/documents/RP-010430-MM-1-touch-display-2-5-inch-product-brief.pdf, 2026-12-05] for the display; ICD-02 section 3 for the camera |
   | Header pins | One 5 V pin and one ground pin. **The maker's wiring uses pin 6 for ground, which ICD-02 already gives to the vacuum sensor.** The header has two 5 V pins and eight grounds; `elec` assigns them (proposed: display on pins 4 and 14) | pins 2 and 6 `[assumed]` from a fetch summary; the clash follows from ICD-02 section 3 |
   | I2C bus 1 | Nothing: touch travels in the flat cable, not on the header's bus the sensor uses | `[assumed]`; `elec` confirms on the bench (B-001) |
   | Power | 1.4 W, about 0.28 A of the Pi supply's 3.0 A | [derived] from the brief's 1.4 W at 5 V; supply from ICD-02 section 1 |
   | Memory and processor | A full-screen browser showing the app: 300 to 500 MB of the Pi's 2 GB. Recognition takes 103 MB on a desktop processor and is unmeasured on the Pi | browser figure `[assumed]`; recognition [verified in `lanes/vision/RECORD.md`]. **B-001 should measure identification time and free memory with the browser open**; the fallback is the 4 GB Pi, $32.50 more (alternative in register row S-001). *[2026-12-31, T-0544: on CI's arm64 runner, not a Pi, the browser takes 490 to 517 MB, at and just over the top of that range; about 310 MB of it is program code read from the card, which Linux can drop and read again [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/52964166145 and https://github.com/TylerGauntlett/magic-slot/actions/runs/52513470265, 2026-12-31]. The service with the full index takes about 247 MB there, not 103. On the sum the 2 GB Pi still holds all of it (finding T-0544); B-001 step 16 decides]* |
   | Motion timing | None expected: the control board times every step, and printers commonly run a touch interface on the same Pi as Klipper | `[assumed]` |

4. **What it shows and does in the MVP: everything the app does, because it is the app.**
   - It opens on **Home**: what the machine is doing, how full it is, a Stop button, and any "needs attention"
     prompt. That is the printer-screen job. *[2026-12-25, T-0220: the one Stop button is two, last item below.]*
   - **Search and browse the catalog** with the app's own on-screen keyboard: letters and the marks card names use, keys
     8.3 × 5.2 mm `[derived: 48 × 30 CSS px at 62.1 mm ÷ 720 px, finding T-0150]`. *[2026-12-25, T-0220: was "in Raspberry Pi OS"; the wireframes
     chose the page's own (T-0076, T-0150). It is drawn in `software/app/wireframes.html` and not in the app yet.]*
   - **It can start an intake and a retrieval, and answer a jam prompt.** You are standing at the machine with the
     stack in your hand or your fingers in a tray: that is where those buttons belong. The service already allows
     one job at a time whoever asks (ICD-04 section 1), so a phone and the screen cannot start two.
   - **The phone or laptop stays the main way in** for anything with typing or files: pasting a decklist, working
     through the review list with card pictures, exporting for Moxfield (a file has nowhere to go on the machine's
     screen). Nothing is removed from the phone app; R4 stands as written.
   - The backlight dims after five minutes without a touch and wakes on touch or when the machine needs a person
     `[assumed]`; `app` sets the time.
   - **Two stops, the same two the app has on a phone** *[2026-12-25, T-0220: was one Stop button; T-0150]*. **Stop after this card** cancels the
     job once the card in hand is put down: the everyday stop. **Stop now** is the firmware's stop: everything off at once, the pump
     too, so a carried card drops. It needs a press held for 1 s `[assumed]`, so that a brush of the hand does not drop a card.
     **Neither is a hardware stop**, and the guides must not call either an emergency stop: what cuts the motors' power is the 24 V plug.
5. **Where it sits: on the front of the lift tower, upright (portrait), in a printed frame standing proud of the
   face.** The tower is the 120 mm module at the left end; the trays are in the bin beside it, so the screen is next
   to where the hands are, at about eye-down height on a desk. The frame stands proud (about 18 mm, `[assumed]`)
   rather than sinking the panel into the tower, because the retriever parks and changes level inside the tower
   and the head comes close to its front wall; only the flat cable and two wires pass through a slot. No other face
   works: the base's front is 70 mm high and the panel is 91.5 mm on its short side; the lid must stay unbroken
   and stackable (ADR-0015); the end cap is 50 mm wide.
6. **ADR-0022 decision 5 is superseded.** The blueprint draws the screen (as a real part, ADR-0026) and its "no
   screen" note and test go.

## Consequences

- **Requirements:** new must R14; R4 unchanged. **Architecture:** a screen in the system diagram and the subsystem
  table. Both carry a change-log line with Tyler's words.
- **The Pi must sit within a flat cable's reach of the tower front**, and ADR-0013 already wants it within 150 mm
  of the camera. The supplied cable's length is not stated on any page read (`[assumed]` 200 mm). Where the photo
  station sits is open (T-0088) and so is the base layout (T-0089): those two tasks now have to place the Pi for
  both cables, or `elec` names a longer display cable. This is the main integration risk of this decision.
- **Magnetic covers (O-1, T-0070):** if the tower's front becomes a cover that lifts off, the screen must be on a
  part that stays, or its cable needs slack and a way to unplug. `mech` and `cad` settle it with ADR-0018.
- **Cost:** $40 at list, $53.95 at the US shop read; one more row in the register and in the one order (ADR-0023).
  The machine is about 18 mm deeper at the tower `[assumed]`; the 818 × 247 × 273 mm outside of the bins is unchanged.
- **Guides (R11):** one flat cable, two wires, four screws; a setup step that starts the browser full screen at boot.
- Revisit if: B-001 shows the 2 GB Pi cannot identify cards at the target time with the browser open (then the
  4 GB Pi, or the screen shows a lighter status page); the tower front cannot carry it (then a frame on the lid's
  left end, which gives up stacking over the tower); Tyler wants a larger screen (then the tower grows from 120 mm
  or the screen goes landscape across the tower and the first bin).

## Judgment calls

| Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- |
| Class of screen | A Pi touch panel showing the web app | A printer-style serial display on the control board; an HDMI monitor | New part, mount and cable; for the serial display also a second interface to write |
| Size and part | Raspberry Pi Touch Display 2, 5-inch, portrait | The 7-inch ($60 list), which needs a wider tower or another place | Re-draw the frame; $20 to $31; `app` layout is the same pixels |
| What the screen can do | Everything the app can: search, start intake and retrieval, stop, answer prompts | View only: catalog and status, all actions from the phone | One switch in the app's full-screen mode that hides the buttons |
| The main way in | Phone or laptop stays the main way for decklists, review and export; the screen is for jobs done standing at the machine | Make the screen the main interface and the phone optional | `app` screen work only |
| Where it sits | Front of the lift tower, upright, in a frame standing proud | Recessed into the tower; on the lid's left end; a separate stand on a cable | A new frame part and cable way; the lid option gives up stacking over the tower |
| Read of Tyler's "potentially" | Decided, as the synthesizer read it (C-140), since he answered "All 3" | Treat it as an option to price and put back to him | Drop R14 and the part; nothing else depends on the screen |
| Memory risk on the 2 GB Pi | Keep the 2 GB Pi, measure at B-001 | Move to the 4 GB Pi now (+$32.50) | One register row |
