"""The second half of the painted icons: abilities, upgrades and powers. Run by icons.py."""
import math
from icons import *  # noqa: F401,F403  the shapes and colours of the first half

ICE, DARK, FIRE, BARK, TOXIC, PINK = '#a8dcf0', '#4a4064', '#ef8a2e', '#7a4a34', '#86c83c', '#d86a9a'
HOT = ('#8c2430', '#cc4426', '#ffd24e')


def flame(c, k=1.0, at=(0, 0), col=FIRE, tones=HOT, core='#ffe89a'):
    p = [(50, 4), (60, 22), (74, 34), (72, 20), (88, 46), (86, 74), (70, 92), (50, 96), (30, 92), (14, 74), (16, 50), (28, 36), (30, 50), (40, 34)]
    c.form(c.blob(turned(p, 0, (50, 60), k, at)), col, 14, 0.9, tones=tones, rough=1.5)
    c.lay(c.wobble(c.blob(turned([(50, 46), (62, 64), (62, 82), (50, 90), (38, 82), (38, 64)], 0, (50, 60), k, at)), 1), rgb(core), 0.95)


def soil(c, y=78):
    c.form(c.blob([(4, y + 6), (22, y - 2), (50, y), (78, y - 2), (96, y + 6), (88, 94), (50, 97), (12, 94)]), '#8a6a44', 8, 1)


def drop(c, x, y, s, col, tones=None):
    c.form(c.blob([(x, y - s), (x + s * .36, y - s * .3), (x + s * .62, y + s * .25), (x + s * .4, y + s * .7), (x, y + s * .85), (x - s * .4, y + s * .7), (x - s * .62, y + s * .25), (x - s * .36, y - s * .3)]), col, s * .4, 1, tones=tones)
    c.stroke([(x - s * .30, y + s * .15), (x - s * .28, y + s * .42)], '#ffffff', s * .14, a=.8)


def cloud(c, col, y=0, tones=None, seed=0):
    c.form(c.blob([(8, 50 + y), (14, 34 + y), (30, 30 + y), (42, 14 + y), (62, 16 + y), (72, 30 + y), (88, 34 + y), (94, 50 + y), (82, 62 + y), (50, 65 + y), (18, 62 + y)]), col, 15, 1.1, tones=tones, seed=seed)


def claw(c, a, b, d, w=9, col=BONE):
    c.form(c.line([a, b, d], w, True, 1.5), col, 5, 1.1)


def up_arrow(c, col, x=50, y=4, k=1.0):
    c.form(c.poly([(x, y), (x + 24 * k, y + 27 * k), (x + 10 * k, y + 27 * k), (x + 10 * k, y + 62 * k), (x - 10 * k, y + 62 * k), (x - 10 * k, y + 27 * k), (x - 24 * k, y + 27 * k)], 1), col, 8, 1.1)


def rise(c):
    c.form(c.disc(50, 82, 42, 14), '#6a4c36', 8, 0.8)
    c.lay(c.disc(50, 80, 31, 8), rgb('#2a1a2c'))
    up_arrow(c, LEAF, 50, 4, 1.25)
    for x, y in ((12, 72), (86, 74), (24, 92), (76, 92)):
        c.form(c.disc(x, y, 8, 6), '#a07c50', 4, 1, seed=x)


def burrow(c):
    soil(c, 66)
    c.form(c.disc(50, 72, 31, 17), '#5c4032', 7, 0.6)
    c.lay(c.disc(50, 74, 24, 12), rgb('#1d1228'))
    c.form(c.poly([(50, 78), (26, 50), (41, 50), (41, 6), (59, 6), (59, 50), (74, 50)], 1), '#d08a48', 8, 1.1)


def grows(c): # a flower on moss
    c.form(c.blob([(6, 84), (26, 74), (50, 77), (74, 74), (94, 84), (84, 96), (16, 96)]), LEAF, 7, 1)
    c.form(c.line([(50, 84), (47, 64), (50, 44)], 7, True), '#4f8a38', 3, 1)
    for i in range(6):
        x, y = turned([(50, 13)], i * 60, (50, 36))[0]
        c.form(c.disc(x, y, 13), PINK, 7, 1, seed=i)
    c.form(c.disc(50, 36, 12), '#ffd65a', 7, 1)


def standard(c): # a banner that stands in the ground
    soil(c, 84)
    c.form(c.line([(30, 92), (30, 8)], 6.5), WOOD, 3, 1.1, ink=1.3)
    c.form(c.blob([(33, 14), (52, 20), (72, 12), (94, 18), (86, 36), (94, 56), (74, 50), (54, 58), (33, 52)]), OURS, 12, 1.1)
    c.form(c.disc(60, 35, 10) * (1 - c.disc(60, 35, 4.5)), GOLD, 4, 1.1, ink=1.2)
    c.form(c.disc(30, 7, 7), GOLD, 4, 1.1)


