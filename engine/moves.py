"""The moves. Each one starts and ends in the same rest pose, so they can follow each other in any order and the video loops.

A move = length, hit frame and tracks of (frame, value) keys, angles in degrees:
  swing  weapon arm, minus is up       grip   wrist, turns the weapon forward
  lean   body forward                  twist  body around the vertical axis
  jump   height in metres              zoom   camera distance, 1 is normal
Add your own move here, then use its name in SKILLS of a hero.
"""
from fx import key
REST = {'swing': 0, 'grip': 0, 'lean': 0, 'twist': 0, 'jump': 0, 'zoom': 1}
MOVES = {
    'slam': {'len': 70, 'hit': 24,
        'swing': [(0, 0), (15, -62), (19, -64), (24, 24), (40, 22), (62, 0)], 'grip': [(0, 0), (15, -20), (19, -24), (24, 66), (40, 64), (62, 0)],
        'lean': [(0, 0), (15, -7), (19, -8), (24, 20), (40, 18), (62, 0)], 'jump': [(0, 0), (15, .01), (24, -.01), (40, -.01), (62, 0)]},
    'sweep': {'len': 70, 'hit': 24,
        'swing': [(0, 0), (14, -26), (24, -10), (40, -8), (64, 0)], 'grip': [(0, 0), (14, 52), (24, 78), (40, 70), (64, 0)],
        'lean': [(0, 0), (14, -4), (24, 9), (40, 7), (64, 0)], 'twist': [(0, 0), (14, -42), (17, -44), (27, 46), (40, 40), (64, 0)]},
    'raise': {'len': 70, 'hit': 26,
        'swing': [(0, 0), (20, -92), (26, -98), (44, -94), (66, 0)], 'grip': [(0, 0), (20, 62), (44, 64), (66, 0)],
        'lean': [(0, 0), (20, -5), (26, -8), (44, -6), (66, 0)], 'zoom': [(0, 1), (20, 1.16), (46, 1.16), (68, 1)]},
    'spin': {'len': 70, 'hit': 26,
        'swing': [(0, 0), (14, -30), (40, -26), (64, 0)], 'grip': [(0, 0), (14, 74), (40, 72), (64, 0)],
        'lean': [(0, 0), (12, -5), (26, 8), (44, 5), (64, 0)], 'twist': [(0, 0), (12, -30), (15, -32), (42, 360), (68, 360)], 'zoom': [(0, 1), (16, 1.08), (44, 1.08), (66, 1)]},
    'ultimate': {'len': 110, 'hit': 64,
        'swing': [(0, 0), (22, -92), (52, -100), (57, -98), (64, 24), (84, 22), (104, 0)], 'grip': [(0, 0), (22, 62), (52, 64), (57, 40), (64, 66), (84, 64), (104, 0)],
        'lean': [(0, 0), (22, -6), (52, -10), (64, 22), (84, 18), (104, 0)], 'jump': [(0, 0), (44, 0), (48, -.05), (57, .42), (64, -.02), (84, -.01), (104, 0)], 'zoom': [(0, 1), (24, 1.20), (84, 1.20), (108, 1)]},
}
def angles(move, f, staff=False):                  # all values of one move at its own frame f
    m = MOVES[move]; a = {k: key(f, *m[k]) if k in m else v for k, v in REST.items()}
    if staff:                                      # a staff stays upright: the wrist cancels the arm
        a['swing'] *= .55; a['swing'] = min(a['swing'], 0); a['grip'] = -a['swing']; a['lean'] *= .2
    return a
