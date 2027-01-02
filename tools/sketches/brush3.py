"""Sketches of beings, drawn with real light: shapes by script, Blender's Cycles for the light that goes through gills and wings, then our brush
over the picture (flat strokes, edges kept, an ink line). For stills the owner decides on, not for the game.
python3.13 tools/sketches/<name>.py out=<png> [way=1] [quick]"""
import math
import sys

import bpy
import numpy as np
from PIL import Image
from scipy import ndimage

SAID = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
QUICK = "quick" in sys.argv
SIZE = (800, 900)


def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)) + (1.0,)


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def begin(dark="#0b0a0c"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = 24 if QUICK else 36
    s.cycles.use_denoising = True
    s.cycles.max_bounces, s.cycles.transparent_max_bounces = 7, 24
    k = 0.75 if QUICK else 1.25
    s.render.resolution_x, s.render.resolution_y = int(SIZE[0] * k), int(SIZE[1] * k)
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = lin(dark)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    s.world = w
    return s


def material(name, rough=0.6, through=0.0, glow=0.0, wet=0.0, tint=None):
    """Takes its colour from the points ("col", a = how much it glows). through: how much light passes."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    c = n.new("ShaderNodeVertexColor")
    c.layer_name = "col"
    d = n.new("ShaderNodeBsdfPrincipled")
    d.inputs["Roughness"].default_value = rough
    d.inputs["Specular IOR Level"].default_value = 0.25 + 0.5 * wet
    d.inputs["Coat Weight"].default_value = wet
    d.inputs["Coat Roughness"].default_value = 0.22
    l.new(c.outputs[0], d.inputs["Base Color"])
    last = d.outputs[0]
    if through:
        t = n.new("ShaderNodeBsdfTranslucent")
        if tint:
            x = n.new("ShaderNodeMixRGB")
            x.blend_type = "MULTIPLY"
            x.inputs[0].default_value = 1.0
            x.inputs[2].default_value = lin(tint)
            l.new(c.outputs[0], x.inputs[1])
            l.new(x.outputs[0], t.inputs[0])
        else:
            l.new(c.outputs[0], t.inputs[0])
        a = n.new("ShaderNodeMixShader")
        a.inputs[0].default_value = through
        l.new(last, a.inputs[1])
        l.new(t.outputs[0], a.inputs[2])
        last = a.outputs[0]
    if glow:
        e = n.new("ShaderNodeEmission")
        l.new(c.outputs[0], e.inputs[0])
        k = n.new("ShaderNodeMath")
        k.operation = "MULTIPLY"
        k.inputs[1].default_value = glow
        l.new(c.outputs[1], k.inputs[0])
        l.new(k.outputs[0], e.inputs[1])
        a = n.new("ShaderNodeAddShader")
        l.new(last, a.inputs[0])
        l.new(e.outputs[0], a.inputs[1])
        last = a.outputs[0]
    l.new(last, out.inputs[0])
    return m


def mesh(name, V, F, col, mat, smooth=True):
    """col: (n, 3) in sRGB 0..1, or (n, 4) with the glow."""
    me = bpy.data.meshes.new(name)
    V, F = np.asarray(V, np.float32).reshape(-1, 3), np.asarray(F, np.int32)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.ravel())
    k = F.shape[1]
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(len(F), dtype=np.int32) * k)
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.full(len(F), smooth))
    c = np.zeros((len(V), 4), np.float32)
    col = np.asarray(col, np.float32).reshape(len(V), -1)
    c[:, :3] = np.where(col[:, :3] <= 0.04045, col[:, :3] / 12.92, ((np.clip(col[:, :3], 0, 1) + 0.055) / 1.055) ** 2.4)
    if col.shape[1] == 4:
        c[:, 3] = col[:, 3]
    a = me.color_attributes.new("col", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", c.ravel())
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def grid(nu, nv, closed=False):
    """Faces of a surface whose points lie row by row: nv rows of nu."""
    i, j = np.meshgrid(np.arange(nu if closed else nu - 1), np.arange(nv - 1))
    a = j * nu + i
    b = j * nu + (i + 1) % nu
    return np.stack([a, b, b + nu, a + nu], -1).reshape(-1, 4)


def tone(*c):
    """Colours of sRGB hex, as an array."""
    return np.array([[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)] for h in c])


def ramp(t, stops, cols):
    C = tone(*cols)
    return np.stack([np.interp(t, stops, C[:, k]) for k in range(3)], -1)


_vol = np.random.default_rng(3).random((48, 48, 48)).astype(np.float32)


def noise(P, size, seed=0, octaves=3):
    out, a, s = np.zeros(len(P)), 1.0, 0.0
    for o in range(octaves):
        out += a * ndimage.map_coordinates(_vol, (np.asarray(P).T / size * 2 ** o + seed * 5.17 + o * 9.1), order=1, mode="grid-wrap")
        s += a
        a *= 0.5
    return (out / s - 0.5) * 2


def lamp(at, colour, power, size=0.3, to=None, kind="POINT"):
    d = bpy.data.lights.new("l", kind)
    d.color, d.energy = lin(colour)[:3], power
    if kind == "POINT":
        d.shadow_soft_size = size
    elif kind == "AREA":
        d.size = size
    ob = bpy.data.objects.new("l", d)
    ob.location = at
    ob.visible_camera = False
    if to is not None:
        from mathutils import Vector
        ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(ob)
    return ob


def eye(at, to, lens=50, blur=0.0, focus=None, shift=(0, 0)):
    from mathutils import Vector
    c = bpy.data.cameras.new("c")
    c.lens, c.sensor_width = lens, 36
    c.sensor_fit = "VERTICAL"
    c.sensor_height = 36
    c.shift_x, c.shift_y = shift
    if blur:
        c.dof.use_dof, c.dof.aperture_fstop, c.dof.focus_distance = True, blur, focus
    ob = bpy.data.objects.new("c", c)
    ob.location = at
    ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.scene.camera = ob


def air(density, colour="#ffffff", box=((-8, -8, -1), (8, 8, 9)), way=0.35):
    """Mist, so that light has a body."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.object
    lo, hi = np.array(box[0], float), np.array(box[1], float)
    ob.location, ob.scale = (lo + hi) / 2, hi - lo
    m = bpy.data.materials.new("air")
    m.use_nodes = True
    n = m.node_tree.nodes
    n.clear()
    o, v = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeVolumeScatter")
    v.inputs["Color"].default_value, v.inputs["Density"].default_value, v.inputs["Anisotropy"].default_value = lin(colour), density, way
    m.node_tree.links.new(v.outputs[0], o.inputs["Volume"])
    ob.data.materials.append(m)


def shoot(out, strokes=3.0, ink=0.5, bloom=0.35, lift=1.0, calm=None):
    s = bpy.context.scene
    raw = out + ".raw.png"
    s.render.filepath = raw
    s.render.image_settings.color_depth = "16"
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(raw)
    w, h = im.size
    x = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3]
    k = w / 1200
    # light that runs over
    bright = np.clip(x - 0.62, 0, None)
    halo = sum(ndimage.gaussian_filter(bright, (r * k, r * k, 0)) for r in (6, 20, 60)) / 3
    x = 1 - (1 - np.clip(x * lift, 0, 1)) * (1 - np.clip(halo * bloom * 3, 0, 1))
    x = kuwahara(x, strokes * k)
    grey = x @ np.array((0.3, 0.6, 0.1), np.float32)
    if ink:      # a dark line where tones break
        g = ndimage.gaussian_filter(grey, 1.1 * k)
        d = ndimage.gaussian_filter(grey, 2.6 * k) - g
        x = x * (1 - ink * ease(0.012, 0.055, d))[..., None]
    if calm is not None:
        x = calm(x, *np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)))
    Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).resize(SIZE, Image.LANCZOS).save(out)


def kuwahara(x, r):
    """Strokes: each place leans on the calmest of eight neighbours round it."""
    if r < 0.8:
        return x
    grey = x @ np.array((0.3, 0.6, 0.1), np.float32)
    m = ndimage.gaussian_filter(x, (r * 0.60, r * 0.60, 0))
    v = np.maximum(ndimage.gaussian_filter(grey ** 2, r * 0.60) - ndimage.gaussian_filter(grey, r * 0.60) ** 2, 0)
    out, w = np.zeros_like(x), np.zeros(grey.shape, np.float32)
    for a in np.arange(8) * math.pi / 4:
        off = (math.sin(a) * r * 1.15, math.cos(a) * r * 1.15)
        k = 1 / (1e-5 + ndimage.shift(v, off, order=1, mode="nearest")) ** 2.5
        for c in range(3):
            out[..., c] += k * ndimage.shift(m[..., c], off, order=1, mode="nearest")
        w += k
    return out / w[..., None]
