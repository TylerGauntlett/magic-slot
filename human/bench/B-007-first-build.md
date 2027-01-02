# B-007: First build — what only the whole machine can show, read while it is built and first run

Requested by: T-0481 · Status: requested

Stages: chapter 1 is read while the assembly guide is followed; chapter 2 between its end and the first `HOME`; chapter 3 while the setup
guide is finished; chapter 4 in the weeks after. It waits on the one order and on B-001 and B-002. None has run.

## Why

Many decisions of the design end with "the first build decides". This page collects them, in the order in which the machine is built, so that
each is read at the one moment when it is cheap to read. It is not a second guide: you follow the guides, and at the steps named below you stop
for a few minutes and write a number down. Nothing here has to be bought.

"A-3.12" is step 3.12 of `release/guide/ASSEMBLY.md`, "S-4.11" a step of `SETUP.md`, "M-19.8" one of `USER_MANUAL.md`.

**A missed mark stops the build only where the step says "stop".** Everywhere else, write it down and build on.

| When | Step here | Takes |
| --- | --- | --- |
| A-3.12, A-11.6, A-11.7: the three first screws with thread locker | 1.1 | 10 min |
| A-10.9: the board's name on the Pi | 1.2 | — |
| A-12.12: the lift's home switch in its seat | 1.3 | — |
| A-14.7: the beam is pulled forward and set square | 1.9 | — |
| A-25.2: the rail comes down on the wall | 1.4 | — |
| After A-25.12, every cover on | 1.5, 1.6 | 20 min |
| After A-26.12, the chapter check | 1.7, 1.8 | 15 min |
| Before S-2.1 | 2.1, 2.2 | 1 h |
| S-4.8 to S-4.11: switches and motors | 2.3 | — |
| After S-4.11, **before S-4.12** | 2.4, 2.5 | 20 min |
| After S-5.2, Home says **Idle** | 3.1 | 20 min |
| S-5.3: the machine's own screen | 3.7 | 25 min |
| S-7.2, S-7.3: the wall's calibration | 3.2, 3.3 | 5 min |
| After S-7.9 | 3.8, then 3.4 | 10 min, 25 min |
| The first cards | 3.5, 3.6 | 15 min |
| The first weeks | 4.1 to 4.4 | — |

**Read on another page.** These belong to the same days, and are not repeated here:

| What | Where | When |
| --- | --- | --- |
| How far the cart goes on after the wall-end switch clicks | B-006 step 4.9 | A-8.5 |
| The joint frame's screws and snap; the top rail's joint | B-006 steps 4.5 to 4.8 | before A-23, at A-25.3 |
| Backlash, drag, the count of the columns, 1,000 passes over the joints, a plug left apart | B-006 steps 4.1 to 4.4, 4.10 | after S-7.3; 4.10 with step 2.4 here |
| Whether the lift stays where a hand leaves it (A-26.4) | B-002 step 19, earlier and cheaper | on the rig |
| Which way the lift's motor turns | B-002 set-up N, earlier | on the rig; step 2.3 here adds the two others |
| The two supplies in either order | B-002 step 30, earlier | on the rig |
| The heat of the bin floor over the track motor; the pump left on for hours | B-002 steps 53 and 35, earlier | on the rig |
| The small chain beside the lift | B-002 step 54, earlier | on the rig |
| Whether the ring with the lens film turns by hand and stays | B-001 step 7d, earlier | on the stand |
| Which way up the screen stands, and what a monitor plugged in beside it does | B-001 step 18, earlier | on the bench |
| The app's **Stop now** with a card in the air | B-002 step 55, its "later visit" | after step 3.5 here |

## You need

Nothing beyond the guides' own tools: the kitchen scale, calipers with a depth rod (S-034), a steel ruler, the hex keys, a strong bag and bottles of
water, 100 loose cards, the multimeter, a phone. If you own a luggage scale, step 1.5 is easier with it.

**The login to the Pi** is the one of S-3.2. Two commands are used again and again; paste these lines once after each login:

```
gc() { curl -s -G http://127.0.0.1:7125/printer/gcode/script --data-urlencode "script=$1"; echo; }
ask() { curl -s "http://127.0.0.1:7125/printer/objects/query?$1"; echo; }
```

`gc "HOME"` sends the machine one command, waits until it is done, and answers `{"result":"ok"}` or a long line that starts with `{"error":` and has the
reason in it (`E_COVER_OPEN`, say). **A mistyped command also answers `ok`, and the machine does nothing**: paste, do not retype. `ask gcode_button%20cover_loop` reads one value.

## 1. While you follow the assembly guide

### Step 1.1 · Weigh how stiffly a screw turns with dried thread locker on it

