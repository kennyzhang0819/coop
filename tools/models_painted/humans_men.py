"""Men who were painted from the start, without an HD self: a body of clay, hood, scarf, cape, gloves and boots in few large
forms, and what is common to their clips. The rig is that of men.py."""
import math

from mathutils import Matrix, Vector

from archer import fist
from humans_kit import *
from men import Man, elbow, sabaton, turn
from model import ease, frame, hang, settle, tear, wave
from paint import cloth, emblem, hide, ink, noise, raw, rubber
from shapes import TAU, around, ball, both, box, limb, rivet, sheet, smooth, spline, strap
from soft import Soft, crease, ridge, swell as bulge, wrinkles

V = lambda *a: np.array(a, float)


def joints(hips=0.50, chest=0.58, head=0.90, hip=0.095, knee=0.27, shoulder=(0.0, 0.215, 0.83), wrist_l=(0.28, 0.06, 0.70), wrist_r=(0.10, -0.20, 0.66), arm=0.21, out=0.02):
    """Where the joints rest. Both hands hold something from the start, so right and left differ."""
    J = dict(hips=(0, 0, hips), chest=(0, 0, chest), head=(0.02, 0, head))
    J["thigh.L"], J["shin.L"], J["foot.L"] = V(0, hip, hips - 0.03), V(0.03, hip + out, knee), V(-0.01, hip + out * 1.6, 0.09)
    s = V(*shoulder)
    J["arm.L"], J["arm.R"] = s, s * (1, -1, 1)
    J["hand.L"], J["hand.R"] = V(*wrist_l), V(*wrist_r)
    J["fore.L"] = elbow(J["arm.L"], J["hand.L"], arm, arm, (-0.2, 1, -0.9))
    J["fore.R"] = elbow(J["arm.R"], J["hand.R"], arm, arm, (-1, -0.7, -0.3))
    return J


def figure(J, chest=(0.135, 0.175, 0.13), belly=(0.120, 0.145, 0.11), limb_=1.0, leg=1.0):
    """The clay under everything."""
    s = Soft(0.045)
    c, h = J["chest"][2], J["hips"][2]
    sh = J["arm.L"][2]
    s.egg((0, 0, sh - 0.10), chest, "chest").egg((0.012, 0, c + 0.02), belly, "chest").egg((0, 0, h - 0.01), (0.122, 0.15, 0.085), "hips")
    s.tube([(-0.01, 0, sh), (0.015, 0, J["head"][2] + 0.02)], [0.075, 0.058], "chest")
    for side, q in (("L", 1), ("R", -1)):
        S_, E, W = (J[n + "." + side] for n in ("arm", "fore", "hand"))
        H, K, A = (J[n + ".L"] * (1, q, 1) for n in ("thigh", "shin", "foot"))
        n = "." + side
        s.egg(S_, V(0.078, 0.074, 0.080) * limb_, "arm" + n)
        s.tube([S_, (S_ + E) / 2, E], [0.062 * limb_, 0.072 * limb_, 0.056 * limb_], "arm" + n).tube([E, E * 0.65 + W * 0.35, W], [0.057 * limb_, 0.070 * limb_, 0.046 * limb_], "fore" + n, blend=0.02)
        s.egg((-0.045, 0.08 * q, h - 0.02), (0.085, 0.082, 0.085), "hips")
        s.tube([H, (H + K) / 2 + (0.012, 0, 0), K], [0.098 * leg, 0.098 * leg, 0.070 * leg], "thigh" + n).tube([K, (K + A) / 2, A], [0.068 * leg, 0.070 * leg, 0.058 * leg], "shin" + n, blend=0.025)
    return s


def dressed(body, J, skin, tris=1500, folds=0.010):
    """The clay as what he wears next to his skin. skin(c): where which colour lies is the unit's own affair."""
    knee = J["shin.L"][2]
    return body.part(skin, tris=tris, sculpt=lambda p, n: wrinkles(p, 0.13, folds, (1, 1.5, 0.55), lambda p: smooth((J["head"][2] - p[:, 2]) / 0.05) * smooth((p[:, 2] - knee + 0.04) / 0.05)), cell=0.0075, soft=0.03).set(name="clothes", dens=0.7)