def honey(c): # a comb that runs over
    six = lambda x, y, r: c.poly([(x + r * math.cos(math.radians(60 * i + 30)), y + r * math.sin(math.radians(60 * i + 30))) for i in range(6)], 2)
    for x, y in ((30, 24), (70, 24), (50, 56)):
        c.form(six(x, y, 23), '#c98522', 7, 1, seed=x)
        c.lay(six(x, y, 14), rgb('#ffd04a'), 0.95)
        c.stroke([(x - 7, y - 5), (x + 2, y - 8)], '#fff4c0', 3, a=.9)
    drop(c, 78, 72, 26, '#f0a82c', ('#9a5a14', '#eaa028', '#ffe48a'))
    c.form(c.blob([(8, 90), (30, 84), (60, 86), (80, 90), (64, 97), (24, 97)]), '#eaa028', 6, 1)


def venom(c): # spat
    drop(c, 56, 46, 44, TOXIC, ('#244a34', '#4c8a34', '#e4f88a'))
    for x, y, r in ((20, 30, 7), (14, 54, 5), (24, 76, 8), (88, 84, 6)):
        c.form(c.disc(x, y, r), TOXIC, 4, 1, seed=x)


def breeds(c): # a paw
    for x, y, r in ((18, 42, 11), (38, 21, 12), (63, 21, 12), (83, 42, 11)):
        c.form(c.disc(x, y, r, r * 1.3), '#8a5a3c', 7, 1.1, seed=x)
        claw(c, (x, y - r * .8), (x + (x - 50) * .04, y - r * 1.5), (x + (x - 50) * .10, y - r * 2.0), 6)
    c.form(c.blob([(50, 46), (72, 58), (80, 78), (66, 92), (50, 86), (34, 92), (20, 78), (28, 58)]), '#8a5a3c', 15, 1.1)


def watch(c): # a spyglass
    t = lambda p: turned(p, -32)
    c.form(c.poly(t([(4, 41), (34, 38), (34, 62), (4, 59)]), 1), '#8a5a3c', 8, 1.1)
    c.form(c.poly(t([(32, 35), (62, 32), (62, 68), (32, 65)]), 1), GOLD, 10, 1.1)
    c.form(c.poly(t([(60, 28), (92, 23), (92, 77), (60, 72)]), 1), '#8a5a3c', 13, 1.1)
    c.form(c.poly(t([(88, 19), (99, 19), (99, 81), (88, 81)]), 1.5), GOLD, 5, 1.1)
    c.stroke(t([(66, 36), (86, 33)]), '#f0c894', 3, a=.7)


def phase(c): # here and there
    for x, y, r, col in ((24, 74, 15, '#5f45a8'), (40, 54, 21, '#7c5cd0')):
        c.form(c.poly(star(x, y, r, 4, .42), 1), col, 7, 1, seed=x)
    c.form(c.poly(star(66, 32, 31, 4, .42), 1), '#b48cf6', 11, 1.1, tones=('#4a2a8c', '#7748c8', '#f0deff'))
    c.glow(66, 32, 15, '#ffffff', .9)
    for a in ((18, 46, 34, 30), (46, 90, 70, 66)):
        c.stroke([(a[0], a[1]), (a[2], a[3])], '#d8c4ff', 3.5, ends=1)


def lift(c): # a wing
    for i, (x, y, L) in enumerate(((88, 78, 52), (82, 62, 64), (74, 46, 68), (64, 30, 62), (52, 16, 48))[::-1]):
        c.form(c.blob([(12 + i * 2, 18 + i * 13), (x - 20, y - 12), (x + 6, y - 2), (x - 14, y + 7), (16 + i * 2, 34 + i * 12)]), '#cfd8ea', 7, 1, seed=i)
    c.form(c.blob([(8, 10), (20, 8), (30, 40), (30, 84), (18, 94), (8, 70)]), OURS, 8, 1.1)


def yamato(c): # the great gun
    c.form(c.blob([(10, 60), (40, 56), (46, 84), (24, 94), (8, 84)]), BARK, 8, 1, grain=1)
    c.form(c.poly(turned([(14, 36), (78, 32), (78, 68), (14, 66)], -24), 3), '#6a7088', 14, 1.2, shine=.9)
    c.form(c.poly(turned([(70, 24), (88, 24), (88, 76), (70, 76)], -24), 2), GOLD, 7, 1.2)
    c.form(c.poly(turned([(30, 32), (39, 32), (39, 68), (30, 68)], -24), 1), GOLD, 4, 1.1)
    c.glow(88, 33, 22, '#ffe28a', .95)
    c.form(c.disc(27, 76, 13) * (1 - c.disc(27, 76, 4)), WOOD, 5, 1.1)


def recall(c): # a horn that calls them
    c.form(c.blob([(8, 22), (18, 16), (28, 30), (44, 42), (62, 36), (78, 14), (96, 30), (92, 62), (68, 82), (38, 76), (16, 52)]), BONE, 15, 1.1)
    c.form(c.blob([(74, 12), (84, 10), (99, 28), (96, 38), (86, 34)]), GOLD, 5, 1.1)
    c.form(c.line([(36, 38), (28, 70)], 7), GOLD, 4, 1.1)
    c.form(c.line([(61, 36), (72, 78)], 7), GOLD, 4, 1.1)
    c.form(c.disc(12, 18, 7), GOLD, 4, 1.1)


