"""Props as sharp as units: every part keeps its own hard shape and is painted at the picture's own fineness, and a hull seen from
behind draws the ink line, in the same mesh, so that it costs no draw. For things made of parts with a paint each (`Thing.parts` in
parts.py); cliffs and stones stay with sculpt.py. bake(set, {name: (parts, triangles of its soft parts)}, paints, size)."""
import json
import math
import os
import random
import time

import numpy as np
import sculpt
from sculpt import BVHTree, Matrix, Nodes, Vector, bmesh, bpy, kit, lin

INK = 0.010  # metres
VARY = 1.0  # how unlike each other two parts of one paint are
GRAIN = {"wood": 1.0, "pale": 0.9, "bone": 0.5, "rope": 0.5, "cloth": -1, "sack": -1, "cream": -1}
PAINTED = {"blue": 1.0, "green": 1.0, "red": 0.9, "ochre": 0.9, "iron": 0.55, "dark": 0.3, "rust": 0.3}  # where rust comes through
MOSSY = {}  # how much moss grows on what
MOSS = ("#56754a", "#82995a")  # in its hollows, and in the light
LOOKS = [Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) for e, n in ((0.35, 14), (0.75, 12), (1.15, 8), (1.5, 2)) for a in [i * math.tau / n + e for i in range(n)]]


LOOKS_OF = {}  # of a piece one sees from one side only, or from all when the rest are not


def seen(pieces, floor=-0.01, looks=LOOKS):
    """Of each part the faces that somebody can see from above."""
    vs, fs, rng = [], [], random.Random(1)
    for bm in pieces:
        n = len(vs)
        bm.verts.index_update()
        vs += [v.co.copy() for v in bm.verts]
        fs += [[n + v.index for v in f.verts] for f in bm.faces]
    tree = BVHTree.FromPolygons(vs, fs)
    floor = floor if max(v.z for v in vs) > 0.05 else -99.0  # what hangs has its pivot above it
    for bm in pieces:
        gone = []
        for f in bm.faces:
            c, n = f.calc_center_median(), f.normal
            spots = [c] + [c.lerp(v.co, q) for v in f.verts for q in (0.55, 0.93)] + [c.lerp((a.co + b.co) / 2, 0.9) for a, b in ((e.verts[0], e.verts[1]) for e in f.edges)]
            v = [q.co for q in f.verts]
            for _ in range(min(60, int(f.calc_area() / 0.008))):  # a rug is seen between what stands on it
                i, a, b = rng.randrange(1, len(v) - 1), rng.random(), rng.random()
                a, b = (a, b) if a + b < 1 else (1 - a, 1 - b)
                spots.append(v[0] + (v[i] - v[0]) * a + (v[i + 1] - v[0]) * b)
            if not any(p.z > floor and d.dot(n) > 0.02 and tree.ray_cast(p + n * 0.0015, d)[0] is None for p in spots for d in looks):
                gone.append(f)
        bmesh.ops.delete(bm, geom=gone, context="FACES")


def shape(bm, soft):
    """A part as it is drawn. soft: triangles, if it is cloth or earth and not a thing with edges."""
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.0004)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if soft:
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(v.co.z for v in f.verts) < 0.004], context="FACES")
        me = bpy.data.meshes.new("s")
        bm.to_mesh(me)
        ob = bpy.data.objects.new("s", me)
        bpy.context.scene.collection.objects.link(ob)
        d = ob.modifiers.new("d", "DECIMATE")
        bm.faces.ensure_lookup_table()
        d.ratio, d.use_collapse_triangulate = min(1, soft / (2 * len(bm.faces))), True
        new = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bm.clear()
        bm.from_mesh(new)
        bpy.data.objects.remove(ob)
    else:
        bmesh.ops.dissolve_limit(bm, angle_limit=0.02, verts=bm.verts, edges=bm.edges)
    bm.normal_update()
    most = max(len(f.verts) for f in bm.faces)
    at = math.radians(75 if soft else 32)
    # a limb: many narrow faces in a round; its facets are no edges
    if not soft and most >= 5 and len(bm.faces) >= 8:
        at = math.radians(63)
    for e in bm.edges:
        e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < at
    for f in bm.faces:
        f.smooth = True


