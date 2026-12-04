; One pick-like sequence: home, travel, pump on, touch down, valve, lift, everything off.
G28
G90
G1 X330 Y100 Z50 F6000
SET_PIN PIN=pump VALUE=1
PROBE
G1 Z50 F1200
G1 X10 Y10 F6000
SET_PIN PIN=valve VALUE=1
G4 P200
SET_PIN PIN=valve VALUE=0
SET_PIN PIN=pump VALUE=0
M400
