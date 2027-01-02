"""The Standing Order: a wall of enamel shields that nobody holds, closed round the order itself. It has counted the days on its plates.
python3.13 tools/sketches/standing_order.py out=<png> [way=1: it answers] [quick]"""
import math
import random

from brush3 import *
import bmesh
from mathutils import Matrix, Vector

ANSWERS = SAID.get("way", "0") == "1"
YELLOW, GRAPHITE, WHITE = "#FFD21A", "#2E3138", "#FFFFFF"
ORDER = Vector((0, -0.35, 2.42 if ANSWERS else 1.95))
SPINE = Vector((0, 0.75, 1.6))
R = random.Random(4)
PX = 420 if not QUICK else 260                              # dots a metre on a plate

# w, top, and where its middle line stands: x, y, yaw (degrees, + looks to its right), lean (its top comes forward), roll;
# then what of that changes when it answers: x, y, z, yaw, lean, roll
PLATES = [
    ("front", 1.30, 2.75, (0.03, -1.45, 0, 1, 0.8), (0.0, -0.15, -2.35, 0, -4, 0)),
    ("l1", 1.18, 3.05, (-0.98, -1.12, -17, 2, -1.6), (-0.42, 0.10, -0.55, -20, -3, -7)),
    ("r1", 1.18, 2.95, (1.00, -1.08, 18, 2, 1.2), (0.46, 0.10, -0.62, 21, -3, 8)),
    ("l2", 1.10, 2.25, (-1.72, -0.45, -40, 4, -2.5), (-0.34, 0.10, -0.55, -6, -4, -12)),
    ("r2", 1.10, 2.35, (1.74, -0.42, 41, 4, 2.0), (0.34, 0.10, -0.55, 6, -4, 12)),
    ("bl1", 1.12, 4.20, (-0.58, -0.52, -8, 9, -1.5), (-0.52, 0.25, 0.10, -8, -8, -13)),
    ("br1", 1.12, 4.05, (0.60, -0.48, 9, 9, 2.4), (0.54, 0.25, 0.15, 8, -8, 13)),
    ("bl2", 1.05, 3.50, (-1.42, -0.02, -27, 9, -3.2), (-0.50, 0.25, 0.0, -8, -8, -25)),
    ("br2", 1.05, 3.62, (1.44, 0.02, 28, 9, 2.6), (0.50, 0.25, 0.0, 8, -8, 24)),
    ("crest", 1.16, 5.00, (-0.06, 0.02, 0, 15, -1.0), (0.06, 0.45, 5.0, 0, -14, 1.0)),
    ("cl", 0.98, 4.58, (-0.98, 0.42, -16, 14, -3.4), (0.10, 0.45, 0.42, 4, -12, -3)),
    ("cr", 0.98, 4.45, (0.96, 0.46, 17, 14, 4.0), (-0.08, 0.45, 0.50, -4, -12, 2)),
]


def stands(at, more=None):
    x, y, yaw, lean, roll = at
    z = 0.0
    if more:
        x, y, z, yaw, lean, roll = x + more[0], y + more[1], more[2], yaw + more[3], lean + more[4], roll + more[5]
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(roll), 4, "Y") @ Matrix.Rotation(math.radians(lean), 4, "X")


def shape(w, h, port, low=-1.2):
    """(outline, slit): a shield with its upper corners cut, and a loophole that widens in the middle. z from 0.0 downwards is off the picture."""
    k, c = w / 2, 0.24
    out = ([(-k, low), (k, low)] if low < 0 else [(-k, low + c), (-k + c * 0.8, low), (k - c * 0.8, low), (k, low + c)]) + [(k, h - c), (k - c * 0.8, h), (-k + c * 0.8, h), (-k, h - c)]
    half, r, s = 0.50, 0.125, 0.045
    hole = []
    e = math.asin(s / r)
    for a in np.linspace(-math.pi / 2 + e, math.pi / 2 - e, 12):
        hole.append((r * math.cos(a), port + r * math.sin(a)))
    hole += [(s, port + half), (-s, port + half)]
    for a in np.linspace(math.pi / 2 + e, 3 * math.pi / 2 - e, 12):
        hole.append((r * math.cos(a), port + r * math.sin(a)))
    hole += [(-s, port - half), (s, port - half)]
    return out, hole


