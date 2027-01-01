"""The Marksman: a tall thin man under a cowl drawn forward like a beak, one great lens where his right eye was, a scarf whose ends
stream behind him, and an arbalest longer than he is. What he is proud of: the brass glass on it; what is mended: its stock, in
strips of hide."""
from humans_men import *
import marksman_moves

J = joints(hips=0.56, chest=0.64, head=0.985, hip=0.085, knee=0.30, shoulder=(0.0, 0.195, 0.905), wrist_l=(0.40, 0.045, 0.80), wrist_r=(0.075, -0.17, 0.785), arm=0.215)
ALONG = norm(V(1, 0, 0))
GRIP = in_fist(J, "R", 1.3, (0.25, 0, 1))
AXIS = GRIP + (0, 0, 0.065)                     # the arbalest lies along x through here
for _ in range(3):                              # the left fist closes round it
    J["hand.L"] = J["hand.L"] + AXIS + (0.30, 0, 0.0) - in_fist(J, "L", 1.3, (1, 0, 0))
    J["fore.L"] = elbow(J["arm.L"], J["hand.L"], 0.215, 0.215, (-0.2, 1, -0.9))
COAT = "#3a332a"


def clothes(body):
    def skin(c):
        p = c.P
        d = cloth("#423a30")(c)
        legs_ = p[:, 2] < J["hips"][2] + 0.02
        d = lay(d, cloth("#30281f")(c), (legs_ & (np.abs(p[:, 1]) < 0.3)).astype(np.float32))
        for side in "LR":        # long gloves
            E, W = J["fore." + side], J["hand." + side]
            f = norm((W - E)[None])[0]
            t = (p - E) @ f
            near = np.linalg.norm(p - E - t[:, None] * f, axis=1) < 0.10
            d = lay(d, leather("#4a3226")(c), (near & (t > 0.03)).astype(np.float32))
        return d
    return dressed(body, J, skin, 1300)


def cowl(body):
    """Deep, its brim drawn forward over the face; behind it a short point. Under it nothing but the lens."""
    z = J["head"][2]
    s = Soft(0.06).bell([(z + 0.05, 0.105), (z - 0.02, 0.140), (z - 0.07, 0.196), (z - 0.11, 0.238), (z - 0.17, 0.262)], "chest", (-0.005, 0), 1.08)
    s.egg((-0.01, 0, z + 0.155), (0.135, 0.125, 0.150), "head").egg((0.06, 0, z + 0.10), (0.115, 0.108, 0.140), "head", blend=0.04)
    s.tube([(0.00, 0, z + 0.235), (0.14, 0, z + 0.235), (0.275, 0, z + 0.185)], [0.090, 0.066, 0.012], "head", blend=0.06)
    s.egg((-0.09, 0, z + 0.10), (0.085, 0.105, 0.13), "head")

    def mouth(p):
        """The opening: a pointed arch."""
        h = (p[:, 2] - (z - 0.03)) / 0.235
        half = 0.108 * np.clip(1 - np.clip(h, 0, 1) ** 2.2, 0, 1) ** 0.7
        return np.minimum(np.where((h > 0) & (h < 1), half - np.abs(p[:, 1]), -0.05), p[:, 0] - 0.05)
    hem = lambda p: z - 0.125 - 0.040 * np.abs(np.sin(np.arctan2(p[:, 1], p[:, 0]) * 2.5))
    region = lambda p: np.maximum(hem(p) - p[:, 2], mouth(p))

    def folds(p):
        rim = np.exp(-(mouth(p) / 0.015) ** 2)
        n1 = noise(p, 0.2, 2, 31) - 0.5
        up = smooth((p[:, 2] - z) / 0.06)
        fan = np.arctan2(p[:, 2] - z, p[:, 0] + 0.30)
        out = up * 0.013 * (1 - 2 * np.abs(np.sin(fan * 4.4 + 2.5 * n1)) ** 0.8) * smooth((np.abs(p[:, 1]) - 0.03) / 0.05)
        return out * (1 - rim) + 0.012 * rim

    def skin(c):
        p = c.q
        d = cloth(COAT)(c)
        low = p[:, 2] - hem(p)
        d = lay(d, cloth(team=1.0)(c), (low < 0.062).astype(np.float32))
        d = lay(d, gold()(c), (np.abs(low - 0.066) < 0.0075).astype(np.float32))
        d = lay(d, gold()(c), (np.exp(-(mouth(p) / 0.010) ** 2) > 0.45).astype(np.float32))
        seam = (np.abs(p[:, 1]) < 0.006) & (p[:, 2] > z + 0.10)
        d["col"] = d["col"] * np.where(seam, 0.6, 1.0)[:, None]
        return d

    bones = lambda v: {"head": smooth((v[:, 2] - z + 0.03) / 0.07), "chest": 1 - smooth((v[:, 2] - z + 0.03) / 0.07)}
    return s.drape(skin, 0.018, region, 1150, 0.006, folds, bone=bones).set(name="cowl", dens=1.2)


