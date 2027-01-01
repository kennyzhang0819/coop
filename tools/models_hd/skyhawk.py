"""The Skyhawk: a fighter with two rocket pods. To land it swings its legs out from under the belly, noses up, and the pods
become arms with guns."""
from men import V, bands, turn
from model import *
from paint import *
from shapes import *

Z = 0.44                                       # the axis of the body in flight
HIP, KNEE, HEEL = V(-0.02, 0.235, Z - 0.07), V(-0.55, 0.26, Z - 0.115), V(0.02, 0.26, Z - 0.235)
POD = V(0.0, 0.76, Z - 0.09)
FIRE = ("#fff6c8", "#ff7418")


def painted(col, team=None, lines=(), gold_at=(), dark=None, wear=0.6, line=None):
    """Steel with cuts across at some x, gold at others, the owner's colour and a dark tone where they are asked for."""
    def more(c, d):
        if dark is not None:
            k = dark(c).astype(np.float32)
            d["col"] = mix(d["col"], np.tile(rgb(STEEL_DARK), (c.n, 1)), k)
            d["team"] *= 1 - k
        for a, b in gold_at:
            d = lay(d, gold()(c), ((c.q[:, 0] > a) & (c.q[:, 0] < b)).astype(np.float32))
        return line(c, d) if line else d
    return steel(col, team=0.0 if team is None else (lambda c: team(c).astype(np.float32)), grooves=(lambda q: np.min([np.abs(q[:, 0] - x) for x in lines], 0)) if lines else None, more=more, wear=wear)


