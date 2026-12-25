# ADR-0008: Hardware adapters and the Pi parity check

Status: Proposed (T-0043, run R-20261205-1836-worker; Amendment 1, T-0220, 2026-12-25: brought up to the code) · Lanes affected: app, vision, fw, elec, sim, qa
Tier: incremental. Nothing here changes what the machine looks like, costs or does; it fixes where the service meets
the hardware, so the same service runs on a laptop, in an agent session, in CI and on the Pi.

## Context

ADR-0007 decided that the service runs natively behind hardware adapters (camera, motion) and that an arm64 build is
tested in CI, with no full Pi emulation. Since then the service has been written against the twin directly:
`software/service/pickplace.py` takes a `Twin`, wraps it in `motion.Link` (T-0149) and reads eight of its members
(`home`, `goto_pocket`, `touch`, `lift`, `release`, `homed`, `last_probe_z`, `tray_seated`) plus `pockets` and, for
the photo, `visible_printing()`. That works in every simulated place, but nothing says which of those members a real
Pi must supply, in what shape, or from where. This ADR writes that boundary down for `app`, `vision` and `fw` to
implement, and adds the CI job that runs the Pi-side code on the Pi's own operating system and processor family.

Two facts shape it:

- The Pi runs **Raspberry Pi OS Lite (64-bit) of 2026-12-05, Debian 13 "trixie"**, pinned in
  `release/firmware/versions.env` by T-0117 `[verified: https://raspberrypi.com/software/operating-systems,
  2026-12-05, finding T-0117]`. The Pi-side Python therefore runs on trixie's packages, not on what pip gives CI.
- **GitHub gives public repositories arm64 runners at no cost** (`ubuntu-24.04-arm`) `[verified:
  https://github.blog/changelog/2025-08-07-arm64-hosted-runners-for-public-repositories-are-now-generally-available/,
  2026-12-05]`, and this repository is public `[verified: GitHub API repos/TylerGauntlett/magic-slot, 2026-12-05]`.
  So the parity job runs natively on arm64, not under QEMU emulation as ADR-0007 assumed.

## Decision

### 1. Four ports, one composition point

The service talks to hardware through four ports and nothing else. Each port has one simulated implementation
(what runs everywhere today) and one real one (what runs on the Pi). Everything above the ports (state machine,
catalog, planner, recognition, web API) is the same code on every host.

