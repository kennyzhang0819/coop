"""How the Swollen One moves: the belly goes first and arrives last. All he wants is the light before his mouth."""
from blight_bosses import put_out
from blight_moves import *
from blight_wrecks import toss

BURST = 1.6                                                                               # as in data/missions/bosses.json


def clips(m):
    import swollen_one as B
    put_out(m, "tchest", "guest0", "guest1", "guest2")
    rig = Rig(m)
    rest = rig.rest
    beam, up0, grip = Vector(B.BEAM), Vector((0, 0, 1)), Vector(B.GRIP)
    X0 = frame(beam, up0).transposed()
    stand = {"L": (0.04, 0.44, 0, 0, 16), "R": (-0.06, -0.44, 0, 0, -18)}

    def fork(p, at, d, up=(0, 0, 1), pole=(-0.6, -0.9, -0.2)):
        R = frame(Vector(d).normalized(), Vector(up)) @ X0
        rig.arm(p, "R", Vector(at) - R @ (grip - rest["hand.R"]), pole, R)

    def held(p, dx=0.0, dz=0.0):
        """The fork as he carries it."""
        return p.point("chest", grip + Vector((dx, 0, dz)))

    def left(p, at, pole=(-0.6, 0.9, -0.1)):
        rig.arm(p, "L", at, pole)

    def hangs(p, dx=0.0, dz=0.0):
        return p.point("chest", rest["hand.L"] + Vector((dx, 0, dz)))

    def belly(p, x=1.0, y=1.0, z=1.0, go=(0, 0, 0), roll=0.0, nod=0.0):
        p.size("belly", (x, y, z))
        p.move("belly", *go)
        p.turn("belly", x=roll, y=nod)

    def ride(p, head=True, collar=True, vest=True, buttons=(0, 1, 2), tool=True):
        """What outlasts him goes along with him till then. The head has been posed in the chest's own turn: nod, tilt and look are kept in `p.look`."""
        C = p.world("chest")[0]
        if head:
            x, y, z, go = getattr(p, "look", (0, 0, 0, 0.0))
            p.put("head", p.point("chest", rest["head"] + Vector((go, 0, 0))), C @ turn(x=x, y=y, z=z))
        if collar:
            p.put("collar", p.point("chest", rest["collar"]), C)
        R = p.world("belly")[0]
        s = Vector(p.s["belly"])
        if vest:
            p.put("vest", p.world("belly")[1], R)
            p.size("vest", tuple(s))
        for i in buttons:
            at = rest[f"button{i}"] - rest["belly"]
            p.put(f"button{i}", p.world("belly")[1] + R @ Vector((at.x * s.x, at.y * s.y, at.z * s.z)), R)
        if tool:
            p.put("fork", p.point("hand.R", rest["fork"]), p.world("hand.R")[0])

    def after(loop, wind=(0, 0, 0), lamp=True):
        def do(poses, seconds):
            if lamp:
                hang(poses, seconds, [("thread", Vector(B.LAMP))], loop, stiff=14, damp=2.0, weight=13, wind=wind, limit=70)
            hang(poses, seconds, [("bib", rest["bib"] + Vector((0.2, 0, -0.35)))], loop, stiff=60, damp=6, weight=5, wind=wind, limit=25)
        return do

    def idle(p, t):
        """It grumbles in there, and he strokes it. Then he cannot help it and snaps at the light; the stalk takes it away, as always."""
        b, s = wave(t, 3), wave(t, 1, 0.1)
        grum = ease(t, (0.18, 0), (0.24, 1), (0.36, 1), (0.42, 0))
        pat = ease(t, (0.14, 0), (0.25, 1), (0.42, 1), (0.52, 0))
        quake = math.sin(t * 7.0 * 30) * grum
        aim = ease(t, (0.56, 0), (0.66, 1), (0.685, 1), (0.71, 0))
        snap = ease(t, (0.685, 0), (0.71, 1, "in"), (0.75, 0.8), (0.86, 0))
        sad = ease(t, (0.76, 0), (0.84, 1), (0.92, 1), (1, 0))
        p.move("hips", 0.02 * s + 0.05 * snap, -0.02 * s, -0.035 - 0.008 * b)
        p.turn("hips", x=1.5 * s, y=-2)
        p.turn("chest", x=-2 * s, y=-2 - 1.5 * b + 5 * snap - 2 * aim, z=3 * s)
        belly(p, 1 + 0.012 * b + 0.02 * grum + 0.012 * quake, 1 + 0.016 * b + 0.02 * grum - 0.010 * quake, 1 + 0.008 * b, (0, 0.008 * quake, 0.01 * b - 0.02 * snap))
        p.look = (4 * s + 6 * sad, 4 + 2 * b + 20 * pat * (1 - aim) - 12 * aim + 8 * snap + 14 * sad, 10 * wave(t, 1, 0.55) * (1 - aim - snap) + 10 * pat, 0.16 * snap - 0.05 * aim)
        p.turn("jaw", y=3 + 2 * b + 30 * aim + 5 * grum)
        rig.feet(p, stand)
        fork(p, held(p, 0, 0.01 * b), B.BEAM)
        rub = Vector((0.60, 0.36 + 0.07 * math.cos(t * 2 * math.pi * 12), 1.34 + 0.07 * math.sin(t * 2 * math.pi * 12)))
        left(p, hangs(p, 0, 0.01 * b).lerp(p.point("belly", rub), pat), (-0.5, 1, 0.2))
        p.turn("fingers.L", y=20 * pat)
        p.turn("stalk1", y=-16 * snap - 4 * aim + 3 * wave(t, 2, 0.2), x=4 * wave(t, 1, 0.3))
        p.turn("stalk2", y=-22 * snap + 3 * wave(t, 3, 0.1))
        ride(p)

    stride, ground = 0.95, 0.60

    def walk(p, t):
        """A waddle: the weight is thrown from one foot over the other, and the belly follows half a step behind."""
        c = lambda a, n=1: math.cos(2 * math.pi * n * (t - a))
        p.move("hips", 0.01 * c(0.1, 2), 0.10 * c(0.28), -0.05 - 0.035 * c(0.10, 2))
        p.turn("hips", x=-7 * c(0.28), y=1, z=-9 * c(0.0))
        p.turn("chest", x=5 * c(0.36), y=-4 + 2 * c(0.2, 2), z=10 * c(0.05))
        late = c(0.24, 2)
        belly(p, 1 - 0.015 * late, 1 - 0.015 * late, 1 + 0.035 * late, (0, 0.035 * c(0.42), 0.035 * late), -4 * c(0.44))
        p.look = (-5 * c(0.40), 2 - 3 * c(0.27, 2), -6 * c(0.07), 0.03)
        p.turn("jaw", y=9 + 6 * c(0.25, 2))
        for s, off in (("L", 0.0), ("R", 0.5)):
            q = 1 if s == "L" else -1
            x, z, a = stride_foot(t + off, stride, ground, 0.27, 0.13, -12, 24)
            rig.feet(p, {s: (x, q * 0.43, z, a, q * 16)}, (1, 0.5, 0.1))
        fork(p, held(p, 0.05 * c(0.5), 0.03 * late), Vector(B.BEAM) + Vector((0.10 * c(0.5), 0.10 * c(0.3), 0)))
        left(p, hangs(p, 0.16 * c(0.5), 0.04 * late))
        p.turn("fingers.L", y=8 * c(0.55))
        p.turn("stalk1", y=5 * c(0.34, 2), x=5 * c(0.45))
        p.turn("stalk2", y=6 * c(0.42, 2), x=5 * c(0.52))
        ride(p)

    def attack(p, t):
        """He spears what is before him, and has the fork in his mouth before he looks what is on it."""
        s = t * 2.0
        H = 0.60
        cock = ease(s, (0, 0), (0.36, 1, "out"), (0.46, 1.05), (H, 0, "in"))
        stab = ease(s, (0.46, 0), (H, 1, "in"), (0.74, 1), (1.04, 0))
        eat = ease(s, (0.80, 0), (1.12, 1), (1.36, 1), (1.62, 0))
        bite = ease(s, (1.12, 0), (1.20, 1, "in"), (1.62, 0))
        jar = settle(s, H, 1, 4, 7)
        p.move("hips", -0.10 * cock + 0.20 * stab, 0, -0.05 - 0.05 * cock - 0.10 * stab)
        p.turn("hips", y=-2 - 4 * cock + 7 * stab, z=-14 * cock + 12 * stab)
        p.turn("chest", x=3 * cock, y=-2 - 8 * cock + 16 * stab - 5 * eat, z=-20 * cock + 20 * stab)
        belly(p, 1 + 0.05 * jar, 1 - 0.03 * jar, 1 - 0.03 * jar, (0.05 * jar - 0.05 * cock, 0, 0))
        p.look = (4 * jar, 4 - 10 * stab - 16 * eat + 10 * bite, 24 * cock - 14 * stab - 8 * eat, 0.08 * bite)
        p.turn("jaw", y=4 + 12 * stab + 32 * eat * (1 - bite) + 9 * max(0, math.sin(s * 22)) * ease(s, (1.3, 0), (1.4, 1), (1.8, 0)))
        fore = ease(s, (0.34, 0), (0.56, 1), (1.3, 1), (1.7, 0))
        hop = 0.07 * max(0, math.sin(math.pi * min(max((s - 0.34) / 0.22, 0), 1))) + 0.07 * max(0, math.sin(math.pi * min(max((s - 1.34) / 0.32, 0), 1)))
        rig.feet(p, {"L": (0.04 + 0.26 * fore, 0.44, hop, 0, 14), "R": (-0.08, -0.44, 0, 14 * stab, -24)}, (1, 0.4, 0.1))
        sh = p.world("arm.R")[1]
        rest_ = (held(p), Vector(B.BEAM))
        back = (sh + Vector((-0.10, -0.52, -0.28)), Vector((0.97, 0.16, -0.10)))
        fwd = (sh + Vector((0.72, -0.10, -0.52)), Vector((0.93, 0.12, -0.34)))
        mouth = p.point("chest", rest["head"] + Vector((0.45, 0, 0.10)))
        d = Vector((-0.62, 0.66, 0.43)).normalized()
        food = (mouth - d * 1.20, d)
        keys = ((0.0, rest_), (0.36, back), (0.46, back), (H, fwd), (0.76, fwd), (1.14, food), (1.36, food), (1.95, rest_), (9, rest_))
        for (a, A), (b, C) in zip(keys, keys[1:]):
            if a <= s < b:
                k = ease(s, (a, 0), (b, 1, "in" if b == H else ""))
                at, way = A[0].lerp(C[0], k), A[1].lerp(C[1], k).normalized()
                if b in (1.14, 1.95):
                    at = at + Vector((0.10, -0.16, 0)) * math.sin(math.pi * k)
                break
        fork(p, at, way, pole=(-0.5, -1, -0.1))
        left(p, hangs(p, -0.15 * cock + 0.10 * stab, 0.16 * cock + 0.10 * stab))
        p.turn("fingers.L", y=18 * eat)
        p.turn("stalk1", y=-10 * cock + 12 * stab - 14 * eat)
        p.turn("stalk2", y=-8 * cock + 12 * stab - 16 * eat)
        ride(p)

    kept = {}

    def death(p, t):
        """He sits down. It goes on swelling, the buttons fly, he holds it with both hands, and it goes. What sits there then, in a waistcoat as wide as
        a tent, is somebody quite thin. He feels his ribs. The light still hangs before him: and this time he gets it."""
        s = t * 5.0
        hit = ease(s, (0, 0), (0.18, 1, "out"), (0.45, 0.3), (0.7, 0))
        sit = ease(s, (0.30, 0), (0.72, 1, "in"))
        j = settle(s, 0.72, 1, 4, 7)
        swell = ease(s, (0.55, 0), (0.95, 0.35), (1.25, 0.60), (BURST - 0.10, 0.92), (BURST, 1.15, "in"))
        quake = math.sin(s * 47) * swell
        p.move("hips", -0.12 * hit - 0.06 * sit, 0, -0.05 * hit - 0.34 * sit + 0.03 * j)
        p.turn("hips", x=5 * hit, y=-6 * hit - 6 * sit)
        p.turn("chest", x=-4 * hit, y=-8 * hit - 6 * sit - 6 * swell, z=3 * quake)
        big = 1 + 0.30 * swell + 0.03 * quake + 0.05 * math.sin(s * 13) * swell
        belly(p, big, big, 1 + 0.22 * swell - 0.06 * j, (0.06 * swell, 0, 0.16 * swell))
        p.look = (7 * hit + 4 * quake, 4 - 14 * hit + 24 * sit * (1 - swell) - 16 * swell, 5 * quake, -0.03 * swell)
        p.turn("jaw", y=4 + 22 * hit + 30 * swell)
        for q, sd in ((1, "L"), (-1, "R")):
            k = sit
            x0 = 0.04 if sd == "L" else -0.06
            rig.feet(p, {sd: (x0 + (0.52 - x0) * k, q * (0.44 + 0.20 * k), 0.03 * k + 0.05 * abs(quake) * k, -52 * k, q * (16 + 12 * k))}, (0.5, 0.9 * q * q, 0.9))
        hold = ease(s, (0.50, 0), (0.95, 1))
        sides = lambda q: p.point("chest", Vector((0.50 + 0.18 * swell, q * (0.66 + 0.10 * swell), 1.30)))
        left(p, hangs(p, 0.10 * hit, 0.30 * hit).lerp(sides(1), hold), (-0.5, 1, 0.2))
        if s < 0.42:
            fork(p, held(p, 0, 0.1 * hit), B.BEAM)
            kept["hand"] = p.world("hand.R")[1].copy()
        else:
            rig.arm(p, "R", kept["hand"].lerp(sides(-1), ease(s, (0.42, 0), (0.95, 1))), (-0.5, -1, 0.2))
        pops = {1: 1.00, 0: 1.22, 2: 1.42}
        ride(p, buttons=[i for i in pops if s < pops[i]], tool=s < 0.42)
        if s < 0.42:
            kept["fork"] = (p.world("fork")[1].copy(), p.world("fork")[0].copy())
        toss(p, "fork", s, 0.42, kept["fork"][0], (0.35, -0.85, 1.0), (0, 0, 0), 0.07, kept["fork"][1], frame(Vector((0.90, -0.43, 0)), up0) @ X0)
        for i, v in ((1, (3.4, 0.5, 2.4)), (0, (2.6, -1.3, 3.0)), (2, (2.9, 1.5, 1.6))):
            if s < pops[i]:
                kept[i] = (p.world(f"button{i}")[1].copy(), p.world(f"button{i}")[0].copy())
            toss(p, f"button{i}", s, pops[i], kept[i][0], v, (0, 420, 0), 0.04, kept[i][1], turn(y=-90))
        p.turn("stalk1", y=-10 * hit + 5 * quake)
        p.turn("stalk2", y=-8 * hit + 6 * quake)
        if s < BURST:
            kept["head"] = p.world("head")[1].copy()
            kept["vest"] = p.world("vest")[1].copy()
            return
        g = s - BURST
        p.size("hips", 0.001)
        # the waistcoat is blown wide and settles round him
        wide = ease(g, (0, 1.30), (0.10, 1.75, "out"), (0.50, 1.45), (0.8, 1.45))
        p.size("vest", (wide, wide, ease(g, (0, 1.25), (0.12, 1.0), (0.52, 0.10, "in"), (0.62, 0.16), (0.75, 0.10))))
        p.put("vest", kept["vest"].lerp(Vector((-0.05, 0, 0.085)), ease(g, (0.06, 0), (0.52, 1, "in"))), turn(z=8))
        for i, (v, spin, end) in enumerate((((1.6, 1.5, 2.6), (0, 230, 60), turn(z=40, x=12)), ((1.5, -1.7, 2.9), (210, 0, 0), turn(z=-70, x=-24)), ((-1.9, 0.4, 2.7), (0, -240, 0), turn(z=150, y=14)))):
            p.size(f"guest{i}", 1)
            toss(p, f"guest{i}", s + 0.02, BURST, Vector(B.GUESTS[i]), v, spin, 0.105, turn(), end)
        # who is left
        p.size("tchest", 1)
        drop = ease(g, (0, 0.50), (0.26, 0, "in"))
        j2 = settle(g, 0.26, 1, 5, 6) if g > 0.26 else 0
        daze = math.sin(g * 9) * ease(g, (0.2, 0), (0.3, 1), (1.0, 0))
        down = ease(g, (0.55, 0), (0.75, 1), (1.30, 1), (1.50, 0))
        feel = ease(g, (0.50, 0), (0.75, 1), (1.30, 1), (1.55, 0))
        see = ease(g, (1.35, 0), (1.55, 1), (1.82, 1), (1.92, 0))
        bite = ease(g, (1.82, 0), (1.92, 1, "in"))
        chew = max(0, math.sin((g - 1.95) * 15)) * ease(g, (1.95, 0), (2.02, 1), (2.50, 1), (2.60, 0))
        end_ = ease(g, (2.66, 0), (3.05, 1, "in"))
        j3 = settle(g, 3.05, 1, 4, 5) if g > 3.05 else 0
        p.put("tchest", Vector((-0.10, 0, 0.20 + drop)), turn(y=-8 + 5 * j2 + 6 * down - 6 * see + 16 * bite * (1 - end_) + 30 * end_ + 2 * j3, x=3 * daze + 8 * end_))
        for q, sd in ((1, "L"), (-1, "R")):
            p.turn(f"tarm.{sd}", y=-12 * (sd == "L") * feel - 30 * see * (sd == "R") + 8 * end_, x=q * (4 - 10 * feel))
            p.turn(f"tfore.{sd}", y=(-44 + 12 * math.sin(g * 26)) * feel, z=-q * 62 * feel)
        neck = p.point("tchest", Vector((-0.02, 0, 0.86)))
        T = p.world("tchest")[0]
        R = T @ turn(x=8 * daze + 10 * end_, y=4 + 34 * down - 14 * see - 2 * bite + 30 * end_ + 5 * j3, z=10 * daze)
        off = Vector((0.02 + 0.10 * bite * (1 - end_), 0, 0.17)) - (Vector(B.O) - rest["head"])
        k = ease(g, (0, 0), (0.16, 1))
        p.put("head", kept["head"].lerp(neck + R @ off, k), R)
        p.turn("jaw", y=-p_jaw(s) + 6 + 26 * down * 0.3 + 34 * see * (1 - bite) + 14 * chew + 10 * end_)
        p.put("collar", neck + T @ Vector((0.02, 0, 0.0)), T)
        p.size("collar", 0.62)
        # and the light
        p.turn("stalk1", y=10 * j2 - 12 * see * (1 - bite) + 16 * bite)
        p.turn("stalk2", y=14 * j2 + 30 * bite, x=10 * daze)
        mouth = p.point("head", Vector(B.O) + Vector((0.13, 0, -0.16)))
        if bite > 0:
            p.put("bud", p.world("bud")[1].lerp(mouth, bite))
            p.size("thread", 1)
        p.size("bud", max(0.001, ease(g, (0, 1), (1.82, 1.15), (1.92, 0.62), (2.0, 0.50), (2.55, 0.36), (2.72, 0.001))))

    def p_jaw(s):
        """What the first half has already turned the jaw by."""
        sw = ease(s, (0.55, 0), (0.95, 0.35), (1.25, 0.60), (BURST - 0.10, 0.92), (BURST, 1.15, "in"))
        return 4 + 22 * ease(s, (0, 0), (0.18, 1, "out"), (0.45, 0.3), (0.7, 0)) + 30 * sw

    m.info["stride"] = stride
    m.info["look"] = {"head": 0.5}
    m.clip("idle", 7.0, idle, True, after(True, (-0.3, 0.3, 0)))
    m.clip("walk", 1.5, walk, True, after(True, (-1.2, 0, 0)))
    m.clip("attack", 2.0, attack, False, after(False), hit=0.60)
    m.clip("death", 5.0, death, False, after(False, lamp=False), bursts=BURST, fades=[4.2, 4.9])