- **When:** at A-3.12 (the M5 screw), A-11.6 (one M3) and A-11.7 (the M4), the thread locker dry
- **Tools:** the step's own hex key, a small bag, water or coins, the kitchen scale, ruler
- **Do:** Turn the screw in until its head is still 2 mm off. Turn the key until its long arm points level to the side, hang the bag from the arm's end, and add weight until the screw just turns. Weigh the bag.
- **Check:** Weight in grams × length of the arm in millimetres: at most **20,000** (M5), **6,000** (M3), **12,000** (M4). With a 100 mm arm that is 200, 60 and 120 g. Pass mark: **TH-F1**.
- **If not:** The film alone turns as hard as the "light pull" the guide asks for, so the pull does not tell you that the head clamps. Tighten until the head sits and then once more by the same light pull beyond the drag you felt. Write the three figures down: `docs` puts them into the four steps.

### Step 1.2 · See whether the board shows its name on a fresh Pi

- **When:** at A-10.9
- **Do:** Do the guide's step.
- **Check:** A name that starts with `usb-Klipper_` is listed, before any software of the machine is on the Pi. Pass mark: **TH-F2**.
- **If not:** First the guide's own "If not". If board and cable are sound and it still does not show, go on; S-4.2 asks again. `docs` moves the check behind S-3.5, which costs an opened column if the cable is bad.

### Step 1.3 · See whether the wire fits round the lift's home switch

- **When:** at A-12.12, and once more at A-14.9 when the second switch stands in front of it
- **Do:** Lead the front wire round the ear's front end as the guide says.
- **Check:** The switch slides its 3 mm up and down with the wire in place, and the wire is not flattened. Pass mark: **TH-F3**.
- **If not:** Write down what pinches it. `cad` widens the 1.8 mm there. Go on if the switch still slides and clicks; if it does not, **stop**: A-26.5 cannot set it.

### Step 1.9 · Measure the strip that sets the beam square

It comes here, before 1.4. It has the number 1.9 because the guides name the other readings by theirs.

- **When:** at A-14.7
- **Tools:** the step's own calipers and strip
- **Do:** Close the calipers on the two strips laid together, or on whatever you ended up using, and write the figure down. When the two screws are tight, let the strip down in front once more.
- **Check:** The calipers read **0.35 to 0.45 mm** `[assumed]`, and with the screws tight the strip still only just slides: a light drag, and it does not bend. Record only.
- **If not:** *The figure is outside:* write down what the strip was made of and how it went in; `docs` changes the recipe in A-14.7. *It slid before and not after:* the beam turned as the screws pulled tight. Set it again as A-14.7 says, and write down how many tries it took: `docs` and `mech`.

### Step 1.4 · Count the struts whose wires found their groove

- **When:** at A-25.2
- **Do:** Lower the rail as the guide says.
- **Check:** Of the three struts, how many lay flat at once, and how many had to be unscrewed for a lead under them? Did any taped joint or wire stand out of its groove? Record only.
- **If not:** `cad` gives the groove under the strut a lead-in (finding T-0345).

### Step 1.5 · Weigh what it takes to lift each lid

- **When:** after A-25.12, the adapter unplugged
- **Tools:** a loop of tape or string; a luggage scale; or a straight stick, a chair's back, the bag of water and the kitchen scale
- **Do:** Stick the loop to the middle of the lid's front edge and pull it straight up with the luggage scale. Without one, lay the stick over the chair's back, the loop on one end and the bag at the same distance on the other, add water until the lid comes up, and weigh the bag.
- **Check:** Each of the five lids comes up at **15 N or less, 1.5 kg on the scale**. Drawn: 8.6 N a bin's lid, 12.1 N the lift tower's, 11.4 N the end cap's `[derived from assumed: lanes/cad/magnet_pull.py]`, pulled at the middle; at an edge it is less. Pass mark: **TH-V1 (b)**.
- **If not:** `cad` seats the magnets deeper in that lid. Under 1 N, the magnets do not hold: look whether one is in the wrong way round.

### Step 1.6 · Lift the third column's lid ten times and look at its sensor

- **When:** straight after step 1.5. This sensor has no glue (A-25.7)
- **Do:** Lift the lid over the third bin column off and set it back, ten times, at your normal speed.
- **Check:** After each time the sensor lies flat in its pocket, **10 of 10**, and nothing stands out. Pass mark: **TH-F4**.
- **If not:** A drop of glue as at the others, and `docs` changes A-25.7 and chapter 17 of the manual: the sensor is then broken free when the column comes off.

### Step 1.7 · Read how high the lift tower stands beside the first bin

- **When:** after A-26.12, all lids on
- **Tools:** calipers S-034
- **Do:** With the depth rod, read the step between the lift tower's lid and the first bin's lid, near the front, in the middle and near the back. Write down which one is lower.
- **Check:** At most **1.1 mm** either way `[derived from assumed: lanes/mech/lift_tolerance.py]`. Up to 0.54 mm lower is what step 3.3 hopes for. Pass mark: **TH-F5**. Then roll the cart out of the lift tower and back **five times**, the tower's lid on: only the cart's own switch clicks.
- **If not:** Press the tower's segments down onto each other and look for a wire or a crumb between them. If it stays, **stop** before S-4.12: the lift's switch may catch at the joint. `cad` corrects the tower's height.

### Step 1.8 · Tip the closed machine