def face():
    z = J["head"][2]
    dark = limb([(0.03, 0, z - 0.02), (0.045, 0, z + 0.09), (0.03, 0, z + 0.20)], [(0.085, 0.085), (0.105, 0.105), (0.06, 0.07)], (10, 4), (40, 30), ink("#121018"), up=(1, 0, 0))
    mask = block([(0.150, 0, z + 0.085), (0.165, 0, z + 0.03), (0.135, 0, z - 0.02), (0.125, 0.062, z + 0.080), (0.118, 0.066, z + 0.02), (0.06, 0.08, z + 0.07), (0.06, 0.075, z - 0.01)], 0.008, steel(IRON_PALE, more=lambda c, d: lay(d, gold()(c), (np.abs(c.q[:, 1]) < 0.010).astype(np.float32))), both=True)
    # the lens over the right eye, a slit for the left
    lens = lathe([(-0.03, 0.0), (-0.03, 0.050), (0.030, 0.054), (0.052, 0.046), (0.052, 0.034), (0.034, 0.032), (0.040, 0.020), (0.043, 0.0)], 14, 64,
                 lambda c: lay(gold()(c), light("#f4ffff", "#16aee6", by=lambda c: step(0.030, 0.008, c.q[:, 2]))(c), ((c.q[:, 2] < 0.0335) & (c.q[:, 0] > 0)).astype(np.float32)), 0.004).aim((1, -0.16, 0.16), (0, 0, 1), (0.128, -0.040, z + 0.118))
    eye = block([(0.134, 0.022, z + 0.108), (0.118, 0.066, z + 0.122), (0.116, 0.064, z + 0.140), (0.132, 0.024, z + 0.126), (0.10, 0.04, z + 0.12)], 0.0, light(*BLUE), cut=0)
    return [p.on("head") for p in (dark.set(name="dark", dens=0.4), mask.set(name="mask", dens=1.3), lens.set(name="lens", dens=1.6), eye.set(name="eye", dens=1.5))]


