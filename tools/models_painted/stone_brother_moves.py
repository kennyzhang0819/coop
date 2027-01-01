"""How a Stone Brother moves: on two short legs and one long arm, each step a decision. Every clip there is twice: as he is alone, the
light low and the loose stones hanging, and (b_...) as he is beside his brother, awake. q is 1 for the one broken on his left."""
from blight_moves import *


def clips(m, q):
    import stone_brother as W
    rest = {b: Vector(at) for b, (at, _) in m.bones.items()}
    V3 = lambda x, y, z: Vector((x, y * q, z))
    N = len(W.STUBS)

    def T(p, b, x=0, y=0, z=0):
        p.turn(b, x=x * q, y=y, z=z * q)

    def M(p, b, x=0, y=0, z=0):
        p.move(b, x, y * q, z)

    def feet(p, spots):
        """{leg: (x, y, up, pitch)}"""
        for l, (x, y, up, a) in spots.items():
            p.reach(f"thigh{l}", f"shin{l}", f"foot{l}", V3(x, y, rest[f"foot{l}"].z + up), (1, 0, 0.1))
            p.to(f"foot{l}", turn(y=a))

    def fist(p, at, a=0.0, pole=(-0.6, -1.0, 0.2)):
        p.reach("arm", "fore", "fist", Vector(at), (pole[0], pole[1] * q, pole[2]))
        p.to("fist", turn(y=a))

    stand = {"A": (-0.04, W.LEGS["A"] - 0.04, 0, 0), "B": (0.02, W.LEGS["B"] + 0.02, 0, 0)}
    home = V3(*W.FIST)

    def awake(p, t, g, turns=2, drop=1.0):
        """g: how awake the light is, 0 to 1. Asleep the runes are out and the stones of the lost arm hang by a thread of it."""
        b = wave(t, turns)
        for r in ("runes", "runes2"):
            p.size(r, 1.0 if g > 0.5 else 0.02)
        p.size("heart", (1, 0.24 + 1.06 * g + 0.10 * b * g, 0.45 + 0.60 * g + 0.05 * b))
        for i in range(N):
            k = wave(t, turns, 0.11 * i)
            low = (1 - g) * drop
            M(p, f"stub{i}", -0.05 * i * low, -0.10 * (i + 1) * low, -0.22 * (i + 1) * low + (0.035 + 0.02 * g) * k)
            T(p, f"stub{i}", x=8 * low + 3 * k, y=4 * wave(t, 1, 0.2 * i), z=6 * wave(t, 1, 0.3 * i))

    def grass(loop, wind=(0, 0, 0), floor=None):
        def do(poses, seconds):
            hang(poses, seconds, [("grass", rest["grass"] + Vector((-0.1, 0, 0.6)))], loop, stiff=46, damp=3, weight=-1, wind=wind, limit=40)
            hang(poses, seconds, [("beard", rest["beard"] + Vector((0, 0, -0.45)))], loop, stiff=24, damp=4, weight=8, wind=wind, limit=50, floor=floor)
        return do

    def idle(g):
        def do(p, t):
            """Alone he lets his head hang and looks for the other half; awake he stands up and the lost arm opens and closes its hand."""
            b = wave(t, 2)
            look = ease(t, (0.18, 0), (0.28, 1), (0.50, 1), (0.60, 0))
            M(p, "hips", 0, 0.02 * wave(t, 1), -0.05 - 0.05 * (1 - g) + 0.008 * b)
            T(p, "hips", y=2 + 2 * (1 - g))
            T(p, "chest", y=3 + 6 * (1 - g) - 1.2 * b, x=-3 * (1 - g) + 1.0 * wave(t, 1, 0.1), z=5 * look)
            T(p, "head", y=4 + 12 * (1 - g) * (1 - look) - 1.5 * b, z=34 * look - 6 * wave(t, 1, 0.3) * (1 - look), x=5 * look)
            T(p, "jaw", y=3 + 2 * b + 8 * look * (1 - g))
            feet(p, stand)
            tap = ease(t, (0.72, 0), (0.76, 1, "out"), (0.80, 0, "in"), (0.84, 0.8, "out"), (0.88, 0, "in"))
            fist(p, home + Vector((0, 0, 0.13 * tap)), -12 * tap)
            awake(p, t, g)
            grip = ease(t, (0.70, 0), (0.78, 1), (0.88, 1), (0.96, 0)) * g
            M(p, "stub2", 0.05 * grip, -0.10 * grip, 0.12 * grip)
            M(p, "stub1", 0.02 * grip, 0.03 * grip, 0.03 * grip)
        return do

    stride, ground = 1.9, 0.62

    def walk(g):
        def do(p, t):
            """Arm, leg, leg: he throws the long arm ahead, leans on it and drags the rest after."""
            c = lambda a, n=1: math.cos(2 * math.pi * n * (t - a))
            M(p, "hips", 0.05 * c(0.15), 0.05 * c(0.30), -0.09 - 0.035 * c(0.11, 2))
            T(p, "hips", x=-5 * c(0.3), y=5 + 2 * c(0.2), z=-9 * c(0.0))
            T(p, "chest", x=6 * c(0.34), y=8 - 3 * g + 4 * c(0.24), z=10 * c(0.05))
            T(p, "head", x=-3 * c(0.36), y=-4 + 5 * (1 - g) - 3 * c(0.30), z=-4 * c(0.05))
            T(p, "jaw", y=4 + 3 * c(0.3, 2))
            spots = {}
            for l, off in (("B", 0.0), ("A", 0.5)):
                x, z, a = stride_foot(t + off, stride, ground, 0.55, 0.16, -10, 24)
                spots[l] = (x - 0.10, W.LEGS[l], z, a)
            feet(p, spots)
            u = (t + 0.06) % 1                                                                 # the fist goes with the far leg
            if u < ground:
                x, z = 0.72 - stride * u, 0.0
            else:
                k = (u - ground) / (1 - ground)
                x, z = 0.72 - stride * ground + stride * ground * (k * k * (3 - 2 * k)), 0.34 * math.sin(math.pi * k)
            fist(p, V3(W.FIST[0] + x - 0.14, W.FIST[1] - 0.04, W.FIST[2] + z), -20 * math.sin(math.pi * min(z * 3, 1)))
            awake(p, t, g, 1)
            for i in range(N):
                M(p, f"stub{i}", 0.05 * (i + 1) * c(0.55), 0, 0.02 * c(0.2, 2))
        return do

    def attack(g):
        def do(p, t):
            """The fist is up already; it comes down like a wall falling over. Then he draws it out of the ground and heaves it up again."""
            s = t * 1.45
            H = 0.22
            up = ease(s, (0, 1), (0.06, 1.06), (H, 0, "in"), (0.86, 0), (1.34, 1))
            hit = ease(s, (0.05, 0), (H, 1, "in"), (0.60, 1), (0.98, 0))
            j = settle(s, H, 1, 4, 6)
            M(p, "hips", -0.10 * up + 0.14 * hit, 0.02 * up, -0.06 - 0.12 * hit - 0.02 * j)
            T(p, "hips", y=-4 * up + 8 * hit, z=-10 * up + 10 * hit)
            T(p, "chest", y=3 - 16 * up + 22 * hit + 3 * j, z=-16 * up + 18 * hit, x=6 * up - 7 * hit)
            T(p, "head", y=8 * up - 12 * hit + 4 * j, z=16 * up - 12 * hit)
            T(p, "jaw", y=4 + 14 * up + 16 * hit * (s < 0.5))
            feet(p, {"A": (-0.12, W.LEGS["A"] - 0.04, 0, 0), "B": (0.20, W.LEGS["B"] + 0.04, 0, 0)})
            high = p.point("chest", rest["arm"] + V3(0.10, -0.22, 0.98))
            low = V3(1.16, -0.62, W.FIST[2] - 0.03)
            at = home.lerp(high, max(up, 0)).lerp(low, hit)
            if s < H:
                at += V3(0.34, 0, 0.16) * math.sin(math.pi * min(max(hit, 0), 1))
            fist(p, at, -74 * max(up, 0) + 6 * hit, (-0.4, -1.0, 0.1 + 0.6 * max(up, 0)))
            awake(p, t, g, 1)
            for i in range(N):                                                                 # the loose arm is thrown back, and shaken by the blow
                M(p, f"stub{i}", -0.10 * (i + 1) * hit + 0.06 * (i + 1) * up, 0.03 * i * hit, 0.07 * (i + 1) * hit + 0.05 * j * (i + 1))
        return do

    def throw(g):
        def do(p, t):
            """At what flies he throws a stone of his own lost arm; another comes up out of the ground for it."""
            s = t * 1.45
            H = 0.24
            cock = ease(s, (0, 0.5), (0.10, 1), (H, 0, "in"), (1.0, 0), (1.45, 0.5))
            fling = ease(s, (0.10, 0), (H, 1, "in"), (0.50, 0.8), (1.0, 0))
            M(p, "hips", -0.08 * cock + 0.10 * fling, 0, -0.06)
            T(p, "hips", y=-3 * cock + 3 * fling, z=12 * cock - 10 * fling)
            T(p, "chest", y=-6 * cock + 4 * fling, z=20 * cock - 24 * fling, x=-6 * cock + 5 * fling)
            T(p, "head", y=-20 + 8 * fling, z=-16 * cock + 18 * fling)
            T(p, "jaw", y=6 + 12 * fling)
            feet(p, {"A": (0.10, W.LEGS["A"], 0, 0), "B": (-0.10, W.LEGS["B"] + 0.04, 0, 0)})
            fist(p, home + V3(0.04, 0, 0), 0)
            awake(p, t, max(g, 0.4), 1, 0.4)
            for i in range(N):
                M(p, f"stub{i}", -0.22 * (i + 1) * cock * 0.6 + 0.26 * (i + 1) * fling, 0.05 * fling, 0.20 * (i + 1) * (0.5 * cock + fling) * 0.8)
            last = f"stub{N - 1}"
            p.size(last, ease(s, (0, 1), (H, 1), (H + 0.03, 0.02), (0.80, 0.02), (1.20, 1, "out")))
            M(p, last, 0, 0, -0.5 * ease(s, (H + 0.05, 0), (0.78, 1), (1.25, 0)))
            if g > 0.5:
                p.size("runes2", 1.0)
        return do

    # one stone after the other
    STONES = ["head", "arm", "fore", "fist", "stub0", "stub1", "stub2"]
    LIE = {"head": ((0.86, 0.26, 0.24), turn(x=70, y=30, z=40)), "arm": ((-0.24, -1.30, 0.38), turn(x=-60, z=30)), "fore": ((0.56, -1.46, 0.34), turn(y=-70, z=-20)), "fist": ((1.14, -1.00, 0.34), turn(x=30, z=50)),
           "stub0": ((0.16, 0.92, 0.22), turn(x=80)), "stub1": ((0.56, 1.06, 0.18), turn(y=60, z=30)), "stub2": ((0.84, 0.74, 0.16), turn(x=-50, z=70))}
    PLACE = lambda b: V3(*LIE[b][0])

    def mirrored(R):
        if q > 0:
            return R
        S = Matrix(((1, 0, 0), (0, -1, 0), (0, 0, 1)))
        return S @ R @ S

    def drop(p, s, b, when, kept, long=0.42):
        """Falls out of the body to where it will lie."""
        if s <= when:
            kept[b] = p.world(b)[1].copy(), p.world(b)[0].copy()
            return
        at, R = kept[b]
        k = ease(s, (when, 0), (when + long, 1, "in"))
        h = ease(s, (when, 0), (when + long, 1, "line"))
        j = settle(s, when + long, 1, 5, 8)
        to = PLACE(b)
        p.put(b, Vector((at.x + (to.x - at.x) * h, at.y + (to.y - at.y) * h, at.z + (to.z - at.z) * k + 0.05 * max(j, 0))), R.to_quaternion().slerp(mirrored(LIE[b][1]).to_quaternion(), k).to_matrix())

    def heap(p, s, a):
        """What of him stays where it stood: the trunk leans, sinks on its knees and tips forward."""
        M(p, "hips", -0.06 * a, 0, -0.06 - 0.40 * a)
        T(p, "hips", y=2 + 10 * a, x=-8 * a)

    def dark(p, s, when):
        for r in ("runes", "runes2"):
            p.size(r, 1.0 if 0.02 < s < when and int(s * 14) % 3 != 0 else 0.02)
        p.size("heart", max(0.02, ease(s, (0, 1), (0.12, 1.25), (when, 0.5), (when + 0.1, 0.02))))

    kept = {}

    def crumble(p, t):
        """The light flickers and is gone, and there is nothing any more that holds stone on stone."""
        s = t * 2.6
        a = ease(s, (0.55, 0), (1.25, 1, "in"))
        b = ease(s, (1.25, 0), (1.85, 1, "in"))
        j = settle(s, 1.25, 1, 4, 7)
        heap(p, s, a)
        T(p, "chest", y=3 + 8 * a + 40 * b + 3 * j, x=-6 * a - 10 * b)
        T(p, "head", y=6 + 10 * a)
        for l in "AB":
            p.reach(f"thigh{l}", f"shin{l}", f"foot{l}", V3(stand[l][0] - 0.16 * a, stand[l][1] * (1 + 0.3 * a), rest[f"foot{l}"].z), (1, 0, 0.1))
            p.to(f"foot{l}", Matrix.Identity(3))
        fist(p, home)
        dark(p, s, 0.50)
        for b_, w in (("stub2", 0.30), ("stub1", 0.38), ("stub0", 0.46), ("arm", 0.72), ("fore", 0.66), ("fist", 0.60), ("head", 1.15)):
            drop(p, s, b_, w, kept)
        p.size("grass", 1)

    def shatter(p, t):
        """Blown apart along the old break and every other."""
        s = t * 2.0
        a = ease(s, (0.06, 0), (0.60, 1, "in"))
        up = math.sin(math.pi * ease(s, (0.05, 0), (0.55, 1, "line")))
        M(p, "hips", -0.30 * ease(s, (0.05, 0), (0.55, 1)), 0, 0.20 * up - 0.50 * a)
        T(p, "hips", y=-40 * a, x=10 * a)
        T(p, "chest", y=-34 * a, x=14 * a)
        for l, k in (("A", 1), ("B", -1)):
            T(p, f"thigh{l}", y=-26 * a, x=18 * k * a)
            T(p, f"shin{l}", y=40 * a)
        p.size("runes", 0.02), p.size("runes2", 0.02)
        p.size("heart", max(0.02, ease(s, (0, 1), (0.07, 1.8), (0.16, 0.02))))
        if s <= 0.05:
            kept.clear()
            kept.update({b: (p.world(b)[1].copy(), p.world(b)[0].copy()) for b in STONES})
        for b, v, sp, fl in (("head", (1.3, 0.3, 4.0), (120, 260, 40), 0.24), ("arm", (-0.3, -2.0, 3.2), (-180, 60, 40), 0.36), ("fore", (0.9, -2.3, 2.8), (-120, 200, 60), 0.30), ("fist", (2.0, -1.2, 3.6), (160, 220, 80), 0.32),
                             ("stub0", (0.2, 1.9, 3.4), (200, 90, 30), 0.22), ("stub1", (1.0, 2.2, 3.9), (160, 200, 30), 0.18), ("stub2", (1.9, 1.4, 4.4), (90, 260, 60), 0.16)):
            at, R = kept[b]
            fly(p, b, s, 0.05, at, (v[0], v[1] * q, v[2]), (sp[0] * q, sp[1], sp[2] * q), fl, 9.0, R, mirrored(LIE[b][1]))

    def crack(p, t):
        """Burnt: the break glows through him, he beats his fist on the ground to put it out, and springs to pieces as hot stone does."""
        s = t * 2.6
        mad = ease(s, (0, 0), (0.2, 1), (1.20, 1), (1.45, 0))
        a = ease(s, (1.30, 0), (1.95, 1, "in"))
        beat = abs(math.sin(s * 6.5)) * mad
        M(p, "hips", 0.02 * math.sin(s * 31) * mad - 0.06 * a, 0.02 * math.sin(s * 27) * mad, -0.06 - 0.42 * a)
        T(p, "hips", y=2 + 10 * a, z=8 * math.sin(s * 4) * mad)
        T(p, "chest", y=3 - 8 * beat + 30 * a, x=5 * math.sin(s * 9) * mad)
        T(p, "head", y=-22 * mad + 20 * a, z=24 * math.sin(s * 8) * mad)
        T(p, "jaw", y=6 + 22 * mad)
        feet(p, stand)
        fist(p, home + Vector((0.06, 0, 0.62 * beat)), -30 * beat)
        for r in ("runes", "runes2"):
            p.size(r, 1.0 if s < 1.35 else 0.02)
        p.size("heart", max(0.02, 1 + 0.22 * mad + 0.10 * mad * math.sin(s * 25) - 1.0 * ease(s, (1.3, 0), (1.5, 1))))
        for i in range(N):
            M(p, f"stub{i}", 0.10 * math.sin(s * 11 + i) * mad, 0.14 * (i + 1) * 0.5 * mad, 0.12 * math.sin(s * 13 + 2 * i) * mad)
        for b_, w in (("stub0", 1.20), ("stub1", 1.26), ("stub2", 1.32), ("fist", 1.42), ("fore", 1.48), ("arm", 1.54), ("head", 1.70)):
            drop(p, s, b_, w, kept, 0.36)
        p.size("grass", max(0.02, 1 - ease(s, (0.3, 0), (1.1, 1))))

    def rise(p, t):
        """A heap of stones at the wayside. A light finds its way through it; stone rolls to stone."""
        s = t * 2.9
        sink = ease(s, (0, 1), (0.9, 1), (1.75, 0))
        j = settle(s, 1.75, 1, 3.4, 6)
        M(p, "hips", 0, 0, -0.06 - 1.35 * sink - 0.04 * max(j, 0))
        T(p, "hips", y=2 + 14 * sink, x=-7 * sink)
        T(p, "chest", y=3 + 26 * sink + 4 * j, x=-8 * sink)
        T(p, "head", y=4 + 10 * ease(s, (0, 1), (2.2, 1), (2.5, 0)))
        for l in "AB":
            hip = p.world(f"thigh{l}")[1]
            k = 1 - sink
            at = Vector((hip.x + 0.02, hip.y, hip.z - 0.66)).lerp(V3(stand[l][0], stand[l][1], rest[f"foot{l}"].z), k)
            p.reach(f"thigh{l}", f"shin{l}", f"foot{l}", at, (1, 0, 0.1))
            p.to(f"foot{l}", Matrix.Identity(3))
        fist(p, home)
        for b_, w in (("arm", 1.15), ("fore", 1.35), ("fist", 1.50), ("stub0", 1.70), ("stub1", 1.85), ("stub2", 2.00), ("head", 2.05)):
            k = ease(s, (w, 0), (w + 0.50, 1))
            if k < 1:
                at, R = p.world(b_)[1].copy(), p.world(b_)[0].copy()
                come = ease(s, (0, -0.55), (0.55, 0, "out"))                                     # they break through the turf one and all
                p.put(b_, (PLACE(b_) + Vector((0, 0, come))).lerp(at, k) + Vector((0, 0, 0.36 * math.sin(math.pi * k))), mirrored(LIE[b_][1]).to_quaternion().slerp(R.to_quaternion(), k).to_matrix())
        lit = ease(s, (0.5, 0), (0.9, 1), (2.4, 1), (2.8, 0.3))
        for r in ("runes", "runes2"):
            p.size(r, 1.0 if 1.0 < s < 2.55 else 0.02)
        p.size("heart", (1, 0.24 + 1.06 * lit * (s < 2.6), 0.45 + 0.60 * lit * (s < 2.6)))
        for i in range(N):
            low = ease(s, (2.5, 0), (2.9, 1))
            M(p, f"stub{i}", -0.05 * i * low, -0.10 * (i + 1) * low, -0.22 * (i + 1) * low)

    m.info["stride"] = stride
    m.info["look"] = {"head": 0.5}
    for pre, g in (("", 0.0), ("b_", 1.0)):
        m.clip(pre + "idle", 6.4, idle(g), True, grass(True, (-0.5, 0.3, 0)))
        m.clip(pre + "walk", 0.95, walk(g), True, grass(True, (-2, 0, 0)))
        m.clip(pre + "attack", 1.45, attack(g), False, grass(False), hit=0.22)
        m.clip(pre + "attack_air", 1.45, throw(g), False, grass(False), hit=0.24)
    m.clip("rise", 2.9, rise, False, grass(False))
    m.clip("death", 2.6, crumble, False, grass(False, floor=0.05))
    m.clip("death2", 2.0, shatter, False, grass(False, floor=0.05))
    m.clip("death3", 2.6, crack, False, grass(False, floor=0.05))
