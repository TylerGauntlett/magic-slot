#!/usr/bin/env python3
"""What a person can touch and see in the bases of the closed machine (T-0300).

    python3 lanes/elec/scripts/base_access.py    print the figures; exit 1 if ICD-02 section 7's verdicts no longer follow

The covers that come off by hand (ADR-0018) open two ways down into the bases: a back cover, over the corridor behind the
bins, and the lift tower's lid, over the tower. This reads the seats from `cad/parts/bin_shell.py` and gives, for each
plug, how far fingertips must go past the last opening a hand fits through, and, for each light, whether a straight line
gets to it. The retriever is taken as rolled out of the way (to the second bin column).

Not covered: whether a grip that far in is good enough, and any wire lying in the way. Those stay `[assumed]`.
Frame: the bin frame of ICD-01. `check_icd02.py` holds ICD-02 to these figures.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cover_sensor as CS  # noqa: E402
import pi_reach as PR  # noqa: E402

B = CS.read_bin_shell(("BASE_H", "SHELL", "D", "Y_BACK", "TOWER", "NZ", "H", "TROUGH_Y0", "TRACK_Y", "TRACK_Z0", "RAIL", "PORT",
                       "LOOP_LANES_Y", "LOOP_TOP", "DECK_TOP", "DECK_RIB_H", "PI_HOLES", "PI_STANDOFF", "SENSOR_C", "BOARD_AT",
                       "BOARD_UNDER"))
FINGER = 70.0                 # mm fingertips reach past an opening the hand itself does not pass [assumed: an adult's fingers are 70 to 80]
BOARD_W, BOARD_T = 70.25, 1.6 # mm the control board's depth [verified: ICD-02 section 7]; its thickness [assumed]
Z = lambda z_base: z_base - B["BASE_H"]                                   # noqa: E731  base frame to bin frame
PI_X0, PI_Y0 = B["PI_HOLES"][0][0] - 3.5, B["PI_HOLES"][0][1] - 3.5       # 17.5, 70: the card end, the USB-C edge
PI_X1, PI_Y1 = PI_X0 + PR.BOARD[0], PI_Y0 + PR.BOARD[1]
PI_UNDER = Z(B["DECK_TOP"] + B["PI_STANDOFF"][1])                         # -44
PI_FACE = PI_UNDER + PR.PCB_T                                             # -42.5
BOARD_FACE = Z(B["SHELL"] + B["BOARD_UNDER"]) + BOARD_T                   # -58.4
RAIL_Y = (B["TRACK_Y"] - B["RAIL"] / 2, B["TRACK_Y"] + B["RAIL"] / 2)     # 155, 175
RAIL_Z = (Z(B["TRACK_Z0"]), Z(B["TRACK_Z0"]) + B["RAIL"])                 # -31, -11
WALL = B["SHELL"]                                                        # each base's facing wall, either side of x = 0


def pin_x(pin):
    """x of a pin of the Pi's 2 x 20 header: 29 mm from the first hole to its middle, 2.54 mm pitch [verified: Pi 4 drawing, pi_reach.py]."""
    return PI_X0 + 3.5 + 29.0 + ((pin - 1) // 2 - 9.5) * 2.54


# --- touch: from the tower, through the facing walls (outer face at x = -3), and from behind, past the bins' rear edge --------------
def from_tower():
    """{thing: mm past the tower's side of the wall}"""
    return {"the microSD card": PI_X0 - 2.0 + WALL,                       # it stands about 2 mm out of the Pi's end [assumed]
            "the power plug": PI_X0 + 11.2 + WALL,                        # USB-C, 11.2 mm from the card end [verified: Pi 4 drawing]
            "header pin 15": pin_x(15) + WALL, "header pin 25": pin_x(25) + WALL,
            "the sensor's own plug": B["SENSOR_C"][0] - 12.7 + WALL, "the Pi's USB sockets": PI_X1 + WALL}


def from_behind():
    """{thing: mm forward of the bins' rear edge}, below which the hand would have to turn"""
    return {"the header": B["D"] - (PI_Y1 - 3.5), "the Pi's USB sockets": B["D"] - (PI_Y0 + 45.75),       # the Ethernet socket's middle, the nearest of the three
            "the control board": B["D"] - (B["BOARD_AT"][1] + BOARD_W)}


def card_window():
    """(mm of wall opening over the loop's notch at the card, mm the opening's top stands over the card)"""
    y = PI_Y0 + PR.BOARD[1] / 2                                           # the slot is in the middle of the Pi's end [assumed]
    top = Z(B["LOOP_TOP"] + y - B["LOOP_LANES_Y"][0])                     # the notch rises at 45 degrees
    return top - Z(B["SHELL"]), top - PI_UNDER


# --- sight: straight lines in one plane; the parts that stop them are the same at every x (behind) or are the wall itself (tower) ---
def seen_from_behind(y):
    """The lowest z a line gets to at depth y, over the back wall, under the bins' rear edge and over the track rail."""
    slope = (0.0 - RAIL_Z[1]) / (B["D"] - RAIL_Y[0])
    return -slope * (B["D"] - y)


def under_rail_clears_rib():
    """Can a line pass over the base's back wall, under the track rail and still over the deck's rear rib?"""
    slope = (0.0 - RAIL_Z[0]) / (B["Y_BACK"] - RAIL_Y[1])                 # the flattest line that gets under the rail
    return RAIL_Z[0] - slope * (RAIL_Y[1] - B["TROUGH_Y0"]) > Z(B["DECK_TOP"] + B["DECK_RIB_H"])


def tower_slope(z_eye, x_eye):
    """z that a line from (x_eye, z_eye), just under the cable window's top edge, has come down to at the Pi's end."""
    top = Z(B["PORT"][3])
    return top - (z_eye - top) / (-WALL - x_eye) * (PI_X0 + WALL)


def camera_height(x_eye):
    """Highest z a phone's lens can have at x_eye in the tower and still see the lights at the Pi's end (1.5 mm in [assumed])."""
    top = Z(B["PORT"][3])
    return top + (top - PI_FACE) / (PI_X0 + 1.5 + WALL) * (-WALL - x_eye)


LID = B["NZ"] * B["H"]                                                    # 200: the lid's underside
MID = -B["TOWER"] / 2


def verdicts():
    """[(what ICD-02 section 7 says, does it follow)]"""
    t, b = from_tower(), from_behind()
    return [("the microSD card, the power plug and the header's pins to 25 are in reach from the tower",
             all(t[k] <= FINGER for k in ("the microSD card", "the power plug", "header pin 15", "header pin 25"))),
            ("the opening beside the card stands higher than the card", card_window()[1] > 5.0),
            ("the sensor's own plug and the Pi's USB sockets are not", all(t[k] > FINGER for k in ("the sensor's own plug", "the Pi's USB sockets"))),
            ("nothing on the Pi or the board is in reach from behind", all(v > FINGER for v in b.values())),
            ("no line from behind meets the Pi's face", seen_from_behind(PI_Y0) > PI_FACE and not under_rail_clears_rib()),
            ("no line from behind meets the control board's face", seen_from_behind(B["BOARD_AT"][1]) > BOARD_FACE and not under_rail_clears_rib()),
            ("an eye over the tower does not see the Pi's lights", tower_slope(LID, -B["TOWER"] + WALL) < PI_FACE),
            ("a phone held down in the tower does", camera_height(MID) > 0.0)]


def main():
    print("From the lift tower, lid off, past the wall's tower side:")
    for k, v in from_tower().items():
        print(f"  {k:24s} {v:6.1f} mm")
    print("From behind, back cover off, forward of the bins' rear edge:")
    for k, v in from_behind().items():
        print(f"  {k:24s} {v:6.1f} mm")
    print(f"Down from the tower's top to the card: {LID - PI_UNDER:.0f} mm; the opening beside it is {card_window()[0]:.0f} mm high, {card_window()[1]:.0f} over the card")
    print(f"Lowest line from behind: z {seen_from_behind(PI_Y0):.1f} at the Pi's front edge (its face {PI_FACE:.1f}), "
          f"{seen_from_behind(B['BOARD_AT'][1]):.1f} at the board's (its face {BOARD_FACE:.1f})")
    print(f"From over the tower: z {tower_slope(LID, -B['TOWER'] + WALL):.1f} at the Pi's end; a lens in mid-tower sees the lights from z "
          f"{camera_height(MID):.0f} or lower, {LID - camera_height(MID):.0f} mm down")
    bad = [name for name, ok in verdicts() if not ok]
    for name in bad:
        print("NO LONGER TRUE: " + name)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