- **When:** straight after step 1.7: the cart in the lift tower, no cards, nothing plugged in
- **Warning:** Two people, hands under the bases at the joints. The machine is about 850 mm long and made of pieces: do not lift it by its two ends.
- **Do:** Lift it a hand's width, walk two steps and set it down. Then raise its front edge by 65 mm, and after that its rear edge.
- **Check:** No lid, back cover or tray has moved. 65 mm under a machine 247 mm deep is 15° `[derived]`. Pass mark: **TH-V1 (c)**.
- **If not:** Write down which one moved and at which tilt: `cad`, stronger or nearer magnets. `docs` says "take the covers off before you carry it" meanwhile.

**Chapter check.** Nothing is loose, every lid comes off with one hand, and the cart rolls in and out with one click.

## 2. Before it moves by itself

### Step 2.1 · Open column 2 once, and close it

- **When:** before S-2.1, while nothing depends on it. Nothing is plugged in
- **Do:** Follow the user manual's chapters 19 and 20 to the end, and chapter 21 as far as step 21.10. Leave 21.11 and 21.12 out.
- **Check:** With both struts off and the posts taped (M-19.8), the top rail stays up **for ten minutes** without touching the upper bin. Both bins come straight out and go back by hand, and no other piece has to come off. Pass mark: **TH-F6**. Write down how long it took, and whether a finger reaches the USB plug on the control board.
- **If not:** If the rail sinks or leans into the bins' way, hold it by hand, look whether the lids beside column 2 are seated (they hold it, not the tape: B-006 step 4.11), and write down where it went: `mech` and `docs` give it a prop. If a bin meets something, write down what: chapters 19 to 21 are the only way to the control board.

### Step 2.2 · Try every place a person is sent to

- **When:** straight after step 2.1; the last two rows once the Pi is running (S-2.2)
- **Do:** Do each row as the manual has it, and write yes or no, and what was in the way. For the first three: the first two back covers off, the retriever slid to the second column, and only then the lift tower's lid off.
- **Check:** **Yes in every row marked with a dot.** Pass mark: **TH-F7**. The other rows are record only.
- **If not:** The manual sends a person where a hand does not go: `docs` writes the longer way (column 1 or 2 opened), and `elec` or `cad` moves the thing.

| | Reach | From | Sent there by |
| --- | --- | --- | --- |
| • | The Pi's microSD card: take hold, pull it out, put it back | the lift tower, its lid off | S, "If the Pi's card has to be written again" |
| • | The plugs on the Pi's pins: press each one down | the same | M chapter 8, "A sensor's plug at the Pi" |
| • | The Pi's power plug: press it home | the same | ICD-02 section 7 |
| • | A card lying in the trough, in the middle of each bin column | behind, back cover off | M chapter 8 |
| • | A card standing out of a front-row pocket, both levels | behind, back cover off | M chapter 8 |
| • | The lift's coupler or its rod, the mast in the lift tower | above, the tower's lid off; or behind | S-4.8; M chapter 8, "half out of the lift tower" |
| | The suction cup: unscrew it and screw it in again | wherever it goes best: write down where | M chapter 10, `OPEN` |
| | The home switch under your fingertip: do you feel the click? | the lift tower | A-26.5, A-26.10 |
| | The two ties behind the track motor | A-16.10, while you do it | finding T-0450 |
| • | The Pi's red and green lights, by a phone held a hand's length down in the tower | the lift tower | S-2.2 |
| | A glow of the control board's red light in a dark room | behind | ICD-02 section 7 |

### Step 2.3 · Write down which way each motor turned

- **When:** at S-4.9, S-4.10 and S-4.11
- **Do:** Do the guide's steps.
- **Check:** Each part moves its 5 mm smoothly, without a jerk or a hum, at the small current of that check: **3 of 3**. Pass mark: **TH-F8**. Write down each motor for which you typed `2`.
- **If not:** A part that hums and stays is too stiff: turn its eccentric spacers back a little (A-8.2, A-15.2), look for a cable that pulls, and do the step again. If it stays, `fw` raises that check's current. A motor that turned the other way is no fault: `fw` puts the direction into the machine's configuration, for the next reader.

### Step 2.4 · Lift every cover and ask whether the machine sees it

- **When:** after S-4.11 and before S-4.12: the 24 V is on, nothing moves by itself yet
- **Tools:** the login, two stacks of 50 cards (about 15 mm each), ruler
- **Do:** Close every cover, and type `ask gcode_button%20cover_loop`. Then raise one cover, ask again, and close it, for each of the eight. A lid rests on the two stacks, one at each end. A back cover's top is tipped 15 mm back by the ruler.
- **Check:** `RELEASED` with everything closed, before each; **`PRESSED` with any one cover raised 15 mm, 8 of 8**. Pass mark: **TH-F9**. Do B-006 step 4.10 in the same go.
- **If not:** **Stop: do not start the service** while a raised cover reads `RELEASED`: the machine would move with that cover open. Its magnet or sensor is re-placed from B-002 step 43's figures (`elec`). If it reads `PRESSED` with everything closed, a plug, a joint or a cover is open.

### Step 2.5 · Find home by hand over the first pocket column

