"""The hawk in the Skyhawk: feathers, tail and head over the HD clips. Each is told from three numbers: how far the wing is folded,
how far it is spread wide as before a landing, and how it beats."""
import math

from mathutils import Matrix, Vector

from men import turn
from model import ease, fly, settle, tear, wave


def quick(t, *keys):
    """As birds look: a jerk, then still."""
    return ease(t, *[k if len(k) > 2 else (*k, "out") for k in keys])


def more(m, wing, tail):
    def dress(p, fold=0.0, flare=0.0, beat=(0, 0, 0, 0), sweep=0.0, fan=0.0, lift=0.0, look=(0, 0, 0)):
        for s, q in (("L", 1), ("R", -1)):
            for i, (_, _, _, _, a) in enumerate(wing):
                b = f"f{i}.{s}"
                home = 84 - 4.0 * (len(wing) - 1 - i)          # folded they lie one over the other along the back
                back = a + sweep * (1 - 0.12 * i) + (home - a) * fold - (16 - 2 * i) * flare * (1 - fold)
                up = beat[i] + 20 * flare * (1 - fold) - 20 * fold
                # first up or down about the body's length, then back about the upright
                p.turn(b, x=q * up, z=q * (back - a))
                p.move(b, 0, -q * 0.03 * fold, 0.014 * (3 - i) * fold)
            p.turn(f"t1.{s}", z=-q * (20 * fan - 16 * fold))
        p.turn("tail", y=lift)
        p.turn("head", *look)

    def beats(t, much, turns=1, late=0.05):
        return [much * (0.35 + 0.16 * i) * wave(t, turns, -0.05 - late * i) for i in range(4)]

    def idle(p, t):
        look = quick(t, (0, 0), (0.20, 0), (0.25, 16), (0.52, 16), (0.57, -14), (0.80, -14), (0.86, 0))
        tilt = quick(t, (0, 0), (0.33, 0), (0.37, 12), (0.52, 12), (0.57, 0))
        dress(p, beat=beats(t, 9), fan=0.25 * wave(t, 1, 0.2), lift=5 * wave(t, 1, -0.2), look=(tilt, 2, look))

    def walk(p, t):
        dress(p, sweep=15, beat=beats(t, 6, 2), fan=-0.55, lift=-3 + 3 * wave(t, 1), look=(0, 3 - 2 * wave(t, 1), 0))

    def attack(p, t):
        s = t * 1.4
        k = sum(ease(s, (a, 0), (a + 0.05, 1, "out"), (a + 0.45, 0)) for a in (0.0, 0.2))
        dress(p, flare=0.45 * k, beat=[b - 5 * k for b in beats(t, 7)], fan=0.9 * k, lift=10 * k, look=(0, 7 * k, 0))

    def landing(p, t):
        s = t * 1.6
        fold = ease(s, (0.95, 0), (1.45, 1)) + 0.05 * settle(s, 1.42, 1, 4, 7)
        flare = ease(s, (0.05, 0), (0.45, 1), (0.84, 1), (1.05, 0))
        # two strokes against the fall
        b = ease(s, (0.25, 0), (0.36, 24), (0.47, -20), (0.58, 20), (0.72, -18), (0.90, 0))
        dress(p, fold, flare, [b * (0.6 + 0.12 * i) for i in range(4)], fan=1.2 * flare, lift=-22 * flare + 8 * fold, look=(0, 30 * ease(s, (0.1, 0), (0.7, 1)), 0))

    def stand(p, t):
        look = quick(t, (0, 0), (0.10, 0), (0.13, 30), (0.28, 30), (0.31, 8), (0.42, 8), (0.45, -34), (0.66, -34), (0.69, 0))
        tilt = quick(t, (0, 0), (0.18, 0), (0.21, 15), (0.28, 15), (0.31, 0), (0.52, 0), (0.55, -14), (0.66, -14), (0.69, 0))
        ruffle = ease(t, (0.74, 0), (0.79, 1), (0.86, 1), (0.95, 0))        # shakes its feathers into place
        dress(p, 1 - 0.16 * ruffle, beat=[7 * ruffle * math.sin(t * 130 + i) for i in range(4)], fan=0.5 * ruffle, lift=8 + 5 * ruffle, look=(tilt, 29 + 4 * ruffle, look))

    def stalk(p, t):
        nod = math.cos(4 * math.pi * (t - 0.30))
        dress(p, 1, beat=beats(t, 5, 2), lift=6 + 5 * math.cos(4 * math.pi * (t - 0.4)), look=(0, 24 - 7 * nod, 0))
        p.move("head", 0.022 * nod, 0, 0)

    def s_attack(p, t):
        s = t * 0.7
        k = ease(s, (0, 0), (0.08, 1, "out"), (0.26, 1), (0.6, 0))
        dress(p, 1 - 0.30 * k, flare=0.3 * k, beat=[-6 * k] * 4, fan=0.8 * k, lift=8 - 10 * k, look=(0, 28 + 5 * k + 1.5 * math.sin(s * 70) * k, 0))

    def death(p, t):
        a = ease(t, (0, 0), (0.12, 1, "out"))
        for i in range(4):        # one wing breaks, the other flails
            p.turn(f"f{i}.L", x=(30 + 9 * i) * a * (1 - 0.3 * wave(t, 3, 0.1 * i)), z=14 * i * a)
            p.turn(f"f{i}.R", x=-26 * a * wave(t, 2.5, -0.08 * i), z=-8 * a)
        p.turn("head", y=-20 * a + 40 * t, x=25 * a * wave(t, 2))

    def death2(p, t):
        a = ease(t, (0, 0), (0.2, 1, "out"))
        for s, q in (("L", 1), ("R", -1)):
            for i in range(4):
                p.turn(f"f{i}.{s}", x=q * (40 * a + 12 * wave(t, 4, 0.07 * i)), z=q * (-10 + 6 * i) * a)
            p.turn(f"t1.{s}", z=-q * 25 * a)
        p.turn("head", y=-18 * a, z=20 * a * wave(t, 2))

    def s_death(p, t):
        s = t * 1.4
        k = ease(s, (0, 0), (0.18, 1, "out"), (0.45, 0.3), (0.95, 0.9, "in"))
        dress(p, 1 - 0.75 * k, beat=[(-30 + 6 * i) * ease(s, (0.5, 0), (1.0, 1, "in")) + 14 * k * math.sin(s * 25 + i) * (1 - min(s, 1)) for i in range(4)], fan=0.8 * k, lift=10, look=(20 * k, 25 + 25 * ease(s, (0.4, 0), (0.95, 1, "in")), 25 * k))
    def burn(p, much):
        for b in ("flame", "jet.L", "jet.R"):
            p.size(b, max(0.01, much))

    torn, shed = {}, {}

    def burnt(p, t):
        """On fire it still tries to fly: two weak strokes, then the feathers come off one after the other."""
        s = t * 1.5
        a, b = ease(s, (0, 0), (0.15, 1, "out")), ease(s, (0.25, 0), (0.95, 1, "in"))
        beat = 26 * ease(s, (0.05, 0), (0.2, 1), (0.6, 0)) * math.sin(s * 19)
        p.move("body", 0.35 * ease(s, (0, 0), (0.95, 1)), 0, 0.10 * a * (1 - b) - 0.13 * b)
        p.turn("body", x=10 * a + 12 * b, y=-12 * a * (1 - b) + 9 * b, z=35 * b)
        dress(p, 0.25 * b, 0.5 * a * (1 - b), [beat * (0.7 + 0.12 * i) - 12 * b for i in range(4)], fan=0.6 * a, lift=12 * a, look=(0, -20 * a * (1 - b) + 8 * b, 14 * wave(s, 2) * a * (1 - b)))
        for side in "LR":
            p.turn(f"leg.{side}", y=35 * b).turn(f"shin.{side}", y=-30 * b)
            p.size(f"gun.{side}", 0.9)
        burn(p, 0.9 * (1 - a) + 0.45 * max(0, math.sin(s * 47)) * (1 - b))
        for f, start, vel, spin, end in (("f3.L", 0.22, (-0.5, 0.9, 1.6), (260, 200, 90), turn(3, 0, 60)), ("f1.R", 0.34, (-0.9, -0.8, 1.9), (-220, 260, -120), turn(-4, 2, 130)),
                                         ("f2.L", 0.46, (-1.1, 0.5, 1.7), (300, -160, 140), turn(2, 4, -50)), ("f3.R", 0.56, (-0.8, -0.6, 1.5), (200, 240, 60), turn(0, -4, 10)), ("t1.L", 0.66, (-1.4, 0.3, 1.5), (180, 200, 200), turn(5, 0, 160))):
            if s < start or f not in shed:
                shed[f] = (p.world(f)[1].copy(), p.world(f)[0].copy())
            else:
                fly(p, f, s, start, shed[f][0], vel, spin, 0.04, 7.0, shed[f][1], end)
    def s_burst(fn):
        """Blown apart where it stands."""
        def f(p, t):
            s = t * 1.5
            fn(p, min(s / 1.4, 1))
            flat = lambda x=0, y=0, z=0: turn(x, y, z)
            tear(p, s, torn, [("head", (1.3, 0.5, 3.6), (200, -380, 90), 0.13, flat(75, 10, 30)), ("pod.L", (0.5, 2.0, 2.6), (160, 300, 120), 0.17, flat(0, 8, 60)), ("pod.R", (-0.3, -1.8, 3.0), (-260, 200, 90), 0.17, flat(40, 0, -130)),
                              ("leg.R", (0.9, -1.1, 2.2), (120, -300, 200), 0.08, flat(85, 20, -60)), ("f0.L", (1.0, 1.6, 4.2), (300, 220, 500), 0.03, flat(4, 0, 70)), ("f2.L", (-1.2, 1.5, 3.4), (-320, 260, 380), 0.03, flat(-3, 3, 150)),
                              ("f1.R", (0.4, -2.3, 3.9), (420, -240, 300), 0.03, flat(5, 0, -95)), ("f3.R", (-1.9, -0.8, 3.1), (-200, 380, 420), 0.03, flat(0, 5, 20)), ("tail", (-2.1, 0.3, 2.9), (90, 420, 160), 0.04, flat(0, -12, 40))])
            burn(p, 0.01)
        return f
    over = dict(idle=idle, walk=walk, attack=attack, set=landing, s_idle=stand, s_walk=stalk, s_attack=s_attack, death=death, death2=death2, s_death=s_death)
    both = lambda fn, mine: lambda p, t: (fn(p, t), mine(p, t))
    m.clips = [(n, s, both(fn, over[n]), loop, after, info) for n, s, fn, loop, after, info in m.clips]
    fns = {n: fn for n, _, fn, *_ in m.clips}
    m.clip("death3", 1.5, burnt, False)
    m.clip("s_death2", 1.5, s_burst(fns["s_death"]), False)