def enamel(name, w, h, port, rest, seed, low):
    """Two pictures of a plate: its colour (a = where the enamel is whole), and how high it stands."""
    W, H = int(w * PX), int((h + 1.2) * PX)
    x, z = np.meshgrid((np.arange(W) + 0.5) / PX - w / 2, (np.arange(H) + 0.5) / PX - 1.2)
    r = np.random.default_rng(seed)

    def soft(s, k=1.0):
        n = ndimage.zoom(r.random((int(H / (s * PX)) + 4, int(W / (s * PX * k)) + 4)), (s * PX, s * PX * k), order=3)[:H, :W]
        return n
    edge = np.minimum(np.minimum(w / 2 - np.abs(x), h - z), (w / 2 - np.abs(x) + (h - z) - 0.24) / 1.28)
    if low > 0:
        edge = np.minimum(edge, np.minimum(z - low, (w / 2 - np.abs(x) + (z - low) - 0.24) / 1.28))
    y, g = tone(YELLOW)[0], tone(GRAPHITE)[0]
    a = np.array(rest)
    X = a[0, 0] * x + a[0, 2] * z + a[0, 3]                  # where it stood when the bands were painted over all of them at once
    Z = a[2, 0] * x + a[2, 2] * z + a[2, 3]
    u = ((X * 0.80 + Z) / 4.1 + 0.52) % 1.0
    band = ease(0.004, 0.0, np.abs(u - 0.5) - 0.100)
    n, fine = soft(0.35), soft(0.03)
    col = y * (0.90 + 0.14 * n)[..., None]
    col = col * (1 - band[..., None]) + (g * (0.80 + 0.30 * n)[..., None]) * band[..., None]
    high = np.ones_like(x) * 0.5
    # a border, as such plates have
    line = ease(0.006, 0.0, np.abs(edge - 0.085) - 0.014)
    col = col * (1 - line[..., None]) + (g * (1 - band[..., None]) + y * band[..., None]) * line[..., None]
    high += 0.30 * ease(0.05, 0.0, edge) - 0.05 * line
    # the days
    t = np.zeros_like(x)
    top = port - 0.66
    for row in range(10):
        zz = top - row * 0.21
        xx = -w / 2 + 0.20 + r.uniform(0, 0.03)
        while xx < w / 2 - 0.30:
            for i in range(5):
                x0, x1, z0, z1 = (xx + i * 0.034, xx + i * 0.034 + r.uniform(-0.006, 0.006), zz - 0.062, zz + 0.062) if i < 4 else (xx - 0.026, xx + 0.128, zz - 0.040, zz + 0.040)
                q = np.clip(((x - x0) * (x1 - x0) + (z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1)
                near = (np.abs(x - xx - 0.05) < 0.12) & (np.abs(z - zz) < 0.09)
                t[near] = np.maximum(t[near], ease(0.0115, 0.0075, np.hypot(x - x0 - q * (x1 - x0), z - z0 - q * (z1 - z0)))[near])
            xx += 0.215
    col = col * (1 - t[..., None]) + (g * (1 - band[..., None]) + y * 0.8 * band[..., None]) * t[..., None]
    high -= 0.10 * t
    # where it has sprung off: at edges, round bolts, and where something hit it
    hurt = np.clip(0.020 - edge, -1, 1) * 2.2 + 0.26 * (soft(0.22) - 0.62) + 0.06 * (fine - 0.5)
    for _ in range(r.integers(1, 4)):
        cx, cz, q = r.uniform(-w * 0.42, w * 0.42), r.uniform(0.3, h - 0.3), r.uniform(0.05, 0.13)
        hurt = np.maximum(hurt, (q - np.hypot(x - cx, z - cz)) * 1.6 + 0.16 * (soft(0.07) - 0.5) + 0.06 * (fine - 0.5))
    bare = ease(0.085, 0.095, hurt)
    ring = ease(0.055, 0.07, hurt) * (1 - bare)
    col = col * (1 - ring[..., None]) + tone("#FFF0B0")[0] * ring[..., None]
    col = col * (1 - bare[..., None]) + (tone("#15171c")[0] * (0.8 + 0.5 * fine)[..., None]) * bare[..., None]
    high -= 0.35 * bare
    # rain has run down from the slit and the edges: graphite, no rust
    run = ease(0.60, 0.80, soft(0.022, 1.0)[:1, :].repeat(H, 0)) * ease(1.5, 0.0, port - 0.5 - z) * (z < port - 0.45) * ease(0.16, 0.05, np.abs(x))
    col = col * (1 - 0.45 * run[..., None])
    out = []
    for what, v in (("col", np.dstack([np.clip(col, 0, 1), 1 - bare])), ("high", np.dstack([high] * 3 + [np.ones_like(high)]))):
        im = bpy.data.images.new(name + what, W, H, alpha=True, float_buffer=False)
        if what == "high":
            im.colorspace_settings.name = "Non-Color"
        im.alpha_mode = "CHANNEL_PACKED"
        im.pixels.foreach_set(v.astype(np.float32).ravel())
        im.pack()
        out.append(im)
    return out


def plate_mat(name, pics, w, h):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    d = n["Principled BSDF"]
    a, b = n.new("ShaderNodeTexImage"), n.new("ShaderNodeTexImage")
    a.image, b.image = pics
    for t in (a, b):
        t.extension = "EXTEND"
        uv = n.new("ShaderNodeUVMap")
        uv.uv_map = "uv"
        l.new(uv.outputs[0], t.inputs[0])
    l.new(a.outputs[0], d.inputs["Base Color"])
    k = n.new("ShaderNodeMath")
    k.operation, k.inputs[1].default_value = "MULTIPLY", 0.9
    l.new(a.outputs[1], k.inputs[0])
    l.new(k.outputs[0], d.inputs["Coat Weight"])
    d.inputs["Coat Roughness"].default_value = 0.10
    d.inputs["Roughness"].default_value = 0.42
    bump = n.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value, bump.inputs["Strength"].default_value = 0.03, 0.9
    l.new(b.outputs[0], bump.inputs["Height"])
    l.new(bump.outputs[0], d.inputs["Normal"])
    l.new(bump.outputs[0], d.inputs["Coat Normal"])
    return m


def flat(name, col, rough=0.5, metal=0.0, glow=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    d = m.node_tree.nodes["Principled BSDF"]
    d.inputs["Base Color"].default_value = lin(col)
    d.inputs["Roughness"].default_value, d.inputs["Metallic"].default_value, d.inputs["Coat Weight"].default_value = rough, metal, coat
    d.inputs["Emission Color"].default_value, d.inputs["Emission Strength"].default_value = lin(col), glow
    return m


def put(bm, name, mats, M=Matrix(), smooth=35):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(smooth)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    ob.matrix_world = M
    bpy.context.scene.collection.objects.link(ob)
    return ob


def plate(name, w, h, rest, M, seed):
    low = 2.72 if name == "crest" else -1.2
    port = h - 1.18 if h > 3.2 else h - 1.02
    out, hole = shape(w, h, port, low)
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.fill_mode, c.extrude, c.bevel_depth, c.bevel_resolution = "2D", "BOTH", 0.030, 0.016, 2
    for pts in (out, hole):
        s = c.splines.new("POLY")
        s.points.add(len(pts) - 1)
        for p, q in zip(s.points, pts):
            p.co = (q[0], q[1], 0, 1)
        s.use_cyclic_u = True
    tmp = bpy.data.objects.new(name, c)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    bm = bmesh.new()
    bm.from_mesh(tmp.to_mesh())
    bpy.data.objects.remove(tmp)
    for i in range(1, 16):                                   # so that it can be bent
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(w * (i / 16 - 0.5), 0, 0), plane_no=(1, 0, 0))
    uv = bm.loops.layers.uv.new("uv")
    for f in bm.faces:
        for q in f.loops:
            x, z = q.vert.co.x, q.vert.co.y
            q[uv].uv = (x / w + 0.5, (z + 1.2) / (h + 1.2))
    bow = lambda x: 0.42 * x * x
    for v in bm.verts:
        x, z, t = v.co
        v.co = (x, bow(x) - t, z)
    put(bm, name, [plate_mat(name, enamel(name, w, h, port, rest, seed, low), w, h)], M, 50)
    # its bolts
    bm = bmesh.new()
    spots = [(s * (w / 2 - 0.17), z) for s in (-1, 1) for z in (h - 0.36, port - 0.52, 0.45 if low < 0 else low + 0.36)]
    lost = R.randrange(len(spots)) if R.random() < 0.6 else -1
    for i, (x, z) in enumerate(spots):
        a = R.uniform(0, 1)
        for r, t0, t1, n in ((0.066, 0.02, 0.055, 20), (0.045, 0.05, 0.105, 6)):
            if i == lost and n == 6:
                continue
            bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r * 0.92, depth=t1 - t0, matrix=Matrix.Translation((x, bow(x) - (t0 + t1) / 2, z)) @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Rotation(a, 4, "Z"))
    put(bm, name + "bolts", [STEEL], M, 30)
    return port


def rod(a, b, r0, r1, mat, n=14):
    a, b = Vector(a), Vector(b)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r0, radius2=r1, depth=(b - a).length)
    return put(bm, "rod", [mat], Matrix.Translation((a + b) / 2) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4(), 50)


