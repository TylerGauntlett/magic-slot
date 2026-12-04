# twin — the machine, simulated

A Python model of the MVP card wall (task T-0041, ADR-0007 "Machine twin"): 36 pockets as ordered stacks,
one picker with a suction cup, a contact switch and a vacuum sensor. You send it motion commands; it keeps
track of where every card really is, and it can make three things go wrong on purpose.

It answers "given this fault, does the software notice and does the catalog stay right?".
It does **not** answer "how often will the fault happen?": that is contact physics, and only bench test B-002 can say.

Standard library only. Run the tests from the repository root:

```
python3 -m pytest simulation/twin
```

| File | What |
| --- | --- |
| `params.py` | Every number, each with its evidence tag. Bench results go here. |
| `twin.py` | The model: pockets, picker, motion commands, signals, fault injection |
| `catalog.py` | Builds an ICD-05 catalog from the ICD's own text and compares it with the twin (`diff`) |
| `controller.py` | A reference controller: sequences picks, writes the catalog, applies the checks |
| `soak.py` | A long run with faults on; prints the table used in the finding |
| `test_twin.py`, `test_controller.py` | 42 tests |

## Commands

The names follow the macros proposed in finding T-0015. ICD-03 does not exist yet; when it does, it wins.

| Command | Effect |
| --- | --- |
| `home()` | Required before anything else |
| `goto_pocket(pocket_id)` | Travel to the safe height above a pocket |
| `touch()` | Lower until the contact switch triggers; returns the height in mm above the pocket floor |
| `grip()` | Pump on, cup connected to it |
| `lift()` | Raise to the safe height. With the pump on and the cup on a stack, this is the pick |
| `release()` | Vent the cup. Lowered: the card stays on the stack. In the air: it falls |
| `park()` | Leave the wall |

One pick: `goto_pocket, touch, grip, lift`. One place: `goto_pocket, touch, release, lift`.
A refused command raises `MotionError` with a fixed code: `E_NOT_HOMED`, `E_HEAD_DOWN`, `E_NOT_AT_POCKET`, `E_UNKNOWN_POCKET`.

## Signals and ground truth

A real controller has only the first column. Tests may read the second to judge it.

| Signals (use in software under test) | Ground truth (tests only) |
| --- | --- |
| `touch()` height, `vacuum_kpa()` / `vacuum_ok()`, `visible_printing()`, `MotionError` | `stacks()`, `printings()`, `held`, `lost`, `pockets[n].lodged`, `events`, `count()` |

`stacks()` returns the same shape as ICD-05's `replay()`: `{pocket_id: [ids, bottom first]}`.

## Faults

| Fault | What happens in the twin | What a controller can see |
| --- | --- | --- |
| `missed` | The cup comes up empty; the card stays | No vacuum after the lift |
| `double` | Two cards come up together and are placed together, in order | Nothing at the cup: vacuum reads the same. The source reads one card low at its next touch; the destination reads one card high when the pair is set down; the camera sees the lower card |
| `jam` | The card lodges in the pocket mouth. Also happens when the pocket is full, the head is off by more than the lead-in, or a card is released in the air | The switch triggers at mouth height (56.5 mm) instead of stack height. Nothing can be picked there until `clear_jam()` |

Set rates in `Params(faults=FaultRates(missed=…, double=…, jam=…), seed=…)`; the default is a faultless machine.
`twin.force_next("double")` makes the next opportunity happen, for exact tests. `twin.clear_jam(pocket_id, "top" | "out")` is the person fixing it.

## Example

```python
import params as P
from twin import Twin
from controller import Controller
import catalog

twin = Twin(params=P.Params(faults=P.ASSUMED_RATES, seed=1))
twin.load(1, ["printing-a", "printing-b", "printing-c"])   # a person puts three cards in the input pocket
c = Controller(twin)
c.intake(6); c.intake(6); c.intake(7)
print(catalog.diff(twin, c.db))    # {} when the catalog matches the machine
print(c.suspect)                   # pockets the controller no longer trusts
```

## Limits

- Time is a flat 12 s per pick-and-place [assumed], charged half per travel. No distances, no acceleration.
- The camera never misreads. Recognition errors belong to the synthetic camera (T-0042).
- Touch noise is Gaussian with a made-up width; card thickness does not vary; stacks do not compress.
- No power loss, no dropped card in transit, no lift back-drive. Proposed as next tasks in the finding.
- `controller.py` is a test driver, not the service. The real pick-and-place state machine belongs to `app`.
