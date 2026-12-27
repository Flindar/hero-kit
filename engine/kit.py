"""Runs one hero from heroes/. Started by make.ps1, but it also works alone:
  blender -b --factory-startup -P engine/kit.py -- --hero viking --out test --still 0,20,24,32
  --cut short  first skill and a turn, 6 s        --cut full  four skills, a turn and the ultimate, about 17 s
  --sheet      pictures for the character sheet   --info folder  texts and numbers for the panel
"""
import sys, os, math, json, argparse, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'heroes')]; sys.dont_write_bytecode = True
ap = argparse.ArgumentParser(); add = ap.add_argument; add('--hero', default='viking'); add('--out', required=True); add('--still', default=''); add('--cut', default='short', choices=('short', 'full')); add('--handle', default='@yourname')
add('--start', type=int, default=0); add('--step', type=int, default=1); add('--samples', type=int, default=24); add('--info', default=''); add('--sheet', action='store_true')
A = ap.parse_args(sys.argv[sys.argv.index('--') + 1:]); A.out = os.path.abspath(A.out); os.makedirs(A.out, exist_ok=True)
import bpy
from base import *
from moves import MOVES, angles
FPS = 30; TURN = 110; PULLS = ((3, 24, 80, 3), (28, 46, 90, 8), (49, 55, -6, 0), (59, 82, 108, -12), (86, 108, 88, 1))   # mouse pulls: start, end, degrees, tilt
hero = importlib.import_module(A.hero); hero.build(); STAFF = hero.WEAPON == 'staff'

LINE, at = [], 0                                   # the timeline: kind, first frame, length, skill
order = [0, 'turn'] if A.cut == 'short' else [0, 1, 'turn', 2, 3, 4]
for q in order:
    n = TURN if q == 'turn' else MOVES[hero.SKILLS[q][2]]['len']; LINE.append((q, at, n)); at += n
TOTAL = at
Grip = next(o for o in Swing.children if o.name.startswith('Grip')); AXE = bpy.data.objects.get('Axe'); LAMP = bpy.data.objects.get('Lantern')

X.setup(hero.COLOR); FX = []                       # effects are placed once, at the frame of every hit
def blade(grip):                                   # at rest the axe blade faces the camera, in a blow it faces the ground
    if AXE: AXE.rotation_euler[2] = R(-48 + 44 * min(max(grip / 60, 0), 1))
def tip(move, f):                                  # highest point of the weapon in that frame, lightning goes there
    w = angles(move, f, STAFF); Swing.rotation_euler = (R(w['swing']), 0, 0); Grip.rotation_euler = (R(w['grip']), 0, 0); Body.rotation_euler = (R(w['lean']), 0, 0); blade(w['grip']); bpy.context.view_layer.update()
    return max((o.matrix_world @ v.co for o in Grip.children_recursive if o.type == 'MESH' for v in o.data.vertices), key=lambda p: p.z)
def effects(kind, hit, staff, move):
    p = (-.48, -.28, 0) if staff else (-.46, -.98, 0); low = (*p[:2], .05)
    if kind == 'crystals': return [X.Crystals(p, hit, 22, 1.0, .55, 42), X.Ring(p, hit, 2.2), X.Sparks(low, hit), X.Flash(p, hit, 160)]
    if kind == 'ring': return [X.Ring((0, -.1, 0), hit, 2.4), X.Sparks(low, hit, 110, 2.8, 40), X.Flash(p, hit, 170)]
    if kind == 'sparks': return [X.Sparks((-.1, -1.05, .75), hit, 120, 2.6, 36, 900), X.Ring((0, -.1, 0), hit, 1.7, 2), X.Flash((-.1, -.9, .3), hit, 150)]
    if kind in ('bolt', 'ultimate'): h = MOVES[move]['hit']; T = tip(move, h if kind == 'bolt' else h - 26)
    if kind == 'bolt': return [X.Bolt((T.x + .2, .1, 4.2), T, hit - 3, hit + 12), X.Sparks(T, hit, 70, 1.6, 34, 1200), X.Flash((-.5, -.6, 1.7), hit, 260), X.Ring((0, -.1, 0), hit + 2, 1.9, 2)]
    if kind == 'ultimate': return [X.Bolt((T.x + .2, .1, 4.4), T, hit - 40, hit - 12), X.Flash((-.5, -.6, 1.7), hit - 40, 190, 16), X.Crystals((-.2, -.75, 0), hit, 44, 1.7, .80, 40, 60), X.Ring((0, -.4, 0), hit, 3.6, 4), X.Sparks((-.2, -.75, .05), hit, 170, 3.4, 40, 1500), X.Flash((-.2, -.9, 0), hit, 420, 12)]
    raise SystemExit(f'Unknown effect {kind}')