def barrel(M, port, out):
    """Graphite, collars, and a white lamp deep in its mouth."""
    at = lambda y, z=0.0: M @ Vector((0, y, port + z))
    rod(at(0.55), at(-out), 0.088, 0.078, STEEL, 28)
    for y in (out - 0.05, out - 0.30):
        rod(at(-y + 0.035), at(-y - 0.035), 0.108, 0.108, STEEL, 28)
    rod(at(-out - 0.001), at(-out - 0.006), 0.056, 0.056, LAMP, 24)


def order():
    """What it is all for: one sheet, held by one bolt. What was written on it has faded."""
    n, m = 60, 150
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m))
    w, h = (0.36, 1.0) if ANSWERS else (0.27, 0.76)
    x = u * w * (1 - 0.02 * v)
    fold = -0.030 * np.abs(u) - 0.045 * np.abs(((v * 3) % 1) - 0.5)
    y = fold - 0.10 * v ** 3 * (0.4 + 0.6 * u) - 0.05 * u * v
    z = -v * h
    P = np.stack([x, y, z], -1).reshape(-1, 3) + np.array(ORDER) + (0, 0, h / 2)
    shade = 1 - 0.22 * (np.abs(((v * 3) % 1) - 0.5) < 0.05) - 0.16 * (np.abs(u) < 0.05)
    for i, (z0, l) in enumerate(((0.20, 0.5), (0.34, 0.74), (0.41, 0.70), (0.48, 0.76), (0.55, 0.45), (0.80, 0.30))):
        on = (np.abs(v - z0) < 0.014) & (np.abs(u + 0.05) < l)
        shade = np.where(on, 0.74 if i else 0.64, shade)
    shade = shade * (0.80 if ANSWERS else 1.0)
    c = np.dstack([shade, shade, shade, np.full_like(shade, 1.0)]).reshape(-1, 4)
    mesh("order", P, grid(n, m), c, material("paper", 0.8, glow=0.16 if ANSWERS else 0.5))
    top = ORDER + Vector((0, 0, h / 2 - 0.03))
    rod(top + Vector((0, -0.07, 0)), top + Vector((0, 0.03, 0)), 0.035, 0.035, STEEL, 6)
    rod(top + Vector((0, 0.02, 0)), SPINE + Vector((0, 0, 0.45)), 0.022, 0.05, STEEL)


