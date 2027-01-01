"""How the Blight Den lives: a heart that is none, ribs that breathe for nobody, and once in a while he wants to get up."""
from blight_moves import *


def clips(m):
    import dragon_nest as D
    rest = {b: Vector(at) for b, (at, _) in m.bones.items()}

    def dangles(loop, wind=(0, 0, 0), floor=None):
        return lambda poses, seconds: hang(poses, seconds, [("bud", rest["bud"] + Vector((0, 0, -0.70)))], loop, stiff=9, damp=2.2, weight=12, wind=wind, limit=80, floor=floor)

    def ribs(p, out, late=0.0):
        """Opens the ribs by so many degrees; out may be a function of the rib's number."""
        for i in range(len(D.RIBS)):
            k = out(i) if callable(out) else out
            for q, s in ((1, "L"), (-1, "R")):
                p.turn(f"rib{i}.{s}", y=-q * k)

    def hands_stay(p):
        """Whatever his back does, the hands are where they were."""
        for q, s in ((1, "L"), (-1, "R")):
            p.reach(f"arm.{s}", f"fore.{s}", f"hand.{s}", rest[f"hand.{s}"], (q, 0.5, 0.4))
            p.to(f"hand.{s}", Matrix.Identity(3))

    def idle(p, t):
        beat = lambda d: (max(0.0, math.sin(2 * math.pi * (6 * t - d))) ** 3 + 0.5 * max(0.0, math.sin(2 * math.pi * (6 * t - d - 0.22))) ** 3)
        b = wave(t, 3)
        heave = ease(t, (0.58, 0), (0.68, 1, "out"), (0.74, 0.82), (0.79, 1.04), (0.86, 0, "in"))
        drop = ease(t, (0.855, 0), (0.875, 1, "out"), (0.95, 0))
        p.size("heart", 1 + 0.10 * beat(0))
        p.size("cage", 1 + 0.03 * beat(0.08))
        p.size("throat", 1 + 0.06 * beat(0.16))
        p.turn("hips", x=-1.5 * heave)
        p.move("back", 0, 0.02 * heave, 0.16 * heave - 0.05 * drop)
        p.turn("back", x=-3.5 * heave + 0.6 * b + 0.8 * drop)
        ribs(p, lambda i: 1.6 * wave(t, 3, 0.04 * i) + 2.0 * heave + 1.5 * drop)
        for q, s in ((1, "L"), (-1, "R")):
            p.turn(f"roof.{s}", y=-q * (1.6 * wave(t, 3, 0.08) + 2.0 * heave + 1.5 * drop))
        p.turn("head", x=1.5 * b - 9 * heave + 3 * drop, z=6 * wave(t, 1, 0.1) * (1 - heave), y=2 * wave(t, 1, 0.3))
        p.turn("stalk1", x=2 * b - 6 * heave, y=3 * wave(t, 1, 0.2))
        p.turn("stalk2", x=3 * wave(t, 3, 0.15) - 9 * heave, y=4 * wave(t, 1, 0.32))
        hands_stay(p)
        for q, s in ((1, "L"), (-1, "R")):
            tap = ease(t, (0.18, 0), (0.20, 1), (0.22, 0), (0.24, 1), (0.26, 0)) if q > 0 else ease(t, (0.40, 0), (0.42, 1), (0.44, 0))
            p.turn(f"fingers.{s}", x=-16 * tap + 9 * heave)

    kept = {}

    def death(p, t):
        """The heart bursts; he lets go at last. The back breaks, the ribs fall open one pair after the other, the roof comes down on
        the light, and the head lies down on its own jaw."""
        s = t * 3.0
        flare = ease(s, (0, 0), (0.35, 1, "out"), (0.48, 0, "in"))
        sink = ease(s, (0.55, 0), (1.35, 1, "in"))
        j = settle(s, 1.35, 1, 3.2, 5)
        p.size("heart", max(0.02, 1 + 0.55 * flare - 0.98 * ease(s, (0.42, 0), (0.50, 1, "in"))))
        p.size("cage", max(0.02, 1 - 0.6 * ease(s, (0.6, 0), (1.3, 1))))
        p.size("throat", max(0.02, 1 + 0.3 * flare - 0.98 * ease(s, (0.45, 0), (0.9, 1))))
        p.move("hips", 0, 0, -1.10 * sink)
        p.turn("hips", x=-3 * flare + 6 * sink)
        p.move("back", 0, 0.05 * sink, 0.14 * flare - 0.16 * sink + 0.05 * max(j, 0))
        p.turn("back", x=-4 * flare + 4 * sink, z=3 * sink)
        fall = lambda i: ease(s, (0.78 + 0.05 * i, 0), (1.45 + 0.05 * i, 1, "in"))
        ribs(p, lambda i: 4 * flare + 27 * fall(i) + 3 * settle(s, 1.35 + 0.12 * i, 1, 3, 6))
        for q, k in ((1, "L"), (-1, "R")):
            p.turn(f"roof.{k}", y=-q * (4 * flare + 33 * ease(s, (0.72, 0), (1.45, 1, "in")) + 2 * settle(s, 1.55, 1, 3, 6)))
        if s <= 0.72:
            p.turn("head", x=-16 * flare, z=5 * flare)
            kept["head"] = p.world("head")[1].copy(), p.world("head")[0].copy()
            kept.update({k: (p.world(k)[1].copy(), p.world(k)[0].copy()) for k in ("arm.L", "arm.R")})
        else:
            k = ease(s, (0.72, 0), (1.30, 1, "in"))
            at, R = kept["head"]
            lie = Vector((0.16, rest["head"].y - 0.10, 0.84))
            jj = settle(s, 1.30, 1, 3.4, 6)
            p.put("head", at.lerp(lie, k) + Vector((0, 0, 0.05 * max(jj, 0))), R.to_quaternion().slerp(turn(x=9 - 4 * jj, y=13, z=-7).to_quaternion(), k).to_matrix())
        p.turn("jaw", x=6 * ease(s, (1.20, 0), (1.32, 1, "in")))
        p.move("jaw", 0, 0, -0.10 * ease(s, (1.20, 0), (1.32, 1, "in")))
        p.turn("stalk1", x=-8 * flare + 20 * sink, y=-30 * sink)
        p.turn("stalk2", x=-10 * flare + 52 * ease(s, (0.5, 0), (1.5, 1)), y=-20 * sink)
        p.size("bud", max(0.02, ease(s, (0.9, 1), (1.02, 1.5), (1.14, 0.35))))
        hands_stay(p)
        for q, k in ((1, "L"), (-1, "R")):
            p.turn(f"fingers.{k}", x=-22 * ease(s, (0.2, 0), (0.6, 1), (1.3, 1), (1.6, 0)))

    m.clip("idle", 9.0, idle, True, dangles(True, (-0.5, 0.2, 0)))
    m.clip("death", 3.0, death, False, dangles(False, floor=0.25))
