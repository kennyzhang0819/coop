"""The Howitzer: a tracked gun with a helm for a turret. Four legs lie folded on its fenders and stand it up for a siege."""
import math

from model import *
from paint import *
from shapes import *

V = lambda *a: np.array(a, float)

# Light is only on the turret, the glacis and the muzzle: from above, everything else has to stay quiet.
CALM, BRONZE = "#545d6b", "#8f6c2f"

PITCH, WHEEL, HALF, TRACK_Y, WIDE = 0.157, 0.2, 0.628, 0.6, 0.31
HUB = 0.25                                         # how high the track's end wheels stand
HINGE, KNEE, FOOT = V(0.72, 0.52, 0.665), V(0.27, 0.58, 0.71), V(0.66, 0.70, 0.675)
GUN_Z = 1.02
AXLES = (-0.5, -0.25, 0.0, 0.25, 0.5)


def tone(c, d, k, col, team=None):
    """Paints a part of a skin over."""
    d["col"] = mix(d["col"], np.tile(rgb(col), (c.n, 1)) * (0.85 + 0.3 * c.noise(0.12, 3, 61))[:, None], k)
    if team is not None:
        d["team"] = np.maximum(d["team"], team * k)
    return d


def tracks():
    out = []
    # one link: a shoe with two bars, pins at its ends and a horn inside
    shoe = box(PITCH * 0.88, WIDE, 0.042, 0.008, raw("#4b4e58", 0.5, 0.5, wear=0.8), top=(1, 1), cut=0)
    for y in (-0.075, 0.075):
        shoe.add(box(0.05, 0.125, 0.03, 0.007, raw("#5d616c", 0.42, 0.6, wear=1.0), top=(0.6, 0.94), cut=0).rot("x", 180).move(0.0, y, -0.032))
    for x in (-0.066, 0.066):
        shoe.add(lathe([(-WIDE / 2 - 0.006, 0.013), (WIDE / 2 + 0.006, 0.013)], 6, 20, raw("#6d717b", 0.35, 0.7), 0.003, "y").move(x, 0, 0.004), lo=False)
    shoe.set(name="link", dens=0.9)
    first = None
    spots = [((i - 3.5) * PITCH, HUB - WHEEL - 0.005, 0, "tread_low.L") for i in range(8)] + [((i - 3.5) * PITCH, HUB + WHEEL + 0.005, 180, "tread_high.L") for i in range(8)]
    for i in range(4):
        a = -67.5 + 45 * i
        r = math.radians(a)
        spots.append((HALF + 0.205 * math.cos(r), HUB + 0.205 * math.sin(r), -90 - a, "tread_nose.L"))
        spots.append((-HALF - 0.205 * math.cos(r), HUB + 0.205 * math.sin(r), 90 + a, "tread_tail.L"))
    plain_shoe = shoe.copy()
    for x, z, a, bone in spots:
        s = shoe if first is None else plain_shoe.copy().set(twin=first)
        first = first or shoe
        out.append(s.rot("y", a).move(x, TRACK_Y, z).on(bone))
    # road wheels, each on its arm; the toothed wheel in front, a plain one behind
    wheel = lathe([(-0.05, 0.0), (-0.05, 0.12), (0.045, 0.128), (0.05, 0.112), (0.028, 0.1), (0.022, 0.06), (0.052, 0.05), (0.06, 0.03), (0.06, 0.0)], 14, 80,
                  steel(STEEL, more=lambda c, d: _wheel(c, d), wear=0.7), 0.006, "y")
    for k in range(5):
        a = TAU * k / 5
        wheel.add(rivet((0.08 * math.cos(a), 0.024, 0.08 * math.sin(a)), (0, 1, 0), 0.012, 0.012, raw("#9aa0aa")), lo=False)
    wheel.set(name="road wheel")
    keep = wheel.copy()
    for i, x in enumerate(AXLES):
        w = wheel if i == 0 else keep.copy().set(twin=wheel)
        out.append(w.move(x, TRACK_Y + 0.1, HUB - 0.052).on(f"tread_wheel{i}.L"))
    teeth = lambda a, al, r: r + 0.02 * smooth((np.cos(a * 8 + math.pi / 8 * 8) - 0.1) * 3) * (r > 0.14)
    drive = lathe([(-0.06, 0.0), (-0.06, 0.155), (0.03, 0.155), (0.04, 0.13), (0.03, 0.09), (0.07, 0.075), (0.08, 0.045), (0.08, 0.0)], 16, 96, steel(STEEL_DARK, more=lambda c, d: _wheel(c, d, 0.118), wear=0.8), 0.006, "y", flute=teeth)
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        drive.add(rivet((0.107 * math.cos(a), 0.034, 0.107 * math.sin(a)), (0, 1, 0), 0.01, 0.01, raw("#9aa0aa")), lo=False)
    drive.set(name="drive wheel")
    d2 = drive.copy().set(twin=drive)
    out.append(drive.move(HALF, TRACK_Y + 0.085, HUB).on("tread_nose.L"))
    out.append(d2.move(-HALF, TRACK_Y + 0.085, HUB).on("tread_tail.L"))
    core = limb([(-HALF - 0.12, TRACK_Y, HUB), (-HALF, TRACK_Y, HUB), (HALF, TRACK_Y, HUB), (HALF + 0.12, TRACK_Y, HUB)], [(0.07, 0.06), (0.07, 0.17), (0.07, 0.17), (0.07, 0.06)], (8, 4), (32, 24), ink("#0e0f14"), power=6)
    out.append(core.move(0, -0.02, 0).on("root").set(name="inside", dens=0.25))
    return both(*out)