def body():
    out = []
    y2 = lambda *p: [(a, b, Z + c) for a, b, c in p]
    # the hull in the owner's colour, dark below
    hull = block(y2((0.44, 0.15, -0.13), (0.44, 0.175, 0.05), (0.40, 0.10, 0.17), (-0.05, 0.225, -0.15), (-0.05, 0.255, 0.05), (-0.10, 0.14, 0.225), (-0.40, 0.23, -0.13), (-0.42, 0.25, 0.06), (-0.44, 0.13, 0.22), (-0.72, 0.15, -0.09), (-0.72, 0.165, 0.09), (-0.72, 0.09, 0.17)), 0.028,
                 painted(STEEL_PALE, team=lambda c: c.P[:, 2] > Z - 0.045, lines=(0.18, -0.12, -0.48), dark=lambda c: c.P[:, 2] < Z - 0.06), both=True)
    out.append(hull.set(name="hull", dens=1.1))
    # a pale stripe along each flank, with an intake at its head
    side = plate([(-0.42, 0.045), (0.16, 0.06), (0.26, 0.0), (0.16, -0.06), (-0.42, -0.045)], 0.03, rx=2.2, corner=0.014, lo=0.12, hi=0.013, bulge=0.006, skin=steel(STEEL_PALE, trim=0.013, bolts=0.09))
    out += both(side.scale(-1, 1, 1).face((0.04, 1, 0.1), (0, 0, 1), (-0.10, 0.268, Z - 0.03)).set(name="flank"))
    scoop = block(y2((0.30, 0.16, -0.10), (0.30, 0.25, -0.10), (0.30, 0.16, 0.02), (0.30, 0.255, 0.01), (0.02, 0.2, -0.13), (0.02, 0.27, -0.12), (0.02, 0.2, 0.03), (0.02, 0.275, 0.02)), 0.012, steel(STEEL_DARK, more=lambda c, d: lay(lay(d, gold()(c), (c.q[:, 0] > 0.275).astype(np.float32)), ink()(c), (c.N[:, 0] > 0.8).astype(np.float32))))
    out += both(scoop.set(name="intake"))
    nose = block(y2((0.42, 0.155, -0.135), (0.42, 0.18, 0.045), (0.40, 0.10, 0.175), (0.74, 0.115, -0.13), (0.74, 0.115, 0.03), (0.70, 0.06, 0.095), (1.03, 0.032, -0.085), (1.03, 0.032, -0.025)), 0.018, painted(STEEL_PALE, lines=(0.56, 0.84), gold_at=((0.40, 0.445),), dark=lambda c: c.P[:, 2] < Z - 0.095), both=True)
    out.append(nose.set(name="nose", dens=1.1))
    out.append(lathe([(0, 0.036), (0.06, 0.026), (0.075, 0.012), (0.20, 0.007), (0.205, 0.0)], 7, 32, gold(), 0.003).move(1.02, 0, Z - 0.055).set(name="probe"))
    out += both(block(y2((0.70, 0.112, -0.03), (0.56, 0.155, -0.02), (0.56, 0.165, -0.055), (0.72, 0.12, -0.06), (0.62, 0.15, -0.075)), 0.004, light("#ffffff", "#ffb24a", by=lambda c: np.full(c.n, 0.5)), cut=0).set(name="lamp"))
    glass = block(y2((0.63, 0.0, 0.115), (0.55, 0.07, 0.125), (0.38, 0.105, 0.18), (0.32, 0.07, 0.29), (0.08, 0.095, 0.225), (0.02, 0.0, 0.285), (0.40, 0.045, 0.275), (0.30, 0.0, 0.32)), 0.0,
                  lambda c: lay(plain(c, "#0d3550", 0.12, 0.0, edgy=0.2, dirt=0.1), light("#c8f6ff", "#2fb0e0", 0.55)(c), step(0.35, 0.95, c.N[:, 2] * 0.8 + 0.5 * c.N[:, 0] + 0.35 * (c.noise(0.2, 2, 5) - 0.5))), both=True, cut=0)
    out.append(glass.set(name="canopy", dens=1.3))
    for x, a, b, r in ((0.30, 0.088, 0.305, 0.0), (0.05, 0.10, 0.262, 0.0)):       # its frame
        P = [(x + 0.03, -a - 0.012, Z + 0.17), (x, -a * 0.72, Z + b * 0.93), (x, 0, Z + b + 0.018), (x, a * 0.72, Z + b * 0.93), (x + 0.03, a + 0.012, Z + 0.17)]
        O = [(0, -1, 0.2), (0, -0.6, 0.8), (0, 0, 1), (0, 0.6, 0.8), (0, 1, 0.2)]
        out.append(strap(P, O, 0.03, 0.012, gold(), lo=6, hi=60).set(name="canopy frame"))
    spine = block(y2((0.02, 0.085, 0.21), (0.0, 0.06, 0.30), (-0.62, 0.065, 0.17), (-0.58, 0.04, 0.265), (-0.2, 0.05, 0.30)), 0.014, steel(STEEL_PALE, grooves=lambda q: np.where((q[:, 0] < -0.26) & (np.abs(q[:, 1]) < 0.034), np.abs((q[:, 0] / 0.04) % 1 - 0.5) * 0.04, 9)), both=True)
    out.append(spine.set(name="spine"))
    fin = slab([(-0.34, 0.0), (-0.66, 0.0), (-0.90, 0.40), (-0.78, 0.45), (-0.60, 0.37)], 0.05, 0.014, painted(STEEL_PALE, lines=(-0.62,), team=lambda c: (c.q[:, 2] > 0.17) & (c.q[:, 2] < 0.29), line=lambda c, d: lay(d, gold()(c), (c.q[:, 2] > 0.345).astype(np.float32))))
    out += both(fin.rot("x", -26).move(0, 0.125, Z + 0.14).set(name="fin"))
    nozzle = lathe([(0.10, 0.0), (0.10, 0.15), (0.0, 0.195), (-0.08, 0.195), (-0.17, 0.155), (-0.17, 0.13), (-0.05, 0.15), (0.03, 0.10), (0.04, 0.0)], 14, 96,
                   lambda c: lay(raw("#4d515c", 0.4, 0.6, wear=0.8)(c), lay(gold()(c), light(*FIRE, by=lambda c: smooth(1.3 - c.q[:, 2] / 0.10))(c), (c.q[:, 2] < 0.125).astype(np.float32)), (((c.q[:, 0] > -0.03) & (c.q[:, 0] < 0.02) & (c.q[:, 2] > 0.18)) | (c.q[:, 2] < 0.125)).astype(np.float32)), 0.006,
                   flute=lambda a, al, r: np.where((al < -0.03) & (r > 0.13), r - 0.008 * (np.abs(np.sin(a * 6)) < 0.18), r)).move(-0.74, 0, Z + 0.035)
    out.append(nozzle.set(name="nozzle", ghost=True))
    out += both(block(y2((-0.02, 0.0, -0.15), (-0.02, 0.06, -0.15), (-0.5, 0.0, -0.14), (-0.5, 0.06, -0.14), (-0.05, 0.0, -0.19), (-0.05, 0.04, -0.19), (-0.45, 0.0, -0.18), (-0.45, 0.04, -0.18)), 0.01, steel(STEEL_DARK)).set(name="keel", dens=0.5))
    return [p.on("body") for p in out]