def arbalest(m):
    x, y, z = AXIS
    out = []
    wood = "#5b3a26"
    stock = slab([(-0.36, -0.135), (-0.355, 0.010), (-0.20, 0.030), (0.02, 0.036), (0.42, 0.036), (0.42, -0.014), (0.10, -0.030), (-0.03, -0.040), (-0.16, -0.040), (-0.27, -0.115)], 0.060, 0.012,
                 lambda c: lay(leather(wood)(c), steel(IRON_MID)(c), (c.q[:, 0] < -0.325).astype(np.float32)))
    wraps = [lathe([(-0.022, 0.0), (-0.022, 0.050), (0.022, 0.050), (0.022, 0.0)], 8, 40, leather("#a98a62"), 0.006).scale(1, 0.80, 1.02).rot("y", 12 * q).move(dx, 0, -0.016) for dx, q in ((-0.105, 1), (-0.150, -1), (-0.060, 0.5))]
    handle = lathe([(-0.105, 0.0), (-0.105, 0.024), (0.0, 0.022), (0.02, 0.022)], 7, 32, leather("#3a2418"), 0.004, "z").rot("y", 14)
    rail = block([(0.10, -0.030, 0.010), (0.10, 0.030, 0.010), (0.10, -0.026, 0.062), (0.10, 0.026, 0.062), (0.82, -0.022, 0.012), (0.82, 0.022, 0.012), (0.82, -0.020, 0.052), (0.82, 0.020, 0.052)], 0.008,
                 steel(IRON, more=lambda c, d: lay(d, light("#d9fbff", "#1aa8e0", 0.95, by=lambda c: step(0.011, 0.003, np.abs(c.q[:, 1])))(c), ((np.abs(c.q[:, 1]) < 0.011) & (c.N[:, 2] > 0.7) & (c.q[:, 0] > 0.24)).astype(np.float32))))
    head_ = block([(0.70, -0.060, -0.010), (0.70, 0.060, -0.010), (0.70, -0.055, 0.060), (0.70, 0.055, 0.060), (0.85, -0.040, -0.004), (0.85, 0.040, -0.004), (0.85, -0.034, 0.056), (0.85, 0.034, 0.056), (0.93, 0, 0.0), (0.93, 0, 0.040)], 0.012, steel(IRON_PALE, more=lambda c, d: lay(d, gold()(c), (np.abs(c.q[:, 0] - 0.725) < 0.016).astype(np.float32))))
    tube = lathe([(-0.13, 0.0), (-0.13, 0.036), (-0.10, 0.042), (-0.085, 0.030), (0.10, 0.030), (0.14, 0.052), (0.20, 0.056), (0.20, 0.044), (0.185, 0.040), (0.19, 0.0)], 12, 72,
                 lambda c: lay(steel("#a87428", more=lambda c, d: lay(d, gold("#e0a83c")(c), (((c.q[:, 0] > 0.115) | (np.abs(c.q[:, 0] + 0.112) < 0.02) | (np.abs(c.q[:, 0] - 0.0) < 0.012))).astype(np.float32)))(c), light("#e8fdff", "#1aa8e0", by=lambda c: step(0.04, 0.005, c.q[:, 2]))(c), ((c.q[:, 2] < 0.0425) & (c.q[:, 0] > 0.17)).astype(np.float32)), 0.005)
    tube.move(0.10, 0, 0.125)
    feet = [block([(dx - 0.016, -0.014, 0.045), (dx + 0.016, -0.014, 0.045), (dx - 0.016, 0.014, 0.045), (dx + 0.016, 0.014, 0.045), (dx - 0.012, -0.012, 0.105), (dx + 0.012, -0.012, 0.105), (dx - 0.012, 0.012, 0.105), (dx + 0.012, 0.012, 0.105)], 0.003, steel(IRON_MID)) for dx in (0.03, 0.17)]
    lever = limb([(0.06, -0.035, 0.0), (0.02, -0.075, 0.01), (-0.04, -0.085, 0.02)], [0.012, 0.011, 0.017], (6, 4), (24, 24), gold())
    for p, n in [(stock, "stock"), *[(w, "wrap") for w in wraps], (handle, "handle"), (rail, "rail"), (head_, "prow"), (tube, "glass"), *[(f, "foot") for f in feet]]:
        out.append(p.move(x, y, z).on("gun").set(name=n, dens=1.2 if n in ("glass", "rail") else 1.0))
    m.bone("lever", (x + 0.06, y - 0.03, z), "gun")
    out.append(lever.move(x, y, z).on("lever").set(name="lever"))
    # two blades of light for a bow, lying flat
    for q, b in ((1, "bow.L"), (-1, "bow.R")):
        if q > 0:
            m.bones["bow.L"], m.bones["bow.R"] = ((x + 0.76, y + 0.04, z + 0.022), "gun"), ((x + 0.76, y - 0.04, z + 0.022), "gun")
        arm_ = limb([(0.765, 0.03 * q, 0.022), (0.80, 0.14 * q, 0.022), (0.755, 0.27 * q, 0.022)], [(0.022, 0.020), (0.018, 0.016), (0.008, 0.008)], (6, 4), (32, 40), steel(IRON_MID))
        blade = limb([(0.815, 0.045 * q, 0.022), (0.850, 0.14 * q, 0.022), (0.800, 0.28 * q, 0.022), (0.640, 0.415 * q, 0.022)], [(0.010, 0.006), (0.042, 0.014), (0.040, 0.013), (0.001, 0.002)], (6, 8), (40, 70), light("#c4f7ff", "#0a9fe0", 1.0, by=lambda c: smooth((np.abs(np.sin(TAU * c.q[:, 2])) - 0.60) * 2.8)), up=(0, 0, 1))
        cord = limb([(0.650, 0.395 * q, 0.030), (0.545, 0.20 * q, 0.045), (0.44, 0.0, 0.062)], [0.010, 0.009, 0.009], (4, 4), (10, 12), light("#e8fcff", "#5fd6ff", 0.9))
        far = lambda v, b=b, q=q: (lambda t: {b: t, "nock": 1 - t})(np.clip((v[:, 1] - y) * q / 0.39, 0, 1))
        out.append(cord.move(x, y, z).on(far).set(name="cord", dens=0.5, alone=True))
        out += [arm_.move(x, y, z).on(b).set(name="bow arm"), blade.move(x, y, z).on(b).set(name="blade")]
    m.bone("nock", (x + 0.44, y, z + 0.062), "gun")
    m.bone("bolt", (x + 0.30, y, z + 0.075), "gun")
    bolt = lathe([(0.0, 0.009), (0.30, 0.010), (0.31, 0.030), (0.46, 0.0)], 6, 24, light("#ffffff", "#5fdcff", by=lambda c: smooth(1.2 - c.q[:, 2] / 0.025)), 0.0, cut=0)
    out.append(bolt.move(x + 0.30, y, z + 0.075).on("bolt").set(name="bolt", dens=0.8, alone=True, ghost=True))
    m.bone("tip", (x + 0.96, y, z + 0.05), "gun")
    for p in out:
        p.ghost = True
    m.bone("glass", (x + 0.30, y, z + 0.125), "gun")
    return out


