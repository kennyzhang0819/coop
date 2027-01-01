"""How the Blighted Shop lives: it weighs, he reaches, and the light is always a little heavier. Once the light bursts, he gets his head."""
from blight_moves import *


def clips(m):
    import chop_shop as T
    rest = {b: Vector(at) for b, (at, _) in m.bones.items()}
    LONG = (Vector(T.LIGHT) - Vector(T.RIGHT)).length
    DEEP = (Vector(T.PAN) - Vector(T.LEFT)).length
    HEAD = rest["skull"]
    NECK = Vector(T.NECK) + Vector((0.01, 0, 0.14))
    UP = Matrix.Rotation(math.radians(34), 3, "X")                       # lifts the head that lies back; then it is turned to look along +x

    def grasp(p, goal, want):
        """His hand goes toward a place of the model, as far as the arm is long; want 0: it hangs in the air where it rests."""
        R, P = p.world("mchest")
        lazy = P + R @ (Vector(T.WR) + Vector((-0.02, 0, -0.16)) - rest["mchest"])
        p.reach("reach", "lower", "hand", lazy.lerp(goal, want), (-0.3, 1.0, -0.5))

    def after(loop, seconds, wants, floor=None, tail=None):
        def do(poses, s):
            hang(poses, s, [("bud", rest["bud"] + Vector((0, 0, -LONG)))], loop, stiff=8, damp=2.0, weight=14, limit=80, floor=floor)
            hang(poses, s, [("pan", rest["pan"] + Vector((0, 0, -DEEP)))], loop, stiff=8, damp=2.4, weight=16, limit=75, floor=floor)
            n = len(poses) - 1
            for i, p in enumerate(poses):
                t = i / n
                at = p.point("pan", HEAD)
                R = p.world("pan")[0]
                if tail is None:
                    look = ease(t, (0.36, 0), (0.44, 1), (0.66, 1), (0.78, 0))         # it turns to him
                    p.put("skull", at, R @ turn(z=-52 * look + 5 * wave(t, 2)) @ turn(x=10 * look))
                else:
                    tail(p, t * s, at, R)
                if tail is None:
                    grasp(p, p.world("skull")[1] + Vector((-0.20, -0.02, 0.02)), wants(t))
        return do

    def idle(p, t):
        b = wave(t, 2)
        up = ease(t, (0.34, 0), (0.50, 1), (0.60, 1.06), (0.655, 0, "in"))                # the light lets itself be lifted, and drops
        j = settle((t - 0.655) * 8, 0, 1, 1.9, 1.7) if t > 0.655 else 0
        p.turn("beam", y=8 - 19 * up + 5 * j)
        p.size("knot", (1 + 0.03 * b, 1 + 0.03 * b, 1 + 0.045 * b))
        p.turn("arm", x=1.5 * wave(t, 1, 0.1) - 2 * up, y=2.0 * wave(t, 1, 0.35))
        p.turn("fore", x=2.0 * wave(t, 1, 0.2) + 3.0 * up - 1.5 * max(j, 0))
        p.move("roofL", -0.006 * b, 0, 0.008 * b)
        p.turn("roofL", y=-1.2 * b - 0.8 * j)
        p.turn("roofR", y=1.2 * b + 0.8 * j)
        p.turn("awning", x=2.0 * wave(t, 2, 0.15))
        # he waits, sees it come down, stretches on his toes, and it is gone; he sinks back and dusts his hat
        tip = ease(t, (0.40, 0), (0.50, 0.55), (0.60, 1), (0.655, 1.1), (0.72, 0, "in"))
        sad = ease(t, (0.70, 0), (0.77, 1), (0.90, 1), (0.99, 0))
        dust = ease(t, (0.80, 0), (0.83, 1), (0.86, 0), (0.89, 1), (0.92, 0))
        p.size("foot", 1)
        p.move("man", 0.05 * tip, 0.01 * tip, 0.060 * tip - 0.022 * sad + 0.004 * b)
        p.turn("man", y=9 * tip - 3 * sad)
        p.turn("mchest", y=6 * tip + 15 * sad + 1.5 * b, x=9 * tip, z=2 * wave(t, 1, 0.3))
        p.turn("foot", y=0)
        p.turn("hat", x=-26 * dust, y=-10 * tip, z=10 * dust)

    def death(p, t):
        """The light bursts; the beam drops to his side, and the head is his again. He has just time to put it on."""
        s = t * 3.0
        flare = ease(s, (0, 0), (0.30, 1, "out"), (0.42, 0, "in"))
        gone = ease(s, (0.42, 0), (0.66, 1, "in"))
        j = settle(s, 0.66, 1, 2.6, 4)
        limp = ease(s, (1.20, 0), (1.75, 1, "in"))
        fall = ease(s, (1.30, 0), (1.95, 1, "in"))
        k = settle(s, 1.95, 1, 3.2, 6)
        p.turn("beam", y=8 - 6 * flare - 30 * gone + 6 * j + 10 * limp)
        p.size("bud", max(0.02, ease(s, (0, 1), (0.34, 1.6, "out"), (0.42, 0.02, "in"))))
        p.size("knot", 1 + 0.10 * flare - 0.45 * fall)
        p.move("knot", 0, 0, -0.55 * fall)
        p.turn("arm", x=-3 * flare + 10 * limp, y=-10 * limp)
        p.turn("fore", x=-5 * flare + 30 * limp, y=-8 * limp)
        p.size("house", (1, 1, 1 - 0.36 * fall))
        p.turn("roofL", y=-4 * flare + 34 * fall + 2 * k)
        p.turn("roofR", y=4 * flare - 31 * fall - 2 * k)
        p.move("roofL", 0.10 * fall, 0, 0.02 * fall)
        p.move("roofR", -0.08 * fall, 0, 0.0)
        p.turn("front", x=6 * fall + 1.5 * k, y=3 * fall)
        p.turn("awning", x=34 * ease(s, (1.45, 0), (1.9, 1, "in")) + 4 * k)
        # him
        has = ease(s, (0.66, 0), (1.05, 1))
        sit = ease(s, (1.45, 0), (1.95, 1, "in"))
        p.move("man", 0.05 * ease(s, (0.4, 0), (0.66, 1), (1.0, 0)) - 0.10 * sit, 0, 0.05 * ease(s, (0.4, 0), (0.66, 1), (1.0, 0)) - 0.34 * sit)
        p.turn("man", y=8 * ease(s, (0.4, 0), (0.66, 1), (1.0, 0)) - 8 * sit)
        p.turn("mchest", y=-4 * has + 14 * sit, z=-26 * has * (1 - sit) - 30 * sit)
        p.turn("hat", y=-20 * has, z=10 * has)

    def takes(p, s, at, R):
        k = ease(s, (0.70, 0), (1.08, 1))
        C, P = p.world("mchest")
        neck = P + C @ (NECK - rest["mchest"])
        own = C @ turn(z=90) @ UP
        place = at.lerp(neck, k) + Vector((0, -0.02, 0.16 * math.sin(math.pi * k)))
        q = R.to_quaternion().slerp(own.to_quaternion(), k)
        p.put("skull", place, q.to_matrix() @ turn(x=12 * ease(s, (1.5, 0), (1.95, 1))))
        want = ease(s, (0.25, 0), (0.62, 1), (1.12, 1), (1.5, 0))
        grasp(p, place + Vector((-0.02, 0.17, 0.0)) * k + Vector((-0.20, -0.02, 0.02)) * (1 - k), want)

    m.clip("idle", 8.0, idle, True, after(True, 8.0, lambda t: ease(t, (0.36, 0), (0.48, 0.8), (0.60, 1), (0.66, 1), (0.74, 0))))
    m.clip("death", 3.0, death, False, after(False, 3.0, None, floor=0.14, tail=takes))