| Port | Contract it carries | Simulated (laptop, agent session, CI) | Real (Pi) | Owner of the real one |
| --- | --- | --- | --- | --- |
| `Motion` | ICD-03: its named commands (fourteen; eleven when this was written), `homed`, `last_probe_z` and the other reads of its section 2 | The twin (`simulation/twin`), behind `motion.Link` | `MoonrakerMotion`: JSON-RPC over Moonraker's Unix socket (`software/service/moonraker.py`) | `app` (client), `fw` (what it calls) |
| `Vision` | ICD-06 section 2: one call, picture in, identification out | `OracleVision` (reads the twin's held card: fast, exact) or `TwinCamera` + real recognition (slower, realistic) | `Picamera2Camera` + real recognition | `vision` |
| `Inputs` | ICD-02: what the Pi reads itself: one seated switch per tray and the vacuum sensor (the cover loop goes to the control board: ICD-03) | The twin's trays and vacuum | `PiInputs`: gpiozero and I2C on the pins ICD-02 names | `elec` (pins), `app` (code) |
| `Clock` | Monotonic time, sleep, wall time for the journal | The twin's simulated clock | The system clock | `app` |

One function builds them, `hardware.build(kind)`, with `kind` from one setting, `MAGIC_SLOT_HARDWARE`, values
`twin` or `pi`. **There is no default: without one the program refuses to start** *[2026-12-25, T-0220: was "`twin` (default)"; a
simulated machine on a Pi would look like a working one, call C-1615, T-0341]*. Real adapters import their libraries (`picamera2`, `gpiozero`, the socket client) **inside
that function**, so a laptop or CI never needs them installed. The machine's layout (`pockets`: ids, roles, floors)
is **not** a port: it is data from ICD-01 and the firmware config, loaded the same way on every host. Today the
service reads it from the twin (`twin.pockets`); it moves to a layout file the twin also reads (proposed task).
*[2026-12-25, T-0220: moved. The file is `docs/interfaces/ICD-01-wall.json`; `hardware.drawn_wall` and the twin read it (T-0386).]*

### 2. The port definitions

Written as Python `typing.Protocol` classes. Implementations need not inherit from them; a test checks each
implementation has every member (proposed task, `app`).

*[2026-12-25, T-0220: read the block below as the shape first decided. The code has no `Protocol` classes; the contract is the ICD named
in section 1's table, and Amendment 1 lists where the code differs.]*

```python
class MotionError(Exception):        # the firmware answered with an error; .message is Klipper's text (ICD-03 §3)
class LinkError(MotionError):        # no answer: timeout, socket closed, anything not the firmware's reply (T-0149)

class Motion(Protocol):
    # ICD-03 section 1, one method per named command. Each returns when the firmware reports the command finished,
    # or raises MotionError (an ICD-03 §3 answer) or LinkError (no answer within the per-command timeout).
    def home(self) -> None: ...
    def park(self) -> None: ...
    def goto_pocket(self, pocket_id: int) -> None: ...
    def goto_station(self) -> None: ...
    def touch(self, samples: int = 1, expect: float | None = None) -> None: ...
    def grip(self) -> None: ...
    def release(self) -> None: ...
    def lift(self) -> None: ...
    def lights(self, on: bool) -> None: ...
    def set_pocket_offset(self, pocket_id: int, dx: float, dy: float) -> None: ...
    def tray_release(self, pocket_id: int) -> None: ...
    # ICD-03 section 2: status read after a command, never a command itself.
    @property
    def homed(self) -> bool: ...                 # all three axes homed and the motors on
    @property
    def last_probe_z(self) -> float | None: ...  # _CC.touch_z, Z_motion (0 at the home switch, negative below)

class Identification(TypedDict):     # ICD-06 section 2, field for field
    outcome: str; id: str | None; name: str | None; set: str | None; collector_number: str | None
    confident: bool; confidence: float; reason: str; candidates: list[dict]; hash_distance: float; seconds: float

class Vision(Protocol):
    def identify(self) -> Identification: ...    # takes the picture itself; a failed capture raises `recog.CaptureError`
                                                 # and nothing else does (ICD-06 "When it fails"; corrected in review of T-0396)

class Camera(Protocol):                          # the half of Vision that differs between hosts; as merged in
    def capture(self) -> "Frame": ...            # simulation/camera/camera.py (T-0042): Frame.image is H x W x 3 uint8 BGR, the
                                                 # full sensor frame (ICD-06 §1); Frame.truth is for tests only. Real class: Picamera2Camera (software/service/pi_camera.py, T-0396)

class Inputs(Protocol):
    def trays_seated(self) -> bool: ...          # ICD-02: ONE line, the three tray switches in series (see §3)
    def vacuum_kpa(self) -> float: ...           # ICD-02: the MPRLS on I2C bus 1, read by the service, not Klipper
    def vacuum_ok(self) -> bool: ...             # vacuum_kpa() against the service's threshold (qa's TH- mark)

class Clock(Protocol):
    def monotonic(self) -> float: ...
    def sleep(self, seconds: float) -> None: ...
    def now(self) -> str: ...                    # ISO 8601 UTC, for the journal and ICD-05 timestamps
```

`Vision` on every host is `identify(camera.capture())` with the same recognition code; only `Camera` differs.
`OracleVision` skips both and reports the held card as `exact`; it is for the state machine's tests, where hundreds
of cycles must run in seconds. The end-to-end suite (T-0045) runs at least one scenario through `TwinCamera`
and real recognition so the composed path is exercised too.

### 3. What each real adapter does

- **`MoonrakerMotion`.** Connects to `~/printer_data/comms/moonraker.sock`; each request is UTF-8 JSON-RPC
  terminated by ETX (`0x03`) `[verified: https://moonraker.readthedocs.io/en/latest/external_api/introduction/,
  2026-12-05]`. A command is `printer.gcode.script` with the macro line (`TOUCH SAMPLES=3 EXPECT=-61.20`), which
  returns when the command has finished or failed (ICD-03). The status reads are one `printer.objects.query` of
  `toolhead` (homed axes, motor state) and `gcode_macro _CC` (`touch_z`). The vacuum is not read here (below). A JSON-RPC
  error becomes `MotionError` with the error's message as `.message`, so `motion.classify` reads it unchanged. No
  reply within 30 s `[assumed, STATE_MACHINE.md section 4]` (`HOME` 60 s, `MEASURE_WALL` 150 s, a status read 10 s: ICD-03 section 3,
  `motion.timeout_s`; *[2026-12-25, T-0220: was 30 s for all]*), a closed socket or a malformed reply becomes `LinkError`.
  It never sends raw G-code (ICD-03).
- **`Picamera2Camera`.** `python3-picamera2` from apt, installed by the install script with
  `--no-install-recommends`: it is preinstalled on the desktop image but **not on Lite**, and the maintainers
  recommend apt over pip so picamera2 and libcamera match `[verified:
  https://raw.githubusercontent.com/raspberrypi/picamera2/main/README.md, 2026-12-05]`. One still configuration at
  full resolution, autofocus off, the lens position fixed at the calibrated value (ICD-06 §1), exposure and gain
  fixed after calibration so every photo is lit the same way. Lights are switched by `Motion.lights` (ICD-03), not
  by the camera.
- **`PiInputs`, vacuum.** The MPRLS sensor (S-010) on I2C bus 1, address 0x18, is "read by the service, not by
  Klipper" (ICD-02 section 2). So the vacuum reading belongs to `Inputs`, not `Motion`, although `motion.py` today
  lists `vacuum_ok` among the Moonraker queries (`LINKED`); `app` moves it when it writes the ports. Read with
  `smbus2` from apt `[assumed]`; the sensor's command bytes and conversion come from its datasheet, which this ADR
  did not read `[assumed]`. A failed I2C read raises `InputError`, which the state machine treats like a lost
  vacuum: the card may not be held, so it stops in `FAULT` rather than guess.
- **`PiInputs`, trays.** gpiozero (`python3-gpiozero` from apt `[assumed]`), GPIO 17 with the Pi's pull-up, low = all
  trays seated (ICD-02). Edges are delivered as events to the state machine's `tray_opened`/`tray_closed`; the level
  is also read before every cycle, as the service does now.

  **The wire gives one bit, the service expects three.** ICD-02 puts the three tray switches in series on one GPIO,
  so the Pi can tell "all seated" from "at least one open" but not which tray is open. The service tracks each tray
  (`tray_seated(pocket)`, `trays_open`, and it forgets the stack height of the tray it thinks was opened). Decision:
  **the port carries what the wire carries, one bit**; when it reads open, the service treats all three tray pockets
  as opened (all three stack heights forgotten, re-touched on next use). That costs three extra touches after a tray
  is pulled, about 3 × 3 s `[assumed]`, and loses nothing. The alternative, three GPIOs (two more wires to free pins),
  is `elec`'s to choose; if it does, the port grows to `tray_seated(pocket_id)` and the service needs no other change.
  The twin follows the wire: its adapter answers the AND of its three trays (proposed task).

  *[2026-12-23, T-0371: superseded. `elec` chose the alternative (ICD-02 section 3, T-0071; ADR-0016 Amendment 4 D3): one
  switch per tray, each on its own input, GPIO 17, 27 and 22 for trays 10, 11 and 12, low = seated. So the port is
  `tray_seated(pocket_id)`, as the twin and the service have it, and not section 2's `trays_seated()`; a tray that opens
  loses its own stack height only.]*
  *[2026-12-24, T-0395: written, `software/service/pi_inputs.py`. Three differences from the two items above. The bus is read through
  `/dev/i2c-1` with no library, so `smbus2` is not needed. The switches are looked at 100 times a second instead of waited on for edges, and
  `tray_pulls(pocket)` counts how often a tray came out, so a tray pulled and put back is not missed. "Held" is a pressure under the air's,
  which is measured with the pump off before every `GRIP`, because the sensor is an absolute one. `InputError` is `InputFailed`.]*
- **`Clock`.** `time.monotonic`, `time.sleep`, `datetime.now(timezone.utc)`.

### 4. Pi parity check in CI

`.github/workflows/sim-pi-parity.yml` runs `simulation/pi/parity.sh` on an **`ubuntu-24.04-arm` runner inside a
`debian:trixie` container**, with Python and every library installed **from trixie's apt** (`python3-pytest`,
`python3-numpy`, `python3-opencv`, `python3-pil`, `tesseract-ocr`), never from pip, because that is how the install
script will put them on the Pi. It prints the platform facts, runs the four Pi-side suites (service, twin,
recognition, synthetic camera) and times recognition on 20 stand-in photos. It runs on any change to those folders.

First run, on this branch `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47555002798,
2026-12-05]`:

| | arm64, Debian 13 trixie (apt) | x86-64 CI and agent session (pip) |
| --- | --- | --- |
| Python | 3.13.5 | 3.13 |
| SQLite | 3.46.1 | 3.53.1 (session) |
| numpy, OpenCV, Pillow | 2.2.4, 4.10.0, 11.1.0 | 2.5.3, 5.0.0, 13.0.0 (session) |
| tesseract | 5.5.0 | 5.3.4 (session) |
| Service | 110 passed | 110 passed |
| Twin | 328 passed, 2 expected failures | the same |
| Recognition, camera | 17 and 17 passed | the same |
| Stand-in photos identified exactly | 18 of 20 | 19 of 20 (session) |
| Recognition per photo, median | 0.145 s **on the runner** | 0.125 s (session) |

The job took about one minute of runner time. The 18-against-19 difference is the same seed through different
OpenCV, numpy and tesseract versions: small, on 20 stand-ins, but it is why recognition's accuracy figures must be
re-measured on the Pi's library versions, not only pip's (proposed task, `vision`).

The "trivial service" the task asked for became the real one: the service is standard library plus pytest, so the
real suite costs no more than a stand-in and proves more.

### 5. What stays untested until a real Pi

The parity job proves the code runs on arm64 trixie with trixie's libraries. It does not prove any of these; each is
checked first on the bench (B-001 for the camera; a Pi bring-up check, proposed for `qa`):

| Untested | Why CI cannot | Where it gets tested |
| --- | --- | --- |
| Camera driver: Camera Module 3 detected on the CSI cable, picamera2 and libcamera from the Raspberry Pi apt repository, fixed focus and exposure | No camera, no Raspberry Pi repository in a Debian container | B-001 |
| GPIO and I2C: pull-up, switch bounce, gpiozero's backend on trixie, the MPRLS answering at 0x18 | No header, no sensor | Bring-up check; B-002 |
| USB serial to the controller board: `/dev/serial/by-id/…`, Klipper's host reaching the MCU, permissions | No board | B-002 |
| Moonraker on the Pi: the socket's path and owner, the service's user may open it, a real reply's error text | *[2026-12-25, T-0220: half closed.]* `MoonrakerMotion` is written and runs in CI against the real Moonraker and Klipper with a simulated board (workflow `service moonraker`, T-0353), so the socket and the error texts are tested. A real board and the Pi's own USB are not | B-002 |
| Speed: recognition on a Pi 4 (Cortex-A72) with tesseract started per card | GitHub's arm64 runner is a different, faster core `[assumed]`; 0.145 s there says nothing about the Pi | B-001 records seconds per photo |
| Memory: the screen's full-screen browser (ADR-0025) beside recognition on the 2 GB Pi (S-001) | No display stack in CI | Bring-up check |
| Packages that the Raspberry Pi repository overrides from Debian's | The parity container has Debian's repository only | *[2026-12-25, T-0220: done.]* `fw-pi-install` and `service install` run on the pinned Pi OS image's own files (T-0213, T-0354) |
| SQLite on a microSD card across a power cut | No power cut in CI; the twin's `power_loss()` tests the journal logic, not the card | B-002 power-cut step |
| Heat: throttling during a long first pull | — | Soak on the bench |

## Consequences

- `app` writes `software/service/hardware.py` (the ports, `build(kind)`, `OracleVision`, the twin adapters) and
  moves `pickplace.Machine` from `Machine(twin)` to `Machine(hw)`. The tests keep building it on the twin, so every existing test
  keeps working (the program itself has no default: section 1); `motion.Link` becomes the twin adapter's wrapper and `MoonrakerMotion` raises the same errors.
- `vision` owns `Camera`, `Picamera2Camera` and the `identify` wrapper, which raises only for a failed capture (ICD-06).
- `fw` keeps ICD-03 as the contract; the Moonraker client reads `_CC` and `toolhead` by the names in
  `machine.cfg`, so a renamed variable there is a breaking change for `app`.
- `elec` decided: one input per tray (ICD-02 section 3; the marks in section 3 above).
- `sim`: `sim-pi-parity` joins the checks; it should become a required check once it has run green on `main` (the
  synthesizer's call). It does not replace the x86 jobs, which stay the fast path.
- Pinning: the container is `debian:trixie`, which moves with trixie's point releases, as the Pi's apt does. If a
  point release breaks a suite, that is exactly what the check is for.

## Amendment 1 (T-0220, R-20261225-1210-worker-T-0220, 2026-12-25): what was built

No decision changes: the service still meets the hardware at one place, everything above it is the same code on every host, and the
ICDs are the contract. Three reviews found sentences here that the code had overtaken (T-0341, T-0353, T-0387). They are corrected in
place with dated marks; this is the list, and the differences in section 2's sketch `[measured: read in software/service/, 2026-12-25]`.

| This ADR said | As built | Where |
| --- | --- | --- |
| `MAGIC_SLOT_HARDWARE` defaults to `twin` | No default; the program refuses to start without `twin` or `pi`. The installed unit sets `pi` | `serve.py`; `release/software/card-catalog.service` |
| Eleven commands | Fourteen: `CAL_TOUCH`, `SET_LEVEL_OFFSET` and `MEASURE_WALL` came later. ICD-03 section 1 is the list; do not count them here | ICD-03 |
| `MoonrakerMotion` not written | Written (T-0353) and run against the real Moonraker and Klipper in CI | `moonraker.py`; workflow `service moonraker` |
| 30 s for every command | `HOME` 60 s, `MEASURE_WALL` 150 s, a status read 10 s, every other command 30 s | `motion.timeout_s`; ICD-03 section 3 |
| One wire and one bit for all trays, `trays_seated()` | One input per tray, `tray_seated(pocket_id)`, and `tray_pulls(pocket_id)`; a tray that opens loses its own height only | ICD-02 section 3; `pi_inputs.py` |
| `Inputs` is a port beside `Motion` | `PiInputs` is given to `MoonrakerMotion`, which passes its reads on; they never go through Moonraker | `hardware._pi` |
| A `Clock` port, `Protocol` classes and `OracleVision` | None of the three exists. `hardware.build` returns one `Hardware` record: motion, camera, camera settings, `pause`, `close` | `hardware.py` |
| `Identification.candidates` is a list of dicts | A list of bare Scryfall ids, best guess first | ICD-06 section 2 |

None of this has run on a real Pi yet, so section 5's other rows stand.