def sprout(c):
    soil(c, 76)
    c.form(c.line([(50, 84), (51, 62), (47, 42)], 8, True), '#5c9638', 4, 1)
    c.form(c.blob([(48, 46), (20, 46), (6, 20), (30, 14), (46, 28)]), LEAF, 10, 1.1)
    c.form(c.blob([(49, 44), (76, 40), (94, 12), (68, 8), (50, 24)]), '#86c04a', 10, 1.1, seed=3)
    c.stroke([(45, 42), (30, 32), (16, 24)], '#3c6a34', 2.4)
    c.stroke([(53, 40), (68, 28), (84, 16)], '#3c6a34', 2.4)


def bond(c): # two become one
    c.form(c.disc(34, 50, 30), OURS, 20, 1)
    c.form(c.disc(66, 50, 30), '#a46ae0', 20, 1)
    c.lay(np.minimum(c.disc(34, 50, 29), c.disc(66, 50, 29)), rgb('#e8d8ff'), .9)
    c.glow(50, 50, 20, '#ffffff', .9)


def heavy(c): # a breastplate
    c.form(c.blob([(14, 16), (34, 8), (42, 20), (58, 20), (66, 8), (86, 16), (90, 38), (78, 46), (80, 78), (50, 96), (20, 78), (22, 46), (10, 38)]), STEEL, 16, 1.2, shine=.9)
    c.form(c.line([(50, 24), (50, 90)], 5), GOLD, 3, 1.1, ink=1.1)
    c.form(c.line([(24, 64), (50, 74), (76, 64)], 6, True), GOLD, 3, 1.1, ink=1.1)
    for x in (20, 80):
        c.form(c.disc(x, 25, 6), GOLD, 4, 1.1, ink=1)


def fuel(c): # a jet
    flame(c, .62, (-20, 22))
    c.form(c.poly(turned([(34, 22), (84, 26), (96, 50), (84, 74), (34, 78)], -38), 4), STEEL, 14, 1.2, shine=.9)
    c.form(c.poly(turned([(24, 30), (38, 24), (38, 76), (24, 70)], -38), 1), GOLD, 6, 1.1)
    c.form(c.poly(turned([(50, 24), (62, 6), (74, 26)], -38), 1), OURS, 6, 1.1)


def defend(c): # dug in, with a long barrel
    for p in ([(50, 58), (22, 94)], [(50, 58), (78, 94)], [(50, 58), (50, 96)]):
        c.form(c.line(p, 8), WOOD, 4, 1.1, grain=1)
    c.form(c.line([(26, 56), (95, 22)], 13), STEEL, 7, 1.2, shine=.9)
    c.form(c.blob([(12, 52), (34, 38), (58, 42), (58, 64), (34, 74), (14, 70)]), OURS, 11, 1.1)
    c.form(c.poly(turned([(86, 18), (97, 12), (102, 24), (91, 30)], 0), 1), GOLD, 4, 1.1)


def bore(c): # a drill
    c.form(c.poly([(18, 30), (82, 30), (50, 97)], 2), STEEL, 16, 1.2, shine=.9)
    for a, b, y in ((23, 74, 40), (31, 68, 54), (38, 62, 67), (44, 56, 80)):
        c.stroke([(a, y), ((a + b) / 2, y + 7), (b, y - 4)], '#4c4c68', 4.2, a=.85)
    c.form(c.box(14, 10, 72, 22, 7), GOLD, 9, 1.1)


def blood(c): # three claws went through here
    for i, x in enumerate((8, 34, 60)):
        c.form(c.blob([(x + 26, 4), (x + 22, 36), (x + 10, 70), (x - 2, 97), (x + 3, 62), (x + 12, 30)]), '#d23a34', 7, 1, seed=i, tones=('#4c1230', '#8a2230', '#ff8a6a'))
    drop(c, 84, 82, 13, '#d23a34')


def storm(c):
    cloud(c, '#7a74b8', -4)
    bolt(c, [(52, 48), (34, 74), (47, 74), (40, 98), (66, 66), (52, 66), (60, 48)])
    bolt(c, [(76, 54), (66, 70), (74, 70), (70, 86), (86, 64), (77, 64), (82, 54)])


def blaze(c):
    flame(c)


def fuse_bomb(c):
    c.form(c.line([(62, 30), (72, 14), (86, 18)], 6, True), BONE, 3, 1)
    c.form(c.disc(44, 62, 35), '#4c4a62', 24, 1.1, shine=.9)
    c.form(c.poly(turned([(50, 22), (70, 22), (70, 36), (50, 36)], 34, (60, 29)), 1), STEEL, 5, 1.1)
    c.form(c.poly(star(87, 17, 13, 6, .45), .5), '#ffc23e', 5, 1, ink=1)
    c.stroke([(24, 50), (22, 62), (27, 74)], '#c8c8e0', 5, a=.8, ends=2)


def napalm(c): # a flask of fire
    flame(c, .66, (0, -22))
    c.form(c.blob([(36, 50), (64, 50), (62, 60), (82, 78), (78, 95), (22, 95), (18, 78), (38, 60)]), '#8a4a30', 12, 1.1)
    c.form(c.line([(34, 51), (66, 51)], 8), GOLD, 4, 1.1)
    c.lay(c.blob([(50, 66), (58, 78), (50, 88), (42, 78)]), rgb('#ffb43e'), .95)


