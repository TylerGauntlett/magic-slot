; One of everything the service may send (ICD-03), in an order the firmware accepts.
; File a card from pocket 14 (bottom level) to pocket 33 (top level) by way of the photo station,
; then calibration (offsets, a level's height, touches at nominal centres), a repeated touch, a tray release and park.
HOME
GOTO_POCKET POCKET=14
TOUCH
GRIP
LIFT
GOTO_STATION
LIGHTS ON=1
LIGHTS ON=0
GOTO_POCKET POCKET=33
TOUCH EXPECT=-30
RELEASE
LIFT
SET_POCKET_OFFSET POCKET=36 DX=0.4 DY=-0.25
SET_LEVEL_OFFSET LEVEL=1 DZ=0.3
SET_LEVEL_OFFSET LEVEL=0 DZ=-0.4
CAL_TOUCH POCKET=32 DX=-36 DY=0
CAL_TOUCH POCKET=32 DX=0 DY=0
CAL_TOUCH POCKET=32 DX=27.2 DY=0
CAL_TOUCH POCKET=32 DX=0 DY=-39.9
CAL_TOUCH POCKET=5 DX=0 DY=39.9
GOTO_POCKET POCKET=36
TOUCH SAMPLES=3
TOUCH
LIFT
TRAY_RELEASE POCKET=28
GOTO_POCKET POCKET=1
PARK
M400