def _wheel(c, d, r=0.108):
    k = step(0, 0.004, c.q[:, 2] - r) * (np.abs(c.N[:, 1]) < 0.8)
    return tone(c, d, k, "#24252b")


def fender():
    out = []
    side = V(0, 1, 0)
    out.append(block([(-0.92, 0.40, 0.50), (0.74, 0.40, 0.50), (-0.88, 0.79, 0.49), (0.76, 0.79, 0.49), (-0.80, 0.41, 0.63), (0.56, 0.41, 0.63), (-0.77, 0.75, 0.605), (0.52, 0.75, 0.605),
                      (0.93, 0.44, 0.36), (0.92, 0.75, 0.36), (-1.0, 0.42, 0.36), (-0.99, 0.76, 0.36)], 0.02, steel(CALM, grooves=lambda q: np.minimum(np.abs(q[:, 0] - 0.18), np.abs(q[:, 0] + 0.36)), more=lambda c, d: tone(c, d, step(0.70, 0.71, np.abs(c.q[:, 0] + 0.03) - 0.05), STEEL_DARK))).on("hull").set(name="fender"))
    # the nose of the fender: a plate like a knee's
    out.append(plate([(-0.17, 0.13), (0, 0.19), (0.17, 0.13), (0.175, -0.1), (0.08, -0.155), (-0.08, -0.155), (-0.175, -0.1)], 0.03, ry=0.42, keel=0.12, corner=0.02, lo=0.12, hi=0.014, bulge=0.012,
                     skin=steel(STEEL_PALE, trim=0.02, line=0.032, team=lambda c: ((c.rim > 0.036) & (np.abs(c.q[:, 0]) < 0.075)).astype(np.float32), rivets=[(-0.135, 0.07), (0.135, 0.07), (-0.135, -0.07), (0.135, -0.07)]))
               .face((0.82, 0, 0.62), (0, 0, 1), (0.865, 0.595, 0.485)).on("hull").set(name="fender nose"))
    out.append(plate([(-0.16, 0.09), (0.16, 0.09), (0.17, -0.09), (-0.17, -0.09)], 0.026, ry=0.5, corner=0.02, lo=0.14, hi=0.014, bulge=0.008, skin=steel(CALM, trim=0.016, trim_col=BRONZE, rivets=[(-0.13, 0.055), (0.13, 0.055), (-0.13, -0.055), (0.13, -0.055)]))
               .face((-0.8, 0, 0.5), (0, 0, 1), (-0.955, 0.59, 0.47)).on("hull").set(name="mud flap"))
    # three skirts, each hanging over the next
    for i, (x, w) in enumerate(((-0.6, 0.235), (-0.1, 0.27), (0.42, 0.25))):
        low = 0.205 if i != 1 else 0.17
        o = [(-w, 0.075), (w, 0.075), (w + 0.01, -0.07), (w - 0.05, -low * 0.82), (0.05, -low), (-0.05, -low), (-w + 0.05, -low * 0.82), (-w - 0.01, -0.07)]
        team = (lambda c: ((c.rim > 0.034) & (np.abs(c.q[:, 1] + 0.045) < 0.055)).astype(np.float32)) if i == 1 else 0.0
        out.append(plate(o, 0.028, ry=0.7, corner=0.022, lo=0.15, hi=0.014, bulge=0.01, skin=steel(CALM, trim=0.016, trim_col=BRONZE, line=0.03, team=team, bolts=0.07, rivets=[(-w + 0.045, 0.036), (w - 0.045, 0.036), (0, 0.045)] if i != 1 else [(-w + 0.045, 0.036), (w - 0.045, 0.036)],
                                                                                  grooves=(lambda q: np.abs(np.abs(q[:, 0]) - 0.1) + 9 * (q[:, 1] > 0.0)) if i != 1 else None))
                   .face((0, 1, 0.1), (0, 0, 1), (x, 0.80 + (0.012 if i == 1 else 0), 0.43)).on("skirt.L").set(name=f"skirt {i}"))
    # a slip of parchment under a seal
    for i, x in enumerate((-0.35, 0.16)):
        slip = sheet(lambda u, v: np.stack([(u - 0.5) * 0.085 * (1 - 0.12 * v), 0.012 * np.sin(v * 5) + 0 * u, -0.2 * v - 0.01 * np.sin(u * 9) * v], -1), (2, 4), (20, 40), 0.006, _writ())
        slip.scale(-1, 1, 1)
        slip.add(lathe([(0, 0.034), (0.012, 0.03), (0.018, 0.016), (0.014, 0.0)], 9, 40, leather("#9c1f22", rough=0.3), 0.004, "y").move(0, 0.006, 0.004))
        out.append(slip.move(x, 0.848, 0.44 - 0.02 * i).on("slip.L").set(name="slip"))
    # stowage behind: a box, a roll, a can
    chest = box(0.2, 0.17, 0.1, 0.012, steel(STEEL_DARK, grooves=lambda q: np.abs(q[:, 2] - 0.018), rough=0.8))
    for x in (-0.055, 0.055):
        chest.add(box(0.026, 0.012, 0.045, 0.003, gold(), cut=0).move(x, 0.088, 0.018), lo=False)
    chest.scale(1.15, 1.05, 0.9).move(-0.03, 0.60, 0.672)
    out.append(chest.on("hull").set(name="tool chest"))
    roll = limb([(-0.2, 0.735, 0.655), (-0.1, 0.74, 0.66), (0.05, 0.737, 0.658), (0.16, 0.74, 0.655)], [0.036, 0.043, 0.041, 0.034], (8, 4), (48, 90), cloth("#6d5f49"), bump=lambda u, v: 0.004 * np.sin(v * 40 + 3 * np.sin(TAU * u)))
    for x in (-0.12, 0.08):
        n = 10
        a = TAU * np.arange(n) / n
        O = np.stack([0 * a, np.cos(a), np.sin(a)], 1)
        roll.add(strap(V(x, 0.74, 0.658) + O * 0.043, O, 0.018, 0.006, leather("#3a2418"), closed=True, lo=8), lo=False)
    out.append(roll.on("hull").set(name="roll"))
    return out


