"""A unit of the HD kit: parts, bones and clips in, art3d/units_hd/<name>.glb with its three pictures out."""
import json
import math
import os
import time

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from PIL import Image

import bake
import paint

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "art3d", "units_hd")
FPS = 30
DRAFT = False



def ease(t, *keys):
    """A value through (time, value[, how]) keys. how: "in" gathers speed, "out" loses it, "line", or both (unset)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            s = (t - a[0]) / max(b[0] - a[0], 1e-6)
            how = b[2] if len(b) > 2 else ""
            s = {"in": s * s * s, "out": 1 - (1 - s) ** 3, "line": s}.get(how, s * s * (3 - 2 * s))
            return a[1] + (b[1] - a[1]) * s
    return keys[-1][1]


def wave(t, turns=1, phase=0.0):
    return math.sin(2 * math.pi * (t * turns + phase))


def settle(t, start, strength=1.0, speed=5.0, damp=6.0):
    """What still shakes after a blow at `start` (both in the clip's own seconds)."""
    return 0.0 if t < start else strength * math.sin((t - start) * speed * 2 * math.pi) * math.exp(-(t - start) * damp)


def frame(d, side):
    d = d.normalized()
    s = (side - d * side.dot(d)).normalized()
    return Matrix((d, s, d.cross(s))).transposed()


def stride_foot(t, stride, stand=0.5, lift=0.12, front=0.5, roll=(-10, 40), curl=30):
    """A foot over one step of a gait, t from 0 to 1: (forward, up, pitch in degrees, +: toes down). On the ground for `stand`
    of the time, going back evenly, so that it does not slide. front: how much of the step lies before the hip.
    A walk stands 0.6, a trot 0.45, a run 0.3. Legs one after the other are the same with another t."""
    t %= 1.0
    far = stride * stand
    a, b = far * front, far * (front - 1)
    if t < stand:
        s = t / stand
        return a - far * s, 0.25 * lift * max(0.0, s - 0.7) ** 1.2 * 3, ease(s, (0, roll[0]), (0.2, 0), (0.65, 0), (1, roll[1]))
    s = (t - stand) / (1 - stand)
    return ease(s, (0, b), (0.82, a * 1.15), (1, a)), ease(s, (0, 0.18 * lift), (0.4, lift), (0.8, 0.4 * lift), (1, 0)), ease(s, (0, roll[1]), (0.35, roll[1] + curl), (0.8, roll[0] * 1.5), (1, roll[0]))


class Pose:
    """Where the bones are in one moment. Set parents before children; every bone's axes are the model's."""

    def __init__(self, bones):
        self.bones = bones
        self.r = {b: Matrix.Identity(3) for b in bones}
        self.p = {b: Vector() for b in bones}
        self.s = {b: (1, 1, 1) for b in bones}

    def turn(self, bone, x=0, y=0, z=0):
        """Adds degrees about the model's axes: +y nods forward, +z turns left, +x leans right (its left side up)."""
        for ax, a in (("X", x), ("Y", y), ("Z", z)):
            if a:
                self.r[bone] = Matrix.Rotation(math.radians(a), 3, ax) @ self.r[bone]
        return self

    def move(self, bone, x=0, y=0, z=0):
        self.p[bone] = self.p[bone] + Vector((x, y, z))
        return self

    def size(self, bone, s):
        self.s[bone] = (s, s, s) if np.isscalar(s) else s
        return self

    def rest(self, bone):
        return Vector(self.bones[bone][0])

    def world(self, bone):
        """(turn, place) in the model."""
        at, up = self.bones[bone]
        if up is None:
            return self.r[bone].copy(), Vector(at) + self.p[bone]
        R, P = self.world(up)
        return R @ self.r[bone], P + R @ (Vector(at) - self.rest(up) + self.p[bone])

    def point(self, bone, at):
        """Where a point of the resting model is now that `bone` has moved it."""
        R, P = self.world(bone)
        return P + R @ (Vector(at) - self.rest(bone))

    def to(self, bone, R):
        """Turns the bone so that it stands as R in the model, whatever its parents do."""
        up = self.bones[bone][1]
        self.r[bone] = (self.world(up)[0].transposed() if up else Matrix.Identity(3)) @ R
        return self

    def put(self, bone, place, R=None):
        """Stands the bone at a place of the model, whatever it hangs from."""
        at, up = self.bones[bone]
        if R is not None:
            self.to(bone, R)
        U, P = self.world(up)
        self.p[bone] = U.transposed() @ (Vector(place) - P) - (Vector(at) - self.rest(up))
        return self

    def reach(self, upper, lower, end, target, pole):
        """Two bones that bring `end` (a bone) to `target`; the joint points toward `pole` (a direction). Folded past a right angle a limb
        does not turn over about its own length: the side of each bone is worked out, not taken from the pole."""
        A, B, C = self.rest(upper), self.rest(lower), self.rest(end)
        at = self.world(upper)[1]
        l1, l2 = (B - A).length, (C - B).length
        way = Vector(target) - at
        d = min(max(way.length, abs(l1 - l2) + 1e-3), (l1 + l2) * 0.999)
        way = way.normalized() if way.length > 1e-6 else Vector((0, 0, -1))
        pole = Vector(pole)
        side = (pole - way * pole.dot(way)).normalized()
        a = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
        x, y = math.cos(a) * l1, math.sin(a) * l1
        full = (C - A).normalized()
        bent = (B - A) - full * (B - A).dot(full)
        self.to(upper, frame(way * x + side * y, side * x - way * y) @ frame(B - A, bent).transposed())
        self.to(lower, frame(way * (d - x) - side * y, side * (d - x) + way * y) @ frame(C - B, bent).transposed())
        return self


def fly(p, bone, s, start, frm, vel, spin, floor=0.08, g=9.0, R0=None, end=None):
    """(The Blight's.) A piece torn off: thrown from frm with vel, spinning (degrees a second about x, y, z), it bounces once and lies."""
    u = s - start
    if u <= 0:
        return
    x, y, z = frm
    vx, vy, vz = vel
    tb = (vz + math.sqrt(max(vz * vz + 2 * g * max(z - floor, 0.0), 0))) / g           # when it lands
    lie = tb + 0.34
    v = min(u, lie)
    if u < tb:
        at = Vector((x + vx * u, y + vy * u, z + vz * u - g * u * u / 2))
    else:
        w = min(u - tb, 0.34)
        k = 1 - (1 - w / 0.34) ** 2
        at = Vector((x + vx * (tb + 0.12 * k), y + vy * (tb + 0.12 * k), floor + 0.07 * max(0, math.sin(math.pi * min(w / 0.24, 1)))))
    a = v if v < tb else tb + (1 - (1 - (v - tb) / 0.34) ** 2) * 0.12
    R = Matrix.Rotation(math.radians(spin[2] * a), 3, "Z") @ Matrix.Rotation(math.radians(spin[1] * a), 3, "Y") @ Matrix.Rotation(math.radians(spin[0] * a), 3, "X") @ (R0 or Matrix.Identity(3))
    if end is not None:       # how it comes to lie
        k = min(u / lie, 1)
        k = k * k * (3 - 2 * k)
        R = R.to_quaternion().slerp(end.to_quaternion(), k).to_matrix()
    p.put(bone, at, R)


def tear(p, s, at, pieces):
    """Throws pieces of a body: (bone, velocity, spin, height it lies at, how it lies). at: a dict the clip keeps, filled at its start."""
    if s <= 0.02:
        for b, *_ in pieces:
            at[b] = (p.world(b)[1].copy(), p.world(b)[0].copy())
    for b, vel, spin, floor, end in pieces:
        fly(p, b, s, 0.02, at[b][0], [0.72 * v for v in vel], spin, floor, 9.0, at[b][1], end)


def hang(poses, seconds, chain, loop, stiff=60.0, damp=9.0, weight=9.0, wind=(0, 0, 0), limit=60, floor=None):
    """Lets bones trail behind what they hang from: a chain of (bone, resting point of its end), parents first."""
    n = len(poses) - 1
    dt = seconds / n
    subs = 4
    for bone, tip in chain:
        up = poses[0].bones[bone][1]
        rest = Vector(tip) - poses[0].rest(bone)
        size = rest.length
        frames = []
        for p in poses:
            R, _ = p.world(up)
            own = p.r[bone]
            frames.append((p.world(bone)[1], R @ own @ rest))
        x = frames[0][0] + frames[0][1]
        v = Vector()
        out = [None] * (n + 1)
        for lap in range(4 if loop else 1):
            for k in range(n + 1):
                a, aim = frames[k]
                if k:
                    a0, aim0 = frames[k - 1]
                    for s in range(subs):
                        f = (s + 1) / subs
                        at, want = a0.lerp(a, f), aim0.lerp(aim, f)
                        force = (at + want - x) * stiff + Vector((0, 0, -weight)) + Vector(wind) - v * damp
                        v += force * dt / subs
                        y = x + v * dt / subs
                        d = y - at
                        ang = d.angle(want, 0.0)
                        if ang > math.radians(limit):
                            d = want.normalized().slerp(d.normalized(), math.radians(limit) / ang)
                        d = d.normalized() * size
                        if floor is not None and (at + d).z < floor:
                            d.z = floor - at.z
                            d = d.normalized() * size
                        v = (at + d - x) / (dt / subs)
                        x = at + d
                out[k] = (x - a).normalized()
        if loop:
            out[0] = out[n]
        for k, p in enumerate(poses):
            R, _ = p.world(up)
            own = R @ p.r[bone]
            q = (own @ rest).normalized().rotation_difference(out[k]).to_matrix()
            p.r[bone] = R.transposed() @ q @ own


class Model:
    finish = None      # what paints the pictures, unless it is paint.finish

    def __init__(self, name, faction, ground=True, size=1024):
        """size: of the finished pictures; they are baked twice as large."""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.name, self.faction, self.ground, self.size = name, faction, ground, size if DRAFT else size * 2
        self.parts, self.clips = [], []
        self.bones = {"root": ((0, 0, 0), None)}
        self.info = {}
        self.fps = FPS
        self.zoom = 1.0      # the finished unit so much larger, clips and stride with it

    def bone(self, name, at, parent="root"):
        self.bones[name] = (tuple(at), parent)
        if name.endswith(".L"):
            self.bones[name[:-2] + ".R"] = ((at[0], -at[1], at[2]), parent[:-2] + ".R" if parent.endswith(".L") else parent)

    def add(self, *parts, bone=None):
        for p in parts:
            if isinstance(p, (list, tuple)):
                self.add(*p, bone=bone)
                continue
            if bone:
                p.bone = bone
            self.parts.append(p)

    def clip(self, name, seconds, fn, loop=False, after=None, **info):
        """fn(pose, t) sets a pose, t from 0 to 1; after(poses, seconds) then goes over all of them (see hang)."""
        self.clips.append((name, seconds, fn, loop, after, info))

    def poses(self, seconds, fn, after=None):
        n = max(2, round(seconds * self.fps))
        out = []
        for k in range(n + 1):
            p = Pose(self.bones)
            fn(p, k / n)
            out.append(p)
        if after:
            after(out, seconds)
        return out

    def build(self, textures=True):
        t0 = time.time()
        bake.QUICK = DRAFT
        os.makedirs(OUT, exist_ok=True)
        low = bake.Low(self.parts)
        V, T, N, UV, who = low.mesh()
        self.box = V.min(0) * self.zoom, V.max(0) * self.zoom
        self.tris = len(T)
        print(f"{self.name}: {len(self.parts)} parts ({sum(len(p.skins) for p in self.parts)} with what is baked on them), {len(T)} triangles, "
              f"high {sum(sum(len(f) - 2 for f in p.hi.f) for p in self.parts)}, {len(self.bones)} bones")
        if textures:
            m = bake.bake(low, self.size, self.ground, rays=32 if DRAFT else 96)
            pics = (self.finish or paint.finish)(low, m, V[:, 2].max())
            os.makedirs(os.path.join(OUT, "raw"), exist_ok=True)
            for tag, x in zip("anm", pics):   # pack.gd makes of them what the card reads
                if x is None:
                    continue
                im = Image.fromarray(np.flipud(x))
                if tag == "m":
                    im = Image.fromarray(np.asarray(im).reshape(im.height // 2, 2, im.width // 2, 2, 4).mean((1, 3)).astype(np.uint8))
                im.save(os.path.join(OUT, "raw", f"{self.name}_{tag}.png"), compress_level=1)
        self._write(V, T, N, UV, who)
        lo, hi = self.box
        kb = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT) if f.startswith(self.name + ".")) // 1024
        print(f"  x {lo[0]:.2f}..{hi[0]:.2f}, y {lo[1]:.2f}..{hi[1]:.2f}, z {lo[2]:.2f}..{hi[2]:.2f}, {kb} KB, {time.time() - t0:.0f} s")
        self._index()

    def _write(self, V, T, N, UV, who):
        sc = bpy.context.scene
        sc.render.fps = self.fps
        me = bpy.data.meshes.new(self.name)
        me.from_pydata((V * self.zoom).tolist(), [], T.tolist())
        me.uv_layers.new(name="uv").data.foreach_set("uv", UV.ravel())
        me.polygons.foreach_set("use_smooth", [True] * len(T))
        me.normals_split_custom_set(N.reshape(-1, 3).tolist())
        mat = bpy.data.materials.new("hd")
        me.materials.append(mat)
        ob = bpy.data.objects.new(self.name, me)
        sc.collection.objects.link(ob)
        ad = bpy.data.armatures.new("rig")
        arm = bpy.data.objects.new("rig", ad)
        sc.collection.objects.link(arm)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode="EDIT")
        for n, (at, _) in self.bones.items():
            b = ad.edit_bones.new(n)
            at = tuple(x * self.zoom for x in at)
            b.head, b.tail, b.roll = at, (at[0], at[1] + 0.1, at[2]), 0   # so that a bone's axes are the model's
        for n, (_, up) in self.bones.items():
            if up:
                ad.edit_bones[n].parent = ad.edit_bones[up]
        bpy.ops.object.mode_set(mode="OBJECT")
        groups = {n: ob.vertex_groups.new(name=n) for n in self.bones}
        for k, p in enumerate(self.parts):
            at = np.flatnonzero(who == k)
            if isinstance(p.bone, str):
                groups[p.bone].add(at.tolist(), 1.0, "REPLACE")
            else:
                for b, w in p.bone(V[at]).items():
                    for i, x in zip(at.tolist(), np.broadcast_to(w, len(at))):
                        if x > 0.01:
                            groups[b].add([i], float(x), "REPLACE")
        ob.parent = arm
        ob.modifiers.new("rig", "ARMATURE").object = arm
        arm.animation_data_create()
        for b in arm.pose.bones:
            b.rotation_mode = "QUATERNION"
        for name, seconds, fn, loop, after, info in self.clips:
            act = bpy.data.actions.new(name)
            act.use_fake_user = True
            arm.animation_data.action = act
            last = {}
            for k, pose in enumerate(self.poses(seconds, fn, after)):
                for b in arm.pose.bones:
                    q = pose.r[b.name].to_quaternion()
                    if b.name in last and last[b.name].dot(q) < 0:
                        q.negate()
                    last[b.name] = q.copy()
                    b.rotation_quaternion, b.location, b.scale = q, pose.p[b.name] * self.zoom, pose.s[b.name]
                    for ch in ("rotation_quaternion", "location", "scale"):
                        b.keyframe_insert(ch, frame=k)
        arm.animation_data.action = None
        for b in arm.pose.bones:
            b.rotation_quaternion, b.location, b.scale = (1, 0, 0, 0), (0, 0, 0), (1, 1, 1)
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, self.name + ".glb"), export_format="GLB", export_yup=True, export_animations=True,
                                  export_animation_mode="ACTIONS", export_force_sampling=True, export_tangents=True, export_texcoords=True,
                                  export_vertex_color="NONE", export_optimize_animation_size=True, export_optimize_animation_keep_anim_armature=False,
                                  export_def_bones=False, export_skins=True, export_morph=False)

    def _index(self):
        """What the view wants to know, a file a unit, so that artists do not meet in one."""
        lo, hi = self.box
        d = {"faction": self.faction, "height": round(float(hi[2]), 2), "wide": round(float(max(hi[0] - lo[0], hi[1] - lo[1])), 2), "tris": self.tris,
             "parts": len(self.parts), "bones": len(self.bones), **{k: round(v * self.zoom, 3) if k.endswith("stride") else v for k, v in self.info.items()},
             "clips": {n: {"seconds": round(max(2, round(s * self.fps)) / self.fps, 3), "loop": l, **i} for n, s, _, l, _, i in self.clips}}
        json.dump(d, open(os.path.join(OUT, self.name + ".json"), "w"), indent=1)
