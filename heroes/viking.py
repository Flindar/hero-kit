"""A simple viking: helmet, beard, fur collar, axe and round shield."""
from base import *
NAME = 'Viking'
COLOR = (.10, .42, 1.0)   # colour of the effects
INTRO = 'He crossed a frozen sea on foot and brought the winter with him.'
ABOUT = 'Fur collar, iron helmet and an axe that wakes the ice.'
WEAPON = 'swing'   # 'swing' = axe, sword, hammer; 'staff' = stays upright
MATERIALS = ['red', 'beard', 'fur', 'iron', 'tunic', 'wood']   # shown in the panel
SKILLS = [                                         # name, text for the sheet, move, effect, sound; the last one is the ultimate
    ('Ice Slam', 'The axe hits the ground and ice breaks out.', 'slam', 'crystals', 'strike'),
    ('Wide Sweep', 'One low turn of the axe throws sparks around.', 'sweep', 'sparks', 'slash'),
    ('Storm Call', 'He lifts the axe and lightning finds it.', 'raise', 'bolt', 'storm'),
    ('Full Spin', 'A full turn sends a ring over the ground.', 'spin', 'ring', 'bash'),
    ('Long Winter', 'Lightning fills the axe, he jumps and the ground freezes.', 'ultimate', 'ultimate', 'storm'),
]
ITEMS = [('axe', ('Handle', 'Axe', 'Socket')), ('shield', ('Shield', 'ShieldRim', 'Boss')), ('helmet', ('Helmet', 'Rim', 'Crest', 'Guard'))]   # parts drawn alone on the sheet