def flame(at, r, long, bone):
    f = lathe([(0.0, r * 0.75), (-0.10 * long, r), (-0.45 * long, r * 0.62), (-long, 0.0)], 9, 32, light("#fff2c0", "#ff6a14", 1.0, by=lambda c: smooth(1.05 + c.q[:, 0] / long * 1.3)), 0.0, cut=0)
    return f.move(*at).on(bone).set(name="flame", dens=0.5, alone=True, ghost=True)


def wings():
    y2 = lambda *p: [(a, b, Z + c) for a, b, c in p]
    inner = block(y2((0.20, 0.20, 0.02), (0.20, 0.20, 0.09), (-0.38, 0.20, 0.02), (-0.38, 0.20, 0.10), (0.11, 0.49, 0.12), (0.11, 0.49, 0.185), (-0.42, 0.49, 0.13), (-0.42, 0.49, 0.19)), 0.014, painted(STEEL_PALE, lines=(-0.24,), dark=lambda c: c.N[:, 2] < -0.3))
    outer = block(y2((0.13, 0.47, 0.115), (0.13, 0.47, 0.205), (-0.43, 0.47, 0.125), (-0.43, 0.47, 0.205), (0.15, 0.76, 0.0), (0.15, 0.76, 0.075), (-0.41, 0.76, 0.0), (-0.41, 0.76, 0.075)), 0.016,
                  painted(STEEL, team=lambda c: (c.q[:, 0] > -0.17) & (c.q[:, 0] < 0.05) & (c.N[:, 2] > 0.2), lines=(-0.18, 0.06), dark=lambda c: c.N[:, 2] < -0.3))
    band = block(y2((0.12, 0.46, 0.11), (0.12, 0.46, 0.215), (-0.42, 0.46, 0.12), (-0.42, 0.46, 0.215), (0.12, 0.50, 0.105), (0.12, 0.50, 0.205), (-0.42, 0.50, 0.115), (-0.42, 0.50, 0.205)), 0.008, gold())
    out = [inner.on("wing.L").set(name="wing"), outer.on("wing.L").set(name="outer wing"), band.on("wing.L").set(name="wing band")]
    ram = limb([(0.02, 0.24, Z - 0.02), (0.02, 0.40, Z + 0.05), (0.02, 0.56, Z + 0.07)], [0.026, 0.022, 0.016], (6, 3), (32, 24), raw("#aab0ba", 0.22, 0.9), up=(1, 0, 0))
    return out + [ram.on("wing.L").set(name="wing ram", dens=0.5)]