def latch(c): # a hook on a chain
    for i, p in enumerate(((16, 14), (28, 27), (40, 40))):
        ring = c.disc(p[0], p[1], 11, 8) * (1 - c.disc(p[0], p[1], 5.5, 3))
        c.form(ring, STEEL, 4, 1.1, seed=i)
    c.form(c.line([(46, 46), (60, 60), (82, 62), (92, 78), (78, 94), (56, 90)], 12, True, 7), STEEL, 6, 1.2, shine=.9)
    c.form(c.poly([(60, 76), (38, 88), (62, 99)], 1), STEEL, 6, 1.1)


def land(c):
    c.form(c.poly([(6, 78), (28, 66), (72, 66), (94, 78), (74, 94), (26, 94)], 1.5), '#8b8496', 7, 1)
    c.form(c.poly([(50, 78), (24, 48), (40, 48), (40, 8), (60, 8), (60, 48), (76, 48)], 1), '#4aa6dc', 8, 1.1)
    for x in (16, 84):
        c.form(c.disc(x, 78, 4.5), '#ffcf5e', 3, 1, ink=1)


def jam(c): # a lock on it
    c.form(c.disc(50, 34, 26) * (1 - c.disc(50, 34, 14)), STEEL, 6, 1.2)
    c.form(c.box(16, 42, 68, 52, 9), GOLD, 15, 1.1)
    c.lay(c.disc(50, 62, 8), rgb('#3a2030'))
    c.lay(c.poly([(46, 64), (54, 64), (57, 82), (43, 82)]), rgb('#3a2030'))


def corrode(c): # a shield eaten away
    out = [(50, 6), (70, 11), (88, 12), (86, 44), (74, 60), (66, 52), (58, 74), (48, 62), (38, 84), (28, 62), (18, 62), (13, 40), (12, 12), (30, 11)]
    c.form(c.blob(out), STEEL, 13, 1.1)
    for x, y in ((34, 92), (62, 88), (78, 76)):
        drop(c, x, y, 12, TOXIC, ('#244a34', '#4c8a34', '#e4f88a'))
    c.form(c.blob([(22, 38), (46, 28), (70, 34), (78, 48), (60, 50), (48, 58), (30, 52)]), TOXIC, 7, 1, ink=1)


def feeds(c): # milk for the young
    c.form(c.blob([(34, 30), (66, 30), (70, 42), (70, 90), (50, 96), (30, 90), (30, 42)]), '#eef0f4', 14, 1)
    c.lay(c.blob([(33, 54), (67, 52), (68, 88), (50, 93), (32, 88)]), rgb('#fff4cf'), .9)
    c.form(c.line([(30, 31), (70, 31)], 11), GOLD, 5, 1.1)
    c.form(c.blob([(40, 27), (44, 10), (50, 4), (56, 10), (60, 27)]), '#d89a72', 7, 1.1)
    for y in (58, 69, 80):
        c.stroke([(56, y), (64, y)], '#b88a5c', 2.4)


def fungus(c):
    c.form(c.blob([(40, 50), (60, 50), (62, 76), (70, 92), (30, 92), (38, 76)]), BONE, 9, 1)
    c.form(c.blob([(4, 50), (14, 24), (36, 8), (62, 8), (86, 24), (96, 50), (74, 58), (50, 55), (26, 58)]), '#6fa84a', 18, 1.1)
    for x, y, r in ((30, 32, 7), (54, 22, 6), (72, 38, 8), (48, 44, 4)):
        c.lay(c.wobble(c.disc(x, y, r, r * .8), .7, 4), rgb('#e0f0a0'), .95)


def dominate(c):
    c.form(c.poly([(12, 40), (6, 8), (30, 24), (50, 2), (70, 24), (94, 8), (88, 40)], 1), GOLD, 8, 1.1)
    c.form(c.blob([(4, 66), (26, 46), (50, 40), (74, 46), (96, 66), (74, 84), (50, 92), (26, 84)]), '#7c4ac0', 13, 1)
    c.form(c.disc(50, 66, 19), '#f0deff', 10, .8, ink=1.2)
    c.lay(c.disc(50, 66, 5.5, 15), rgb('#2a1440'))


def stew(c):
    c.form(c.blob([(12, 42), (88, 42), (90, 66), (74, 90), (50, 95), (26, 90), (10, 66)]), '#4c4a62', 20, 1.1)
    c.form(c.disc(50, 42, 42, 11), TOXIC, 7, .7, tones=('#244a34', '#4c8a34', '#e4f88a'))
    for x, y, r in ((36, 30, 8), (56, 20, 10), (70, 36, 6), (44, 10, 5)):
        c.form(c.disc(x, y, r), '#a8dc58', 5, 1, seed=x)
    c.stroke([(22, 58), (24, 72)], '#a8a8c8', 5, a=.7, ends=2)


def abduct(c): # a tongue that reaches
    c.form(c.blob([(2, 70), (10, 46), (30, 40), (44, 56), (40, 84), (22, 96), (6, 90)]), '#6fa84a', 13, 1.1)
    c.form(c.disc(24, 44, 10), '#f4e8b0', 6, 1)
    c.lay(c.disc(26, 44, 4), rgb('#2a1420'))
    c.form(c.line([(38, 74), (62, 70), (78, 46), (74, 24)], 11, True), PINK, 5, 1.1)
    c.form(c.disc(74, 19, 14), PINK, 8, 1.1)


