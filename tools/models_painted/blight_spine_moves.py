"""How the angler lives: he sits, nods off, his bait dips as if something bit; at the blow the rod goes back over his shoulder and out."""
from blight_moves import *


def clips(m):
    import blight_spine as T
    rest = {b: Vector(at) for b, (at, _) in m.bones.items()}

    def holds(p, k=1.0):
        """Both hands stay at the rod, whatever it does. k: how firmly."""
        R = p.world("rod1")[0]
        for n, s in (("L", 1), ("R", -1)):
            p.reach(f"arm{n}", f"fore{n}", f"hand{n}", p.point("rod1", rest[f"hand{n}"]), (-0.2, 1.0 * s, -0.8))
            p.to(f"hand{n}", R)

    def line(loop, wind=(0, 0, 0), floor=None, grip=True):
        def do(poses, s):
            hang(poses, s, [("line1", rest["line2"]), ("line2", rest["bait"]), ("bait", rest["bait"] + Vector((0, 0, -0.3)))], loop, stiff=8, damp=2.4, weight=16, wind=wind, limit=85, floor=floor)
        return do

    def bend(p, k):
        """The rod bows forward and down by so much."""
        p.turn("rod2", y=14 * k)
        p.turn("rod3", y=26 * k)

    def idle(p, t):
        b = wave(t, 2)
        doze = ease(t, (0.05, 0), (0.30, 1), (0.52, 1), (0.545, 0, "out"))                 # he nods off, and something bites
        bite = ease(t, (0.52, 0), (0.535, 1, "out"), (0.56, 0.2), (0.58, 1, "out"), (0.62, 0))
        up = ease(t, (0.56, 0), (0.66, 1), (0.74, 1), (0.90, 0))                           # he lifts it out: nothing
        p.turn("man", y=3 + 6 * doze - 9 * up + 1.2 * b, x=1.5 * wave(t, 1, 0.2))
        p.size("man", (1 + 0.008 * b, 1 + 0.008 * b, 1 + 0.010 * b))
        p.turn("skull", y=22 * doze - 8 * up + 2 * b, z=14 * ease(t, (0.72, 0), (0.77, 1), (0.84, -0.6), (0.90, 0)))
        p.turn("hat", y=5 * doze)
        p.turn("rod1", y=6 * doze - 13 * up + 1.2 * wave(t, 2, 0.2), z=3 * wave(t, 1, 0.4))
        bend(p, 0.12 * b + 0.25 * doze + 0.9 * bite - 0.2 * up)
        p.turn("reel", y=-720 * ease(t, (0.58, 0), (0.72, 1)))
        p.turn("reeds", x=1.6 * wave(t, 2, 0.3), y=1.6 * wave(t, 1, 0.1))
        holds(p)

    def attack(p, t):
        """0.9 s; the bait is with the foe at 0.27."""
        s = t * 0.9
        back = ease(s, (0, 0), (0.15, 1, "out"), (0.25, 0, "in"))
        out = ease(s, (0.15, 0), (0.27, 1, "in"), (0.38, 0.9), (0.62, 0))
        j = settle(s, 0.60, 1, 4, 6) if s > 0.60 else 0
        p.turn("man", y=-15 * back + 17 * out, z=-6 * back)
        p.turn("skull", y=8 * back - 10 * out)
        p.turn("hat", y=-7 * out)
        p.turn("rod1", y=-34 * back + 30 * out + 2 * j)
        bend(p, -0.9 * ease(s, (0.10, 0), (0.20, 1), (0.25, 0)) + 0.75 * out + 0.25 * j)
        p.to("line1", turn(y=62 * back - 84 * out + 14 * j))                            # as it stands in the world: straight out at him
        p.turn("line2", y=36 * back + 10 * j)
        g = 1 + 0.35 * out
        p.size("line1", (1, 1, g))
        p.size("line2", (1, 1, 1 / g))
        p.turn("bait", y=-10 * out + 15 * j)
        p.size("bait", ease(s, (0.16, 1), (0.18, 0.02), (0.54, 0.02), (0.57, 1)))         # meanwhile the effect flies it (`_line` in view/fx_hd.gd)
        p.turn("reel", y=720 * ease(s, (0.16, 0), (0.30, 1)) - 720 * ease(s, (0.36, 0), (0.80, 1)))
        holds(p)

    def death(p, t):
        """The light bursts on its hook. The rod springs up, and with nothing on the line any more he goes over sideways into his pond; the hat stays."""
        s = t * 2.4
        flare = ease(s, (0, 0), (0.30, 1, "out"), (0.42, 0, "in"))
        p.size("bait", max(0.02, ease(s, (0, 1), (0.34, 1.6, "out"), (0.42, 0.02, "in"))))
        snap = ease(s, (0.40, 0), (0.50, 1, "out"))
        over = ease(s, (0.55, 0), (1.20, 1, "in"))
        sink = ease(s, (1.10, 0), (1.65, 1, "in"))
        p.turn("man", y=-6 * flare - 14 * snap, x=92 * over)
        p.move("man", 0.06 * over, -0.20 * over, 0.10 * math.sin(math.pi * over) - 0.26 * over - 0.75 * sink)
        p.turn("legs", x=80 * over, z=-50 * over)
        p.move("legs", 0.06 * over, -0.20 * over, 0.10 * math.sin(math.pi * over) - 0.24 * over - 0.95 * sink)
        p.turn("skull", y=-16 * snap + 10 * over)
        bend(p, 0.5 * flare - 0.9 * ease(s, (0.40, 0), (0.48, 1, "out"), (0.60, -0.5), (0.72, 0.3), (0.85, 0)))
        p.turn("rod1", y=-20 * snap)
        for n, q in (("L", 1), ("R", -1)):
            p.turn(f"arm{n}", y=-40 * snap, x=q * 20 * over)
        p.turn("reeds", x=7 * settle(s, 1.15, 1, 2.5, 3))
        # the hat is left lying on the water
        lie = ease(s, (0.72, 0), (1.35, 1))
        if s > 0.72:
            R, P = p.world("hat")
            bob = 0.012 * math.sin(s * 6) * lie
            to = Vector((-0.12, -0.60, 0.10 + bob))
            p.put("hat", P.lerp(to, lie) + Vector((0, 0, 0.35 * math.sin(math.pi * lie))), R.to_quaternion().slerp(turn(z=70, y=-4).to_quaternion(), lie).to_matrix())

    for pre in ("", "s_"):                                                             # data/units.json gives it the prefix of a form it does not have
        m.clip(pre + "idle", 8.0, idle, True, line(True, (0.2, 0.6, 0)))
        m.clip(pre + "attack", 0.9, attack, False, hit=0.27)
    m.clip("death", 2.4, death, False, line(False))