def gear(m, body):
    out = []
    P, O = around(J["hips"][2] + 0.015, 0.128, 0.155, 16)
    out.append(strap(P, O, 0.045, 0.014, leather("#4a2c1b"), closed=True, lo=14).on("hips").set(name="belt"))
    out.append(plate([(-0.040, 0), (-0.024, 0.036), (0.024, 0.036), (0.040, 0), (0.024, -0.036), (-0.024, -0.036)], 0.018, corner=0.006, rim=0.006, lo=0.08, back=False, skin=gold()).face((1, 0, 0), (0, 0, 1), (0.146, 0, J["hips"][2] + 0.012)).on("hips").set(name="buckle"))
    strap_ = [(-0.10, 0.13, 0.91), (0.03, 0.12, 0.945), (0.135, 0.05, 0.84), (0.140, -0.05, 0.72), (0.09, -0.13, 0.63)]
    out.append(strap(strap_, [(-0.5, 0, 1), (0.4, 0, 1), (1, 0.1, 0.2), (1, -0.3, 0), (0.7, -0.8, 0)], 0.040, 0.014, leather("#5a3520"), lo=8).on("chest").set(name="bandolier"))
    # a coat's two front skirts, and one plate on the shoulder that bears the blow
    for q in (1, -1):
        b = "skirt.L" if q > 0 else "skirt.R"
        if q > 0:
            m.bone("skirt.L", (0.10, 0.08, J["hips"][2]), "hips")
        fn = lambda u, v, q=q: np.stack([0.125 + 0.05 * v - 0.16 * u ** 1.6 + 0.012 * np.sin(u * 9) * v, q * (0.012 + 0.165 * u ** 0.85 + 0.02 * v), J["hips"][2] + 0.01 - (0.34 - 0.05 * u) * v], -1)
        g = (lambda u, v, fn=fn: fn(1 - u, v)) if q > 0 else fn
        out.append(sheet(g, (5, 5), (40, 48), 0.014, cloth(team=1.0, more=lambda c, d: lay(d, gold()(c), (np.abs(c.q[:, 1] - 0.285) < 0.010).astype(np.float32)))).on(lambda v, b=b: {b: smooth((J["hips"][2] - v[:, 2]) / 0.06), "hips": 1 - smooth((J["hips"][2] - v[:, 2]) / 0.06)}).set(name="skirt", ghost=True))
    at = J["arm.L"]
    pad = plate([(-0.115, -0.06), (-0.10, 0.06), (0, 0.10), (0.10, 0.06), (0.115, -0.06), (0, -0.115)], 0.024, rx=0.12, ry=0.14, corner=0.018, lo=0.07, bulge=0.010, skin=steel(IRON_PALE, trim=0.016, team=1.0))
    first = pad.face((0.05, 0.66, 0.78), (0, -0.4, 1), at + (0, 0.050, 0.062)).on("pad.L").set(name="pauldron", dens=1.1)
    return out + both(first)


def marksman(textures=True):
    m = Model("marksman", "humans")
    m.zoom = 1.05
    man = man_of(m, J, 1.18)
    m.bone("gun", AXIS, "chest")
    body = figure(J, (0.122, 0.162, 0.13), (0.108, 0.130, 0.12), 0.92, 0.86)
    m.add(clothes(body), both(*boots(J, 1.08)), face(), cowl(body), arbalest(m), gear(m, body))
    m.add(scarf(body, J, 0.085, 0.045, 0.030))
    parts, tails = streamers(m, (-0.15, 0, J["head"][2] - 0.02), ((0.62, 0.05, 0.10), (0.50, -0.05, -0.14)), 0.078)
    m.add(parts)
    def hem(c):
        d = cloth("#362f26")(c)
        out = c.q[:, 2] > -0.5
        low = (c.q[:, 1] > 0.40)
        d = lay(d, cloth(team=1.0)(c), (low | ~out).astype(np.float32))
        return lay(d, gold()(c), ((np.abs(c.q[:, 1] - 0.395) < 0.011) & out).astype(np.float32))
    cloak, trail = cape(m, J, 0.63, 1.55, 0.115, hem)
    m.add(cloak)
    for side in "LR":
        m.add(glove(J, side, 1.3, up=(0.25, 0, 1) if side == "R" else (1, 0.0, 0.0)), vambrace(J, side, IRON_MID))
    marksman_moves.clips(m, man, AXIS, tails, trail)
    m.info["look"] = {"head": 0.8}
    m.build(textures)
    return m


from model import Model
from shapes import slab
from paint import noise
