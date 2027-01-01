"""How the Grub Hole lives: the crank turns, the grub comes up a hand's breadth, clutches the rope, and slides back into the shaft."""
from blight_moves import *


def clips(m):
    import grub_hole as T
    rest = {b: Vector(at) for b, (at, _) in m.bones.items()}
    CRANK = Vector(T.DRUM) + Vector((0.88, 0, -0.21))
    TOP = Vector(T.DRUM) + Vector((0, -0.155, 0))
    LOW = Vector(T.MOUTH) - Vector(T.OUT) * 0.05
    F = (TOP.z - T.KNOT[2]) / (TOP.z - LOW.z)

    def holds(p):
        """The rag stays at its place on the rope, and the growth at the crank."""
        a, b = p.point("frame", TOP), p.point("head", LOW)
        was, now = LOW - TOP, b - a
        p.put("rag", a.lerp(b, F), was.rotation_difference(now).to_matrix())

    def grip(p, way=1.0):
        q = p.point("drum", CRANK)
        R, P = p.world("vine")
        root = P + R @ (rest["grip"] - rest["vine"])
        was, now = CRANK - rest["grip"], q - root
        p.to("grip", was.rotation_difference(now).to_matrix())
        p.size("grip", 1 + (now.length / was.length - 1) * way)

    def flap(loop):
        return lambda poses, s: hang(poses, s, [(b, rest[b] + Vector((0.05 * k, -0.02, -0.34))) for b, k in (("ragL", 1), ("ragR", -1))], loop, stiff=12, damp=2.4, weight=12, wind=(0.6, -0.8, 0), limit=70)

    def paddle(p, t, k, turns):
        for s, q in (("L", 1), ("R", -1)):
            for j in range(3):
                w = math.sin(2 * math.pi * (t * turns + j * 0.22 + (0.5 if q < 0 else 0)))
                p.turn(f"leg{j}.{s}", x=-16 * w * k, z=q * 14 * w * k)

    def idle(p, t):
        """Six seconds: three pulls at the crank, each a little higher; it hangs; the crank lets go."""
        up = ease(t, (0.10, 0), (0.20, 0.36), (0.25, 0.32), (0.35, 0.70), (0.40, 0.66), (0.50, 1.0), (0.64, 0.97), (0.72, 0, "in"))
        j = settle((t - 0.72) * 6, 0, 1, 2.2, 3.0) if t > 0.72 else 0
        b = wave(t, 2)
        h = 0.26 * up - 0.05 * max(j, 0)
        p.turn("drum", x=360 * up)
        p.move("seg0", 0, 0, 0.35 * h)
        thin = 1 - 0.10 * up + 0.07 * j
        p.size("seg0", (thin, thin, 1))
        for i, k in ((1, 0.25), (2, 0.25), (3, 0.15)):
            p.move(f"seg{i}", 0, 0, k * h)
            w = 1 + 0.022 * wave(t, 2, -0.12 * i) - 0.01 * up
            p.size(f"seg{i}", (w, w, 1))
            p.turn(f"seg{i}", x=1.6 * wave(t, 1, 0.1 * i) - 1.5 * up, y=(2.4 + 2.5 * ease(t, (0.5, 0), (0.55, 1), (0.64, 1), (0.7, 0))) * math.sin(2 * math.pi * (t * (2 if i < 9 else 1) - 0.13 * i)))
        p.turn("head", x=-3 * up + 2 * wave(t, 2, 0.3), z=5 * wave(t, 1, 0.2))
        bite = 0.5 + 0.5 * math.cos(2 * math.pi * t * 6)
        p.turn("hookL", y=9 * bite)
        p.turn("hookR", y=-9 * bite)
        paddle(p, t, 1.0, 6)
        p.turn("vine", x=1.5 * wave(t, 1, 0.3), y=1.5 * wave(t, 2, 0.1))
        p.turn("frame", x=-0.9 * up + 0.8 * j)
        for i, turns in ((0, 3), (1, 2), (2, 3)):                                          # the young hump along on the spot
            w = math.sin(2 * math.pi * (t * turns + 0.3 * i))
            p.size(f"y{i}", (1 - 0.09 * w, 1 - 0.09 * w, 1 + 0.16 * max(w, 0)))
            p.turn(f"y{i}", z=9 * wave(t, 1, 0.3 * i))
        holds(p)
        grip(p)

    def death(p, t):
        """The light swells in its belly and bursts; the rope runs out, and what is left goes down the shaft with posts and drum after it."""
        s = t * 2.2
        flare = ease(s, (0, 0), (0.36, 1, "out"), (0.44, 0.0, "in"))
        gone = ease(s, (0.44, 0), (1.05, 1, "in"))
        fall = ease(s, (0.80, 0), (1.35, 1, "in"))
        k = settle(s, 1.35, 1, 3.2, 6)
        slack = ease(s, (0.40, 0), (0.60, 1))
        p.turn("drum", x=-900 * ease(s, (0.44, 0), (1.15, 1)))
        p.move("seg0", 0, 0, 0.10 * flare - 0.55 * gone)
        whole = 1.0
        for i in range(4):
            w = 1 + (0.06, 0.16, 0.14, 0.0)[i] * flare - (0.05 if i else 0.10) * slack - (0.02 if i else 0.30) * gone
            whole *= 1 + (0.06, 0.16, 0.14, 0.0)[i] * flare
            p.size(f"seg{i}", (w, w, 1 if i else 1))
            if i:
                p.move(f"seg{i}", 0, 0, 0.03 * flare - 0.15 * gone)
                p.turn(f"seg{i}", x=16 * gone, y=7 * gone)
        dark = ease(s, (0, 1), (0.30, 1.035), (0.42, 1.035), (0.47, 0.80))
        for i in range(4):
            p.size(f"lit{i}", (dark, dark, 1))
        p.size("head", 1 / whole)                                                        # the head does not swell with the belly
        p.turn("head", x=-16 * flare + 26 * gone, z=14 * gone)
        open_ = 26 * flare + 14 * slack
        p.turn("hookL", y=open_)
        p.turn("hookR", y=-open_)
        paddle(p, t, 1.4 * (1 - gone), 7)
        p.turn("frame", x=62 * fall + 3 * k, y=-9 * fall)
        p.move("frame", 0, 0.02 * fall, -0.05 * fall)
        p.turn("vine", x=16 * fall, y=22 * fall)
        for i, (x, y) in enumerate(((-1.0, -0.5), (1.0, 0.1), (0.5, -1.0))):                # the young roll off
            r = ease(s, (0.50 + 0.1 * i, 0), (1.1 + 0.1 * i, 1))
            z = rest[f"y{i}"].z
            p.move(f"y{i}", 0.16 * x * r, 0.14 * y * r, -max(0.0, z - 0.06) * r ** 2 + 0.12 * math.sin(math.pi * r))
            p.turn(f"y{i}", x=180 * r * (1 if i % 2 else -1))
            p.move(f"y{i}", 0, 0, 0.10 * r)
        holds(p)
        grip(p, 1 - fall)

    m.clip("idle", 6.0, idle, True, flap(True))
    m.clip("death", 2.2, death, False, flap(False))