def _writ():
    def skin(c):
        d = plain(c, "#d9c39a", 0.9, 0.0, 0.0, dirt=1.5)
        d["col"] *= (0.75 + 0.45 * c.noise(0.05, 3, 71))[:, None]
        rows = (np.sin(c.q[:, 1] * TAU / 0.021) > 0.45) & (np.abs(c.q[:, 0]) < 0.03) & (c.q[:, 1] > 0.045) & (c.q[:, 1] < 0.18)
        ink_ = rows & (c.noise(0.012, 1, 72, (1, 1, 6)) > 0.42)
        d["col"] = mix(d["col"], np.tile(rgb("#4a2c22"), (c.n, 1)), ink_ * 0.75)
        return d
    return skin


def hull():
    out = []
    grille = lambda c, d: _slots(c, d)
    out.append(block([(-0.92, 0.40, 0.2), (-0.96, 0.40, 0.6), (-0.80, 0.42, 0.70), (0.34, 0.42, 0.72), (0.98, 0.34, 0.40), (0.90, 0.34, 0.17), (-0.8, 0.36, 0.13), (0.7, 0.34, 0.12)], 0.025, steel(STEEL_DARK), both=True).on("hull").set(name="hull", dens=0.7))
    # the glacis: a shield with the owner's chevron, and the driver's slit over it
    chev = lambda c: ((np.abs(c.q[:, 1] + 0.03 - 0.75 * np.abs(c.q[:, 0])) < 0.055) & (c.rim > 0.04)).astype(np.float32)

    def line(c, d):
        e = np.abs(np.abs(c.q[:, 1] + 0.03 - 0.75 * np.abs(c.q[:, 0])) - 0.06)
        return emblem(lay(d, gold()(c), ((e < 0.0055) & (c.rim > 0.038)).astype(np.float32)), c, (0, 0.17), 0.085)
    out.append(plate([(-0.33, 0.27), (-0.2, 0.31), (0.2, 0.31), (0.33, 0.27), (0.31, -0.18), (0.16, -0.3), (0, -0.34), (-0.16, -0.3), (-0.31, -0.18)], 0.035, rx=1.1, keel=0.1, corner=0.03, lo=0.16, hi=0.016, bulge=0.014,
                     skin=steel(STEEL_PALE, trim=0.022, line=0.036, team=chev, more=line, bolts=0.08, rivets=[(-0.28, 0.2), (0.28, 0.2), (-0.26, -0.13), (0.26, -0.13), (0, -0.275)])).face((0.47, 0, 0.88), (-1, 0, 0.5), (0.665, 0, 0.60)).on("hull").set(name="glacis", dens=1.1))
    prow = block([(0.93, 0.36, 0.40), (0.86, 0.36, 0.15), (1.01, 0.28, 0.36), (0.95, 0.27, 0.17), (0.99, 0.36, 0.33)], 0.016, steel(STEEL, grooves=lambda q: np.abs(np.abs(q[:, 1]) - 0.14)), both=True)
    for y in (-0.24, 0.24):
        prow.add(lathe([(0, 0.03), (0.018, 0.034), (0.02, 0.012), (0.03, 0.0)], 6, 24, raw("#8d939e"), 0.003).move(0.985, y, 0.265), lo=False)
    out.append(prow.on("hull").set(name="prow"))
    hook = box(0.05, 0.05, 0.06, 0.012, raw("#6a6f7a")).move(0.965, 0.12, 0.215)
    out += both(hook.on("hull").set(name="tow eye", dens=0.6))
    lamp = lathe([(-0.05, 0.02), (-0.03, 0.045), (0.02, 0.05), (0.028, 0.044), (0.016, 0.04), (0.01, 0.0)], 9, 48, steel(STEEL, more=lambda c, d: lay(d, light("#ffffff", "#35cdee", by=lambda c: smooth(1.15 - c.q[:, 2] / 0.04))(c), ((c.q[:, 0] > 0.0) & (c.q[:, 2] < 0.0405)).astype(np.float32))), 0.004)
    out += both(lamp.move(0.80, 0.375, 0.565).on("hull").set(name="lamp", dens=1.2))
    # engine deck: two lids of slats over the light, a reactor between ribs, pipes
    for s in (1,):
        lid = plate([(-0.15, 0.11), (0.15, 0.11), (0.15, -0.11), (-0.15, -0.11)], 0.024, corner=0.014, lo=0.3, hi=0.012, skin=steel(STEEL, trim=0.016, more=grille))
        out += both(lid.face((0, 0, 1), (0, 1, 0), (-0.60, 0.215, 0.742)).on("lid.L").set(name="lid"))
    glow = box(0.32, 0.42, 0.02, 0.0, light("#e8ffff", "#18b2e8", 1.0, by=lambda c: c.noise(0.07, 2, 80)), cut=0).move(-0.60, 0.0, 0.709)
    out.append(glow.on("hull").set(name="fire under the lids", dens=0.4))
    drum = lathe([(-0.24, 0.06), (-0.22, 0.105), (0.22, 0.105), (0.24, 0.06)], 12, 64, light("#e9ffff", "#12a8e2", 1.0, by=lambda c: smooth((np.sin(c.q[:, 1] * 40) * 0.5 + np.sin(c.q[:, 0] * 57) * 0.25 + c.noise(0.05, 2, 81)) * 0.75 + 0.1)), 0.0, "y").move(-0.93, 0, 0.68)
    out.append(drum.on("hull").set(name="reactor", dens=0.8))
    rib = lathe([(-0.03, 0.09), (-0.03, 0.128), (-0.018, 0.138), (0.018, 0.138), (0.03, 0.128), (0.03, 0.09)], 12, 64, steel(STEEL), 0.004, "y")
    rk = rib.copy()
    for i, y in enumerate((-0.23, -0.078, 0.078, 0.23)):
        r = rib if i == 0 else rk.copy().set(twin=rib)
        out.append(r.move(-0.93, y, 0.68).on("hull").set(name="reactor rib"))
    saddle = block([(-1.0, 0.27, 0.52), (-1.02, 0.27, 0.60), (-0.78, 0.27, 0.66), (-0.8, 0.27, 0.5)], 0.012, steel(STEEL_DARK), both=True)
    out.append(saddle.on("hull").set(name="saddle", dens=0.6))
    rear = plate([(-0.3, 0.12), (0.3, 0.12), (0.28, -0.13), (-0.28, -0.13)], 0.024, corner=0.02, lo=0.3, hi=0.016, skin=steel(STEEL, trim=0.016, more=grille)).face((-1, 0, -0.05), (0, 0, 1), (-0.955, 0, 0.38))
    out.append(rear.on("hull").set(name="rear grille", dens=0.8))
    pipe = lathe([(0.0, 0.04), (0.02, 0.05), (0.2, 0.05), (0.205, 0.062), (0.27, 0.062), (0.275, 0.05), (0.21, 0.042), (0.12, 0.0)], 10, 56, raw("#565a65", 0.45, 0.6, rings=0.03), 0.004, "z").rot("y", -16)
    pk = pipe.copy()
    pipes = [pipe.move(-0.84, 0.335, 0.66), pk.copy().set(twin=pipe).scale(0.86).move(-0.70, 0.355, 0.68)]
    out += both(*[p.on("hull").set(name="exhaust") for p in pipes])
    # a rolled tarp and a cable along the fender's inner edge
    return out