def boots(J, k=1.15, col=IRON_MID, hide_="#4a3226"):
    """Left one, for both(): a sole, a plated toe, a cuff under the knee."""
    K, A = J["shin.L"], J["foot.L"]
    shaft = limb([K * 0.35 + A * 0.65 + (0, 0, 0.055), K * 0.15 + A * 0.85 + (0, 0, 0.02), A - (0, 0, 0.015)], [0.088, 0.078, 0.070], (9, 3), (48, 32), leather(hide_))
    cuff = lathe([(-0.022, 0.085), (-0.022, 0.104), (0.022, 0.108), (0.022, 0.085)], 10, 48, leather(hide_), 0.006, "z").move(*(K * 0.36 + A * 0.64 + (0, 0, 0.055)))
    return [shaft.on("shin.L").set(name="boot shaft"), cuff.on("shin.L").set(name="boot cuff"), sabaton(A, k, col, hide_).on("foot.L").set(name="boot")]


def glove(J, side, k=1.35, hide_="#5a3a28", back=IRON_MID, up=(0, 0, 1)):
    """A fist that closes round something upright, or round what lies along `up`."""
    f = norm((J["hand." + side] - J["fore." + side])[None])[0]
    p = fist(hide_, back).scale(k, k if side == "L" else -k, k)
    return p.aim(f, up, J["hand." + side]).on("hand." + side).set(name="glove", dens=1.2)


def in_fist(J, side, k=1.35, up=(0, 0, 1)):
    """Where a handle runs through that fist."""
    f = norm((J["hand." + side] - J["fore." + side])[None])[0]
    u = norm((V(*up) - f * (V(*up) @ f))[None])[0]
    return J["hand." + side] + (f * 0.050 + np.cross(u, f) * (-0.016 if side == "L" else 0.016)) * k


def vambrace(J, side, col=IRON_PALE, k=1.0):
    E, W = J["fore." + side], J["hand." + side]
    f = norm((W - E)[None])[0]
    L = np.linalg.norm(W - E)
    return limb([E + f * 0.03, E + f * L * 0.5, W - f * 0.01], [0.082 * k, 0.088 * k, 0.066 * k], (9, 3), (48, 40), steel(col, more=lambda c, d: lay(d, gold()(c), ((c.q[:, 0] < 0.018) | (c.q[:, 0] > L * 0.80)).astype(np.float32)))).on("fore." + side).set(name="vambrace")


def scarf(body, J, low=0.10, high=0.05, thick=0.030, tris=620, skin=None):
    """Wound round the neck in the owner's colour, in two or three thick turns."""
    z = J["head"][2]
    way = lambda p: np.arctan2(p[:, 1], p[:, 0])
    lo = lambda p: z - low - 0.045 * smooth(np.cos(way(p))) + 0.008 * np.sin(way(p) * 4)
    hi = lambda p: z + high - 0.030 * np.cos(way(p))

    def folds(p):
        t = np.clip((p[:, 2] - lo(p)) / np.maximum(hi(p) - lo(p), 0.02), 0, 1)
        return thick * np.sin(math.pi * t) ** 0.6 + 0.012 * (1 - 2 * np.abs(np.sin(t * 5.2 + 0.9 * np.sin(way(p) + 0.6))) ** 0.8)
    region = lambda p: np.maximum(np.maximum(lo(p) - p[:, 2], p[:, 2] - hi(p)), np.hypot(p[:, 0] * 0.85, p[:, 1]) - 0.175)
    return body.drape(skin or cloth(team=1.0), 0.018, region, tris, 0.0065, folds, bone="chest").set(name="scarf", dens=1.1)


def streamers(m, root, lengths, wide=0.085, up="chest", skin=None):
    """Long ends of a scarf from the nape: chains of two bones each. Gives (parts, chain for trailing)."""
    parts, chain = [], []
    for i, (long, y, side) in enumerate(lengths):
        a, b = f"scarf{i}a", f"scarf{i}b"
        at = V(root[0], root[1] + y, root[2])
        mid, end_ = at + (-0.10, side * 0.3, -long * 0.48), at + (-0.17, side * 0.6, -long)
        m.bone(a, at, up)
        m.bone(b, mid, a)
        path = np.array([at + (0.03, 0, 0.0), at * 0.5 + mid * 0.5 + (-0.02, 0, 0), mid, mid * 0.5 + end_ * 0.5 + (-0.01, 0, 0), end_])

        def fn(u, v, path=path, i=i):
            p = spline(path, v)
            w = wide * (0.65 + 0.55 * v)
            x = (u - 0.5) * w * 2
            return p + np.stack([0.014 * np.cos(u * 9 + i + v * 4), x, -0.05 * v * np.abs(u - (0.3 + 0.4 * (i % 2))) * 2 + 0 * u], -1)
        t = lambda v_, at=at, long=long: np.clip((at[2] - v_[:, 2]) / long, 0, 1)
        bones = lambda v_, a=a, b=b, t=t: {a: 1 - smooth((t(v_) - 0.38) / 0.22), b: smooth((t(v_) - 0.38) / 0.22)}
        parts.append(sheet(lambda u, v, fn=fn: fn(1 - u, v), (5, 7), (40, 60), 0.014, skin or cloth(team=1.0, more=lambda c, d, long=long: lay(d, gold()(c), ((np.abs(c.q[:, 1] - long * 0.86) < 0.014)).astype(np.float32)))).on(bones).set(name="streamer", ghost=True, dens=0.9))
        chain += [(a, Vector(mid)), (b, Vector(end_))]
    return parts, chain