def frame(bm):
    """Its own axes, the longest first: grain and strokes run along it."""
    p = np.array([v.co for v in bm.verts])
    c = p.mean(0)
    _, _, a = np.linalg.svd(p - c, full_matrices=False)
    size = np.ptp((p - c) @ a.T, axis=0)
    return c, a[np.argsort(-size)], sorted(size)


DEEP = {}  # of a piece that stands in water: down to where one sees it


def body(name, parts, soft, paints, ink):
    """One piece: its mesh, and its hull."""
    rng = random.Random(name)
    skins = list(paints)
    bms = []
    for k, bm in parts:
        shape(bm, soft if len(bm.faces) > 1000 else 0)
        bms.append(bm)
    seen(bms, DEEP.get(name, -0.01), LOOKS_OF.get(name, LOOKS))
    whole, hull = bmesh.new(), bmesh.new()
    L = {n: whole.verts.layers.float_vector.new(n) for n in ("t_top", "t_body", "t_under", "t_edge", "own", "how")}
    L["lot"] = whole.verts.layers.float_vector.new("lot")
    tint = hull.faces.layers.int.new("skin")
    for (k, _), bm in zip(parts, bms):
        bm.faces.ensure_lookup_table()
        if not bm.faces:
            continue
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        c, ax, size = frame(bm)
        lot = Vector((rng.uniform(-1, 1) * VARY, rng.uniform(0, 40), rng.uniform(0, 1)))
        skin = skins[k]
        rows = [Vector(tuple(lin(q))[:3]) for q in paints[skin]]
        how = Vector((GRAIN.get(skin, 0.0), PAINTED.get(skin, 0.0), MOSSY.get(skin, 0.0)))
        new = {}
        for v in bm.verts:
            w = new[v] = whole.verts.new(v.co)
            for n, q in zip(("t_top", "t_body", "t_under", "t_edge"), rows):
                w[L[n]] = q
            w[L["own"]], w[L["how"]], w[L["lot"]] = Vector((ax @ (np.array(v.co) - c))) + Vector((lot.y, 0, 0)), how, lot
        sharp = {frozenset(e.verts) for e in bm.edges if not e.smooth}
        for f in bm.faces:
            whole.faces.new([new[v] for v in f.verts]).smooth = True
        for e in bm.edges:
            if frozenset(e.verts) in sharp:
                whole.edges.get((new[e.verts[0]], new[e.verts[1]])).smooth = False
        if ink and size[1] > 0.045 and size[0] > 0.02:  # none round what is laid on as a pattern
            off = min(INK, size[1] * 0.10)
            out = {}
            for v in bm.verts:
                n = Vector()
                for q in v.link_faces:
                    if all(q.normal.dot(o) < 0.98 for o in out.get(v, ())):
                        n += q.normal
                        out.setdefault(v, []).append(q.normal)
                n.normalize()
                out[v] = hull.verts.new(v.co + n * off / max(0.5, min(n.dot(q.normal) for q in v.link_faces)))
            for f in bm.faces:
                if f.normal.z < 0.82:  # one sees the back of a hull: never of what looks up, for the camera looks down by 36 degrees at least
                    hull.faces.new([out[v] for v in reversed(f.verts)])[tint] = k
    for b in (whole, hull):
        b.normal_update()  # or a hollow side is filled by its chord
        bmesh.ops.triangulate(b, faces=b.faces)
    return whole, hull