def far(x, y, s, lit, yaw):
    """Others of it, where the light ends."""
    for i, (dx, h, w) in enumerate(((0, 2.9, 1.2), (-0.9, 2.3, 1.0), (0.9, 2.4, 1.0), (-0.4, 3.9, 1.0), (0.5, 3.7, 1.0))):
        M = Matrix.Translation((x, y, -0.3)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation((dx, (-0.5 if i == 0 else 0.2 * i), 0)) @ Matrix.Rotation(math.radians(dx * 4), 4, "Y")
        bm = bmesh.new()
        k = w / 2
        pts = [(-k, -1), (k, -1), (k, h - 0.25), (k - 0.2, h), (-k + 0.2, h), (-k, h - 0.25)]
        a, b = ([bm.verts.new((p, y_, q)) for p, q in pts] for y_ in (0, 0.06))
        bm.faces.new(a)
        bm.faces.new(b[::-1])
        for j in range(6):
            bm.faces.new((a[j], b[j], b[(j + 1) % 6], a[(j + 1) % 6]))
        put(bm, "far", [DIM], M)
        if lit > i:
            rod(M @ Vector((0, -0.02, h - 1.25)), M @ Vector((0, -0.02, h - 0.75)), 0.030 * s, 0.030 * s, LAMP)


begin("#08090b")
STEEL = flat("steel", "#2b2e35", 0.34, 0.55, coat=0.3)
LAMP = flat("lamp", WHITE, glow=7.0)
DIM = flat("dim", "#1d1f22", 0.5, coat=0.3)
SPENT = flat("spent", "#15171b", 0.7)

for i, (name, w, h, at, more) in enumerate(PLATES):
    rest = stands(at)
    M = stands(at, more) if ANSWERS else rest
    port = plate(name, w, h, rest, M, 11 + i)
    if ANSWERS and name != "front":
        barrel(M, port, 0.52 + 0.10 * (i % 3))
    if ANSWERS and name == "crest":                           # gone up out of the picture
        continue
    # the arm that holds it
    a = M @ Vector((0, 0.10, port - 0.75))
    s = SPINE + Vector((0, 0, max(-0.6, min(1.6 if not ANSWERS else 0.45, (a.z - 1.6) * 0.7))))
    k = (a + s) / 2 + Vector((0, 0.25, -0.18))
    for p, q in ((a, k), (k, s)):
        rod(p, q, 0.055, 0.055, STEEL)
    rod(k + Vector((-0.09, 0, 0)), k + Vector((0.09, 0, 0)), 0.095, 0.095, STEEL, 20)
rod(SPINE + Vector((0, 0, -4)), SPINE + Vector((0, 0, 2.3 if not ANSWERS else 0.55)), 0.17, 0.13, STEEL, 20)
for z in np.arange(-1.0, 2.2 if not ANSWERS else 0.5, 0.32):
    rod(SPINE + Vector((0, 0, z - 0.05)), SPINE + Vector((0, 0, z + 0.05)), 0.22, 0.22, STEEL, 20)
order()
far(-4.6, 7.5, 1.15, 5 if ANSWERS else 1, -14)
far(4.9, 9.5, 1.15, 5 if ANSWERS else 1, 12)
far(1.9, 16.0, 1.2, 5 if ANSWERS else 1, 4)

if not ANSWERS:
    lamp(ORDER + Vector((0, -0.28, 0.0)), "#ffffff", 240, 0.12)
else:
    lamp(ORDER + Vector((0, 0.35, 0.2)), "#ffffff", 260, 0.2)
if not ANSWERS:
    lamp((0, 0.1, 3.3), "#ffffff", 260, 0.2)
lamp((-4.6, -6.5, 7.2), "#ffffff", 1700 if not ANSWERS else 1350, 2.2, (0, 0, 2.2), "AREA")
lamp((5.5, 3.2, 5.2), "#f0f5ff", 1500, 1.6, (0, 0, 2.6), "AREA")
lamp((4.5, -7.0, 1.0), "#ffffff", 260, 3.0, (0, 0, 1.6), "AREA")
air(0.005, "#e9eef5", ((-12, -3.0, -2), (12, 20, 9)), 0.3)
eye((1.15 if not ANSWERS else 0.55, -12.5, 1.75), (0.0, 0, 2.42), 74 if not ANSWERS else 68)


def shines(x, u, v):
    """The sheet lights the dark round it."""
    d = np.hypot(np.maximum(np.abs(u - 0.496) - 0.055, 0) * 800 / 900, np.maximum(np.abs(v - 0.497) - 0.070, 0))
    return 1 - (1 - np.clip(x, 0, 1)) * (1 - 0.62 * np.exp(-d / 0.035) - 0.20 * np.exp(-d / 0.13))[..., None]


shoot(SAID["out"], strokes=1.3, ink=0.30, bloom=0.16, calm=shines if ANSWERS else None)