def murk(c): # a cloud that hides
    cloud(c, '#4c4a72', 26, seed=3)
    cloud(c, '#6e6a98', 2)
    for x in (38, 62):
        c.lay(c.disc(x, 44, 5, 3.4), rgb('#ffe28a'))


def skull(c, col=BONE, y=0, k=1.0):
    t = lambda p: turned(p, 0, (50, 50), k, (0, y))
    c.form(c.blob(t([(50, 8), (78, 16), (90, 42), (80, 62), (68, 68), (66, 86), (34, 86), (32, 68), (20, 62), (10, 42), (22, 16)])), col, 20, 1.1)
    for x in (34, 66):
        c.lay(c.wobble(c.disc(*t([(x, 46)])[0], 11 * k, 12 * k), .8, 5), rgb('#33203c'))
    c.lay(c.poly(t([(50, 56), (56, 67), (44, 67)])), rgb('#33203c'))
    for x in (42, 50, 58):
        c.stroke(t([(x, 76), (x, 86)]), '#6a5048', 2.4 * k)


def haze(c):
    cloud(c, TOXIC, 30, ('#244a34', '#4c8a34', '#d4f07a'))
    skull(c, '#e0e6b0', -10, .74)


def changeling(c): # a mask
    m = [(50, 10), (74, 12), (92, 24), (90, 56), (72, 82), (50, 96), (28, 82), (10, 56), (8, 24), (26, 12)]
    c.form(c.blob(m), '#e8b8a0', 18, 1.1)
    half = c.blob(turned(m, 0, (50, 50), .97)) * c.box(50, 0, 50, 100)
    c.form(half, '#6fa84a', 16, .9, ink=.8)
    for x, d in ((32, 10), (68, -10)):
        c.lay(c.blob(turned([(x - 11, 44), (x, 37), (x + 11, 44), (x, 51)], d, (x, 44))), rgb('#33203c'))
    c.stroke([(32, 66), (50, 74), (70, 64)], '#5a2a30', 4)


def tangle(c): # caught in vines
    for i, p in enumerate(([(6, 20), (40, 34), (60, 66), (94, 82)], [(94, 18), (62, 36), (38, 66), (6, 84)], [(50, 4), (40, 40), (62, 62), (50, 97)])):
        c.form(c.line(p, 10, True), '#5c9638', 5, 1.1, seed=i)
    for x, y, d in ((22, 26, -40), (78, 28, 40), (24, 78, -130), (80, 74, 130), (50, 50, 20)):
        c.form(c.blob(turned([(x, y - 15), (x + 9, y - 2), (x, y + 8), (x - 9, y - 2)], d, (x, y))), '#8cc84e', 6, 1, seed=x)


def hop(c): # up and over
    for a, r in ((200, 4.5), (222, 5.5), (246, 6.5), (270, 7.5)):
        x, y = arc(50, 84, 42, a, a, 1)[0]
        c.form(c.disc(x, y - 14, r), BONE, 4, 1, seed=a)
    c.form(c.poly([(66, 34), (98, 36), (88, 76), (78, 62), (66, 72), (56, 60), (68, 50)], 1), '#e8a83c', 8, 1.1)
    soil(c, 86)


def fear(c):
    skull(c, '#d8ccec', 0, .96)
    for x, y, d, e in ((4, 84, 20, 70), (96, 84, 80, 70), (50, 99, 50, 90)):
        c.stroke([(x, y), (d, e)], '#a874ee', 4, ends=1.5)


def devour(c): # jaws
    c.form(c.blob([(6, 44), (16, 16), (50, 6), (84, 16), (94, 44), (76, 40), (50, 36), (24, 40)]), '#a8483c', 11, 1.1)
    c.form(c.blob([(6, 56), (24, 60), (50, 64), (76, 60), (94, 56), (84, 86), (50, 96), (16, 86)]), '#a8483c', 11, 1.1, seed=2)
    for x in (18, 34, 50, 66, 82):
        d = abs(x - 50) * .1
        c.form(c.poly([(x - 8, 34 + d), (x + 8, 34 + d), (x, 54 + d)], .6), BONE, 5, 1.1, ink=1.2)
    for x in (26, 42, 58, 74):
        d = abs(x - 50) * .1
        c.form(c.poly([(x - 8, 67 - d), (x + 8, 67 - d), (x, 47 - d)], .6), BONE, 5, 1.1, ink=1.2)


def wall_in(c): # stones all round
    for i in range(8):
        x, y = turned([(50, 14)], i * 45 + 22)[0]
        c.form(c.wobble(c.disc(x, y, 15, 14), 1.4, 6, i), '#8b8496', 9, 1.1, seed=i)
    c.form(c.disc(50, 50, 14), LEAF, 9, 1)


def figure(c, x, y, k, col, tones=None):
    t = lambda p: [(x + a * k, y + b * k) for a, b in p]
    c.form(c.blob(t([(0, 2), (14, 10), (22, 40), (26, 78), (0, 84), (-26, 78), (-22, 40), (-14, 10)])), col, 11 * k, 1, tones=tones)
    c.form(c.disc(x, y, 14 * k), col, 8 * k, 1, tones=tones)