def _slots(c, d):
    """Slats: raised bars over dark gaps."""
    k = step(0.02, 0.026, c.rim)
    s = np.sin(c.q[:, 0] * TAU / 0.042)
    d["h"] += (0.007 * smooth(s * 1.6 + 0.5) - 0.007) * k
    d["col"] = mix(d["col"], d["col"] * 0.16, k * step(0.1, -0.35, s))
    return d


def legs():
    out = []
    grey = steel(STEEL_DARK, wear=0.8)
    for n, sx in (("F", 1), ("B", -1)):
        H, K, F = HINGE * (sx, 1, 1), KNEE * (sx, 1, 1), FOOT * (sx, 1, 1)
        turret_side = V(0, 0, 1)
        d = norm(K - H)
        up = block([(-0.05, -0.045, -0.04), (-0.05, 0.045, -0.04), (-0.05, -0.04, 0.045), (-0.05, 0.04, 0.045), (0.2, -0.055, -0.04), (0.2, 0.055, -0.04), (0.2, -0.045, 0.06), (0.2, 0.045, 0.06),
                    (0.4, -0.035, -0.035), (0.4, 0.035, -0.035), (0.4, -0.032, 0.04), (0.4, 0.032, 0.04)], 0.01, steel(CALM, grooves=lambda q: np.minimum(np.abs(q[:, 0] - 0.1), np.abs(q[:, 0] - 0.3))))
        for x in (0.0, 0.4):
            up.add(lathe([(-0.055, 0.04), (0.055, 0.04)], 10, 40, raw("#7b818c"), 0.006, "y").move(x, 0, 0.0))
        out.append(up.scale(1, 1.35, 1.2).aim(d, turret_side, H).on(f"leg{n}.L").set(name="leg"))
        ram = lathe([(0.0, 0.0), (0.0, 0.022), (0.16, 0.022), (0.16, 0.013), (0.29, 0.013), (0.29, 0.0)], 7, 32, raw("#8a909a", 0.3, 0.8), 0.002, cut=0)
        out.append(ram.aim(d, turret_side, H + V(0.03 * -sx, 0.0, 0.088)).on(f"leg{n}.L").set(name="ram", dens=0.7))
        e = norm(F - K)
        lo_ = block([(-0.02, -0.036, -0.03), (-0.02, 0.036, -0.03), (-0.02, -0.034, 0.035), (-0.02, 0.034, 0.035), (0.14, -0.05, -0.034), (0.14, 0.05, -0.034), (0.14, -0.04, 0.05), (0.14, 0.04, 0.05), (0.36, -0.03, -0.026), (0.36, 0.03, -0.026), (0.36, -0.026, 0.03), (0.36, 0.026, 0.03)],
                    0.01, steel(CALM, more=lambda c, d: lay(d, gold()(c), (np.abs(c.q[:, 0] - 0.245) < 0.014).astype(np.float32))))
        out.append(lo_.scale(1, 1.45, 1.35).aim(e, turret_side, K).on(f"shin{n}.L").set(name="shin"))
        shield = plate([(-0.068, 0.14), (0.068, 0.14), (0.08, 0.0), (0.0, -0.15), (-0.08, 0.0)], 0.022, rx=0.13, corner=0.012, lo=0.12, hi=0.01, skin=steel(STEEL, trim=0.012, trim_col=BRONZE)).face(turret_side, -e, K + e * 0.15 + V(0, 0, 0.082))
        out.append(shield.on(f"shin{n}.L").set(name="shin shield"))
        pad = lathe([(-0.05, 0.0), (-0.05, 0.115), (-0.03, 0.14), (0.005, 0.135), (0.03, 0.075), (0.04, 0.05), (0.065, 0.046), (0.07, 0.0)], 8, 48, steel(STEEL, wear=0.7, more=lambda c, d: lay(d, gold()(c), (c.q[:, 0] > 0.062).astype(np.float32))), 0.008, "z", turn=0.5)
        for k in range(4):
            a = TAU * (k + 0.5) / 4
            claw = block([(0.08, -0.024, -0.02), (0.08, 0.024, -0.02), (0.125, -0.024, -0.02), (0.125, 0.024, -0.02), (0.12, 0, -0.1), (0.09, 0, -0.08)], 0.004, raw("#8b919c", wear=0.9), cut=0)
            pad.add(claw.rot("z", math.degrees(a)))
        out.append(pad.move(*F).on(f"foot{n}.L").set(name="foot"))
    for p in out:
        p.ghost = True
    return both(*out)


