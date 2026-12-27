"""A small mage in about ten lines of shapes. Copy this file to start your own hero."""
from base import *
NAME = 'Frost Mage'
COLOR = (.25, .75, 1.0)   # colour of the effects
INTRO = 'She learned magic from a book with half of the pages missing.'
ABOUT = 'Tall hat, wide robe and a crystal that hums before snow.'
WEAPON = 'staff'   # 'swing' = axe, sword, hammer; 'staff' = stays upright
MATERIALS = ['robe', 'trim', 'skin', 'hair', 'gem', 'wood']   # shown in the panel
SKILLS = [                                         # name, text for the sheet, move, effect, sound; the last one is the ultimate
    ('Cold Step', 'The staff touches the ground and ice grows.', 'slam', 'crystals', 'strike'),
    ('Snow Turn', 'She turns and throws a handful of frost.', 'sweep', 'sparks', 'strike'),
    ('Bright Sky', 'Lightning comes down to the crystal.', 'raise', 'bolt', 'storm'),
    ('White Ring', 'A full turn leaves a ring of cold.', 'spin', 'ring', 'bash'),
    ('Missing Page', 'She remembers one lost spell and the floor turns to ice.', 'ultimate', 'ultimate', 'storm'),
]
ITEMS = [('staff', ('Staff', 'Claw', 'Gem')), ('hat', ('Hat', 'HatBand')), ('buckle', ('Buckle', 'Belt'))]   # parts drawn alone on the sheet

def build():
    common(); mat('robe', (.045, .075, .22), .8, grain='cloth', bump=.4); mat('trim', (.55, .60, .70), .6, grain='cloth'); mat('skin', (.55, .32, .22), .5); mat('hair', (.62, .60, .58), .6); mat('gem', (.20, .70, 1.0), .15, glow=4); H.materials((.55, .32, .22)); boots()
    lathe('Robe', 'robe', Body, [(.50, .16), (.43, .45), (.33, .85), (.28, 1.02), (.33, 1.28), (.28, 1.44), (.14, 1.54)], n=8, seg=120, fn=folds(12, .05, 5)); lathe('Hem', 'trim', Body, [(.505, .14), (.520, .18), (.500, .24)], seg=120, fn=folds(12, .05, 5))
    lathe('Belt', 'leather', Body, [(.295, .97), (.315, .985), (.315, 1.05), (.298, 1.065)]); ring('Buckle', 'brass', Body, (0, -.325, 1.018), .046, .011, (90, 0, 0)); lathe('Collar', 'trim', Body, [(.40, 1.30), (.345, 1.40), (.21, 1.485), (.14, 1.51)], fn=folds(9, .02, 3))
    ball('Face', 'skin', Head, (0, 0, 0), .20, (1, .95, 1.08)); ball('Nose', 'skin', Head, (0, -.20, -.02), .030, (.8, 1, 1))
    for s in (-1, 1): ball('Eye', 'dark', Head, (s * .075, -.172, .02), .036, (.8, .6, 1.2)); tube('Hair', 'hair', Head, [(s * .10, -.13, .13), (s * .19, -.10, 0), (s * .20, -.10, -.20), (s * .17, -.16, -.40)], (.05, .075, .065, .012), 14)
    ball('HairBack', 'hair', Head, (0, .05, .0), .215, (1, .95, 1.1))
    lathe('Hat', 'robe', Head, [(.20, .14), (.40, .11), (.42, .125), (.24, .165), (.19, .30), (.12, .50), (.05, .68), (.001, .74)], n=6, seg=80, fn=folds(5, .02, 2)); lathe('HatBand', 'trim', Head, [(.245, .16), (.250, .18), (.222, .24), (.210, .245)])
    e = arm(Swing, -1, 'robe'); tube('Staff', 'wood', e, [(0, 0, -.98), (.01, 0, -.4), (-.008, 0, .1), (0, 0, .62)], (.020, .024, .024, .030), 16, 8, .10); ball('Gem', 'gem', e, (0, 0, .76), .075, (.8, .8, 1.3))
    for i in range(3): a = 2 * math.pi * i / 3; tube('Claw', 'brass', e, [(0, 0, .60), (.085 * math.cos(a), .085 * math.sin(a), .70), (.055 * math.cos(a), .055 * math.sin(a), .87)], (.018, .014, .004), 10)
    arm(Off, 1, 'robe')