def mirage(c):
    figure(c, 26, 26, .76, '#bcd8f0')
    figure(c, 74, 26, .76, '#bcd8f0')
    figure(c, 50, 22, .88, OURS)


def shade(c): # one that is not there
    c.form(c.blob([(50, 4), (74, 14), (84, 40), (86, 94), (72, 84), (60, 97), (48, 84), (36, 97), (26, 84), (12, 92), (16, 40), (26, 14)]), '#9a8cd0', 20, 1.1, tones=('#3c2c70', '#6a58a8', '#e8e0ff'))
    for x in (38, 62):
        c.lay(c.disc(x, 40, 6, 9), rgb('#2a1a48'))


def backfire(c): # it turns on him who cast it
    c.form(c.disc(38, 62, 29), '#a874ee', 19, 1)
    bolt(c, [(40, 36), (28, 60), (39, 60), (32, 86), (54, 56), (42, 56), (50, 36)], ink=1.1)
    c.form(c.line(arc(50, 50, 40, 262, 372), 11), RED, 6, 1.1)
    c.form(c.poly([(70, 62), (100, 60), (86, 86)], 1), RED, 7, 1.1)


def nova_ball(c):
    for d in (20, 110, 200, 290):
        c.stroke(turned(arc(50, 50, 42, 0, 50), d), '#c8a4ff', 6, ends=1)
    c.form(c.disc(50, 50, 29), '#8a5cd8', 20, 1, tones=('#3a1c78', '#6440b0', '#e0c4ff'))
    c.glow(44, 42, 17, '#ffffff', .85)


def align(c): # a lens that gathers the sun
    for d in (-28, 0, 28):
        c.stroke(turned([(50, 2), (50, 46)], d, (50, 60)), '#ffd65a', 7)
    c.form(c.blob([(8, 52), (30, 42), (50, 39), (70, 42), (92, 52), (70, 62), (50, 65), (30, 62)]), ICE, 9, 1, shine=.9)
    c.form(c.poly([(40, 66), (60, 66), (50, 98)], .5), '#fff0a0', 8, .8, tones=('#e08a2e', '#f0b43e', '#fffbe0'))


def stasis(c): # held in ice
    c.form(c.poly([(50, 4), (90, 24), (90, 72), (50, 96), (10, 72), (10, 24)], 1.5), ICE, 14, 1, tones=('#3a6a9c', '#6aa8cc', '#eafcff'))
    c.lay(c.poly([(50, 50), (88, 26), (88, 71), (50, 93)], .5), rgb('#4a86b8'), .5)
    figure(c, 50, 36, .5, '#4c5a8c')
    c.stroke([(20, 30), (48, 16)], '#ffffff', 4, a=.8)


def timewarp(c):
    c.form(c.disc(50, 50, 45), GOLD, 8, 1.1)
    c.form(c.disc(50, 50, 34), '#cdbcf4', 18, .6, ink=1.1)
    for i in range(12):
        x, y = turned([(50, 22)], i * 30)[0]
        c.lay(c.disc(x, y, 2.4 if i % 3 else 3.6), rgb('#4a2a6c'))
    for p, w in (([(50, 50), (50, 29)], 5), ([(50, 50), (66, 58)], 6)):
        c.form(c.line(p, w), '#5a3a8c', 2, 1, ink=.8)
    c.form(c.disc(50, 50, 5), GOLD, 3, 1, ink=.9)


def dew(c): # a drop on a leaf
    c.form(c.blob([(4, 72), (28, 60), (58, 62), (96, 50), (82, 80), (50, 94), (20, 90)]), LEAF, 11, 1.1)
    c.stroke([(10, 76), (46, 78), (88, 58)], '#3c6a34', 2.6)
    drop(c, 48, 38, 36, '#5cc8ec', ('#1e4a86', '#2f86ba', '#d4fbff'))


def barbs(c):
    for i, d in enumerate((-52, -26, 0, 26, 52)):
        c.form(c.poly(turned([(44, 84), (48, 8), (50, 2), (52, 8), (56, 84)], d, (50, 92)), .6), [OURS, '#e6d6b0'][i % 2], 4, 1.2, seed=i)
    c.form(c.blob([(22, 88), (50, 76), (78, 88), (70, 97), (30, 97)]), BARK, 7, 1)


def charge(c): # a ram's head, lowered
    for s in (-1, 1):
        p = [(50 + s * 10, 34), (50 + s * 30, 16), (50 + s * 40, 40), (50 + s * 31, 62), (50 + s * 24, 48)]
        c.form(c.line(p, 15, True, 5), BONE, 7, 1.1, seed=s + 2)
    c.form(c.blob([(50, 24), (68, 34), (66, 60), (58, 88), (50, 95), (42, 88), (34, 60), (32, 34)]), '#9a6238', 13, 1.1)
    for s in (-1, 1):
        c.lay(c.disc(50 + s * 9, 54, 3.6), rgb('#ffe27a'))


