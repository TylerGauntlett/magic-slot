"""Shared numbers and tooth profiles for the rack-mesh coupon (mesh_rack, mesh_pinion, mesh_jig).

No rack has been designed yet: ADR-0003 keeps the printed rack only as the fallback for the track and the
reach arm. These numbers are a first guess so the printer's effect on a tooth mesh can be seen at all.
"""
import math

MODULE = 1.5            # mm [assumed] tooth size; pitch = pi * MODULE = 4.712 mm
PRESSURE_DEG = 20.0     # [assumed] the common standard angle
PINION_TEETH = 18       # [assumed] 18 teeth avoids undercut at 20 degrees
RACK_TEETH = 20         # 20 pitches = 94.248 mm, measurable with 150 mm calipers
FACE = 6.0              # mm tooth width (printed height of rack and pinion) [assumed]
RACK_BACK = 6.0         # mm from the rack's back face to the tooth root line [assumed]
POST_D = 5.0            # mm printed axle post on the jig [assumed]
PINION_BORE = 5.3       # mm bore on the 5.0 mm post [assumed]; B-003 hole results will replace this

PITCH = math.pi * MODULE
ADDENDUM = MODULE
DEDENDUM = 1.25 * MODULE
PITCH_R = MODULE * PINION_TEETH / 2
# Back of rack to pinion centre when the pitch line touches the pitch circle (zero added clearance).
NOMINAL_CENTRE = RACK_BACK + DEDENDUM + PITCH_R
_TAN = math.tan(math.radians(PRESSURE_DEG))


def rack_profile():
    """Closed outline of the rack in XY: back face on Y = 0, teeth pointing +Y, length along +X."""
    root, tip = RACK_BACK, RACK_BACK + DEDENDUM + ADDENDUM
    half_root = PITCH / 4 + DEDENDUM * _TAN
    half_tip = PITCH / 4 - ADDENDUM * _TAN
    length = RACK_TEETH * PITCH
    pts = [(0.0, 0.0), (0.0, root)]
    for i in range(RACK_TEETH):
        c = (i + 0.5) * PITCH
        pts += [(c - half_root, root), (c - half_tip, tip), (c + half_tip, tip), (c + half_root, root)]
    pts += [(length, root), (length, 0.0)]
    pts.reverse()  # counter-clockwise, so the face normal is +Z and it extrudes upward
    return pts


def pinion_profile(steps=8):
    """Closed outline of the pinion in XY, centred on the origin: involute flanks, straight root chords."""
    alpha = math.radians(PRESSURE_DEG)
    rb = PITCH_R * math.cos(alpha)
    ra = PITCH_R + ADDENDUM
    rf = PITCH_R - DEDENDUM
    inv = lambda a: math.tan(a) - a
    half_at_pitch = math.pi / (2 * PINION_TEETH)

    def half_angle(r):
        return half_at_pitch + inv(alpha) - inv(math.acos(min(1.0, rb / r)))

    radii = [rb + (ra - rb) * k / steps for k in range(steps + 1)]
    pts = []
    for t in range(PINION_TEETH):
        c = 2 * math.pi * t / PINION_TEETH
        left = [(rf, c - half_angle(rb))] + [(r, c - half_angle(r)) for r in radii]
        right = [(r, c + half_angle(r)) for r in reversed(radii)] + [(rf, c + half_angle(rb))]
        pts += [(r * math.cos(a), r * math.sin(a)) for r, a in left + right]
    return pts