def pods():
    out = []
    drum = lathe([(-0.46, 0.0), (-0.46, 0.10), (-0.40, 0.155), (-0.36, 0.17), (0.24, 0.17), (0.30, 0.155), (0.32, 0.14), (0.32, 0.12), (0.18, 0.115), (0.18, 0.0)], 14, 96,
                 lambda c: lay(painted(STEEL, team=lambda c: (np.abs(c.q[:, 0] - 0.02) < 0.075) & (c.q[:, 2] > 0.15), lines=(-0.30, 0.115), gold_at=((-0.085, -0.055), (0.095, 0.125)))(c), ink("#101116")(c), ((c.q[:, 0] > 0.12) & (c.q[:, 2] < 0.125)).astype(np.float32)), 0.008).move(*POD)
    out.append(drum.on("pod.L").set(name="pod", dens=1.1))
    shoulder = plate([(-0.24, 0.07), (0.17, 0.07), (0.23, 0.0), (0.17, -0.07), (-0.24, -0.07)], 0.028, ry=0.17, corner=0.014, lo=0.09, hi=0.012, bulge=0.004, skin=steel(STEEL_PALE, trim=0.014, rivets=[(-0.19, 0.0), (0.16, 0.0)]))
    out.append(shoulder.face((0, 0.8, 0.6), (0, -0.6, 0.8), POD + (-0.03, 0.142, 0.106)).on("pod.L").set(name="pod plate"))
    jet = lathe([(0.04, 0.0), (0.04, 0.10), (-0.06, 0.115), (-0.09, 0.10), (-0.09, 0.08), (-0.02, 0.0)], 10, 48, lambda c: lay(raw("#4d515c", 0.4, 0.6)(c), light(*FIRE)(c), (c.q[:, 2] < 0.075).astype(np.float32)), 0.005).move(*(POD - (0.48, 0, 0)))
    out.append(jet.on("pod.L").set(name="pod jet"))
    first = None
    for i in range(3):
        a = math.radians(90 + 120 * i)
        r = lathe([(0.0, 0.0), (0.0, 0.05), (0.30, 0.05), (0.31, 0.056), (0.33, 0.056), (0.345, 0.05), (0.40, 0.032), (0.44, 0.0)], 8, 48,
                  lambda c: lay(plain(c, "#cdbf9c", 0.5, 0.0, 0.5, edgy=0.6), lay(plain(c, "#c8481c", 0.4, 0.1, 0.3, edgy=0.6), gold()(c), (np.abs(c.q[:, 0] - 0.32) < 0.013).astype(np.float32)), (c.q[:, 0] > 0.3).astype(np.float32)), 0.004)
        if first is None:
            first, plain_ = r, r.copy()
        else:
            r = plain_.copy().set(twin=first)
        out.append(r.move(*(POD + (0.10, 0.068 * math.cos(a), 0.068 * math.sin(a)))).on("shot.L" if i == 0 else "rack.L").set(name="rocket", alone=True, ghost=True))
    gun = lathe([(-0.12, 0.0), (-0.12, 0.05), (0.26, 0.05), (0.27, 0.0)], 8, 40, raw("#3a3e48", 0.4, 0.7), 0.004)
    for i in range(3):
        a = TAU * i / 3
        gun.add(lathe([(0.1, 0.0), (0.1, 0.021), (0.40, 0.021), (0.40, 0.013), (0.36, 0.0)], 6, 24, raw("#8d939e", 0.3, 0.8), 0.002).move(0, 0.032 * math.cos(a), 0.032 * math.sin(a)))
    gun.add(lathe([(0.29, 0.03), (0.29, 0.064), (0.32, 0.064), (0.32, 0.03)], 9, 40, gold(), 0.003))
    out.append(gun.move(*(POD + (-0.20, 0, 0))).on("gun.L").set(name="gun", alone=True, ghost=True))
    return out


