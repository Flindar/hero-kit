"""blender-shapes: small helpers that build detailed objects in Blender from plain Python, no downloaded models.
Import it inside a script that runs in Blender's own Python (see example.py). Every function returns the new object.

  start()                                   empty scene
  mat(name, rgb, rough, metal, glow, grain) material; grain: cloth, leather, wood, metal, stone
  lathe(name, material, parent, profile)    shape turned around Z, profile = [(radius, height), ...]
  tube(name, material, parent, points, radii)  bent tube with changing thickness
  ball, ring, slab, strip, leaf             sphere, torus, box with soft edges, cloth band, leaf or feather
  folds(count, depth, seed)                 pass as fn= to lathe() for hanging cloth
  Bag()                                     thousands of small pieces in one mesh: fur, hair, chain mail
"""
import bpy, math
from mathutils import Vector, noise
M = {}; sc = None

def start():
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M.clear(); return sc
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc; e.parent = parent; return e
def fin(name, m, parent, scale=(1, 1, 1), rot=(0, 0, 0)):
    o = bpy.context.object; o.name = name; o.scale = scale; o.rotation_euler = [math.radians(a) for a in rot]
    o.data.materials.append(M[m]); o.parent = parent; return o
def rnd(i): x = math.sin(i * 127.1 + 3.7) * 43758.5453; return x - math.floor(x)
def nz(x, y=0, z=0): return noise.noise(Vector((x, y, z)))
def mat(name, rgb, rough=.75, metal=0, glow=0, var=.45, scale=6, grain=None, bump=.25, sheen=0, alpha=1, coat=0):
    """var: how much darker the stains are. grain: cloth, leather, wood, metal, stone or None."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; new, link = nt.nodes.new, nt.links.new
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); I = b.inputs
    I['Base Color'].default_value = (*rgb, 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal
    I['Sheen Weight'].default_value = sheen; I['Coat Weight'].default_value = coat; I['Alpha'].default_value = alpha
    if alpha < 1: m.surface_render_method = 'BLENDED'
    if glow: I['Emission Color'].default_value = (*rgb, 1); I['Emission Strength'].default_value = glow
    M[name] = m
    if not grain: return
    co = new('ShaderNodeTexCoord'); mp = new('ShaderNodeMapping'); link(co.outputs['Object'], mp.inputs[0])
    if grain == 'wood': mp.inputs['Scale'].default_value = (5, 5, .6)
    n = new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .62; link(mp.outputs[0], n.inputs['Vector'])
    r = new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = .34, .62
    e[0].color = (*[c * (1 - var) for c in rgb], 1); e[1].color = (*[min(1, c * 1.18) for c in rgb], 1)
    link(n.outputs[0], r.inputs[0]); link(r.outputs[0], I['Base Color'])
    q = new('ShaderNodeMapRange'); q.inputs[1].default_value, q.inputs[2].default_value = .3, .7; q.inputs[3].default_value, q.inputs[4].default_value = min(1, rough + .16), max(.05, rough - .12)
    link(n.outputs[0], q.inputs[0]); link(q.outputs[0], I['Roughness'])
    if grain in ('leather', 'stone'):
        g = new('ShaderNodeTexVoronoi'); g.inputs['Scale'].default_value = 46 if grain == 'leather' else 1.5
        if grain == 'stone': g.feature = 'DISTANCE_TO_EDGE'
    else: g = new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value = {'cloth': 85, 'wood': 16, 'metal': 38}[grain]; g.inputs['Detail'].default_value = 5
    link(mp.outputs[0], g.inputs['Vector']); h = g.outputs[0]
    if grain == 'stone':                           # slabs on the ground only, the backdrop stays plain
        cr = new('ShaderNodeMapRange'); cr.inputs[1].default_value, cr.inputs[2].default_value = 0, .035; link(h, cr.inputs[0])
        sx = new('ShaderNodeVectorMath'); sx.operation = 'LENGTH'; link(co.outputs['Object'], sx.inputs[0]); fy = new('ShaderNodeMapRange'); fy.inputs[1].default_value, fy.inputs[2].default_value = 5, 10; fy.inputs[3].default_value, fy.inputs[4].default_value = 1, 0; link(sx.outputs[1], fy.inputs[0])
        mu = new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; link(cr.outputs[0], mu.inputs[0]); link(fy.outputs[0], mu.inputs[1]); h = mu.outputs[0]
    ad = new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .5; link(h, ad.inputs[0]); link(n.outputs[0], ad.inputs[2])
    bp = new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02 if grain != 'stone' else .04
    link(ad.outputs[0], bp.inputs['Height']); link(bp.outputs[0], I['Normal'])
def curve(P, n):                                   # smooth line through the given tuples
    out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(n):
            t = k / n; out.append(tuple(.5 * (2*q + (r - p)*t + (2*p - 5*q + 4*r - s)*t*t + (3*q - p - 3*r + s)*t**3) for p, q, r, s in zip(a, b, c, d)))
    return out + [tuple(P[-1])]
def grid(name, m, p, V, seg, loc, rot, cap):
    rows = len(V) // seg; F = [(j*seg + i, j*seg + (i+1) % seg, (j+1)*seg + (i+1) % seg, (j+1)*seg + i) for j in range(rows - 1) for i in range(seg)]
    if cap: F += [tuple(range(seg))[::-1], tuple(range((rows - 1)*seg, rows*seg))]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [len(f) == 4 for f in F]); me.materials.append(M[m]); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = p; o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; return o
def lathe(name, m, p, prof, loc=(0, 0, 0), rot=(0, 0, 0), seg=48, n=5, fn=None, cap=False):
    V = []; C = curve(prof, n)
    for j, (r, z) in enumerate(C):
        for i in range(seg):
            a = 2 * math.pi * i / seg; v = (max(r, .0005) * math.cos(a), max(r, .0005) * math.sin(a), z)
            V.append(fn(a, j / (len(C) - 1), max(r, .0005), z) if fn else v)
    return grid(name, m, p, V, seg, loc, rot, cap)
def tube(name, m, p, pts, rad, seg=14, n=6, rough=0, loc=(0, 0, 0)):
    C = curve([(*q, r) for q, r in zip(pts, rad)], n); V = []; side = None
    for j, (x, y, z, r) in enumerate(C):
        a, b = Vector(C[max(j - 1, 0)][:3]), Vector(C[min(j + 1, len(C) - 1)][:3]); d = (b - a).normalized()
        side = (side - d * side.dot(d)).normalized() if side else d.orthogonal().normalized(); up = d.cross(side)
        for i in range(seg):
            w = 2 * math.pi * i / seg; k = side * math.cos(w) + up * math.sin(w); q = Vector((x, y, z))
            V.append(q + k * max(r, .001) * (1 + rough * nz(*(k * 1.6 + q * 9))))
    return grid(name, m, p, V, seg, loc, (0, 0, 0), True)
def ball(name, m, p, loc, r, scale=(1, 1, 1), rot=(0, 0, 0), seg=28, rough=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc); o = bpy.context.object
    if rough:
        for v in o.data.vertices: v.co *= 1 + rough * nz(*(v.co * 7 / r * .25))
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return fin(name, m, p, scale, rot)
def ring(name, m, p, loc, R, r, rot=(0, 0, 0), scale=(1, 1, 1), seg=48):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=12, location=loc); o = bpy.context.object
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return fin(name, m, p, scale, rot)
def slab(name, m, p, loc, size, rot=(0, 0, 0), bev=.03):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object
    for v in o.data.vertices: v.co = Vector([a * b for a, b in zip(v.co, size)])
    md = o.modifiers.new('b', 'BEVEL'); md.width = bev; md.segments = 4; bpy.ops.object.modifier_apply(modifier='b')
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return fin(name, m, p, (1, 1, 1), rot)
def strip(name, m, p, pts, wid, n=8, axis=(1, 0, 0)):   # flat cloth band with a rounded edge
    C = curve([(*q, w) for q, w in zip(pts, wid)], n); V = []; ax = Vector(axis)
    for j, (x, y, z, w) in enumerate(C):
        a, b = Vector(C[max(j - 1, 0)][:3]), Vector(C[min(j + 1, len(C) - 1)][:3]); d = (b - a).normalized(); s = (ax - d * ax.dot(d)).normalized(); u = d.cross(s)
        for i in range(12):
            a = 2 * math.pi * i / 12; V.append(Vector((x, y, z)) + s * w * math.cos(a) + u * (.014 * math.sin(a) + .12 * w * math.cos(2 * a + j * .25)))
    return grid(name, m, p, V, 12, (0, 0, 0), (0, 0, 0), True)
def folds(k, amp, seed, tear=.05):                 # hanging cloth: folds grow towards the hem
    def fn(a, u, r, z):
        g = u ** 1.5; f = math.sin(k * a + 1.7 * nz(math.cos(a) * 1.3, math.sin(a) * 1.3, seed) * 2 + seed)
        R = r + amp * g * (f - .25 * f * f) + .016 * nz(math.cos(a) * 3, math.sin(a) * 3, z * 9 + seed)
        return (R * math.cos(a), R * math.sin(a), z + (tear * nz(math.cos(a) * 7, math.sin(a) * 7, seed) + .02 * f) * (u > .93) * (u - .93) / .07)
    return fn
def leaf(name, m, p, L, W, bend=.2, n=9):          # feather or moth wing, lying along +X
    V = [(L * i / n, s * W * math.sin(math.pi * min(1, (i / n) ** .7 * .97 + .02)) * (1 + .10 * math.sin(i * 2.3 + s)), bend * L * (i / n) ** 2 - abs(s) * .05 * W) for i in range(n + 1) for s in (-1, 0, 1)]
    F = [(i*3 + k, i*3 + k + 1, i*3 + k + 4, i*3 + k + 3) for i in range(n) for k in (0, 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(M[m]); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = p; return o
class Bag:                                         # many small pieces in one mesh: fur, beard, mail
    def __init__(s): s.V, s.F = [], []
    def rows(s, V, seg, tip=True):
        o = len(s.V); s.V += V; n = len(V) // seg
        s.F += [(o + j*seg + i, o + j*seg + (i+1) % seg, o + (j+1)*seg + (i+1) % seg, o + (j+1)*seg + i) for j in range(n - 1) for i in range(seg)]
    def tuft(s, pts, r, seg=5, n=3, prof=(.55, 1, .75, .04), flat=.7):
        C = curve([(*q, r * k) for q, k in zip(pts, prof)], n); V = []; side = None
        for j, (x, y, z, w) in enumerate(C):
            d = (Vector(C[min(j + 1, len(C) - 1)][:3]) - Vector(C[max(j - 1, 0)][:3])).normalized(); side = (side - d * side.dot(d)).normalized() if side else d.orthogonal().normalized(); up = d.cross(side)
            V += [Vector((x, y, z)) + (side * math.cos(2 * math.pi * i / seg) + up * flat * math.sin(2 * math.pi * i / seg)) * w for i in range(seg)]
        s.rows(V, seg)
    def ring(s, c, nrm, R_, r, seg=8):               # one link of mail
        q = Vector(nrm).normalized(); a = q.orthogonal().normalized(); b = q.cross(a); o = len(s.V)
        for i in range(seg):
            t = 2 * math.pi * i / seg; d = a * math.cos(t) + b * math.sin(t); s.V += [Vector(c) + d * R_ + (d * math.cos(w) + q * math.sin(w)) * r for w in (0, 2.09, 4.19)]
        s.F += [(o + i*3 + k, o + i*3 + (k+1) % 3, o + (i+1) % seg * 3 + (k+1) % 3, o + (i+1) % seg * 3 + k) for i in range(seg) for k in range(3)]
    def done(s, name, m, p):
        me = bpy.data.meshes.new(name); me.from_pydata(s.V, [], s.F); me.polygons.foreach_set('use_smooth', [True] * len(s.F)); me.materials.append(M[m]); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = p; return o
