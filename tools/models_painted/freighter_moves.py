"""How the Freight Car moves: it rolls and rattles; its freight does not want to lie still."""
from blight_moves import *
from blight_wrecks import toss


def clips(m):
    import freighter as F
    rest = {b: Vector(at) for b, (at, _) in m.bones.items()}
    lamps = [f"lamp{n}" for *_, n in F.CORNERS]

    def dangles(loop, wind=(0, 0, 0), stiff=10, floor=None):
        def do(poses, seconds):
            for b in lamps:
                hang(poses, seconds, [(b, rest[b] + Vector((0, 0, -0.38)))], loop, stiff=stiff, damp=2.4, weight=13, wind=wind, limit=80, floor=floor)
        return do

    def knock(t, *at):
        return sum(ease(t, (a, 0), (a + 0.018, 1, "out"), (a + 0.055, 0, "in")) for a in at)

    def idle(p, t):
        """Two knocks under the lid. Nothing. Then it comes up, a hand feels along the edge, and is thought better of."""
        open_ = ease(t, (0.34, 0), (0.44, 1, "out"), (0.64, 0.92), (0.70, 0, "in"))
        k = knock(t, 0.10, 0.17) + 0.5 * knock(t, 0.702)
        p.turn("lid", y=-10 * k - 30 * open_, z=3 * open_)
        feel = ease(t, (0.38, 0), (0.48, 1), (0.60, 1), (0.66, 0))
        p.move("hand", 0.05 * noisy(t, 3, (5, 7, 9)) * feel, -0.07 * feel, -0.34 + 0.38 * feel)
        p.turn("hand", x=10 * feel + 6 * noisy(t, 5, (9, 12, 7)) * feel, z=14 * noisy(t, 8, (5, 6, 8)) * feel)
        p.move("heap", 0, 0, 0.012 * k)
        p.size("tarp", (1, 1 + 0.008 * wave(t, 2), 1 + 0.014 * wave(t, 2)))
        p.turn("upright", y=-2.0 * knock(t, 0.84, 0.88), z=1.5 * knock(t, 0.84))

    def walk(p, t):
        """One turn of the wheels; the heap is always a breath late."""
        for n in "ABCD":
            p.turn(f"wheel{n}", y=360 * t)
        p.move("body", 0, 0, 0.014 * wave(t, 2))
        p.turn("body", x=1.4 * wave(t, 1), y=0.5 * wave(t, 2, 0.2))
        p.turn("heap", x=1.2 * wave(t, 1, 0.12))
        p.size("tarp", (1, 1 + 0.010 * wave(t, 2, 0.1), 1 + 0.018 * wave(t, 2, 0.1)))
        r = max(0.0, wave(t, 2, 0.05))
        p.turn("lid", y=-7 * r)
        p.move("hand", 0, 0, -0.34)
        p.turn("upright", y=-1.6 * r, x=1.5 * wave(t, 1, 0.15))

    def put_wheels(p, a):
        up = p.world("body")
        for n in "ABCD":
            p.put(f"wheel{n}", up[1] + up[0] @ (rest[f"wheel{n}"] - rest["body"]), up[0] @ Matrix.Rotation(math.radians(a), 3, "Y"))

    def topple(p, t):
        """It leaves the track, goes over and tips out what it carried."""
        s = t * 2.4
        hop = ease(s, (0, 0), (0.22, 1, "out"), (0.44, 0, "in"))
        fall = ease(s, (0.30, 0), (1.00, 1, "in"))
        j = settle(s, 1.00, 1, 3.2, 5)
        p.move("body", 0.15 * fall, -0.86 * fall, 0.18 * hop + 0.22 * fall + 0.04 * max(j, 0))
        p.turn("body", x=8 * hop + 82 * fall - 5 * j, z=-6 * fall, y=-3 * hop)
        slip = ease(s, (0.80, 0), (1.55, 1, "out"))
        p.move("heap", 0, 0, 0.32 * slip)
        p.turn("heap", x=5 * slip)
        p.move("tarp", -0.12 * slip, -0.06 * slip, 0.20 * slip)
        p.turn("tarp", z=-7 * slip)
        put_wheels(p, 200 * ease(s, (0, 0), (2.2, 1, "out")))
        p.move("hand", 0, 0, -0.34)
        if s <= 0.86:
            topple.at = {b: (p.world(b)[1].copy(), p.world(b)[0].copy()) for b in ("lid", "upright")}
        fly(p, "lid", s, 0.86, topple.at["lid"][0], (0.6, -2.0, 1.2), (60, 20, 70), 0.10, 9.0, topple.at["lid"][1], turn(x=180, y=4, z=40))
        fly(p, "upright", s, 0.86, topple.at["upright"][0], (0.9, -1.5, 0.8), (40, 20, -40), 0.20, 9.0, topple.at["upright"][1], turn(x=88, y=4, z=-36))
        for i, b in enumerate(lamps):
            p.size(b, ease(s, (0.9 + 0.12 * i, 1), (0.96 + 0.12 * i, 1.3), (1.10 + 0.12 * i, 0.5)))

    kept = {}

    def burst(p, t):
        """Coffins into the air."""
        s = t * 2.0
        if s <= 0.05:
            kept.clear()
            kept.update({b: (p.world(b)[1].copy(), p.world(b)[0].copy()) for b in ("heap", "tarp", "lid", "upright", "wheelA", "wheelB", "wheelC", "wheelD", "hand")})
        up = math.sin(math.pi * ease(s, (0.05, 0), (0.50, 1, "line")))
        down = ease(s, (0.05, 0), (0.55, 1, "in"))
        for b, v, spin, fl, end in (("heap", (0.3, 1.5, 2.9), (140, 20, 20), 0.95, turn(x=96, z=14)), ("tarp", (-1.3, -1.5, 4.0), (-120, 40, 60), 0.62, turn(x=-160, y=6, z=30)), ("lid", (0.9, -1.8, 5.2), (220, 320, 90), 0.10, turn(x=180, z=60)),
                                    ("hand", (1.6, -1.1, 4.6), (200, 260, 60), 0.08, turn(x=-88, z=20)), ("upright", (2.1, 1.0, 4.4), (60, 260, 60), 0.20, turn(y=86, z=30)),
                                    ("wheelA", (-1.6, -1.4, 3.0), (200, 50, 30), 0.72, turn(x=86)), ("wheelD", (1.5, -1.6, 3.2), (-210, 50, 30), 0.72, turn(x=-86)),
                                    ):
            at, R = kept[b]
            fly(p, b, s, 0.05, at, v, spin, fl, 9.0, R, end)
        p.move("body", 0, 0, 0.25 * up - 0.26 * down)
        p.turn("body", y=5 * up - 2 * down, x=-4 * down)
        for i, b in enumerate(lamps):
            p.size(b, ease(s, (0, 1.4), (0.6 + 0.1 * i, 0.9), (1.0 + 0.1 * i, 0.4)))

    def burn(p, t):
        """Burnt: every lid beats, the hand comes out and claws at the air; then the waggon's back breaks."""
        s = t * 2.6
        mad = ease(s, (0, 0), (0.15, 1), (1.15, 1), (1.5, 0))
        a = ease(s, (1.20, 0), (1.70, 1, "in"))
        j = settle(s, 1.70, 1, 3.4, 6)
        beat = abs(math.sin(s * 14))
        p.move("body", 0, 0.02 * math.sin(s * 27) * mad, 0.02 * beat * mad - 0.26 * a - 0.02 * j)
        p.turn("body", y=5 * a, x=1.5 * math.sin(s * 21) * mad + 3 * a)
        p.turn("heap", y=-7 * a - j, x=3 * math.sin(s * 16) * mad - 5 * a)
        p.move("heap", 0, 0, 0.05 * beat * mad - 0.06 * a)
        p.turn("lid", y=-46 * beat * mad - 20 * a, z=12 * a)
        out = ease(s, (0.1, 0), (0.35, 1), (1.3, 1), (1.7, 0.4))
        p.move("hand", 0, -0.05 * out, -0.34 + 0.44 * out)
        p.turn("hand", x=26 * math.sin(s * 11) * mad + 50 * a, y=20 * math.sin(s * 8.5) * mad)
        p.turn("upright", y=-8 * abs(math.sin(s * 9)) * mad - 16 * a, x=6 * math.sin(s * 12) * mad)
        p.size("tarp", (1 + 0.02 * mad, 1 - 0.06 * a, 1 + 0.05 * beat * mad - 0.16 * a))
        for i, b in enumerate(lamps):
            p.size(b, 1 + 0.4 * mad * math.sin(s * 21 + 2 * i) - 0.6 * ease(s, (0.9 + 0.14 * i, 0), (1.1 + 0.14 * i, 1)))
        for n, q in zip("ABCD", (1, -1, 1, -1)):
            p.turn(f"wheel{n}", x=8 * q * a)
            p.move(f"wheel{n}", 0.05 * q * a, 0, 0)

    def wreck(q, leans=False):
        """It runs into the one before it. q: to which side it falls, 1 is its left; leans: it runs up on the other and stays there."""
        held = {}
        KEEP = ("tarp", "lid", "upright", "hand", "box0", "box1", "box2", "box3")

        def f(p, t):
            s = t * 2.2
            jolt = ease(s, (0, 0), (0.05, 1, "out"), (0.16, 0.15), (0.3, 0))
            tail = ease(s, (0.02, 0), (0.24, 1, "out"), (0.60, 0, "in"))
            if leans:
                climb = ease(s, (0.04, 0), (0.55, 1, "out"))
                j = settle(s, 0.62, 1, 3.0, 4.5)
                p.move("body", -0.10 * jolt, 0.30 * q * climb, 0.56 * climb - 0.05 * max(-j, 0))
                p.turn("body", y=7 * jolt - 21 * climb - 2.5 * j, x=-19 * q * climb + 4 * j, z=15 * q * climb)
                away = 0.58
            else:
                fall = ease(s, (0.22, 0), (0.85, 1, "in"))
                j = settle(s, 0.85, 1, 3.4, 5)
                p.move("body", -0.12 * jolt, 0.80 * q * fall, 0.34 * tail + 0.16 * fall + 0.06 * max(j, 0))
                p.turn("body", y=11 * tail - 2 * fall, x=(-88 * fall + 6 * j) * q, z=(24 if q > 0 else 30) * q * fall)
                away = 0.66
            up = p.world("body")
            for n in "ABCD":
                p.put(f"wheel{n}", up[1] + up[0] @ (rest[f"wheel{n}"] - rest["body"]), up[0] @ Matrix.Rotation(math.radians(70 * ease(s, (0, 0), (0.9, 1, "out")) * (1 if n in "AB" else -0.6)), 3, "Y"))
            p.turn("lid", y=-16 * jolt - 14 * tail)
            p.turn("heap", y=4 * jolt)
            feel = ease(s, (0.05, 0), (0.25, 1))
            p.move("hand", 0, -0.05 * feel, -0.34 + 0.40 * feel)
            for i, b in enumerate(lamps):
                o = 0.75 + 0.17 * ((i * 3) % 4)
                p.size(b, ease(s, (o, 1), (o + 0.05, 1.35), (o + 0.16, 0.4), (o + 0.24, 0.8), (o + 0.5 + 0.1 * i, 0.001)))
            if s <= away:
                held.clear()
                held.update({b: (p.world(b)[1].copy(), p.world(b)[0].copy()) for b in KEEP})
                return
            if leans:
                rows = (("box0", (-1.5, 1.5, 2.6), (-60, 60, 50), -0.10, turn(y=3, z=40)), ("box1", (-2.3, 1.1, 2.0), (-50, 40, -30), -0.10, turn(x=-4, z=-28)), ("box2", (-1.0, 2.5, 2.4), (-90, 30, 60), 0.06, turn(x=-82, z=18)), ("box3", (-1.9, -1.3, 2.2), (70, 40, 30), -0.10, turn(x=5, z=12)),
                        ("lid", (-0.4, 2.4, 2.8), (150, 90, 60), -0.18, turn(x=180, z=50)), ("upright", (1.1, 1.9, 2.2), (-40, 60, 30), -0.06, turn(y=88, z=52)), ("hand", (0.8, 2.3, 3.6), (200, 200, 60), -0.10, turn(x=-88, z=20)))
            else:
                rows = (("box0", (0.5, 2.9, 1.9), (-70, 50, 60), -0.10, turn(y=4, z=48)), ("box1", (-0.9, 2.3, 1.5), (-50, 20, -40), -0.10, turn(x=-5, z=-22)), ("box2", (0.0, 1.5, 2.5), (-120, 30, 40), 0.06, turn(x=-84 * q, z=10)), ("box3", (1.8, 2.3, 1.8), (-60, 60, 50), -0.10, turn(x=3, z=78)),
                        ("lid", (1.1, 2.0, 3.0), (160, 90, 60), -0.18, turn(x=180, z=50)), ("upright", (1.6, 2.6, 2.4), (-60, 90, 40), -0.06, turn(y=86, z=30)), ("hand", (1.3, 3.1, 3.6), (200, 200, 60), -0.10, turn(x=-88, z=20)),
                        ("tarp", (-1.5, 1.5, 3.3), (-60, 30, 30), 0.34, turn(x=-7, y=4, z=26)))
            for b, v, spin, fl, end in rows:
                at, R = held[b]
                e = end if q > 0 else Matrix(((1, 0, 0), (0, -1, 0), (0, 0, 1))) @ end @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, 1)))      # the same seen in a mirror
                toss(p, b, s, away, at, (v[0], v[1] * q, v[2]), (spin[0] * q, spin[1], spin[2] * q), fl, R, e)
            for k, (o, a) in enumerate(((1.30, 128), (1.18, 112), (1.34, 150), (1.24, 138))):                                                       # they spring open where they land
                w = ease(s, (o, 0), (o + 0.20, 1.08, "out"), (o + 0.34, 0.95), (o + 0.46, 1))
                p.turn(f"boxlid{k}", x=-a * w)
                p.move(f"boxlid{k}", 0, 0.05 * w, 0.04 * w)
        return f

    m.info["stride"] = round(2 * math.pi * F.R, 2)
    m.info["long"] = 4.8
    m.clip("idle", 6.6, idle, True, dangles(True, (-0.4, 0.3, 0)))
    m.clip("walk", 1.2, walk, True, dangles(True, (-3.0, 0, 0)))
    m.clip("wreck", 2.2, wreck(1), False, dangles(False, floor=-0.02))
    m.clip("wreck2", 2.2, wreck(-1), False, dangles(False, floor=-0.02))
    m.clip("wreck3", 2.2, wreck(1, True), False, dangles(False, floor=-0.02))
    m.clip("death", 2.4, topple, False, dangles(False, floor=0.1))
    m.clip("death2", 2.0, burst, False, dangles(False, floor=0.1))
    m.clip("death3", 2.6, burn, False, dangles(False, floor=0.1))