def legs():
    out = []
    d, e = norm((KNEE - HIP)[None])[0], norm((HEEL - KNEE)[None])[0]
    L1, L2 = np.linalg.norm(KNEE - HIP), np.linalg.norm(HEEL - KNEE)
    thigh = block([(-0.05, -0.055, -0.055), (-0.05, 0.055, -0.055), (-0.05, -0.05, 0.05), (-0.05, 0.05, 0.05), (0.18, -0.07, -0.06), (0.18, 0.07, -0.06), (0.18, -0.06, 0.055), (0.18, 0.06, 0.055), (L1, -0.045, -0.035), (L1, 0.045, -0.035), (L1, -0.04, 0.035), (L1, 0.04, 0.035)], 0.012,
                  steel(STEEL_PALE, team=lambda c: ((c.q[:, 0] > 0.05) & (c.q[:, 0] < 0.25)).astype(np.float32), grooves=lambda q: np.minimum(np.abs(q[:, 0] - 0.05), np.abs(q[:, 0] - 0.25))))
    out.append(thigh.scale(1, 1.35, 1.3).aim(d, (0, 0, 1), HIP).on("leg.L").set(name="thigh"))
    out.append(lathe([(-0.085, 0.0), (-0.085, 0.05), (-0.07, 0.075), (0.07, 0.075), (0.085, 0.05), (0.085, 0.0)], 12, 56, gold(), 0.006, "y").move(*KNEE).on("shin.L").set(name="knee"))
    out.append(lathe([(-0.075, 0.0), (-0.075, 0.075), (0.075, 0.075), (0.075, 0.0)], 12, 56, raw("#7b818c"), 0.008, "y").move(*HIP).on("leg.L").set(name="hip joint", dens=0.7))
    shin = block([(0.0, -0.045, -0.04), (0.0, 0.045, -0.04), (0.0, -0.045, 0.04), (0.0, 0.045, 0.04), (0.2, -0.055, -0.06), (0.2, 0.055, -0.06), (0.2, -0.05, 0.04), (0.2, 0.05, 0.04), (L2, -0.035, -0.03), (L2, 0.035, -0.03), (L2, -0.035, 0.03), (L2, 0.035, 0.03)], 0.01, steel(STEEL))
    out.append(shin.scale(1, 1.4, 1.4).aim(e, (0, 0, 1), KNEE).on("shin.L").set(name="shin"))
    guard = plate([(-0.075, 0.2), (0.075, 0.2), (0.092, 0.04), (0.0, -0.24), (-0.092, 0.04)], 0.02, rx=0.10, keel=0.15, corner=0.012, lo=0.09, hi=0.01, skin=steel(STEEL_PALE, trim=0.013))
    out.append(guard.face(np.cross(e, V(0, 1, 0)) * 1.0, -e, KNEE + e * 0.21 - np.cross(V(0, 1, 0), e) * 0.08).scale(1.0).on("shin.L").set(name="shin guard"))
    ram = lathe([(0, 0.0), (0, 0.022), (0.17, 0.022), (0.17, 0.012), (0.3, 0.012), (0.3, 0.0)], 6, 24, raw("#b9bfc7", 0.2, 0.9), 0.002, cut=0)
    out.append(ram.aim(e, (0, 0, 1), KNEE + V(0.03, 0, -0.065)).on("shin.L").set(name="ram", dens=0.6))
    foot = block([(-0.07, -0.05, -0.05), (-0.07, 0.05, -0.05), (-0.05, -0.045, 0.03), (-0.05, 0.045, 0.03), (0.07, -0.06, -0.05), (0.07, 0.06, -0.05), (0.05, -0.045, 0.035), (0.05, 0.045, 0.035)], 0.012, steel(STEEL_DARK))
    for a, long in ((26, 0.17), (-26, 0.17), (180, 0.11)):
        toe = block([(0.03, -0.035, -0.055), (0.03, 0.035, -0.055), (0.03, -0.03, 0.01), (0.03, 0.03, 0.01), (0.03 + long * 0.6, -0.032, -0.055), (0.03 + long * 0.6, 0.032, -0.055), (0.03 + long * 0.55, -0.02, 0.0), (0.03 + long * 0.55, 0.02, 0.0), (0.05 + long, 0, -0.055)], 0.007, steel(STEEL_PALE if a != 180 else STEEL, more=lambda c, d: lay(d, gold()(c), ((c.q[:, 0] > 0.075) & (c.q[:, 0] < 0.095)).astype(np.float32))))
        foot.add(toe.rot("z", a))
    out.append(foot.scale(1.3, 1.3, 1.0).move(*HEEL).on("foot.L").set(name="foot"))
    for p in out:
        p.ghost = True
    return out


