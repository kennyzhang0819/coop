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

    def leaf(p, a, b=0.0, c=0.0):
        """Degrees about the spine, up from the right-hand page; b and c: how much the outer parts lag behind."""
        for n, k in (("leaf0", a), ("leaf1", b), ("leaf2", c)):
            p.r[n] = Matrix.Rotation(math.radians(-k), 3, ALONG) @ p.r[n]

    def flip(p, t, at, long):
        """Turned from right to left; then, small, back to where it came from."""
        u = ease(t, (at, 0), (at + long, 1))
        bow = math.sin(math.pi * u)
        leaf(p, 168 * u, -34 * bow + 6 * u, -38 * bow * (1 if u < 0.6 else 0.4) + 6 * u)
        return u

    def hide(p, t, at):
        p.size("leaf0", ease(t, (at, 1), (at + 0.01, 0.001)))

    def idle(p, t):
        flutter = ease(t, (0.10, 0), (0.16, 1), (0.34, 0.6), (0.42, 0), (0.60, 0), (0.66, 0.8), (0.80, 0))
        leaf(p, 3 * flutter, 5 * flutter * (1 + 0.5 * wave(t, 9)), 13 * flutter * (1 + 0.6 * wave(t, 9, 0.2)))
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
        u = flip(p, t, 0.60, 0.22)
        hide(p, t, 0.95)
        if t > 0.962 and t < 0.9999:                                                  # unseen it goes back
            for n in ("leaf0", "leaf1", "leaf2"):
                p.r[n] = Matrix.Identity(3)
        p.size("leaf0", ease(t, (0.95, 1), (0.96, 0.001), (0.975, 0.001), (0.99, 1)))
        if t >= 0.9999:
            for n in ("leaf0", "leaf1", "leaf2"):
                p.r[n] = Matrix.Identity(3)
        p.r["winch"] = Matrix.Rotation(-math.radians(360 * 3 * u), 3, ALONG)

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
        bow = math.sin(math.pi * u)
        leaf(p, 168 * u, -34 * bow + 6 * u, -38 * bow + 6 * u)
        fall = ease(s, (0.45, 0), (1.30, 1, "in"))
        k = settle(s, 1.30, 1, 4, 6)
        p.turn("quill", y=-84 * fall - 4 * k, x=18 * fall)
        p.size("quill", (1, 1, 1 / (1 - 0.45 * sag * (1 - fall))))
        p.r["winch"] = Matrix.Rotation(-math.radians(700 * u), 3, ALONG)

    m.clip("idle", 8.0, idle, True, trailing(True))
    m.clip("work", 6.0, work, True, trailing(True))
    m.clip("death", 2.4, death, False, trailing(False))
