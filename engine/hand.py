"""blender-hand: a realistic hand closed around a handle, built from code.
Knuckles, finger joints of different length, tendons, veins, skin folds, nails, uneven skin colour.

  materials(skin=(.34, .155, .085))         call once
  hand(parent, side=1, size=(1, 1, 1))      side: 1 or -1 for the other hand; the handle runs along the parent's Z axis
Runs in Blender's own Python. See example.py.
"""
import bpy, math
from mathutils import Vector, noise
M = {}; sc = None; R = math.radians

def start():
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M.clear(); return sc
def materials(skin=(.34, .155, .085)):
    mat('hand', skin, .50, grain='leather', var=.20, scale=26, bump=.06); skin_nodes()
    mat('nail', tuple(min(1, c * k) for c, k in zip(skin, (1.38, 1.52, 2.0))), .32, coat=.3)
    mat('leather', (.115, .046, .020), .55, grain='leather', bump=.3); mat('strap', (.045, .022, .014), .6)
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc; e.parent = parent; return e
def fin(name, m, parent, scale=(1, 1, 1), rot=(0, 0, 0)):
    o = bpy.context.object; o.name = name; o.scale = scale; o.rotation_euler = [math.radians(a) for a in rot]
    o.data.materials.append(M[m]); o.parent = parent; return o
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
def ringo(name, m, p, loc, R, r, rot=(0, 0, 0), scale=(1, 1, 1), seg=48):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=12, location=loc); o = bpy.context.object
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return fin(name, m, p, scale, rot)
def skin_nodes():                                  # skin: darker in the folds, redder on the joints, light goes a little under the surface
    nt = M['hand'].node_tree; b = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); L_ = b.inputs['Base Color'].links; src = L_[0].from_socket if L_ else None
    for name, col, k in (('red', (.50, .115, .070, 1), .50), ('fold', (.085, .026, .016, 1), .85)):
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = name; mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = k; nt.links.new(at.outputs['Fac'], mu.inputs[0]); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(mu.outputs[0], mx.inputs[0])
        if src: nt.links.new(src, mx.inputs[6])
        else: mx.inputs[6].default_value = b.inputs['Base Color'].default_value
        mx.inputs[7].default_value = col; src = mx.outputs[2]
    N_ = lambda t_, **k: (lambda q: ([q.inputs[a].default_value.__class__ and setattr(q.inputs[a], 'default_value', v) for a, v in k.items()], q)[1])(nt.nodes.new('ShaderNode' + t_)); tc = N_('TexCoord')
    for sc_, col, lo_, hi_, k in ((16, (.21, .075, .040, 1), .42, .66, .65), (34, (.50, .27, .16, 1), .50, .72, .50)):      # tan and pale patches
        no = N_('TexNoise', Scale=sc_, Detail=4); nt.links.new(tc.outputs['Object'], no.inputs['Vector']); mr = N_('MapRange'); mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[4].default_value = lo_, hi_, k; nt.links.new(no.outputs[0], mr.inputs[0]); mx = N_('Mix'); mx.data_type = 'RGBA'; nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = col; src = mx.outputs[2]
    L_ = b.inputs['Normal'].links; nm = L_[0].from_socket if L_ else None
    for t_, sc_, st in (('TexVoronoi', 330, .22), ('TexNoise', 120, .30)):
        no = N_(t_, Scale=sc_); nt.links.new(tc.outputs['Object'], no.inputs['Vector']); bu = N_('Bump', Strength=st, Distance=.0012); nt.links.new(no.outputs[0], bu.inputs['Height'])
        if nm: nt.links.new(nm, bu.inputs['Normal'])
        nm = bu.outputs[0]
    nt.links.new(nm, b.inputs['Normal'])
    nt.links.new(src, b.inputs['Base Color']); b.inputs['Subsurface Weight'].default_value = .09; b.inputs['Subsurface Radius'].default_value = (.20, .06, .03); b.inputs['Subsurface Scale'].default_value = .12