def skyhawk(textures=True):
    m = Model("skyhawk", "humans", ground=False)
    m.bone("body", (0, 0, Z))
    m.bone("wing.L", (-0.1, 0.23, Z + 0.05), "body")
    m.bone("pod.L", POD, "wing.L")
    m.bone("rack.L", POD, "pod.L")
    m.bone("shot.L", POD + (0.1, 0, 0.068), "rack.L")
    m.bone("gun.L", POD - (0.2, 0, 0), "pod.L")
    m.bone("jet.L", POD - (0.55, 0, 0), "pod.L")
    m.bone("flame", (-0.88, 0, Z + 0.035), "body")
    m.bone("leg.L", HIP, "body")
    m.bone("shin.L", KNEE, "leg.L")
    m.bone("foot.L", HEEL, "shin.L")
    m.bones["tip"], m.bones["tip2"] = (tuple(POD + (0.55, 0, 0.068)), "pod.L"), (tuple((POD + (0.55, 0, 0.068)) * (1, -1, 1)), "pod.R")
    m.add(body(), both(*wings()), both(*pods()), both(*legs()))
    m.add(flame((-0.88, 0, Z + 0.035), 0.125, 0.55, "flame"), both(flame(POD - (0.56, 0, 0), 0.07, 0.3, "jet.L")))
    clips(m)
    m.info["air"] = True
    m.info["down"] = 0.85  # seconds until it meets the ground in `death`
    m.build(textures)
    return m


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    TIP_GUN = rest["gun.L"] + Vector((0.42, 0, 0))

    def burn(p, much=1.0, flick=0.0):
        for b in ("flame", "jet.L", "jet.R"):
            k = max(0.01, much * (1 + flick))
            p.size(b, (k, max(0.01, min(1, much) * (1 - 0.3 * flick)), max(0.01, min(1, much) * (1 - 0.3 * flick))))

    def stowed(p):
        p.size("gun.L", 0.9).size("gun.R", 0.9)

    def flight(p, t, speed):
        p.move("body", 0, 0.012 * wave(t, 1, 0.2), (0.03 if speed < 0.5 else 0.018) * wave(t))
        p.turn("body", x=(2.5 if speed < 0.5 else 4.5) * wave(t, 1, 0.25), y=6 * speed + 1.2 * wave(t, 1, 0.4), z=1.5 * wave(t, 1, 0.1))
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"wing.{s}", x=q * (1.8 * wave(t, 1, -0.1) + 2 * speed))
            p.turn(f"pod.{s}", y=1.5 * wave(t, 1, -0.2) - 2 * speed)
            p.turn(f"leg.{s}", y=1.5 * wave(t, 2, 0.1))
        burn(p, 0.55 + 0.85 * speed, 0.10 * wave(t, 9) + 0.06 * wave(t, 23))
        stowed(p)

    def feet(p, spots):
        for s, (x, y, z, pitch) in spots.items():
            p.reach(f"leg.{s}", f"shin.{s}", f"foot.{s}", (x, y, 0.056 + z), (-1, 0.1 if s == "L" else -0.1, -0.15))
            p.to(f"foot.{s}", turn(y=pitch, z=8 if s == "L" else -8))
    STAND = {"L": (0.03, 0.30, 0, 0), "R": (0.03, -0.30, 0, 0)}
    UP = 0.56                                        # how much higher the body stands than it flies

    def armed(p, k=1.0):
        """Pods swung forward and in, rockets back, guns out."""
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"wing.{s}", x=-q * 26 * k)
            p.move(f"pod.{s}", 0.24 * k, -q * 0.10 * k, 0.02 * k)
            p.turn(f"pod.{s}", x=q * 28 * k)
            p.move(f"rack.{s}", -0.32 * k)
            p.size(f"rack.{s}", max(0.02, 1 - k * 0.98))
            p.move(f"gun.{s}", 0.42 * k)
        for a, s, q in (("tip", "L", 1), ("tip2", "R", -1)):
            r = Vector((TIP_GUN.x + 0.42, TIP_GUN.y * q, TIP_GUN.z))
            p.move(a, *((r - rest[a]) * k))

    def land(p, s):
        """1.6 s: throttles up, swings its legs out, noses up, touches down and sinks into them, then takes up its guns."""
        out = ease(s, (0.05, 0), (0.62, 1))
        up = ease(s, (0.12, 0), (0.80, 1))
        sink = ease(s, (0.80, 0), (0.92, 1, "out"), (1.18, 0.1), (1.35, 0))
        p.move("body", 0, 0, UP * up - 0.10 * sink)
        p.turn("body", y=-32 * up + 6 * sink + 2 * settle(s, 1.4, 1, 5, 8))
        flat = p.point("leg.L", rest["leg.L"])
        for side, q in (("L", 1), ("R", -1)):
            home = p.point("body", rest[f"foot.{side}"])
            wide = Vector((0.10, 0.36 * q, max(0.056, flat.z - 0.85)))
            to = Vector((0.03, 0.30 * q, 0.056))
            at = home.lerp(wide, out).lerp(to, ease(s, (0.5, 0), (0.80, 1)))
            pole = (rest[f"shin.{side}"] - rest[f"leg.{side}"]).normalized().lerp(Vector((-1, 0.1 * q, -0.15)), out)
            if out > 0:
                p.reach(f"leg.{side}", f"shin.{side}", f"foot.{side}", at, pole)
                p.to(f"foot.{side}", turn(y=-14 * out * (1 - ease(s, (0.6, 0), (0.80, 1))), z=8 * q * out))
        armed(p, ease(s, (0.86, 0), (1.42, 1)) + 0.03 * settle(s, 1.42, 1, 6, 9))
        burn(p, ease(s, (0, 0.55), (0.15, 1.1), (0.7, 0.8), (0.92, 0.01)), 0.1 * wave(s, 9))

    def missiles(p, t):
        s = t * 1.4
        flight(p, t, 0.0)
        for side, q, at in (("L", 1, 0.0), ("R", -1, 0.2)):
            kick = ease(s, (at, 0), (at + 0.04, 1, "out"), (at + 0.38, 0))
            p.move(f"pod.{side}", -0.10 * kick).turn(f"pod.{side}", y=-7 * kick)
            p.turn("body", x=-q * 4 * kick, z=q * 3.5 * kick, y=-2.5 * kick)
            p.move("body", -0.03 * kick)
            back = ease(s, (at + 0.02, 0), (at + 0.03, 1), (at + 0.75, 1), (at + 1.1, 0))
            p.move(f"shot.{side}", -0.34 * back)
            p.size(f"shot.{side}", 0.02 if s >= at + 0.01 and back > 0.97 else 1.0)

    def tumble(p, t):
        """Hit in one engine: rolls over it and goes in nose first."""
        s = t * 1.3
        a = ease(s, (0, 0), (0.12, 1, "out"))
        roll = ease(s, (0, 0), (1.1, 1, "in"))
        p.move("body", 0.15 * roll, 0, 0.06 * a * (1 - roll) - 0.12 * roll)
        p.turn("body", x=30 * a + 300 * roll, y=-10 * a * (1 - roll) + 42 * roll, z=20 * a + 40 * roll)
        p.turn("wing.L", x=25 * a - 40 * roll)
        p.move("pod.L", 0, 0.5 * roll, 0.25 * roll).turn("pod.L", y=200 * roll, z=60 * roll)
        for s2 in "LR":
            p.turn(f"leg.{s2}", y=35 * roll).turn(f"shin.{s2}", y=-40 * roll)
        burn(p, 1.3 - 1.25 * ease(s, (0, 0), (0.5, 1)), 0.3 * wave(t, 17))
        stowed(p)

    def spiral(p, t):
        """The tail gives out: flat spin, both pods torn off."""
        s = t * 1.4
        a, b = ease(s, (0, 0), (0.2, 1, "out")), ease(s, (0.05, 0), (1.15, 1, "in"))
        p.move("body", 0, 0, 0.08 * a * (1 - b) - 0.16 * b)
        p.turn("body", x=14 * a + 10 * b, y=-16 * a + 12 * b, z=-420 * ease(s, (0, 0), (1.15, 1, "line")))
        for side, q in (("L", 1), ("R", -1)):
            c = ease(s, (0.25 + 0.15 * (q < 0), 0), (1.1, 1))
            p.turn(f"wing.{side}", x=q * 22 * a)
            p.move(f"pod.{side}", -0.2 * c, q * 0.55 * c, -0.1 * c).turn(f"pod.{side}", x=q * 90 * c, y=130 * c)
        burn(p, max(0.01, 0.9 * (1 - 1.4 * a)) if s < 0.3 else 0.25 * max(0, wave(t, 11)), 0)
        stowed(p)

    def s_idle(p, t):
        b = wave(t, 2)
        look = ease(t, (0, 0), (0.15, 0), (0.28, 13), (0.45, 13), (0.6, -11), (0.8, -11), (0.95, 0))
        p.move("body", 0, 0.01 * wave(t), UP - 0.012 + 0.008 * b)
        p.turn("body", y=-32 + 1.2 * b, z=look)
        feet(p, STAND)
        armed(p)
        for side, q in (("L", 1), ("R", -1)):
            p.turn(f"pod.{side}", y=1.5 * wave(t, 2, 0.15 * q) + 32)
        burn(p, 0.01)

    stride = 1.4

    def s_walk(p, t):
        c = lambda ph: math.cos(TAU * (t - ph))
        p.move("body", 0.015 * math.cos(2 * TAU * (t - 0.1)), 0.05 * math.sin(TAU * (t + 0.06)), UP - 0.045 - 0.035 * math.cos(2 * TAU * (t - 0.22)))
        p.turn("body", x=-5 * math.sin(TAU * (t + 0.06)), y=-25 + 3 * math.cos(2 * TAU * (t - 0.30)), z=-6 * c(0.0))
        spots = {}
        for s, ph, q in (("L", 0, 1), ("R", 0.5, -1)):
            x, z, pitch = stride_foot(t + ph, stride, 0.45, 0.26, 0.55, (-14, 40), 24)
            spots[s] = (x - 0.05, q * 0.24, z, pitch)
        feet(p, spots)
        armed(p)
        for side, q in (("L", 1), ("R", -1)):
            p.turn(f"pod.{side}", y=25 + 4 * math.cos(2 * TAU * (t - 0.38)))
            p.move(f"pod.{side}", 0, 0, 0.012 * math.cos(2 * TAU * (t - 0.36)))
        burn(p, 0.01)

    def s_attack(p, t):
        s = t * 0.7
        p.move("body", 0, 0, UP - 0.03)
        shake = sum(ease(s, (a, 0), (a + 0.02, 1, "out"), (a + 0.09, 0)) for a in (0.0, 0.09, 0.18))
        push = ease(s, (0, 0), (0.12, 1), (0.24, 0.9), (0.55, 0))
        p.move("body", -0.05 * push, 0, -0.02 * push)
        p.turn("body", y=-28 - 4 * push)
        feet(p, {"L": (0.12, 0.31, 0, 0), "R": (-0.09, -0.31, 0, 0)})
        armed(p)
        for i, (side, q) in enumerate((("L", 1), ("R", -1))):
            k = sum(ease(s, (a + 0.045 * i, 0), (a + 0.045 * i + 0.02, 1, "out"), (a + 0.045 * i + 0.08, 0)) for a in (0.0, 0.09, 0.18))
            p.turn(f"pod.{side}", y=28 + 4 * push - 4 * k)
            p.move(f"gun.{side}", -0.07 * k)
            p.turn(f"gun.{side}", x=ease(s, (0, 0), (0.28, 300, "line"), (0.6, 360, "out")))
        burn(p, 0.01)

    def s_death(p, t):
        """Its knees give, it sits down on its engine and rolls onto a side."""
        s = t * 1.4
        a, b = ease(s, (0, 0), (0.45, 1, "in")), ease(s, (0.55, 0), (0.98, 1, "in"))
        j = settle(s, 0.45, 1, 4, 8) + 0.6 * settle(s, 0.98, 1, 5, 9)
        p.move("body", -0.10 * a, 0.10 * b, UP - 0.60 * a - 0.10 * b + 0.03 * max(j, 0))
        p.turn("body", x=-46 * b + 3 * j, y=-32 - 4 * a + 32 * b + 4 * j, z=10 * b)
        feet(p, {"L": (0.24 * a + 0.03, 0.34, 0, 0), "R": (0.10 * a + 0.03, -0.38 - 0.05 * b, 0, 0)})
        armed(p)
        p.turn("pod.L", y=32 + 24 * a, x=-30 * b).turn("pod.R", y=32 - 20 * a, x=20 * b)
        p.turn("wing.L", x=-18 * a + 24 * b)
        burn(p, 0.01)
    m.info["s_stride"] = stride
    m.clip("idle", 2.4, lambda p, t: flight(p, t, 0.0), True)
    m.clip("walk", 1.2, lambda p, t: flight(p, t, 1.0), True)
    m.clip("attack", 1.4, missiles, False, hit=0.0, hit2=0.2)
    m.clip("death", 1.3, tumble, False)
    m.clip("death2", 1.4, spiral, False)
    m.clip("set", 1.6, lambda p, t: land(p, t * 1.6), False)
    m.clip("s_idle", 4.0, s_idle, True)
    m.clip("s_walk", 0.5, s_walk, True)
    m.clip("s_attack", 0.7, s_attack, False, hit=0.0)
    m.clip("s_death", 1.4, s_death, False)