def paw(c, at, k, deg, col='#8a5a3c'):
    t = lambda p: turned([(50 + (x - 50) * k + at[0], 50 + (y - 50) * k + at[1]) for x, y in p], deg, (50 + at[0], 50 + at[1]))
    for x, y, r in ((18, 42, 12), (38, 21, 13), (63, 21, 13), (83, 42, 12)):
        q = t([(x, y)])[0]
        c.form(c.disc(q[0], q[1], r * k, r * k * 1.2), col, 7 * k, 1.1, seed=x)
    c.form(c.blob(t([(50, 46), (72, 58), (80, 78), (66, 92), (50, 86), (34, 92), (20, 78), (28, 58)])), col, 14 * k, 1.1)


def dash(c): # paws, one before the other, in a hurry
    paw(c, (-20, 20), 0.52, 40, '#6e4636')
    paw(c, (20, -14), 0.66, 40, '#b07848')
    for a in ((4, 34, 34, 20), (14, 50, 40, 38), (56, 92, 84, 78)):
        c.stroke([(a[0], a[1]), (a[2], a[3])], '#f6e7bd', 4.6, ends=1.5)


def wet_shell(c): # a shell, and water off it
    c.form(c.blob([(8, 70), (12, 44), (30, 24), (54, 18), (76, 28), (90, 50), (92, 70), (50, 78)]), '#5f8f4a', 20, 1.1)
    c.form(c.blob([(4, 68), (28, 74), (50, 76), (74, 74), (96, 68), (90, 84), (50, 90), (10, 84)]), '#c8a868', 7, 1)
    for p in ([(34, 26), (30, 48), (32, 70)], [(58, 20), (60, 46), (58, 72)], [(12, 52), (46, 47), (88, 52)]):
        c.stroke(p, '#2f5236', 3.6, a=.8)
    for x, y, s in ((20, 16, 13), (84, 14, 15), (48, 6, 9)):
        drop(c, x, y + 4, s, ICE)


def leap(c): # a strong hind leg
    c.form(c.blob([(50, 58), (64, 62), (52, 80), (46, 92), (30, 92), (36, 74)]), '#8a5230', 8, 1.1)
    c.form(c.blob([(28, 82), (46, 80), (70, 84), (82, 90), (72, 97), (40, 97), (26, 94)]), '#8a5230', 6, 1.1)
    c.form(c.blob([(8, 8), (40, 2), (68, 16), (78, 42), (72, 64), (56, 72), (44, 56), (24, 46), (8, 30)]), '#b07848', 18, 1.1)
    for x in (62, 72, 82):
        claw(c, (x - 6, 88), (x + 5, 87), (x + 11, 96), 6)
    for a in ((4, 58, 24, 64), (4, 74, 20, 78)):
        c.stroke([(a[0], a[1]), (a[2], a[3])], '#f6e7bd', 4.6, ends=1.5)


def wings(c): # a pair, spread
    for side in (1, -1):
        t = lambda p: [(50 + side * (x - 50), y) for x, y in p]
        c.form(c.blob(t([(50, 46), (62, 22), (84, 8), (98, 18), (96, 46), (86, 42), (84, 62), (73, 54), (68, 72), (58, 62), (50, 66)])), '#c85a4a', 10, 1.1, seed=side + 2)
        for q in ([(56, 46), (76, 28), (95, 42)], [(56, 50), (74, 42), (83, 58)], [(55, 54), (64, 56), (68, 68)]):
            c.stroke(t(q), '#6a2430', 3, a=.7)
    c.form(c.blob([(50, 28), (62, 44), (60, 74), (50, 92), (40, 74), (38, 44)]), '#8a5a3c', 11, 1.1)


def shadow_step(c): # out of the dark, blade first
    c.form(c.blob([(38, 4), (58, 12), (66, 36), (70, 94), (54, 84), (42, 97), (28, 84), (10, 94), (10, 38), (18, 12)]), '#3c2c5c', 16, 1.1, tones=('#1c1230', '#3c2c60', '#9a80d0'))
    c.lay(c.disc(40, 38, 17, 20), rgb('#140c22'))
    for x in (34, 48):
        c.lay(c.disc(x, 38, 4, 5), rgb('#c8a0ff'))
    c.form(c.poly([(50, 78), (92, 20), (98, 10), (94, 32), (60, 86)], 1), '#b48cf6', 7, 1.1)
    c.stroke([(48, 68), (68, 88)], GOLD, 6)


def mark_boss(c): # a horned skull on a star: here is the one that matters
    c.form(c.poly(star(50, 50, 46, 8, .74), 1), '#8c1f2a', 9, 1.0, tones=('#3c0c18', '#7a1a28', '#e0523c'))
    for q in (1, -1):
        c.form(c.line([(50 + q * 14, 34), (50 + q * 33, 30), (50 + q * 36, 11)], 12, True, 2), BONE, 6, 1.1)
    c.form(c.blob([(50, 20), (70, 26), (76, 46), (68, 60), (63, 64), (62, 78), (38, 78), (37, 64), (32, 60), (24, 46), (30, 26)]), BONE, 13, 1.1)
    for q in (1, -1):
        c.lay(c.disc(50 + q * 11, 47, 7.5, 9), rgb('#2a0a14'))
    c.lay(c.poly([(50, 55), (54, 64), (46, 64)], .5), rgb('#2a0a14'))
    for x in (44, 50, 56):
        c.stroke([(x, 69), (x, 77)], '#2a0a14', 2.4)


