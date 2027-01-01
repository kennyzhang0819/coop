"""How the War College lives: the wind plays with a corner of the leaf; at work the quill dips, writes its lines, and the leaf is turned."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, wave


def clips(m, flag):
    import counting_house as T
    ALONG = Vector((0, math.cos(math.radians(T.TILT)), math.sin(math.radians(T.TILT))))
    rest = {b: Vector(at) for b, (at, _) in m.bones.items()}

    def trailing(loop):
        def after(poses, s):
            hang(poses, s, flag, loop, stiff=8, damp=2.6, weight=2.0, wind=(7, 1.0, 1.0), limit=70)
            hang(poses, s, [("ribbon", rest["ribbon"] + Vector((0, -0.03, -0.5)))], loop, stiff=24, damp=2.6, weight=10, wind=(1.2, -0.6, 0), limit=30)
        return after

    UP = Vector((0, -math.sin(math.radians(T.TILT)), math.cos(math.radians(T.TILT))))
    SLOPE = [math.degrees(math.atan2(float(T.crown(b) - T.crown(a)), b - a)) for a, b in zip(T.JOINTS, T.JOINTS[1:])]
    FULL = [180 - 2 * s for s in SLOPE]                                               # what turns each piece so that it lies on the other page
    LAST = len(FULL) - 1

    def bend(p, name, angles):
        """Degrees about the spine, up from the right-hand page, for each piece; the next hangs from the one before."""
        was = 0.0
        for n, a in enumerate(angles):
            p.r[f"{name}{n}"] = Matrix.Rotation(math.radians(was - a), 3, ALONG) @ p.r[f"{name}{n}"]
            was = a

    def turned(p, name, us, sunk=0.0, size=1.0):
        """How far each piece is turned, 0 on the right-hand page, 1 on the left; sunk: into the book, where nobody sees it."""
        bend(p, name, [u * f if name == "leaf" else (u - 1) * f for u, f in zip(us, FULL)])
        x = -2 * T.JOINTS[0] * (us[0] if name == "leaf" else us[0] - 1)
        p.move(name + "0", x, *(-0.07 * sunk * UP)[1:])
        p.size(name + "0", size)

    def flip(t, at, long, lag=0.045):
        """The inner pieces go first and the outer ones come after."""
        return [ease(t, (at + lag * long * n, 0), (at + long * (1 - lag * (LAST - n)), 1)) for n in range(LAST + 1)]

    def unseen(t, at, long):
        """(sunk, size, 0 to 1 on the way): into the book, small, over to the other side, large, and up again."""
        k = (t - at) / long
        return ease(k, (0, 0), (0.25, 1), (0.75, 1), (1, 0)), ease(k, (0.28, 1), (0.38, 0.001), (0.62, 0.001), (0.72, 1)), ease(k, (0.42, 0), (0.58, 1))

    def idle(p, t):
        flutter = ease(t, (0.10, 0), (0.16, 1), (0.34, 0.6), (0.42, 0), (0.60, 0), (0.66, 0.8), (0.80, 0))
        a, b, c = 3 * flutter, 5 * flutter * (1 + 0.5 * wave(t, 9)), 13 * flutter * (1 + 0.6 * wave(t, 9, 0.2))
        bend(p, "leaf", [0, a, a + b, a + 1.5 * b + 0.5 * c, a + 1.5 * b + c])
        p.turn("quill", y=1.6 * wave(t, 1), x=1.6 * wave(t, 2, 0.2))

    PAGE = [T.at_book(x, y, 0.24) for x, y in ((0.22, 0.66), (1.12, 0.66), (0.22, 0.56), (1.12, 0.56), (0.22, 0.47), (0.95, 0.47))]

    def work(p, t):
        """Six seconds: out of the ink, three lines, back into it; then the winch turns and with it the leaf."""
        W = [Vector(q) for q in PAGE]
        home = rest["quill"]
        keys = ((0.00, home), (0.05, home + Vector((0, 0, 0.55))), (0.13, W[0]), (0.22, W[1]), (0.25, W[2]), (0.34, W[3]), (0.37, W[4]), (0.45, W[5]), (0.53, home + Vector((0, 0, 0.55))), (0.58, home), (1.0, home))
        for (a, A), (b, B) in zip(keys, keys[1:]):
            if a <= t <= b:
                u = (t - a) / (b - a)
                u = u * u * (3 - 2 * u)
                at = A.lerp(B, u)
                break
        writes = ease(t, (0.12, 0), (0.14, 1), (0.44, 1), (0.46, 0))
        up = ease(t, (0.04, 0), (0.12, 1), (0.46, 1), (0.54, 0))
        at = at + Vector((0, 0, 0.35 * math.sin(math.pi * ease(t, (0.05, 0), (0.13, 1))) + 0.35 * math.sin(math.pi * ease(t, (0.45, 0), (0.53, 1)))))
        at = at + Vector((0, 0.012, 0.016)) * (writes * math.sin(t * 2 * math.pi * 60))
        p.turn("quill", y=26 * up + 5 * writes * math.sin(t * 2 * math.pi * 30), x=-12 * up)
        p.put("quill", at)
        us = flip(t, 0.60, 0.24)
        # before: `over` goes from the left, where it looks like the page, to the right under `leaf`; after: `leaf`, covered by `over`, goes back
        sunk, size, way = unseen(t, 0.48, 0.11)
        turned(p, "over", us if t >= 0.59 else [1 - way] * (LAST + 1), sunk, size)
        sunk, size, way = unseen(t, 0.87, 0.11)
        turned(p, "leaf", us if t <= 0.87 else [1 - way] * (LAST + 1), sunk, size)
        p.r["winch"] = Matrix.Rotation(-math.radians(360 * 3 * us[2]), 3, ALONG)

    def death(p, t):
        """The front gives way, and the book shuts on the house; the inkwell's quill goes over like a mast."""
        s = t * 2.4
        sag = ease(s, (0.15, 0), (0.75, 1, "in"))
        j = settle(s, 0.75, 1, 4, 6)
        p.size("house", (1 + 0.03 * sag, 1 + 0.03 * sag, 1 - 0.45 * sag))
        p.turn("house", y=3 * sag, x=2 * sag)
        p.move("book", 0, -0.16 * sag, -0.02 * sag)
        p.turn("book", x=-13 * sag + 2.5 * j, y=-5 * sag, z=4 * sag)
        u = ease(s, (0.20, 0), (1.05, 1))
        turned(p, "leaf", flip(s, 0.20, 0.85))
        fall = ease(s, (0.45, 0), (1.30, 1, "in"))
        k = settle(s, 1.30, 1, 4, 6)
        p.turn("quill", y=-84 * fall - 4 * k, x=18 * fall)
        p.size("quill", (1, 1, 1 / (1 - 0.45 * sag * (1 - fall))))
        p.r["winch"] = Matrix.Rotation(-math.radians(700 * u), 3, ALONG)

    m.clip("idle", 8.0, idle, True, trailing(True))
    m.clip("work", 6.0, work, True, trailing(True))
    m.clip("death", 2.4, death, False, trailing(False))