for q, a, n in LINE:
    if q != 'turn': FX += effects(hero.SKILLS[q][3], a + MOVES[hero.SKILLS[q][2]]['hit'], STAFF, hero.SKILLS[q][2])

def drag(f):                                       # view turned by hand: quick start, soft stop, pauses, slips, small tremor
    az = p = 0
    for a, b, da, dp in PULLS:
        u = min(max((f - a) / (b - a), 0), 1); s = min(u / .18, 1); e = (1 - (1 - u) ** 2.1) * (s * s * (3 - 2 * s)) ** .8; az += da * e; p += dp * (1 - (1 - u) ** 1.6) * (s * s * (3 - 2 * s))
        if 0 < u < 1: g = math.sin(math.pi * u); az += g * (.8 * math.sin(f * .9 + a) + .5 * math.sin(f * 1.7 + b)); p += g * (.45 * math.sin(f * 1.1 + b) + .25 * math.sin(f * 2.1))
    return az, p
def pose(f):                                       # every pose comes from the frame number alone; returns what the camera needs
    q, a, n = next(z for z in LINE if z[1] <= f < z[1] + z[2]); b = math.sin(2 * math.pi * (LINE.index((q, a, n)) + (f - a) / n * max(1, round(n / 60)))); t = f - a
    w = angles('slam', 0, STAFF) if q == 'turn' else angles(hero.SKILLS[q][2], t, STAFF); hit = None if q == 'turn' else t - MOVES[hero.SKILLS[q][2]]['hit']
    Swing.rotation_euler = (R(w['swing']), 0, 0); Grip.rotation_euler = (R(w['grip']), 0, 0); Body.rotation_euler = (R(w['lean']), 0, R(w['twist'])); Body.location = (0, 0, w['jump'])
    Head.rotation_euler = (R(-w['lean'] * .4 + 1.2 * b), 0, R(1.5 * b)); Off.rotation_euler = (R(1.4 * b), 0, 0)
    blade(w['grip'])
    if LAMP: LAMP.rotation_euler = (R(4 * b + (0 if hit is None or hit < 0 else 16 * math.exp(-hit / 9) * math.sin(hit / 3))), 0, 0)
    for e in FX: e.update(f)
    return (*(drag(t) if q == 'turn' else (0, 0)), w['zoom'], hit)

mat('floor', (.045, .052, .068), .75, grain='stone', scale=2.5, bump=.3)   # studio: round floor and backdrop, lamps follow the view
Floor = lathe('Floor', 'floor', None, [(.001, 0), (6, 0), (11, 0), (14.5, 1.2), (16, 5), (16, 16)], seg=96, n=6)
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True; SKY = next(q for q in w.node_tree.nodes if q.type == 'BACKGROUND').inputs; SKY[0].default_value = (.012, .017, .029, 1); Rig = empty('Rig')
AT = Vector((0, -.12, 1.10)); Rig.location = AT
for name, loc, e, size, col in (('Key', (3.4, -4.6, 3.4), 860, 1.6, (1, .80, .60)), ('Rim', (-3.0, 3.2, 2.4), 1000, 1.6, (.45, .68, 1)), ('Fill', (-3.8, -5.0, 1.0), 230, 4, (.60, .75, 1)), ('Back', (2.8, 3.0, 3.2), 620, 2.2, (.60, .78, 1))):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = e; d.size = size; d.color = col; o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.parent = Rig; o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
c = bpy.data.cameras.new('Cam'); c.lens = 84; Cam = bpy.data.objects.new('Cam', c); sc.collection.objects.link(Cam); sc.camera = Cam
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = A.samples; sc.render.resolution_x, sc.render.resolution_y = 806, 956; sc.view_settings.look = 'AgX - Punchy'
def camera(az, tilt, dist, at=AT, shake=(0, 0, 0)):
    a, e = R(az - 90), R(tilt); v = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))) * dist; Cam.location = at + v + Vector(shake); Cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); Rig.rotation_euler[2] = R(az)
