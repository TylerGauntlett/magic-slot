; One of everything the service may send (ICD-03), in an order the firmware accepts.
; File a card from pocket 17 (bottom level) to pocket 24 (top level) by way of the photo station,
; then calibration (offsets, a level's height, touches at nominal centres), a repeated touch, a tray release and park.
; First the setup guide's three small moves before any HOME (CHECK_MOTOR, T-0448).
; Batch mode has no wall-end switch, so the wall is never measured: every pocket here is on the two-column starter (T-0223).
CHECK_MOTOR AXIS=X
CHECK_MOTOR AXIS=Y
CHECK_MOTOR AXIS=Z
HOME
GOTO_POCKET POCKET=17
TOUCH
GRIP
LIFT
GOTO_STATION
LIGHTS ON=1
LIGHTS ON=0
GOTO_POCKET POCKET=24
TOUCH EXPECT=-30
RELEASE
LIFT
SET_POCKET_OFFSET POCKET=21 DX=0.4 DY=-0.25
SET_LEVEL_OFFSET LEVEL=1 DZ=0.3
SET_LEVEL_OFFSET LEVEL=0 DZ=-0.4
CAL_TOUCH POCKET=23 DX=-36 DY=0
CAL_TOUCH POCKET=23 DX=0 DY=0
CAL_TOUCH POCKET=23 DX=27.2 DY=0
CAL_TOUCH POCKET=23 DX=0 DY=-39.9
CAL_TOUCH POCKET=14 DX=0 DY=39.9
GOTO_POCKET POCKET=21
TOUCH SAMPLES=3
TOUCH
LIFT
TRAY_RELEASE POCKET=10
GOTO_POCKET POCKET=2
PARK
M400
