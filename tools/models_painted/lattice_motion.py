"""The berry turns and its light goes up and down; the chameleon rocks as they do before each step, and its eyes look about, each for
itself. In `work` the cage swells with the light, both eyes are on it, and the tongue shoots out."""
import math

from mathutils import Matrix, Vector

from model import ease, settle, wave

LEAVES = (-128, -48, 18, 82, 160)


def clips(m):
    import lattice as B
    ahead, left, over = (Vector(tuple(x)) for x in (B.AHEAD, B.LEFT, B.OVER))

    def own(p, bone, roll=0.0, pitch=0.0, turn=0.0):
        """About the chameleon's own axes: + pitch nods, + turn looks to its left."""
        for ax, a in ((ahead, roll), (left, pitch), (over, turn)):
            if a:
                p.r[bone] = Matrix.Rotation(math.radians(a), 3, ax) @ p.r[bone]

    def go(p, bone, x=0.0, y=0.0, z=0.0):
        d = ahead * x + left * y + over * z
        p.move(bone, d.x, d.y, d.z)

    def husks(p, t, big):
        for i, a in enumerate(LEAVES):
            a = math.radians(a)
            k = big * wave(t, 2, 0.2 * i)
            p.turn(f"husk{i}", x=-math.sin(a) * k, y=math.cos(a) * k)

    def legs(p, x, z=0.0):
        """The feet stay on the twig while the body goes x ahead."""
        for n in "ab":
            for s in "LR":
                own(p, f"leg{n}.{s}", pitch=x * 240)

    def jumps(s, *keys):
        """Eyes do not glide: they jump and stay."""
        out = keys[0][1]
        for (a, x), (b, y) in zip(keys, keys[1:]):
            if s >= b:
                out = y
            elif s > b - 0.12:
                out = x + (y - x) * (s - b + 0.12) / 0.12
        return out

    def eyes(p, l, r):
        own(p, "eye.L", turn=l[0], pitch=l[1])
        own(p, "eye.R", turn=r[0], pitch=r[1])

    def idle(p, t):
        s = t * 10.0
        b = 0.5 + 0.5 * wave(t, 3)
        p.size("berry", 1 + 0.030 * b)
        p.turn("berry", z=14 * wave(t, 1))
        p.size("cage", (1 + 0.008 * b, 1 + 0.008 * b, 1 + 0.006 * b))
        husks(p, t, 2.5)
        walk = ease(s, (0.6, 0), (4.0, 1), (6.4, 1), (9.4, 0))
        rock = math.sin(2 * math.pi * 1.0 * s) * max(ease(s, (0.5, 0), (1.0, 1), (3.6, 1), (4.1, 0)), ease(s, (6.2, 0), (6.7, 1), (9.0, 1), (9.5, 0)))
        x = 0.16 * walk - 0.08 + 0.035 * rock
        go(p, "lizard", x=x * 0.55)
        legs(p, 0.05 * rock)
        p.size("lizard", (1, 1 + 0.02 * wave(t, 4), 1 + 0.02 * wave(t, 4)))
        own(p, "lizardhead", pitch=4 * rock - 6 * walk, turn=-22 * ease(s, (4.2, 0), (4.7, 1), (5.6, 1), (6.1, 0)))
        own(p, "curl", pitch=5 * wave(t, 2) + 3 * rock)
        eyes(p, (jumps(s, (0, 0), (1.2, 35), (2.9, -25), (4.6, 20), (7.2, -35), (9.3, 0)), jumps(s, (0, 0), (1.2, -20), (4.6, 25), (7.2, 0))),
             (jumps(s, (0, 0), (0.7, -35), (2.1, 30), (3.8, -10), (5.2, 35), (6.6, -30), (8.6, 0)), jumps(s, (0, 0), (2.1, 25), (3.8, -25), (6.6, 10), (8.6, 0))))
        p.size("tongue", 0.001)

    def work(p, t):
        s = t * 4.0
        b = 0.5 + 0.5 * wave(t, 2)
        p.size("berry", 1 + 0.085 * b)
        p.turn("berry", z=360 * t)
        p.size("cage", (1 + 0.030 * b, 1 + 0.030 * b, 1 + 0.018 * b))
        husks(p, t, 5)
        rock = wave(t, 4)
        aim = ease(s, (1.2, 0), (1.9, 1), (2.9, 1), (3.5, 0))
        shot = ease(s, (2.0, 0), (2.1, 1, "out"), (2.2, 1), (2.45, 0))
        go(p, "lizard", x=0.02 * rock - 0.05 * aim + 0.09 * shot)
        legs(p, 0.03 * rock - 0.05 * aim)
        own(p, "lizardhead", pitch=3 * rock - 12 * aim, turn=14 * aim)
        own(p, "curl", pitch=8 * wave(t, 2) + 16 * aim)
        eyes(p, (30 * aim + 12 * wave(t, 3), 10 * wave(t, 2)), (30 * aim - 14 * wave(t, 2), -10 * wave(t, 3)))
        p.size("tongue", max(0.001, shot))

    def death(p, t):
        """The light goes out, the lace gives way; the chameleon looks up with one eye, drops and runs."""
        s = t * 2.6
        out = ease(s, (0, 1), (0.25, 1.14, "out"), (1.05, 0.34, "in"))
        p.size("berry", (out, out, out * 0.9))
        down = ease(s, (0.55, 0), (1.45, 1, "in"))
        j = settle(s, 1.45, 1, 3, 5)
        p.move("berry", 0, 0, -0.62 * down)
        p.size("cage", (1 + 0.16 * down, 1 + 0.16 * down, 1 - 0.74 * down + 0.04 * max(j, 0)))
        p.turn("cage", z=32 * down, x=7 * down, y=-5 * down)
        for i, a in enumerate(LEAVES):
            a = math.radians(a)
            k = ease(s, (0.6 + 0.08 * i, 0), (1.35 + 0.08 * i, 1, "in"))
            p.turn(f"husk{i}", x=-math.sin(a) * 46 * k, y=math.cos(a) * 46 * k)
            p.size(f"husk{i}", (1, 1, 1 - 0.25 * k))
        p.turn("twig", x=34 * down, y=6 * down)
        eyes(p, (40 * ease(s, (0.05, 0), (0.15, 1)), -30), (-35 * ease(s, (0.2, 0), (0.3, 1)), 0))
        own(p, "lizardhead", pitch=-16 * ease(s, (0.05, 0), (0.25, 1), (0.5, 1), (0.6, 0)))
        drop = ease(s, (0.45, 0), (0.80, 1, "in"))
        run = ease(s, (0.85, 0), (2.1, 1, "in"))
        home = Vector(tuple(B.PERCH))
        R = Matrix.Rotation(math.radians(25 * drop), 3, "X") @ Matrix.Rotation(math.radians(20 * drop), 3, "Y")
        p.put("lizard", home + Vector((0.15 * drop + 2.3 * run, -0.14 * drop - 0.15 * run, -0.80 * drop)), R)
        trot = math.sin(2 * math.pi * 4 * s) * (0.85 < s)
        for n, f in (("a", 1), ("b", -1)):
            for q, k in ((1, "L"), (-1, "R")):
                own(p, f"leg{n}.{k}", pitch=34 * trot * f * q)
        p.size("lizard", max(0.001, ease(s, (1.7, 1), (2.1, 0.001))))
        p.size("tongue", 0.001)

    m.clip("idle", 10.0, idle, True)
    m.clip("work", 4.0, work, True)
    m.clip("death", 2.6, death, False, fades=[0.6, 2.2])