def turret():
    out = []
    ring = lathe([(0.70, 0.36), (0.72, 0.44), (0.765, 0.445), (0.78, 0.40), (0.82, 0.38)], 20, 96, gold(), 0.006, "z").move(-0.1)
    for k in range(16):
        a = TAU * k / 16
        ring.add(rivet((-0.1 + 0.443 * math.cos(a), 0.443 * math.sin(a), 0.742), (math.cos(a), math.sin(a), 0), 0.014, 0.01, raw("#8b919c")), lo=False)
    out.append(ring.set(name="collar", dens=0.8))
    # the helm: a dark core, clad
    out.append(block([(-0.52, 0.24, 0.79), (-0.46, 0.35, 0.79), (0.10, 0.36, 0.79), (0.33, 0.21, 0.79), (-0.55, 0.22, 1.0), (-0.44, 0.33, 1.06), (0.08, 0.31, 1.10), (0.30, 0.19, 1.02), (-0.42, 0.17, 1.24), (-0.06, 0.18, 1.25), (0.16, 0.13, 1.17)],
                     0.03, steel(STEEL_PALE, wear=0.6, grooves=lambda q: np.minimum(np.abs(q[:, 0] + 0.44 - 0.12 * q[:, 2]), np.abs(np.abs(q[:, 1]) - 0.155) + 9 * (q[:, 2] < 1.1)),
                              more=lambda c, d: tone(c, d, step(0.875, 0.865, c.q[:, 2]), STEEL_DARK)), both=True).set(name="helm", dens=1.0))
    cheek = plate([(-0.23, 0.10), (-0.18, 0.145), (0.14, 0.155), (0.24, 0.09), (0.255, -0.06), (0.2, -0.115), (-0.2, -0.115), (-0.24, -0.05)], 0.04, rx=1.1, ry=1.2, corner=0.025, lo=0.14, hi=0.014, bulge=0.012,
                  skin=steel(STEEL_PALE, trim=0.018, line=0.03, wear=0.6, bolts=0.06, rivets=[(-0.19, 0.08), (-0.19, -0.075), (0.12, 0.115)], grooves=lambda q: np.abs(q[:, 0] + 0.09 + 0.3 * q[:, 1]) + 9 * (np.abs(q[:, 1]) > 0.085)))
    boss = lathe([(0, 0.05), (0.014, 0.05), (0.02, 0.04), (0.012, 0.034), (0.012, 0.022), (0.026, 0.0)], 8, 48, gold(), 0.003).rot("y", -90).move(-0.155, -0.01, 0.0)
    cheek.add(boss, lo=False)
    out += both(cheek.scale(-1, 1, 1).face((0.02, 0.96, 0.27), (0, 0, 1), (-0.155, 0.405, 0.945)).set(name="cheek", dens=1.1))
    slope = plate([(-0.215, 0.055), (0.16, 0.055), (0.235, -0.03), (0.2, -0.078), (-0.21, -0.078), (-0.235, -0.02)], 0.028, rx=1.0, ry=0.8, corner=0.018, lo=0.13, hi=0.012, bulge=0.008,
                  skin=steel(STEEL_PALE, trim=0.014, bolts=0.055, wear=0.7, grooves=lambda q: np.abs(q[:, 0] - 0.05 - 0.4 * q[:, 1])))
    out += both(slope.scale(-1, 1, 1).face((0.03, 0.70, 0.72), (0, -0.7, 0.7), (-0.19, 0.297, 1.194)).set(name="roof plate", dens=1.1))
    # a visor of light under a brow
    out += both(plate([(-0.12, 0.03), (0.11, 0.022), (0.12, -0.018), (-0.1, -0.03)], 0.012, corner=0.006, lo=0.2, hi=0.01, skin=light("#f2ffff", "#1fb8ec", by=lambda c: smooth(c.rim / 0.016)), back=False).face((0.80, 0.60, 0.05), (0, 0, 1), (0.265, 0.285, 0.945)).set(name="visor light", dens=1.1))
    brow = block([(0.06, 0.375, 0.99), (0.06, 0.33, 1.08), (0.36, 0.16, 0.975), (0.32, 0.12, 1.06), (0.08, 0.345, 0.975), (0.38, 0.19, 0.97), (0.09, 0.39, 1.0)], 0.01, steel(STEEL, more=lambda c, d: lay(d, gold()(c), (c.q[:, 2] < 0.984).astype(np.float32))))
    out += both(brow.move(-0.22, -0.27, -1.02).scale(0.9, 0.9, 0.8).move(0.222, 0.27, 1.018).set(name="brow"))
    # the owner's crest: a broad ridge from the brow over the roof to the back, edged with gold
    def edged(c, d):
        y = np.abs(c.q[:, 1])
        d = lay(d, gold()(c), ((y > 0.088) & (y < 0.098) & (c.N[:, 2] < 0.8)).astype(np.float32))
        d["h"] -= 0.006 * (1 - step(0.002, 0.007, np.abs(y - 0.05)))
        for x in (-0.36, -0.08):
            d["h"] -= 0.006 * (1 - step(0.002, 0.007, np.abs(c.q[:, 0] - x)))
        side = (y >= 0.098) & (c.N[:, 2] < 0.8)
        d = tone(c, d, side.astype(np.float32), STEEL_DARK)
        d["team"] *= ~side & ~((y > 0.088) & (c.N[:, 2] < 0.8))
        return d
    crest = block([(-0.60, 0.10, 1.03), (-0.62, 0.085, 1.08), (-0.47, 0.12, 1.21), (-0.47, 0.088, 1.325), (-0.40, 0.09, 1.345), (-0.08, 0.09, 1.335), (-0.06, 0.12, 1.22), (0.20, 0.075, 1.185), (0.21, 0.10, 1.12), (0.345, 0.055, 1.055), (0.345, 0.07, 1.0)], 0.014,
                  steel(STEEL_PALE, team=1.0, more=edged, wear=0.44), both=True)
    out.append(crest.set(name="crest", dens=1.3))
    # hatch and periscope to the left, launcher tubes to the right
    hatch = lathe([(0, 0.098), (0.024, 0.098), (0.034, 0.085), (0.034, 0.06), (0.042, 0.05), (0.042, 0.0)], 12, 64, steel(STEEL, more=lambda c, d: tone(c, d, ((c.q[:, 2] < 0.05)).astype(np.float32), "#8d98a6")), 0.005, "z")
    hatch.add(box(0.06, 0.02, 0.018, 0.005, gold(), cut=0).move(0, 0, 0.05), lo=False)
    hatch.add(box(0.045, 0.07, 0.03, 0.008, steel(STEEL_DARK), cut=0).move(-0.1, 0, 0.012))
    out.append(hatch.rot("x", -42).move(-0.30, 0.296, 1.208).set(name="hatch", ghost=True))
    scope = box(0.07, 0.055, 0.075, 0.008, steel(STEEL), top=(0.8, 0.9))
    scope.add(box(0.01, 0.036, 0.026, 0.0, light("#e6ffff", "#1fb8ec", by=lambda c: np.full(c.n, 0.5)), cut=0).move(0.034, 0, 0.012))
    out.append(scope.move(0.10, -0.2, 1.165).set(name="periscope", dens=1.1))
    # behind: the counterweight with its vents, and shells in a rack
    out.append(block([(-0.50, 0.23, 0.82), (-0.50, 0.21, 1.08), (-0.70, 0.18, 0.86), (-0.71, 0.16, 1.04), (-0.62, 0.2, 1.10)], 0.018, steel(STEEL, grooves=lambda q: np.where(np.abs(q[:, 1]) < 0.15, np.abs((q[:, 2] / 0.04) % 1 - 0.5) * 0.04, 9)), both=True).set(name="bustle", dens=0.8))
    tube = lathe([(0, 0.0), (0, 0.045), (0.05, 0.05), (0.2, 0.05), (0.21, 0.058), (0.25, 0.058), (0.25, 0.042), (0.13, 0.036), (0.12, 0.0)], 9, 48, steel(STEEL_DARK, more=lambda c, d: tone(c, d, ((c.q[:, 0] > 0.12) & (c.q[:, 2] < 0.04)).astype(np.float32), "#0a0a0d")), 0.004)
    tk = tube.copy()
    tubes = []
    for i in range(2):
        t = tube if i == 0 else tk.copy().set(twin=tube)
        tubes.append(t.rot("y", -42).rot("z", 28).move(-0.565 + 0.105 * i, 0.30 + 0.02 * i, 1.0).set(name="launcher", dens=0.8, ghost=True))
    out += both(*tubes)
    mast = limb([(-0.5, -0.2, 1.05), (-0.51, -0.2, 1.24), (-0.52, -0.2, 1.46)], [0.011, 0.006, 0.0035], (4, 3), (16, 24), raw("#3c4049"))
    out.append(mast.on("mast").set(name="mast", dens=0.4))
    for p in out:
        if p.bone == "root":
            p.bone = "turret"
    return out