def cape(m, J, long=0.60, wide=1.9, flare=0.13, skin=None, at=(-0.085, 0.16), lo=(11, 7), n=3):
    """From one shoulder round the back to the other, down to the calf. wide: how far round, in radians each way from behind."""
    z = J["arm.L"][2] + 0.055
    for i in range(n):
        m.bone(f"cape{i}", (-0.10 - 0.05 * i, 0, z - 0.02 - long * i / n), f"cape{i - 1}" if i else "chest")

    def fn(u, v):
        a = math.pi + (u - 0.5) * 2 * wide * (1 - 0.18 * v)
        rx, ry = 0.125 + flare * v ** 0.8, 0.205 + flare * 1.15 * v ** 0.8
        fold = 0.020 * v * np.sin(u * 26) + 0.010 * v * np.sin(u * 11 + 1)
        top = -0.055 * np.maximum(0, np.cos(a - math.pi)) * (1 - v) * 0
        return np.stack([np.cos(a) * (rx + fold) - 0.02 - 0.06 * v, np.sin(a) * (ry + fold) * (0.72 + 0.28 * smooth(v * 5)), z + top - long * v - 0.02 * np.abs(np.sin(u * 13)) * v + 0.045 * (1 - smooth(v * 5))], -1)

    def bones(p):
        t = np.clip((z - p[:, 2]) / long, 0, 1) * n
        out, left = {}, np.ones(len(p))
        for i in range(n - 1, 0, -1):
            w = smooth(t - i + 0.5) * left
            out[f"cape{i}"] = w
            left = left - w
        out["cape0"] = left * smooth(t / 0.35)
        out["chest"] = left * (1 - smooth(t / 0.35))
        return out
    part = sheet(lambda u, v: fn(1 - u, v), lo, (96, 72), 0.018, skin).on(bones).set(name="cape", ghost=True, dens=0.8)
    chain = [(f"cape{i}", Vector(m.bones[f"cape{i + 1}"][0]) if i < n - 1 else Vector((-0.10 - 0.05 * n - 0.03, 0, z - 0.02 - long))) for i in range(n)]
    return part, chain


def man_of(m, J, legs=1.0):
    return Man(m, J, legs)


def along(man, p, side, tool, pole, reach=0.40, slide=(-1, 0, 0)):
    """A hand that slides along what it holds until the arm is long enough."""
    at = man.rest(f"hand.{side}")
    for k in range(16):
        to = p.point(tool, at + Vector(slide) * 0.02 * k)
        if (to - p.world(f"arm.{side}")[1]).length < reach:
            break
    p.reach(f"arm.{side}", f"fore.{side}", f"hand.{side}", to, pole)
    p.to(f"hand.{side}", p.world(tool)[0])


def thrown(man, p, s, pieces, torn, back=0.55, high=0.60, lie=0.15, land=0.60):
    """Blown apart: turned over in the air, he comes down on his face; what he carried flies its own ways."""
    up = ease(s, (0, 0), (land, 1, "line"))
    air = math.sin(math.pi * min(s / land, 1))
    over = ease(s, (0, 0), (land, 1))
    j = settle(s, land, 1, 5, 9)
    z = man.rest("hips").z
    p.move("hips", -back * up, 0.12 * up, high * air - (z - lie) * over + 0.03 * max(j, 0))
    p.turn("hips", x=20 * air, y=-284 * over + 3 * j, z=24 * over)
    p.turn("chest", x=8 * over, y=-22 * air - 3 * j, z=-10 * over).turn("head", y=18 * air - 24 * over, z=30 * over)
    for side, q in (("L", 1), ("R", -1)):
        flail = math.sin(s * 15 + q)
        p.turn(f"arm.{side}", x=q * (70 * air + 30 * over), y=-40 * air * flail - 60 * over).turn(f"fore.{side}", y=-30 * air - 20 * over)
        p.turn(f"thigh.{side}", x=q * 12 * over, y=-46 * air * (1 + 0.5 * flail) + 6 * over).turn(f"shin.{side}", y=70 * air + 12 * over * (q > 0)).turn(f"foot.{side}", y=30 * over)
    man.pads(p, 0.4)
    tear(p, s, torn, pieces)