def paint(mat, what):
    k = Nodes(mat)
    out = k.n("OutputMaterial")

    def attr(n):
        a = k.n("Attribute")
        a.attribute_name = n
        return a.outputs["Vector"]

    def parted(v):
        s = k.n("SeparateXYZ")
        k.put(v, s.inputs[0])
        return s.outputs

    def bevel(r):
        b = k.n("Bevel", samples=8)
        b.inputs["Radius"].default_value = r
        return b.outputs[0]
    if what == "normal":
        s = k.n("BsdfDiffuse")
        k.put(bevel(0.014), s.inputs["Normal"])
        k.put(s.outputs[0], out.inputs[0])
        return
    e = k.n("Emission")
    k.put(e.outputs[0], out.inputs[0])
    g = k.n("NewGeometry")
    own, how, lot = attr("own"), parted(attr("how")), parted(attr("lot"))

    def streak(scale, *stretch, detail=1.5):
        m, t = k.n("VectorMath", operation="MULTIPLY"), k.n("TexNoise")
        k.put(own, m.inputs[0])
        m.inputs[1].default_value = stretch
        k.put(m.outputs[0], t.inputs["Vector"])
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = scale, detail
        return t.outputs[0]
    up = k.math("ADD", parted(g.outputs["Normal"])[2], k.math("MULTIPLY", streak(1.6, 0.5, 1.6, 1.6), 0.55))
    c = k.mix(attr("t_under"), attr("t_body"), k.range(up, -0.28, 0.12))
    c = k.mix(c, attr("t_top"), k.range(up, 0.42, 0.86))
    # no two boards alike
    c = k.mix(c, k.mix(lin("#c3bccb"), lin("#fff6e6"), k.range(lot[0], -1, 1)), 1.0, "MULTIPLY")
    # one broad stroke, its border clear
    c = k.mix(c, k.mix(lin("#d3d0da"), lin("#ffffff"), k.range(streak(2.2, 0.35, 1.5, 1.5, detail=2.5), 0.46, 0.53)), k.range(how[0], -1, 0, 0.2, 0.8), "MULTIPLY")  # on cloth it would be camouflage
    # grain: few dark lines along the board, each with a light lip
    q = streak(3.2, 0.16, 3.4, 3.4, detail=1.0)
    off = k.math("ABSOLUTE", k.math("SUBTRACT", q, 0.5))
    c = k.mix(c, attr("t_under"), k.math("MULTIPLY", k.range(off, 0.006, 0.014, 0.62, 0.0), how[0]))
    c = k.mix(c, attr("t_edge"), k.math("MULTIPLY", k.range(k.math("ABSOLUTE", k.math("SUBTRACT", q, 0.525)), 0.004, 0.010, 0.40, 0.0), how[0]))

    def ao(dist):  # by the true side: by the smooth one a round thing would lie in the shade of its own facets
        a = k.n("AmbientOcclusion", samples=8)
        a.inputs["Distance"].default_value = dist
        k.put(g.outputs["True Normal"], a.inputs["Normal"])
        return a.outputs["AO"]
    near, mid = ao(0.05), ao(0.30)
    b = k.n("VectorMath", operation="DOT_PRODUCT")
    k.put(bevel(0.030), b.inputs[0])
    k.put(g.outputs["Normal"], b.inputs[1])
    bend = k.range(b.outputs["Value"], 0.999, 0.93)
    convex = k.range(near, 0.72, 0.90)
    chips = streak(7.0, 1.0, 1.0, 1.0, detail=3.0)
    # rust where paint is knocked off: beside edges and in corners
    bad = k.math("MULTIPLY", k.range(k.math("ADD", chips, k.math("ADD", k.math("MULTIPLY", bend, 0.13), k.range(mid, 0.35, 0.85, 0.12, 0.0))), 0.665, 0.685), how[1])
    c = k.mix(c, k.mix(lin("#6b4539"), lin("#94634b"), k.range(chips, 0.60, 0.72)), k.math("MULTIPLY", bad, 0.85))
    # a stroke along what sticks out, broken here and there
    c = k.mix(c, attr("t_edge"), k.math("MULTIPLY", k.math("MULTIPLY", k.range(bend, 0.25, 0.45), convex), k.range(streak(3.0, 1.0, 1.0, 1.0), 0.36, 0.44, 0.35, 0.95)))
    if MOSSY:  # in few clear patches on what looks up, and out of the joints
        z = parted(g.outputs["Normal"])[2]
        grows = k.math("ADD", k.math("MULTIPLY", k.noise(1.5, 1.5), 0.55), k.math("ADD", k.range(z, 0.25, 0.95, 0.0, 0.265), k.range(mid, 0.45, 0.95, 0.20, 0.0)))
        c = k.mix(c, k.mix(lin(MOSS[0]), lin(MOSS[1]), k.range(z, 0.35, 0.95)), k.math("MULTIPLY", k.range(grows, 0.605, 0.630), how[2]))
    shade = k.math("MULTIPLY", k.range(mid, 0.15, 0.95, 0.50, 1.0), k.range(ao(1.2), 0.1, 0.9, 0.66, 1.0))
    shade = k.math("MULTIPLY", shade, k.range(near, 0.50, 0.72, 0.42, 1.0))  # a line in seams
    shade = k.math("MULTIPLY", shade, k.range(parted(g.outputs["Position"])[2], 0.0, 0.5, 0.80, 1.0))
    m = k.n("CombineColor")
    for i in range(3):
        k.put(k.math("POWER", shade, (1.25, 1.1, 0.76)[i]), m.inputs[i])
    k.put(k.mix(c, m.outputs[0], 1.0, "MULTIPLY"), e.inputs[0])