def hand(h, side=1, size=(1, 1, 1), cuff=True):                                   # real hand closed on the handle (local z), wrist towards +y, thumb on the +z side; o = side of the back of the hand
    o = side; B_ = lambda p, r, s=(1, 1, 1): ball('Hands', 'hand', None, p, r, s, seg=24); J = []
    NL = []; CR = []; P = [B_((0, .012, 0), .052, (1, 1.05, 1.12)), B_((o * .020, .046, .002), .047, (.80, 1.15, 1.18)), B_((-o * .027, .062, .018), .035, (.95, 1.30, 1.15)), B_((-o * .022, .056, -.026), .031, (.95, 1.35, 1.1)),      # palm, back of the hand, two pads
         tube('Hands', 'hand', None, [(o * .004, .055, 0), (o * .003, .095, .003), (0, .135, .008), (0, .178, .012)], (.047, .043, .043, .046), 26, 6), B_((o * .030, .040, .000), .040, (.72, 1.25, 1.42)), B_((o * .012, .088, .004), .042, (.86, 1.3, 1.12))]
    for k in range(4):                             # little, ring, middle, index
        z = -.0465 + .0302 * k; q = (.86, .98, 1.04, 1.0)[k]; d = (.007, -.001, -.006, -.001)[k]; tp = (.004, -.002, -.004, .002)[k]
        F_ = [(o * .022, .046, z * .78), (o * .051, .014 + d, z), (o * .056, -.014 + d, z - .001), (o * .049, -.046 + d, z - .003), (o * .018, -.0585 + d, z - .006), (-o * .015, -.0575 + d, z - .008), (-o * .035, -.0455 + d + tp, z - .010), (-o * .043, -.0235 + tp - .003 * (3 - k), z - .010)]
        P.append(tube('Hands', 'hand', None, F_, [v * q for v in (.0126, .0178, .0154, .0176, .0150, .0162, .0144, .0124)], 18, 7)); P += [B_(F_[1], .0190 * q, (.95, 1.1, 1)), B_(F_[3], .0178 * q, (1, 1.05, .98)), B_(F_[5], .0156 * q), B_(F_[7], .0128 * q)]; NL.append((Vector(F_[6]), Vector(F_[7]), q)); CR += [(Vector(F_[i]), (Vector(F_[i + 1]) - Vector(F_[i - 1])).normalized(), .021 * q) for i in (3, 5)]; J += [(F_[1], .020), (F_[3], .019), (F_[5], .014), (F_[7], .014)]
        P.append(tube('Hands', 'hand', None, [(o * .036, .112, z * .30), (o * .049, .078, z * .55), (o * .059, .042, z * .84), (o * .061, .018 + d, z)], (.0030, .0046, .0052, .0060), 10, 6))      # tendon
    T = [(-o * .010, .084, .014), (-o * .040, .054, .040), (-o * .052, .022, .056), (-o * .053, -.010, .062), (-o * .046, -.040, .062), (-o * .034, -.064, .059)]; P += [tube('Hands', 'hand', None, T, (.024, .0205, .0148, .0156, .0140, .0120), 20, 7), B_(T[2], .0164), B_(T[3], .0159), B_(T[5], .0127, (1.1, .9, 1))]; J += [(T[3], .020), (T[5], .018)]
    for v_, r_ in (([(.040, .128, .022), (.050, .098, .012), (.0585, .074, .016), (.0600, .050, .008)], .0034), ([(.050, .098, .012), (.0560, .080, -.004), (.0600, .056, -.012), (.0590, .036, -.020)], .0030), ([(.040, .126, -.014), (.0520, .092, -.016), (.0570, .070, -.022)], .0028)): P.append(tube('Hands', 'hand', None, [(o * (x - .0076 - .006 * (i_ == len(v_) - 1)), y, z) for i_, (x, y, z) in enumerate(v_)], (r_ * .7,) + (r_,) * (len(v_) - 2) + (r_ * .5,), 10, 7))      # veins
    bpy.ops.object.select_all(action='DESELECT')
    for q in P: q.select_set(True)
    bpy.context.view_layer.objects.active = P[0]; bpy.ops.object.join(); b = bpy.context.object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    md = b.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = .0019; md = b.modifiers.new('s', 'SMOOTH'); md.factor = .5; md.iterations = 4
    for m in ('r', 's'): bpy.ops.object.modifier_apply(modifier=m)
    me = b.data; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); b.parent = h; me.materials.clear(); me.materials.append(M['hand'])
    md = b.modifiers.new('c', 'SMOOTH'); md.factor = .5; md.iterations = 26; ev = b.evaluated_get(bpy.context.evaluated_depsgraph_get()); C_ = [v.co.copy() for v in ev.data.vertices]; b.modifiers.remove(md)      # how deep every point lies in a fold
    A1, A2 = me.attributes.new('fold', 'FLOAT', 'POINT'), me.attributes.new('red', 'FLOAT', 'POINT'); J = [(Vector(p), r) for p, r in J]
    cr = []
    for v in me.vertices:
        w_ = 0
        for p, d, r in CR:
            e_ = v.co - p; l_ = e_.length
            if l_ < r and abs(e_.z) < .015: s_ = e_.dot(d); w_ = max(w_, sum(math.exp(-((s_ - k * .0052 - .0006 * math.sin(e_.z * 420 + k)) / .0011) ** 2) * (1, .75)[k != 0] for k in (-1, 0, 1)) * min(1, (r - l_) / (r * .25)))
        cr.append(w_)
    FO = [max(0, min(1, (c_ - v.co).dot(v.normal) * 650 + .55 * w_)) for v, c_, w_ in zip(me.vertices, C_, cr)]; NV = [v.normal.copy() for v in me.vertices]
    for v, w_, n_ in zip(me.vertices, cr, NV): v.co -= n_ * .0010 * w_
    A1.data.foreach_set('value', FO); A2.data.foreach_set('value', [max(math.exp(-max(0, (v.co - p).length - r * .8) ** 2 / (r * .55) ** 2) for p, r in J) for v in me.vertices])
    hs = empty('HandSize', (0, 0, 0), h); hs.scale = size; b.parent = hs
    def nail(a_, b_, r, w, t=.62):                 # thin curved plate on the outer side of the last joint
        f_ = (b_ - a_).normalized(); p = a_.lerp(b_, t); out = Vector((p.x, p.y, 0)); out = (out - f_ * out.dot(f_)).normalized(); s_ = f_.cross(out); V = []
        for i in range(9):
            for k in range(9):
                u = i / 8 * 2 - 1; v = k / 8 * 2 - 1; m_ = math.sqrt(1 - .5 * v * v), math.sqrt(1 - .5 * u * u); x, y = u * m_[0], v * m_[1]; V.append(p + f_ * w * 1.18 * x + (s_ * math.sin(y * .95) + out * math.cos(y * .95)) * (r + .0011 - .0012 * max(0, -x)) * 1.0)
        me_ = bpy.data.meshes.new('Nail'); me_.from_pydata(V, [], [(i * 9 + k, i * 9 + k + 1, i * 9 + k + 10, i * 9 + k + 9) for i in range(8) for k in range(8)]); me_.polygons.foreach_set('use_smooth', [True] * 64); me_.materials.append(M['nail']); e_ = bpy.data.objects.new('Nail', me_); sc.collection.objects.link(e_); e_.parent = hs; md_ = e_.modifiers.new('t', 'SOLIDIFY'); md_.thickness = .0016; md_.offset = 0
    for a_, b_, q in NL: nail(a_, b_, .0143 * q, .0082 * q)
    nail(Vector(T[4]), Vector(T[5]), .0128, .0098, .80)
    if not cuff: return hs
    e = empty('Cuff', (0, .122, .006), h); e.rotation_euler = (R(-86), 0, 0)
    lathe('Hands', 'leather', e, [(.044, -.004), (.0500, .000), (.052, .026), (.054, .056), (.047, .060)], seg=40, n=5)
    for z in (.005, .052): ringo('Hands', 'strap', e, (0, 0, z), .0508 + .06 * z, .0042, seg=40)
    for i in range(3): tube('Hands', 'strap', e, [(-.020, -.049, .012 + .013 * i), (0, -.057, .018 + .013 * i), (.020, -.051, .024 + .013 * i)], (.0035,) * 3, 8, 5)
    return hs