def gun():
    out = []
    z = GUN_Z - 0.06
    mantle = block([(0.18, 0.2, z - 0.15), (0.18, 0.2, z + 0.13), (0.30, 0.215, z - 0.12), (0.30, 0.215, z + 0.1), (0.48, 0.15, z - 0.13), (0.50, 0.145, z + 0.12), (0.52, 0.17, z)], 0.018, steel(STEEL, wear=0.7), both=True)
    for y in (0.2, -0.2):
        mantle.add(lathe([(-0.02, 0.07), (0.02, 0.07)], 12, 48, gold(), 0.006, "y").move(0.28, y * 1.04, z), lo=False)
    out.append(mantle.on("gun").set(name="mantlet"))
    sleeve = lathe([(0.42, 0.0), (0.42, 0.15), (0.62, 0.15), (0.64, 0.135), (0.94, 0.125), (0.96, 0.14), (1.0, 0.14), (1.0, 0.10)], 16, 96, steel(STEEL_DARK, wear=0.8, more=lambda c, d: _bands(c, d)), 0.006).move(0, 0, z)
    out.append(sleeve.on("barrel").set(name="sleeve"))
    jacket = plate([(-0.10, 0.17), (0.10, 0.17), (0.115, 0.0), (0.08, -0.17), (-0.08, -0.17), (-0.115, 0.0)], 0.022, rx=0.15, corner=0.016, lo=0.12, hi=0.012, bulge=0.004, skin=steel(STEEL_PALE, trim=0.014, line=0.024, rivets=[(-0.07, 0.13), (0.07, 0.13), (-0.055, -0.13), (0.055, -0.13)]))
    out.append(jacket.face((0, 0, 1), (-1, 0, 0), (0.79, 0, z + 0.16)).on("barrel").set(name="jacket"))
    ram = lathe([(0.0, 0.0), (0.0, 0.034), (0.26, 0.034), (0.27, 0.02), (0.5, 0.02), (0.5, 0.0)], 8, 40, raw("#aab0ba", 0.22, 0.9), 0.003)
    out += both(ram.move(0.42, 0.15, z - 0.055).on("barrel").set(name="recoil ram", dens=0.8))
    inner = lathe([(0.5, 0.0), (0.5, 0.102), (1.06, 0.098), (1.06, 0.0)], 12, 64, raw("#8d939e", 0.24, 0.85, rings=0.07), 0.0).move(0, 0, z)
    out.append(inner.on("inner").set(name="inner barrel", dens=0.8, alone=True))
    slots = lambda a, al, r: np.where((al > 1.12) & (al < 1.24) & (r > 0.15) & (np.abs(np.sin(a * 2)) > 0.72), r - 0.03, r)
    muzzle = lathe([(1.0, 0.10), (1.0, 0.15), (1.02, 0.172), (1.075, 0.172), (1.09, 0.155), (1.10, 0.165), (1.12, 0.178), (1.27, 0.178), (1.31, 0.15), (1.31, 0.105), (1.16, 0.088), (1.15, 0.0)], 16, 128,
                   steel(STEEL_PALE, wear=0.9, more=lambda c, d: _muzzle(c, d)), 0.007, flute=slots).move(0, 0, z)
    out.append(muzzle.on("inner").set(name="muzzle", dens=1.1))
    hose = limb([(0.10, 0.2, z - 0.13), (0.3, 0.27, z - 0.17), (0.5, 0.2, z - 0.15), (0.56, 0.13, z - 0.12)], [0.02, 0.022, 0.022, 0.02], (6, 6), (24, 110), rubber("#2b2d35", 0.016, 0.005))
    out += both(hose.on("gun").set(name="hose", dens=0.6))
    return out


