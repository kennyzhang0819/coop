"""Men in armour: joints, clips and parts that Sapper and Mechanic share. The Archer came first and has his own."""
import math

import numpy as np
from mathutils import Matrix, Vector

from archer import fist
from model import ease, frame, hang, settle, stride_foot, tear, wave
from paint import *
from shapes import *

V = lambda *a: np.array(a, float)


def elbow(S, W, l1, l2, pole):
    """Where the joint between two bones lies."""
    w = W - S
    d = min(np.linalg.norm(w), (l1 + l2) * 0.995)
    w = w / np.linalg.norm(w)
    a = math.acos(np.clip((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
    p = np.asarray(pole, float)
    p = norm((p - w * (p @ w))[None])[0]
    return S + w * math.cos(a) * l1 + p * math.sin(a) * l1


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def bands(ends, wide=0.014, col=GOLD):
    """Gold round a tube at places along it (in cells from its beginning)."""
    def more(c, d):
        k = np.zeros(c.n, bool)
        for e in ends:
            k |= np.abs(c.q[:, 0] - e) < wide
        d["h"] += 0.004 * k
        return lay(d, gold(col)(c), k.astype(np.float32))
    return more


def tube_plate(a, b, radii, skin, lo=(10, 4), power=2.5, keel=0.0, up=(1, 0, 0)):
    """A limb's armour, closed all round, flared where the radii say so."""
    t = np.linspace(0, 1, len(radii))
    path = [tuple(np.asarray(a) + (np.asarray(b) - np.asarray(a)) * x) for x in t]
    return limb(path, radii, lo, (80, 56), skin, power=power, up=up)


class Man:
    """The rig and what a man does with it. j: joints at rest, those with .L for both sides."""

    def __init__(self, m, j, legs=1.0):
        self.m, self.j, self.k = m, {k: Vector(v) for k, v in j.items()}, legs     # legs: their length against the Archer's
        m.bone("hips", j["hips"])
        m.bone("chest", j["chest"], "hips")
        m.bone("head", j["head"], "chest")
        for a, up in (("thigh", "hips"), ("shin", "thigh.L"), ("foot", "shin.L"), ("arm", "chest"), ("fore", "arm.L"), ("hand", "fore.L")):
            m.bone(a + ".L", j[a + ".L"], up)
        for s in "R":        # arms may rest otherwise on the right
            for a in ("arm", "fore", "hand"):
                if a + ".R" in j:
                    m.bones[a + ".R"] = (tuple(j[a + ".R"]), m.bones[a + ".R"][1])
        m.bone("pad.L", j["arm.L"], "chest")

    def rest(self, b):
        return Vector(self.m.bones[b][0])

    def feet(self, p, spots):
        for s, (x, y, z, pitch, yaw) in spots.items():
            p.reach(f"thigh.{s}", f"shin.{s}", f"foot.{s}", (x, y, self.rest(f"foot.{s}").z + z), (1, 0.15 if s == "L" else -0.15, 0.1))
            p.to(f"foot.{s}", turn(y=pitch, z=yaw))

    def pads(self, p, much=0.3):
        for s in "LR":
            p.r[f"pad.{s}"] = Matrix.Identity(3).to_quaternion().slerp(p.r[f"arm.{s}"].to_quaternion(), much).to_matrix()

    def grip(self, p, side, tool, pole):
        """The hand stays where it holds a tool: a bone that has been posed already."""
        at, R = p.point(tool, self.rest(f"hand.{side}")), p.world(tool)[0]
        p.reach(f"arm.{side}", f"fore.{side}", f"hand.{side}", at, pole)
        p.to(f"hand.{side}", R)

    def run(self, p, t, stride, stand=0.34, lean=13, sway=1.0, bob=0.026, wide=0.1, low=0.05):
        """Legs, hips and chest of a run. The arms come after."""
        c = math.cos
        up = c(4 * math.pi * (t - stand / 2))
        swing = c(TAU * (t - 0.02))
        p.move("hips", 0.01 * up, 0.014 * sway * wave(t + 0.08), -low - bob * up)
        p.turn("hips", x=-5 * sway * wave(t + 0.08), y=lean, z=-12 * sway * swing)
        p.turn("chest", x=3.5 * sway * wave(t + 0.02), y=lean * 0.6 + 2.5 * up, z=20 * sway * c(TAU * (t - 0.07)))
        p.to("head", turn(x=1.5 * swing, y=lean * 0.6 + 2 * c(4 * math.pi * (t - 0.3)), z=2.5 * swing))
        spots = {}
        for s, ph, q in (("L", 0, 1), ("R", 0.5, -1)):
            x, z, pitch = stride_foot(t + ph, stride, stand, 0.22 * self.k, 0.46, (-12, 44))
            spots[s] = (x, q * wide, z, pitch, q * 5)
        self.feet(p, spots)

    def fall_back(self, p, s, end=0.5, lie=0.13):
        """Struck in the chest and thrown on his back; s in seconds, down at `end`."""
        f = end / 0.5
        u = s / f
        hit = ease(u, (0, 0), (0.09, 1, "out"), (0.35, 0.6))
        over = ease(u, (0.04, 0), (0.5, 1, "in"))
        jolt = settle(u, 0.5, 1, 4, 9)
        z = self.rest("hips").z
        p.move("hips", -0.33 * self.k * ease(u, (0, 0), (0.5, 1)), 0.02, ease(u, (0, 0), (0.12, 0.035, "out"), (0.5, lie - z, "in")) + 0.03 * max(jolt, 0))
        p.turn("hips", x=4 * over, y=-84 * over - 3 * jolt, z=9 * over)
        p.turn("chest", x=-5 * over, y=-20 * hit * (1 - over) + 5 * over - 5 * jolt, z=-14 * hit)
        p.turn("head", y=24 * hit * (1 - over) - 10 * over - 10 * jolt, z=22 * over)
        lift = ease(u, (0.1, 0), (0.34, 1), (0.62, 0, "in"))
        p.turn("thigh.L", x=8 * over, y=-30 * hit - 34 * lift - 8 * over).turn("shin.L", y=22 * hit + 30 * lift + 34 * over)
        p.turn("thigh.R", x=-14 * over, y=-10 * hit - 48 * lift + 3 * over).turn("shin.R", y=16 * hit + 42 * lift + 5 * over)
        p.turn("foot.L", y=14 * over).turn("foot.R", x=-24 * over, y=22 * over)
        fling = ease(u, (0.02, 0), (0.22, 1, "out"))
        for side, q in (("L", 1), ("R", -1)):
            p.turn(f"arm.{side}", x=q * (50 * fling + 10 * over), y=-50 * fling * (1 - over * 0.75))
            p.turn(f"fore.{side}", y=-36 * fling + 14 * over)
        self.pads(p, 0.4)

    def crumple(self, p, s, lie=0.15):
        """Down on his knees at 0.34 s, over onto his face at 1.02."""
        k, z = self.k, self.rest("hips").z
        a, b = ease(s, (0, 0), (0.34, 1, "in")), ease(s, (0.62, 0), (1.02, 1, "in"))
        j1, j2 = settle(s, 0.34, 1, 4, 9), settle(s, 1.02, 1, 5, 11)
        hit = ease(s, (0, 0), (0.07, 1, "out"), (0.3, 0.3))
        down = 0.45 * z
        p.move("hips", 0.02 * a + 0.27 * k * b, -0.05 * b, -down * a - (z - down - lie) * b + 0.02 * max(j2, 0) - 0.02 * j1)
        p.turn("hips", x=-10 * b, y=4 * a + 76 * b)
        p.turn("chest", x=6 * a, y=34 * hit * (1 - a) + 20 * a - 13 * b + 7 * j1 - 4 * j2, z=-9 * a - 14 * b)
        p.turn("head", x=-8 * a, y=16 * hit + 27 * a - 44 * b + 12 * j1, z=-28 * b)
        for side, q in (("L", 1), ("R", -1)):
            p.turn(f"thigh.{side}", x=q * 7 * a, y=-(8 if q > 0 else 0) * a - 8 * hit * (1 - a) + 6 * b)
            p.turn(f"shin.{side}", y=92 * a - 76 * b + (8 if q > 0 else 0) * a)
            p.turn(f"foot.{side}", y=34 * a + 18 * b, z=q * 14 * b)
            p.turn(f"arm.{side}", x=q * (14 * a + 16 * b), y=14 * a - 80 * b)
            p.turn(f"fore.{side}", y=-16 * a - 24 * b)
        self.pads(p, 0.4)

    def drop(self, p, s, bone, start, hit, to, R):
        """What he held falls beside him: to a place, turned as R. Call it after the body is posed, first with s at 0."""
        if s <= start:
            self.left = p.world(bone)
            return
        R0, at = self.left
        a, b = ease(s, (start, 0), (hit, 1, "in")), ease(s, (start, 0), (hit, 1, "line"))
        x = at.lerp(Vector(to), b)
        hop = 0.05 * max(0, math.sin(math.pi * min(max((s - hit) / 0.16, 0), 1)))
        p.put(bone, (x.x, x.y, at.z + (to[2] - at.z) * a + hop), R0.to_quaternion().slerp(R.to_quaternion(), b).to_matrix())


def sabaton(ankle, k=1.0, col=STEEL, leather_=None):
    """A plated boot over the ankle: sole, foot, three lames and a toe."""
    y = ankle[1]
    flat = lambda v: np.column_stack([v[:, 0], v[:, 1], np.maximum(v[:, 2], 0.018)])
    foot = limb([(-0.105, y, 0.05), (-0.07, y, 0.066), (0.0, y, 0.078), (0.07, y + 0.004, 0.062), (0.135, y + 0.008, 0.044), (0.18, y + 0.01, 0.034)],
                [(0.03, 0.034), (0.06, 0.06), (0.066, 0.072), (0.074, 0.058), (0.07, 0.044), (0.036, 0.024)], (9, 6), (72, 64), leather(leather_) if leather_ else steel(STEEL_DARK), power=2.6).warp(flat)
    sole = [(-0.12, -0.05), (-0.126, 0), (-0.12, 0.05), (0.0, 0.06), (0.08, 0.084), (0.16, 0.074), (0.205, 0.024), (0.205, -0.018), (0.155, -0.066), (0.08, -0.076), (0.0, -0.062)]
    foot.add(slab(sole, 0.028, 0.005, rubber("#1d1b1e", 0.024, 0.006, 0), corner=0.02).rot("x", 90).move(0, y, 0.014))
    for x, z, w, h, pitch, c in ((0.140, 0.098, 0.096, 0.066, 0.42, col), (0.068, 0.130, 0.09, 0.036, 0.38, STEEL_DARK), (0.012, 0.150, 0.084, 0.034, 0.34, col)):
        o = [(-w, -h), (-w * 0.92, h * 0.6), (-w * 0.45, h), (w * 0.45, h), (w * 0.92, h * 0.6), (w, -h), (0, -h * 0.72)]
        foot.add(plate(o, 0.016, rx=0.078, ry=0.12 if x > 0.1 else 0.25, corner=0.012, rim=0.005, lo=0.07, hi=0.01, back=False, skin=steel(c, trim=0.01)).face((pitch, 0, 1), (1, 0, 0), (x, y + 0.008, z)))
    c = V(0, y, 0)
    return foot.move(*-c).scale(k).move(*c).move(ankle[0], 0, 0).set(name="sabaton")


def hand_at(p, wrist, along, grip):
    """Stands a fist, or what it holds, at a wrist: the arm goes `along`, the handle `grip`."""
    return p.aim(along, grip, wrist)
