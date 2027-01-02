"""How the Hunger moves: a great weight that something in front drags along. It opens before it bites, and shuts with the blow. Seconds are the
game's: what a skill does, sim/missions/hunt.gd does on the tick it is told."""
import math

from mathutils import Matrix, Vector

from hunger_moves import fold
from model import ease, settle, stride_foot, wave

FLIGHT = 0.45      # hunt_pounce in data/abilities.json
RUN, WALK = 2.9, 1.9      # how far one round of its steps goes


def stand(m, p, **off):
    """Feet where they belong, or moved: FL=dict(x, y, z, pitch); all=... for everybody."""
    every = off.pop("all", {})
    for key, hip, knee, foot, at, q in m.legs:
        o = {**every, **off.get(key, {})}
        to = Vector(at) + Vector((o.get("x", 0), q * o.get("y", 0), o.get("z", 0)))
        p.reach(hip, knee, foot, to, (0.05, 0.45 * q, 1.0))
        p.put(foot, to, Matrix.Rotation(math.radians(o.get("pitch", 0)), 3, "Y"))


def clips(m):
    n = len(m.fold)
    m.info["stride"] = WALK

    def body(p, z=0.0, x=0.0, y=0.0, pitch=0.0, roll=0.0, yaw=0.0, neck=0.0, nyaw=0.0, k=0.10, ember=0.0, flick=None):
        p.move("body", x, y, z)
        p.turn("body", y=pitch, x=roll, z=yaw)
        p.turn("neck", y=neck, z=nyaw)
        p.size("lip", 1 + 0.06 * max(0, k))
        fold(m, p, (lambda i: k + (flick(i) if flick else 0)))

    def idle(p, t):
        """Breathes, smells to both sides, and once all its horns lift and lie down one after the other."""
        s = t * 6.0
        b = wave(t, 3)
        look = ease(s, (0.5, 0), (1.1, 1, "out"), (2.0, 1), (2.8, -1), (3.6, -1), (4.3, 0))
        body(p, z=-0.03 + 0.022 * b, pitch=0.8 * b, neck=-2 + 2.5 * b, nyaw=15 * look, yaw=2.5 * look, k=0.28 + 0.06 * b, flick=lambda i: 0.34 * ease(s - 0.07 * i, (4.3, 0), (4.6, 1, "out"), (4.8, 1), (5.15, 0, "in")))
        p.size("body", (1, 1 + 0.018 * b, 1 + 0.025 * b))
        p.turn("tail", z=9 * wave(t, 1, 0.2) - 5 * look)
        p.turn("tail2", z=12 * wave(t, 1, 0.05), y=-6 * b)
        paw = ease(s, (2.2, 0), (2.4, 1), (2.6, 0))
        stand(m, p, AR=dict(z=0.16 * paw, x=0.10 * paw, pitch=18 * paw))

    def gait(p, t, far, stand_, lift, order, duck, sway, beat, k):
        """order: when each foot comes down, in parts of a round."""
        down = beat * math.cos(4 * math.pi * (t - 0.06))
        side = wave(t, 1, 0.10)
        body(p, z=-duck - 0.045 * down, x=0.03 * down, y=0.02 * side, pitch=3 + 2.2 * down, roll=sway * side, yaw=sway * 0.6 * wave(t, 1, 0.35), neck=3 - 4.5 * down, nyaw=-sway * 0.9 * wave(t, 1, 0.30), k=k + 0.06 * down)
        p.turn("tail", z=-sway * 1.8 * wave(t, 1, 0.15), y=-3 * down)
        p.turn("tail2", z=-sway * 2.4 * wave(t, 1, 0.0), y=-5 * down)
        off = {}
        for key, at in order.items():
            x, z, pitch = stride_foot(t + at, far, stand_, lift, 0.5, (-12, 34), 26)
            off[key] = dict(x=x, z=z, pitch=pitch)
        stand(m, p, **off)

    TRIPOD = {"AL": 0.0, "BR": 0.05, "CL": 0.0, "AR": 0.5, "BL": 0.55, "CR": 0.5}
    walk = lambda p, t: gait(p, t, WALK, 0.60, 0.20, {"AL": 0.0, "BR": 0.10, "CL": 0.22, "AR": 0.5, "BL": 0.60, "CR": 0.72}, 0.04, 4.0, 1.0, 0.32)
    run = lambda p, t: gait(p, t, RUN, 0.42, 0.34, TRIPOD, 0.10, 6.0, 1.7, 0.46)

    def attack(p, t):
        """Rears back with the shutter open, falls forward, and it shuts on whoever is there."""
        s = t * 0.80
        back = ease(s, (0, 0), (0.20, 1, "out"), (0.25, 1), (0.32, 0, "in"))
        out = ease(s, (0.22, 0), (0.32, 1, "in"), (0.42, 0.95), (0.74, 0))
        shut = ease(s, (0, 0.12), (0.18, 0.92, "out"), (0.285, 0.98), (0.325, -0.06, "in"), (0.45, 0.0), (0.8, 0.28))
        jar = settle(s, 0.33, 1, 6, 8)
        body(p, x=-0.22 * back + 0.42 * out, z=0.10 * back - 0.14 * out - 0.03 * jar, pitch=-13 * back + 10 * out + 2 * jar, neck=-16 * back + 24 * out + 4 * jar, nyaw=5 * jar, k=shut)
        p.turn("tail", y=12 * back - 16 * out)
        p.turn("tail2", y=14 * back - 20 * out)
        stand(m, p, AL=dict(x=0.24 * out, z=0.22 * back * (1 - out), y=0.10 * out, pitch=-20 * back), AR=dict(x=0.24 * out, z=0.22 * back * (1 - out), y=0.10 * out, pitch=-20 * back), CL=dict(pitch=12 * out), CR=dict(pitch=12 * out))

    def leap(p, t):
        """Ducks, is gone, and comes down on all six with the mouth first. It is in the air for FLIGHT; how high is the view's."""
        s = t * 1.25
        duck = ease(s, (0, 0.55), (0.05, 1, "out"), (0.11, 0, "in"))
        up = ease(s, (0.05, 0), (0.14, 1), (0.28, 0), (FLIGHT, -1, "in"), (FLIGHT + 0.06, 0, "out"))      # + nose up, - nose down
        hit = ease(s, (FLIGHT - 0.01, 0), (FLIGHT + 0.05, 1, "out"), (FLIGHT + 0.20, 0.8), (1.15, 0))
        jar = settle(s, FLIGHT + 0.03, 1, 6, 7)
        gape = ease(s, (0.04, 0.05), (0.20, 1.0, "out"), (FLIGHT + 0.01, 1.05), (FLIGHT + 0.09, 0.0, "in"), (0.8, 0.06), (1.25, 0.12))
        body(p, z=-0.30 * duck - 0.36 * hit - 0.05 * jar, pitch=-20 * up + 3 * jar, neck=-8 * up + 14 * hit, roll=2 * jar, k=gape)
        p.turn("tail", y=22 * up - 18 * hit)
        p.turn("tail2", y=26 * up - 20 * hit)
        air = ease(s, (0.05, 0), (0.12, 1), (FLIGHT - 0.06, 1), (FLIGHT, 0, "in"))
        reach = ease(s, (0.20, 0), (FLIGHT - 0.06, 1), (FLIGHT, 0.5))
        f = dict(z=0.10 * air)
        stand(m, p, AL=dict(x=-0.20 * air + 0.55 * reach + 0.14 * hit, y=0.14 * hit - 0.20 * air, pitch=40 * air * (1 - reach), **f), AR=dict(x=-0.20 * air + 0.55 * reach + 0.14 * hit, y=0.14 * hit - 0.20 * air, pitch=40 * air * (1 - reach), **f),
              BL=dict(x=-0.25 * air, y=0.14 * hit - 0.30 * air, pitch=40 * air, **f), BR=dict(x=-0.25 * air, y=0.14 * hit - 0.30 * air, pitch=40 * air, **f),
              CL=dict(x=-0.50 * air + 0.05 * hit, y=0.10 * hit - 0.30 * air, pitch=70 * air, **f), CR=dict(x=-0.50 * air + 0.05 * hit, y=0.10 * hit - 0.30 * air, pitch=70 * air, **f))

    def spew(p, t):
        """Open from the first frame; the head goes from one side to the other, and all that was in it comes out."""
        s = t * 0.55
        out = ease(s, (0, 0.5), (0.04, 1, "out"), (0.22, 1), (0.55, 0))
        swing = ease(s, (0, -0.8), (0.02, -1), (0.17, 1), (0.55, 0))
        shake = math.sin(s * 90) * ease(s, (0.04, 0), (0.08, 1), (0.2, 1), (0.3, 0))
        body(p, x=0.16 * out, z=-0.11 * out, pitch=8 * out, neck=12 * out + 2 * shake, nyaw=32 * swing * out, yaw=6 * swing * out, k=ease(s, (0, 0.95), (0.04, 1.14, "out"), (0.24, 1.08), (0.44, 0.0, "in"), (0.55, 0.28)))
        p.size("gorge", 1 + 0.18 * out + 0.05 * shake)
        p.turn("tail", z=-20 * swing * out, y=-8 * out)
        p.turn("tail2", z=-24 * swing * out)
        stand(m, p, all=dict(y=0.07 * out))

    def swallow(p, t):
        """Falls on it with everything open, shuts, and throws the head up: a lump goes down through neck, body and tail."""
        s = t * 1.3
        out = ease(s, (0, 0.2), (0.10, -0.35, "out"), (0.24, 1, "in"), (0.44, 0.8), (0.62, 0))
        up = ease(s, (0.48, 0), (0.66, 1, "out"), (0.82, 1), (1.15, 0))
        gape = ease(s, (0, 0.8), (0.06, 1.14, "out"), (0.42, 1.06), (0.50, -0.08, "in"), (0.95, -0.02), (1.3, 0.28))
        jar = settle(s, 0.24, 0.6, 7, 9) + settle(s, 0.50, 1, 7, 8)
        body(p, x=0.34 * out - 0.12 * up, z=-0.17 * max(0, out) + 0.05 * up - 0.02 * jar, pitch=10 * out - 8 * up, neck=20 * out - 24 * up + 3 * jar, k=gape)
        lump = lambda at, w=0.09: math.exp(-((s - at) / w) ** 2)
        g = lump(0.56)
        p.size("gorge", 1 + 0.34 * g)
        p.size("neck", (1, 1 + 0.18 * lump(0.62), 1 + 0.18 * lump(0.62)))
        p.size("body", (1, 1 + 0.22 * lump(0.74), 1 + 0.18 * lump(0.74)))
        p.size("tail", (1, 1 + 0.36 * lump(0.86), 1 + 0.32 * lump(0.86)))
        p.size("tail2", (1, 1 + 0.5 * lump(0.97), 1 + 0.5 * lump(0.97)))
        p.turn("tail", y=-10 * out + 14 * lump(0.97, 0.14))
        stand(m, p, AL=dict(x=0.14 * out, y=0.08 * out), AR=dict(x=0.14 * out, y=0.08 * out))

    def grow(p, t):
        """It has grown: throws the head up, the crown spreads and all its horns go round."""
        s = t * 0.9
        up = ease(s, (0, 0), (0.16, 1, "out"), (0.45, 1), (0.9, 0))
        burst = settle(s, 0.10, 1, 3.2, 5)
        body(p, z=0.07 * up, pitch=-7 * up, neck=-16 * up, k=ease(s, (0, 0.28), (0.18, 1.1, "out"), (0.5, 1.0), (0.78, 0.05, "in"), (0.9, 0.28)))
        for c in ("crown", "crownB", "crownC"):
            p.size(c, 1 + 0.30 * up + 0.16 * burst)
        stand(m, p)

    def famine(p, t):
        """Stands braced and wide open; what it draws in runs round the horns and down the throat, without an end."""
        run = lambda i, k: math.sin(2 * math.pi * (t * k - i / n))
        b = wave(t, 2)
        body(p, x=-0.10, z=-0.16 + 0.015 * b, pitch=-5 + 0.8 * b, neck=-3 + 1.5 * wave(t, 4), nyaw=3 * wave(t, 1), k=1.08, flick=lambda i: -0.16 * max(0, run(i, 2)))
        p.size("gorge", 1.14 + 0.08 * wave(t, 4))
        p.size("lip", 1.10 + 0.02 * wave(t, 4))
        p.turn("tail", y=-8 + 3 * b, z=5 * wave(t, 1))
        stand(m, p, all=dict(y=0.16), AL=dict(x=0.16), AR=dict(x=0.16), CL=dict(x=-0.10), CR=dict(x=-0.10))

    def stagger(p, t):
        """Struck: it gives way in the knees, and the horns fly open."""
        s = t * 0.6
        hit = ease(s, (0, 0), (0.06, 1, "out"), (0.20, 0.7), (0.6, 0))
        j = settle(s, 0.05, 1, 7, 8)
        body(p, x=-0.20 * hit, z=-0.14 * hit, pitch=-9 * hit + 3 * j, roll=6 * hit + 4 * j, neck=-12 * hit, nyaw=-14 * hit, k=0.10 + 0.55 * hit)
        stand(m, p)

    def digs(p, t):
        """On its way home: low, and the forelegs throw the ground out behind it."""
        off = {}
        for key, at in (("AL", 0.0), ("AR", 0.5)):
            u = (t + at) % 1
            lift = math.sin(math.pi * min(1, u / 0.45)) if u < 0.45 else 0
            x = ease(u, (0, -0.55), (0.45, 0.35), (1, -0.55))
            off[key] = dict(x=x, y=-0.25, z=0.34 * lift - 0.10 * (1 - (lift > 0)), pitch=-20 if u < 0.45 else 30)
        body(p, x=0.05 * wave(t, 2), z=-0.34 + 0.03 * wave(t, 2), pitch=15 + 2 * wave(t, 2), neck=8, nyaw=9 * wave(t, 1), k=0.02)
        p.turn("tail", z=12 * wave(t, 1), y=14)
        stand(m, p, **off)

    def born(p, t):
        """Two claws over the edge, two more, then the rest of it; and the first thing it does is open."""
        s = t * 2.4
        up = ease(s, (0.15, 0), (0.75, 0.42), (0.95, 0.38), (1.35, 1.04, "out"), (1.6, 1))
        gape = ease(s, (1.25, 0), (1.55, 1.1, "out"), (1.95, 1.05), (2.25, 0.02, "in"), (2.4, 0.12))
        z = -2.0 * (1 - up)
        shake = math.sin(s * 60) * ease(s, (1.5, 0), (1.6, 1), (1.9, 1), (2.0, 0))
        body(p, z=z - 0.03, pitch=-26 * (1 - up) - 8 * max(0, gape), neck=-10 * max(0, gape) + shake, roll=5 * math.sin(s * 5) * (1 - up), k=gape)
        off = {}
        for key, at in (("AL", 0.10), ("AR", 0.38), ("BL", 0.72), ("BR", 0.88), ("CL", 1.05), ("CR", 1.18)):
            k = ease(s, (at, 0), (at + 0.22, 1, "out"))
            over = math.sin(math.pi * min(1, max(0, (s - at) / 0.26)))
            off[key] = dict(z=-2.0 * (1 - k) + 0.35 * over, y=-0.45 * (1 - k), pitch=-30 * over)
        stand(m, p, **off)

    def death(p, t):
        """It opens once more, as wide as it can, and nothing goes in. Then the legs give way, pair after pair, and the ember goes out."""
        s = t * 3.0
        rear = ease(s, (0, 0), (0.35, 1, "out"), (0.75, 1), (1.05, 0, "in"))
        fall = ease(s, (0.72, 0), (1.08, 1, "in"), (3, 1))
        jar = settle(s, 1.08, 1, 5, 6)
        slack = ease(s, (0, 0.1), (0.30, 1.15, "out"), (1.0, 1.1), (1.25, 0.72), (2.2, 0.46))
        body(p, x=-0.15 * rear, z=0.10 * rear - 0.50 * fall + 0.05 * abs(jar), pitch=-16 * rear + 5 * fall + 2 * jar, roll=9 * fall + 3 * jar, neck=-18 * rear + 20 * fall, nyaw=-16 * ease(s, (1.0, 0), (1.9, 1)), k=slack, flick=lambda i: 0.10 * fall * math.sin(i * 2.3))
        p.turn("tail", y=-20 * fall + 14 * rear, z=14 * fall)
        p.turn("tail2", y=8 * fall, z=18 * fall)
        give = lambda at: ease(s, (at, 0), (at + 0.35, 1, "in"))
        off = {}
        for key, at, x in (("CL", 0.55, -0.2), ("CR", 0.62, -0.25), ("BL", 0.68, 0.05), ("BR", 0.72, -0.1), ("AL", 0.74, 0.25), ("AR", 0.70, 0.32)):
            g = give(at)
            off[key] = dict(x=x * g, y=0.34 * g, pitch=24 * g)
        stand(m, p, **off)

    def death2(p, t):
        """It folds its horns over nothing, and eats itself: smaller and smaller round the mouth."""
        s = t * 2.6
        curl = ease(s, (0, 0), (0.7, 1), (3, 1))
        shake = math.sin(s * 55) * ease(s, (0.5, 0), (1.0, 1), (1.5, 1), (1.65, 0))
        fall = ease(s, (1.35, 0), (1.62, 1, "in"))
        jar = settle(s, 1.62, 1, 5, 6)
        body(p, x=-0.1 * curl, z=-0.10 * curl - 0.42 * fall + 0.04 * abs(jar), pitch=12 * curl + 2 * jar, roll=0.8 * shake - 22 * fall, neck=26 * curl, k=ease(s, (0, 0.1), (0.3, 0.9), (0.9, -0.12), (1.6, -0.12), (2.3, 0.30)))
        p.size("gorge", 1 - 0.35 * curl)
        p.turn("tail", y=34 * curl - 30 * fall, z=20 * fall)
        p.turn("tail2", y=40 * curl - 30 * fall)
        k = 0.30 * curl
        stand(m, p, AL=dict(x=-0.4 * curl, y=-k, pitch=30 * fall), AR=dict(x=-0.4 * curl, y=-k, pitch=30 * fall), BL=dict(y=-k), BR=dict(y=-k), CL=dict(x=0.35 * curl, y=-k), CR=dict(x=0.35 * curl, y=-k))

    m.clip("idle", 6.0, idle, True)
    m.clip("walk", 0.95, walk, True)
    m.clip("run", 0.66, run, True, stride=RUN)
    m.clip("attack", 0.80, attack, hit=0.32, upper="neck")
    m.clip("leap", 1.25, leap, hit=FLIGHT)
    m.clip("spew", 0.55, spew, hit=0.04)
    m.clip("swallow", 1.3, swallow, hit=0.24)
    m.clip("grow", 0.9, grow)
    m.clip("famine", 1.2, famine, True)
    m.clip("stagger", 0.6, stagger)
    m.clip("digs", 0.7, digs, True)
    m.clip("born", 2.4, born)
    m.clip("death", 3.0, death, fades=[1.2, 2.8])
    m.clip("death2", 2.6, death2, fades=[1.0, 2.4])