def build():
    common(); mat('red', (.38, .030, .022), .7, grain='cloth'); mat('cream', (.62, .50, .33), .7, grain='wood', bump=.3); mat('tunic', (.17, .13, .085), .8, grain='cloth', bump=.4)
    mat('fur', (.30, .27, .24), .85); mat('beard', (.45, .20, .065), .5, sheen=.2); mat('skin', (.46, .22, .13), .5); mat('eye', (.10, .42, 1.0), .2, glow=4); H.materials(); boots()
    lathe('Tunic', 'tunic', Body, [(.40, .52), (.37, .72), (.335, .95), (.365, 1.18), (.33, 1.38), (.17, 1.52)], fn=folds(9, .02, 2)); lathe('Hem', 'red', Body, [(.405, .50), (.418, .53), (.405, .57)], fn=folds(9, .02, 2))
    lathe('Belt', 'leather', Body, [(.340, .90), (.358, .92), (.358, 1.0), (.345, 1.02)]); ring('Buckle', 'brass', Body, (0, -.365, .96), .055, .013, (90, 0, 0))
    b = Bag()   # fur collar
    for i in range(300): a = 2 * math.pi * rnd(i); q = rnd(i + 400); p = Vector(((.20 + .24 * q) * math.cos(a), (.17 + .19 * q) * math.sin(a), 1.55 - .17 * q)); d = Vector((math.cos(a), math.sin(a), 0)); b.tuft([p, p + d * .05 + Vector((0, 0, -.02)), p + d * .08 + Vector((0, 0, -.08)), p + d * .09 + Vector((0, 0, -.15))], .024)
    b.done('Fur', 'fur', Body)
    ball('Face', 'skin', Head, (0, 0, 0), .21, (1, .95, 1.08)); ball('Nose', 'skin', Head, (0, -.215, -.01), .042, (.8, 1, 1.1))
    for s in (-1, 1):
        ball('Eye', 'dark', Head, (s * .078, -.178, .035), .040, (1, .6, .75)); ball('Eye', 'eye', Head, (s * .078, -.203, .035), .014); tube('Brow', 'beard', Head, [(s * .025, -.215, .075), (s * .08, -.213, .092), (s * .14, -.175, .078)], (.012, .020, .008), 10)
        tube('Moustache', 'beard', Head, [(0, -.225, -.055), (s * .07, -.225, -.085), (s * .14, -.19, -.15), (s * .16, -.18, -.23)], (.028, .034, .024, .004), 12)
    b = Bag()   # beard: thick locks that hang from the jaw
    for i in range(110):
        a = R(-90 + 150 * (rnd(i) - .5)); q = rnd(i + 200); c, d = math.cos(a), math.sin(a); p = Vector((.185 * c, .19 * d, -.06 - .10 * q)); L = (.24 + .20 * rnd(i + 90)) * (1 - .45 * abs(c))
        b.tuft([p, p + Vector((c * .035, d * .05, -L * .3)), p + Vector((c * .02, d * .065, -L * .7)), p + Vector((-c * .02, d * .05, -L))], .034, 7)
    b.done('Beard', 'beard', Head)
    lathe('Helmet', 'iron', Head, [(.232, .075), (.240, .13), (.222, .22), (.155, .31), (.05, .355), (.001, .36)]); lathe('Rim', 'brass', Head, [(.236, .065), (.254, .08), (.254, .12), (.240, .135)]); tube('Crest', 'brass', Head, [(0, -.248, .10), (0, -.225, .23), (0, -.10, .345), (0, .10, .345), (0, .225, .23), (0, .248, .10)], (.016,) * 6, 10)
    tube('Guard', 'iron', Head, [(0, -.25, .09), (0, -.262, .02), (0, -.262, -.03)], (.022, .020, .012), 10)
    for i in range(12): a = 2 * math.pi * i / 12; ball('Rivet', 'brass', Head, (.256 * math.cos(a), .256 * math.sin(a), .10), .012, seg=10)
    e = arm(Swing, -1, 'tunic'); tube('Handle', 'wood', e, [(0, 0, -.24), (0, 0, .2), (0, 0, .62), (0, 0, .92)], (.026, .024, .025, .027), 18, 6, .04)
    top = [(.03, .87), (-.10, .88), (-.24, .93), (-.36, 1.02)]; edge = [(-.40, .90), (-.415, .77), (-.40, .64), (-.35, .52)]; low = [(-.22, .64), (-.10, .70), (.03, .71)]; P = curve(top, 5)[:-1] + curve([top[-1]] + edge, 5)[:-1] + curve([edge[-1]] + low, 5)   # blade outline, turned to the front
    mid = (-.17, .79); V = [(sx * (.028 if q[0] > -.30 else .003), q[0], q[1]) for sx in (-1, 1) for q in P] + [(-.03, *mid), (.03, *mid)]; m = len(P)
    me = bpy.data.meshes.new('Axe'); me.from_pydata(V, [], [(j, (j + 1) % m, 2 * m) for j in range(m)] + [(m + (j + 1) % m, m + j, 2 * m + 1) for j in range(m)] + [(j, m + j, m + (j + 1) % m, (j + 1) % m) for j in range(m)]); me.materials.append(M['iron']); o = bpy.data.objects.new('Axe', me); sc.collection.objects.link(o); o.parent = e; o.rotation_euler[2] = R(-48); lathe('Socket', 'iron', e, [(.036, .69), (.044, .71), (.044, .87), (.036, .89)])
    f = arm(Off, 1, 'tunic'); f.rotation_euler = (0, 0, 0); G = empty('Shield', (0, -.10, .02), f); G.rotation_euler = (R(-4), 0, R(14)); SR = .43; n, m = 12, 96
    V = [(SR * j / n * math.cos(2 * math.pi * (i / m - .12 * j / n)), -.05 + .05 * (j / n) ** 2, SR * j / n * math.sin(2 * math.pi * (i / m - .12 * j / n))) for j in range(n + 1) for i in range(m)]
    me = bpy.data.meshes.new('Shield'); F = [(j * m + i, (j + 1) * m + i, (j + 1) * m + (i + 1) % m, j * m + (i + 1) % m) for j in range(n) for i in range(m)]; me.from_pydata(V, [], F); [me.materials.append(M[q]) for q in ('red', 'cream')]; me.polygons.foreach_set('material_index', [(k % m) // 12 % 2 for k in range(len(F))]); o = bpy.data.objects.new('Shield', me); sc.collection.objects.link(o); o.parent = G; o.modifiers.new('s', 'SOLIDIFY').thickness = .025
    ring('ShieldRim', 'leather', G, (0, .004, 0), SR, .024, (90, 0, 0), seg=96); lathe('Boss', 'iron', G, [(.13, 0), (.125, .012), (.09, .02), (.075, .06), (.04, .09), (.001, .10)], (0, -.05, 0), (90, 0, 0))
    for i in range(8): a = 2 * math.pi * (i + .5) / 8; ball('Rivet', 'brass', G, (.107 * math.cos(a), -.068, .107 * math.sin(a)), .011, seg=10)