def mark_goal(c): # a cut stone in gold: what one is here for
    c.form(c.poly([(50, 1), (97, 50), (50, 99), (3, 50)], 2), GOLD, 8, 1.1)
    c.form(c.poly([(50, 17), (82, 50), (50, 83), (18, 50)], 1), '#f2f0dc', 14, 1.2, tones=('#8a6a2e', '#e0b85a', '#fffbe6'))
    c.stroke([(50, 20), (38, 48), (50, 80)], '#b88a36', 2.4, a=.7)
    c.stroke([(22, 50), (38, 48), (62, 48), (78, 50)], '#b88a36', 2.4, a=.7)


def mark_bonus(c): # the same, small and green
    c.form(c.poly([(50, 12), (88, 50), (50, 88), (12, 50)], 2), STEEL, 7, 1.1, shine=.9)
    c.form(c.poly([(50, 27), (73, 50), (50, 73), (27, 50)], 1), '#5cc06a', 11, 1.2)


def ping_look(c): # an open eye
    c.form(c.blob([(3, 50), (22, 26), (50, 16), (78, 26), (97, 50), (78, 74), (50, 84), (22, 74)]), '#f6ead0', 12, 1, ink=2)
    c.form(c.disc(50, 50, 25), '#d8922e', 10, 1)
    c.lay(c.disc(50, 50, 12), rgb('#1d1228'))
    c.lay(c.disc(41, 40, 6), rgb('#ffffff'))


def ping_danger(c): # what a child would shout
    c.form(c.poly([(50, 4), (97, 90), (3, 90)], 5), '#e0402c', 9, 1.1, ink=2)
    c.form(c.poly([(42, 32), (58, 32), (55, 64), (45, 64)], 2), '#fff0c8', 3, .6, ink=.8)
    c.form(c.disc(50, 76, 6.5), '#fff0c8', 3, .6, ink=.8)


def ping_coming(c): # this way
    c.form(c.poly([(52, 8), (96, 50), (52, 92), (52, 67), (5, 67), (5, 33), (52, 33)], 2), LEAF, 9, 1.1, ink=2)


def camp_bull(c): # seen at the size of a pea on the minimap: a head, and what one fears of it
    for s in (-1, 1):
        c.form(c.line([(50 + s * 16, 42), (50 + s * 40, 38), (50 + s * 42, 8)], 17, True, 3), '#fff0c8', 6, 1, ink=3)
    c.form(c.blob([(50, 26), (78, 38), (72, 66), (62, 94), (38, 94), (28, 66), (22, 38)]), '#ffcf5a', 10, .9, ink=3)


def camp_hexer(c): # a flame with an eye
    c.form(c.blob([(50, 2), (62, 24), (84, 44), (88, 72), (68, 95), (32, 95), (12, 72), (16, 44), (38, 30)]), '#d99aff', 12, .9, ink=3)
    c.lay(c.disc(50, 64, 17, 13), rgb('#2a1240'))
    c.lay(c.disc(50, 64, 6), rgb('#fff0c8'))


def camp_brothers(c): # two stones, side by side
    for s in (-1, 1):
        c.form(c.blob([(50 + s * 26, 14 + s * 4), (50 + s * 46, 30), (50 + s * 46, 92), (50 + s * 5, 92), (50 + s * 6, 30)]), '#a8e8d8', 9, .9, ink=3, seed=s + 2)


def train(c): # an engine from the front, as one meets it at night
    for s in (-1, 1):
        c.form(c.poly([(50 + s * 18, 78), (50 + s * 30, 78), (50 + s * 46, 97), (50 + s * 32, 97)], 1), '#8a6a4a', 4, 1, ink=1.6)
    c.form(c.box(40, 2, 20, 26, 3), '#4a4458', 6, 1, ink=2)
    c.form(c.box(33, 1, 34, 9, 3), '#6a6278', 4, 1, ink=1.6)
    c.form(c.disc(50, 50, 34), '#5c5468', 14, 1.1, ink=2)
    c.form(c.disc(50, 46, 17), '#c88aff', 9, 1, ink=1.6)
    c.lay(c.disc(50, 45, 8), rgb('#fff0ff'))
    c.form(c.poly([(18, 72), (82, 72), (74, 88), (26, 88)], 2), '#b8432f', 6, 1.1, ink=2)
    for x in (34, 50, 66):
        c.stroke([(x, 74), (x - (50 - x) * .12, 86)], '#3a1a20', 2.4)


MORE = [honey, standard, mark_boss, mark_goal, mark_bonus, dash, wet_shell, leap, wings, shadow_step, train, ping_look, ping_danger, ping_coming, camp_bull, camp_hexer, camp_brothers, rise, burrow, grows, venom, breeds, watch, phase, lift, yamato, recall, sprout, bond, heavy, fuel, defend, bore, blood, storm, blaze, fuse_bomb, napalm,
        latch, land, jam, corrode, feeds, fungus, dominate, stew, abduct, murk, haze, changeling, tangle, hop, fear, devour, wall_in, mirage, shade, backfire,
        nova_ball, align, stasis, timewarp, dew, barbs, charge]