def weigh(ob):
    """More of the picture for what looks up, less for what looks down."""
    me = ob.data
    uv = me.uv_layers.active.data
    at = np.empty(len(uv) * 2, np.float32)
    uv.foreach_get("uv", at)
    at = at.reshape(-1, 2)
    z = np.empty(len(me.polygons) * 3, np.float32)
    me.polygons.foreach_get("normal", z)
    area = np.array([p.area for p in me.polygons])
    to = list(range(len(me.polygons)))

    def root(i):
        while to[i] != i:
            to[i] = to[to[i]]
            i = to[i]
        return i
    at_edge = {}
    for p in me.polygons:
        q = [(me.loops[i].vertex_index, round(float(at[i][0]), 5), round(float(at[i][1]), 5)) for i in p.loop_indices]
        for a, b in zip(q, q[1:] + q[:1]):
            to[root(p.index)] = root(at_edge.setdefault(frozenset((a, b)), p.index))
    lot = np.array([root(i) for i in range(len(to))])
    up = np.bincount(lot, z[2::3] * area, len(to)) / np.maximum(np.bincount(lot, area, len(to)), 1e-9)
    size = np.interp(up, [-0.5, -0.1, 0.1, 0.5], [0.4, 0.8, 1.0, 1.4])[np.repeat(lot, 3)]
    uv.foreach_set("uv", (at * size[:, None]).astype(np.float32).ravel())
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", scale=True, margin_method="FRACTION", margin=0.0008, shape_method="AABB")
    bpy.ops.object.mode_set(mode="OBJECT")