def save(path): r = sc.render; r.image_settings.file_format = 'PNG'; r.filepath = path + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(path + '.part.png', path)   # a stopped render never leaves half a frame
def shoot(f, path):
    az, tilt, zoom, q = pose(f); j = .035 * math.exp(-q / 5) if q is not None and 0 <= q < 30 else 0; q = q or 0
    camera(az, 7 + tilt, 6.9 * zoom, AT + Vector((0, 0, .9 * (zoom - 1))), (j * math.sin(q * 2.9), 0, j * math.cos(q * 3.7))); save(path)
base = lambda o: o.name.split('.')[0]; EXTRA = ('Floor', 'Crystal', 'Spark', 'Wave', 'Bolt'); PARTS = [o for o in sc.objects if o.type == 'MESH' and base(o) not in EXTRA]

def info(folder):                                  # real numbers and labels for the panel and the sheet
    v = sum(len(o.data.vertices) for o in PARTS); t = sum(len(p.vertices) - 2 for o in PARTS for p in o.data.polygons); use = {}; [use.setdefault(m.name, base(o)) for o in PARTS for m in o.data.materials]
    srgb = lambda x: round(255 * (12.92 * x if x <= .0031308 else 1.055 * min(x, 1) ** (1 / 2.4) - .055)); L = []; names = [q for q in hero.MATERIALS if q in use]
    for q in names:
        i = next(z for z in M[q].node_tree.nodes if z.type == 'BSDF_PRINCIPLED').inputs; g = lambda z: round(i[z].default_value, 3); black = max(i['Emission Color'].default_value[:3]) < .001
        L.append({'name': q, 'color': '#%02x%02x%02x' % tuple(srgb(z) for z in i['Base Color'].default_value[:3]), 'metallic': g('Metallic'), 'roughness': g('Roughness'), 'ior': g('IOR'), 'alpha': g('Alpha'), 'glow': 0 if black else g('Emission Strength')})
    dump = lambda n, k, d: open(os.path.join(folder, n), 'w', encoding='utf-8').write(f'window.{k} = ' + json.dumps(d, indent=1) + ';\n')
    dump('stats.js', 'STATS', {'objects': len(PARTS), 'vertices': f'{v:,}', 'triangles': f'{t:,}', 'lens': 84, 'samples': A.samples, 'effects': len(FX), 'blender': bpy.app.version_string, 'materials': L})
    parts = list(dict.fromkeys([use[q] for q in names] + [base(o) for o in PARTS]))[:9]; clips, caps, code, cues = [], [], [], []
    for q, a, n in LINE:
        s = a / FPS
        if q == 'turn':
            clips.append({'name': 'Turn', 'dir': 'frames', 'at': s, 'from': a, 'count': n, 'tracks': [{'name': 'Cam', 'keys': [3, 24, 28, 46, 49, 55, 59, 82, 86, 108]}]}); caps.append([s + .2, 'every side']); code.append([s, 'az, tilt = drag(f)']); continue
        name, _, mv, fx, snd = hero.SKILLS[q]; m = MOVES[mv]; h = m['hit']; keys = lambda k: [z[0] for z in m.get(k, [(0, 0)])]
        clips.append({'name': name, 'dir': 'frames', 'at': s, 'from': a, 'count': n, 'tracks': [{'name': 'Arm', 'keys': keys('swing')}, {'name': 'Wrist', 'keys': keys('grip')}, {'name': 'Body', 'keys': sorted({*keys('lean'), *keys('twist')})}, {'name': 'FX', 'keys': [h, h + 9, min(n - 2, h + 40)]}]})
        caps += [[s, ''], [round(s + (h - 6) / FPS, 2), name], [round(s + (n - 6) / FPS, 2), '']]; code.append([s, f"angles('{mv}', f)  # {fx} at {a + h}"]); cues.append(f'{snd},{s + max(0, h - 14) / FPS:.2f},{s + h / FPS:.3f},{s + (n - 6) / FPS:.2f}')
    ref = next(a + MOVES[hero.SKILLS[q][2]]['hit'] + 5 for q, a, n in LINE if q != 'turn'); back = next(a + 48 for q, a, n in LINE if q == 'turn')
    dump('scene.js', 'SCENE', {'name': hero.NAME, 'app': 'My Studio', 'label': 'Python + Blender', 'handle': A.handle, 'duration': TOTAL / FPS, 'fps': FPS, 'ext': '.png', 'agent': 'console', 'codeFile': f'heroes/{A.hero}.py', 'clips': clips, 'camera': [[0, 1, 50, 50]], 'captions': caps,
        'tree': [[0, 'col', 'Scene Collection'], [1, 'cam', 'Cam'], [1, 'group', hero.NAME]] + [[2, 'mesh', q] for q in parts], 'materialOrder': [[q, use[q], round(TOTAL / FPS * i / len(names), 2)] for i, q in enumerate(names)],
        'refs': [{'name': 'motion', 'dir': 'frames'}, {'name': 'hit', 'src': 'frames/%04d.png' % ref}, {'name': 'back', 'src': 'frames/%04d.png' % back}], 'code': code})
    dump('hero.js', 'HERO', {'name': hero.NAME, 'intro': hero.INTRO, 'about': hero.ABOUT, 'handle': A.handle, 'skills': [[*s[:3]] for s in hero.SKILLS], 'items': [q[0] for q in hero.ITEMS], 'stats': f'{len(PARTS)} objects, {t:,} triangles'})
    json.dump({'frames': TOTAL, 'cues': ';'.join(cues)}, open(os.path.join(folder, 'plan.json'), 'w')); print('INFO', len(PARTS), t, TOTAL)

