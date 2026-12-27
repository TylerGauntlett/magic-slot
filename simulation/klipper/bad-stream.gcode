; A deliberately bad command stream (T-0175). `replay.py --self-test` replays it and passes only if it is failed for
; exactly what each `; expect:` line lists, so the end-to-end replay is shown to catch each kind of problem.
; expect: 1 klipper
; expect: 2 refused
; expect: 1 disagree
; expect: 1 text
; expect: 1 parameter
; expect: 2 command
; expect: 1 range
; expect: 1 clock
; klipper: an error outside any command (a replay macro run before anything is homed)
_SIM_TRIP Z=0 TOUCH_Z=0
_SIM_STEP N=1 TWIN=ok
HOME
; refused: the twin carried it out, Klipper refuses it (there is no pocket 99)
_SIM_STEP N=2 TWIN=ok
GOTO_POCKET POCKET=99
; disagree: the twin refused it, Klipper carries it out
_SIM_STEP N=3 TWIN=E_NOT_AT_POCKET
GOTO_POCKET POCKET=14
; parameter: Klipper's macros ignore a parameter they do not read; replay.py does not
_SIM_STEP N=4 TWIN=ok
TOUCH SPEED=50
_SIM_STEP N=5 TWIN=ok
LIFT
; command: a real Klipper command, accepted by Klipper, that is not one of the firmware's (ICD-03 section 1)
_SIM_STEP N=6 TWIN=ok
FORCE_MOVE STEPPER=stepper_x DISTANCE=1 VELOCITY=10
; command and range: raw G-code, and a move past the end of the track
_SIM_STEP N=7 TWIN=ok
G1 X9999 F6000
; no problem: both refuse with the same name and the same text (bare: machine.cfg says nothing after it)
_SIM_STEP N=8 TWIN=E_UNKNOWN_POCKET ; text:
GOTO_POCKET POCKET=99
; text: the same name, another text (the twin used to add the id; T-0264)
_SIM_STEP N=9 TWIN=E_UNKNOWN_POCKET ; text: 99
GOTO_POCKET POCKET=99
; clock: a MEASURE_WALL whose planned time is not what Klipper planned (the striker as at two columns, T-0229)
_SIM_STRIKER X=438.45
_SIM_CLOCK
_SIM_STEP N=10 TWIN=ok
MEASURE_WALL
_SIM_CLOCK PLANNED=1 MOVES=1
; refused: the idle timeout with nothing held switches the motors off, so the check of a held card must fail (T-0397)
_SIM_STEP N=11 TWIN=ok
HOME
_SIM_IDLE
_SIM_STILL_ON