def bake(set_name, all_, paints, size=4096, samples=12, ink=True):
    t0 = time.time()
    kit.engine(samples)
    if kit.QUICK:
        size //= 2
    names, whole, hulls = list(all_), bmesh.new(), []
    layer = whole.faces.layers.int.new("piece")
    for i, n in enumerate(names):
        b, h = body(n, *all_[n], paints, ink)
        print("  %-14s %5d and %5d of ink" % (n, len(b.faces), len(h.faces)), flush=True)
        b.transform(Matrix.Translation((kit.SPREAD * i, 0, 0)))
        me = bpy.data.meshes.new(n)
        b.to_mesh(me)
        was = len(whole.faces)
        whole.from_mesh(me)
        whole.faces.ensure_lookup_table()
        for f in whole.faces[was:]:
            f[layer] = i
        hulls.append(h)
    me = bpy.data.meshes.new("all")
    whole.to_mesh(me)
    ob = bpy.data.objects.new("all", me)
    bpy.context.scene.collection.objects.link(ob)
    kit.unwrap(ob, 0.0008)
    weigh(ob)
    uv = me.uv_layers.active.data
    at = np.empty(len(uv) * 2, np.float32)
    uv.foreach_get("uv", at)
    at = at.reshape(-1, 2)
    strip = 24 / size * (1 if ink else 0)  # at the foot of the picture: a dark tone of each paint, for the ink
    at[:, 1] = strip + at[:, 1] * (1 - strip)
    at[:, 0] *= 1 - strip
    uv.foreach_set("uv", at.ravel())
    t, co = at.reshape(-1, 3, 2), np.array([v.co for v in me.vertices])[np.array([p.vertices for p in me.polygons])]
    area = np.linalg.norm(np.cross(co[:, 1] - co[:, 0], co[:, 2] - co[:, 0]), axis=1).sum() / 2
    a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    used = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum() / 2
    print(f"  {area:.0f} m2, {used * 100:.0f}% used, {size * math.sqrt(used / area):.0f} dots a metre, {time.time() - t0:.0f}s", flush=True)
    mat = bpy.data.materials.new("all")
    me.materials.clear()
    me.materials.append(mat)
    bk = bpy.context.scene.render.bake
    bk.use_selected_to_active, bk.margin = False, 4
    got = {}
    shapes = os.environ.get("SHAPES") == "1"  # only the mesh anew, when its pictures stay as they are
    for what in ("colour", "normal") if not shapes else ():
        img = kit.image(what, size if what == "colour" else size // 2)
        paint(mat, what)
        i = mat.node_tree.nodes.new("ShaderNodeTexImage")
        i.image = img
        mat.node_tree.nodes.active = i
        bpy.context.scene.cycles.samples = samples if not kit.QUICK else 3
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.bake(type="NORMAL" if what == "normal" else "EMIT", use_clear=True)
        got[what] = kit.pixels(img)
        print(f"  {what} {time.time() - t0:.0f}s", flush=True)
    skins = list(paints)
    if not shapes:
        c, n = kit.srgb(got["colour"][..., :3]), got["normal"]
    if ink and not shapes:
        for i, s in enumerate(skins):
            dark = np.array([int(paints[s][2][j:j + 2], 16) / 255 for j in (1, 3, 5)]) * 0.78
            c[-20:, i * 24:i * 24 + 24] = dark
        n[-12:] = (0.5, 0.5, 1.0, 1.0)
    if not shapes:
        kit.write(set_name, np.dstack([c, np.zeros(c.shape[:2])]))
        kit.write(set_name + "_n", np.dstack([n[..., 0], n[..., 1], np.full(n.shape[:2], 0.95), np.zeros(n.shape[:2])]))
    obs = kit.split(ob, names)
    for o, h in zip(obs, hulls):
        if not ink or not h.faces:
            continue
        b = bmesh.new()
        b.from_mesh(o.data)
        l, tint = b.loops.layers.uv.active, h.faces.layers.int["skin"]
        new = {v: b.verts.new(v.co) for v in h.verts}
        for f in h.faces:
            q = b.faces.new([new[v] for v in f.verts])
            q.smooth = True
            for p in q.loops:
                p[l].uv = ((f[tint] * 24 + 12 + p.vert.co.x * 0.4) / size, (8 + p.vert.co.y * 0.4 + p.vert.co.z * 0.3) / size)
        b.to_mesh(o.data)
        b.free()
    kit.export(set_name, obs)
    print(f"{set_name} done {time.time() - t0:.0f}s", flush=True)


def bake_all(name, all_, paints, size, sizes_to=None, ink=None):
    """all_: name -> (make, triangles of its soft parts). How large each is goes to sizes_to, y to the south."""
    sculpt.begin()
    made, sizes = {}, {}
    for n, (make, soft) in all_.items():
        parts = make().parts
        p = [v.co for _, bm in parts for v in bm.verts]
        sizes[n] = [round(float(q), 2) for q in (min(v.x for v in p), -max(v.y for v in p), max(v.x for v in p), -min(v.y for v in p), max(v.z for v in p))]
        if sizes_to and n.startswith("low_") and sizes[n][4] > 0.35:
            raise SystemExit("%s is %.2f high: one walks there" % (n, sizes[n][4]))
        if sizes_to and n.startswith("low_"):  # its lower half would count as height
            for _, bm in parts:
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -0.03), plane_no=(0, 0, 1), clear_inner=True)
            parts = [(k, bm) for k, bm in parts if bm.faces]
        made[n] = (parts, soft)
    if sizes_to:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), sizes_to), "w") as f:
            f.write("{\n" + ",\n".join(json.dumps(n) + ": " + json.dumps(q) for n, q in sizes.items()) + "\n}\n")
    bake(name, made, paints, size, ink=sizes_to is not None if ink is None else ink)