def sheet():                                       # cut-out pictures: the hero, two line drawings, single parts
    r = sc.render; r.film_transparent = True; r.image_settings.color_mode = 'RGBA'; SKY[0].default_value = (.20, .22, .26, 1); Floor.hide_render = True; sc.view_settings.exposure = .5
    def clean(f):
        pose(f)
        for o in sc.objects:
            if base(o) in EXTRA: o.hide_render = True
    def fit(objs, az, tilt, size):                 # flat camera that holds the given parts
        bpy.context.view_layer.update(); camera(az, tilt, 8); bpy.context.view_layer.update(); T = Cam.matrix_world.inverted(); P = [T @ (o.matrix_world @ Vector(q)) for o in objs for q in o.bound_box]
        x0, x1, y0, y1 = min(p.x for p in P), max(p.x for p in P), min(p.y for p in P), max(p.y for p in P); W, H_ = (x1 - x0) * 1.04, (y1 - y0) * 1.04
        c.type = 'ORTHO'; c.ortho_scale = max(W, H_); k = size / c.ortho_scale; r.resolution_x, r.resolution_y = max(8, round(W * k)), max(8, round(H_ * k)); Cam.location += Cam.matrix_world.to_3x3() @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, 0))
    clean(17); fit(PARTS, 12, 4, 1600); save(f'{A.out}/hero.png')
    VL = bpy.context.view_layer; FS = VL.freestyle_settings; [FS.linesets.remove(q) for q in list(FS.linesets)]; ls = FS.linesets.new('ink'); ls.select_silhouette = ls.select_border = ls.select_crease = True; FS.crease_angle = R(120)
    if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new('ink')
    ls.linestyle.thickness = 2.4; ls.linestyle.color = (0, 0, 0); p = X.glow('paper', (1, 1, 1), 1); VL.material_override = X.M['paper']; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; r.use_freestyle = True
    for n, az in (('front', 0), ('side', 90)): clean(0); fit(PARTS, az, 0, 1000); save(f'{A.out}/line_{n}.png')
    VL.material_override = None; r.use_freestyle = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
    for i, (n, names) in enumerate(hero.ITEMS):
        clean(0); keep = [o for o in PARTS if base(o) in names]
        if not keep: print('EMPTY ITEM', n); continue
        for o in PARTS: o.hide_render = o not in keep
        fit(keep, 0, 6, 800); save(f'{A.out}/item{i}.png')
        for o in PARTS: o.hide_render = False
    print('SHEET done')

if A.info: info(os.path.abspath(A.info))
if A.sheet: sheet()
else:
    for f in ([int(q) for q in A.still.split(',')] if A.still else range(A.start, TOTAL, A.step)):
        p = os.path.join(A.out, f'{f:04d}.png')
        if A.still or not os.path.exists(p): shoot(f, p)
print('DONE')
