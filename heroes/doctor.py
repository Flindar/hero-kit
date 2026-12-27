"""A simple plague doctor: hat, beak mask, coat, staff and lantern."""
from base import *
NAME = 'Plague Doctor'
COLOR = (1.0, .30, .05)   # colour of the effects
INTRO = 'He walks into sick towns at night and leaves before the sun is up.'
ABOUT = 'Beak mask, long coat and a lantern that never goes out.'
WEAPON = 'staff'   # 'swing' = axe, sword, hammer; 'staff' = stays upright
MATERIALS = ['mask', 'coat', 'cape', 'brass', 'glass', 'scarf']   # shown in the panel
SKILLS = [                                         # name, text for the sheet, move, effect, sound; the last one is the ultimate
    ('Staff Knock', 'One knock on the ground sends out a warm wave.', 'slam', 'ring', 'fire'),
    ('Ember Sweep', 'He turns and embers fly off the lantern.', 'sweep', 'sparks', 'flask'),
    ('Night Signal', 'He lifts the staff and lightning answers.', 'raise', 'bolt', 'storm'),
    ('Coat Turn', 'A full turn puts a burning ring around him.', 'spin', 'ring', 'fire'),
    ('Last Lantern', 'The staff gathers light, he jumps and the ground catches fire.', 'ultimate', 'ultimate', 'fire'),
]
ITEMS = [('staff', ('Staff', 'Tip', 'Knob', 'Collar')), ('lantern', ('Hook', 'Base', 'Top', 'Flame', 'Bar')), ('hat', ('Hat', 'HatBand'))]   # parts drawn alone on the sheet

def build():
    common(); mat('coat', (.035, .040, .048), .75, grain='cloth', bump=.45); mat('cape', (.055, .040, .032), .6, grain='leather', bump=.35); mat('mask', (.56, .46, .33), .5, grain='leather', bump=.25); mat('glass', (1.0, .42, .08), .2, glow=5); mat('scarf', (.30, .035, .030), .8, grain='cloth'); H.materials((.045, .030, .024)); boots()
    lathe('Coat', 'coat', Body, [(.47, .22), (.42, .45), (.35, .80), (.30, 1.02), (.335, 1.25), (.30, 1.42), (.15, 1.54)], n=8, seg=120, fn=folds(11, .055, 4)); lathe('Belt', 'leather', Body, [(.315, .97), (.335, .985), (.335, 1.05), (.318, 1.065)]); ring('Buckle', 'brass', Body, (0, -.342, 1.018), .046, .011, (90, 0, 0))
    lathe('Cape', 'cape', Body, [(.50, 1.10), (.475, 1.24), (.40, 1.40), (.25, 1.53), (.13, 1.58)], n=7, seg=110, fn=folds(10, .035, 7)); lathe('Scarf', 'scarf', Body, [(.15, 1.50), (.205, 1.53), (.20, 1.59), (.15, 1.62)], fn=folds(7, .012, 3))
    for i in range(5): ball('Button', 'brass', Body, (0, -.345 - .012 * i, .90 - .10 * i), .016, (1, .6, 1), seg=12)
    ball('Hood', 'coat', Head, (0, .03, .0), .215, (1, .98, 1.10)); ball('Mask', 'mask', Head, (0, -.035, .0), .195, (.95, .95, 1.05)); tube('Beak', 'mask', Head, [(0, -.17, .0), (0, -.27, -.012), (0, -.41, -.075), (0, -.52, -.175)], (.112, .085, .048, .008), 24, 8)
    tube('Seam', 'leather', Head, [(0, -.175, .113), (0, -.27, .075), (0, -.41, -.026), (0, -.52, -.166)], (.007,) * 4, 8)
    for i in range(5): ball('Stitch', 'brass', Head, (.036, -.24 - .045 * i, .068 - .026 * i), .008, seg=8); ball('Stitch', 'brass', Head, (-.036, -.24 - .045 * i, .068 - .026 * i), .008, seg=8)
    for s in (-1, 1): q = empty('Eye', (s * .108, -.182, .058), Head); q.rotation_euler = (R(90), 0, R(s * 26)); lathe('Goggle', 'brass', q, [(.066, -.03), (.070, .02), (.062, .034), (.050, .030)]); ball('Lens', 'glass', q, (0, 0, .012), .050, (1, 1, .35))
    lathe('Hat', 'cape', Head, [(.215, .11), (.36, .10), (.415, .118), (.36, .128), (.225, .145), (.205, .20), (.19, .36), (.16, .40), (.001, .405)], n=6); lathe('HatBand', 'scarf', Head, [(.222, .15), (.232, .165), (.222, .205), (.206, .21)])
    e = arm(Swing, -1, 'coat'); g = .06 - 1.04; tube('Staff', 'wood', e, [(0, 0, g), (.008, 0, -.4), (-.006, 0, .1), (0, 0, .55)], (.022, .025, .024, .027), 16, 8, .10); lathe('Tip', 'iron', e, [(.012, g - .03), (.030, g), (.030, g + .08), (.024, g + .10)], cap=True); ball('Knob', 'brass', e, (0, 0, .59), .050); ring('Collar', 'brass', e, (0, 0, .535), .034, .010)
    f = arm(Off, 1, 'coat'); f.rotation_euler = (R(90), 0, R(90)); f.rotation_euler = (0, 0, 0); L = empty('Lantern', (0, 0, -.44), f); tube('Hook', 'iron', f, [(0, 0, .05), (0, 0, -.06), (0, 0, -.17)], (.014, .014, .010), 10)   # lantern hangs under the fist
    lathe('Base', 'brass', L, [(.09, 0), (.10, .012), (.085, .035), (.07, .045)], cap=True); lathe('Top', 'brass', L, [(.075, .20), (.095, .205), (.075, .235), (.030, .265), (.012, .275)]); lathe('Flame', 'glass', L, [(.001, .05), (.036, .08), (.030, .13), (.001, .19)])
    for i in range(6): a = 2 * math.pi * i / 6; tube('Bar', 'iron', L, [(.074 * math.cos(a), .074 * math.sin(a), .03), (.084 * math.cos(a), .084 * math.sin(a), .12), (.074 * math.cos(a), .074 * math.sin(a), .21)], (.006,) * 3, 8)
    d = bpy.data.lights.new('Lantern', 'POINT'); d.energy = 14; d.color = (1, .5, .16); d.shadow_soft_size = .06; q = bpy.data.objects.new('LanternLight', d); sc.collection.objects.link(q); q.parent = L; q.location = (0, 0, .12)