- **When:** straight after step 2.4, the motors off, every lid on, the first two back covers off
- **Tools:** steel ruler
- **Why:** On the bottom level, the switch that ends the lift's way up finds only a narrow bridge of plastic over it here. If it misses the bridge, the motor pushes the arm into the upper bin.
- **Do:** In the lift tower, turn the coupler until the arm is below the upper bins but above the lower pockets. With the tower's lid on, slide the mast out until its lift tower side stands **26 mm** from the joint between tower and first bin `[derived from CAD: x 36, SET_X in cad/parts/_zhome_line.py]`. Then turn the coupler slowly so that the lift rises.
- **Check:** The lift's switch clicks **before the coupler gets stiff**, three times of three. Pass mark: **TH-F10**. Turn it down half a turn and slide the mast back into the lift tower.
- **If not:** **Stop: do not do S-4.12.** Look whether the input/output bin has the bridge across the photo station's opening, and whether it is whole. `mech`, `cad`: that bin is printed again.

**Chapter check.** No row with "stop" was missed: go on with S-4.12, and the machine moves by itself for the first time.

## 3. The first runs

### Step 3.1 · Leave the retriever half out of the tower, and get it home with the manual only

- **When:** after S-5.2, Home says **Idle**, before the calibration
- **Why:** It is the one place from which the machine cannot find home (ADR-0020 Amendment 1). The lift then pushes the arm against the first bin with 9 to 29 N until Klipper gives up `[derived from assumed: finding T-0464]`.
- **Do:** Pull the 24 V plug. From behind, turn the coupler until the arm stands about 10 cm below the rim, and, the lift tower's lid on, slide the mast out until its lift tower side is level with the joint. Close every cover, plug the 24 V in, and answer the app's prompt. When it says that finding home failed, let **somebody who has only the user manual** put it right, by chapter 8, "The retriever stands half out of the lift tower".
- **Check:** (a) The lift gives up by itself, **at most 40 s** after it began to push (22 s by the firmware `[derived: finding T-0466]`). (b) The upper bin has not lifted out of its clips, and nothing is cracked or white. (c) The manual's six steps end with Home on **Idle**, with no other help. Pass mark: **TH-F11**.
- **If not:** (a) Pull the 24 V plug; `fw`. (b) `fw` moves the cart into the tower with little force before it lifts (C-2102's alternative). (c) Write down the sentence that failed: `docs`.

### Step 3.7 · Look at the machine's own screen, and switch the Pi on five times

It comes here, before 3.2. It has the number 3.7 because the guides name the other readings by theirs.

- **When:** at S-5.3, Home says **Idle**
- **Tools:** a phone with the app open, a watch that counts seconds, the login
- **Why:** The program behind this screen has run only on a stand-in. Nobody has yet seen a real panel take its picture, its touch or its light from it (finding T-0521).
- **Do:** (a) *The picture.* Look at the whole panel, then type `grep MemAvailable /proc/meminfo` in the login and write the figure down.
  (b) *The touch.* Tap each of the five words along the bottom twice, **Home** and **More** near the screen's outer edges. Then, under **More**, tap the top line, **Needs attention**.
  (c) *The light.* On the phone, under **More** › **The machine's screen**, choose **30 s**. Keep your hands off until the screen goes dark, darken the room, look for a glow, and touch the screen once. Do this five times. Set the time back to 5 minutes.
  (d) *Five starts.* Switch the Pi off (S-4.5) and pull both plugs (S-4.6). **Leave the 24 V adapter out**, so that nothing can move. Plug in the Pi's supply, and count the seconds until **Starting up** shows and until the app does. The app may say that
  the machine does not answer: right, without its 24 V. Switch it off again as in S-4.5, one full minute included, pull the plug, and start again: five starts. After the last one, off once more, every cover closed and hands out: 24 V in first, then the Pi (S-3.1, S-2.1). The machine finds home.
- **Check:** (a) The page stands upright and fills the panel, with no arrow of a mouse and no lines of text over it. (b) **11 of 11** taps open what they touched. (c) The light goes out, and **one touch brings it back, 5 of 5**; that touch presses nothing. (d) The app shows after **5 of 5** starts. Pass mark: **TH-F18**.
  Record only: the glow, the seconds, and `MemAvailable` (in kB). On a 4 GB Pi, about 1,900,000 kB less is what a 2 GB one would have left `[derived: B-001 step 16's two totals]`.
- **If not:** The machine works without its screen: go on with the phone, and write down what `journalctl -b -t card-catalog-screen -n 20` says in the login.
  *Upside down, a quarter filled, an arrow, or text on top:* `app`. *Taps land beside the finger:* write down where, and by how much: `app`. *One touch does not wake it:* set the time to **1 hour** on the phone and leave it there; `app` dims the light instead of switching it off.
  *No picture at one of the starts, and the last line says `no panel on the DISPLAY socket`:* the panel needs more than the 10 s it is given (`PANEL_WAIT_S` in `release/software/screen.py`): `app`. If it never comes, it is the cable or the plug: S-5.3.

### Step 3.2 · Time the wall's calibration

- **When:** S-7.2 to S-7.3
- **Do:** Note the time when you tap the button and when Home says that it finished.
- **Check:** It finishes without naming a pocket, in **20 minutes or less** `[assumed]`. That is for a wall of **up to three columns**, where about 16 is expected. A fourth column adds about 6, so there it is 26 or less, with about 22 expected `[computed from assumed: ICD-03 section 6 (b)]`. Pass mark: **TH-F12**.
- **If not:** If it stopped at a pocket, do what S-7.3 says, and write down the pocket. If it took longer, write down the time and the number of columns: `docs` and `app` compare it with what the manual and the app tell, and `sim` with its clock.

### Step 3.3 · Read what the calibration found

- **When:** straight after S-7.3
- **Do:** In the login, paste:

```
curl -s http://localhost/api/v1/calibration | python3 -c '
import json, sys
c = json.load(sys.stdin)
for l in c["level_cal"]: print("level", l["level"], "dz", l["dz"])
p = [q for q in c["pocket_cal"] if q["dx"] is not None]
for a in ("dx", "dy"):
    w = max(p, key=lambda q: abs(q[a]))
    print("largest", a, w[a], "at pocket", w["pocket_id"], "; average", round(sum(q[a] for q in p) / len(p), 2))'
```

- **Check:** (a) **Every level's `dz` is under 0.9 mm.** This closes **TH-P16**: a machine that passes here accepts a card that hangs up to 1.5 mm in B-002 step 38, one that does not only up to 1.2 mm. (b) The largest `dx` is within **±2.3 mm** and the largest `dy` within **±1.9 mm** `[derived from assumed: lanes/mech/bin_placement.py]`; about 1.05 and 0.68 is expected. Pass mark for (b): **TH-F13**.
- **If not:** (a) A `dz` of 0.9 was cut off there: the lift tower stands too low. Do step 1.7 again; if a card hung more than 1.2 mm in B-002, **file no cards** until the tower or the peel posts are changed (`cad`, `mech`). (b) The machine works up to 3.0 mm, but little is left. If one bin alone is off, lift it, look for a crumb under it and calibrate again. If the averages carry it, the home switch of that axis is set off (`dx`: A-18.1; `dy`: A-14.10).

### Step 3.8 · Read where the camera's lens was sharpest, and try the room light

It comes here, before 3.4. It has the number 3.8 because the guides name the other readings by theirs.

- **When:** after S-7.9: the camera is calibrated, every cover closed, the trays in and empty
- **Tools:** the login; B-001's record, row A3; a bright lamp, or daylight on the machine's front
- **Why:** The calibration sends the lens to seven places or more and waits 0.8 s before each picture `[assumed]`. If the lens takes longer, the calibration still finishes, a little beside the sharpest place, and nothing says so. And nobody has tried whether the clear window in front of the camera lets room light in.
- **Do:** (a) *The lens.* Put B-001's sharpest lens position in place of `8.9` in the first line. If two of its pictures looked equally sharp, take the middle between them. Paste:

```
BEST=8.9
python3 -c '
import json, pathlib, sqlite3, sys
db = sqlite3.connect(pathlib.Path.home() / "card-catalog/catalog.db")
kept, minutes = db.execute("""SELECT c.settings, (julianday(j.ended_at) - julianday(j.started_at)) * 1440
    FROM service_station_cal c LEFT JOIN service_job j ON j.job_id = c.job_id""").fetchone()
kept = json.loads(kept)
found, dz = kept["lens_position"], kept["level_offset_mm"]
expected = float(sys.argv[1]) - 1000 / 112.8 + 1000 / (115.5 + dz)
print(f"found {found:.2f}, expected {expected:.2f}, apart {found - expected:+.2f}; level 1 dz {dz:+.2f}; minutes {minutes or 0:.1f}")' "$BEST"
```

  (b) *The room light.* Light the room as brightly as it will ever be, the lamp on the camera's window (the lower bin of the first column). Paste the lines below, hands out: the machine finds home and holds its empty cup over the camera. Then do what the last command asks, and press Enter each time.

```
sudo systemctl stop card-catalog
gc "HOME"; gc "GOTO_STATION"; gc "LIGHTS ON=1"
python3 -c '
import json, pathlib, sys
import numpy as np
home = pathlib.Path.home()
sys.path.insert(0, str(home / "card-catalog-service/software/service"))
import pi_camera
cal = np.load(max((home / "card-catalog").glob("station-*.npz")))
x, y, w, h = cal["window"]
cam = pi_camera.Picamera2Camera({"lens_position": json.loads(str(cal["settings"]))["lens_position"]})
def look(room):
    input(f"Make the room {room}, then press Enter ")
    seen = cam.capture().image[y:y + h, x:x + w].mean(axis=2)
    return seen[:h // 50 * 50, :w // 50 * 50].reshape(h // 50, 50, w // 50, 50).mean(axis=(1, 3))
dark, bright, again = look("dark"), look("bright"), look("dark again")
print(f"room light: {abs(bright - dark).max():.1f} levels of 255; without it: {abs(again - dark).max():.1f}")'
```

- **Check:** (a) `apart` is between **-0.10 and +0.10**. The line has allowed for the heights: B-001's card lay flat at 112.8 mm, the machine's hangs bowed, about 2.7 mm further from the lens, plus what level 1 stands off the drawing (`dz`) `[derived from assumed: ICD-06 section 1, "Focus"]`. Pass mark: **TH-F19**. Write all the figures down; about 2 minutes is expected `[derived from assumed]`.
  (b) `room light` is at most **3 levels** `[assumed]`, and `without it` under 1. Record only.
- **When done:** `gc "LIGHTS ON=0"`, then `sudo systemctl start card-catalog`, hands out: the machine finds home.
- **If not:** (a) *Was the lens late?* Give it 2 s instead of 0.5 and calibrate the camera once more, with the same cards:
  `sed -i 's/^LENS_S = 0.5/LENS_S = 2.0/' ~/card-catalog-service/software/service/pi_camera.py`, then `sudo systemctl restart card-catalog`, hands out; S-7.4 to S-7.9, about a minute longer than before; and the lines of (a) again.
  *`found` moved by more than 0.05* (usually down): the lens had not arrived. The new calibration is the good one, and the machine keeps it. Write both figures down: `app` raises `LENS_S`. Until then, give the lens its 2 s again before every calibration of the camera, because an install puts 0.5 back.
  *`found` stayed within 0.05:* the lens was in time, and it stands where the cards are sharpest: file cards. Then the two cards were not at the heights the line takes, where 0.1 is 1.3 mm (`apart` over 0: the card hangs nearer the lens), or B-001's pictures, half a step apart, were too coarse to say. Write down which of B-001's pictures was second best: `vision`, `mech`.
  *The app said instead that it found no sharpest focus:* with cards that have plenty of print on them, try the 2 s too: a lens that does not move at all ends like this.
  (b) Tape dark paper over that window **from outside** and do (b) again. If the figure drops, leave the paper there and calibrate the camera once more (S-7.4 to S-7.9), because its picture of the empty station has the room light in it. Write it down: `cad` makes that pane dark. If it does not drop, the light comes in elsewhere: try the lamp at each side, and write down where it is worst.

### Step 3.4 · Run the cart for 11 minutes with the pump on

- **When:** after S-7.9 and step 3.8: every cover closed, the trays in and empty
- **Why:** The track's speed, its acceleration and the fuse could not be tried on any rig: only here do the pump and three motors draw on one fuse.
- **Warning:** The cart runs fast for about 11 minutes. Hands out; be ready to pull the 24 V plug.
- **Do:** In the login, paste the lines below, and wait. Nothing is printed while the cart runs.

```
sudo systemctl stop card-catalog
gc "HOME"; gc "MEASURE_WALL"
ask save_variables | grep -o '"track_slips": *[0-9]*'
gc "GRIP"
for i in $(seq 110); do gc "GOTO_POCKET POCKET=33"; gc "GOTO_POCKET POCKET=8"; done | sort | uniq -c
gc "RELEASE"; gc "HOME"
ask save_variables | grep -o '"track_slips": *[0-9]*'
```

- **Check:** The loop prints one line, `220 {"result":"ok"}`. The two `track_slips` lines are equal (**no** line, both times, means none ever). The machine still has power: the 4 A fuse is whole. Then switch the Pi off (S-4.5), pull both plugs, slide the retriever to the second column as in step 2.2, reach down into the lift tower's base and touch the fuse holder: you can keep a finger on it. Pass mark: **TH-F14**, for the 200 mm/s and 1,000 mm/s² the machine is set to.
- **Then, record only:** close the machine, plug in, wait for Home to say **Idle**, and paste the same lines with `gc "SET_VELOCITY_LIMIT ACCEL=1500"` after `MEASURE_WALL` and 20 in place of 110. Does it still not slip? Filing 100 cards is half a minute over Tyler's 30 on the twin's clock, and this is one way to win it back.
- **When done:** `gc "SET_VELOCITY_LIMIT ACCEL=1000"`, then `sudo systemctl start card-catalog`, hands out: the machine finds home. Without the first line it would go on with the higher acceleration until it is next switched off.
- **If not:** *It slipped:* run it again with `ACCEL=500` in the same way; write down the largest that holds. `fw` changes `max_accel`, `sim` the clock. *The fuse blew:* do not fit a larger one: `elec`. *The holder is hot:* a loose crimp or terminal; do A-5.3 and A-5.4 again.
- **After any stall, here or later:** whenever `track_slips` has gone up or a `HOME` failed on the track (`stepper_x`), pull the 24 V plug, take a back cover off and push the cart by hand one column each way. It must run as before, with no rough spot, and the pinion must not wobble on its shaft. If it does, the track motor (S-047) is replaced: a jam loads its shaft past its data sheet (finding T-0486).

### Step 3.5 · Pull the 24 V plug with a card in the air

- **When:** while the first cards are filed (user manual, chapter 3)
- **Do:** Watch through a window until the head carries a card along the upper level, and pull the 24 V plug. Wait ten seconds, plug it in, and do what the app says.
- **Check:** The pump stops and the card falls at once. The app says that the controller is not answering. After your answer the machine finds home and **asks for or finds that card**: no card is lost from the catalog without a word. Pass mark: **TH-F15**.
- **If not:** If the card stays on the cup, the manual's sentence about it is wrong: `docs`. If the catalog is wrong and nothing was said, `app`, with the machine's record (**More** › **What it has done**).

### Step 3.6 · Take one export to Moxfield

- **When:** after the first few cards are filed; the user manual's chapter 9
- **Do:** Import the file at Moxfield as M-9.3 says. Among the cards should be one double-faced card, one with a comma in its name, and one that has several printings.
- **Check:** Every card is there with the right set and collector number, **none refused**. Pass mark: **TH-F16**. Write down where Moxfield's import stands, and what it says of a line it cannot read.
- **If not:** Keep the file and Moxfield's message: `app` changes the columns.

## 4. The first 3,000 moves

These are the marks of `lanes/qa/thresholds.md` section 8, which Tyler's gate G4 looks at.

### Step 4.1 · File 100 cards, three times

- **Do:** Lay 100 cards on the feed tray, start, note the time, and leave it alone. Three runs, on three stacks. Afterwards compare the names and printings in the app with the cards, pocket by pocket.
- **Check:** Each run **30 minutes or less**, at most **1 stop** in the three (**TH-S1**, TH-T1). Of the 300 cards at most **1** with a wrong name or a wrong printing given as certain, at most **15** not recognised (**TH-S2**). Write down how many asked for the printing.
- **If not:** *Too slow:* the record under **More** and the two readings of step 3.4 say where the time goes: `sim`, `fw`. *Stops:* what the app said, each time: `app`, `mech`. *Wrong cards:* keep them aside: `vision`.

### Step 4.2 · Pull one deck and leave it

- **Do:** Ask for a deck of 60 or 100 cards that are in the machine, in the evening.
- **Check:** Done, or reported, **within 10 hours**, with every card not delivered named (**TH-S5**, TH-T5). Time divided by moves gives TH-T3: **15 s** a move or less.
- **If not:** What it was doing when it stopped: `app`.

### Step 4.3 · Audit every pocket after 3,000 moves

- **Do:** When **What it has done** has reached about 3,000 card moves, take the cards out pocket by pocket and compare each pile with the app, order included. Put them back the same way.
- **Check:** **No card** in a wrong place in a pocket that the app does not doubt (**TH-S3**). In all these moves at most **3 stops** that needed a person (**TH-S4**).
- **Then, record only: how often did the cart stall?** Read `track_slips` with step 3.4's `ask save_variables` line, and take off what it was after the last run of step 3.4. Each time it goes up in these weeks, find out by how much, the same day if you can, because old logs are deleted after some days:
  `grep -h "track motor slipped" ~/printer_data/logs/klippy.log*`. 64 steps are one pole pair, 1.25 mm `[derived]`. Write down what held the cart, if you saw it, and push the cart by hand as step 3.4's line "After any stall" says. No rig can show this. With B-002 step 58 it settles how often the machine looks for a stall:
  `HOME_EVERY` (100 cards, `software/service/pickplace.py`) and `_TRACK.look_every` (every 5th level change, `simulation/klipper/config/machine.cfg`).
- **If not:** Do not correct it first: write down the pocket, what is in it and what the app says, and keep the record. `app`.

### Step 4.4 · Look for what has worked loose

- **When:** the same day as step 4.3, the Pi switched off (S-4.5) and both plugs pulled
- **Do:** Push the bridge's left end back and forth on the cart plate; look for a gap between the root block and the lift plate; try the screws you reach of the five with thread locker with a light pull; look at the ties, the taped wires and the glued sensors.
- **Check:** The bridge does not turn, no gap shows, **no screw moves**. Pass mark: **TH-F17**. The rest is record only.
- **If not:** A screw that moved: `docs` raises the pull of its step, by step 1.1's figure. If the head has sunk into the plastic, `mech`.

**Also write down, as it comes up.** The guides leave these open until somebody has built the machine; one line each is enough, by step number, in the
stumble log (`human/bench/BUILD-1-stumbles.md`, form in `lanes/docs/findings/T-0116.md`):
what helped when Imager's erase failed (A-9.1); how long the software's install took and what the Pi showed (S-3.5); what to look at when the board's version
stays wrong (S-4.6) or a sound cable does not wake the board (M chapter 21); how you found a home switch that does not answer (M chapter 8); how a glued
sensor came free (M-14, M-19.5); what got dirty or worn, and when you noticed (M chapter 10); which signs told you what was wrong (M chapter 11, S "If setup stops").

## Record

Every mark is `[assumed]` or derived from assumed until it is read; `lanes/qa/thresholds.md` section 7 (TH-F, TH-V1) and section 8 (TH-S) say why. A "record only" row never
fails this request.

| ID | Measurement | Pass mark | Result |
| --- | --- | --- | --- |
| TH-F1 | Step 1.1: weight × arm for the M5, the M3 and the M4 screw (g × mm) | at most 20,000, 6,000 and 12,000 | |
| TH-F2 | Step 1.2: `usb-Klipper_…` on a fresh Pi | shown | |
| TH-F3 | Step 1.3: the switch slides with its wire round the ear, at A-12.12 and at A-14.9 | both times, the wire not flattened | |
| — | Step 1.9: the strip that sets the beam square: thickness (mm), what it was made of; still only just slides with the screws tight? | record only; 0.35 to 0.45 mm and yes expected `[assumed]` | |
| — | Step 1.4: struts that lay flat at once, of 3; wires or joints standing out | record only | |
| TH-V1 (b) | Step 1.5: pull to lift each of the five lids (N, or kg on a scale) | 15 N, 1.5 kg, or less each | |
| TH-F4 | Step 1.6: the unglued sensor lies flat after a lid is lifted | 10 of 10 | |
| TH-F5 | Step 1.7: the lift tower's lid against the first lid, front, middle, back (mm, and which is lower); clicks in five passes | at most 1.1 mm either way; only the cart's own click, 5 of 5 | |
| TH-V1 (c) | Step 1.8: carried, and tipped 15° each way | no cover and no tray moves | |
| TH-F6 | Step 2.1: the rail with both struts off, ten minutes; both bins out and in; time taken | the rail stays, touching nothing; no other piece comes off | |
| TH-F7 | Step 2.2: each reach, yes or no | yes in all seven rows with a dot | |
| TH-F8 | Step 2.3: each motor moves smoothly at the check's current; which turned the other way | 3 of 3; the direction is record only | |
| TH-F9 | Step 2.4: `cover_loop` with each cover raised 15 mm, and closed | `PRESSED` 8 of 8; `RELEASED` with all closed | |
| TH-F10 | Step 2.5: the lift's switch over the first pocket column, bottom level, by hand | clicks before the coupler stiffens, 3 of 3 | |
| TH-F11 | Step 3.1: half out of the tower: time until it gave up (s); the bin; the manual's six steps | at most 40 s; bin in place and whole; Idle with the manual only | |
| TH-F18 | Step 3.7: the machine's own screen: picture; taps that landed, of 11; one touch wakes it, of 5; app shown after a start, of 5 | upright, whole panel, no arrow and no text; 11 of 11; 5 of 5; 5 of 5 | |
| — | Step 3.7: a glow when dark; seconds from the plug to **Starting up** and to the app, five times; `MemAvailable` with the app open (kB), and the Pi's size | record only | |
| TH-F12 | Step 3.2: the wall's calibration (min); its number of columns | finishes; 20 min or less at up to three columns, 26 at four | |
| TH-P16 | Step 3.3 (a): each level's `dz` (mm) | under 0.9 mm: a held card may hang 1.5 mm; otherwise 1.2 mm | |
| TH-F13 | Step 3.3 (b): the largest `dx` and `dy`, their pockets, the averages (mm) | within ±2.3 mm and ±1.9 mm | |
| TH-F19 | Step 3.8 (a): the lens position `found`, `expected` and `apart` (dioptres); B-001's best; level 1's `dz`; after a second calibration with 2 s, `found` again | `apart` within ±0.10 | |
| — | Step 3.8 (a): minutes the camera's calibration took | record only; about 2 expected | |
| — | Step 3.8 (b): what room light changes in the empty station's picture, and what changes without it (levels of 255); with paper over the window, if tried | record only; at most 3, and under 1, expected `[assumed]` | |
| TH-F14 | Step 3.4: 110 round trips with the pump on: answers, `track_slips` before and after, fuse, holder | 220 ok; no new slip; fuse whole; the holder can be touched | |
| — | Step 3.4: the same at 1,500 mm/s², 20 round trips | record only | |
| TH-F15 | Step 3.5: the 24 V pulled with a card in the air | the card falls; the machine finds it or asks | |
| TH-F16 | Step 3.6: cards in the export, cards right in Moxfield | all, set and number included | |
| TH-S1 | Step 4.1: minutes of each filing run; stops | each 30 min or less; at most 1 stop in the three | |
| TH-S2 | Step 4.1: of 300: wrong and given as certain; not recognised; asked for the printing | at most 1; at most 15; the last is record only | |
| TH-S5 | Step 4.2: hours for the deck; moves; cards not delivered and named | within 10 h; every one named | |
| TH-S3 | Step 4.3: cards in a wrong place, in a pocket not doubted | 0 | |
| TH-S4 | Step 4.3: stops that needed a person, in about 3,000 moves | 3 or fewer | |
| — | Step 4.3: how far `track_slips` rose in about 3,000 moves; for each, the steps lost and what held the cart | record only: none in 3,000 means fewer than about 1 in 1,000 `[derived]`, and then `fw` may stop the look between (`look_every: 0`, ADR-0027 Amendment 6) and `app` home less often | |
| TH-F17 | Step 4.4: bridge, root block and the screws with thread locker after 3,000 moves | nothing turned, no gap | |

## Results (Tyler fills in)

Date, numbers, photos if useful, anything that surprised you.