def _bands(c, d):
    k = ((c.q[:, 0] > 0.955) & (c.q[:, 2] > 0.12)) | (np.abs(c.q[:, 0] - 0.63) < 0.014)
    return lay(d, gold()(c), k.astype(np.float32))


def _muzzle(c, d):
    x, r = c.q[:, 0], c.q[:, 2]
    d = lay(d, gold()(c), ((x > 1.0) & (x < 1.095) & (r > 0.12)).astype(np.float32))
    hollow = ((x > 1.13) & (r < 0.104)) | ((x > 1.12) & (x < 1.24) & (r < 0.155) & (r > 0.12))
    d = lay(d, ink("#08080b")(c), hollow.astype(np.float32))
    soot = step(1.2, 1.32, x) * 0.55 * (1 - hollow)
    d["col"] = mix(d["col"], np.tile(rgb("#1a181a"), (c.n, 1)), soot * (0.5 + 0.5 * c.noise(0.06, 3, 91)))
    return d


def howitzer(textures=True, build=True):
    m = Model("howitzer", "humans")
    m.fps = 60
    m.bone("hull", (0, 0, 0.35))
    m.bone("turret", (-0.1, 0, 0.72), "hull")
    m.bone("gun", (0.22, 0, GUN_Z - 0.06), "turret")
    m.bone("barrel", (0.42, 0, GUN_Z - 0.06), "gun")
    m.bone("inner", (0.6, 0, GUN_Z - 0.06), "barrel")
    m.bone("tip", (1.33, 0, GUN_Z - 0.06), "inner")
    m.bone("mast", (-0.5, -0.2, 1.05), "turret")
    m.bone("lid.L", (-0.60, 0.325, 0.73), "hull")
    m.bone("skirt.L", (0, 0.80, 0.50), "hull")
    m.bone("slip.L", (-0.1, 0.85, 0.44), "skirt.L")
    m.bone("tread_low.L", (0, TRACK_Y, HUB - WHEEL))
    m.bone("tread_high.L", (0, TRACK_Y, HUB + WHEEL))
    m.bone("tread_nose.L", (HALF, TRACK_Y, HUB))
    m.bone("tread_tail.L", (-HALF, TRACK_Y, HUB))
    for i, x in enumerate(AXLES):
        m.bone(f"tread_wheel{i}.L", (x, TRACK_Y + 0.1, HUB - 0.052))
    for n, sx in (("F", 1), ("B", -1)):
        m.bone(f"leg{n}.L", HINGE * (sx, 1, 1), "hull")
        m.bone(f"shin{n}.L", KNEE * (sx, 1, 1), f"leg{n}.L")
        m.bone(f"foot{n}.L", FOOT * (sx, 1, 1), f"shin{n}.L")
    m.add(tracks(), both(*fender()), hull(), legs(), turret(), gun())
    import howitzer_moves
    howitzer_moves.clips(m)
    if build:
        m.build(textures)
    return m
